// IMPERIA – Technologien. effects: { stat, sel, mul | add }, sel = Einheiten-/Gebäude-id oder tag.
// Werte: hp attack range reload armorMelee armorPierce speed los carry buildRate trainTime regen
//        gather.food gather.farm gather.hunt gather.wood gather.gold gather.stone  – oder sel:"player" mit stat "plunder"
tech("age2", { name: "Zeit der Feldherren", desc: "Zweites Zeitalter: Schwerter, Bögen, Reiter, Türme und die Spezialeinheit.", at: "towncenter", age: 1, ageUp: 2, icon: "icon_age",
  cost: { food: 400, gold: 100 }, time: 50, needs: { count: 2, of: ["barracks", "mill", "farmstead", "lumbercamp", "mine", "quarry", "smithy"] } });
tech("age3", { name: "Zeit der Imperien", desc: "Drittes Zeitalter: Katapulte und die Technologie deines Volkes.", at: "towncenter", age: 2, ageUp: 3, icon: "icon_age",
  cost: { food: 750, gold: 400 }, time: 70, needs: { count: 2, of: ["archery", "stable", "siegeworks", "smithy", "market", "temple"] } });

tech("loom", { name: "Webstuhl", desc: "Dorfbewohner: +15 Leben, +1/+1 Rüstung.", at: "towncenter", age: 1, icon: "icon_loom", cost: { gold: 50 }, time: 20,
  effects: [{ stat: "hp", sel: "villager", add: 15 }, { stat: "armorMelee", sel: "villager", add: 1 }, { stat: "armorPierce", sel: "villager", add: 1 }] });
tech("wheelbarrow", { name: "Schubkarre", desc: "Dorfbewohner tragen +50 % und gehen 10 % schneller.", at: "towncenter", age: 2, icon: "icon_wheelbarrow", cost: { food: 150, wood: 60 }, time: 45,
  effects: [{ stat: "carry", sel: "villager", mul: 1.5 }, { stat: "speed", sel: "villager", mul: 1.1 }] });

tech("plow", { name: "Pflug", desc: "Felder liefern 18 % schneller.", at: "farmstead", age: 1, icon: "icon_plow", cost: { food: 60, wood: 90 }, time: 28, effects: [{ stat: "gather.farm", sel: "villager", mul: 1.18 }] });
tech("croprotation", { name: "Fruchtfolge", desc: "Felder liefern weitere 18 % schneller.", at: "farmstead", age: 2, requires: ["plow"], icon: "icon_crops", cost: { food: 120, wood: 160 }, time: 40, effects: [{ stat: "gather.farm", sel: "villager", mul: 1.18 }] });
tech("doubleaxe", { name: "Doppelaxt", desc: "Holz wird 20 % schneller geschlagen.", at: "lumbercamp", age: 1, icon: "icon_axe", cost: { food: 80, wood: 50 }, time: 25, effects: [{ stat: "gather.wood", sel: "villager", mul: 1.2 }] });
tech("bowsaw", { name: "Bügelsäge", desc: "Holz wird weitere 20 % schneller geschlagen.", at: "lumbercamp", age: 2, requires: ["doubleaxe"], icon: "icon_saw", cost: { food: 140, wood: 100 }, time: 38, effects: [{ stat: "gather.wood", sel: "villager", mul: 1.2 }] });
tech("goldmining", { name: "Goldwäsche", desc: "Gold wird 20 % schneller abgebaut.", at: "mine", age: 1, icon: "icon_goldmining", cost: { food: 90, wood: 70 }, time: 28, effects: [{ stat: "gather.gold", sel: "villager", mul: 1.2 }] });
tech("stonemining", { name: "Steinmetzkunst", desc: "Stein wird 25 % schneller abgebaut.", at: "quarry", age: 1, icon: "icon_stonemining", cost: { food: 80, wood: 60 }, time: 28, effects: [{ stat: "gather.stone", sel: "villager", mul: 1.25 }] });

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
tech("conscription", { name: "Wehrpflicht", desc: "Dorfbewohner können als Miliz zu den Waffen greifen und wieder an die Arbeit gehen. Militärgebäude bilden 25 % schneller aus.", at: "barracks", age: 2, icon: "icon_conscription", cost: { food: 180, gold: 80 }, time: 40,
  effects: ["barracks", "archery", "stable", "siegeworks"].map(s => ({ stat: "trainTime", sel: s, mul: 0.8 })) });
