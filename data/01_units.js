// IMPERIA – Einheiten. Zeiten in Sekunden, Strecken in Kacheln, Geschwindigkeit in Kacheln/s.
// tags steuern Boni ("bonus") und Technologie-Wirkungen. Nur mit "faction" exklusiv für ein Volk.
unit("villager", { name: "Dorfbewohner", desc: "Sammelt Rohstoffe, baut und repariert.", icon: "", trainAt: "towncenter", age: 1,
  cost: { food: 50 }, time: 14, hp: 40, attack: 3, type: "melee", reload: 1.6, speed: 1.15, los: 6, radius: 0.22, tags: ["villager"], arms: "militia",
  gather: { food: 0.62, farm: 0.52, hunt: 0.72, wood: 0.60, gold: 0.55, stone: 0.52 }, carry: 12, buildRate: 1 });

// Bewaffnete Dorfbewohner: keine Ausbildung, sondern Befehl „Zu den Waffen“ (und zurück). arms verweist auf die andere Gestalt.
unit("militia", { name: "Miliz", desc: "Dorfbewohner unter Waffen. Schwächer als echte Soldaten, aber sofort zur Stelle. Kehrt auf Befehl an die alte Arbeit zurück.", age: 1, requires: "conscription", arms: "villager",
  cost: { wood: 10 }, time: 1, hp: 55, attack: 6, type: "melee", reload: 1.7, armor: { melee: 1, pierce: 1 }, speed: 1.2, los: 7, radius: 0.24, tags: ["infantry", "military"] });

unit("spearman", { name: "Speerkämpfer", desc: "Günstig. Stark gegen Reiter, schwach gegen Schwerter.", trainAt: "barracks", age: 1,
  cost: { food: 40, wood: 25 }, time: 13, hp: 55, attack: 5, type: "melee", reload: 1.6, armor: { melee: 0, pierce: 1 }, bonus: { cavalry: 14 },
  speed: 1.18, los: 7, radius: 0.24, tags: ["infantry", "spear", "metal", "military"] });

unit("swordsman", { name: "Schwertkämpfer", desc: "Vielseitige schwere Infanterie. Stark gegen Speere und Gebäude.", trainAt: "barracks", age: 2,
  cost: { food: 55, gold: 25 }, time: 15, hp: 75, attack: 9, type: "melee", reload: 1.6, armor: { melee: 1, pierce: 1 }, bonus: { spear: 4, building: 3 },
  speed: 1.08, los: 7, radius: 0.24, tags: ["infantry", "sword", "metal", "military"] });

unit("archer", { name: "Bogenschütze", desc: "Fernkampf. Stark gegen langsame Infanterie, verletzlich im Nahkampf.", trainAt: "archery", age: 2,
  cost: { wood: 30, gold: 35 }, time: 16, hp: 38, attack: 6, type: "pierce", range: 5.25, reload: 1.9, projectile: "arrow", bonus: { spear: 2 },
  speed: 1.28, los: 8, radius: 0.22, tags: ["archer", "military"] });

unit("cavalry", { name: "Reiter", desc: "Schnell. Stark gegen Bogenschützen und Belagerung, schwach gegen Speere.", trainAt: "stable", age: 2,
  cost: { food: 75, gold: 40 }, time: 20, hp: 115, attack: 10, type: "melee", reload: 1.7, armor: { melee: 1, pierce: 2 }, bonus: { archer: 4, siege: 12, villager: 3 },
  speed: 2.1, los: 9, radius: 0.34, tags: ["cavalry", "metal", "military"] });

unit("scout", { name: "Kundschafter", desc: "Leichter Reiter mit weitem Blick. Erkundet auf Befehl selbstständig die Karte. Für den Kampf zu schwach.", trainAt: "towncenter", age: 1,
  cost: { food: 60 }, time: 14, hp: 60, attack: 3, type: "melee", reload: 1.8, armor: { melee: 0, pierce: 2 }, speed: 2.4, los: 11, radius: 0.32, tags: ["cavalry", "scout"] });

unit("ram", { name: "Ramme", desc: "Zerstört Gebäude. Nahezu immun gegen Pfeile.", trainAt: "siegeworks", age: 2,
  cost: { wood: 160, gold: 60 }, time: 28, hp: 190, attack: 4, type: "siege", reload: 2.6, armor: { melee: -2, pierce: 60 }, bonus: { building: 72 },
  speed: 0.5, los: 6, radius: 0.42, pop: 2, prefer: "building", tags: ["siege", "military"] });

unit("catapult", { name: "Katapult", desc: "Flächenschaden aus großer Entfernung. Hat eine Mindestreichweite.", trainAt: "siegeworks", age: 3,
  cost: { wood: 180, gold: 130 }, time: 34, hp: 80, attack: 38, type: "siege", range: 8.5, minRange: 2.2, reload: 4.5, projectile: "boulder", splash: 1.1,
  armor: { melee: 0, pierce: 6 }, bonus: { building: 45 }, speed: 0.46, los: 10, radius: 0.42, pop: 3, tags: ["siege", "military"] });

