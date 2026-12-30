# IMPERIA

Echtzeit-Strategie für macOS: Römer, Wikinger und Japaner, drei Zeitalter, Kampagne und freie Gefechte. Eigene Engine in C++20, Spielregeln und KI in JavaScript, alle Modelle aus Blender-Skripten.

## Bauen

Voraussetzungen: macOS 13 oder neuer, Xcode-Befehlszeilenwerkzeuge (`xcode-select --install`), CMake ab 3.24. Der erste Bau lädt raylib 5.5 und quickjs-ng 0.10.1. Blender wird nur zum Neuerzeugen der Modelle gebraucht.

```
./build.sh                # bauen, Komponententests, dist/Imperia.app
./build.sh --e2e          # zusätzlich die echte App fernsteuern und prüfen
./build.sh --modelle      # vorher alle Modelle mit Blender neu erzeugen
open dist/Imperia.app
```

## Ziel

Vernichte alle Gebäude und Dorfbewohner deiner Gegner. Wer 90 Sekunden lang kein Gebäude besitzt, ist besiegt. In der Kampagne (drei Feldzüge mit je drei Missionen) gelten eigene Ziele.

## Steuerung

Alle Tasten lassen sich unter *Einstellungen → Tastenbelegung* ändern. Das Spiel zeigt die Beschriftung deiner Tastatur an. Unten stehen die Tasten nach ihrer Lage auf einer US-Tastatur.

| Eingabe | Wirkung |
|---|---|
| Linksklick, Rahmen ziehen | Auswählen |
| Doppelklick | Alle sichtbaren desselben Typs |
| Rechtsklick oder Ctrl+Klick | Kontextbefehl: gehen, sammeln, angreifen, bauen, reparieren, abliefern, Sammelpunkt |
| Umschalt | Befehle aneinanderreihen, Auswahl erweitern, fünf Einheiten auf einmal |
| Ctrl oder Befehl + 1–9, 0 | Gruppe festlegen. Ziffer ruft sie auf, zweimal springt hin |
| WASD, Pfeile, zwei Finger, Bildschirmrand | Kamera bewegen |
| Q / E, Drehgeste | Kamera drehen |
| Auf- und Zuziehen, Mausrad | Zoomen |
| R T Y U I / F G H J K / V B N M , | Befehlsfeld unten rechts |
| P, [ und ] | Pause, langsamer, schneller |
| . und / | Nächster untätiger Dorfbewohner, nächste untätige Truppe |
| C, Z, Leertaste | Dorfzentrum, ganzes Heer, letztes Ereignis |
| X | Gebäude beim Platzieren drehen |
| O, L | Technologiebaum, Missionsziele |
| F5 / F9 | Schnell speichern / laden |
| Rücktaste | Auswahl abreißen oder entlassen |
| Eingabetaste | Geheimcode eingeben |
| Esc | Abbrechen, Auswahl aufheben, Menü |

## Computergegner

Im *Schnellen Spiel* wählst du für jeden Gegner Volk und Stufe einzeln, in der Kampagne „Leichter", „Normal" oder „Schwerer".

| Stufe | Verhalten |
|---|---|
| Sehr leicht | Baut langsam, greift spät und mit wenigen Truppen an |
| Leicht | Kleine Wirtschaft, keine Technologien, seltene Angriffe |
| Mittel | Solide Wirtschaft, forscht, kontert deine Truppen |
| Schwer | Volle Wirtschaft, frühe und häufige Angriffe |
| Legendär | Wie Schwer, noch angriffslustiger und mit 25 % schnellerem Sammeln |

Nur Legendär hat einen Vorteil. Alle Stufen sehen nur, was ihre Einheiten sehen, und benutzen dieselben Befehle wie du.

**Zuschauen:** *Schnelles Spiel → KI-Partie ansehen* oder `Imperia.app/Contents/MacOS/Imperia --zuschauen --seed 4711`. Die Kamera folgt dem Geschehen. Wer selbst lenkt, behält sie zehn Sekunden.

## Geheimcodes

Eingabetaste drücken, Code tippen, Eingabetaste. `hilfe` zeigt die Liste im Spiel. Groß- und Kleinschreibung, Leerzeichen und Umlaute sind egal. Codes wirken nur für dich, nie für Gegner oder Verbündete. Der Endbildschirm vermerkt „mit Geheimcodes".

