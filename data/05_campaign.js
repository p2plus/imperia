// IMPERIA – Kampagne: drei Feldzüge zu je drei Missionen. Spieler 0 ist der Mensch.
// goals.type: conquer, build, have, age, tech, gather, kill, raze, survive (count = Anzahl bzw. Sekunden). events: Nachrichten, Nachschub, Überfälle.
mission("roman1", { campaign: "roman", title: "Das Lager am Fluss", seed: 11, size: 96, climate: 0,
  briefing: "Claudia Severa soll das Grenzland befestigen. Errichte ein Lager, versorge die Siedler und bilde die ersten Legionäre aus. Räuber aus dem Norden streifen bereits umher.",
  victory: "Das Lager steht. Rom hat wieder ein Tor zum Norden.",
  players: [{ faction: "roman", name: "Claudia Severa", res: { food: 300, wood: 350, gold: 200, stone: 150 } }, { faction: "viking", name: "Räuber", difficulty: 1, peace: 900, res: { food: 100, wood: 100, gold: 0, stone: 0 } }],
  goals: [{ type: "build", what: "barracks", text: "Baue eine Kaserne" }, { type: "age", count: 2, text: "Erreiche das zweite Zeitalter" }, { type: "have", what: "legionary", count: 6, text: "Halte 6 Legionäre unter Waffen" }],
  events: [{ at: 5, text: "Tipp: Dorfbewohner auswählen und mit Rechtsklick auf Bäume, Beeren oder Gold schicken." }, { at: 60, text: "Tipp: Häuser erhöhen die Bevölkerungsgrenze." }, { at: 300, text: "Späher melden: Räuber nähern sich aus dem Norden!", player: 1, units: { spearman: 3 }, attack: true }, { at: 540, text: "Ein zweiter Räubertrupp greift an!", player: 1, units: { spearman: 5 }, attack: true }] });
mission("roman2", { campaign: "roman", title: "Der Wall", seed: 24, size: 96, climate: 1, 
  briefing: "Die Nordmänner sammeln sich zum Sturm. Halte die Stellung 20 Minuten lang. Mauern, Türme und die Schildkröte deiner Legion entscheiden diesen Winter.",
  victory: "Der Sturm ist gebrochen. Der Wall hält.",
  players: [{ faction: "roman", name: "Marcus Valerius", age: 2, res: { food: 500, wood: 600, gold: 300, stone: 600 }, units: { legionary: 3, archer: 3 } }, { faction: "viking", name: "Halvar der Rote", difficulty: 1, peace: 1200, age: 2 }],
  goals: [{ type: "build", what: "tower", count: 3, text: "Errichte 3 Türme" }, { type: "survive", count: 1200, text: "Überstehe 20 Minuten" }],
  events: [{ at: 240, text: "Hörner im Schnee: die erste Welle kommt!", player: 1, units: { spearman: 6 }, attack: true }, { at: 480, text: "Berserker am Wall!", player: 1, units: { berserker: 5, axethrower: 3 }, attack: true }, { at: 600, text: "Nachschub aus dem Süden ist eingetroffen.", player: 0, units: { legionary: 4 }, res: { food: 300, stone: 200 } }, { at: 780, text: "Sie bringen Rammen!", player: 1, units: { berserker: 6, ram: 2, spearman: 4 }, attack: true }, { at: 1050, text: "Halvars letzter Ansturm!", player: 1, units: { berserker: 10, axethrower: 6, ram: 2 }, attack: true }] });
mission("roman3", { campaign: "roman", title: "Adler im Norden", seed: 37, size: 128, climate: 1,
  briefing: "Genug verteidigt. Führe die Legion ins Herz des Nordens und beende die Überfälle ein für alle Mal.",
  victory: "Halvars Halle liegt in Asche. Der Norden schweigt.",
  players: [{ faction: "roman", name: "Titus Aquila", age: 2, res: { food: 500, wood: 500, gold: 350, stone: 300 }, units: { legionary: 4 } }, { faction: "viking", name: "Halvar der Rote", difficulty: 2, age: 2, peace: 420 }],
  goals: [{ type: "tech", what: "testudo", text: "Erforsche die Testudo" }, { type: "conquer", text: "Besiege Halvar den Roten" }],
  events: [{ at: 600, text: "Freiwillige schließen sich der Legion an.", player: 0, units: { cavalry: 4 } }] });

mission("viking1", { campaign: "viking", title: "Neues Ufer", seed: 42, size: 96, climate: 1,
  briefing: "Astrid Eisenfaust hat ein leeres Ufer voller Wälder gefunden. Schlage Holz, errichte Häuser und sammle eine Schar, bevor der Winter kommt.",
  victory: "Rauch steigt aus den Dächern. Dieses Land gehört jetzt euch.",
  players: [{ faction: "viking", name: "Astrid Eisenfaust" }, { faction: "japan", name: "Fremde Siedler", difficulty: 1, peace: 1500 }],
  goals: [{ type: "gather", what: "wood", count: 1500, text: "Sammle 1500 Holz" }, { type: "build", what: "house", count: 4, text: "Baue 4 Häuser" }, { type: "have", what: "spearman", count: 8, text: "Sammle 8 Speerkämpfer um dich" }],
  events: [{ at: 5, text: "Tipp: Das Holzfällerlager gehört direkt an den Waldrand." }, { at: 420, text: "Fremde Krieger sind gesichtet worden!", player: 1, units: { spearman: 4 }, attack: true }] });