tech("fortification", { name: "Befestigungslehre", desc: "Erlaubt Steinmauern und Tore.", at: "barracks", age: 2, icon: "icon_fortify", cost: { food: 80, wood: 100 }, time: 28, effects: [] });
tech("masonry", { name: "Mauerwerk", desc: "Gebäude: +20 % Leben, +1/+1 Rüstung.", at: "quarry", age: 2, icon: "icon_masonry", cost: { food: 120, stone: 90 }, time: 36,
  effects: [{ stat: "hp", sel: "building", mul: 1.2 }, { stat: "armorMelee", sel: "building", add: 1 }, { stat: "armorPierce", sel: "building", add: 1 }] });
tech("ballistics", { name: "Ballistik", desc: "Katapulte: +1 Reichweite, 20 % schneller geladen. Rammen: 15 % schneller.", at: "siegeworks", age: 3, icon: "icon_ballistics", cost: { wood: 220, gold: 160 }, time: 45,
  effects: [{ stat: "range", sel: "catapult", add: 1 }, { stat: "reload", sel: "catapult", mul: 0.8 }, { stat: "speed", sel: "ram", mul: 1.15 }] });

// ---- Handel und Heilkunst ----
tech("coinage", { name: "Münzprägung", desc: "Gold wird 15 % schneller abgebaut, Dorfbewohner gehen 5 % schneller.", at: "market", age: 2, icon: "icon_coinage", cost: { food: 140, wood: 100 }, time: 35,
  effects: [{ stat: "gather.gold", sel: "villager", mul: 1.15 }, { stat: "speed", sel: "villager", mul: 1.05 }] });
tech("medicine", { name: "Heilkunst", desc: "Infanterie, Bogenschützen und Reiter heilen sich langsam selbst.", at: "temple", age: 3, icon: "icon_medicine", cost: { food: 220, gold: 140 }, time: 45,
  effects: ["infantry", "archer", "cavalry"].map(s => ({ stat: "regen", sel: s, add: 0.4 })) });

// ---- Aufwertungen: upgrade gibt der Einheit Namen und Rang (Abzeichen im Spiel) ----
tech("spearman2", { name: "Hellebardiere", desc: "Speerkämpfer werden zu Hellebardieren: +18 Leben, +2 Angriff, +1 Rüstung im Nahkampf.", at: "barracks", age: 2, upgrade: { spearman: "Hellebardier" }, icon: "unit:spearman", cost: { food: 130, gold: 50 }, time: 32,
  effects: [{ stat: "hp", sel: "spearman", add: 18 }, { stat: "attack", sel: "spearman", add: 2 }, { stat: "armorMelee", sel: "spearman", add: 1 }] });
tech("swordsman2", { name: "Langschwertkämpfer", desc: "Schwertkämpfer werden zu Langschwertkämpfern: +22 Leben, +3 Angriff.", at: "barracks", age: 3, upgrade: { swordsman: "Langschwertkämpfer" }, icon: "unit:swordsman", cost: { food: 220, gold: 110 }, time: 42,
  effects: [{ stat: "hp", sel: "swordsman", add: 22 }, { stat: "attack", sel: "swordsman", add: 3 }] });
tech("archer2", { name: "Meisterschützen", desc: "Bogenschützen werden zu Meisterschützen: +10 Leben, +2 Angriff.", at: "archery", age: 3, upgrade: { archer: "Meisterschütze" }, icon: "unit:archer", cost: { food: 170, gold: 140 }, time: 42,
  effects: [{ stat: "hp", sel: "archer", add: 10 }, { stat: "attack", sel: "archer", add: 2 }] });
