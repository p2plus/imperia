// IMPERIA – Gebäude. size [Breite, Tiefe] in Kacheln. drop: hier darf abgeliefert werden.
const RES = ["food", "wood", "gold", "stone"];
building("towncenter", { name: "Dorfzentrum", desc: "Herz der Siedlung. Bildet Dorfbewohner aus, lagert alles, schießt auf Feinde.", size: [4, 4], age: 2, cost: { wood: 300, stone: 150 }, time: 90,
  hp: 2400, armor: { melee: 2, pierce: 9 }, los: 10, pop: 10, drop: RES, attack: 7, type: "pierce", range: 6.5, reload: 1.3, projectile: "arrow", tags: ["building", "core"] });
building("house", { name: "Haus", desc: "Erhöht die Bevölkerungsgrenze um 10.", size: [2, 2], age: 1, cost: { wood: 50 }, time: 18, hp: 550, armor: { melee: 0, pierce: 7 }, los: 4, pop: 10, tags: ["building"] });
building("mill", { name: "Mühle", desc: "Lager für Nahrung. Erforscht Landwirtschaft.", size: [2, 2], age: 1, cost: { wood: 80 }, time: 22, hp: 600, armor: { pierce: 7 }, los: 5, drop: ["food"], tags: ["building", "eco"] });
building("lumbercamp", { name: "Holzfällerlager", desc: "Lager für Holz. Erforscht bessere Werkzeuge.", size: [2, 2], age: 1, cost: { wood: 80 }, time: 20, hp: 600, armor: { pierce: 7 }, los: 5, drop: ["wood"], tags: ["building", "eco"] });
building("mine", { name: "Bergwerk", desc: "Lager für Gold und Stein. Erforscht den Bergbau.", size: [2, 2], age: 1, cost: { wood: 80 }, time: 20, hp: 600, armor: { pierce: 7 }, los: 5, drop: ["gold", "stone"], tags: ["building", "eco"] });
building("farm", { name: "Feld", desc: "Liefert Nahrung für einen Dorfbewohner. Wird für Holz neu bestellt.", size: [3, 3], age: 1, cost: { wood: 50 }, time: 10, hp: 250, armor: { pierce: 3 }, los: 2, food: 300, walkable: true, tags: ["building", "farmland"] });
building("barracks", { name: "Kaserne", desc: "Bildet Infanterie aus.", size: [3, 3], age: 1, cost: { wood: 140 }, time: 32, hp: 1300, armor: { melee: 1, pierce: 8 }, los: 6, tags: ["building", "core"] });
building("archery", { name: "Schießstand", desc: "Bildet Bogenschützen aus.", size: [3, 3], age: 2, cost: { wood: 150 }, time: 32, hp: 1200, armor: { melee: 1, pierce: 8 }, los: 6, tags: ["building", "core"] });
building("stable", { name: "Stall", desc: "Bildet Reiter aus.", size: [3, 3], age: 2, cost: { wood: 150 }, time: 32, hp: 1200, armor: { melee: 1, pierce: 8 }, los: 6, tags: ["building", "core"] });
building("siegeworks", { name: "Belagerungswerkstatt", desc: "Baut Rammen und Katapulte.", size: [3, 3], age: 2, cost: { wood: 180, gold: 40 }, time: 36, hp: 1300, armor: { melee: 1, pierce: 8 }, los: 6, tags: ["building", "core"] });
building("smithy", { name: "Schmiede", desc: "Verbessert Waffen und Rüstungen.", size: [3, 3], age: 1, cost: { wood: 130 }, time: 30, hp: 1200, armor: { melee: 1, pierce: 8 }, los: 6, tags: ["building"] });
building("tower", { name: "Turm", desc: "Schießt auf Feinde in Reichweite.", size: [1, 1], age: 2, cost: { wood: 40, stone: 110 }, time: 34, hp: 900, armor: { melee: 2, pierce: 9 }, los: 10,
  attack: 8, type: "pierce", range: 7.5, reload: 1.5, projectile: "arrow", bonus: { cavalry: 2 }, tags: ["building", "tower", "fort"] });
building("wall", { name: "Mauer", desc: "Hält Feinde auf. Ziehen, um eine Reihe zu bauen.", size: [1, 1], age: 1, cost: { stone: 5 }, time: 6, hp: 800, armor: { melee: 5, pierce: 10 }, los: 2, line: true, tags: ["building", "wall", "fort"] });
building("gate", { name: "Tor", desc: "Lässt nur eigene Einheiten durch. Kann auf eine eigene Mauer gesetzt werden.", size: [3, 1], age: 1, cost: { stone: 30 }, time: 16, hp: 1100, armor: { melee: 5, pierce: 10 }, los: 4, gate: true, tags: ["building", "wall", "fort"] });