// Nur über den Geheimcode „donnerwagen": keine Ausbildungsstätte, daher für niemanden baubar.
unit("thunderwagon", { name: "Donnerwagen", desc: "Schnellfeuer-Katapult aus einer anderen Zeit. Gibt es nur per Geheimcode.", model: "catapult", age: 1,
  cost: {}, time: 1, hp: 600, attack: 60, type: "siege", range: 9, reload: 0.5, projectile: "boulder", splash: 1.1,
  armor: { melee: 6, pierce: 10 }, bonus: { building: 60 }, speed: 1.9, los: 12, radius: 0.42, pop: 1, tags: ["siege", "military"] });

// ---- Spezialeinheiten ----
unit("legionary", { name: "Legionär", desc: "Römische Elite: sehr schwer gepanzert, langsam, hält jede Linie. Das Pilum hält Reiter auf Abstand. Baut im Feld selbst Palisaden, Mauern, Tore und Türme.", buildRate: 0.7, builds: ["wall", "outpost"], trainAt: "barracks", age: 2, faction: "roman", trainAlso: "castle",
  cost: { food: 65, gold: 45 }, time: 18, hp: 105, attack: 10, type: "melee", reload: 1.7, armor: { melee: 4, pierce: 4 }, bonus: { spear: 3, building: 3, cavalry: 4 },
  speed: 0.96, los: 7, radius: 0.26, tags: ["infantry", "sword", "metal", "military", "elite"] });

unit("berserker", { name: "Berserker", desc: "Wikingische Elite: schnell, brutal und heilt sich selbst.", trainAt: "barracks", age: 2, faction: "viking", trainAlso: "castle",
  cost: { food: 65, gold: 35 }, time: 15, hp: 92, attack: 13, type: "melee", reload: 1.6, armor: { melee: 0, pierce: 3 }, bonus: { building: 4, spear: 3 }, regen: 0.8,
  speed: 1.4, los: 7, radius: 0.25, tags: ["infantry", "sword", "military", "elite"] });

unit("samurai", { name: "Samurai", desc: "Japanische Elite: rasend schnelle Schwerthiebe, die auch schwere Metallrüstung öffnen.", trainAt: "barracks", age: 2, faction: "japan", trainAlso: "castle",
  cost: { food: 60, gold: 45 }, time: 17, hp: 95, attack: 9, type: "melee", reload: 1.0, armor: { melee: 1, pierce: 2 }, bonus: { metal: 3, elite: 1, building: 2 },
  speed: 1.28, los: 7, radius: 0.24, tags: ["infantry", "sword", "metal", "military", "elite"] });

// ---- Eigene Truppen statt der gemeinsamen: jedes Volk kämpft anders ----
unit("axethrower", { name: "Axtwerfer", desc: "Wikinger werfen Äxte statt Pfeile: kurze Reichweite, harte Treffer, kostet kein Gold und hält auch im Nahkampf stand. Prallt an Rüstung gegen Pfeile ab.", trainAt: "archery", age: 2, faction: "viking",
  cost: { food: 45, wood: 35 }, time: 14, hp: 62, attack: 9, type: "pierce", range: 3.5, reload: 1.9, projectile: "arrow", armor: { melee: 1, pierce: 1 }, bonus: { spear: 2 },
  speed: 1.32, los: 7, radius: 0.24, tags: ["archer", "thrower", "military"] });

unit("yabusame", { name: "Yabusame", desc: "Berittener Bogenschütze: hält zum Schuss kurz an und weicht jedem Nahkampf aus. Schwach gegen Speere und Schützen.", trainAt: "stable", age: 2, faction: "japan",
  cost: { food: 80, gold: 55 }, time: 20, hp: 90, attack: 7, type: "pierce", range: 4.25, reload: 1.8, projectile: "arrow", armor: { melee: 1, pierce: 2 }, bonus: { siege: 8, villager: 3 },
  speed: 2.0, los: 9, radius: 0.34, tags: ["cavalry", "metal", "military"] });

unit("scorpio", { name: "Skorpion", desc: "Römisches Pfeilgeschütz: ein Bolzen trifft mehrere Feinde. Verheerend gegen dichte Haufen, hilflos im Nahkampf.", trainAt: "siegeworks", age: 2, faction: "roman",
  cost: { wood: 110, gold: 75 }, time: 24, hp: 75, attack: 16, type: "pierce", range: 7.5, minRange: 1.5, reload: 3.2, projectile: "arrow", splash: 0.9, armor: { melee: 0, pierce: 4 }, bonus: { infantry: 4 },
  speed: 0.7, los: 9, radius: 0.36, pop: 2, tags: ["siege", "military"] });

