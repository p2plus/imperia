# IMPERIA – Anleitung

Echtzeit-Strategie für macOS: Römer, Wikinger, Japaner, Mongolen und Azteken, drei Zeitalter, Kampagne und freie Gefechte. Eigene Engine in C++20, Spielregeln und KI in JavaScript, alle Modelle aus Blender-Skripten.

## Bauen

Voraussetzungen: macOS 13 oder neuer, Xcode-Befehlszeilenwerkzeuge (`xcode-select --install`), CMake ab 3.24. Der erste Bau lädt Filament 1.82, raylib 5.5 und quickjs-ng 0.10.1. Blender wird nur zum Neuerzeugen der Modelle gebraucht.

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
| **R** Patrouille, **T** Gehen, **U** Angriffsbewegung | Obere Reihe bei Soldaten |
| **F** Angriff bei Sichtweite, **G** Verteidigen, **H** Stellung halten, **J** Nicht angreifen, **K** Anhalten | Mittlere Reihe bei Soldaten |
| C, Z, Leertaste | Dorfzentrum, ganzes Heer, letztes Ereignis |
| X | Gebäude beim Platzieren drehen |
| O, L | Technologiebaum, Missionsziele |
| F5 / F9 | Schnell speichern / laden |
| Rücktaste | Auswahl abreißen oder entlassen |
| Eingabetaste | Geheimcode eingeben |
| Esc | Abbrechen, Auswahl aufheben, Menü |

### Haltungen und Patrouille

| Befehl | Wirkung |
|---|---|
| Angriff bei Sichtweite | Greift jeden sichtbaren Feind an, setzt nach und bleibt, wo der Kampf endet |
| Verteidigen | Greift Feinde in der Nähe an und kehrt danach an seinen Platz zurück. So beginnt jede Einheit |
| Stellung halten | Kämpft nur, was in Reichweite kommt |
| Nicht angreifen | Kämpft nur auf Befehl |
| Patrouille | Läuft zwischen hier und dem Ziel hin und her und greift unterwegs an. Mit Umschalt kommen Wegpunkte dazu |

### Tasten wie im Lieblingsspiel

Unter *Einstellungen → Tastenbelegung → Belegung* gibt es drei Vorlagen. Danach lässt sich jede allgemeine Taste weiter ändern.

| | IMPERIA | Age of Empires II | StarCraft II |
|---|---|---|---|
| Befehlsfeld | R T Y U I / F G H J K / V B N M , | Q W E R T / A S D F G / Z X C V B | Anfangsbuchstaben |
| Angriff, Patrouille | U, R | R, Q | A, P |
| Halten, Anhalten | H, K | D, G | H, S |
| Bauen | R, T | Q, W | B, V |
| Kamera | WASD | Pfeiltasten, Bildschirmrand | Pfeiltasten, Bildschirmrand |
| Untätige Dorfbewohner, ganzes Heer | . und Z | . und F2 | F1 und F2 |
| Pause | P | F3 | F3 |
| Letztes Ereignis, Dorfzentrum | Leertaste, C | Leertaste, H | Leertaste, Rücktaste |
| Abreißen, Entlassen | Rücktaste | Rücktaste | Entf (MacBook: fn + Rücktaste) |

## Karten und Brücken

Im *Schnellen Spiel* zeigt die Vorschau genau die Karte, die gespielt wird, mit allen Startplätzen. Gleiche Kartennummer, gleiche Karte.

| Kartentyp | Besonderheit |
|---|---|
| Mischland | Von allem etwas |
| Seenland | Viele Seen, enge Landbrücken |
| Hochland | Pässe und Kuppen, wer oben steht, trifft härter |
| Waldland | Dichter Wald, schmale Wege |
| Steppe | Offenes Land für Reiter |
| Flussland | Flüsse mit Furten, Brücken kürzen Wege ab |
| Stromland | Tiefe Ströme ohne Furt, ohne Brücke kommt niemand hinüber |
| Schatzinsel | Gold und Stein auf einer Insel in der Mitte |
| Seenplatte | Viele Seen, durch Bäche mit Furten verbunden. Alles zu Fuß erreichbar |
| Großer See | Außen herum geht es immer. Zum Gold auf der Inselkette in der Mitte nur mit Brücken |
| Inselreich | Jedes Reich hat seine eigene Insel, ohne Brücken trifft sich niemand |
| Zwillingsstrom | Zwei tiefe Ströme, dazwischen ein Goldstreifen, der niemandem gehört |

