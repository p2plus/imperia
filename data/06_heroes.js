// IMPERIA – Helden. Jedes Volk hat vier zur Wahl, aber nur einer kann zur selben Zeit dienen. Fällt er, darf neu gewählt werden.
// hero: heal/healRange/cooldown = Heilruf (LP, Kacheln, Sekunden). auraRange, attack, speed (Faktoren), armor = Ausstrahlung auf eigene Truppen
// im Umkreis. regen: LP je Sekunde, ganz langsam. steadfast: Truppen im Umkreis geraten bei Blitzschlag nicht in Panik. pro/con: Stärke und Schwäche für die Anzeige.
const held = (id, faction, d) => unit(id, Object.assign({ trainAt: "towncenter", trainAlso: "castle", age: 2, faction, cost: { food: 260, gold: 180 }, time: 40, type: "melee", reload: 1.5, regen: 0.4, los: 9, radius: 0.27, pop: 2 }, d,
  { model: "hero_" + id.slice(-1), tags: ["hero", "military", "metal"].concat(d.tags || ["infantry"]) }));

// ---- Römer ----
held("hero_roman_1", "roman", { name: "Aurelia Corvina", desc: "Führt aus der zweiten Reihe. Unter ihrem Feldzeichen schlägt jede Kohorte härter zu.",
  hp: 190, attack: 9, armor: { melee: 3, pierce: 3 }, speed: 1.2,
  hero: { title: "Feldherrin", heal: 35, cooldown: 180, attack: 1.15,
    pro: "Truppen im Umkreis +15 % Angriff", con: "Kämpft selbst nur mäßig" } });
held("hero_roman_2", "roman", { name: "Decimus Ferrox", desc: "Einst Fechter in der Arena, heute der gefährlichste Zweikämpfer des Reiches.",
  hp: 250, attack: 21, reload: 1.3, armor: { melee: 3, pierce: 2 }, bonus: { elite: 5, hero: 6 }, speed: 1.25,
  hero: { title: "Schwertmeister", heal: 18, cooldown: 240, auraRange: 0,
    pro: "Überragend im Zweikampf", con: "Keine Ausstrahlung, schwacher Heilruf" } });
held("hero_roman_3", "roman", { name: "Lucius Vulso", desc: "Wo er steht, weicht niemand zurück, auch nicht, wenn der Himmel birst.",
  hp: 340, attack: 11, armor: { melee: 7, pierce: 8 }, speed: 0.98,
  hero: { title: "Schildträger", heal: 28, cooldown: 195, armor: 1, steadfast: true,
    pro: "Kaum zu verwunden, Truppen +1 Rüstung und ohne Panik", con: "Langsam" } });
held("hero_roman_4", "roman", { name: "Flavia Sagitta", desc: "Trifft auf Entfernungen, über die andere nur staunen.",
  hp: 120, attack: 16, range: 7.5, reload: 1.5, armor: { melee: 0, pierce: 2 }, speed: 1.3, los: 11, tags: ["archer"], projectile: "arrow", type: "pierce",
  hero: { title: "Bogenmeisterin", heal: 25, cooldown: 180, auraRange: 0,
    pro: "Große Reichweite, hoher Schaden", con: "Im Nahkampf verloren" } });

// ---- Wikinger ----
held("hero_viking_1", "viking", { name: "Ingrid Sturmtochter", desc: "Sie lacht, wenn es donnert, und ihre Leute lachen mit.",
  hp: 230, attack: 14, armor: { melee: 2, pierce: 3 }, speed: 1.25,
  hero: { title: "Jarlin", heal: 28, cooldown: 195, speed: 1.12, steadfast: true,
    pro: "Truppen +12 % Tempo und ohne Panik", con: "Dünn gerüstet gegen Klingen" } });
held("hero_viking_2", "viking", { name: "Bjarke Bärenhaut", desc: "Kämpft im Fell eines Bären und heilt schneller, als man ihn verwundet.",
  hp: 330, attack: 19, reload: 1.6, regen: 2.5, armor: { melee: 0, pierce: 1 }, bonus: { building: 8 }, speed: 1.25,
  hero: { title: "Berserkerfürst", heal: 12, cooldown: 270, auraRange: 0,
    pro: "Gewaltige Lebenskraft, heilt sich selbst", con: "Keine Rüstung, kaum Hilfe für andere" } });