| Code | Wirkung |
|---|---|
| `speisekammer`, `holzweg`, `goldrausch`, `steinreich` | 1000 Nahrung, Holz, Gold, Stein |
| `fuellhorn` | 10 000 von allem |
| `zeitsprung` | Sofort ins nächste Zeitalter |
| `universalgenie` | Alle Technologien deines Volkes |
| `wunderheilung` | Heilt alle Einheiten und Gebäude |
| `donnerwagen` | Ein Schnellfeuer-Katapult |
| `veni vidi vici` | Sofortiger Sieg |
| `blitzbau` (an/aus) | Bauen, Ausbilden und Forschen ohne Wartezeit |
| `fleissig` (an/aus) | Dorfbewohner sammeln fünfmal so schnell |
| `unsterblich` (an/aus) | Dein Volk nimmt keinen Schaden |
| `hammerschlag` (an/aus) | Jeder deiner Treffer ist tödlich |
| `volksfest` (an/aus) | Volle Bevölkerung ohne Häuser |
| `adlerauge` (an/aus) | Deckt die ganze Karte auf |

## Völker

- **Römer:** Baumeister mit schwerer Infanterie. Bauen 30 % schneller, Mauern und Türme sind stärker. Spezialeinheit *Legionär*, Technologie *Testudo*.
- **Wikinger:** früher Druck. Holz 20 % schneller, Infanterie mit 25 % mehr Leben. Spezialeinheit *Berserker* heilt sich selbst, *Plünderei* bringt Gold für zerstörte Gebäude.
- **Japaner:** Präzision und Tempo. Felder und Beeren +5 %, stärkere Bogenschützen. Spezialeinheit *Samurai*, Technologie *Bushido*.

Speere schlagen Reiter, Reiter schlagen Bogenschützen und Belagerung, Bogenschützen schlagen langsame Infanterie, Schwerter schlagen Speere. Rammen und Katapulte brechen Gebäude. Von oben nach unten richten Angriffe mehr Schaden an. Regen, Gewitter, Nebel und Schnee ändern Sicht, Reichweite, Tempo und Ernte.

## Eigene Mods

Lege `.js`-Dateien nach `~/Library/Application Support/Imperia/mods/` und starte das Spiel neu. Sie laden nach den Grunddaten in alphabetischer Reihenfolge. Das Hauptmenü nennt geladene Mods. Ein vollständiges Beispiel steht in `mods/beispiel_spaeher.js`:

```js
unit("scout", { name: "Späher", model: "cavalry", trainAt: "towncenter", age: 1, cost: { food: 80 }, time: 16,
  hp: 45, attack: 3, type: "melee", reload: 1.8, speed: 2.2, los: 11, radius: 0.36, tags: ["cavalry", "military"] });
patch("house", { cost: { wood: 40 } });   // vorhandene Werte ändern
```

Verfügbar sind `unit`, `building`, `tech`, `faction`, `weather`, `patch` und `ai`. Die Dateien in `data/` zeigen alle Felder im Einsatz, `data/ai/ai.js` ist der komplette Computergegner. Entfernungen stehen in Kacheln, Zeiten in Sekunden. Spielstände passen nur zu den Daten, mit denen sie entstanden sind.

## Modelle neu erzeugen

`./build.sh --modelle` erzeugt alle Modelle und das Programmsymbol. Einzeln:

```
blender -b --factory-startup -P blender/generate.py -- --only 'roman_*' --preview build/vorschau
```

Teile, Drehpunkte und Maße beschreibt `blender/MODELLE.md`.

## Prüfen

```
tests/lauf.sh                                        # Komponententests
tests/e2e.sh                                         # Spielabläufe in der echten App
tests/e2e.sh leistung                                # Bildrate
build/release/imperia_headless --cross --seeds 40    # KI gegen KI, alle Paarungen
build/release/imperia_headless --duell 2-3 --seeds 8 # Stufe gegen Stufe
```

Messergebnisse stehen in `docs/messungen/`, Begründungen in `docs/ENTSCHEIDUNGEN.md`.
