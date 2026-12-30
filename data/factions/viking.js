faction("viking", { name: "Wikinger", adjective: "Nordmänner", motto: "Masse, Tempo, Beute",
  desc: "Viele, schnell und billig. Der Norden lebt vom Überfall: Jeder besiegte Feind bringt Gold. Wer stehen bleibt, verliert.",
  strong: ["Billige, schnell ausgebildete Infanterie", "Beute: Gold für jeden Sieg", "Fußvolk steckt Gebäude in Brand", "Axtwerfer brauchen kein Gold", "Wehrhafte Dorfbewohner, schneller Holzschlag"],
  weak: ["Keine Steinmauern, keine Katapulte", "Schwache Gebäude und Türme"],
  unique: "berserker", uniqueTech: "plunder", music: 2,
  leaders: ["Astrid Eisenfaust", "Halvar der Rote", "Sigrun Wolfsschild"],
  lacks: ["archer", "archer2", "catapult", "wall", "gate", "fortification", "masonry", "cavalry2", "arrows2"],
  costs: { infantry: 0.9, house: 0.8, ram: 0.8 }, loot: 5, torch: 6,
  effects: [
    { stat: "gather.wood", sel: "villager", mul: 1.2 },
    { stat: "hp", sel: "villager", add: 10 }, { stat: "attack", sel: "villager", add: 3 },
    { stat: "speed", sel: "infantry", mul: 1.08 }, { stat: "trainTime", sel: "barracks", mul: 0.8 }, { stat: "trainTime", sel: "archery", mul: 0.85 },
    { stat: "hp", sel: "building", mul: 0.82 }, { stat: "attack", sel: "tower", add: -2 },
  ] });
