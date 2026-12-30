// IMPERIA – Technologien. effects: { stat, sel, mul | add }, sel = Einheiten-/Gebäude-id oder tag.
// Werte: hp attack range reload armorMelee armorPierce speed los carry buildRate trainTime regen
//        gather.food gather.farm gather.hunt gather.wood gather.gold gather.stone  – oder sel:"player" mit stat "plunder"
tech("age2", { name: "Zeit der Feldherren", desc: "Zweites Zeitalter: Schwerter, Bögen, Reiter, Türme und die Spezialeinheit.", at: "towncenter", age: 1, ageUp: 2, icon: "icon_age",
  cost: { food: 400, gold: 100 }, time: 50, needs: { count: 2, of: ["barracks", "mill", "lumbercamp", "mine", "smithy"] } });
tech("age3", { name: "Zeit der Imperien", desc: "Drittes Zeitalter: Katapulte und die Technologie deines Volkes.", at: "towncenter", age: 2, ageUp: 3, icon: "icon_age",
  cost: { food: 750, gold: 400 }, time: 70, needs: { count: 2, of: ["archery", "stable", "siegeworks", "smithy"] } });

tech("loom", { name: "Webstuhl", desc: "Dorfbewohner: +15 Leben, +1/+1 Rüstung.", at: "towncenter", age: 1, icon: "icon_loom", cost: { gold: 50 }, time: 20,
  effects: [{ stat: "hp", sel: "villager", add: 15 }, { stat: "armorMelee", sel: "villager", add: 1 }, { stat: "armorPierce", sel: "villager", add: 1 }] });
tech("wheelbarrow", { name: "Schubkarre", desc: "Dorfbewohner tragen +50 % und gehen 10 % schneller.", at: "towncenter", age: 2, icon: "icon_wheelbarrow", cost: { food: 150, wood: 60 }, time: 45,
  effects: [{ stat: "carry", sel: "villager", mul: 1.5 }, { stat: "speed", sel: "villager", mul: 1.1 }] });

tech("plow", { name: "Pflug", desc: "Felder liefern 18 % schneller.", at: "mill", age: 1, icon: "icon_plow", cost: { food: 60, wood: 90 }, time: 28, effects: [{ stat: "gather.farm", sel: "villager", mul: 1.18 }] });
tech("croprotation", { name: "Fruchtfolge", desc: "Felder liefern weitere 18 % schneller.", at: "mill", age: 2, requires: ["plow"], icon: "icon_crops", cost: { food: 120, wood: 160 }, time: 40, effects: [{ stat: "gather.farm", sel: "villager", mul: 1.18 }] });
tech("doubleaxe", { name: "Doppelaxt", desc: "Holz wird 20 % schneller geschlagen.", at: "lumbercamp", age: 1, icon: "icon_axe", cost: { food: 80, wood: 50 }, time: 25, effects: [{ stat: "gather.wood", sel: "villager", mul: 1.2 }] });
tech("bowsaw", { name: "Bügelsäge", desc: "Holz wird weitere 20 % schneller geschlagen.", at: "lumbercamp", age: 2, requires: ["doubleaxe"], icon: "icon_saw", cost: { food: 140, wood: 100 }, time: 38, effects: [{ stat: "gather.wood", sel: "villager", mul: 1.2 }] });
tech("goldmining", { name: "Goldwäsche", desc: "Gold wird 20 % schneller abgebaut.", at: "mine", age: 1, icon: "icon_goldmining", cost: { food: 90, wood: 70 }, time: 28, effects: [{ stat: "gather.gold", sel: "villager", mul: 1.2 }] });
tech("stonemining", { name: "Steinbruch", desc: "Stein wird 25 % schneller abgebaut.", at: "mine", age: 1, icon: "icon_stonemining", cost: { food: 80, wood: 60 }, time: 28, effects: [{ stat: "gather.stone", sel: "villager", mul: 1.25 }] });

tech("blades1", { name: "Geschmiedete Klingen", desc: "Infanterie und Reiter: +1 Angriff.", at: "smithy", age: 1, icon: "icon_sword1", cost: { food: 120, gold: 30 }, time: 30,
  effects: [{ stat: "attack", sel: "infantry", add: 1 }, { stat: "attack", sel: "cavalry", add: 1 }] });
tech("blades2", { name: "Gehärteter Stahl", desc: "Infanterie und Reiter: +2 Angriff.", at: "smithy", age: 3, requires: ["blades1"], icon: "icon_sword2", cost: { food: 260, gold: 140 }, time: 45,
  effects: [{ stat: "attack", sel: "infantry", add: 2 }, { stat: "attack", sel: "cavalry", add: 2 }] });
