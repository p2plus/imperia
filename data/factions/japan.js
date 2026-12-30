faction("japan", { name: "Japaner", adjective: "Shōgunat", motto: "Präzision und Tempo",
  desc: "Geduldige Bauern und tödliche Schützen. Felder und Beeren liefern 12 % mehr, Bogenschützen treffen härter und weiter. Der Samurai schlägt schneller als jeder andere.",
  unique: "samurai", uniqueTech: "bushido", music: 3,
  leaders: ["Tomoe Hayashi", "Kenshin Mori", "Aiko Tachibana"],
  effects: [
    { stat: "gather.farm", sel: "villager", mul: 1.12 },
    { stat: "gather.food", sel: "villager", mul: 1.12 },
    { stat: "attack", sel: "archer", add: 1 },
    { stat: "range", sel: "archer", add: 0.5 },
  ] });
