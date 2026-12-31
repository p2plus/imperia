"""Eigene, nahtlos kachelbare Oberflächen: Farbe (um 0,5 herum) + Verdeckung, Normale + Rauheit + Höhe. Aufruf über Blender, weil dort numpy steckt.
   Blender -b --factory-startup -P blender/textures.py -- <zieldatei> [vorschau.png]"""
import sys
import numpy as np
N = 1024
R = np.random.default_rng(7)
Y, X = np.mgrid[0:N, 0:N] / N


def norm(a): a = a - a.min(); return a / max(a.max(), 1e-9)


def noise(beta, lo=1, hi=N, sx=1.0, sy=1.0, seed=0):
    """periodisches Rauschen über das Spektrum; sx, sy strecken es"""
    g = np.random.default_rng(seed); fx = np.fft.fftfreq(N) * N * sx; fy = np.fft.fftfreq(N)[:, None] * N * sy; f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1
    s = np.fft.fft2(g.standard_normal((N, N))) * np.where((f >= lo) & (f <= hi), f ** -beta, 0); a = np.real(np.fft.ifft2(s)); a = (a - a.mean()) / a.std(); return np.clip(a * .2 + .5, 0, 1)


def cells(n, m=None, seed=0, jitter=.9):
    """Zellmuster: Abstand zum nächsten und übernächsten Punkt, Kennzahl der Zelle"""
    m = m or n; g = np.random.default_rng(seed); px, py, idn = g.random((m, n)) * jitter, g.random((m, n)) * jitter, g.random((m, n)); u, v = X * n, Y * m; cx, cy = u.astype(int), v.astype(int)
    f1 = np.full((N, N), 9.); f2 = f1.copy(); who = np.zeros((N, N))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            a, b = (cx + dx) % n, (cy + dy) % m; d = np.hypot(cx + dx + px[b, a] - u, cy + dy + py[b, a] - v); near = d < f1; f2 = np.where(near, f1, np.minimum(f2, d)); who = np.where(near, idn[b, a], who); f1 = np.where(near, d, f1)
    return f1, f2, who


def strokes(n, length, width, spread=np.pi, angle=0., bend=.5, seed=0):
    """Halme: Höhe und Kennzahl des obersten Halms"""
    g = np.random.default_rng(seed); h = np.zeros(N * N); who = np.zeros(N * N); k = int(length * N); t = np.linspace(0, 1, k)
    for part in range(12):
        c = n // 12; x0, y0, a = g.random((c, 1)), g.random((c, 1)), angle + (g.random((c, 1)) * 2 - 1) * spread; a = a + (g.random((c, 1)) - .5) * bend * t; ln = length * (.6 + .8 * g.random((c, 1))); top = .25 + .75 * (part + g.random((c, 1))) / 12; idn = np.broadcast_to(g.random((c, 1)), (c, k)).ravel()
        x = x0 + np.cumsum(np.cos(a), 1) * ln / k; y = y0 + np.cumsum(np.sin(a), 1) * ln / k; w = int(max(1, width * N))
        for o in range(-w, w + 1):
            q = ((np.round((y + np.cos(a) * o / N) * N).astype(int) % N) * N + np.round((x - np.sin(a) * o / N) * N).astype(int) % N).ravel(); v = (top * (.55 + .45 * t) * (1 - .55 * (o / (w + .5)) ** 2) * (1 - (t ** 6) * .5)).ravel(); up = v > h[q]; h[q[up]] = v[up]; who[q[up]] = idn[up]
    return h.reshape(N, N), who.reshape(N, N)


