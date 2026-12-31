# imperia

rts für macos. römer, wikinger, japaner, mongolen, azteken. holz hacken, mauern bauen, nachbarn ärgern. so wie früher, nur auf apple silicon.

**work in progress.** läuft, macht spaß, ist nicht fertig.

![schlacht](docs/bilder/schlacht.jpg)

## warum?

nostalgie. die alten rts-klassiker haben ganze nächte gefressen, und genau so eins wollte ich nochmal haben.

## was drin ist

- fünf völker, drei zeitalter, technologiebaum, zwanzig helden
- kampagne (9 missionen), freies spiel mit bis zu 8 reichen, zuschauermodus
- computergegner in fünf stufen. schummeln nicht, nur die höchste sammelt 25 % schneller
- nebel des krieges, wetter mit auswirkung, mauern, tore mit schützen drauf
- hinterhalt: stellen wikinger ihr tor zwischen bäume, springen zehn berserker aus dem wald
- rom setzt kastelle auf seine brücken und katapulte auf seine türme. wikinger haben spähtürme, japan leuchtfeuer
- die mongolen schießen im vollen galopp, und wenn der wald alle ist, laden sie das halbe dorf auf wagen und ziehen um
- die azteken haben kein einziges pferd, dafür sehr viele beine. jaguar- und adlerkrieger, felder am ufer, und besiegte gegner werden im tempel zu segen
- patrouille, vier haltungen, tasten wahlweise wie in age of empires 2 oder starcraft 2
- zwölf kartentypen, viele mit fluss oder see. mal watest du durch, mal gehst du außen rum, und auf vieren geht ohne brücke nichts: der gegner sitzt drüben oder das gold liegt auf der insel
- kartenvorschau vor dem start. was du siehst, wird gespielt
- einstellungen für farben (auch bei rot-grün-schwäche), minikarte, tempo, helligkeit, speichern, tasten
- regeln, einheiten und gegner stehen in javascript. datei ändern, spiel neu starten, fertig
- alle modelle kommen aus blender-skripten. engine ist c++20, dazu raylib, quickjs-ng und filament (apache 2.0) für die grafik

| | |
|---|---|
| ![rom](docs/bilder/rom.jpg) rom | ![wikinger](docs/bilder/wikinger.jpg) wikinger |
| ![mongolen](docs/bilder/mongolen.jpg) mongolen. alles davon passt auf wagen | ![reiter](docs/bilder/reiter.jpg) die nachbarn kommen vorbei |
| ![azteken](docs/bilder/azteken.jpg) azteken. treppen, überall treppen | ![jaguarkrieger](docs/bilder/jaguare.jpg) jaguare, adler, vier helden und ein reh |
| ![japan](docs/bilder/japan.jpg) japan | ![menü](docs/bilder/menue.jpg) menü |
| ![brücke](docs/bilder/bruecke.jpg) zwei brücken, ein wachturm, viel ärger | ![karten](docs/bilder/karten.jpg) alle zwölf kartentypen |
| ![hinterhalt](docs/bilder/hinterhalt.jpg) hinterhalt am waldtor | ![kastell](docs/bilder/kastell.jpg) hier kommt keiner rüber |
| ![leuchtfeuer](docs/bilder/leuchtfeuer.jpg) leuchtfeuer. gleich wird's laut | ![türme](docs/bilder/geschuetzturm.jpg) katapult auf dem turm |
| ![tor](docs/bilder/tor.jpg) tor mit bogenschützen | ![gewitter](docs/bilder/gewitter.jpg) gewitter. metall ist keine gute idee |

## bauen

macos 13+, xcode-tools, cmake 3.24+. blender nur, wenn du modelle neu machen willst.

```
xcode-select --install
./build.sh
open dist/Imperia.app
```

steuerung, völker, cheats, mods: [docs/ANLEITUNG.md](docs/ANLEITUNG.md)

## was passt

- partien laufen durch, von der ersten hütte bis zum letzten turm
- simulation ist deterministisch, gleicher seed gleiches spiel. 76 tests grün
- spielstände, kampagne, mods, tastenbelegung
- helden, wetter, belagerung mit rammen und katapulten
- formationen, die auch unterwegs halten
- computergegner bauen nicht mehr stur mauern. manche immer, manche erst nach dem ersten überfall, manche nie. wird das dorf zu groß, kommt ein neuer ring und der alte weg
- brücken: computergegner bauen sie zum angreifen, zum erkunden und um an gold zu kommen. auf der eigenen läuft man schneller

![formation](docs/bilder/formation.jpg)

## was noch nicht passt

- **balance.** zu zweit geht's: über alle paarungen gewinnt jedes volk zwischen 42 % (rom) und 54 % (mongolen, japan). einzelne paarungen sind noch schief: japan putzt die wikinger weg (23 zu 9), die mongolen rom (22 zu 9), und rom dafür japan (20 zu 10). zu dritt ist es noch nicht neu gemessen
- **lange partien.** manche sind nach einer stunde noch offen
- **rückzug.** etwa die hälfte der fliehenden kommt nicht heim
- **mauern der computergegner** sind nur in rund 60 % der stichproben dicht
- **zange, lockvogel, belagerung** können die computergegner jetzt, machen es aber noch zu selten
- **abbau am anderen ufer** klappt, kommt aber oft spät
- **bildrate.** 340 einheiten auf einem haufen: 45 fps. ziel sind 60
- **einheitenmodelle** sind noch schlicht, die gebäude sind weiter
- nur deutsch, nur macos, kein mehrspieler

## was kommt

- [x] viertes volk: mongolen
- [x] fünftes volk: azteken
- [ ] danach, wenn der rest steht: karthago mit elefanten, perser, kelten
- [ ] völker weiter auseinanderziehen, rom als angriffsmacht statt häuslebauer
- [x] computergegner: belagerung, zange, lockvogel, zweites lager
- [x] karten, auf denen man brücken wirklich braucht
- [ ] schönere einheiten
- [ ] 60 fps in großen schlachten
- [ ] sprachen: erst englisch, dann mal sehen. texte müssen dafür noch aus dem code raus
- [ ] mehr karten, mehr missionen
- [ ] irgendwann: linux, windows, mehrspieler

## mitmachen

gerne! bugs, balance, übersetzungen, modelle, karten, neue völker. issue auf oder gleich pull request. wie's geht: [CONTRIBUTING.md](CONTRIBUTING.md)

kannst du kein c++? macht nichts, das meiste liegt in `data/` und ist javascript.

## lizenz

nutzen, umbauen, weitergeben: ja. **kommerziell: nein.** genaues in [LICENSE.md](LICENSE.md) (polyform noncommercial 1.0.0). die schriften cinzel und alegreya sans haben ihre eigene lizenz (ofl), liegt in `assets/fonts/`.

*english: a work-in-progress rts for macos. german only for now, translations welcome. no commercial use.*