- **Bauen:** Dorfbewohner auswählen, *Bauen: Wirtschaft → Brücke*, dann ans Ufer klicken. Gebaut wird immer die ganze Brücke von Ufer zu Ufer, auch über Furt und Sumpf. Ziehen bestimmt die Richtung. Eine zerstörte Lücke schließt du genauso. Ein Stück dauert mit einem Arbeiter 30 Sekunden, mit mehreren geht es schneller.
- **Nutzen:** Auf eigenen und verbündeten Brücken geht es ein Viertel schneller. In einer Furt sind alle langsamer.
- **Gefahr:** Auch Feinde dürfen hinüber. Ein Turm am Brückenkopf lohnt sich, und eine Brücke lässt sich abreißen oder zerstören.
- **Minikarte:** Brücken sind hell eingezeichnet. *Rohstoffe* hebt Gold, Stein und Nahrung hervor, *Truppen* blendet Einheiten ein und aus.

### Bodenarten

| Boden | Wirkung |
|---|---|
| Schwarzerde | Felder bringen 25 % mehr. Jedes Reich hat einen Flecken in der Nähe |
| Heide | Felder bringen 20 % weniger |
| Sumpf | trägt keine Gebäude. Fußvolk und Geschütze versinken darin und gehen außen herum. Reiter kommen nur im Galopp hindurch: Bleiben sie stehen, versinken auch sie. Eine Brücke führt sicher hinüber |
| Geröll | bremst Reiter und Belagerung um ein Viertel, Fußvolk nicht |

Beim Platzieren eines Feldes steht der Bodenertrag oben im Bild. Auf der Minikarte haben alle Bodenarten eigene Farben.

## Einstellungen

| Reiter | Inhalt |
|---|---|
| Grafik | Qualität, Auflösung, Vollbild, Bewegungsunschärfe, VSync, Bildrate, Helligkeit |
| Ton | Klänge, Musik |
| Kamera | Zwei-Finger-Geste, Geschwindigkeit, Bildschirmrand, Zoomrichtung, Erschütterungen |
| Spiel | Anfangstempo, automatisches Speichern, Pause im Hintergrund |
| Anzeige | Größe der Oberfläche, Minikarte, Farben der Reiche, Lebensbalken, Hinweise, Aufblitzen bei Gewitter |
| Tastenbelegung | Alle Tasten |

*Freund und Feind* zeigt dich blau, Verbündete in kühlen und Gegner in warmen Farben. Die letzte Aufstellung im Schnellen Spiel bleibt gespeichert.

## Sprache

Deutsch und Englisch, umschaltbar oben rechts im Hauptmenü oder unter Einstellungen → Anzeige. Beim ersten Start gilt die Systemsprache. Eine weitere Sprache ist eine Datei in `data/lang/`, zum Beispiel `fr.txt`: erste Zeile `@name Français`, danach je Zeile `Deutscher Text => Übersetzung`. `SPRACHE=en tests/e2e.sh` spielt alle Abläufe in der Sprache durch und schreibt fehlende Texte nach `build/tmp/e2e/*.fehlt`.

## Technologiebaum

Hauptmenü → Technologiebaum, in der Partie mit O. Zeilen sind Zeitalter, Spalten sind Entwicklungslinien unter ihrem Gebäude. Lila gehört nur diesem Volk, dunkel mit rotem Kreuz fehlt ihm, grün umrandet hast du schon. Ziehen, Mausrad, zwei Finger oder Pfeiltasten verschieben den Baum. Eingeschaltete Mods erscheinen auch hier.

## Computergegner