held("hero_viking_3", "viking", { name: "Runa Heilhand", desc: "Kennt jedes Kraut des Nordens. Um sie herum stehen Verwundete wieder auf.",
  hp: 140, attack: 6, armor: { melee: 0, pierce: 2 }, speed: 1.25,
  hero: { title: "Seherin", heal: 60, healRange: 8, cooldown: 135, auraRange: 0,
    pro: "Stärkster Heilruf des Nordens", con: "Wehrlos" } });
held("hero_viking_4", "viking", { name: "Ulfar Schnellaxt", desc: "Reitet dem Heer voraus und ist fort, ehe Verstärkung kommt.",
  hp: 210, attack: 15, armor: { melee: 1, pierce: 3 }, bonus: { villager: 6, archer: 5, siege: 14 }, speed: 2.15, los: 11, tags: ["cavalry"], radius: 0.34,
  hero: { title: "Wegelagerer", heal: 18, cooldown: 210, attack: 1.05,
    pro: "Schnell, tödlich gegen Schützen und Belagerung", con: "Anfällig gegen Speere" } });

// ---- Japaner ----
held("hero_japan_1", "japan", { name: "Masako Kurogane", desc: "Ihr Kriegsfächer lenkt tausend Klingen wie eine.",
  hp: 180, attack: 10, armor: { melee: 2, pierce: 3 }, speed: 1.25,
  hero: { title: "Shōgunin", heal: 32, cooldown: 180, attack: 1.12, speed: 1.05,
    pro: "Truppen +12 % Angriff und +5 % Tempo", con: "Kämpft selbst nur mäßig" } });
held("hero_japan_2", "japan", { name: "Raizō Kage", desc: "Zwei Schwerter, drei Hiebe, ein Atemzug.",
  hp: 200, attack: 13, reload: 0.75, armor: { melee: 1, pierce: 2 }, bonus: { elite: 3, hero: 3 }, speed: 1.4,
  hero: { title: "Klingenmeister", heal: 15, cooldown: 240, auraRange: 0,
    pro: "Rasend schnelle Hiebe", con: "Verträgt wenig, schwacher Heilruf" } });
held("hero_japan_3", "japan", { name: "Chiyo Shirayuki", desc: "Ihre Ruhe ist ansteckend, ihre Medizin wirkt sofort.",
  hp: 150, attack: 7, armor: { melee: 0, pierce: 2 }, speed: 1.2,
  hero: { title: "Tempelhüterin", heal: 50, healRange: 8, cooldown: 135, armor: 1, steadfast: true,
    pro: "Starker Heilruf, Truppen +1 Rüstung und ohne Panik", con: "Kaum Angriff" } });
held("hero_japan_4", "japan", { name: "Genzō Takemori", desc: "Schießt aus vollem Galopp und wendet, bevor der Pfeil trifft.",
  hp: 160, attack: 12, range: 5.5, reload: 1.4, armor: { melee: 0, pierce: 2 }, speed: 1.95, los: 11, tags: ["archer", "cavalry"], projectile: "arrow", type: "pierce", radius: 0.34,
  hero: { title: "Reitender Schütze", heal: 18, cooldown: 210, auraRange: 0,
    pro: "Schneller Fernkämpfer", con: "Speere und Reiter holen ihn ein" } });

// ---- Mongolen ----
held("hero_mongol_1", "mongol", { name: "Sarnai Khulan", desc: "Wo ihr Rossschweif weht, reitet das ganze Heer wie ein einziger Wind.",
  hp: 190, attack: 10, armor: { melee: 2, pierce: 3 }, speed: 1.95, los: 10, tags: ["cavalry"], radius: 0.34,
  hero: { title: "Khatun", heal: 30, cooldown: 190, speed: 1.1, attack: 1.08,
    pro: "Truppen +10 % Tempo und +8 % Angriff", con: "Anfällig gegen Speere" } });