tech("cavalry2", { name: "Schwere Reiterei", desc: "Reiter werden zu schweren Reitern: +30 Leben, +3 Angriff, +1 Rüstung.", at: "stable", age: 3, upgrade: { cavalry: "Schwerer Reiter" }, icon: "unit:cavalry", cost: { food: 260, gold: 150 }, time: 48,
  effects: [{ stat: "hp", sel: "cavalry", add: 30 }, { stat: "attack", sel: "cavalry", add: 3 }, { stat: "armorMelee", sel: "cavalry", add: 1 }] });
tech("ram2", { name: "Belagerungsrammen", desc: "Rammen werden zu Belagerungsrammen: +80 Leben, 15 % schnellere Stöße.", at: "siegeworks", age: 3, upgrade: { ram: "Belagerungsramme" }, icon: "unit:ram", cost: { wood: 200, gold: 100 }, time: 40,
  effects: [{ stat: "hp", sel: "ram", add: 80 }, { stat: "reload", sel: "ram", mul: 0.85 }] });
const ELITE = [["roman", "legionary", "Prätorianer", "Prätorianer: +25 Leben, +2 Angriff, +1/+1 Rüstung.", 1], ["viking", "berserker", "Wolfshaut-Berserker", "Wolfshaut-Berserker: +25 Leben, +3 Angriff.", 0], ["japan", "samurai", "Hatamoto", "Hatamoto: +25 Leben, +2 Angriff, +1/+1 Rüstung.", 1], ["mongol", "keshig", "Torghut", "Torghut: +25 Leben, +2 Angriff, +1/+1 Rüstung.", 1], ["aztec", "jaguar", "Ozelotl-Meister", "Ozelotl-Meister: +25 Leben, +3 Angriff.", 0]];
for (const [f, u, name, desc, armor] of ELITE) tech(u + "2", { name, desc, at: "castle", age: 3, faction: f, upgrade: { [u]: name }, icon: "unit:" + u, cost: { food: 320, gold: 240 }, time: 55,
  effects: [{ stat: "hp", sel: u, add: 25 }, { stat: "attack", sel: u, add: armor ? 2 : 3 }, { stat: "armorMelee", sel: u, add: armor }, { stat: "armorPierce", sel: u, add: armor }] });