Im *Schnellen Spiel* wählst du für jeden Gegner Volk und Stufe einzeln, in der Kampagne „Leichter", „Normal" oder „Schwerer".

| Stufe | Verhalten |
|---|---|
| Sehr leicht | Baut langsam, greift spät und mit wenigen Truppen an |
| Leicht | Kleine Wirtschaft, keine Technologien, seltene Angriffe |
| Mittel | Solide Wirtschaft, forscht, kontert deine Truppen, klärt auf, befestigt sich, sammelt sich vor dem Angriff und zieht sich zurück |
| Schwer | Volle Wirtschaft, frühe und häufige Angriffe |
| Legendär | Wie Schwer, noch angriffslustiger und mit 25 % schnellerem Sammeln |

Nur Legendär hat einen Vorteil. Alle Stufen sehen nur, was ihre Einheiten sehen, und benutzen dieselben Befehle wie du.

**Zuschauen:** *Schnelles Spiel → KI-Partie ansehen* oder `Imperia.app/Contents/MacOS/Imperia --zuschauen --seed 4711`. Mit `--gegner 2` treten drei Reiche an, jedes Volk genau einmal; `--gegner 3` gibt vier Reiche, `--gegner 7` acht, dazu `--buendnis` für zwei Bündnisse. `--groesse 0…4` und `--karte 0…7` wählen die Karte.

Die Regie zeigt Kämpfe, Überfälle und Märsche, ohne die Kamera zu drehen. Sobald du selbst lenkst (Maus, Minikarte, Pfeiltasten), gehört die Kamera dir. Die Eingabetaste oder der Knopf *Regie* schaltet sie wieder ein.

Nicht jeder Gegner mauert sich ein. Rom befestigt sich meistens sofort, die Wikinger selten, Japan nach Lage. Manche warten, bis ihr Lager entdeckt oder angegriffen wurde, manche verzichten ganz. Wächst ein Dorf über seinen Wall hinaus, entsteht ein weiterer Ring und der innere wird abgetragen.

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

Jedes Volk spielt sich anders: eigene Truppen, eigene Preise, eigene Lücken.

| | Römer | Wikinger | Japaner | Mongolen | Azteken |
|---|---|---|---|---|---|
| Spielweise | Einbauen, dann geschlossen vorrücken | Viele, schnell, ständig auf Raubzug | Wenige Meister, jeder zählt | Schießen, ausweichen, weiterziehen | Billiges Fußvolk in Wellen, immer in Bewegung |
| Nur hier | *Legionär*, *Skorpion* (Pfeilgeschütz), Bogenschützen auf allen Mauern | *Berserker*, *Axtwerfer* (ohne Gold) | *Samurai*, *Yabusame* (reitender Schütze) | *Reiterschütze* (schießt in voller Bewegung), *Keshig* (gepanzerte Leibgarde), Lager auf Wagen | *Jaguarkrieger* (stark gegen Fußvolk), *Adlerkrieger* (schnell, für Überfälle), *Atlatl-Werfer* (durchschlägt Rüstung), Gunst und Segen |
| Stärken | schwere Rüstung, starke und billige Mauern, Gebäude bessern sich selbst aus, Dorfbewohner bauen 30 % schneller | billige Infanterie, kurze Ausbildung, Gold für jeden besiegten Gegner, Holz 20 % schneller | stärkste Einzelkämpfer, größte Bogenreichweite, ertragreiche Felder | schnelle, billige Reiter, Gold für jeden besiegten Gegner, beste Jäger, starke Katapulte im dritten Zeitalter | Fußvolk 10 % billiger, schneller ausgebildet und schneller zu Fuß, im Wald noch einmal 20 % schneller, reiche Felder am Ufer, kaum Metall für Blitze |
| Schwächen | langsames Fußvolk, schwache Reiter und Schützen | schwache Gebäude und Türme | teure Truppen, dünne Gebäude, teure Belagerung | schwache Gebäude, wenig Fußvolk, Reiter sind zwischen Bäumen ein Viertel langsamer und anfällig für Speere | leichte Rüstung, schwache Türme, vor Mauern auf Rammen angewiesen |
| Eigene Bauten | Brückenkastell | Spähturm, Hinterhalt am Waldtor | Leuchtfeuer | Örtöö (Poststation) | Chinampa (Uferfeld), Stufentempel mit Segen |
| Fehlt | Verbesserungen für Schützen und Reiter | Bogenschützen, Steinmauern, Katapulte, schwere Reiter | Schwertkämpfer, Reiter der übrigen Völker, schwere Rammen, Ballistik | Schwertkämpfer, Bogenschützen zu Fuß, Steinmauern, schwere Rammen, Ballistik | alle Reiter, Schwertkämpfer, Bogenschützen, Katapulte, zweite Rüstungsstufe, Ballistik |

