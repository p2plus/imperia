faction("viking", { name: "Wikinger", adjective: "Nordmänner", motto: "Früher Druck und Holzwirtschaft",
  desc: "Räuber und Holzfäller. Holz wird 20 % schneller geschlagen, Infanterie hat 25 % mehr Leben. Der Berserker heilt seine Wunden selbst.",
  unique: "berserker", uniqueTech: "plunder", music: 2,
  leaders: ["Astrid Eisenfaust", "Halvar der Rote", "Sigrun Wolfsschild"],
  effects: [
    { stat: "gather.wood", sel: "villager", mul: 1.2 },
    { stat: "hp", sel: "infantry", mul: 1.25 },
  ] });
