# imperia

rts für macos. römer, wikinger, japaner. holz hacken, mauern bauen, nachbarn ärgern. so wie früher, nur auf apple silicon.

**work in progress.** läuft, macht spaß, ist nicht fertig.

![schlacht](docs/bilder/schlacht.jpg)

## warum?

nostalgie. die alten rts-klassiker haben ganze nächte gefressen, und genau so eins wollte ich nochmal haben.

## was drin ist

- drei völker, drei zeitalter, technologiebaum, zwölf helden
- kampagne (9 missionen), freies spiel mit bis zu 8 reichen, zuschauermodus
- computergegner in fünf stufen. schummeln nicht, nur die höchste sammelt 25 % schneller
- nebel des krieges, wetter mit auswirkung, brücken, furten, mauern, tore mit schützen drauf
- regeln, einheiten und gegner stehen in javascript. datei ändern, spiel neu starten, fertig
- alle modelle kommen aus blender-skripten. engine ist c++20, dazu raylib und quickjs-ng

| | |
|---|---|
| ![rom](docs/bilder/rom.jpg) rom | ![wikinger](docs/bilder/wikinger.jpg) wikinger |
| ![japan](docs/bilder/japan.jpg) japan | ![menü](docs/bilder/menue.jpg) menü |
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
- simulation ist deterministisch, gleicher seed gleiches spiel. 62 tests grün
- spielstände, kampagne, mods, tastenbelegung
- helden, wetter, belagerung mit rammen und katapulten
- formationen, wenn du selbst spielst

![formation](docs/bilder/formation.jpg)

## was noch nicht passt

- **balance.** zu zweit geht's, zu dritt gewinnt rom zu selten und japan fast nie
- **lange partien.** manche sind nach einer stunde noch offen
- **rückzug.** etwa die hälfte der fliehenden kommt nicht heim
- **mauern der computergegner** sind nur in rund 60 % der stichproben dicht
- **formationen der computergegner** sieht man kaum
- **bildrate.** 320 einheiten auf einem haufen: 43 fps. ziel sind 60
- **einheitenmodelle** sind noch schlicht, die gebäude sind weiter
- nur deutsch, nur macos, kein mehrspieler

## was kommt

- [ ] viertes volk
- [ ] völker weiter auseinanderziehen, rom als angriffsmacht statt häuslebauer
- [ ] computergegner: belagerung, zange, lockvogel, schildwall, zweites lager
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