Fährst du im Menü mit der Maus über ein Volk, stehen Stärken und Schwächen auch dort.

Jedes Volk erforscht im dritten Zeitalter in der Kaserne eine eigene Formation: *Testudo* (Römer, kaum Pfeilschaden), *Schildwall* (Wikinger, ein Drittel weniger Schaden) und *Kranichflügel*, Kakuyoku no jin (Japaner, die Flügel umfassen den Feind, 20 % mehr Angriff). Die Mongolen kämpfen stattdessen mit ihren Reitern im *Pfeilring* (schießt schneller, steht lockerer) und im *Reitersturm* (Keil im Galopp, schneller und härter, aber offen für Pfeile), die Azteken in *Lockeren Reihen* (ein Drittel weniger Pfeilschaden) und im *Blumenkrieg* (schneller und härter, aber offen für Pfeile). Sie wirken ab fünf Mann. Linie, Kolonne und Keil gibt es ab dem zweiten Zeitalter.

### Helden

Ab dem zweiten Zeitalter bildet das Dorfzentrum einen Helden aus. Du wählst einen von vieren, nur einer dient zur selben Zeit. Fällt er, darf erst nach 300 Sekunden ein neuer antreten (für Mods: `respawn` im Feld `hero`). Der *Heilruf* heilt Truppen im Umkreis und braucht danach eine Pause.

| Volk | Helden |
|---|---|
| Römer | Aurelia Corvina (Truppen +15 % Angriff), Decimus Ferrox (Zweikampf), Lucius Vulso (zäh, keine Panik), Flavia Sagitta (Bogen) |
| Wikinger | Ingrid Sturmtochter (Tempo, keine Panik), Bjarke Bärenhaut (Lebenskraft), Runa Heilhand (stärkster Heilruf), Ulfar Schnellaxt (Reiter) |
| Japaner | Masako Kurogane (Truppen +12 % Angriff), Raizō Kage (schnelle Hiebe), Chiyo Shirayuki (Heilung, keine Panik), Genzō Takemori (reitender Schütze) |
| Mongolen | Sarnai Khulan (Tempo und Angriff), Chuluun Bars (schwerer Reiter), Oyuun Udgan (Heilung, keine Panik), Naran Mergen (schießt im Galopp) |
| Azteken | Citlalmina Ohtli (Tempo), Tlacael Ocelotl (Zweikampf), Xochitl Teyolia (Heilung, keine Panik), Cuauhtli Mazatl (durchschlägt Rüstung auf Entfernung) |

### Befestigung

Steinmauern und Steintore brechen nur Rammen und Katapulte. Palisaden reißt jeder ein, nur Pfeile richten nichts aus. Auf jedem Tor finden drei Bogenschützen Platz: Tor anklicken und *Bogenschützen auf das Tor* wählen, oder Schützen mit Rechtsklick hinschicken. Oben schießen sie zwei Kacheln weiter und sind geschützt, bis das Tor fällt.

**Rom** besetzt zusätzlich jede Mauer, auch hölzerne Palisaden: ein Bogenschütze je Stück. Wähle eine Gruppe Schützen und klicke mit rechts auf die Mauer, dann verteilen sie sich auf die Stücke ringsum.