tech("armor1", { name: "Schuppenpanzer", desc: "Infanterie und Reiter: +1/+1 Rüstung.", at: "smithy", age: 2, icon: "icon_armor1", cost: { food: 130, gold: 50 }, time: 32,
  effects: ["infantry", "cavalry"].flatMap(s => [{ stat: "armorMelee", sel: s, add: 1 }, { stat: "armorPierce", sel: s, add: 1 }]) });
tech("armor2", { name: "Kettenpanzer", desc: "Infanterie und Reiter: +1/+2 Rüstung.", at: "smithy", age: 3, requires: ["armor1"], icon: "icon_armor2", cost: { food: 260, gold: 150 }, time: 48,
  effects: ["infantry", "cavalry"].flatMap(s => [{ stat: "armorMelee", sel: s, add: 1 }, { stat: "armorPierce", sel: s, add: 2 }]) });
tech("arrows1", { name: "Befiederung", desc: "Bogenschützen, Türme und Dorfzentren: +1 Angriff, +0,5 Reichweite.", at: "smithy", age: 2, icon: "icon_arrow1", cost: { food: 90, gold: 60 }, time: 30,
  effects: ["archer", "tower", "towncenter"].flatMap(s => [{ stat: "attack", sel: s, add: 1 }, { stat: "range", sel: s, add: 0.5 }]) });
tech("arrows2", { name: "Panzerbrechende Spitzen", desc: "Bogenschützen, Türme und Dorfzentren: +2 Angriff, +0,5 Reichweite.", at: "smithy", age: 3, requires: ["arrows1"], icon: "icon_arrow2", cost: { food: 200, gold: 160 }, time: 45,
  effects: ["archer", "tower", "towncenter"].flatMap(s => [{ stat: "attack", sel: s, add: 2 }, { stat: "range", sel: s, add: 0.5 }]) });
tech("leather1", { name: "Gepolsterte Rüstung", desc: "Bogenschützen: +1/+1 Rüstung.", at: "archery", age: 2, icon: "icon_shield1", cost: { food: 100, gold: 40 }, time: 28,
  effects: [{ stat: "armorMelee", sel: "archer", add: 1 }, { stat: "armorPierce", sel: "archer", add: 1 }] });
tech("horseshoe", { name: "Hufbeschlag", desc: "Reiter: +20 Leben, 10 % schneller.", at: "stable", age: 2, icon: "icon_horseshoe", cost: { food: 180, gold: 60 }, time: 35,
  effects: [{ stat: "hp", sel: "cavalry", add: 20 }, { stat: "speed", sel: "cavalry", mul: 1.1 }] });
tech("conscription", { name: "Wehrpflicht", desc: "Militärgebäude bilden 25 % schneller aus.", at: "barracks", age: 2, icon: "icon_conscription", cost: { food: 180, gold: 80 }, time: 40,
  effects: ["barracks", "archery", "stable", "siegeworks"].map(s => ({ stat: "trainTime", sel: s, mul: 0.8 })) });
tech("masonry", { name: "Mauerwerk", desc: "Gebäude: +20 % Leben, +1/+1 Rüstung.", at: "smithy", age: 2, icon: "icon_masonry", cost: { food: 120, stone: 90 }, time: 36,
  effects: [{ stat: "hp", sel: "building", mul: 1.2 }, { stat: "armorMelee", sel: "building", add: 1 }, { stat: "armorPierce", sel: "building", add: 1 }] });
tech("ballistics", { name: "Ballistik", desc: "Katapulte: +1 Reichweite, 20 % schneller geladen. Rammen: 15 % schneller.", at: "siegeworks", age: 3, icon: "icon_ballistics", cost: { wood: 220, gold: 160 }, time: 45,
  effects: [{ stat: "range", sel: "catapult", add: 1 }, { stat: "reload", sel: "catapult", mul: 0.8 }, { stat: "speed", sel: "ram", mul: 1.15 }] });

// ---- Technologien der Völker ----
tech("testudo", { name: "Testudo", desc: "Schildkrötenformation: Infanterie +4 Rüstung gegen Fernkampf.", at: "barracks", age: 3, faction: "roman", icon: "icon_testudo", cost: { food: 300, gold: 220 }, time: 45,
  effects: [{ stat: "armorPierce", sel: "infantry", add: 4 }] });
tech("plunder", { name: "Plünderei", desc: "Zerstörte feindliche Gebäude bringen Gold (30 % ihres Werts, mindestens 25).", at: "barracks", age: 2, faction: "viking", icon: "icon_plunder", cost: { food: 180, gold: 60 }, time: 35,
  effects: [{ stat: "plunder", sel: "player", add: 30 }] });
tech("bushido", { name: "Bushido", desc: "Infanterie und Reiter greifen 18 % schneller an.", at: "barracks", age: 3, faction: "japan", icon: "icon_bushido", cost: { food: 300, gold: 220 }, time: 45,
  effects: [{ stat: "reload", sel: "infantry", mul: 0.82 }, { stat: "reload", sel: "cavalry", mul: 0.82 }] });
