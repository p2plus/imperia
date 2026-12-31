faction("aztec", { order: 4, name: "Azteken", adjective: "Dreibund", motto: "Zu Fuß, zu Tausenden",
  desc: "Kein Pferd, kaum Eisen, dafür Beine, die niemals müde werden. Gefangene bringen Gunst, und im Stufentempel wird Gunst zu Segen.",
  strong: ["Billiges, schnelles Fußvolk", "Im Wald noch schneller", "Chinampas: reiche Felder am Ufer", "Atlatl-Speere durchschlagen Rüstung", "Gefangene bringen Gunst für drei Segen", "Kaum Metall: Blitze suchen andere"],
  weak: ["Keine Reiter", "Leichte Rüstung", "Nur Rammen, keine Katapulte"],
  unique: "jaguar", uniqueTech: "obsidian", music: 5,
  leaders: ["Citlali Ameyal", "Necalli Tepetl", "Yaretzi Xoco"],
  lacks: ["scout", "swordsman", "swordsman2", "archer", "archer2", "cavalry", "cavalry2", "stable", "horseshoe", "catapult", "ballistics", "armor2"],
  crops: ["Amarant", "Mais, Bohnen, Kürbis", "Mais und Chili", "Chia und Tomatillo"],   // Frühling, Sommer, Herbst, Winter
  costs: { infantry: 0.9, temple: 0.8 },
  greenwood: 20,        // Fußvolk ist zwischen Bäumen um so viel Prozent schneller
  favor: 5, favorMax: 120,   // Gunst: Prozent des Werts besiegter Krieger, höchstens so viel im Vorrat
  // Segen im Tempel, immer nur einer zugleich. attack, speed, gather als Faktor, mend in LP je Sekunde
  blessings: [
    { id: "sun", name: "Segen der Sonne", icon: "icon_sun", desc: "Alle Krieger schlagen 40 Sekunden lang 20 % härter zu.", cost: 40, time: 40, attack: 1.2 },
    { id: "rain", name: "Segen des Regens", icon: "icon_rain", desc: "Alle Dorfbewohner sammeln 60 Sekunden lang 25 % schneller.", cost: 30, time: 60, gather: 1.25 },
    { id: "serpent", name: "Segen der Federschlange", icon: "icon_serpent", desc: "Alle Krieger laufen 40 Sekunden lang 15 % schneller, und alle Einheiten heilen 1,5 Leben je Sekunde.", cost: 50, time: 40, speed: 1.15, mend: 1.5 },
  ],
  effects: [
    { stat: "speed", sel: "infantry", mul: 1.08 }, { stat: "hp", sel: "infantry", mul: 1.05 }, { stat: "speed", sel: "villager", mul: 1.06 },
    { stat: "trainTime", sel: "barracks", mul: 0.82 }, { stat: "carry", sel: "villager", mul: 1.15 },
    { stat: "armorMelee", sel: "spearman", add: -1 },
    { stat: "attack", sel: "tower", add: -1 },
  ] });