**Türme** tragen oben ein Katapult, einen Skorpion oder drei Bogenschützen. Turm anklicken und *Geschütz auf den Turm* wählen, oder die Einheit mit Rechtsklick hinschicken. Ein Geschütz schießt von oben drei Kacheln weiter, Bogenschützen zwei. Der Turm selbst sieht und schießt ebenfalls weiter.

**Brückenkastell** (Rom, ab dem zweiten Zeitalter): ein Torturm auf dem ersten oder letzten Stück einer eigenen Brücke. Feinde kommen nicht hindurch. Fällt er, fehlt der Brücke dort ein Stück.

**Hinterhalt** (Wikinger): Steht ein Palisadentor so, dass links und rechts Wald anschließt, lauern dort Berserker. Rücken mindestens drei Krieger an, brechen auf jeder Seite fünf hervor. Sie kämpfen von selbst, zählen nicht zur Bevölkerung und verschwinden, sobald der Feind fort ist. Danach dauert es 120 bis 180 Sekunden bis zum nächsten Mal. Das Tor zeigt an, ob es bereit ist. Bogenschützen stehen bei den Wikingern nur auf Toren.

**Spähturm** (Wikinger): unbewaffnet, sieht 17 Kacheln weit, entdeckt Getarnte und gibt ein Hornsignal, wenn drei oder mehr Krieger nahen.

**Leuchtfeuer** (Japaner, ab dem zweiten Zeitalter): Entdeckt der Wächter Feinde, springt das Signal von Feuer zu Feuer, bis zu 48 Kacheln weit. 30 Sekunden lang laufen alle Truppen 20 % schneller. Bei Regen, Schnee und Sturm brennt es nicht.

**Örtöö** (Mongolen, ab dem zweiten Zeitalter): Reiter, die im Umkreis von fünf Kacheln vorbeikommen, wechseln das Pferd und sind 20 Sekunden lang ein Fünftel schneller. Der Wirt meldet anrückende Krieger.

### Das Lager zieht um

Nur Mongolen: Wähle ein fertiges Gebäude und klicke *Lager abbauen*. Es kommt auf einen Ochsenwagen, was gerade in Arbeit war, wird erstattet. Wähle den Wagen, klicke auf das Gebäude im Befehlsfeld und dann auf den neuen Platz: Zehn Sekunden nach der Ankunft steht es wieder, so heil oder beschädigt wie zuvor. Das kostet nichts. Türme, Palisaden, Felder, Brücken und die Festung bleiben stehen. Unter Beschuss und im Feuer lässt sich nichts verladen, erst nach acht ruhigen Sekunden. Auch die Computergegner verlegen so ihre Holzfäller und Bergwerke, sobald ein Vorkommen erschöpft ist.

### Gunst und Segen

Nur Azteken: Jeder besiegte Krieger bringt Gunst, je wertvoller, desto mehr. Der Vorrat steht oben in der Leiste und fasst höchstens 120. Im Tempel tauschst du sie gegen einen Segen, es wirkt immer nur einer zugleich:

| Segen | Gunst | Wirkung |
|---|---|---|
| Sonne | 40 | Krieger schlagen 40 Sekunden lang 20 % härter zu |
| Regen | 30 | Dorfbewohner sammeln 60 Sekunden lang 25 % schneller |
| Federschlange | 50 | Krieger laufen 40 Sekunden lang 15 % schneller, alle Einheiten heilen 1,5 Leben je Sekunde |

**Werkstätten** stehen im Baumenü Wirtschaft unter *Werkstätten*. Sie arbeiten von selbst, ohne Dorfbewohner:

| Werkstatt | Ab | Braucht | Bringt |
|---|---|---|---|
| Fischerhütte | 1. Zeitalter | Ufer, höchstens zwei Kacheln entfernt | 6 Nahrung alle 10 s, auch im Winter |
| Försterei | 2. Zeitalter | freie Wiese | alle 14 s ein neuer Baum im Umkreis von 6 Kacheln, bis dort 34 stehen |
| Backhaus | 2. Zeitalter | Mühle und bestellte Felder im Umkreis von 9 Kacheln, 4 Holz je Gang | 2 Nahrung je Feld alle 10 s, höchstens für 6 Felder |
| Schmelzhütte | 2. Zeitalter | Bergwerk im Umkreis von 9 Kacheln, 8 Holz je Gang | 6 Gold alle 10 s |

