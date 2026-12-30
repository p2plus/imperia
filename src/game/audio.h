#pragma once
// Ton: alles wird beim Start im Code erzeugt (keine Audiodateien). Nutzt nur raylib-Audio.
#include <cstdint>
namespace audio {
enum class Sfx : uint8_t {
  Click, Hover, Error, Select, SelectMil, Order, AttackOrder,           // Oberfläche (kurz, dezent)
  Chop, Mine, Farm, Hunt, Hammer, Deposit,                              // Arbeit
  Sword, SwordShield, Arrow, ArrowHit, Catapult, BoulderHit, RamHit,    // Kampf
  DeathMan, DeathHorse, Collapse, Fire,                                 // Verluste
  Place, Complete, Trained, Research, AgeUp, Alarm, Victory, Defeat,    // Meldungen
  Gate, Birds, COUNT };
void init();                                        // Audiogerät öffnen, alle Klänge erzeugen (< 1.5 s; Musik darf im Hintergrund-Thread fertig werden)
void shutdown();
void update(float dt);                              // je Bild: Musik nachfüllen, Überblenden
void play(Sfx s, float vol = 1.f, float pan = .5f); // vol 0..1, pan 0 = links .. 1 = rechts; 3 Varianten je Klang zufällig, Tonhöhe ±5 %
void setMusic(int track);                           // -1 aus, 0 Menü, 1 Römer, 2 Wikinger, 3 Japaner; blendet 2 s über
void setIntensity(float battle);                    // 0 ruhig .. 1 Schlacht: blendet eine Trommelspur dazu
void setVolumes(float sfx, float music);            // 0..1
bool renderToWav(const char* dir);                  // schreibt alle Klänge/Stücke als WAV (Prüfung ohne Lautsprecher, ohne Audiogerät)
}