unit("shinobi", { name: "Shinobi", desc: "Unsichtbar, bis er zuschlägt. Tötet Dorfbewohner, Schützen und Belagerungsgerät. Kundschafter, Türme und Festungen entdecken ihn.", trainAt: "barracks", age: 2, faction: "japan",
  cost: { food: 45, gold: 50 }, time: 18, hp: 50, attack: 11, type: "melee", reload: 1.3, armor: { melee: 0, pierce: 1 }, bonus: { siege: 18, archer: 5, villager: 6 }, stealth: true,
  speed: 1.6, los: 8, radius: 0.22, tags: ["infantry", "military"] });

// ---- Mongolen: gallop = schießt auch auf dem Marsch, ohne anzuhalten (dann ein Viertel langsamer) ----
unit("horsearcher", { name: "Reiterschütze", desc: "Schießt in voller Bewegung, auch auf dem Rückzug. Zermürbt alles, was langsamer ist. Schwach gegen Speere, Türme und Schützen in Deckung.", trainAt: "archery", trainAlso: "stable", age: 2, faction: "mongol", gallop: true,
  cost: { food: 65, wood: 20, gold: 43 }, time: 20, hp: 66, attack: 6, type: "pierce", range: 4.5, reload: 2.1, projectile: "arrow", armor: { melee: 0, pierce: 1 }, bonus: { siege: 6, villager: 2 },
  speed: 2.0, los: 9, radius: 0.34, tags: ["cavalry", "military"] });

unit("keshig", { name: "Keshig", desc: "Leibgarde des Khans in Lamellenpanzer. Bricht in geschwächte Reihen ein und hält länger stand als jeder andere Reiter.", trainAt: "stable", age: 2, faction: "mongol", trainAlso: "castle",
  cost: { food: 85, gold: 60 }, time: 21, hp: 132, attack: 11, type: "melee", reload: 1.6, armor: { melee: 3, pierce: 5 }, bonus: { archer: 6, siege: 10, sword: 2 },
  speed: 1.85, los: 8, radius: 0.35, tags: ["cavalry", "metal", "military", "elite"] });

// ---- Azteken: alles zu Fuß ----
unit("jaguar", { name: "Jaguarkrieger", desc: "Aztekische Elite im gefleckten Fell. Sein Obsidianschwert zerlegt jedes Fußvolk. Gegen Reiter und Pfeile hilft es wenig.", trainAt: "barracks", age: 2, faction: "aztec", trainAlso: "castle",
  cost: { food: 65, gold: 35 }, time: 16, hp: 90, attack: 11, type: "melee", reload: 1.6, armor: { melee: 1, pierce: 2 }, bonus: { infantry: 5, building: 3 },
  speed: 1.24, los: 7, radius: 0.24, tags: ["infantry", "sword", "military", "elite"] });

unit("eagle", { name: "Adlerkrieger", desc: "Läuft, wo andere reiten. Holt Schützen und Belagerungsgerät ein und überfällt Dörfer. Schwach gegen Schwerter.", trainAt: "barracks", age: 2, faction: "aztec",
  cost: { food: 40, gold: 40 }, time: 16, hp: 68, attack: 8, type: "melee", reload: 1.6, armor: { melee: 0, pierce: 4 }, bonus: { archer: 5, siege: 12, villager: 3, cavalry: 3 },
  speed: 1.62, los: 9, radius: 0.24, tags: ["infantry", "military"] });

unit("atlatl", { name: "Atlatl-Werfer", desc: "Die Speerschleuder treibt Wurfspeere durch jede Rüstung. Stark gegen Reiter und alles, was Metall trägt, kurze Reichweite.", trainAt: "archery", age: 2, faction: "aztec",
  cost: { food: 35, wood: 45 }, time: 15, hp: 44, attack: 6, type: "pierce", range: 4.25, reload: 1.9, projectile: "arrow", armor: { melee: 0, pierce: 1 }, bonus: { metal: 5, cavalry: 4 },
  speed: 1.32, los: 8, radius: 0.22, tags: ["archer", "thrower", "military"] });

unit("eaglescout", { name: "Adlerspäher", desc: "Läufer mit weitem Blick. Erkundet auf Befehl selbstständig die Karte. Für den Kampf zu schwach.", trainAt: "towncenter", age: 1, faction: "aztec",
  cost: { food: 50 }, time: 13, hp: 50, attack: 3, type: "melee", reload: 1.8, armor: { melee: 0, pierce: 3 }, speed: 1.95, los: 11, radius: 0.22, tags: ["scout"] });

// Trägt ein abgebautes Gebäude (packs: true). Entsteht nur beim Abbauen, nie in der Ausbildung.
unit("campwagon", { name: "Lagerwagen", desc: "Trägt ein abgebautes Lager. Wo er hält, steht es zehn Sekunden später wieder, so heil oder beschädigt wie zuvor.", age: 1, faction: "mongol", pop: 0,
  time: 1, hp: 420, attack: 0, armor: { melee: 1, pierce: 6 }, speed: 1.05, los: 5, radius: 0.42, tags: ["wagon"] });