Fischer- und Schmelzhütten im Umkreis von 9 Kacheln teilen sich Fang und Erz, viele nebeneinander lohnen also nicht. Öfen rühren die letzten 60 Holz nicht an. Ruht eine Werkstatt, steht der Grund im Infofeld.

**Chinampa** (Azteken): Feld am Ufer, höchstens drei Kacheln vom Wasser. Es liefert 30 % mehr als ein gewöhnliches Feld, hält länger und braucht keinen Bauernhof.

### Wetter

| Wetter | Wirkung |
|---|---|
| Klar, Nebel | Türme schießen Brandpfeile. Im Nebel sinkt die Sicht |
| Regen, Schnee | Keine Brandpfeile, Truppen langsamer |
| Sturmwind | Keine Brandpfeile, Truppen langsamer, Pfeile tragen mit dem Wind weiter und gegen ihn kürzer |
| Gewitter | Wie Sturm, dazu Blitze. Sie treffen meist Metall, hin und wieder jeden. Umstehende geraten in Panik |

Der Pfeil neben dem Wetter zeigt, wohin der Wind weht.

### Kundschafter und Vorkommen

Jedes Volk beginnt mit einem Kundschafter. *Erkunden* lässt ihn selbstständig suchen. Gold und Stein gehen zur Neige, nach einer Weile taucht anderswo ein neues Vorkommen auf, das gefunden werden will.

### Kampf

Speere schlagen Reiter, Reiter schlagen Bogenschützen und Belagerung, Bogenschützen schlagen langsame Infanterie, Schwerter schlagen Speere. Rammen und Katapulte brechen Gebäude. Von oben nach unten richten Angriffe mehr Schaden an.

Kampferprobte Truppen steigen auf: Nach 3 besiegten Gegnern werden sie Veteranen, nach 8 Elite. Jede Stufe bringt 10 % mehr Angriff und 8 % weniger Schaden, Elite heilt sich langsam selbst. Goldene Winkel über der Einheit zeigen den Rang.

## Eigene Mods

Hauptmenü → **Mods**. Ein Klick schaltet einen Mod ein oder aus, das wirkt sofort und ohne Neustart. Mehrere Mods lassen sich mischen; sie laden in der Reihenfolge, in der die Liste sie zeigt, der letzte hat recht. Macht ein Mod einen Fehler, schaltet das Spiel nur ihn ab und zeigt den Grund in Rot.

| Mitgeliefert | Spielt sich wie |
|---|---|
| Goldene Zeit | klassisches Zeitalter-RTS: eine Ausbaustufe mehr, Elitetruppen, längere Partien |
| Heldenzeit | bis zu drei Helden zugleich, kleine, zähe Heere |
| Schlachtfeld | Basisbau: viel Gold, schnelle Gebäude, frühe Belagerung |
| Schwarm | Masse und Tempo: billige, leichte Truppen |
| Weltwunder | Aufbau: langsame Forschung, Sieg durch ein Weltwunder, das zehn Minuten steht |
| Handwerk | Siedeln: ergiebige Werkstätten, teure Soldaten |
| Kurier | kleine Vorlage zum Nachbauen |

Mod-Dateien anderer Spiele kann IMPERIA nicht laden: Die Formate passen nicht, und die Inhalte gehören deren Rechteinhabern.

**Eigene Mods hinzufügen:** Ordner, `.js` oder `.zip` aufs Fenster ziehen oder über „Mod-Ordner öffnen“ hineinlegen und „Neu einlesen“ klicken. Ein Mod ist ein Ordner:

```
mein-mod/
  mod.txt           name, stil, version, von, text – je Zeile „name: Mein Mod“
  regeln.js         eine oder mehrere .js-Dateien
  lang/en.txt       Übersetzung, freiwillig: „Deutsch => English“
  models/*.impm     eigene Modelle, freiwillig, z. B. roman_kurier.impm; neue Modelle erscheinen nach einem Neustart
```