// ---- Technologien der Völker ----
// formation schaltet eine Volksformation frei. melee/pierce = Anteil des erlittenen Schadens, reload > 1 = langsamere Schläge.
// Kampfweisen der Völker: free = kommen beim Aufstieg in die zweite Zeit von selbst. slot 1 = Schlachtordnung, slot 2 = Angriffsbewegung.
// Die Meisterschaften weiter unten (Testudo, Schildwall, Kranichflügel) ersetzen in der dritten Zeit die Schlachtordnung durch eine stärkere.
const kampfweise = (id, faction, icon, f) => tech(id, { name: f.name, desc: f.desc + " Ab fünf Mann, ohne Forschung.", at: "barracks", age: 2, free: true, faction, icon, cost: {}, time: 1, formation: f, effects: [] });
kampfweise("roofshield", "roman", "icon_testudo", { slot: 1, name: "Schilddach", desc: "Dicht an dicht, Schilde hoch: fast halber Pfeilschaden, aber langsam.", who: ["infantry"], shape: "block", pierce: 0.55, speed: 0.75, reload: 1.12 });
kampfweise("maniple", "roman", "icon_form4", { slot: 2, name: "Manipelordnung", desc: "Haufen auf Lücke wie auf dem Schachbrett: die hinteren rücken nach, alle schlagen und schießen schneller.", who: ["infantry", "archer"], shape: "checker", reload: 0.92, pierce: 0.92 });
kampfweise("shieldrow", "viking", "icon_shieldwall", { slot: 1, name: "Schildreihe", desc: "Rundschild an Rundschild: weniger Schaden von vorn, dafür langsam.", who: ["infantry"], shape: "line", melee: 0.82, pierce: 0.8, speed: 0.75, reload: 1.06 });
kampfweise("boarsnout", "viking", "icon_form3", { slot: 2, name: "Eberkopf", desc: "Svinfylking: im Laufschritt als Keil in die Reihen. Schneller und härter, aber offen für Pfeile.", who: ["infantry"], shape: "wedge", speed: 1.12, attack: 1.12, pierce: 1.1 });
kampfweise("crescent", "japan", "icon_cranewing", { slot: 1, name: "Halbmond", desc: "Engetsu: die Flügel greifen um den Feind herum. Mehr Angriff, etwas verwundbarer.", who: ["infantry", "cavalry"], shape: "wings", attack: 1.1, melee: 1.05 });
kampfweise("arrowhead", "japan", "icon_form3", { slot: 2, name: "Pfeilspitze", desc: "Hōshi: Reiter und Fußvolk stoßen als schneller Keil vor.", who: ["infantry", "cavalry"], shape: "wedge", speed: 1.1, attack: 1.06 });
kampfweise("windring", "mongol", "icon_cranewing", { slot: 1, name: "Pfeilring", desc: "Die Reiter schwärmen in weitem Bogen um den Feind und schießen schneller, stehen dafür lockerer.", who: ["cavalry"], shape: "wings", reload: 0.9, melee: 1.08 });
kampfweise("ridersweep", "mongol", "icon_form3", { slot: 2, name: "Reitersturm", desc: "Als Keil im gestreckten Galopp: schneller und härter, aber offen für Pfeile.", who: ["cavalry"], shape: "wedge", speed: 1.12, attack: 1.08, pierce: 1.08 });
kampfweise("netline", "aztec", "icon_form4", { slot: 1, name: "Lockere Reihen", desc: "Weit auseinander und immer in Bewegung: ein Drittel weniger Pfeilschaden, im Nahkampf etwas verwundbarer.", who: ["infantry", "archer"], shape: "checker", pierce: 0.67, melee: 1.06 });
kampfweise("flowerwar", "aztec", "icon_form3", { slot: 2, name: "Blumenkrieg", desc: "Mit Gesang und Federn mitten hinein: schneller und härter, aber offen für Pfeile.", who: ["infantry"], shape: "wedge", speed: 1.12, attack: 1.1, pierce: 1.08 });
tech("testudo", { name: "Testudo", desc: "Schaltet die Schildkröte frei: ab fünf Mann Infanterie prallen drei Viertel des Pfeilschadens ab, dafür langsam. Infanterie dauerhaft +1 Rüstung gegen Fernkampf.", at: "barracks", age: 3, faction: "roman", icon: "icon_testudo", cost: { food: 300, gold: 220 }, time: 45,
  formation: { name: "Testudo", desc: "Schild an Schild, auch über den Köpfen.", who: ["infantry"], shape: "block", melee: 0.9, pierce: 0.25, speed: 0.65, reload: 1.2 },
  effects: [{ stat: "armorPierce", sel: "infantry", add: 1 }] });
tech("shieldwall", { name: "Schildwall", desc: "Schaltet den Schildwall frei: ab fünf Mann Infanterie ein Drittel weniger Schaden im Nahkampf und gegen Pfeile, dafür langsam.", at: "barracks", age: 3, faction: "viking", icon: "icon_shieldwall", cost: { food: 280, gold: 200 }, time: 45,
  formation: { name: "Schildwall", desc: "Überlappende Rundschilde in breiter Reihe.", who: ["infantry"], shape: "line", melee: 0.67, pierce: 0.65, speed: 0.65, reload: 1.1 }, effects: [] });