def smooth(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def blur(a, r): f = np.fft.fftfreq(N) * N; g = np.exp(-(f[None, :] ** 2 + f[:, None] ** 2) * (r / N) ** 2 * 20); return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def pack(col, h, rough, depth):
    """depth: Höhe in Kachelbreiten"""
    h = norm(h); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * N * depth; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * N * depth; l = np.sqrt(gx * gx + gy * gy + 1)
    ao = np.clip(1 - np.clip(blur(h, 10) - h, 0, 1) * 2.6 - np.clip(blur(h, 40) - h, 0, 1) * 1.1, .12, 1); by = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    c = np.stack([np.broadcast_to(np.asarray(q, dtype=float), (N, N)) for q in col]); c = c * (.5 / c.mean())
    return np.dstack([by(c[0]), by(c[1]), by(c[2]), by(ao)]), np.dstack([by(-gx / l * .5 + .5), by(-gy / l * .5 + .5), by(np.broadcast_to(rough, (N, N))), by(h)])


def tint(v, warm): return v * (1 + warm * .5), v, v * (1 - warm * .6)


def grass():
    h, w = strokes(26000, .055, .0016, seed=1); d, _ = strokes(3000, .05, .0014, seed=2); m = noise(1.4, 2, 40, seed=3); v = .22 + .62 * h * (.75 + .5 * w); dry = smooth(w, .82, .95) * .5 + smooth(m, .6, .85) * .25; return pack((v * (1 + dry * .55), v * (1 + dry * .12), v * (1 - dry * .35)), blur(h, 1.2) + m * .25, .74 + .2 * (1 - h), .010)
def soil():
    f = noise(1.5, 2, seed=11); g = noise(.6, 60, seed=12); a, b, w = cells(26, seed=13); stone = smooth(.30 * (.4 + w), 0, .12) * smooth(a, .34 * w + .05, .22 * w) * (w > .55); c1, c2, _ = cells(7, seed=14); crack = smooth(c2 - c1 + noise(1.2, 8, seed=15) * .2 - .1, .0, .05); h = f * .6 + g * .18 + stone * .45 + crack * .10; v = .30 + .35 * f + .18 * g + stone * (.02 + .14 * w); return pack(tint(v * (.72 + .28 * crack), .12 * (1 - stone)), h, .92 - .2 * stone, .03)
def masonry():
    rows = 8; v = Y * rows; r = v.astype(int); wob = (noise(1.6, 2, 30, seed=21) - .5) * .05; g = np.random.default_rng(22); n = 5; off = g.random(rows); cut = (np.arange(n)[None] + g.random((rows, n)) * .45) / n; u = (X + off[r % rows]) % 1; e = np.full((N, N), 9.); idx = np.zeros((N, N), int)
    for k in range(n): d = (u - cut[r % rows, k] + wob * .4) % 1; e = np.minimum(e, np.minimum(d, 1 - d)); idx = np.where(u >= cut[r % rows, k], k, idx)
    fy = v % 1; ed = np.minimum(e * rows * .9, np.minimum(fy, 1 - fy) + wob); top = smooth(ed, .035, .14); tone = g.random((rows, n + 1))[r % rows, idx]; chip = noise(1.3, 6, seed=23); pit = noise(.5, 80, seed=24); h = top * (.72 + .22 * tone) + chip * .20 * top + pit * .07; v = (.34 + .30 * tone + .26 * chip + .10 * pit) * (.45 + .55 * top); return pack(tint(v, .10 * (tone - .3)), h, .86 - .1 * top, .022)
def planks():
    n = 6; u = X * n; k = u.astype(int); g = np.random.default_rng(31); tone = g.random(n)[k]; sh = (g.random(n) * N).astype(int)[k]; yy = (np.arange(N)[:, None] + sh) % N; gr = noise(1.1, 3, seed=32, sx=.5, sy=9.); fine = noise(.5, 30, seed=33, sx=.4, sy=12.); grain = gr[yy, np.arange(N)[None]] * .6 + fine[yy, np.arange(N)[None]] * .4; f = u % 1; ed = smooth(np.minimum(f, 1 - f), .012, .06); joint = (Y + g.random(n)[k]) % 1; ed = ed * smooth(np.minimum(joint, 1 - joint), .001, .006)
    nail = np.zeros((N, N))
    for dy in (.018, .982): nail = np.maximum(nail, smooth(np.hypot((np.abs(f - .5) - .28) / n, joint - dy), .006, .0035))
    h = ed * (.65 + .1 * tone) + grain * .30 - nail * .1; v = (.28 + .26 * tone + .55 * (grain - .25)) * (.35 + .65 * ed) * (1 - .6 * nail); return pack(tint(v, .10 * tone), h, .82 - .15 * grain, .014)
def tiles():
    n, m = 8, 8; v = Y * m; r = v.astype(int); u = X * n + .0 * (r % 2); k = u.astype(int) % n; g = np.random.default_rng(41); tone = g.random((m, n))[r % m, k]; f = u % 1; fy = v % 1; arch = np.sqrt(np.clip(1 - ((f - .5) * 2) ** 2, 0, 1)); lap = 1 - fy * .55; grit = noise(1.2, 12, seed=42); moss = smooth(noise(1.6, 2, 60, seed=43), .60, .78)
    h = arch * .62 + (1 - fy) * .34 + grit * .06; edge = smooth(fy, .0, .05) * smooth(arch, .12, .42); v = (.48 + .11 * tone + .25 * (grit - .5)) * (.40 + .60 * edge) * (1 - moss * .16); return pack((v * (1 + .10 * tone), v * (1 + moss * .08), v * (1 - .05 * tone)), h, .74 + .2 * moss, .040)
def thatch():
    h, w = strokes(15000, .16, .0018, spread=.16, angle=np.pi / 2, bend=.1, seed=51); lay = (Y * 5) % 1; h2 = h * .6 + (1 - lay) * .4; v = (.26 + .50 * h * (.6 + .8 * w)) * (.55 + .45 * smooth(lay, 0, .16)); return pack(tint(v, .16 * w), h2, .95, .03)
def plaster():
    f = noise(1.7, 1, seed=61); g = noise(.7, 40, seed=62); tr = noise(1.0, 5, seed=63, sx=1., sy=1.6); a, b, _ = cells(4, seed=64); crack = smooth(b - a + (noise(1.1, 6, seed=65) - .5) * .28, .0, .016); some = smooth(noise(1.8, 1, 6, seed=66), .5, .62); crack = 1 - (1 - crack) * some; run = noise(1.5, 2, seed=67, sx=1., sy=9.); h = f * .3 + g * .25 + tr * .30 + crack * .25; v = (.66 + .16 * (f - .5) + .14 * (g - .5) - .14 * smooth(run, .55, .85)) * (.55 + .45 * crack); return pack(tint(v, .06 * (1 - f)), h, .90, .010)
def bark():
    a, b, w = cells(9, 4, seed=71); q = noise(1.3, 4, seed=72, sx=1., sy=3.5); rid = smooth(b - a + (q - .5) * .5, .02, .5); g = noise(.8, 30, seed=73, sx=.6, sy=7.); h = rid * .7 + q * .3 + g * .18; v = .20 + .42 * rid + .25 * g; return pack(tint(v, .08 * w), h, .93, .045)
def rock():
    f = noise(1.6, 1, seed=81); a, b, w = cells(5, seed=82); a2, b2, w2 = cells(13, seed=83); lay = np.abs(((Y * 7 + (f - .5) * 3.2) % 1) - .5) * 2; crk = smooth(b - a, .0, .09) * (.6 + .4 * smooth(b2 - a2, .0, .08)); g = noise(.8, 25, seed=84); h = f * .5 + w * .18 + w2 * .08 + lay * .12 + crk * .12 + g * .14; v = (.32 + .34 * f + .10 * w + .16 * lay + .22 * (g - .5)) * (.78 + .22 * crk); lich = smooth(noise(1.4, 3, 80, seed=85), .66, .76); return pack((v * (1 + .03 * lich), v * (1 + .06 * lich), v * (1 - .06 * lich)), h, .84 + .1 * lich, .055)
def cloth():
    n = 90; a, b = np.sin(X * n * 2 * np.pi), np.sin(Y * n * 2 * np.pi); over = ((X * n).astype(int) + (Y * n).astype(int)) % 2; wv = np.where(over, np.abs(a), np.abs(b)); f = noise(1.7, 1, 12, seed=91); h = wv * .35 + f * .8; v = .52 + .16 * (wv - .5) + .22 * (f - .5); return pack((v, v, v), h, .93, .012)
def metal():
    s, w = strokes(2600, .10, .0008, bend=.05, seed=101); a, _, _ = cells(16, seed=102); ham = 1 - smooth(a, .0, .8); f = noise(1.5, 2, seed=103); h = ham * .5 + f * .3 - s * .08; v = .60 + .12 * ham + .16 * (f - .5) - .10 * s; return pack((v, v, v), h, .30 + .28 * f + .12 * s, .010)
def gravel():
    a, b, w = cells(15, seed=111); a2, b2, w2 = cells(34, seed=112); big = smooth(b - a, .02, .55) ** .7; sm = smooth(b2 - a2, .02, .55) ** .7; f = noise(1.2, 8, seed=113); use = w > .35; h = np.where(use, big * (.55 + .4 * w), sm * .35) + f * .10; v = np.where(use, (.36 + .20 * w) * (.70 + .30 * big), (.34 + .16 * w2) * (.74 + .26 * sm)) + .16 * (f - .5); return pack(tint(v, .08), h, .85, .034)


def leaf():
    """Zweig mit Blättern, Maske im Alphakanal; unten links ein voller Fleck für das dunkle Innere der Krone"""
    img = np.zeros((N, N, 4)); img[..., :3] = .4; g = np.random.default_rng(5); order = []
    for t in np.linspace(.0, 1, 34):
        for s in (-1, 1): order.append((.5 + s * .015, .10 + t * .68, np.pi / 2 - s * (1.12 - .55 * t) + g.normal() * .24, .112 * (1 - .35 * abs(t - .35) - .25 * t)))
    order.append((.5, .78, np.pi / 2, .19)); order = [order[i] for i in g.permutation(len(order))]
    stem = smooth(np.abs(X - .5 - np.sin(Y * 5) * .008), .007, .004) * (Y > .02) * (Y < .82); img[stem > .5] = (.34, .25, .15, 1)
    for x, y, a, l in order:
        dx, dy = X - x, Y - y; u = (dx * np.cos(a) + dy * np.sin(a)) / l; v = (-dx * np.sin(a) + dy * np.cos(a)) / l; w = .30 * np.sin(np.clip(u, 0, 1) ** .75 * np.pi) ** .8 * (1 + .07 * np.sin(u * 46)); m = (u > 0) & (u < 1) & (np.abs(v) < w); vein = np.minimum(np.abs(v) * 26, np.abs(((u - np.abs(v) * .9) * 9) % 1 - .5) * 5); tone = (.50 + g.random() * .26) * (.72 + .28 * np.clip(vein, 0, 1)) * (.82 + .30 * np.clip(np.abs(v) / np.maximum(w, 1e-3), 0, 1)) * (.8 + .25 * u); warm = g.random() * .16
        img[m] = np.stack([tone * (.95 + warm), tone, tone * (.80 - warm), np.ones_like(tone)], -1)[m]
    img[:24, :24] = (.5, .5, .5, 1); return (np.clip(img, 0, 1) * 255).astype(np.uint8)


out = sys.argv[sys.argv.index("--") + 1:]; layers = [f() for f in (grass, soil, masonry, planks, tiles, thatch, plaster, bark, rock, cloth, metal, gravel)]; lf = leaf()
if out[0].endswith(".bin"):   # roh, für die Vorschau unter tools/enginevergleich
    with open(out[0], "wb") as f:
        np.array([N, len(layers)], np.uint32).tofile(f)
        for c, _ in layers: c.tofile(f)
        for _, n in layers: n.tofile(f)
        lf.tofile(f)
else:   # Ordner fürs Spiel: Farbe, Relief mit Rauheit und (Verschattung, Höhe) je Schicht als JPEG, das Laub als PNG
    import bpy, os
    os.makedirs(out[0], exist_ok=True)
    def save(name, a, fmt):
        a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]) if a.shape[2] == 3 else a
        b = bpy.data.images.new(name, N, N, alpha=True); b.colorspace_settings.name = "Non-Color"; b.alpha_mode = "CHANNEL_PACKED"; b.pixels.foreach_set((a[::-1] / 255.).astype(np.float32).ravel()); b.file_format = fmt; b.save(filepath=os.path.join(out[0], name), quality=88)
    for i, (c, n) in enumerate(layers):
        save(f"farbe{i:02}.jpg", c[..., :3], "JPEG"); save(f"form{i:02}.jpg", n[..., :3], "JPEG"); save(f"tiefe{i:02}.jpg", np.dstack([c[..., 3], n[..., 3], n[..., 3]]), "JPEG")
    save("blatt.png", lf, "PNG")
if len(out) > 1:
    import bpy
    s = 340; row = lambda q: np.concatenate(q, 1); im = np.concatenate([row([layers[i][0][::3, ::3, :3][:s, :s] for i in range(a, a + 6)]) for a in (0, 6)] + [row([layers[i][1][::3, ::3, :3][:s, :s] for i in range(a, a + 6)]) for a in (0, 6)]); im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]) / 255.; b = bpy.data.images.new("v", im.shape[1], im.shape[0]); b.pixels = im[::-1].astype(np.float32).ravel(); b.filepath_raw = out[1]; b.file_format = "PNG"; b.save()
print("Texturen:", len(layers) + 1)
