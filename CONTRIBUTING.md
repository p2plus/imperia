# mitmachen

schön, dass du da bist. kurz und schmerzlos:

1. fork, branch, basteln
2. `./build.sh` muss durchlaufen, das baut und testet
3. pull request auf, zwei sätze dazu: was, warum. bei optik bitte ein bild

## wo was liegt

| ordner | was |
|---|---|
| `data/` | völker, einheiten, gebäude, technologien, helden, kampagne, computergegner (javascript) |
| `src/sim/` | spielregeln. ohne grafik, deterministisch, nur ganzzahlen |
| `src/game/` | oberfläche und darstellung |
| `src/script/` | brücke zu javascript |
| `blender/` | skripte für alle modelle |
| `tests/` | tests und fernsteuerung der echten app |

## balance geändert?

lass die gegner gegeneinander antreten und schreib die zahlen dazu:

```
build/release/imperia_headless --cross --seeds 20
build/release/imperia_headless --drei --seeds 12
```

## bug gefunden?

issue mit seed, kartengröße, völkern und was passiert ist. mit seed lässt sich fast alles nachstellen.

## spielregeln

- nichts aus anderen spielen kopieren. keine grafiken, sounds, namen
- nur sachen beisteuern, die dir gehören
- dein beitrag steht unter derselben lizenz wie der rest: keine kommerzielle nutzung
