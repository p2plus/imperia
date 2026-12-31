# Modellvertrag (Blender → Spiel)

Alles entsteht über `kit.py`. Jede Datei (`buildings.py`, `units.py`, `nature.py`, `icons.py`) liefert `JOBS = {modellname: funktion(name)}`.
1 Einheit = 1 Kachel, Z oben, Front = -Y, Fuß auf z=0, Modellmitte = Mitte der Grundfläche. Völker-Präfixe: `roman`, `viking`, `japan`, `mongol` (Gebäude in `steppe.py`, Einheiten in `riders.py`), `aztec` (`valley.py` und `warriors.py`).

## Gebäude `<volk>_<id>` (Grundfläche in Kacheln B×T; Modell bleibt innerhalb, Dachüberstand max. 0.15 darüber)
towncenter 4×4 · house 2×2 · mill 2×2 · lumbercamp 2×2 · mine 2×2 · farm 3×3 (flach, begehbar, Höhe < 0.25) · barracks 3×3 · archery 3×3 · stable 3×3 · siegeworks 3×3 · smithy 3×3 · tower 1×1 (Höhe ~3) · wall 1×1 · gate 3×1 (Durchgang entlang Y, Mauerenden an x=±1.5)
- Teile: `base` (Pflicht); `flag` (Fahne in Teamfarbe, Drehpunkt am Mast; wird im Wind bewegt); `age2`, `age3` (Zusatzausbau ab Zeitalter 2/3, mindestens bei towncenter und house); `door` nur beim Tor (wird nach unten versenkt); `spin` bei der Mühle, falls Rad/Flügel (dreht um lokale Y-Achse durch den Drehpunkt).
- `wall`: Pfosten/Block, der die Kachel in x UND y füllt, sodass Reihen in beide Richtungen nahtlos schließen (Höhe ~1.1, rundum gleiche Seiten).
- Jedes Gebäude hat deutliche Teamfarbe (Banner, Tuch, Schilde), eindeutige Silhouette und am Nutzen erkennbare Requisiten (Schmiede: Amboss, Esse; Schießstand: Scheiben; Stall: Heu, Boxen; Holzfäller: Stämme; Mine: Erz, Förderkran …).
- Richtwert 1500–6000 Dreiecke.

## Einheiten `<volk>_<id>` (Fußsoldat ~0.80 hoch, Reiter ~1.15; Dreiecke 600–2200)
villager, spearman, swordsman, archer, cavalry, catapult, ram für alle Völker; dazu roman_legionary, viking_berserker, japan_samurai.
- Fußvolk-Teile: `body` (Drehpunkt Hüfte z≈.36, inkl. Kopf und Helm), `leg_l`, `leg_r` (Drehpunkt Hüfte), `arm_l`, `arm_r` (Drehpunkt Schulter; Arme hängen in Ruhelage nach unten, Waffe/Schild gehören zum Arm; Waffe in der rechten Hand so, dass sie bei nach vorn gehobenem Arm (Drehung um X) nach vorn/oben zeigt). x>0 ist in Blender die LINKE Seite der Figur (Front = -Y).
- Dorfbewohner zusätzlich mit Drehpunkt der rechten Schulter: `tool_axe`, `tool_pick`, `tool_hoe`, `tool_hammer`, `tool_spear` (arm_r selbst ohne Werkzeug) und `carry` (Korb/Bündel auf dem Rücken).
- Bogenschütze: Bogen in arm_l, Köcher am body.
- Reiter: `body` (Pferderumpf mit Hals/Kopf und Reiter ohne Arme), `leg_fl`,`leg_fr`,`leg_bl`,`leg_br` (Pferdebeine), `arm_l`,`arm_r`.
- Katapult (~1.1 lang): `body`, `wheel_f`, `wheel_b` (Achse X, Drehpunkt Achsmitte), `throw` (Wurfarm; Drehpunkt an der Achse, Ruhelage gespannt nach hinten liegend).
- Ramme (~1.3 lang): `body` (Dachgestell), `wheel_f`, `wheel_b`, `ram` (Balken mit Kopf, wird entlang Front verschoben).
- Teamfarbe großflächig: Tunika/Umhang/Schild/Helmbusch/Rückenbanner. Von schräg oben (Kamera ~50°) aus der Distanz eindeutig unterscheidbar: Speer, Schwert, Bogen, Reiter; Köpfe und Waffen leicht überzeichnet.

## Natur (`nature.py`)
tree_oak, tree_pine, tree_birch, tree_cherry (je Teile `base`; Höhe 1.6–2.4, 150–400 Dreiecke – es stehen tausende davon!), berries (1×1), deer (`body`,`leg_fl`,`leg_fr`,`leg_bl`,`leg_br`; ~0.65 hoch), deer_dead, gold (1×1 Felsen mit Goldadern), stone (1×1), rock_a, rock_b (Deko), grass_a, grass_b, flower_a, reed (Deko, <40 Dreiecke), mountain_a, mountain_b (Fels, ~1.6 breit, 1.6–2.6 hoch), arrow (Länge .5, Spitze zeigt nach -Y, Mitte im Ursprung), boulder (r≈.12), scaffold (1×1×1 Baugerüst, wird skaliert), rubble (1×1 Trümmer, wird skaliert), rally (Sammelfahne, `base` + `flag` Teamfarbe, 1.1 hoch).

## Symbole (`icons.py`) – kleine 3D-Objekte, Würfel ±0.5 um den Ursprung (z -0.5..0.5), Front -Y, kräftige Farben, ohne AO-Boden
icon_food, icon_wood, icon_gold, icon_stone, icon_pop, icon_age, icon_attack, icon_stop, icon_rally, icon_repair, icon_delete, icon_ungarrison, icon_hold,
icon_loom, icon_wheelbarrow, icon_plow, icon_crops, icon_axe, icon_saw, icon_goldmining, icon_stonemining,
icon_sword1, icon_sword2, icon_armor1, icon_armor2, icon_arrow1, icon_arrow2, icon_shield1, icon_shield2, icon_horseshoe, icon_masonry, icon_ballistics, icon_conscription,
icon_testudo, icon_plunder, icon_bushido, emblem_roman, emblem_viking, emblem_japan (Völkerwappen, eigenständig entworfen).


Später ergänzt: Gebäude `market` 3×3, `temple` 3×3, `castle` 4×4 je Volk; Symbole `icon_coinage`, `icon_medicine`. Technologie-Symbole der Form `unit:<id>` zeichnet das Spiel aus dem Einheitenmodell mit Rangabzeichen.
