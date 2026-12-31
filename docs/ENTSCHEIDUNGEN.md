# Entscheidungen

- **Simulation getrennt von der Darstellung.** `src/sim` kennt weder raylib noch Uhr. 20 Schritte je Sekunde, Festkomma mit 1024 Einheiten je Kachel. Spieler, KI und Geheimcodes wirken nur über `World::issue(Command)`. Gleicher Seed und gleiche Befehle ergeben denselben Verlauf.
- **Eine Beschreibung für Speichern, Laden und Prüfsumme** (`save.inl`). Spielstände kann man weitergeben, deshalb prüft der Lader jede Zahl und liest Listen elementweise mit Obergrenze. Eine gefälschte Länge belegt so keinen Speicher.
- **Regeln und KI in JavaScript** (quickjs-ng). Die KI läuft einmal je Spielsekunde, sieht nur Aufgedecktes und führt ein Gedächtnis, das mitgespeichert wird.
- **Fünf Stufen je Gegner.** Sie unterscheiden sich in Größe der Wirtschaft, Denktakt, Forschung und Angriffsrhythmus. Nur Legendär sammelt 25 % schneller, weil der Auftrag unterhalb der höchsten Stufe keine Vorteile erlaubt.
- **Geheimcodes im Kern statt in der Oberfläche.** So bleiben Partien reproduzierbar und Schalter überstehen das Speichern. Der Kern lehnt Codes von Computerspielern ab und wertet Schalter bei ihnen nie aus. Mit Codes gewonnene Missionen zählen für die Kampagne, der Endbildschirm vermerkt sie.
- **Darstellung mit Filament (Metal).** Filament 1.82 (Apache 2.0) zeichnet die Welt in einen gemeinsamen Bildspeicher, das Fenster von raylib zeigt ihn an und legt die Oberfläche darüber. Drei Bilder sind im Umlauf: eins wird gezeigt, eins ist in Arbeit, eins steht an. Ohne das dritte lief die Grafikkarte zwischendurch leer, taktete herunter und kam in der Schlacht auf 45 statt 60 Bilder/s. Mausklicks rechnen mit der Kamera des gezeigten Bildes. Der alte OpenGL-Weg bleibt über `--alt` erreichbar, springt ein, wenn Metal fehlt, und zeichnet weiter die Symbole.
- **Alter Weg: eigener OpenGL-3.3-Renderer.** raylib liefert Fenster, Eingabe und 2D. Bei Auflösung „Automatisch" sinkt die Renderauflösung schrittweise, wenn die Bildzeit über 18,5 ms steigt.
- **Schrift ImperiaSans** ist Alegreya Sans mit Versalziffern unter neuem Namen (OFL, Lizenz in `assets/fonts`, Skript `tools/schrift.py`).
- **Fernsteuerung für Prüfungen.** `--play datei` bedient dieselben Wege wie Maus und Tastatur, mit festem Zeitschritt.
- **Befestigung als kleinster Schnitt.** `World::planWall` legt zuerst Tore an Stellen, die auf offenes Gelände führen, und schließt den Ring dann mit möglichst wenigen Stücken. Wald, Wasser und Fels zählen als Mauer. Ringe, die einem Nachbarn den einzigen Weg nehmen, werden verworfen.
- **Die KI wägt ab.** Sie merkt sich gesehene Truppen, vergleicht Kampfkraft und wird mit der Wartezeit mutiger, damit keine Partie einfriert. Bei deutlicher Überlegenheit greift sie jederzeit an.
- **Wetter wirkt im Kern.** Windrichtung und Blitz kommen aus dem Zufallsgenerator der Partie und werden gespeichert, Partien bleiben also reproduzierbar.
- **Neue Vorkommen statt endloser Vorräte.** So enden lange Partien nicht im Stillstand, und Kundschafter behalten eine Aufgabe.

## Völker, Veteranen und Mauerposten

- **Ungleiche Völker:** Eigene Einheiten allein machten die Völker nicht verschieden genug. Deshalb kann ein Volk jetzt gemeinsame Einheiten und Technologien entbehren (`lacks`), eigene Preise haben (`costs`), Beute machen (`loot`) und Mauern besetzen (`wallPosts`). Alles steht in `data/factions/*.js`, nichts im Programmkern.
- **Veteranen:** Drei Ränge wie in Command & Conquer. Sie belohnen, Truppen am Leben zu lassen, und die Boni bleiben mit 10 % je Stufe klein genug, um kein Spiel allein zu entscheiden.
- **Mauerposten:** Nur Rom besetzt Mauern und Palisaden, je Stück ein Schütze. Sind mehr geschickt als Platz ist, suchen sie sich selbst das nächste freie Stück.
- **Wandervolk:** Ein abgebautes Gebäude wird zu einer Einheit, die es als Ladung trägt. Zustand und Platz in der Bevölkerungsgrenze wandern mit, und der Abriss einer noch aufbauenden Jurte erstattet nichts. So ist der Umzug umsonst, aber keine Geldquelle.
- **Reitschuss ist Volkssache:** Nur Mongolen schießen beim Reiten. Dafür laden sie ein Viertel langsamer nach und werden zwischen Bäumen gebremst.
- **Gunst ist ein Zähler, kein fünfter Rohstoff:** Man kann sie nicht sammeln, handeln oder lagern, nur erkämpfen. So belohnt sie Angriffe, ohne die Wirtschaft aller Völker umzubauen.
- **Segen gelten für das ganze Volk und laufen ab.** Ein einziger Knopf mit klarem Zeitpunkt spielt sich besser als viele kleine Dauerboni.
- **Azteken behalten die Ramme.** Ohne sie kämen sie an keiner Steinmauer vorbei. Dafür fehlen ihnen Katapulte ganz.
- **Atlatl gegen Reiter:** Reines Fußvolk verlor gegen Reiterschützen fast jede Partie. Deshalb trifft der Speer nicht nur Metall, sondern auch Reiter härter.
- **Chinampas liegen an Land, nah am Ufer.** Bauten im Wasser hätten Wegsuche und Brücken durcheinandergebracht.
