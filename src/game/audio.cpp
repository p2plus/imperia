// Ton für IMPERIA: sämtliche Klänge und Musikstücke werden hier im Code synthetisiert.
// Aufbau: DSP-Bausteine -> Effekte (44,1 kHz mono) -> Musik (22,05 kHz stereo) -> Wiedergabe.
// Die Synthese rechnet nur auf eigenen Puffern und ist durch feste Seeds reproduzierbar.
#include "audio.h"

#include "raylib.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>

namespace audio {
namespace {

constexpr int SR = 44100;       // Effekte
constexpr int MR = 22050;       // Musik
constexpr float TAU = 6.28318530718f;
constexpr int NSFX = static_cast<int>(Sfx::COUNT);
constexpr int NVAR = 3;         // Varianten je Klang
constexpr int NVOICE = 3;       // gleichzeitige Stimmen je Variante
constexpr int NTRACK = 6;

using Buf = std::vector<float>;

// ------------------------------------------------------------------ Bausteine

struct Rng {
    uint32_t s;
    explicit Rng(uint32_t seed) : s(seed * 2654435761u + 0x9E3779B9u) { if (!s) s = 1; next(); next(); }
    uint32_t next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
    float uni() { return static_cast<float>(next() >> 8) * (1.f / 16777216.f); }
    float bi() { return uni() * 2.f - 1.f; }
    float range(float a, float b) { return a + (b - a) * uni(); }
};

struct Biquad {
    float b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
    float run(float x) {
        const float y = b0 * x + z1;
        z1 = b1 * x - a1 * y + z2;
        z2 = b2 * x - a2 * y;
        return y;
    }
    // type: 0 Tiefpass, 1 Hochpass, 2 Bandpass (0 dB Spitze)
    void set(int type, float f, float q, int sr) {
        f = std::clamp(f, 10.f, 0.45f * static_cast<float>(sr));
        const float w = TAU * f / static_cast<float>(sr), c = std::cos(w), al = std::sin(w) / (2.f * q);
        const float a0 = 1.f + al;
        if (type == 0) { b0 = (1 - c) * .5f; b1 = 1 - c; b2 = b0; }
        else if (type == 1) { b0 = (1 + c) * .5f; b1 = -(1 + c); b2 = b0; }
        else { b0 = al; b1 = 0; b2 = -al; }
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 = -2.f * c / a0;
        a2 = (1.f - al) / a0;
    }
};
Biquad lowpass(float f, int sr, float q = .707f) { Biquad b; b.set(0, f, q, sr); return b; }
Biquad highpass(float f, int sr, float q = .707f) { Biquad b; b.set(1, f, q, sr); return b; }
Biquad bandpass(float f, int sr, float q) { Biquad b; b.set(2, f, q, sr); return b; }

// Zielpuffer: entweder Einzelklang (wächst bei Bedarf) oder Stereo-Schleife (läuft um).
struct Out {
    Buf* l;
    Buf* r;        // nullptr = mono
    bool wrap;
    float gl, gr;
    int sr;
    void add(long i, float v) {
        const long n = static_cast<long>(l->size());
        if (wrap) {
            i %= n;
            if (i < 0) i += n;
        } else if (i >= n) {
            l->resize(static_cast<size_t>(i) + 1, 0.f);
        }
        (*l)[static_cast<size_t>(i)] += v * gl;
        if (r) (*r)[static_cast<size_t>(i)] += v * gr;
    }
    long at(float t) const { return std::lround(static_cast<double>(t) * sr); }
};

// Gedämpfter Partialton (Resonator-Rekursion) – Grundlage der modalen Synthese.
void partial(Out& o, float t0, float f, float tau, float amp, float attack = .0006f) {
    if (f >= .45f * static_cast<float>(o.sr)) return;
    const float w = TAU * f / static_cast<float>(o.sr);
    const float r = std::exp(-1.f / (tau * static_cast<float>(o.sr)));
    const float k = 2.f * r * std::cos(w), r2 = r * r;
    float y1 = 0.f, y2 = -std::sin(w) / r;
    const long s = o.at(t0), n = o.at(tau * 6.9f);
    const float na = std::max(1.f, attack * static_cast<float>(o.sr));
    for (long i = 0; i < n; ++i) {
        const float y = k * y1 - r2 * y2;
        y2 = y1;
        y1 = y;
        o.add(s + i, y1 * amp * std::min(1.f, static_cast<float>(i) / na));
    }
}

struct Mode { float f, tau, amp; };
void modal(Out& o, Rng& g, float t0, float base, std::initializer_list<Mode> modes, float amp, float detune = .03f,
           float decay = 1.f) {
    for (const Mode& m : modes)
        partial(o, t0, base * m.f * (1.f + detune * g.bi()), m.tau * decay * g.range(.85f, 1.15f), m.amp * amp * g.range(.75f, 1.2f));
}

// Gefiltertes Rauschen mit Anstieg und exponentiellem Abfall; Filterfrequenz darf gleiten.
void noise(Out& o, Rng& g, float t0, float dur, int type, float f0, float f1, float q, float amp, float attack, float tau) {
    Biquad b;
    const long s = o.at(t0), n = o.at(dur);
    for (long i = 0; i < n; ++i) {
        const float t = static_cast<float>(i) / static_cast<float>(o.sr);
        if ((i & 31) == 0) b.set(type, f0 * std::pow(f1 / f0, t / dur), q, o.sr);
        const float env = std::min(1.f, t / std::max(attack, 1e-4f)) * std::exp(-std::max(0.f, t - attack) / tau) *
                          std::min(1.f, (dur - t) / (dur * .15f));
        o.add(s + i, b.run(g.bi()) * env * amp);
    }
}

// Viele kurze Körner (Kies, Splitter, Knistern, Laub).
void grains(Out& o, Rng& g, float t0, float dur, int count, float fLo, float fHi, float q, float amp, float len, float fade) {
    for (int k = 0; k < count; ++k) {
        const float u = g.uni();
        const float t = t0 + u * dur;
        const float a = amp * g.range(.25f, 1.f) * std::pow(1.f - u, fade);
        const float f = fLo * std::pow(fHi / fLo, g.uni());
        noise(o, g, t, len * g.range(.5f, 1.6f), 2, f, f, q, a, .0004f, len * .35f);
    }
}

// Karplus-Strong mit gebrochener Verzögerung; bright 0..1, pos = Anschlagstelle, tau = Ausklang.
void pluck(Out& o, Rng& g, float t0, float f, float amp, float tau, float bright, float pos = .18f, float bendSemi = 0.f) {
    const float sr = static_cast<float>(o.sr);
    const float period = sr / f;
    // Schleifenfilter y = (1-d)x + d x[n-1]; seine Verzögerung d wird abgezogen.
    const float d = .5f - .35f * bright;
    const float len = period - d;
    const int cap = static_cast<int>(period * 1.2f) + 4;
    Buf line(static_cast<size_t>(cap), 0.f), exc(static_cast<size_t>(cap), 0.f);
    const int n0 = static_cast<int>(period) + 1;
    float lp = 0.f, mean = 0.f;
    const float c = .15f + .8f * bright;
    for (int i = 0; i < n0; ++i) { lp += c * (g.bi() - lp); exc[static_cast<size_t>(i)] = lp; }
    const int comb = std::max(1, static_cast<int>(pos * period));
    for (int i = 0; i < n0; ++i) {
        line[static_cast<size_t>(i)] = exc[static_cast<size_t>(i)] - exc[static_cast<size_t>((i + n0 - comb) % n0)];
        mean += line[static_cast<size_t>(i)];
    }
    mean /= static_cast<float>(n0);
    float peak = 1e-6f;
    for (int i = 0; i < n0; ++i) { line[static_cast<size_t>(i)] -= mean; peak = std::max(peak, std::fabs(line[static_cast<size_t>(i)])); }
    for (int i = 0; i < n0; ++i) line[static_cast<size_t>(i)] /= peak;

    const float loss = std::exp(-period / (tau * sr));
    const long s = o.at(t0), n = o.at(tau * 4.5f);
    int w = n0 % cap;
    float prev = 0.f;
    for (long i = 0; i < n; ++i) {
        float dl = len;
        if (bendSemi != 0.f) {  // Saite nach dem Anschlag nachdrücken (Koto: oshide)
            const float t = static_cast<float>(i) / sr;
            const float x = std::clamp((t - .18f) / .22f, 0.f, 1.f);
            dl = len * std::pow(2.f, -bendSemi * x * x * (3 - 2 * x) / 12.f);
        }
        float rp = static_cast<float>(w) - dl;
        while (rp < 0) rp += static_cast<float>(cap);
        const int i0 = static_cast<int>(rp);
        const float fr = rp - static_cast<float>(i0);
        const float x = line[static_cast<size_t>(i0 % cap)] * (1 - fr) + line[static_cast<size_t>((i0 + 1) % cap)] * fr;
        const float y = ((1 - d) * x + d * prev) * loss;
        prev = x;
        line[static_cast<size_t>(w)] = y;
        w = (w + 1) % cap;
        const float rel = std::min(1.f, static_cast<float>(n - i) / (.05f * sr));
        o.add(s + i, x * amp * rel * std::min(1.f, static_cast<float>(i) / (.0015f * sr)));
    }
}

// Additives Horn: Obertöne öffnen sich mit dem Anblasen, leichtes Vibrato.
void horn(Out& o, Rng& g, float t0, float dur, float f, float amp, float bright = 1.f, float attack = .09f,
          float release = .18f, float scoop = .03f) {
    constexpr int H = 10;
    const float sr = static_cast<float>(o.sr);
    const long s = o.at(t0), n = o.at(dur + release);
    float ph = g.uni(), h[H] = {};
    const float vph = g.uni() * TAU;
    Biquad breath = bandpass(f * 3.f, o.sr, 1.2f);
    float env = 0.f, br = 0.f;
    for (long i = 0; i < n; ++i) {
        const float t = static_cast<float>(i) / sr;
        if ((i & 63) == 0) {
            env = std::min(1.f, t / attack);
            if (t > dur) env *= std::max(0.f, 1.f - (t - dur) / release);
            br = bright * (.35f + .65f * std::min(1.f, t / (attack * 1.8f))) * (.8f + .2f * std::exp(-t * 1.5f));
            const float fc = 700.f + 1500.f * br;  // Formant
            for (int k = 0; k < H; ++k) {
                const float fk = f * static_cast<float>(k + 1);
                const float x = fk / fc;
                h[k] = fk < .45f * sr ? (1.f / std::pow(static_cast<float>(k + 1), .7f)) / (1.f + x * x * x) : 0.f;
            }
        }
        const float vib = 1.f + .004f * std::min(1.f, std::max(0.f, t - .25f) * 2.f) * std::sin(vph + TAU * 5.1f * t);
        ph += f * vib * (1.f - scoop * std::exp(-t * 28.f)) / sr;
        ph -= std::floor(ph);
        // Sinusreihe über Tschebyschow-Rekursion
        const float a = TAU * ph, s1 = std::sin(a), c2 = 2.f * std::cos(a);
        float sm2 = 0.f, sm1 = s1, v = 0.f;
        for (int k = 0; k < H; ++k) {
            v += h[k] * sm1;
            const float nx = c2 * sm1 - sm2;
            sm2 = sm1;
            sm1 = nx;
        }
        v += breath.run(g.bi()) * .12f * br;
        o.add(s + i, v * amp * env * .5f);
    }
}

// Bambusflöte im Shakuhachi-Stil: Anblasrauschen, Anschleifen von unten, spätes Vibrato.
void flute(Out& o, Rng& g, float t0, float dur, float f, float amp) {
    const float sr = static_cast<float>(o.sr);
    const float release = .22f;
    const long s = o.at(t0), n = o.at(dur + release);
    float ph = 0.f;
    Biquad air = bandpass(f * 2.f, o.sr, 5.f), hiss = bandpass(std::min(3600.f, f * 5.f), o.sr, 1.f);
    const float bend = g.range(.035f, .065f);
    for (long i = 0; i < n; ++i) {
        const float t = static_cast<float>(i) / sr;
        float env = std::min(1.f, t / .11f);
        env *= .78f + .22f * std::sin(TAU * .5f * std::min(1.f, t / std::max(dur, .1f)));
        if (t > dur) env *= std::max(0.f, 1.f - (t - dur) / release);
        const float vd = std::clamp((t - dur * .4f) / .5f, 0.f, 1.f);
        const float vib = std::sin(TAU * (4.2f + .6f * vd) * t);
        ph += f * (1.f - bend * std::exp(-t * 11.f) + .008f * vd * vib) / sr;
        ph -= std::floor(ph);
        const float a = TAU * ph;
        const float tone = std::sin(a) + .28f * std::sin(2 * a) + .14f * std::sin(3 * a) + .04f * std::sin(5 * a);
        const float wn = g.bi();
        const float breath = air.run(wn) * (.55f + 1.3f * std::exp(-t * 9.f)) + hiss.run(wn) * (.05f + .35f * std::exp(-t * 14.f));
        o.add(s + i, (tone * (1.f + .1f * vd * vib) * .6f + breath) * env * amp);
    }
}

// Trommelfell: abfallende Grundtöne plus Anschlagrauschen.
void drum(Out& o, Rng& g, float t0, float f, float amp, float tau, float slap = .5f) {
    const float sr = static_cast<float>(o.sr);
    const long s = o.at(t0), n = o.at(tau * 6.f);
    float ph = 0.f;
    for (long i = 0; i < n; ++i) {
        const float t = static_cast<float>(i) / sr;
        ph += f * (1.f + .6f * std::exp(-t * 40.f)) / sr;
        ph -= std::floor(ph);
        o.add(s + i, std::sin(TAU * ph) * std::exp(-t / tau) * std::min(1.f, t / .002f) * amp);
    }
    modal(o, g, t0, f, {{1.59f, tau * .55f, .35f}, {2.14f, tau * .4f, .22f}, {2.65f, tau * .3f, .13f}, {3.16f, tau * .22f, .08f}}, amp);
    noise(o, g, t0, .07f, 0, f * 14.f, f * 6.f, .7f, amp * slap, .001f, .012f);
}

// Kleiner Hall: 4-Leitungs-FDN. wet wird auf das trockene Signal addiert.
// Bei loop läuft ein Vordurchgang, damit der Nachhall nahtlos über die Schleifengrenze klingt.
void reverb(Buf& l, Buf* r, int sr, float rt60, float wet, float damp, bool loop) {
    const int base[4] = {1193, 1511, 1867, 2243};
    Buf dl[4];
    int pos[4] = {};
    float g[4], lp[4] = {};
    for (int k = 0; k < 4; ++k) {
        const int len = base[k] * sr / 44100 + 1;
        dl[k].assign(static_cast<size_t>(len), 0.f);
        g[k] = std::pow(10.f, -3.f * static_cast<float>(len) / (rt60 * static_cast<float>(sr)));
    }
    const size_t n = l.size();
    const Buf dryL = l, dryR = r ? *r : Buf();
    const int passes = loop ? 2 : 1;
    for (int p = 0; p < passes; ++p) {
        for (size_t i = 0; i < n; ++i) {
            const float il = dryL[i], ir = r ? dryR[i] : il;
            float x[4];
            for (int k = 0; k < 4; ++k) {
                lp[k] += (1.f - damp) * (dl[k][static_cast<size_t>(pos[k])] - lp[k]);
                x[k] = lp[k] * g[k];
            }
            const float h = .5f * (x[0] + x[1] + x[2] + x[3]);
            for (int k = 0; k < 4; ++k) {
                dl[k][static_cast<size_t>(pos[k])] = x[k] - h + ((k & 1) ? ir : il) * .5f;
                if (++pos[k] >= static_cast<int>(dl[k].size())) pos[k] = 0;
            }
            if (p == passes - 1) {
                if (r) {
                    l[i] = il + wet * (x[0] + x[2]);
                    (*r)[i] = ir + wet * (x[1] + x[3]);
                } else {
                    l[i] = il + wet * .7f * (x[0] + x[1] + x[2] + x[3]);
                }
            }
        }
    }
}

float midiHz(float m) { return 440.f * std::pow(2.f, (m - 69.f) / 12.f); }

// ------------------------------------------------------------------ Effekte

const char* const SFX_NAME[] = {
    "Click", "Hover", "Error", "Select", "SelectMil", "Order", "AttackOrder",
    "Chop", "Mine", "Farm", "Hunt", "Hammer", "Deposit",
    "Sword", "SwordShield", "Arrow", "ArrowHit", "Catapult", "BoulderHit", "RamHit",
    "DeathMan", "DeathHorse", "Collapse", "Fire",
    "Place", "Complete", "Trained", "Research", "AgeUp", "Alarm", "Victory", "Defeat",
    "Gate", "Birds"};
static_assert(sizeof(SFX_NAME) / sizeof(SFX_NAME[0]) == NSFX, "Namen passen nicht zu Sfx");

// Zielspitze je Klang: damit sind die Pegel untereinander abgeglichen.
const float SFX_PEAK[] = {
    .22f, .08f, .30f, .26f, .32f, .28f, .46f,
    .34f, .30f, .20f, .32f, .30f, .24f,
    .34f, .36f, .24f, .32f, .55f, .72f, .68f,
    .34f, .40f, .72f, .34f,
    .42f, .44f, .42f, .46f, .68f, .72f, .70f, .66f,
    .48f, .18f};
static_assert(sizeof(SFX_PEAK) / sizeof(SFX_PEAK[0]) == NSFX, "Pegel passen nicht zu Sfx");

void woodHit(Out& o, Rng& g, float t, float base, float amp, float decay = 1.f) {
    modal(o, g, t, base, {{1.f, .045f, 1.f}, {2.32f, .030f, .6f}, {3.9f, .018f, .38f}, {6.1f, .010f, .22f}}, amp, .05f, decay);
}
void stoneHit(Out& o, Rng& g, float t, float base, float amp) {
    modal(o, g, t, base, {{1.f, .016f, 1.f}, {1.47f, .013f, .8f}, {2.09f, .010f, .7f}, {2.86f, .007f, .5f}}, amp, .08f);
}
void metalHit(Out& o, Rng& g, float t, float base, float amp, float decay) {
    // unharmonische Teiltöne, paarweise leicht verstimmt (Schwebung)
    static const Mode m[] = {{1.f, .16f, .7f}, {1.53f, .13f, 1.f}, {2.31f, .10f, .8f}, {2.98f, .08f, .6f},
                             {4.17f, .055f, .45f}, {5.43f, .035f, .3f}};
    for (const Mode& k : m) {
        const float f = base * k.f * (1.f + .05f * g.bi());
        const float a = k.amp * amp * g.range(.5f, 1.2f);
        partial(o, t, f, k.tau * decay, a * .6f);
        partial(o, t, f * (1.f + .006f + .004f * g.uni()), k.tau * decay * .8f, a * .4f);
    }
}
void creak(Out& o, Rng& g, float t0, float dur, float rate, float base, float amp) {
    // Haftgleiten: unregelmäßige Impulse durch zwei Resonatoren
    Biquad a = bandpass(base, o.sr, 14.f), b = bandpass(base * 2.7f, o.sr, 10.f);
    const long s = o.at(t0), n = o.at(dur);
    float ph = 0.f, jit = 1.f;
    for (long i = 0; i < n; ++i) {
        const float u = static_cast<float>(i) / static_cast<float>(n);
        ph += rate * (.6f + .9f * std::sin(3.1f * u)) * jit / static_cast<float>(o.sr);
        float x = 0.f;
        if (ph >= 1.f) {
            ph -= 1.f;
            jit = g.range(.7f, 1.35f);
            x = g.range(.6f, 1.f) * 9.f;
        }
        const float env = std::sin(3.14159f * u);
        o.add(s + i, (a.run(x) + .5f * b.run(x)) * env * amp);
    }
}
// Stimme: Impulskette durch Formanten (nur für kurze Laute).
void voice(Out& o, Rng& g, float t0, float dur, float f0, float f1, float vibHz, float vibDepth, float fm1, float fm2,
           float fm3, float amp, float rough) {
    Biquad a = bandpass(fm1, o.sr, 5.f), b = bandpass(fm2, o.sr, 7.f), c = bandpass(fm3, o.sr, 8.f);
    Biquad tone = lowpass(fm3 * 1.3f, o.sr);
    const long s = o.at(t0), n = o.at(dur);
    float ph = 0.f, jit = 1.f;
    for (long i = 0; i < n; ++i) {
        const float t = static_cast<float>(i) / static_cast<float>(o.sr), u = t / dur;
        float f = f0 * std::pow(f1 / f0, u);
        if (vibHz > 0) f *= 1.f + vibDepth * std::sin(TAU * vibHz * t);
        ph += f * jit / static_cast<float>(o.sr);
        if (ph >= 1.f) {
            ph -= 1.f;
            jit = 1.f + rough * g.bi();
        }
        const float src = (1.f - 2.f * ph) + rough * 2.f * g.bi();
        const float env = std::min(1.f, t / .025f) * std::pow(std::max(0.f, 1.f - u), 1.3f);
        const float v = a.run(src) + .7f * b.run(src) + .35f * c.run(src);
        o.add(s + i, tone.run(v) * env * amp);
    }
}
void thud(Out& o, Rng& g, float t, float f, float amp) {
    partial(o, t, f, .05f, amp, .003f);
    partial(o, t, f * 1.7f, .03f, amp * .5f, .002f);
    noise(o, g, t, .12f, 0, 900.f, 200.f, .7f, amp * .9f, .002f, .03f);
}

Buf renderSfx(Sfx id, int var) {
    Buf buf(static_cast<size_t>(SR / 100), 0.f);
    Out o{&buf, nullptr, false, 1.f, 1.f, SR};
    Rng g(1000u + static_cast<uint32_t>(id) * 17u + static_cast<uint32_t>(var));
    const float p = 1.f + .07f * static_cast<float>(var - 1) + .02f * g.bi();  // Tonhöhe der Variante
    float rt = 0.f, wet = 0.f;  // Hall

    switch (id) {
    case Sfx::Click:
        woodHit(o, g, 0, 620 * p, .8f, .5f);
        noise(o, g, 0, .012f, 2, 3000, 2500, 1.f, .4f, .0005f, .003f);
        break;
    case Sfx::Hover:
        partial(o, 0, 780 * p, .010f, .5f, .003f);
        noise(o, g, 0, .02f, 2, 2200, 2000, 1.5f, .3f, .003f, .005f);
        break;
    case Sfx::Error:
        for (int k = 0; k < 2; ++k) {
            const float t = .11f * static_cast<float>(k), f = (k ? 165.f : 220.f) * p;
            modal(o, g, t, f, {{1.f, .06f, 1.f}, {2.0f, .04f, .35f}, {3.01f, .025f, .2f}}, .7f, .01f);
            noise(o, g, t, .04f, 0, 1100, 500, .7f, .6f, .001f, .01f);
        }
        break;
    case Sfx::Select:
        pluck(o, g, 0, midiHz(69) * p, .7f, .12f, .45f);
        woodHit(o, g, 0, 480 * p, .35f, .6f);
        rt = .4f; wet = .06f;
        break;
    case Sfx::SelectMil:
        thud(o, g, 0, 130 * p, .7f);
        metalHit(o, g, .012f, 1150 * p, .12f, .45f);
        metalHit(o, g, .060f, 1500 * p, .07f, .35f);
        break;
    case Sfx::Order:
        pluck(o, g, 0, midiHz(62) * p, .6f, .10f, .5f);
        pluck(o, g, .07f, midiHz(69) * p, .6f, .13f, .5f);
        rt = .4f; wet = .06f;
        break;
    case Sfx::AttackOrder:
        drum(o, g, 0, 105 * p, .8f, .09f, .8f);
        drum(o, g, .11f, 92 * p, 1.f, .12f, .8f);
        metalHit(o, g, .11f, 900 * p, .10f, .8f);
        rt = .7f; wet = .1f;
        break;
    case Sfx::Chop:
        noise(o, g, 0, .03f, 2, 2400 * p, 1500, .9f, 1.3f, .0004f, .006f);
        woodHit(o, g, .001f, 185 * p, .9f, 1.3f);
        modal(o, g, .002f, 640 * p, {{1.f, .022f, .4f}, {1.8f, .012f, .25f}}, 1.f);
        grains(o, g, .02f, .07f, 6, 1800, 5000, 2.f, .25f, .006f, 1.f);
        break;
    case Sfx::Mine:
        noise(o, g, 0, .02f, 1, 3000, 3000, .7f, .7f, .0003f, .003f);
        metalHit(o, g, 0, 1750 * p, .28f, .4f);
        stoneHit(o, g, 0, 820 * p, .75f);
        thud(o, g, 0, 140 * p, .35f);
        grains(o, g, .03f, .16f, 14, 1200, 5500, 3.f, .28f, .006f, 1.f);
        break;
    case Sfx::Farm:
        noise(o, g, 0, .34f, 2, 2500 * p, 5200 * p, .9f, .45f, .09f, .09f);
        grains(o, g, .03f, .30f, 34, 1800, 7000, 1.6f, .28f, .008f, .5f);
        noise(o, g, .24f, .14f, 0, 600, 250, .7f, .7f, .006f, .035f);
        break;
    case Sfx::Hunt:
        pluck(o, g, 0, 98 * p, .7f, .07f, .55f, .12f);
        noise(o, g, .015f, .14f, 2, 1800, 3400, 2.f, .5f, .05f, .03f);
        thud(o, g, .16f, 120 * p, .9f);
        break;
    case Sfx::Hammer:
        woodHit(o, g, 0, 250 * p, .9f, .9f);
        metalHit(o, g, 0, 1350 * p, .16f, .35f);
        noise(o, g, 0, .02f, 2, 2600, 2000, .8f, .8f, .0004f, .004f);
        break;
    case Sfx::Deposit:
        thud(o, g, 0, 150 * p, .9f);
        woodHit(o, g, .02f, 290 * p, .4f);
        for (int k = 0; k < 4; ++k)
            modal(o, g, .03f + .024f * static_cast<float>(k) + .01f * g.uni(), 2300 * p * g.range(.85f, 1.25f),
                  {{1.f, .03f, 1.f}, {1.71f, .018f, .5f}}, .09f);
        break;
    case Sfx::Sword:
        noise(o, g, 0, .025f, 1, 2500, 2500, .7f, .9f, .0003f, .005f);
        metalHit(o, g, 0, 1150 * p * g.range(.9f, 1.15f), .34f, 1.1f);
        noise(o, g, .02f, .13f, 2, 5200 * p, 3000, 5.f, .5f, .02f, .035f);  // Klingen schaben
        thud(o, g, 0, 170 * p, .25f);
        break;
    case Sfx::SwordShield:
        noise(o, g, 0, .03f, 2, 1800, 900, .8f, 1.1f, .0004f, .006f);
        woodHit(o, g, 0, 140 * p, 1.f, 1.6f);
        metalHit(o, g, .002f, 760 * p, .16f, .7f);  // Schildbuckel
        thud(o, g, 0, 100 * p, .5f);
        break;
    case Sfx::Arrow:
        pluck(o, g, 0, 135 * p, .35f, .045f, .6f, .1f);
        noise(o, g, .012f, .26f, 2, 1300 * p, 3600 * p, 3.5f, 1.3f, .09f, .06f);
        noise(o, g, .012f, .2f, 1, 4500, 6500, .7f, .12f, .07f, .045f);
        break;
    case Sfx::ArrowHit:
        noise(o, g, 0, .025f, 0, 3500, 1200, .7f, .9f, .0004f, .005f);
        woodHit(o, g, 0, 230 * p, .8f, .8f);
        thud(o, g, 0, 115 * p, .5f);
        modal(o, g, .01f, 330 * p, {{1.f, .05f, .25f}}, 1.f);  // zitternder Schaft
        break;
    case Sfx::Catapult:
        creak(o, g, 0, .42f, 48 * p, 420 * p, .55f);
        woodHit(o, g, .46f, 95 * p, 1.f, 2.6f);
        thud(o, g, .46f, 70 * p, .9f);
        creak(o, g, .47f, .2f, 120, 700 * p, .2f);
        noise(o, g, .49f, .5f, 2, 350 * p, 1400 * p, 1.6f, .7f, .12f, .12f);
        rt = .8f; wet = .08f;
        break;
    case Sfx::BoulderHit:
        noise(o, g, 0, .9f, 0, 1800, 120, .7f, 1.3f, .003f, .17f);
        drum(o, g, 0, 48 * p, 1.1f, .22f, .3f);
        stoneHit(o, g, 0, 310 * p, .8f);
        stoneHit(o, g, .03f, 520 * p, .5f);
        for (int k = 0; k < 7; ++k) stoneHit(o, g, g.range(.12f, .8f), g.range(450, 1300), g.range(.08f, .22f));
        grains(o, g, .05f, .9f, 60, 500, 4000, 2.f, .3f, .012f, 1.5f);
        rt = 1.3f; wet = .14f;
        break;
    case Sfx::RamHit:
        woodHit(o, g, 0, 68 * p, 1.f, 3.4f);
        woodHit(o, g, .004f, 155 * p, .7f, 2.f);
        drum(o, g, 0, 52 * p, .8f, .13f, .4f);
        noise(o, g, 0, .16f, 2, 1500, 500, .8f, .9f, .001f, .035f);
        for (int k = 0; k < 5; ++k) woodHit(o, g, g.range(.03f, .28f), g.range(380, 900), g.range(.12f, .3f), .6f);
        rt = .9f; wet = .12f;
        break;
    case Sfx::DeathMan:
        voice(o, g, 0, .34f, 165 * p * g.range(.93f, 1.08f), 95 * p, 0, 0, 610, 1080, 2500, .9f, .07f);
        noise(o, g, .02f, .3f, 2, 900, 600, 1.2f, .12f, .03f, .08f);
        thud(o, g, .33f, 82 * p, .65f);
        rt = .6f; wet = .1f;
        break;
    case Sfx::DeathHorse:
        voice(o, g, 0, .75f, 820 * p, 330 * p, 11.f * p, .09f, 950, 1900, 3100, .8f, .12f);
        noise(o, g, .72f, .3f, 0, 1500, 500, .7f, .25f, .03f, .08f);  // Schnauben
        thud(o, g, .82f, 62 * p, 1.f);
        thud(o, g, .95f, 80 * p, .55f);
        rt = .7f; wet = .1f;
        break;
    case Sfx::Collapse:
        noise(o, g, 0, 2.1f, 0, 700, 90, .7f, 1.1f, .12f, .55f);
        for (int k = 0; k < 16; ++k) {
            const float t = std::pow(g.uni(), 1.4f) * 1.5f;
            if (k % 2) woodHit(o, g, t, g.range(90, 420), g.range(.3f, .9f) * (1.f - t * .4f), 2.f);
            else stoneHit(o, g, t, g.range(230, 900), g.range(.25f, .7f) * (1.f - t * .4f));
        }
        creak(o, g, 0, .5f, 35, 300 * p, .3f);
        drum(o, g, .28f, 46 * p, .9f, .25f, .2f);
        grains(o, g, .1f, 1.7f, 130, 500, 4500, 2.f, .28f, .012f, 1.2f);
        rt = 1.4f; wet = .15f;
        break;
    case Sfx::Fire:
        noise(o, g, 0, 2.2f, 0, 480 * p, 420, .7f, .55f, .35f, 3.f);
        noise(o, g, 0, 2.2f, 2, 2800, 3200, .7f, .06f, .4f, 3.f);
        grains(o, g, .1f, 1.9f, 75, 900, 6000, 1.5f, .55f, .004f, 0.f);
        for (int k = 0; k < 5; ++k) woodHit(o, g, g.range(.15f, 1.8f), g.range(600, 1400), g.range(.1f, .25f), .35f);
        break;
    case Sfx::Place:
        thud(o, g, 0, 95 * p, 1.f);
        stoneHit(o, g, .004f, 440 * p, .5f);
        woodHit(o, g, .05f, 210 * p, .4f);
        noise(o, g, .02f, .3f, 2, 1400, 700, .8f, .3f, .02f, .07f);
        rt = .5f; wet = .08f;
        break;
    case Sfx::Complete:
        woodHit(o, g, 0, 300 * p, .5f);
        woodHit(o, g, .13f, 330 * p, .6f);
        pluck(o, g, .27f, midiHz(62), .55f, .5f, .5f);
        pluck(o, g, .39f, midiHz(69), .55f, .5f, .5f);
        pluck(o, g, .51f, midiHz(74) * (var == 2 ? 1.122f : 1.f), .5f, .7f, .5f);
        rt = 1.f; wet = .13f;
        break;
    case Sfx::Trained: {
        drum(o, g, 0, 120, .45f, .07f);
        const float n2 = var == 0 ? 67.f : var == 1 ? 69.f : 65.f;
        horn(o, g, .03f, .13f, midiHz(62), .45f, .8f, .03f, .07f);
        horn(o, g, .20f, .32f, midiHz(n2), .55f, .9f, .04f, .16f);
        rt = .9f; wet = .12f;
        break;
    }
    case Sfx::Research: {
        const float base = midiHz(74 + 2 * (var - 1));
        modal(o, g, 0, base, {{1.f, .42f, .35f}, {2.0f, .28f, .14f}, {2.76f, .2f, .12f}, {5.4f, .07f, .06f}}, 1.f, .002f);
        const int arp[] = {62, 66, 69, 74};
        for (int k = 0; k < 4; ++k)
            pluck(o, g, .05f + .09f * static_cast<float>(k), midiHz(static_cast<float>(arp[k] + 2 * (var - 1))), .35f, .6f, .5f);
        rt = 1.5f; wet = .18f;
        break;
    }
    case Sfx::AgeUp: {
        const float tr = static_cast<float>(var - 1);
        const float seq[][3] = {{0, .26f, 57}, {.32f, .26f, 62}, {.64f, .26f, 66}, {.96f, 1.45f, 69}};
        for (const auto& s : seq) {
            horn(o, g, s[0], s[1], midiHz(s[2] + tr), .5f, 1.1f, .05f, .3f);
            horn(o, g, s[0], s[1], midiHz(s[2] + tr - 12) * 1.003f, .3f, .7f, .06f, .3f);
        }
        horn(o, g, .96f, 1.45f, midiHz(62 + tr), .35f, .9f, .08f, .4f);
        horn(o, g, .96f, 1.45f, midiHz(74 + tr), .22f, .8f, .1f, .4f);
        for (float t : {0.f, .32f, .64f, .96f, 1.60f}) drum(o, g, t, 70, t == .96f ? .9f : .5f, .18f);
        for (int k = 0; k < 6; ++k) pluck(o, g, .98f + .07f * static_cast<float>(k), midiHz(74 + tr + static_cast<float>(k % 3) * 4 + 12 * (k / 3)), .16f, .7f, .6f);
        rt = 1.8f; wet = .22f;
        break;
    }
    case Sfx::Alarm:
        for (int k = 0; k < 2; ++k) {
            const float t = .62f * static_cast<float>(k), d = k ? .72f : .42f;
            horn(o, g, t, d, midiHz(55) * p, .6f, 1.25f, .06f, .14f, .09f);
            horn(o, g, t, d, midiHz(55) * p * 1.008f, .35f, 1.0f, .08f, .14f, .09f);
            horn(o, g, t + .02f, d - .03f, midiHz(62) * p, .25f, .9f, .07f, .12f, .09f);
            drum(o, g, t, 68, .55f, .15f);
        }
        rt = 1.3f; wet = .16f;
        break;
    case Sfx::Victory: {
        const float tr = static_cast<float>(var - 1);
        const float seq[][3] = {{0, .2f, 62}, {.25f, .2f, 62}, {.5f, .45f, 69}, {1.05f, .3f, 67},
                                {1.42f, .3f, 69}, {1.8f, 1.6f, 74}};
        for (const auto& s : seq) {
            horn(o, g, s[0], s[1], midiHz(s[2] + tr), .5f, 1.1f, .04f, .25f);
            horn(o, g, s[0], s[1], midiHz(s[2] + tr - 5) * 1.002f, .28f, .9f, .05f, .25f);
        }
        horn(o, g, 1.8f, 1.6f, midiHz(62 + tr), .35f, .8f, .09f, .5f);
        horn(o, g, 1.8f, 1.6f, midiHz(66 + tr), .28f, .8f, .1f, .5f);
        for (float t : {0.f, .5f, 1.05f, 1.42f, 1.8f}) drum(o, g, t, 74, t > 1.7f ? .9f : .5f, .2f);
        for (int k = 0; k < 8; ++k) pluck(o, g, 1.82f + .085f * static_cast<float>(k), midiHz(62 + tr + static_cast<float>(k % 4 == 3 ? 12 : (k % 4) * 4) + (k >= 4 ? 12 : 0)), .18f, .9f, .55f);
        rt = 2.f; wet = .22f;
        break;
    }
    case Sfx::Defeat: {
        const float tr = static_cast<float>(var - 1);
        const float seq[][3] = {{0, .6f, 57}, {.7f, .6f, 55}, {1.4f, .6f, 53}, {2.1f, 1.7f, 50}};
        for (const auto& s : seq) {
            horn(o, g, s[0], s[1], midiHz(s[2] + tr), .5f, .65f, .14f, .4f);
            horn(o, g, s[0], s[1], midiHz(s[2] + tr - 12) * 1.004f, .35f, .5f, .16f, .4f);
        }
        horn(o, g, 2.1f, 1.7f, midiHz(53 + tr), .25f, .5f, .2f, .5f);
        drum(o, g, 0, 58, .7f, .3f, .25f);
        drum(o, g, 2.1f, 50, .9f, .45f, .25f);
        rt = 2.2f; wet = .25f;
        break;
    }
    case Sfx::Gate:
        creak(o, g, 0, .75f, 30 * p, 340 * p, .5f);
        for (int k = 0; k < 9; ++k)
            metalHit(o, g, .06f + .078f * static_cast<float>(k) + .02f * g.uni(), g.range(1500, 2400), .05f, .25f);
        woodHit(o, g, .82f, 80 * p, 1.f, 3.f);
        thud(o, g, .82f, 66 * p, .9f);
        metalHit(o, g, .83f, 620 * p, .09f, .8f);
        rt = 1.f; wet = .12f;
        break;
    case Sfx::Birds: {
        float t = .05f;
        for (int phrase = 0; phrase < 3; ++phrase) {
            const float base = g.range(2200, 3600), slide = g.range(.78f, 1.3f), len = g.range(.045f, .09f);
            const float a = g.range(.35f, .9f);
            const int notes = 2 + static_cast<int>(g.uni() * 4);
            for (int k = 0; k < notes; ++k) {
                const long s = o.at(t), n = o.at(len);
                float ph = 0.f;
                const float fk = base * (1.f + .04f * g.bi());
                for (long i = 0; i < n; ++i) {
                    const float u = static_cast<float>(i) / static_cast<float>(n);
                    ph += fk * std::pow(slide, u) * (1.f + .03f * std::sin(u * 19.f)) / SR;
                    ph -= std::floor(ph);
                    const float e = std::sin(3.14159f * u);
                    o.add(s + i, (std::sin(TAU * ph) + .12f * std::sin(2 * TAU * ph)) * e * e * a);
                }
                t += len + g.range(.025f, .07f);
            }
            t += g.range(.18f, .45f);
        }
        noise(o, g, 0, t, 2, 900, 1100, .5f, .05f, .3f, 4.f);  // Wind im Laub
        rt = 1.1f; wet = .25f;
        break;
    }
    case Sfx::COUNT: break;
    }

    if (wet > 0.f) {
        buf.resize(buf.size() + static_cast<size_t>(rt * .7f * SR), 0.f);
        reverb(buf, nullptr, SR, rt, wet, .35f, false);
    }
    // Gleichanteil/Infraschall entfernen, Stille am Ende kürzen, ausblenden, auf Zielpegel bringen
    Biquad hp = highpass(32.f, SR);
    for (float& v : buf) v = hp.run(v);
    float peak = 1e-6f;
    for (float v : buf) peak = std::max(peak, std::fabs(v));
    size_t end = buf.size();
    while (end > 64 && std::fabs(buf[end - 1]) < peak * .002f) --end;
    buf.resize(end);
    const size_t fade = std::min(end / 3, static_cast<size_t>(SR * (end > SR / 5 ? .03f : .006f)));
    for (size_t i = 0; i < fade; ++i) buf[end - 1 - i] *= static_cast<float>(i) / static_cast<float>(fade);
    const float k = SFX_PEAK[static_cast<int>(id)] / peak;
    for (float& v : buf) v *= k;
    return buf;
}

// ------------------------------------------------------------------ Musik

enum class Inst { Lyre, LowLyre, Koto, Horn, SoftHorn, Flute };

struct Track {
    std::vector<int16_t> main;   // stereo verschränkt
    std::vector<int16_t> drums;  // mono, gleiche Länge in Frames
    std::atomic<bool> ready{false};
};

struct Score {
    Buf l, r, dr;
    float beat;       // Sekunden je Schlag
    int perBar;       // Schläge je Takt
    Rng g;
    const std::atomic<bool>* cancel;
    Score(float bpm, int bars, int beatsPerBar, uint32_t seed, const std::atomic<bool>* c)
        : beat(60.f / bpm), perBar(beatsPerBar), g(seed), cancel(c) {
        const size_t n = static_cast<size_t>(std::lround(bars * beatsPerBar * beat * MR));
        l.assign(n, 0.f);
        r.assign(n, 0.f);
        dr.assign(n, 0.f);
    }
    float length() const { return static_cast<float>(l.size()) / MR; }
    Out out(float pan) {
        const float a = pan * 1.5708f;
        return Out{&l, &r, true, std::cos(a), std::sin(a), MR};
    }
    Out dout() { return Out{&dr, nullptr, true, 1.f, 1.f, MR}; }
    float time(int bar, float b) const { return (static_cast<float>(bar * perBar) + b) * beat; }
    bool stop() const { return cancel && cancel->load(); }