held("hero_mongol_2", "mongol", { name: "Chuluun Bars", desc: "Ein Fels von einem Reiter. Sein Streitkolben kennt keine Rüstung.",
  hp: 300, attack: 18, reload: 1.7, armor: { melee: 4, pierce: 4 }, bonus: { elite: 4, hero: 4 }, speed: 1.75, tags: ["cavalry"], radius: 0.35,
  hero: { title: "Hauptmann der Keshig", heal: 14, cooldown: 250, auraRange: 0,
    pro: "Schwer gepanzert, harte Schläge", con: "Keine Ausstrahlung, schwacher Heilruf" } });
held("hero_mongol_3", "mongol", { name: "Oyuun Udgan", desc: "Ihre Trommel ruft den ewigen Himmel an, und die Müden sitzen wieder auf.",
  hp: 145, attack: 6, armor: { melee: 0, pierce: 2 }, speed: 1.25,
  hero: { title: "Schamanin", heal: 52, healRange: 8, cooldown: 135, auraRange: 6, steadfast: true,
    pro: "Starker Heilruf, Truppen ohne Panik im Gewitter", con: "Zu Fuß und kaum bewaffnet" } });
held("hero_mongol_4", "mongol", { name: "Naran Mergen", desc: "Trifft über die Schulter, was sie verfolgt.", gallop: true,
  hp: 155, attack: 12, range: 5.5, reload: 1.5, armor: { melee: 0, pierce: 2 }, speed: 2.0, los: 11, tags: ["archer", "cavalry"], projectile: "arrow", type: "pierce", radius: 0.34,
  hero: { title: "Meisterschützin", heal: 18, cooldown: 210, auraRange: 0,
    pro: "Schießt in voller Bewegung", con: "Im Nahkampf verloren" } });

// ---- Azteken ----
held("hero_aztec_1", "aztec", { name: "Citlalmina Ohtli", desc: "Trägt das Federbanner voran, und Tausende folgen im Laufschritt.",
  hp: 195, attack: 11, armor: { melee: 2, pierce: 3 }, speed: 1.4,
  hero: { title: "Bannerträgerin", heal: 30, cooldown: 190, speed: 1.12,
    pro: "Truppen im Umkreis +12 % Tempo", con: "Leicht gerüstet" } });
held("hero_aztec_2", "aztec", { name: "Tlacael Ocelotl", desc: "Man hört ihn nicht kommen. Man hört nur, dass es still geworden ist.",
  hp: 245, attack: 20, reload: 1.3, armor: { melee: 2, pierce: 2 }, bonus: { elite: 5, hero: 5 }, speed: 1.35,
  hero: { title: "Jaguarfürst", heal: 16, cooldown: 240, auraRange: 0,
    pro: "Überragend im Zweikampf", con: "Keine Ausstrahlung, schwacher Heilruf" } });
held("hero_aztec_3", "aztec", { name: "Xochitl Teyolia", desc: "Copalrauch, eine Trommel, und die Gefallenen von eben stehen wieder in der Reihe.",
  hp: 150, attack: 6, armor: { melee: 0, pierce: 2 }, speed: 1.25,
  hero: { title: "Tempelhüterin", heal: 50, healRange: 8, cooldown: 140, auraRange: 6, steadfast: true,
    pro: "Starker Heilruf, Truppen ohne Panik im Gewitter", con: "Kaum bewaffnet" } });
held("hero_aztec_4", "aztec", { name: "Cuauhtli Mazatl", desc: "Sein Speer ist schon da, wenn das Auge den Wurf erst sieht.",
  hp: 165, attack: 14, range: 5.5, reload: 1.6, armor: { melee: 0, pierce: 2 }, bonus: { metal: 6 }, speed: 1.45, los: 11, tags: ["archer"], projectile: "arrow", type: "pierce",
  hero: { title: "Meister des Atlatl", heal: 18, cooldown: 210, auraRange: 0,
    pro: "Durchschlägt Rüstung auf Entfernung", con: "Im Nahkampf verletzlich" } });