mission("viking2", { campaign: "viking", title: "Gold und Feuer", seed: 58, size: 96, climate: 0,
  briefing: "Die Schatzkammern der Römer sind voll. Lerne die Plünderei, brenne ihre Gebäude nieder und verschwinde, ehe Verstärkung eintrifft. Dir bleiben 25 Minuten.",
  victory: "Die Schiffe liegen tief im Wasser, so schwer ist die Beute.",
  timeLimit: 1500,
  players: [{ faction: "viking", name: "Astrid Eisenfaust", age: 2, res: { food: 500, wood: 400, gold: 250, stone: 100 }, units: { berserker: 6 } }, { faction: "roman", name: "Marcus Valerius", difficulty: 1, peace: 1500, age: 2 }],
  goals: [{ type: "tech", what: "plunder", text: "Erforsche die Plünderei" }, { type: "raze", count: 8, text: "Zerstöre 8 römische Gebäude" }],
  events: [{ at: 300, text: "Weitere Boote legen an.", player: 0, units: { berserker: 3, ram: 1 } }, { at: 1200, text: "Römische Verstärkung ist unterwegs! Noch 5 Minuten.", player: 1, units: { legionary: 8 } }] });
mission("viking3", { campaign: "viking", title: "Drei Kronen", seed: 63, size: 128, climate: 0,
  briefing: "Römer und Japaner streiten um dieselben Täler. Beide sollen sich vor den Nordmännern beugen.",
  victory: "Drei Kronen auf einem Haupt. Die Skalden werden davon singen.",
  players: [{ faction: "viking", name: "Sigrun Wolfsschild", age: 2, res: { food: 500, wood: 600, gold: 300, stone: 200 }, units: { berserker: 4 } }, { faction: "roman", name: "Titus Aquila", difficulty: 1, peace: 480 }, { faction: "japan", name: "Kenshin Mori", difficulty: 2, peace: 600 }],
  goals: [{ type: "conquer", text: "Besiege Römer und Japaner" }] });

mission("japan1", { campaign: "japan", title: "Die stillen Felder", seed: 71, size: 96, climate: 2,
  briefing: "Tomoe Hayashi soll ein verlassenes Tal neu bestellen. Volle Speicher sind die Grundlage jeder Armee.",
  victory: "Die Felder stehen in voller Reife. Das Tal lebt.",
  players: [{ faction: "japan", name: "Tomoe Hayashi" }, { faction: "viking", name: "Plünderer", difficulty: 1, peace: 1500 }],
  goals: [{ type: "build", what: "farm", count: 6, text: "Lege 6 Felder an" }, { type: "tech", what: "plow", text: "Erforsche den Pflug" }, { type: "gather", what: "food", count: 1800, text: "Ernte 1800 Nahrung" }],
  events: [{ at: 5, text: "Tipp: Baue zuerst einen Bauernhof und lege die Felder rundherum an. Eine Mühle daneben bringt 15 % mehr Ertrag." }, { at: 400, text: "Plünderer wollen eure Ernte!", player: 1, units: { spearman: 4 }, attack: true }, { at: 700, text: "Die Plünderer kehren zurück!", player: 1, units: { spearman: 7 }, attack: true }] });
mission("japan2", { campaign: "japan", title: "Pfeile im Nebel", seed: 86, size: 96, climate: 0, weather: "fog",
  briefing: "Dichter Nebel liegt über den Hügeln. Besetze die Anhöhen, denn wer von oben kämpft, trifft härter. Schlage 40 Angreifer zurück.",
  victory: "Als der Nebel sich hebt, steht nur noch dein Banner.",
  players: [{ faction: "japan", name: "Aiko Tachibana", age: 2, res: { food: 450, wood: 500, gold: 400, stone: 300 }, units: { archer: 6, samurai: 2 } }, { faction: "roman", name: "Claudia Severa", difficulty: 1, age: 2, peace: 700 }],
  goals: [{ type: "kill", count: 40, text: "Besiege 40 feindliche Einheiten" }],
  events: [{ at: 200, text: "Schritte im Nebel …", player: 1, units: { swordsman: 6 }, attack: true }, { at: 420, text: "Reiter! Haltet die Speere bereit!", player: 1, units: { cavalry: 6 }, attack: true }, { at: 640, text: "Die Legion rückt vor.", player: 1, units: { legionary: 8, archer: 4 }, attack: true }, { at: 860, text: "Eine weitere Kohorte!", player: 1, units: { legionary: 8, swordsman: 6 }, attack: true }, { at: 1100, text: "Der letzte Angriff!", player: 1, units: { legionary: 10, cavalry: 5 }, attack: true }] });
mission("japan3", { campaign: "japan", title: "Der Weg des Schwertes", seed: 95, size: 128, climate: 2,
  briefing: "Kenshin Mori vereint die Klans. Meistere den Bushido und besiege die beiden Heerführer, die das Tal beanspruchen.",
  victory: "Ein Tal, ein Banner, ein Weg.",
  players: [{ faction: "japan", name: "Kenshin Mori", age: 2, res: { food: 600, wood: 600, gold: 350, stone: 250 }, units: { samurai: 4 } }, { faction: "viking", name: "Halvar der Rote", difficulty: 2, peace: 480 }, { faction: "roman", name: "Marcus Valerius", difficulty: 2, peace: 720 }],
  goals: [{ type: "tech", what: "bushido", text: "Meistere den Bushido" }, { type: "conquer", text: "Besiege beide Heerführer" }] });
