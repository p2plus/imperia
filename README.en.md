# imperia

[deutsch](README.md)

rts for macos. romans, vikings, japanese, mongols, aztecs. chop wood, build walls, annoy the neighbours. like back then, just on apple silicon.

**work in progress.** it runs, it's fun, it's not done.

![battle](docs/bilder/schlacht.jpg)

## why?

nostalgia. the old rts classics ate entire nights, and i wanted exactly one more of those.

## what's in it

- five peoples, three ages, twenty heroes, a scrollable tech tree for each people
- campaign (9 missions), skirmish with up to 8 realms, spectator mode
- computer opponents in five levels. they don't cheat, only the highest one gathers 25 % faster
- four seasons, weather that matters, deadly swamps, rivers you need bridges for
- walls, gates with archers on top, siege engines on towers, ambushes, formations
- twelve map types with a preview
- **click and play mods.** six rule sets included: long ages, heroes with small armies, base building, mass and speed, world wonder, settling. drop your own folder, .js or .zip onto the window. no restart
- german and english, switch in the main menu
- rules, units and opponents are javascript. engine is c++20 with raylib, quickjs-ng and filament. all models come from blender scripts

| | |
|---|---|
| ![rome](docs/bilder/rom.jpg) rome | ![vikings](docs/bilder/wikinger.jpg) vikings |
| ![mongols](docs/bilder/mongolen.jpg) mongols. all of this fits on wagons | ![aztecs](docs/bilder/azteken.jpg) aztecs. stairs everywhere |
| ![tech tree](docs/bilder/baum.jpg) tech tree | ![mods](docs/bilder/mods.jpg) mods, on and off |

## build

macos 13+, xcode tools, cmake 3.24+. blender only if you want to rebuild the models.

```
xcode-select --install
./build.sh
open dist/Imperia.app
```

the game follows your system language. the manual is german only so far: [docs/ANLEITUNG.md](docs/ANLEITUNG.md)

## what doesn't work yet

- balance needs more love, some matches drag on
- unit models are still plain, now and then a frame stutters
- mods from other games won't load. different formats, and the content isn't mine to use
- macos only, no multiplayer

## join in

please do! bugs, balance, translations, models, maps, new peoples. open an issue or a pull request, german or english, both fine. a new language is one text file in `data/lang/`.

## license

use it, change it, share it: yes. **commercial use: no.** details in [LICENSE.md](LICENSE.md) (polyform noncommercial 1.0.0).