tech("cranewing", { name: "Kranichflügel", desc: "Schaltet Kakuyoku frei: Die Flügel ziehen vor und umfassen den Feind. Ab fünf Mann Infanterie oder Reitern 20 % mehr Angriff, aber 10 % mehr Schaden im Nahkampf.", at: "barracks", age: 3, faction: "japan", icon: "icon_cranewing", cost: { food: 280, gold: 200 }, time: 45,
  formation: { name: "Kranichflügel", desc: "Kakuyoku no jin: Mitte zurück, Flügel vor.", who: ["infantry", "cavalry"], shape: "wings", melee: 1.1, attack: 1.2 }, effects: [] });
tech("plunder", { name: "Plünderei", desc: "Zerstörte feindliche Gebäude bringen Gold (30 % ihres Werts, mindestens 25).", at: "barracks", age: 2, faction: "viking", icon: "icon_plunder", cost: { food: 180, gold: 60 }, time: 35,
  effects: [{ stat: "plunder", sel: "player", add: 30 }] });
tech("bushido", { name: "Bushido", desc: "Infanterie und Reiter greifen 18 % schneller an.", at: "barracks", age: 3, faction: "japan", icon: "icon_bushido", cost: { food: 300, gold: 220 }, time: 45,
  effects: [{ stat: "reload", sel: "infantry", mul: 0.82 }, { stat: "reload", sel: "cavalry", mul: 0.82 }] });
tech("hornbow", { name: "Hornbogen", desc: "Reflexbögen aus Horn und Sehne: Reiterschützen +1 Angriff und +0,75 Reichweite.", at: "archery", age: 3, faction: "mongol", icon: "icon_arrow2", cost: { food: 260, gold: 220 }, time: 45,
  effects: [{ stat: "attack", sel: "horsearcher", add: 1 }, { stat: "range", sel: "horsearcher", add: 0.75 }] });
tech("obsidian", { name: "Obsidianklingen", desc: "Frisch geschlagener Vulkanstein, schärfer als Stahl: Infanterie +2 Angriff, Atlatl-Werfer +1 Angriff und +0,5 Reichweite.", at: "barracks", age: 3, faction: "aztec", icon: "icon_sword2", cost: { food: 280, gold: 200 }, time: 45,
  effects: [{ stat: "attack", sel: "infantry", add: 2 }, { stat: "attack", sel: "atlatl", add: 1 }, { stat: "range", sel: "atlatl", add: 0.5 }] });
tech("viae", { name: "Straßenbau", desc: "Gepflasterte Wege für die Legionen: Infanterie und Belagerungsgerät 6 % schneller, Dorfbewohner tragen 10 % mehr.", at: "market", age: 2, faction: "roman", icon: "icon_wheelbarrow", cost: { food: 180, stone: 120 }, time: 40,
  effects: [{ stat: "speed", sel: "infantry", mul: 1.06 }, { stat: "speed", sel: "siege", mul: 1.06 }, { stat: "carry", sel: "villager", mul: 1.1 }] });
tech("nerge", { name: "Große Treibjagd", desc: "Nerge: Das ganze Heer übt im Ring der Jagd. Wild bringt 40 % schneller Nahrung, Reiter sehen eine Kachel weiter und werden 12 % schneller ausgebildet.", at: "stable", age: 2, faction: "mongol", icon: "unit:horsearcher", cost: { food: 140, wood: 100 }, time: 35,
  effects: [{ stat: "gather.hunt", sel: "villager", mul: 1.4 }, { stat: "los", sel: "cavalry", add: 1 }, { stat: "trainTime", sel: "stable", mul: 0.88 }] });
tech("calmecac", { name: "Calmecac", desc: "Die Schule der Krieger und Priester: Infanterie +10 Leben, die Kaserne bildet 12 % schneller aus.", at: "temple", age: 2, faction: "aztec", icon: "icon_conscription", cost: { food: 180, gold: 80 }, time: 38,
  effects: [{ stat: "hp", sel: "infantry", add: 10 }, { stat: "trainTime", sel: "barracks", mul: 0.88 }] });
