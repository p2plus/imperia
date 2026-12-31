faction("viking", { order: 2, name: "Wikinger", adjective: "Nordmänner", motto: "Masse, Tempo, Beute",
  desc: "Viele, schnell und billig. Der Norden lebt vom Überfall: Jeder besiegte Feind bringt Gold. Wer stehen bleibt, verliert.",
  strong: ["Spähtürme warnen früh", "Rundschilde fangen Pfeile ab", "Billige, schnell ausgebildete Infanterie", "Beute: Gold für jeden Sieg", "Fußvolk steckt Gebäude in Brand", "Axtwerfer brauchen kein Gold", "Wehrhafte Dorfbewohner, schneller Holzschlag", "Hinterhalt: Palisadentor zwischen Bäumen"],
  weak: ["Nur Palisaden, Schützen nur auf dem Tor", "Keine Katapulte", "Schwache Gebäude und Türme"],
  unique: "berserker", uniqueTech: "plunder", music: 2,
  leaders: ["Astrid Eisenfaust", "Halvar der Rote", "Sigrun Wolfsschild"],
  lacks: ["archer", "archer2", "catapult", "wall", "gate", "fortification", "masonry", "cavalry2", "arrows2"],
  crops: ["Erbsen", "Gerste", "Hafer und Rüben", "Winterroggen und Grünkohl"],   // Frühling, Sommer, Herbst, Winter
  costs: { infantry: 0.86, archer: 0.92, house: 0.8, ram: 0.75 }, loot: 8, torch: 6,
  // Hinterhalt: steht ein Palisadentor zwischen Bäumen, brechen von beiden Seiten je fünf Berserker aus dem Wald
  ambush: { unit: "berserker", count: 5, from: 120, to: 180 },
  effects: [
    { stat: "gather.wood", sel: "villager", mul: 1.2 },
    { stat: "hp", sel: "villager", add: 10 }, { stat: "attack", sel: "villager", add: 3 },
    { stat: "speed", sel: "infantry", mul: 1.08 }, { stat: "trainTime", sel: "barracks", mul: 0.8 }, { stat: "trainTime", sel: "archery", mul: 0.85 },
    { stat: "hp", sel: "infantry", mul: 1.06 }, { stat: "armorPierce", sel: "infantry", add: 1 }, { stat: "gather.hunt", sel: "villager", mul: 1.25 }, { stat: "gather.food", sel: "villager", mul: 1.1 }, { stat: "armorMelee", sel: "berserker", add: 1 }, { stat: "hp", sel: "building", mul: 0.88 }, { stat: "attack", sel: "tower", add: -2 },
  ] });