```js
unit("kurier", { name: "Kurier", model: "cavalry", trainAt: "towncenter", age: 1, cost: { food: 80 }, time: 16,
  hp: 45, attack: 3, type: "melee", reload: 1.8, speed: 2.2, los: 11, radius: 0.36, tags: ["cavalry", "military"] });
patch("house", { cost: { wood: 40 } });   // vorhandene Werte ändern
```

Verfügbar sind `unit`, `building`, `tech`, `faction`, `weather`, `season`, `mission`, `patch` und `ai`. Für ganze Regelsätze:

| Befehl | Wirkung |
|---|---|
| `rules({ start: { food: 400 }, age: 2, villagers: 8, heroes: 3, units: { swordsman: 2 } })` | Startvorräte, Startzeitalter, Dorfbewohner, Helden zugleich, zusätzliche Truppen. Missionen haben eigene Vorräte und Truppen |
| `each("units", u => ({ hp: u.hp * 2 }))` | geht alle Einträge durch (`units`, `buildings`, `techs`, `factions` …) und ändert sie; ohne Rückgabe bleibt der Eintrag |
| `scale(kosten, 0.5)` | rechnet Kosten um, gerundet auf 5 |
| `building("…", { wonder: 600 })` | Weltwunder: Steht es so viele Sekunden, gewinnt das Reich |
| `aiHint({ techs: ["…"], units: { kurier: { at: "stable", want: 1 } } })` | sagt Computergegnern, was sie erforschen und ausbilden sollen |

 Einige Felder für eigene Völker:

| Wo | Feld | Bedeutung |
|---|---|---|
| Volk | `lacks`, `costs`, `loot`, `wallPosts` | was fehlt, eigene Preise, Beute je Sieg, Schützen auf Mauern |
| Volk | `greenwood` | Fußvolk ist im Wald um so viel Prozent schneller |
| Volk | `favor`, `favorMax`, `blessings` | Gunst in Prozent vom Wert Besiegter, Obergrenze, Liste der Segen (`cost`, `time`, `attack`, `speed`, `gather`, `mend`) |
| Gebäude | `shore`, `yield` | größter Abstand zum Wasser, Ertrag als Faktor |
| Volk | `wagon`, `thicket` | Einheit, die abgebaute Lager trägt; Reiter sind im Wald um so viel Prozent langsamer |
| Gebäude | `craft` | Werkstatt: `{ out, amount, every, fuel, fields, range, max }`, alle `every` Sekunden `amount` von `out` für `fuel` Holz; `fields` zählt bestellte Felder im Umkreis `range`, höchstens `max`; `plants` pflanzt stattdessen Bäume bis `max` |
| Gebäude | `packs`, `relay` | lässt sich auf einen Wagen laden; Reiter in diesem Umkreis bekommen frische Pferde |
| Einheit | `gallop` | schießt in voller Bewegung |

Computergegner rufen dazu `cmd.bless(tempel, nummer)`, `cmd.pack` und `cmd.settle` auf und lesen `me.favor`, `me.blessed` und `me.blessings`.

Die Dateien in `data/` zeigen alle Felder im Einsatz, `data/ai/ai.js` ist der komplette Computergegner. Entfernungen stehen in Kacheln, Zeiten in Sekunden. Spielstände passen nur zu den Daten, mit denen sie entstanden sind; fehlt ein Mod, nennt ihn das Spiel beim Laden. Auch KI-Partien ohne Bild gehen mit Mods: `build/release/imperia_headless --cross --mods heldenzeit,schwarm`.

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
build/release/imperia_headless --drei --seeds 12      # drei Reiche, jedes Volk einmal
build/release/imperia_headless --4v4 --size 208       # acht Reiche in zwei Bündnissen
build/release/imperia_headless --duell 2-3 --seeds 8 # Stufe gegen Stufe
```

Messergebnisse stehen in `docs/messungen/`, Begründungen in `docs/ENTSCHEIDUNGEN.md`.
