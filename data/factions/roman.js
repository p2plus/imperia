faction("roman", { order: 1, name: "Römer", adjective: "Römisches Reich", motto: "Bollwerk und Belagerung",
  desc: "Langsam, schwer gepanzert, unnachgiebig. Rom baut sich ein und rückt mit Geschützen vor. Was steht, das bleibt stehen.",
  wallPosts: 1,
  strong: ["Brückenkastelle an beiden Ufern", "Duldet keine fremde Brücke am eigenen Ufer", "Bogenschützen auf allen Mauern, auch aus Holz", "Schwerste Rüstung, Testudo", "Legionäre bauen selbst Feldlager", "Skorpion-Geschütze und beste Katapulte", "Starke, billige Mauern und Türme", "Gebäude bessern sich selbst aus", "Ertragreiche Äcker und Bergwerke"],
  weak: ["Langsames Heer", "Schwache Reiter und Schützen"],
  unique: "legionary", uniqueTech: "testudo", music: 1,
  leaders: ["Claudia Severa", "Marcus Valerius", "Titus Aquila"],
  lacks: ["archer2", "leather1", "cavalry2", "horseshoe"],
  crops: ["Ackerbohnen", "Weizen", "Wein und Oliven", "Dinkel und Grünkohl"],   // Frühling, Sommer, Herbst, Winter
  costs: { fort: 0.8, archer: 1.15, legionary: 0.82 },
  effects: [
    { stat: "buildRate", sel: "villager", mul: 1.3 }, { stat: "gather.farm", sel: "villager", mul: 1.08 }, { stat: "gather.gold", sel: "villager", mul: 1.05 },
    { stat: "hp", sel: "fort", mul: 1.3 }, { stat: "attack", sel: "tower", add: 2 }, { stat: "regen", sel: "building", add: 6 },
    { stat: "armorMelee", sel: "infantry", add: 1 }, { stat: "armorPierce", sel: "infantry", add: 1 }, { stat: "speed", sel: "infantry", mul: 0.97 },
    { stat: "hp", sel: "cavalry", mul: 0.85 },
    { stat: "range", sel: "catapult", add: 0.5 }, { stat: "hp", sel: "siege", mul: 1.2 },
  ] });
