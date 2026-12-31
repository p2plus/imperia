faction("japan", { order: 0, name: "Japaner", adjective: "Shōgunat", motto: "Wenige, aber die Besten",
  desc: "Teure Meister statt großer Masse. Ihre Bögen reichen am weitesten, auch ihre Reiter führen den Bogen. Jeder Verlust schmerzt.",
  strong: ["Leuchtfeuer rufen die Truppen herbei", "Stärkste Einzelkämpfer", "Größte Bogenreichweite", "Reitende Bogenschützen (Yabusame)", "Shinobi: unsichtbar bis zum ersten Hieb", "Ertragreiche Felder"],
  weak: ["Teure Truppen, kleines Heer", "Dünne Gebäude, schwache Belagerung"],
  unique: "samurai", uniqueTech: "bushido", music: 3,
  leaders: ["Tomoe Hayashi", "Kenshin Mori", "Aiko Tachibana"],
  lacks: ["swordsman", "swordsman2", "cavalry", "cavalry2", "ram2", "ballistics", "masonry"],
  crops: ["Reissetzlinge", "Nassreis", "Reisernte", "Daikon und Winterweizen"],   // Frühling, Sommer, Herbst, Winter
  costs: { infantry: 1.05, siege: 1.05 },
  effects: [
    { stat: "gather.farm", sel: "villager", mul: 1.15 }, { stat: "gather.food", sel: "villager", mul: 1.12 },
    { stat: "attack", sel: "infantry", add: 1 }, { stat: "hp", sel: "infantry", mul: 1.08 },
    { stat: "attack", sel: "archer", add: 1 }, { stat: "range", sel: "archer", add: 0.5 },
    { stat: "hp", sel: "building", mul: 0.95 },
  ] });