    // Ein Ton. midi < 0 = Pause.
    void note(Inst in, float t, float dur, float midi, float vel, float pan) {
        if (stop()) return;
        Out o = out(pan);
        const float jt = g.bi() * .006f;  // menschliches Timing
        const float v = vel * g.range(.92f, 1.06f);
        const float f = midiHz(midi);
        switch (in) {
        case Inst::Lyre: pluck(o, g, t + jt, f, v * .5f, std::min(1.1f, 260.f / f + .25f), .38f, .2f); break;
        case Inst::LowLyre: pluck(o, g, t + jt, f, v * .6f, 1.5f, .28f, .27f); break;
        case Inst::Koto: pluck(o, g, t + jt, f, v * .5f, std::min(1.2f, 300.f / f + .3f), .72f, .09f); break;
        case Inst::Horn: horn(o, g, t + jt, std::max(.1f, dur - .08f), f, v * .34f, .85f, .09f, .22f, .02f); break;
        case Inst::SoftHorn: horn(o, g, t + jt, std::max(.1f, dur - .05f), f, v * .3f, .45f, .25f, .45f, .01f); break;
        case Inst::Flute: flute(o, g, t + jt, std::max(.2f, dur - .12f), f, v * .26f); break;
        }
    }
    // Melodie in Kurznotation: "D4:1 F#4:.5 r:2" (Ton:Schläge), beginnend in Takt 'bar'.
    void line(Inst in, int bar, const char* s, float vel, float pan, int transpose = 0) {
        float b = 0.f;
        while (*s) {
            while (*s == ' ' || *s == '|') ++s;
            if (!*s) break;
            int midi = -1;
            if (*s != 'r') {
                static const int semi[] = {9, 11, 0, 2, 4, 5, 7};  // A..G
                midi = semi[*s - 'A'];
                ++s;
                if (*s == '#') { ++midi; ++s; }
                else if (*s == 'b') { --midi; ++s; }
                midi += 12 * (*s - '0' + 1) + transpose;
            }
            ++s;  // Oktave bzw. 'r'
            float len = 1.f;
            if (*s == ':') {
                char* e = nullptr;
                len = std::strtof(s + 1, &e);
                s = e;
            }
            if (midi >= 0) note(in, time(bar, b), len * beat, static_cast<float>(midi), vel, pan);
            b += len;
        }
    }
    // Gezupfte Begleitung: pattern wählt Akkordtöne, '.' = Pause; je Zeichen 'step' Schläge.
    void arp(Inst in, int bar, const std::array<int, 4>& chord, const char* pattern, float step, float vel, float pan) {
        for (int i = 0; pattern[i]; ++i) {
            if (pattern[i] == '.') continue;
            const int idx = pattern[i] - '0';
            if (chord[static_cast<size_t>(idx)] <= 0) continue;  // fehlender Akkord: lieber Pause
            note(in, time(bar, static_cast<float>(i) * step), step * beat, static_cast<float>(chord[static_cast<size_t>(idx)]),
                 vel * (i == 0 ? 1.f : .72f), pan);
        }
    }
    // Liegeton mit ganzzahliger Periodenzahl je Schleife (nahtlos), langsam atmend.
    void drone(float midi, float amp, float pan, int swells) {
        const float T = length();
        const float f = std::round(midiHz(midi) * T) / T;
        const float a = pan * 1.5708f, cl = std::cos(a), cr = std::sin(a);
        const size_t n = l.size();
        for (size_t i = 0; i < n; ++i) {
            const double t = static_cast<double>(i) / MR;
            const double u = t / T;
            const float ph = static_cast<float>(t * f - std::floor(t * f));
            const float ph2 = static_cast<float>(t * (f + 2.f / T) - std::floor(t * (f + 2.f / T)));
            const float sw = .65f + .35f * static_cast<float>(std::sin(6.283185307 * (u * swells + pan)));
            const float v = (std::sin(TAU * ph) + .45f * std::sin(TAU * 2 * ph2) + .22f * std::sin(TAU * 3 * ph) +
                             .1f * std::sin(TAU * 5 * ph2)) * amp * sw;
            l[i] += v * cl;
            r[i] += v * cr;
        }
    }
    // Trommelspur: je Zeichen ein Sechzehntel/Achtel; D tief, d mittel, k Rand, s leise Schelle
    void beatLine(int bar, const char* pat, float fLow, float amp) {
        if (stop()) return;
        const int n = static_cast<int>(std::strlen(pat));
        Out o = dout();
        for (int i = 0; i < n; ++i) {
            const float t = time(bar, static_cast<float>(i) * static_cast<float>(perBar) / static_cast<float>(n)) + g.bi() * .004f;
            const float v = amp * g.range(.85f, 1.05f);
            switch (pat[i]) {
            case 'D': drum(o, g, t, fLow, v, .2f, .45f); break;
            case 'd': drum(o, g, t, fLow * 1.55f, v * .6f, .12f, .6f); break;
            case 'k': woodHit(o, g, t, 520.f, v * .25f, .8f); break;
            case 's': noise(o, g, t, .08f, 2, 5200, 4800, 1.2f, v * .12f, .002f, .02f); break;
            default: break;
            }
        }
    }
    // Hall, Gleichanteil, Pegel; Ergebnis als int16.
    void finish(Track& t, float rt, float wet) {
        if (stop()) return;
        reverb(l, &r, MR, rt, wet, .45f, true);
        reverb(dr, nullptr, MR, 1.1f, .12f, .4f, true);
        auto dc = [](Buf& b) {  // Hochpass mit Vorlauf, damit die Schleife glatt bleibt
            Biquad h = highpass(35.f, MR);
            const size_t n = b.size(), pre = std::min(n, static_cast<size_t>(MR));
            for (size_t i = n - pre; i < n; ++i) h.run(b[i]);
            for (float& v : b) v = h.run(v);
        };
        dc(l);
        dc(r);
        dc(dr);
        double e = 0;
        float peak = 1e-6f, dpeak = 1e-6f;
        for (size_t i = 0; i < l.size(); ++i) {
            e += static_cast<double>(l[i]) * l[i] + static_cast<double>(r[i]) * r[i];
            peak = std::max({peak, std::fabs(l[i]), std::fabs(r[i])});
            dpeak = std::max(dpeak, std::fabs(dr[i]));
        }
        const float rms = static_cast<float>(std::sqrt(e / (2.0 * static_cast<double>(l.size())))) + 1e-9f;
        const float target = .085f;
        float k = target / rms;
        // Spitzen weich begrenzen statt das ganze Stück leiser zu machen
        const float ceil = .52f, knee = .32f;
        auto lim = [&](float v) {
            v *= k;
            const float a = std::fabs(v);
            if (a > knee) v = std::copysign(knee + (ceil - knee) * std::tanh((a - knee) / (ceil - knee)), v);
            return static_cast<int16_t>(std::lround(v * 32767.f));
        };
        if (peak * k > ceil * 1.8f) k = ceil * 1.8f / peak;
        t.main.resize(l.size() * 2);
        for (size_t i = 0; i < l.size(); ++i) {
            t.main[2 * i] = lim(l[i]);
            t.main[2 * i + 1] = lim(r[i]);
        }
        const float dk = .27f / dpeak;
        t.drums.resize(dr.size());
        for (size_t i = 0; i < dr.size(); ++i) t.drums[i] = static_cast<int16_t>(std::lround(dr[i] * dk * 32767.f));
    }
};

using Chord = std::array<int, 4>;

// Menü: ruhiges Thema in d, 72 BPM, 28 Takte (93 s). Form: Vorspiel – A – B – A' – Ausklang.
void composeMenu(Track& tr, const std::atomic<bool>* cancel) {
    Score s(72, 28, 4, 11, cancel);
    const Chord Dm{50, 57, 62, 65}, C{48, 55, 60, 64}, G{43, 55, 59, 62}, Am{45, 52, 57, 60}, F{41, 53, 57, 60}, Bb{46, 53, 58, 62};
    const Chord prog[28] = {Dm, Dm, C, Dm,  Dm, C, G, Dm,  Dm, C, F, Am,  Bb, F, C, C,
                            Dm, C, G, Dm,   Dm, C, G, Am,  Bb, C, Dm, Dm};
    for (int b = 0; b < 26; ++b) {
        const bool b2 = b >= 12 && b < 20;
        s.arp(Inst::Lyre, b, prog[b], b2 ? "0.12.3.1" : (b % 4 == 3 ? "01232..." : "01231.2."), .5f, b < 4 ? .7f : .8f, .34f);
    }
    s.arp(Inst::Lyre, 26, Dm, "0123", .5f, .7f, .34f);
    // Motiv A: d–a–g–a
    const char* A = "D4:1.5 A4:.5 G4:1 A4:1 | G4:2 E4:1 r:1 | D4:1 G4:1.5 F4:.5 E4:1 | D4:3 r:1";
    s.line(Inst::Horn, 4, A, .85f, .58f);
    s.line(Inst::Horn, 8, "D4:1.5 A4:.5 G4:1 C5:1 | B4:.5 A4:.5 G4:2 r:1 | A4:1.5 G4:.5 F4:1 C4:1 | E4:3 r:1", .9f, .58f);
    s.line(Inst::SoftHorn, 12, "F4:2 D4:2 | A4:3 r:1 | G4:2 E4:1 G4:1 | C5:2 r:2", .9f, .42f);
    s.line(Inst::Lyre, 16, "r:2 D5:.5 E5:.5 F5:1 | E5:1.5 C5:.5 r:2 | r:2 B4:.5 C5:.5 D5:1 | A4:3 r:1", .75f, .66f);
    s.line(Inst::Horn, 20, A, .8f, .58f);
    s.line(Inst::SoftHorn, 20, "A3:4 G3:4 B3:4 A3:4", .7f, .4f);
    s.line(Inst::Horn, 24, "D4:1.5 F4:.5 E4:1 D4:1 | C4:2 E4:2 | D4:6 r:2", .75f, .55f);
    s.drone(38, .030f, .35f, 4);
    s.drone(45, .018f, .65f, 3);
    for (int b = 0; b < 28; ++b)
        s.beatLine(b, b % 8 == 7 ? "D...d.d.D.d.dddd" : (b % 2 ? "D.....d.D...d.s." : "D.....d.D..d..s."), 72, .8f);
    s.finish(tr, 2.2f, .30f);
}

// Römer: d-dorisch, 92 BPM, 36 Takte (94 s). Leier-Ostinato und Hörner in Frage und Antwort.
void composeRome(Track& tr, const std::atomic<bool>* cancel) {
    Score s(92, 36, 4, 22, cancel);
    const Chord Dm{50, 57, 62, 65}, G{55, 59, 62, 67}, C{48, 55, 60, 64}, Am{45, 57, 60, 64}, Em{52, 55, 59, 64};
    const Chord prog[36] = {Dm, Dm, G, Dm,            // Vorspiel
                            Dm, G, Dm, C,  Dm, G, Am, Dm,      // A
                            C, G, Dm, Dm,  C, Em, Am, Am,      // B
                            Dm, Dm, G, G,                       // Zwischenspiel (Leier allein)
                            Dm, G, Dm, C,  Dm, G, Am, Dm,      // A'
                            C, G, Dm, Dm};                      // Ausklang (Leier)
    for (int b = 0; b < 36; ++b) {
        const bool mid = b >= 20 && b < 24;
        const char* pat = mid ? "01213121" : (b % 8 == 7 ? "0.2.3..." : "0.21.231");
        s.arp(Inst::Lyre, b, prog[b], pat, .5f, mid ? .9f : .72f, .3f);
    }
    s.line(Inst::Horn, 4, "D4:1 D4:.5 E4:.5 F4:1 A4:1 | B4:1.5 A4:.5 G4:2 | A4:1 F4:1 D4:1 E4:1 | G4:3 r:1", .9f, .62f);
    s.line(Inst::Horn, 8, "D4:1 D4:.5 E4:.5 F4:1 A4:1 | B4:1 C5:.5 B4:.5 G4:2 | A4:1.5 G4:.5 E4:1 C4:1 | D4:3 r:1", .95f, .62f);
    s.line(Inst::SoftHorn, 8, "F3:4 G3:4 A3:4 F3:4", .85f, .4f);
    s.line(Inst::Horn, 12, "E4:.5 F4:.5 G4:1 G4:2 | D4:1 G4:1 B4:2 | A4:3 F4:1 | D4:2 r:2", .85f, .45f);
    s.line(Inst::Horn, 16, "G4:1 A4:.5 B4:.5 C5:2 | B4:2 G4:2 | A4:1 C5:1 B4:1 G4:1 | A4:3 r:1", .9f, .55f);
    s.line(Inst::SoftHorn, 16, "E3:4 B3:4 C4:4 E3:4", .85f, .4f);
    s.line(Inst::Lyre, 21, "r:2 D5:.5 E5:.5 F5:.5 E5:.5 | D5:1.5 B4:.5 G4:2 | r:1 B4:.5 C5:.5 D5:2", .7f, .7f);
    // Motiv in der Oberquinte beantwortet, dann Grundgestalt verbreitert
    s.line(Inst::Horn, 24, "A4:1 A4:.5 B4:.5 C5:1 E5:1 | D5:1.5 C5:.5 B4:2 | A4:1 F4:1 D4:1 E4:1 | G4:3 r:1", .8f, .55f);
    s.line(Inst::Horn, 28, "D4:2 E4:1 F4:1 | B4:2 G4:2 | E4:1 A4:2 G4:.5 E4:.5 | D4:3.5 r:.5", .95f, .62f);
    s.line(Inst::SoftHorn, 24, "F3:4 G3:4 A3:4 G3:4 F3:4 G3:4 A3:4 F3:3", .8f, .38f);
    s.drone(38, .020f, .5f, 6);
    for (int b = 0; b < 36; ++b) {  // Marsch
        const char* p = b % 8 == 7 ? "D.ddD.ddD.dddddd" : (b % 2 ? "D..dd.k.D.d.d.k." : "D...d.k.D..dd.k.");
        s.beatLine(b, p, 78, .9f);
    }
    s.finish(tr, 1.8f, .24f);
}

// Wikinger: a-äolisch, 66 BPM, 26 Takte (95 s). Bordun, tiefe Leier, Rahmentrommel, rauer Gesang der Hörner.
void composeNorse(Track& tr, const std::atomic<bool>* cancel) {
    Score s(66, 26, 4, 33, cancel);
    const Chord Am{45, 52, 57, 60}, G{43, 50, 55, 59}, F{41, 48, 53, 57}, Em{40, 47, 52, 55}, C{36, 48, 52, 55}, Dm{38, 45, 50, 53};
    const Chord prog[26] = {Am, Am, Am, G,  Am, Am, F, G,  Am, Em, F, G,  C, G, Dm, Am,  F, G, Em, Em,  Am, G, F, G,  Am, Am};
    for (int b = 0; b < 25; ++b) {
        if (b == 18 || b == 19) continue;  // Atempause: nur Bordun und Gesang
        s.arp(Inst::LowLyre, b, prog[b], b % 4 == 3 ? "0..12..." : "0..2.1.2", .5f, .75f, .38f);
    }
    s.line(Inst::LowLyre, 4, "A3:1.5 C4:.5 B3:1 A3:1 | E3:3 r:1 | A3:1.5 C4:.5 D4:1 C4:1 | B3:2 G3:2", 1.0f, .62f);
    const char* M = "E3:2 A3:1 B3:1 | C4:2 B3:1 G3:1 | A3:2 F3:1 A3:1 | G3:3 r:1";
    s.line(Inst::Horn, 8, M, .8f, .55f);
    s.line(Inst::Horn, 12, "G3:2 C4:2 | D4:1.5 C4:.5 B3:2 | A3:1 D4:1 C4:1 B3:1 | A3:3 r:1", .9f, .55f);
    s.line(Inst::SoftHorn, 12, "E3:4 D3:4 F3:4 E3:4", .8f, .35f);
    s.line(Inst::SoftHorn, 16, "C4:3 A3:1 | B3:3 G3:1 | E4:4 | D4:2 B3:1 r:1", .9f, .48f);
    s.line(Inst::LowLyre, 16, "r:2 C4:.5 D4:.5 E4:1 | r:2 D4:.5 C4:.5 B3:1", .8f, .68f);
    s.line(Inst::Horn, 20, "E3:2 A3:1 B3:1 | D4:2 B3:1 G3:1 | C4:2 A3:1 F3:1 | G3:2 B3:2", .85f, .55f);
    s.line(Inst::Horn, 24, "A3:6 r:2", .7f, .55f);
    s.drone(33, .040f, .4f, 4);
    s.drone(40, .024f, .65f, 5);
    s.drone(45, .014f, .3f, 7);
    // leise Rahmentrommel in der Hauptspur (mit Pausen), Schlachttrommeln in der zweiten Spur
    Out fd = s.out(.56f);
    for (int b = 4; b < 24; ++b) {
        if (b == 18 || b == 19) continue;
        drum(fd, s.g, s.time(b, 0), 82, .20f, .16f, .25f);
        drum(fd, s.g, s.time(b, 2.5f), 98, .10f, .1f, .25f);
        if (b % 2) drum(fd, s.g, s.time(b, 3.f), 98, .07f, .1f, .25f);
    }
    for (int b = 0; b < 26; ++b)
        s.beatLine(b, b % 4 == 3 ? "D..dD..dD.d.dddd" : "D..d..d.D..d.k..", 62, .95f);
    s.finish(tr, 2.6f, .32f);
}

// Japaner: In-Skala auf d (d es g a b), 60 BPM, 24 Takte (96 s). Koto und Bambusflöte, viel Raum (Ma).
void composeJapan(Track& tr, const std::atomic<bool>* cancel) {
    Score s(60, 24, 4, 44, cancel);
    const Chord I{50, 57, 62, 63}, IV{43, 55, 58, 62}, V{45, 57, 62, 63}, VI{46, 55, 58, 63};
    s.line(Inst::Koto, 0, "D4:.5 A4:.5 D5:1 r:2 | Eb5:.5 D5:.5 A#4:1 A4:2 | D4:.5 A4:.5 D5:.5 Eb5:.5 D5:2", .9f, .32f);
    const Chord prog[24] = {I, I, I, I,  I, I, IV, V,  I, VI, IV, I,  VI, IV, V, I,  I, I, IV, V,  I, IV, V, I};
    for (int b = 3; b < 23; ++b) {
        if (b >= 16 && b < 18) continue;
        const char* p = b >= 12 && b < 16 ? "0.21.3.." : (b % 2 ? "0...2.1." : "0.1.2...");
        s.arp(Inst::Koto, b, prog[b], p, .5f, .62f, .3f);
    }
    // Flöte: Motiv d–es–d–a
    s.line(Inst::Flute, 4, "D5:2.5 Eb5:.5 D5:1 | A4:3 r:1 | G4:1 A4:1 A#4:2 | A4:2.5 r:1.5", .9f, .66f);
    s.line(Inst::Flute, 8, "D5:2 Eb5:.5 D5:.5 A#4:1 | G5:3 Eb5:1 | D5:1 A#4:1 A4:2 | D4:3 r:1", .95f, .66f);
    s.line(Inst::Flute, 12, "A#4:2 D5:2 | Eb5:1.5 D5:.5 A#4:1 A4:1 | A4:1 D5:1 Eb5:2 | D5:3 r:1", .9f, .66f);
    // Koto-Solo mit nachgedrückten Saiten
    s.line(Inst::Koto, 16, "D5:.5 Eb5:.5 G5:1 Eb5:.5 D5:.5 A#4:1 | A4:.5 A#4:.5 D5:1 r:2", 1.0f, .45f);
    {
        Out o = s.out(.45f);
        pluck(o, s.g, s.time(17, 2.5f), midiHz(69), .45f, 1.3f, .7f, .1f, 1.f);
    }
    s.line(Inst::Koto, 18, "G4:.5 A4:.5 A#4:.5 D5:.5 Eb5:2 | D5:.25 A#4:.25 A4:.5 D4:3", .9f, .35f);
    s.line(Inst::Flute, 19, "r:2 A4:1 A#4:1 | D5:3 Eb5:1 | G5:2 Eb5:1 D5:1 | A#4:1 A4:3", .85f, .66f);
    s.line(Inst::Koto, 23, "D4:.5 A4:.5 D5:3", .7f, .32f);
    s.drone(38, .012f, .5f, 3);
    for (int b = 0; b < 24; ++b) {
        const char* p = b % 8 == 7 ? "D...D...D.D.DDDD" : (b % 2 ? "D..kD.d.d.D...k." : "D...k.d.D.d.k...");
        s.beatLine(b, p, 55, 1.f);
    }
    s.finish(tr, 2.4f, .30f);
}

// Mongolen: a-pentatonisch (a c d e g), 96 BPM, 36 Takte (90 s). Trabende Laute, weite Melodie über tiefem Kehlton.
void composeSteppe(Track& tr, const std::atomic<bool>* cancel) {
    Score s(96, 36, 4, 57, cancel);
    const Chord Am{45, 52, 57, 60}, G{43, 50, 55, 62}, C{48, 55, 60, 64}, Dm{50, 57, 62, 65};
    const Chord prog[12] = {Am, Am, G, Am, C, C, G, Am, Dm, Am, G, Am};
    for (int b = 0; b < 35; ++b) {
        if (b >= 20 && b < 22) continue;   // die Pferde stehen, nur der Wind
        s.arp(Inst::LowLyre, b, prog[b % 12], b % 2 ? "0.12.012" : "0.21.021", .5f, .8f, .34f);
    }
    s.line(Inst::SoftHorn, 4, "A3:3 C4:1 | D4:2 C4:1 A3:1 | G3:3 A3:1 | A3:4", .9f, .5f);
    s.line(Inst::SoftHorn, 8, "E4:3 D4:1 | C4:2 D4:1 E4:1 | G4:2 E4:1 D4:1 | E4:4", .95f, .52f);
    s.line(Inst::Flute, 12, "A4:3 G4:.5 E4:.5 | G4:1.5 E4:.5 D4:2 | C4:1 D4:1 E4:2 | A4:3 r:1", .9f, .5f);
    s.line(Inst::Flute, 16, "C5:3 A4:1 | G4:1 A4:1 E4:2 | D4:1 E4:1 G4:1 E4:1 | A4:4", .9f, .5f);
    s.line(Inst::Flute, 20, "E5:4 | D5:1 C5:.5 A4:2.5", .8f, .62f);
    s.line(Inst::Horn, 22, "A3:1 E4:3 | D4:1 C4:1 A3:2 | G3:1 C4:1 D4:2 | E4:4", .95f, .48f);
    s.line(Inst::Horn, 26, "G4:2 E4:1 D4:1 | E4:1.5 D4:.5 C4:2 | D4:1 C4:1 G3:2 | A3:4", .95f, .48f);
    s.line(Inst::SoftHorn, 30, "A3:2 E4:2 | D4:2 C4:2 | G3:2 A3:2 | A3:6", .8f, .46f);
    s.drone(33, .038f, .3f, 5);
    s.drone(45, .018f, .55f, 7);
    for (int b = 0; b < 36; ++b) s.beatLine(b, b % 4 == 3 ? "D.ddD.ddD.ddDddd" : "D.ddD.ddD.d.D.dd", 74, .9f);   // Hufschlag
    s.finish(tr, 2.2f, .28f);
}

// Azteken: e-pentatonisch (e g a h d), 84 BPM, 32 Takte (91 s). Tonflöten über Schlitztrommel und Standpauke, Rasseln, Ruf und Antwort.
void composeValley(Track& tr, const std::atomic<bool>* cancel) {
    Score s(84, 32, 4, 71, cancel);
    const Chord Em{40, 52, 55, 59}, G{43, 50, 55, 59}, A{45, 52, 57, 62}, D{38, 50, 57, 62};
    const Chord prog[8] = {Em, Em, G, A, Em, D, A, Em};
    s.line(Inst::SoftHorn, 0, "E3:4 | r:2 B3:2 | E3:4", .8f, .5f);   // Muschelhorn
    for (int b = 2; b < 31; ++b) {
        if (b == 16 || b == 17) continue;
        s.arp(Inst::Lyre, b, prog[b % 8], b % 2 ? "0..2.1.." : "0.1..2..", .45f, .7f, .3f);
    }
    s.line(Inst::Flute, 4, "E5:1 G5:.5 E5:.5 D5:2 | B4:3 r:1 | E5:1 D5:.5 B4:.5 A4:2 | B4:3 r:1", .85f, .58f);
    s.line(Inst::Flute, 8, "G5:1.5 A5:.5 G5:1 E5:1 | D5:2 E5:2 | B4:1 D5:1 E5:1 D5:1 | E5:4", .9f, .58f);
    s.line(Inst::SoftHorn, 12, "E4:2 G4:2 | A4:3 G4:1 | E4:2 D4:2 | E4:4", .85f, .5f);
    s.line(Inst::Flute, 16, "B5:.5 A5:.5 G5:1 r:2 | r:2 A5:.5 G5:.5 E5:1", .8f, .7f);   // zwei Vögel über dem See
    s.line(Inst::Flute, 18, "E5:1 G5:1 A5:2 | B5:2 A5:1 G5:1 | E5:1 D5:1 B4:2 | E5:4", .9f, .58f);
    s.line(Inst::Horn, 22, "E4:1 E4:1 G4:2 | A4:2 G4:1 E4:1 | D4:2 E4:1 G4:1 | E4:4", .9f, .46f);
    s.line(Inst::Flute, 26, "G5:1 E5:1 D5:2 | B4:1 D5:1 E5:2 | D5:1 B4:1 A4:2 | E4:6", .8f, .6f);
    s.drone(40, .022f, .4f, 5);
    for (int b = 1; b < 32; ++b) s.beatLine(b, b % 4 == 3 ? "D.kkd.kkD.dkD.dd" : "D.k.d.ksD.kkd.ks", 58, .95f);
    s.finish(tr, 2.4f, .3f);
}

void composeTrack(int i, Track& t, const std::atomic<bool>* cancel) {
    switch (i) {
    case 0: composeMenu(t, cancel); break;
    case 1: composeRome(t, cancel); break;
    case 2: composeNorse(t, cancel); break;
    case 3: composeJapan(t, cancel); break;
    case 4: composeSteppe(t, cancel); break;
    default: composeValley(t, cancel); break;
    }
}

// ------------------------------------------------------------------ Wiedergabe

struct Voice {
    Sound s[NVAR][NVOICE];
    int next[NVAR] = {};
    int lastVar = -1;
    double lastPlay = -1.0;
    bool ok = false;
};

struct State {
    bool device = false, ownDevice = false;
    Voice voice[NSFX];
    Rng rng{77};
    float sfxVol = 1.f;
    AudioStream stream{};
    bool streamOk = false;
    std::thread worker;
    Track track[NTRACK];
    std::atomic<bool> cancel{false};
    std::atomic<int> want{-1};
    std::atomic<float> intensity{0.f}, musicVol{.7f};
    // nur im Audio-Thread
    float gain[NTRACK] = {}, curInt = 0.f, curVol = .7f;
    size_t pos[NTRACK] = {};
};
State* S = nullptr;
// Vor init() gesetzte Wünsche werden gemerkt.
float gSfxVol = 1.f, gMusicVol = .7f;
int gTrack = -1;

void musicCallback(void* data, unsigned int frames) {
    int16_t* out = static_cast<int16_t*>(data);
    std::memset(out, 0, frames * 2 * sizeof(int16_t));
    State* st = S;
    if (!st) return;
    const int want = st->want.load(std::memory_order_relaxed);
    const float wantInt = st->intensity.load(std::memory_order_relaxed);
    const float wantVol = st->musicVol.load(std::memory_order_relaxed);
    const float fadeStep = 1.f / (2.f * MR);
    const float intStep = 1.f / (1.5f * MR);
    bool ready[NTRACK];
    for (int t = 0; t < NTRACK; ++t) ready[t] = st->track[t].ready.load(std::memory_order_acquire);
    // Solange das Wunschstück noch gerechnet wird, läuft das alte weiter.
    const bool wantReady = want < 0 || ready[want];

    for (unsigned int i = 0; i < frames; ++i) {
        st->curInt += std::clamp(wantInt - st->curInt, -intStep, intStep);
        st->curVol += std::clamp(wantVol - st->curVol, -1.f / (.05f * MR), 1.f / (.05f * MR));
        float l = 0.f, r = 0.f;
        for (int t = 0; t < NTRACK; ++t) {
            if (!ready[t]) continue;
            const float target = (wantReady && t == want) ? 1.f : (wantReady ? 0.f : st->gain[t]);
            st->gain[t] += std::clamp(target - st->gain[t], -fadeStep, fadeStep);
            if (st->gain[t] <= 0.f) {
                st->pos[t] = 0;  // beim nächsten Einblenden von vorn
                continue;
            }
            const Track& tr = st->track[t];
            const size_t p = st->pos[t];
            const float g = std::sin(st->gain[t] * 1.5708f);  // gleiche Leistung beim Überblenden
            const float d = st->curInt * static_cast<float>(tr.drums[p]);
            l += g * (static_cast<float>(tr.main[2 * p]) + d);
            r += g * (static_cast<float>(tr.main[2 * p + 1]) + d);
            st->pos[t] = p + 1 < tr.drums.size() ? p + 1 : 0;
        }
        out[2 * i] = static_cast<int16_t>(std::clamp(l * st->curVol, -32767.f, 32767.f));
        out[2 * i + 1] = static_cast<int16_t>(std::clamp(r * st->curVol, -32767.f, 32767.f));
    }
}

std::vector<int16_t> toPcm(const Buf& b) {
    std::vector<int16_t> p(b.size());
    for (size_t i = 0; i < b.size(); ++i) p[i] = static_cast<int16_t>(std::lround(std::clamp(b[i], -1.f, 1.f) * 32767.f));
    return p;
}

// Alle Effekte parallel rechnen (nur Puffer, keine raylib-Aufrufe).
std::vector<std::vector<int16_t>> renderAllSfx() {
    std::vector<std::vector<int16_t>> all(static_cast<size_t>(NSFX * NVAR));
    std::atomic<int> next{0};
    auto job = [&] {
        for (int i; (i = next.fetch_add(1)) < NSFX * NVAR;)
            all[static_cast<size_t>(i)] = toPcm(renderSfx(static_cast<Sfx>(i / NVAR), i % NVAR));
    };
    const unsigned hw = std::clamp(std::thread::hardware_concurrency(), 1u, 8u);
    std::vector<std::thread> pool;
    for (unsigned k = 1; k < hw; ++k) pool.emplace_back(job);
    job();
    for (auto& t : pool) t.join();
    return all;
}

bool writeWav(const std::string& path, const int16_t* data, size_t samples, int rate, int channels) {
    FILE* f = std::fopen(path.c_str(), "wb");
    if (!f) return false;
    const uint32_t bytes = static_cast<uint32_t>(samples * 2);
    auto u32 = [f](uint32_t v) { std::fwrite(&v, 4, 1, f); };  // Ziel ist little-endian
    auto u16 = [f](uint16_t v) { std::fwrite(&v, 2, 1, f); };
    std::fwrite("RIFF", 1, 4, f); u32(36 + bytes); std::fwrite("WAVEfmt ", 1, 8, f);
    u32(16); u16(1); u16(static_cast<uint16_t>(channels)); u32(static_cast<uint32_t>(rate));
    u32(static_cast<uint32_t>(rate * channels * 2)); u16(static_cast<uint16_t>(channels * 2)); u16(16);
    std::fwrite("data", 1, 4, f); u32(bytes);
    const bool ok = std::fwrite(data, 2, samples, f) == samples;
    return std::fclose(f) == 0 && ok;
}

double nowSec() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

}  // namespace

void init() {
    if (S) return;
    const bool had = IsAudioDeviceReady();
    if (!had) InitAudioDevice();
    if (!IsAudioDeviceReady()) return;  // kein Gerät: alles bleibt still

    State* st = new State();
    st->device = true;
    st->ownDevice = !had;
    st->sfxVol = gSfxVol;
    st->musicVol = gMusicVol;
    st->curVol = gMusicVol;
    st->want = gTrack;

    auto pcm = renderAllSfx();
    for (int i = 0; i < NSFX; ++i) {
        Voice& v = st->voice[i];
        v.ok = true;
        for (int k = 0; k < NVAR; ++k) {
            auto& p = pcm[static_cast<size_t>(i * NVAR + k)];
            Wave w{static_cast<unsigned int>(p.size()), SR, 16, 1, p.data()};
            v.s[k][0] = LoadSoundFromWave(w);
            if (!IsSoundValid(v.s[k][0])) v.ok = false;
            for (int a = 1; a < NVOICE; ++a) v.s[k][a] = v.ok ? LoadSoundAlias(v.s[k][0]) : Sound{};
            p.clear();
            p.shrink_to_fit();
        }
    }

    S = st;
    st->stream = LoadAudioStream(MR, 16, 2);
    st->streamOk = IsAudioStreamValid(st->stream);
    if (st->streamOk) {
        SetAudioStreamCallback(st->stream, musicCallback);
        PlayAudioStream(st->stream);
    }
    st->worker = std::thread([st] {
        // Gewünschtes Stück (sonst Menü) zuerst
        const int first = std::max(0, st->want.load());
        for (int k = 0; k < NTRACK && !st->cancel.load(); ++k) {
            const int i = k == 0 ? first : (k <= first ? k - 1 : k);
            composeTrack(i, st->track[i], &st->cancel);
            if (!st->cancel.load()) st->track[i].ready.store(true, std::memory_order_release);
        }
    });
}

void shutdown() {
    State* st = S;
    if (!st) return;
    st->cancel = true;
    if (st->streamOk) {
        StopAudioStream(st->stream);
        UnloadAudioStream(st->stream);  // danach läuft der Callback nicht mehr
    }
    if (st->worker.joinable()) st->worker.join();
    for (Voice& v : st->voice) {
        for (int k = 0; k < NVAR; ++k) {
            if (!IsSoundValid(v.s[k][0])) continue;
            if (v.ok)
                for (int a = 1; a < NVOICE; ++a) UnloadSoundAlias(v.s[k][a]);
            UnloadSound(v.s[k][0]);
        }
    }
    const bool own = st->ownDevice;
    S = nullptr;
    delete st;
    if (own) CloseAudioDevice();
}

void update(float dt) {
    // Nachfüllen und Überblenden erledigt der Audio-Callback unabhängig vom Bildtakt.
    (void)dt;
}

void play(Sfx s, float vol, float pan) {
    State* st = S;
    const int i = static_cast<int>(s);
    if (!st || i < 0 || i >= NSFX) return;
    Voice& v = st->voice[i];
    const float level = std::clamp(vol, 0.f, 1.f) * st->sfxVol;
    if (!v.ok || !(level > 0.f)) return;
    const double now = nowSec();
    if (v.lastPlay >= 0 && now - v.lastPlay < .040) return;  // Ratenbegrenzung
    v.lastPlay = now;

    int var = static_cast<int>(st->rng.uni() * NVAR) % NVAR;
    if (var == v.lastVar) var = (var + 1) % NVAR;
    v.lastVar = var;
    // freie Stimme suchen, sonst die älteste neu anschlagen
    int a = v.next[var];
    for (int k = 0; k < NVOICE; ++k) {
        const int c = (v.next[var] + k) % NVOICE;
        if (!IsSoundPlaying(v.s[var][c])) { a = c; break; }
    }
    v.next[var] = (a + 1) % NVOICE;
    Sound snd = v.s[var][a];
    const bool tonal = s == Sfx::Complete || s == Sfx::Trained || s == Sfx::Research || s == Sfx::AgeUp ||
                       s == Sfx::Victory || s == Sfx::Defeat;  // Fanfaren nicht verstimmen
    SetSoundVolume(snd, level);
    SetSoundPitch(snd, tonal ? 1.f : st->rng.range(.95f, 1.05f));
    // raylib 5.5 mischt mit pan = Anteil links; unsere Schnittstelle: 0 = links.
    SetSoundPan(snd, 1.f - std::clamp(pan, 0.f, 1.f));
    PlaySound(snd);
}

void setMusic(int track) {
    gTrack = track >= 0 && track < NTRACK ? track : -1;
    if (S) S->want = gTrack;
}

void setIntensity(float battle) {
    if (S) S->intensity = battle > 0.f ? std::min(battle, 1.f) : 0.f;
}

void setVolumes(float sfx, float music) {
    gSfxVol = sfx > 0.f ? std::min(sfx, 1.f) : 0.f;
    gMusicVol = music > 0.f ? std::min(music, 1.f) : 0.f;
    if (S) {
        S->sfxVol = gSfxVol;
        S->musicVol = gMusicVol;
    }
}

bool renderToWav(const char* dir) {
    if (!dir) return false;
    const std::string base = std::string(dir) + "/";
    bool ok = true;
    const auto pcm = renderAllSfx();
    for (int i = 0; i < NSFX * NVAR; ++i) {
        const auto& p = pcm[static_cast<size_t>(i)];
        ok = writeWav(base + "sfx_" + SFX_NAME[i / NVAR] + "_" + std::to_string(i % NVAR) + ".wav", p.data(), p.size(), SR, 1) && ok;
    }
    static const char* const TN[NTRACK] = {"menu", "rom", "wikinger", "japan", "mongolen", "azteken"};
    for (int i = 0; i < NTRACK; ++i) {
        Track t;
        composeTrack(i, t, nullptr);
        ok = writeWav(base + "music_" + std::to_string(i) + "_" + TN[i] + ".wav", t.main.data(), t.main.size(), MR, 2) && ok;
        ok = writeWav(base + "music_" + std::to_string(i) + "_" + TN[i] + "_drums.wav", t.drums.data(), t.drums.size(), MR, 1) && ok;
    }
    return ok;
}

}  // namespace audio
