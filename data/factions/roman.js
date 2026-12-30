faction("roman", { name: "Römer", adjective: "Römisches Reich", motto: "Disziplin und Bauwerke",
  desc: "Baumeister und schwere Infanterie. Dorfbewohner bauen 30 % schneller, Mauern und Türme sind 30 % stärker. Der Legionär hält jede Linie.",
  unique: "legionary", uniqueTech: "testudo", music: 1,
  leaders: ["Claudia Severa", "Marcus Valerius", "Titus Aquila"],
  effects: [
    { stat: "buildRate", sel: "villager", mul: 1.3 },
    { stat: "hp", sel: "fort", mul: 1.3 },
    { stat: "attack", sel: "tower", add: 1 },
  ] });
