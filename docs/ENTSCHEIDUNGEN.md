# Entscheidungen

- **Simulation getrennt von der Darstellung.** `src/sim` kennt weder raylib noch Uhr. 20 Schritte je Sekunde, Festkomma mit 1024 Einheiten je Kachel. Spieler, KI und Geheimcodes wirken nur über `World::issue(Command)`. Gleicher Seed und gleiche Befehle ergeben denselben Verlauf.
- **Eine Beschreibung für Speichern, Laden und Prüfsumme** (`save.inl`). Spielstände kann man weitergeben, deshalb prüft der Lader jede Zahl und liest Listen elementweise mit Obergrenze. Eine gefälschte Länge belegt so keinen Speicher.
- **Regeln und KI in JavaScript** (quickjs-ng). Die KI läuft einmal je Spielsekunde, sieht nur Aufgedecktes und führt ein Gedächtnis, das mitgespeichert wird.
- **Fünf Stufen je Gegner.** Sie unterscheiden sich in Größe der Wirtschaft, Denktakt, Forschung und Angriffsrhythmus. Nur Legendär sammelt 25 % schneller, weil der Auftrag unterhalb der höchsten Stufe keine Vorteile erlaubt.
- **Geheimcodes im Kern statt in der Oberfläche.** So bleiben Partien reproduzierbar und Schalter überstehen das Speichern. Der Kern lehnt Codes von Computerspielern ab und wertet Schalter bei ihnen nie aus. Mit Codes gewonnene Missionen zählen für die Kampagne, der Endbildschirm vermerkt sie.
- **Eigener OpenGL-3.3-Renderer.** raylib liefert Fenster, Eingabe und 2D. Bei Auflösung „Automatisch" sinkt die Renderauflösung schrittweise, wenn die Bildzeit über 18,5 ms steigt.
- **Schrift ImperiaSans** ist Alegreya Sans mit Versalziffern unter neuem Namen (OFL, Lizenz in `assets/fonts`, Skript `tools/schrift.py`).
- **Fernsteuerung für Prüfungen.** `--play datei` bedient dieselben Wege wie Maus und Tastatur, mit festem Zeitschritt.
