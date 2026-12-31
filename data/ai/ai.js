// IMPERIA – Computergegner. Wird je KI-Spieler einmal pro Spielsekunde aufgerufen.
// me  = eigene Lage und alles, was dieser Spieler SIEHT (kein Blick durch den Nebel).
// cmd = Befehle, dieselben wie für Menschen. me.mem = Gedächtnis (wird mit dem Spielstand gespeichert).
const LEVEL = [
  { vill: 0.30, every: 5, wave: 0.3, firstAttack: 1200, gap: 420, techs: false, trainers: 1, micro: false },   // 0 sehr leicht
  { vill: 0.60, every: 2, wave: 0.65, firstAttack: 600, gap: 180, techs: false, trainers: 1, micro: false },   // 1 leicht
  { vill: 0.85, every: 1, wave: 0.9, firstAttack: 420, gap: 110, techs: true, trainers: 2, micro: true },     // 2 mittel
  { vill: 1.0, every: 1, wave: 1.0, firstAttack: 330, gap: 70, techs: true, trainers: 3, micro: true },       // 3 schwer
  { vill: 1.1, every: 1, wave: 1.0, firstAttack: 300, gap: 50, techs: true, trainers: 4, micro: true },       // 4 legendär (einziger Vorteil: +25 % Sammeln, siehe World::init)
];
// Vorlieben je Volk: Gewichte der Truppen und wie früh angegriffen wird
const STYLE = {
  // Rom baut sich ein, sammelt Geschütze und rückt dann geschlossen vor
  roman: { plans: { siege: 4, pincer: 1.5, decoy: 0.5, storm: 1 }, spearman: 1, swordsman: 0.8, legionary: 3.4, archer: 1.1, towers: 4, fort: 0.85, gap: 1.15, size: 1.1, siege: { scorpio: 3, ram: 2, catapult: 3 },
    build: ["barracks", "smithy", "barracks:2", "archery", "siegeworks", "tower:1", "market", "barracks:3"],
    techs: ["loom", "doubleaxe", "plow", "armor1", "goldmining", "blades1", "wheelbarrow", "legionary2", "fortification", "conscription", "bowsaw", "testudo", "armor2", "blades2"] },
  // Der Norden lässt niemanden zur Ruhe kommen: kleine Wellen, dicht hintereinander, viele Überfälle
  viking: { plans: { storm: 2, pincer: 2.5, decoy: 1.5, siege: 0.7 }, spearman: 0.9, swordsman: 0.8, berserker: 2.8, axethrower: 2.2, cavalry: 0.9, towers: 1, fort: 0.25, gap: 0.7, size: 1.05, siege: { ram: 4 },
    build: ["barracks", "smithy", "archery", "stable", "siegeworks", "barracks:2", "market", "barracks:3"],
    techs: ["loom", "doubleaxe", "plow", "blades1", "goldmining", "armor1", "wheelbarrow", "conscription", "berserker2", "plunder", "bowsaw", "shieldwall"] },
  // Das Shōgunat schickt wenige Meister: Schützen und Reiter zermürben, Samurai entscheiden
  japan: { plans: { decoy: 3, pincer: 3, siege: 0.8, storm: 0.7 }, spearman: 1, samurai: 2.6, archer: 2.6, yabusame: 1.5, shinobi: 0.35, towers: 3, fort: 0.55, gap: 1.2, size: 1.15, siege: { ram: 3, catapult: 2 },
    build: ["barracks", "archery", "smithy", "stable", "siegeworks", "market", "barracks:2", "archery:2"],
    techs: ["loom", "plow", "doubleaxe", "goldmining", "arrows1", "blades1", "wheelbarrow", "armor1", "samurai2", "archer2", "croprotation", "conscription", "leather1"] },
  // Die Steppe kommt zu Pferd: zermürben, weglocken, umfassen. Katapulte räumen am Ende die Mauern weg
  mongol: { plans: { decoy: 4, pincer: 3, storm: 1, siege: 1 }, spearman: 0.6, horsearcher: 3.4, keshig: 1.8, cavalry: 0.8, towers: 1, fort: 0.25, gap: 0.8, size: 1.05, siege: { ram: 2, catapult: 4 },
    build: ["barracks", "archery", "stable", "smithy", "siegeworks", "archery:2", "market", "stable:2"],
    techs: ["loom", "doubleaxe", "plow", "goldmining", "blades1", "armor1", "wheelbarrow", "horseshoe", "nerge", "keshig2", "hornbow", "cavalry2", "blades2", "armor2"] },
  // Der Dreibund kommt zu Fuß und in Massen: Adler überfallen, Jaguare brechen die Reihen, der Tempel gibt den Segen dazu
  aztec: { plans: { storm: 2.5, pincer: 2.5, decoy: 1.5, siege: 0.8 }, spearman: 0.8, jaguar: 3, eagle: 1.2, atlatl: 2.1, towers: 2, fort: 0.35, gap: 0.8, size: 1.15, siege: { ram: 5 },
    build: ["barracks", "archery", "smithy", "barracks:2", "temple", "siegeworks", "market", "barracks:3"],
    techs: ["loom", "doubleaxe", "plow", "blades1", "goldmining", "armor1", "wheelbarrow", "conscription", "calmecac", "jaguar2", "obsidian", "ram2", "arrows1", "bowsaw", "blades2"] },
};
const TECHS = ["loom", "doubleaxe", "plow", "blades1", "goldmining", "armor1", "wheelbarrow", "conscription", "plunder", "fortification", "spearman2", "coinage", "bowsaw", "croprotation", "arrows1", "legionary2", "berserker2", "samurai2", "keshig2", "hornbow", "jaguar2", "obsidian", "viae", "nerge", "calmecac", "testudo", "shieldwall", "cranewing", "bushido", "swordsman2", "archer2", "cavalry2", "medicine", "blades2", "armor2", "arrows2", "leather1", "horseshoe", "masonry", "ballistics", "ram2", "stonemining"];
for (const f in STYLE) STYLE[f].techs = STYLE[f].techs.concat(TECHS.filter(t => !STYLE[f].techs.includes(t)));   // zuerst das Eigene, dann der Rest
const POWER = { militia: 0.6, spearman: 1, swordsman: 1.5, archer: 1.3, cavalry: 2, legionary: 2.1, berserker: 2.1, samurai: 2, ram: 0.4, catapult: 1.8, axethrower: 1.35, yabusame: 2, shinobi: 1, scorpio: 1.9, horsearcher: 1.7, keshig: 2.4, jaguar: 1.9, eagle: 1.5, atlatl: 1.35 };
const AT = { spearman: "barracks", swordsman: "barracks", archer: "archery", axethrower: "archery", cavalry: "stable", yabusame: "stable", shinobi: "barracks", horsearcher: "archery", keshig: "stable", eagle: "barracks", atlatl: "archery" }, LINE = Object.keys(AT), SIEGE = ["ram", "catapult", "scorpio"];   // grober Kampfwert je Mann
const FORT = { tower: 2.5, towncenter: 3, castle: 7 };                                    // Gebäude, die zurückschießen
// Volksformationen ab der zweiten Zeit: 5 = Schlachtordnung (Schilddach, Schildreihe, Halbmond), 6 = Angriffsbewegung (Manipel, Eberkopf, Pfeilspitze)
const MARCH = { roman: 6, viking: 1, japan: 6, mongol: 1, aztec: 6 }, CHARGE = { roman: 6, viking: 6, japan: 5, mongol: 6, aztec: 6 }, STAND = { roman: 5, viking: 5, japan: 5, mongol: 5, aztec: 5 };
const HEROES = ["_1", "_2", "_3", "_4"];                                                   // Helden je Volk: hero_<volk>_1 … 4
const RIDER = { cavalry: 1, yabusame: 1, horsearcher: 1, keshig: 1, thunderwagon: 1 };
const BARRIER = ["wall", "gate", "palisade", "palisadegate", "bridgefort"];
const LOOKOUT = ["watchtower", "beacon", "relaystation"], CAMPS = ["lumbercamp", "mine", "quarry", "tower", "bridge", "farm", "chinampa", ...LOOKOUT], GUNS = ["catapult", "scorpio"];
// Wann ein Volk sich befestigt: gleich, sobald ein Feind sein Lager entdeckt hat, erst nach einem Angriff oder gar nicht (Anteile)
const GUARD = { roman: [0.75, 0.15, 0.1, 0], viking: [0.1, 0.2, 0.35, 0.35], japan: [0.25, 0.25, 0.35, 0.15], mongol: [0, 0.1, 0.25, 0.65], aztec: [0.15, 0.25, 0.35, 0.25] }, MOOD = ["immer", "wenn entdeckt", "nach einem Angriff", "nie"];
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const nearest = (list, p) => { let b = null, bd = 1e9; for (const e of list) { const d = dist(e, p); if (d < bd) { bd = d; b = e; } } return b; };
const ids = l => l.map(u => u.id);

function guesses(me) {               // Niemand weiß, wo die anderen sitzen: Suchpunkte über die ganze Karte, nur nicht vor der eigenen Haustür
  const r = []; for (let j = 0; j < 5; j++) for (let i = 0; i < 5; i++) { const p = { x: me.W * (i + 0.5) / 5, y: me.H * (j + 0.5) / 5 }; if (dist(p, me.start) > me.W * 0.3) r.push(p); }
  return r;
}

ai((me, cmd) => {
  const L = LEVEL[me.difficulty] || LEVEL[2], S = STYLE[me.faction] || STYLE.roman, m = me.mem, now = me.time;
  m.n = (m.n || 0) + 1; if (m.n % L.every) return;
  const res = me.res, vill = me.units.filter(u => u.type === "villager"), mil = me.units.filter(u => u.military && u.type !== "militia" && u.job !== "inside" && u.job !== "shelter"), militia = me.units.filter(u => u.type === "militia"), civ = vill.length + militia.length;
  const B = t => me.buildings.filter(b => b.type === t), done = t => B(t).filter(b => b.done), tcs = done("towncenter"), home = tcs[0] || me.buildings.find(b => b.done) || me.start;
  if (!m.seen) { m.seen = {}; m.wave = 0; m.state = "build"; m.lastAttack = 0; m.bad = {}; }

  // ---- Lage ----
  const foes = me.enemies.filter(e => e.visible && !e.building), core = me.buildings.filter(b => b.type !== "bridge" && !BARRIER.includes(b.type) && !LOOKOUT.includes(b.type));
  if (m.n % 5 === 0) { for (const k in m.seen) m.seen[k] *= 0.97; for (const e of foes) if (e.military) m.seen[e.type] = Math.min(12, (m.seen[e.type] || 0) + 0.2); }
  const threat = foes.filter(e => e.military && core.some(b => dist(b, e) < 11));
  // Gefahrengedächtnis: Orte, an denen eben noch Feinde standen. Dort wird nicht gebaut und nicht gearbeitet, bis Ruhe ist.
  m.hot = (m.hot || []).filter(h => now - h.t < 45);
  const eco = vill.concat(me.buildings.filter(b => b.type !== "wall" && b.type !== "palisade"));
  for (const e of foes) if (e.military && eco.some(v => dist(v, e) < 9)) { const guard = mil.filter(u => dist(u, e) < 9).length, pack = foes.filter(o => o.military && dist(o, e) < 6).length; if (guard >= pack * 1.3) continue; const h = m.hot.find(k => dist(k, e) < 5); if (h) { h.t = now; h.x = e.x; h.y = e.y; } else if (m.hot.length < 10) m.hot.push({ x: Math.round(e.x), y: Math.round(e.y), t: now }); }
  const forts = me.enemies.filter(e => e.building && ["tower", "castle", "towncenter"].includes(e.type));
  const near = (p, r) => foes.some(e => e.military && dist(e, p) < r);
  m.hit = m.hit || {}; for (const b of me.buildings) if (b.attacked) m.hit[b.id] = now; for (const k in m.hit) if (now - m.hit[k] > 60) delete m.hit[k];
  const danger = p => m.hot.some(h => dist(h, p) < 9) || forts.some(f => dist(f, p) < 11);

  // ---- Front: Woher kommt der Feind? ----
  // Anmarschweg jedes Gegners bis ans Dorf, dazu die Erinnerung, wo er wirklich zugeschlagen hat. Die gefährlichste Richtung zuerst.
  m.scars = (m.scars || []).filter(s => now - s.t < 600);
  if (threat.length) { const e = nearest(threat, home), s = m.scars.find(k => dist(k, e) < 9); if (s) s.t = now; else if (m.scars.length < 6) m.scars.push({ x: Math.round(e.x), y: Math.round(e.y), t: now }); }
  // Lernen aus Überfällen: wo der Feind ins Dorf kommt, bleibt im Gedächtnis. Jeder weitere Einbruch an derselben Stelle zählt schwerer
  m.breach = m.breach || []; if (threat.length) { const e = nearest(threat, home); if (now - (m.raidAt || -99) > 25 && dist(e, home) < 40) { let b = m.breach.find(k => dist(k, e) < 11);
      if (b) { b.n++; b.x = Math.round((b.x * 2 + e.x) / 3); b.y = Math.round((b.y * 2 + e.y) / 3); } else { b = { x: Math.round(e.x), y: Math.round(e.y), n: 1 }; m.breach.push(b); if (m.breach.length > 8) m.breach.splice(m.breach.indexOf(m.breach.slice(0, -1).sort((p, q) => p.n - q.n || p.t - q.t)[0]), 1); }
      b.t = now; m.frontAt = 0; if (b.n > 1) cmd.log("Einbruchstelle gemerkt", b.x, b.y, "zum " + b.n + ". Mal"); } m.raidAt = now; }
  const holes = L.micro ? m.breach.filter(b => b.n > 1 && now - b.t < 1500).sort((a, b) => b.n - a.n) : [];
  if (!m.fronts || now > m.frontAt || m.homeId !== (home.id || 0)) { m.frontAt = now + 45; m.homeId = home.id || 0; m.fronts = []; m.roads = [];
    const seats = me.rivals.filter(r => !r.defeated).map(r => me.enemies.find(e => e.owner === r.id && e.type === "towncenter")).filter(Boolean); if (!seats.length) seats.push({ x: me.W / 2, y: me.H / 2 });   // noch nichts entdeckt: zur Kartenmitte hin sichern
    for (const g of seats) {
      const w = cmd.route(home.x, home.y, g.x, g.y); if (w.length < 8) continue; if (m.roads.length < 100) for (const p of w) { if (dist(p, home) > 16) break; if (dist(p, home) > 3) m.roads.push(Math.floor(p.x), Math.floor(p.y)); }
      const at = d => w.find(p => dist(p, home) >= d) || w[w.length - 1], o = at(13), i = at(8), l = dist(o, home) || 1;
      if (m.fronts.some(f => dist(f, o) < 7)) { m.fronts.find(f => dist(f, o) < 7).w += 0.5; continue; }
      m.fronts.push({ x: o.x, y: o.y, ix: i.x, iy: i.y, dx: (o.x - home.x) / l, dy: (o.y - home.y) / l, w: 60 / (w.length + 20) + m.scars.filter(s => dist(s, o) < 12).length }); }
    for (const b of holes) { const f = m.fronts.find(f => dist(f, b) < 9), l = dist(b, home) || 1; if (f) f.w += b.n * 0.5; else if (l > 6) m.fronts.push({ x: b.x, y: b.y, ix: home.x + (b.x - home.x) / l * Math.min(8, l), iy: home.y + (b.y - home.y) / l * Math.min(8, l), dx: (b.x - home.x) / l, dy: (b.y - home.y) / l, w: b.n * 0.5 }); }
    m.fronts.sort((a, b) => b.w - a.w); }
  const front0 = m.fronts[0] || null;
  const back = front0 ? { x: Math.max(6, Math.min(me.W - 7, home.x - front0.dx * 7)), y: Math.max(6, Math.min(me.H - 7, home.y - front0.dy * 7)) } : home;      // geschützte Seite: Felder, Häuser, Markt

  // ---- Reserven: für Aufstieg sparen ----
  const target = Math.round([0, 19, 34, 46][me.age] * L.vill) + 6 * Math.min(2, Math.max(0, tcs.length - 1)), ageTech = me.age === 1 ? "age2" : me.age === 2 ? "age3" : null, ageCost = ageTech ? cmd.cost(ageTech) : null;
  const upWish = ageTech && !me.techs[ageTech] && vill.length >= Math.round([0, 15, 27][me.age] * L.vill) && (me.age === 1 || mil.length >= 9 || now > 1000) && !(threat.length > 3 && threat.length > mil.length);
  let keep = { food: 0, wood: 0, gold: 0, stone: 0 };
  if (upWish) { if (cmd.can(ageTech)) { if (cmd.research(ageTech)) cmd.log("Aufstieg", ageTech); else keep = { ...ageCost }; } }
  // Forschung: die nächste wichtige Technologie auswählen und dafür ansparen, sonst frisst die Ausbildung alles auf
  const ECO = ["loom", "doubleaxe", "plow", "goldmining", "wheelbarrow", "bowsaw", "croprotation", "coinage"];
  let goal = null; if (L.techs && !upWish && !threat.length && now > (m.techAt || 0)) { goal = S.techs.concat(plan.techs).find(t => !me.techs[t] && (ECO.includes(t) ? vill.length > 12 : mil.length > 7) && cmd.can(t)); if (goal) { const c = cmd.cost(goal); for (const r in c) keep[r] += c[r]; } }
  // Held: ab dem zweiten Zeitalter wird für ihn gespart, sobald ein kleines Heer steht
  const heroGone = !me.heroIn && L.every < 5 && me.age >= 2 && me.units.filter(u => u.hero).length < me.maxHeroes && !me.buildings.some(b => b.items.some(i => i.startsWith("hero_"))), heroWish = heroGone && mil.length >= 5 && !threat.length && !(upWish && mil.length < 16) && now > (m.heroT || 0) + 60;
  if (heroWish) { goal = null; const c = cmd.cost("hero_" + me.faction + "_1"); keep = { food: 0, wood: 0, gold: 0, stone: 0, ...c }; }
  const spend = { ...res };
  // Solange der Ring offen ist, gehört ein Teil des Holzes dem Wall, sonst schnappen es ihm Häuser und Truppen weg
  // Für die nächste Siedlung wird durchgehend gespart, nicht nur in dem Augenblick, in dem darüber entschieden wird
  const saving = (m.wantTc || 0) > now && threat.length < 3 && !upWish; if (saving) { const c = cmd.cost("towncenter"); for (const k in c) keep[k] = Math.max(keep[k] || 0, c[k]); }
  const wallWood = m.fort && m.fort.gates && !m.fort.shut && me.units.filter(u => u.type === "villager").length > 8 ? Math.min(80, Math.max(0, spend.wood)) : 0; spend.wood -= wallWood;
  if (threat.length > 2) m.hitAt = now;
  const lines = m.fort && m.fort.keep || [];            // Mauerflucht: hier wird nichts anderes gebaut
  const ok = (c, hard) => { for (const r in c) if (c[r] && spend[r] - (hard ? 0 : keep[r]) < c[r]) return false; return true; };
  const take = c => { for (const r in c) spend[r] -= c[r]; };

  // ---- Bauen ----
  const busy = new Set(), workers = (p, n) => { const f = vill.filter(v => !busy.has(v.id) && !["build", "inside", "shelter"].includes(v.job)).sort((a, b) => (dist(a, p) + (a.job === "idle" ? -6 : 0) + (a.carry > 5 ? 3 : 0)) - (dist(b, p) + (b.job === "idle" ? -6 : 0) + (b.carry > 5 ? 3 : 0))).slice(0, n); f.forEach(v => busy.add(v.id)); return f; };
  const soldiers = (p, n) => { const f = mil.filter(u => u.type === "legionary" && u.job === "idle" && !u.fighting && !busy.has(u.id) && dist(u, p) < 30).sort((a, b) => dist(a, p) - dist(b, p)).slice(0, n); if (f.length < 2) return null; f.forEach(u => busy.add(u.id)); return f; };   // Roms Legionäre schanzen selbst
  const sites = me.buildings.filter(b => !b.done);
  // Zuflucht: die dem Feind abgewandte Seite des Dorfzentrums; alle gemeinsam, damit jeder einen eigenen Platz bekommt
  const flee = list => { list = list.filter(v => v.job !== "move" && v.job !== "shelter" && v.job !== "inside"); if (!list.length) return;
    // zuerst in ein Gebäude (Dorfzentrum, Festung, Turm), das näher liegt als der Feind; nur wer keinen Platz findet, läuft
    for (const h of me.buildings.filter(b => b.done && b.shelter > b.guests && b.hp > 0.3 && !BARRIER.includes(b.type))) { let room = h.shelter - h.guests - vill.filter(v => v.job === "shelter" && v.target === h.id).length; const c = list.filter(v => dist(v, h) < 26).sort((a, b) => dist(a, h) - dist(b, h)).slice(0, Math.max(0, room)); if (c.length) { cmd.shelter(ids(c), h.id); c.forEach(v => busy.add(v.id)); list = list.filter(v => !c.includes(v)); } }
    if (!list.length) return; const e = nearest(foes.filter(f => f.military), list[0]) || { x: me.W / 2, y: me.H / 2 }, dx = home.x - e.x, dy = home.y - e.y, l = Math.hypot(dx, dy) || 1; cmd.move(ids(list), home.x + dx / l * 4.5, home.y + dy / l * 4.5); list.forEach(v => busy.add(v.id)); };
  // Entwarnung: hinaus an die Arbeit, sobald rundum Ruhe ist; Arbeit weit weg vom Kampf läuft die ganze Zeit weiter
  m.quiet = m.quiet || {}; for (const h of me.buildings) if (h.guests && !BARRIER.includes(h.type)) { if (near(h, 15) || m.hot.some(k => dist(k, h) < 18 && now - k.t < 12)) m.quiet[h.id] = now; else if (now - (m.quiet[h.id] || 0) > 6) cmd.release([h.id]); }
  // Wer an einem umkämpften oder beschossenen Gebäude repariert, lässt es stehen, solange dort Feinde sind
  { const g = vill.filter(v => { if (v.job !== "build") return false; const b = me.buildings.find(x => x.id === v.target); return b && b.done && (near(b, 11) || danger(b)); }); if (g.length) { flee(g); } }
  for (const s of sites) {
    const crew = vill.filter(v => v.job === "build" && v.target === s.id);
    if (danger(s)) {        // unter Beschuss baut niemand weiter: Trupp abziehen, hoffnungslose Baustellen aufgeben (Rohstoffe zurück)
      if (crew.length && dist(s, home) > 5) flee(crew);
      if (s.type !== "towncenter" && dist(s, home) > 12 && m.hot.some(h => dist(h, s) < 5)) { cmd.remove(s.id); m.bad[s.type] = now + 40; }
      continue; }
    // Brücken wachsen vom Ufer aus: nur am erreichbaren Teil arbeiten, abgeschnittene Reste nach einer Weile abbauen
    if (s.type === "bridge") { const v = nearest(vill, s); if (!v || !cmd.reach(v.x, v.y, s.id)) { m.adrift = m.adrift || {}; m.adrift[s.id] = m.adrift[s.id] || now; if (now - m.adrift[s.id] > 75 && !sites.some(q => q.type === "bridge" && q !== s && dist(q, s) < 12 && v && cmd.reach(v.x, v.y, q.id))) { cmd.remove(s.id); m.bridgeAt = Math.min(m.bridgeAt || 0, now + 10); } continue; } if (m.adrift) delete m.adrift[s.id]; }
    // Baustelle hinter Wall oder Wald: nicht davor warten, sondern nach einer halben Minute aufgeben und anderswo bauen
    if (s.type !== "bridge") { const wall = BARRIER.includes(s.type), v = crew[0] || nearest(vill, s); if (v && !cmd.reach(v.x, v.y, s.id)) { m.adrift = m.adrift || {}; m.adrift[s.id] = m.adrift[s.id] || now; if (now - m.adrift[s.id] > 25) { cmd.remove(s.id); delete m.adrift[s.id]; if (!wall) { m.bad[s.type] = now + 20; cmd.log("Baustelle unerreichbar", s.type); } } continue; } if (m.adrift) delete m.adrift[s.id]; }
    if (s.type === "wall" || s.type === "palisade") { if (vill.filter(v => v.job === "build").length >= (s.type === "palisade" ? 6 : 3)) continue; }
    const on = vill.filter(v => v.job === "build" && v.target === s.id).length, want = s.type === "towncenter" ? 5 : s.type === "bridge" ? 3 : s.w >= 3 && s.type !== "farm" && s.type !== "chinampa" ? 3 : 1; if (on < want) { const w = workers(s, want - on); if (w.length) cmd.work(ids(w), s.id); } }
  const put = (type, at, r0, r1, gap, n, hard) => {
    if (!cmd.can(type)) return false; const c = cmd.cost(type); if (!ok(c, hard)) return false;
    if ((m.bad[type] || 0) > now) return false;
    const p = cmd.placeNear(type, at.x, at.y, r0, r1, gap, type === "tower" ? lines : lines.concat(m.roads || [])); if (!p) { m.bad[type] = now + 12; return false; } if (danger(p)) { m.bad[type] = now + 15; return false; }
    const w = workers(p, n); if (!w.length) return false; if (cmd.build(type, p.x, p.y, ids(w))) { take(c); return true; } return false; };
  const queued = me.buildings.reduce((n, b) => n + b.items.length, 0), prod = done("barracks").length + done("archery").length + done("stable").length + done("siegeworks").length;
  const pendingHouses = sites.filter(s => s.type === "house").length;
  if (me.popCap < me.popLimit && me.popCap + pendingHouses * 10 - me.pop < 3 + prod * 2 + Math.min(queued, 4) && pendingHouses < (me.age > 1 ? 2 : 1)) (put("house", back, 0, 13, 1, me.age > 1 ? 2 : 1, true) || put("house", home, 5, 20, 1, me.age > 1 ? 2 : 1, true));
  if (!tcs.length && !B("towncenter").length) put("towncenter", home, 0, 20, 1, 6, true);

  // Beladene Wagen suchen ihren neuen Platz: Lager am nächsten Vorkommen, alles andere daheim
  for (const u of me.units) if (u.cargo && u.job === "idle") { const k = { lumbercamp: "wood", mine: "gold", quarry: "stone" }[u.cargo], n = k && cmd.findNode(k, u.x, u.y, 60), at = n && !danger(n) ? n : home, p = cmd.placeNear(u.cargo, at.x, at.y, at === home ? 4 : 0, at === home ? 22 : 7, at === home ? 1 : 0); if (p) cmd.settle([u.id], p.x, p.y); }
  // Lager an die Vorkommen
  const camp = (type, kind, first) => {
    if (sites.some(s => s.type === type)) return; const own = B(type), drops = own.concat(tcs), from = own.length ? own[own.length - 1] : home;
    let n = cmd.findNode(kind, from.x, from.y, 45); if (!n) n = cmd.findNode(kind, home.x, home.y, 60); if (!n || danger(n)) return; const d = nearest(drops, n);
    if (me.nomad && own.length) {   // Wandervolk: ein erschöpftes Lager zieht weiter, statt neu gebaut zu werden
      if (me.units.some(u => u.cargo === type)) return; const dry = own.find(b => b.packable && !cmd.findNode(kind, b.x, b.y, 7)); if (dry && dist(dry, n) > 8) { cmd.pack([dry.id]); cmd.log("Lager zieht um", type, Math.round(dry.x), Math.round(dry.y), "nach", Math.round(n.x), Math.round(n.y)); return; } }
    if (!d || dist(d, n) > (own.length ? 8 : first)) put(type, n, 0, 6, 0, 2, true); };
  if (m.n % 3 === 0) {
    if (vill.length >= 7 || B("lumbercamp").length) camp("lumbercamp", "wood", 4.5);
    if (vill.length >= 10 * L.vill) { const b = cmd.findNode("food", home.x, home.y, 22); if (b && b.dist > 6 && !B("mill").length) put("mill", b, 0, 6, 0, 2, true); }
    // Bauernhof vor dem ersten Feld, weitere, wenn rundum kein Platz mehr ist
    const hofs = B("farmstead"); if (vill.length >= 11 * L.vill && !hofs.length) put("farmstead", back, 0, 8, 0, 2, true) || put("farmstead", home, 4, 12, 0, 2, true) || put("farmstead", home, 4, 20, 0, 2, true); else if (hofs.length && hofs.length < 4 && m.nofield > now && !sites.some(s => s.type === "farmstead")) put("farmstead", home, 5, 22, 0, 2, true);
    if (me.age > 1 && !B("mill").length && B("farm").length > 4 && hofs.length) put("mill", hofs[0], 0, 9, 0, 2);
    if (vill.length >= 12 * L.vill) { camp("mine", "gold", 5); if (me.age > 1) { const s = cmd.findNode("stone", home.x, home.y, 40); if (s && !sites.length && !danger(s) && !B("quarry").some(b => dist(b, s) < 8)) put("quarry", s, 0, 7, 0, 2); } }
  }
  // Werkstätten: Fisch am Ufer, Brot aus gut bestellten Feldern, Gold aus dem Abraum, Nachwuchs für den Wald. Nie auf Kosten von Heer oder Aufstieg
  if (L.every < 5 && me.age >= 2 && m.n % 6 === 4 && !threat.length && sites.length < 3 && !upWish && done("barracks").length) { m.shopAt = m.shopAt || {};
    const shop = (t, at, r, spare) => { if (m.shopAt[t] > now || !cmd.can(t)) return false; const c = cmd.cost(t); if (res.wood < (c.wood || 0) + spare || res.stone < (c.stone || 0)) return false; m.shopAt[t] = now + 60; if (!put(t, at, 0, r, 0, 2)) return false; cmd.log("Werkstatt", t); return true; };
    const mill = done("mill")[0], pit = done("mine")[0], camp0 = done("lumbercamp")[0], fields = done("farm").length + done("chinampa").length;
    (B("fishery").length < 2 && vill.length > 12 && shop("fishery", home, 26, 60)) || (mill && fields > 4 && !B("bakery").length && shop("bakery", mill, 8, 60)) || (pit && !B("smelter").length && vill.length > 20 && shop("smelter", pit, 8, 160)) || (camp0 && !B("forester").length && vill.length > 24 && now > 900 && shop("forester", camp0, 7, 120)); }
  const toward = front0 ? { x: front0.ix, y: front0.iy } : { x: home.x + (me.W / 2 - home.x) * 0.25, y: home.y + (me.H / 2 - home.y) * 0.25 };
  const military = (type, n) => { if (B(type).length < n && !sites.some(s => s.type === type)) return ["market", "temple", "wonder"].includes(type) && put(type, back, 0, 13, 2, 3) || put(type, toward, 0, 18, 2, 3) || put(type, home, 4, 22, 1, 3); };
  // Türme dorthin, wo sie zählen: hinter die Tore, an die Anmarschwege, dann auf die Feindseite bedrohter Lager. Nie zwei auf einem Fleck.
  const guardTower = () => { if (!m.guard) return false; const own = B("tower").concat(B("castle")), c = []; const add = (x, y, w) => { if (!own.some(t => dist(t, { x, y }) < 7)) c.push({ x, y, w }); };
    if (m.fort && m.fort.gates) for (const g of m.fort.gates) { const x = g.x + (g.v ? 0.5 : 1.5), y = g.y + (g.v ? 1.5 : 0.5), l = dist(home, { x, y }) || 1; add(x + (home.x - x) / l * 3, y + (home.y - y) / l * 3, 4 - (front0 ? dist(front0, { x, y }) * 0.08 : 0)); }
    for (const b of B("bridge")) { const l = dist(b, home) || 1; add(b.x + (home.x - b.x) / l * 4, b.y + (home.y - b.y) / l * 4, 3); }      // Brückenkopf
    if (me.faction === "roman") for (const b of me.enemies) if (b.type === "bridge" && core.some(k => dist(k, b) < 20)) { const l = dist(b, home) || 1; add(b.x + (home.x - b.x) / l * 5, b.y + (home.y - b.y) / l * 5, 5); }      // Turm an die Stelle, wo der Feind übersetzen will
    for (const b of holes) { const l = dist(b, home) || 1; add(b.x + (home.x - b.x) / l * 3, b.y + (home.y - b.y) / l * 3, 3.5 + b.n); }      // Hintertür: erst der Turm dorthin, wo es schon zweimal schiefging
    m.fronts.forEach((f, i) => add(home.x + (f.x - home.x) * 0.85, home.y + (f.y - home.y) * 0.85, 3.2 - i * 0.7 + Math.min(2, f.w * 0.5)));
    for (const b of me.buildings) if (["mine", "quarry", "lumbercamp", "farmstead"].includes(b.type)) { const f = nearest(m.fronts, b); if (!f) continue; const l = dist(f, b) || 1, k = Math.min(3, l * 0.5); add(b.x + (f.x - b.x) / l * k, b.y + (f.y - b.y) / l * k, 1.6 - l * 0.05 + (m.hit[b.id] || m.scars.some(s => dist(s, b) < 9) ? 2.5 : 0)); }
    for (const p of c.sort((a, b) => b.w - a.w).slice(0, 4)) if (put("tower", p, 0, 4, 0, 2)) { cmd.log("Turm", Math.round(p.x), Math.round(p.y)); return true; } return false; };
  // Haltung zur Verteidigung: einmal gewählt, danach entscheidet, was geschieht
  if (m.mood === undefined) { const g = GUARD[me.faction] || GUARD.japan; let r = cmd.random(); m.mood = g.findIndex(p => (r -= p) < 0); if (m.mood < 0) m.mood = 2; cmd.log("Haltung: Befestigung", MOOD[m.mood]); }
  if (!m.found && foes.some(f => dist(f, home) < 32 || core.some(b => dist(b, f) < 9))) m.found = now;
  if (!m.struck && (threat.length > 2 || me.buildings.some(b => b.attacked && b.type !== "bridge"))) m.struck = now;
  if (!m.guard && (m.mood === 0 || m.mood === 1 && m.found || m.mood === 2 && m.struck)) { m.guard = now || 1; if (m.mood) cmd.log("Befestigt sich", m.mood === 1 ? "Lager entdeckt" : "nach Angriff"); }
  // Rom sichert seine Brücken an beiden Enden, das eigene Ufer zuerst
  // Der Norden legt einen Hinterhalt: ein Tor in den Wall, wo auf beiden Seiten Wald steht
  if (m.fort && m.fort.gates && me.faction === "viking" && L.micro && m.n % 12 === 7 && !threat.length && res.wood > 80 && !me.buildings.some(b => b.type === "palisadegate" && b.ambush !== undefined && b.ambush !== -1 && b.ambush !== -2)) { const g = cmd.ambushSpot(); if (g && !m.fort.gates.some(q => dist(q, g) < 4)) { const w = workers(g, 3), c = cmd.cost("palisadegate"); if (w.length && ok(c, true) && cmd.build("palisadegate", g.x, g.y, ids(w), g.v)) { take(c); m.fort.gates.push({ x: g.x, y: g.y, v: g.v }); cmd.log("Tor für den Hinterhalt", g.x, g.y); } } }
  // Eingemauert? Wer das Dorfzentrum nicht mehr erreicht, bekommt ein Stück der eigenen Palisade geöffnet
  if (m.n % 8 === 5 && tcs.length && m.fort && m.fort.gates && !threat.length) { const v = vill.find(v => v.job !== "inside" && dist(v, home) < 45 && !cmd.reach(v.x, v.y, tcs[0].id)); m.ring = cmd.ring(); if (!v) m.walled_in = 0; else if (m.ring.inner.length) m.clear = m.clear || "eingeschlossen";
    else if ((m.walled_in = (m.walled_in || 0) + 1) > 1) { const w = me.buildings.filter(b => (b.type === "palisade" || b.type === "wall") && dist(b, v) < 6).sort((a, b) => dist(a, v) + dist(a, home) * 0.5 - dist(b, v) - dist(b, home) * 0.5)[0]; if (w) { cmd.remove(w.id); m.fort.look = now + 12; m.walled_in = 0; cmd.log("Palisade geöffnet", Math.round(w.x), Math.round(w.y)); } } }
  // Innere Wälle abtragen: nur Stücke, an die von außen niemand mehr herankommt. So entsteht nie eine Lücke.
  if (m.clear && m.n % 3 === 0 && !threat.length && m.fort && m.fort.gates) { const q = new Set(cmd.ring().inner), w = me.buildings.filter(b => q.has(b.id)).sort((a, b) => dist(a, home) - dist(b, home)).slice(0, 6);
    if (!w.length) { cmd.log("Innerer Wall abgetragen", m.clear, m.razed || 0); m.clear = null; m.razed = 0; } else { cmd.remove(ids(w)); m.razed = (m.razed || 0) + w.length; m.fort.gates = m.fort.gates.filter(g => !w.some(b => b.tx === g.x && b.ty === g.y)); } }
  // Das Dorf ist über den Wall hinausgewachsen: einen weiteren Ring planen, danach verschwindet der alte
  if (m.fort && m.fort.gates && m.fort.shut && !m.fort.grow && m.ring && m.n % 8 === 6 && me.age >= 2 && !threat.length && !upWish && res.wood > 180 && now > (m.fort.growAt || 0)) { const F = m.fort, o = new Set(m.ring.out), far = me.buildings.filter(b => o.has(b.id) && b.done && !CAMPS.includes(b.type) && dist(b, home) < 34); F.growAt = now + 60;
    if (far.length > 2) { const r = Math.min(40, Math.max(F.reach + 5, 9 + Math.max(...far.map(b => Math.max(Math.abs(b.x - home.x), Math.abs(b.y - home.y)))))), p = cmd.planWall(12, r, 170, 2, true);
      if (p && p.walls.length) { F.gates = p.gates.concat(F.gates); F.reach = r; F.walls = p.walls.map(t => [t.x, t.y]); F.keep = (F.keep || []).concat(...F.walls); F.grow = { until: now + 300 }; F.shut = false; F.look = now; cmd.log("Wall wird erweitert", p.walls.length, "Stück, draußen", far.length); } } }
  // Ausguck: der Norden stellt Spähtürme, Japan eine Kette von Leuchtfeuern, beide weit vor dem Dorf in Richtung Feind
  if (m.scouts === undefined) m.scouts = cmd.random() < 0.8;
  if (m.scouts && L.micro && m.n % 9 === 4 && civ > 14 && !threat.length && !upWish) for (const t of LOOKOUT) if (cmd.can(t) && B(t).length < (t === "beacon" ? 3 : 2) && res.wood > 130) {
    const f = front0 || { x: me.W / 2, y: me.H / 2 }, a = Math.atan2(f.y - home.y, f.x - home.x), k = B(t).length, at = [t === "beacon" ? [12, 0] : t === "relaystation" ? [18, 0] : [35, 0], t === "beacon" ? [36, 0.35] : t === "relaystation" ? [35, 0.2] : [33, 0.9], [36, -0.7]][k], p = { x: Math.max(6, Math.min(me.W - 7, home.x + Math.cos(a + at[1]) * at[0])), y: Math.max(6, Math.min(me.H - 7, home.y + Math.sin(a + at[1]) * at[0])) };
    if (cmd.explored(p.x, p.y) && cmd.linked(p.x, p.y) && put(t, p, 0, 7, 1, 2)) cmd.log({ beacon: "Leuchtfeuer", watchtower: "Spähturm", relaystation: "Örtöö" }[t], Math.round(p.x), Math.round(p.y)); }
  // Alarm: wer gerade nichts zu tun hat, stellt sich zwischen Dorf und Feind, noch bevor der da ist
  if (L.micro && m.n % 4 === 2 && !threat.length) for (const b of me.buildings) if (LOOKOUT.includes(b.type) && b.done) { const f = foes.filter(e => e.military && dist(e, b) < 17); if (f.length < 3 || now < (m.alarmAt || 0)) continue; const g = mil.filter(u => u.job === "idle" && !u.fighting && !SIEGE.includes(u.type) && dist(u, home) < 40), l = dist(home, f[0]) || 1; m.alarmAt = now + 25; m.found = m.found || now;
    if (g.length > 4) { cmd.attackMove(ids(g), home.x + (f[0].x - home.x) / l * Math.min(l, 17), home.y + (f[0].y - home.y) / l * Math.min(l, 17)); cmd.log("Alarm vom Ausguck", f.length, "Feinde"); } break; }
  if (m.guard && L.micro && m.n % 5 === 4 && cmd.can("bridgefort") && !sites.some(s => s.type === "bridgefort" || s.type === "bridge") && B("bridgefort").length < 4 && threat.length < 3) { const c = cmd.cost("bridgefort"), b = done("bridge").filter(b => cmd.canPlace("bridgefort", b.tx, b.ty) && !danger(b)).sort((a, b) => dist(a, home) - dist(b, home))[0];
    if (b && ok(c, true)) { const w = workers(b, 3); if (w.length && cmd.build("bridgefort", b.tx, b.ty, ids(w))) { take(c); cmd.log("Brückenkastell", Math.round(b.x), Math.round(b.y)); } } }
  if (vill.length >= 13 * L.vill) military("barracks", 1);
  // Ausbau der Zweitlager: Siedler hinüber, dann Lager an die Vorkommen, Höfe, Häuser, Turm und eine Kaserne
  if (L.micro && tcs.length > 1 && m.n % 4 === 1 && sites.length < 5) for (const t of tcs.slice(1)) {
    if (dist(t, home) < 18 || danger(t) || near(t, 14)) continue; const by = (k, r = 14) => me.buildings.filter(b => b.type === k && dist(b, t) < r), folk = vill.filter(v => dist(v, t) < 18).length;
    if (folk < 7 && vill.length > 16 && now > (m.settleAt || 0)) { const move = vill.filter(v => v.job === "gather" && v.carry < 3 && !busy.has(v.id) && dist(v, t) > 22 && dist(v, home) < 20).sort((a, b) => dist(a, t) - dist(b, t)).slice(0, 7 - folk); if (move.length && cmd.linked(t.x, t.y)) { cmd.move(ids(move), t.x + 3, t.y + 3); move.forEach(v => busy.add(v.id)); m.settleAt = now + 45; cmd.log("Siedler ziehen um", move.length); } }
    if (sites.some(s => dist(s, t) < 16)) continue; const lay = (k, at, r0, r1, gap, n) => { if (!put(k, at, r0, r1, gap, n)) return false; cmd.log("Zweitlager", k, Math.round(t.x), Math.round(t.y)); return true; };
    let hit = false; for (const [k, r] of [["mine", "gold"], ["lumbercamp", "wood"], ["quarry", "stone"]]) { if (hit) break; const n = cmd.findNode(r, t.x, t.y, 15); if (n && dist(n, t) > 4 && !danger(n) && !by(k, 20).some(b => dist(b, n) < 8)) hit = lay(k, n, 0, 6, 0, 2); }
    if (hit) break; const hof = by("farmstead").find(b => b.done), fields = by("farm", 20).length;
    if (!by("farmstead").length ? lay("farmstead", t, 3, 10, 0, 2) : hof && fields < 5 && lay("farm", hof, 0, 9, 0, 1)) break;
    if (by("house").length < 3 && me.popCap < me.popLimit && lay("house", t, 4, 12, 1, 1)) break;
    if (fields > 1 && !by("tower").length && lay("tower", front0 ? { x: t.x + (front0.x - t.x) / (dist(front0, t) || 1) * 7, y: t.y + (front0.y - t.y) / (dist(front0, t) || 1) * 7 } : t, 0, 7, 0, 2)) break;
    if (fields > 2 && !by("barracks", 18).length && B("barracks").length < 4 && lay("barracks", t, 4, 13, 1, 3)) break; }
  // Zweite Siedlung: wo daheim etwas zur Neige geht, oder als Ausbau, wenn die Vorräte reichen. Der Platz richtet sich nach dem Zweck.
  if (L.micro && me.age >= 2 && m.n % 5 === 2 && tcs.length && !threat.length && !upWish && vill.length > 19 * L.vill && B("towncenter").length < (me.W > 150 ? 3 : 2) && B("towncenter").every(b => b.done) && now > (m.outAt || 0)) {
    const lack = ["gold", "stone", "wood"].find(k => !tcs.some(t => cmd.findNode(k, t.x, t.y, 20))), c = cmd.cost("towncenter"), grow = now > 780 && mil.length >= 8 && vill.length > 22 * L.vill; if (lack || grow) m.wantTc = now + 12; if (lack || grow) for (const k in c) keep[k] = Math.max(keep[k], c[k]);
    if (ok(c, true) && (lack || grow || res.wood > c.wood + 250 && res.stone > (c.stone || 0) + 100)) { let best = null; for (const kind of [lack, "gold", "stone", "wood"]) { if (best || !kind) continue;
      for (let i = 0; i < 24; i++) { const a = i * 0.785 + (i >> 3) * 0.26, d = 30 + (i >> 3) * 14, x = home.x + Math.cos(a) * d, y = home.y + Math.sin(a) * d; if (x < 6 || y < 6 || x > me.W - 7 || y > me.H - 7 || !cmd.explored(x, y)) continue; const n = cmd.findNode(kind, x, y, 13); if (!n || danger(n) || tcs.some(t => dist(t, n) < 24) || me.enemies.some(e => e.building && dist(e, n) < 30)) continue;
        const q = dist(n, home) + (cmd.findNode("wood", n.x, n.y, 12) ? 0 : 12) - (front0 ? dist(front0, n) * 0.15 : 0); if (!best || q < best.q) best = { x: n.x, y: n.y, q }; } }
      // Der Platz liegt jenseits des Wassers: erst die Brücke, dann die Siedler
      if (best && !cmd.linked(best.x, best.y)) { m.across = { x: best.x, y: best.y }; m.outAt = now + 60; }
      else if (best && put("towncenter", best, 3, 10, 1, 5, true)) { cmd.log("Zweite Siedlung", lack ? "wegen " + lack : "Ausbau", Math.round(best.x), Math.round(best.y)); m.outAt = now + 150; } else m.outAt = now + 40; } }
  if (me.age >= 2) {
    // Bauplan des Volkes, Schritt für Schritt: erst wenn ein Gebäude in Arbeit ist, kommt das nächste. Dafür wird Holz zurückgelegt.
    if (done("barracks").length) for (const step of S.build) { const [t, k] = step.split(":"), n = Math.min(+k || 1, Math.max(1, t === "barracks" || t === "archery" ? L.trainers : 9)); if (B(t).length >= n || (m.bad[t] || 0) > now || !cmd.can(t)) continue;
      if (t === "tower") { if (res.stone >= 150) guardTower(); } else if (!military(t, n) && mil.length > 4 && !threat.length && !upWish) spend.wood -= Math.min(spend.wood, cmd.cost(t).wood || 0); break; }
    if (res.wood > 450 && L.trainers > 1) { military("barracks", L.trainers); if ((S.archer || S.axethrower || S.atlatl * 1.2) > 2) military("archery", 2); }
    if (vill.length > 24 * L.vill && res.wood > 260) military("market", 1);
    if (me.age === 3 && cmd.can("wonder") && mil.length > 16 && !threat.length) military("wonder", 1);   // nur mit Mods, die ein Weltwunder kennen
    if (me.age === 3 && L.trainers > 1) { if (mil.length > 8) military("temple", 1); if (res.stone > 420) military("castle", S.towers > 1 ? 2 : 1); }
    if (done("market").length && m.n % 4 === 0) {        // Überschuss verkaufen, Mangel decken
      for (const r of ["wood", "food", "stone"]) if (res[r] > (r === "stone" && !B("castle").length ? 900 : 700) + (keep[r] || 0) && me.prices[r].sell > 35) { cmd.trade("sell", r); break; }
      if (res.gold > 700 + keep.gold) { const r = ["food", "wood"].sort((a, b) => res[a] - res[b])[0]; if (res[r] < 200 && me.prices[r].buy < 200) cmd.trade("buy", r); } }
    if (me.age === 3 && res.wood > 600) military("siegeworks", 2);
    if (res.stone >= 150 && B("tower").length < S.towers + Math.min(3, holes.length) && mil.length > 9 && vill.length > 20 * L.vill && !upWish) guardTower();
  }
  // Wehranlage: wer sich dazu entschließt (Vorliebe des Volkes oder schlechte Erfahrungen), zieht einen geschlossenen Ring aus
  // Palisaden zwischen Wald, Wasser und Fels, mit Toren an echten Wegen. Nach der Befestigungslehre wird daraus Stein.
  if (L.micro && me.age >= 2) {
    if (!m.fort && m.fort !== false && m.guard) m.fort = { at: now + 10 + cmd.random() * 40, tries: 0 };
    const F = m.fort, begun = F && F.gates; spend.wood += wallWood;
    // Anfangen nur in Ruhe und mit genug Leuten; ein begonnener Ring wird auch in unruhigen Zeiten geschlossen, nur nicht dort, wo gerade Feinde stehen
    if (F && now > F.at && m.n % 2 === 0 && (begun ? threat.length < 10 && civ > 8 : !threat.length && !upWish && mil.length > 7 && B("smithy").length && done("barracks").length + done("archery").length > 1 && civ > 17 * L.vill)) {
      const stone = me.techs.fortification === 2, gateAt = g => me.buildings.find(b => b.tx === g.x && b.ty === g.y && (b.type === "gate" || b.type === "palisadegate")), open = sites.filter(b => BARRIER.includes(b.type)).length;
      const raise = (type, g) => { const c = cmd.cost(type); if (!ok(c, true) || danger(g) || !cmd.canPlace(type, g.x, g.y, g.v)) return false; const w = soldiers(g, 4) || workers(g, 3); if (!w.length || !cmd.build(type, g.x, g.y, ids(w), g.v)) return false; take(c); return true; };
      // Der Umkreis steht mit der ersten Planung fest, sonst entstünde ein zweiter Ring neben dem ersten
      const reach = F.gates && F.reach ? F.reach : Math.min(38, Math.max(25, 7 + me.buildings.reduce((k, b) => { const d = Math.max(Math.abs(b.x - home.x), Math.abs(b.y - home.y)); return BARRIER.includes(b.type) || d > 28 ? k : Math.max(k, d); }, 0)));
      const adopt = p => { F.walls = p.walls.map(t => [t.x, t.y]); F.keep = [].concat(...F.walls); for (const g of F.gates) for (let k = 0; k < 3; k++) F.keep.push(g.x + (g.v ? 0 : k), g.y + (g.v ? k : 0)); F.i = 0; F.look = now; };
      if (!F.gates) { const p = cmd.planWall(12, reach, 130, 2); if (p) { F.gates = p.gates; F.reach = reach; F.mat = 0; F.shut = false; adopt(p); cmd.log("Befestigung", p.walls.length, "Stück", p.gates.length, "Tore"); } else { F.at = now + (++F.tries > 6 ? 180 : 45); if (F.tries === 7) cmd.log("Kein Platz für einen Wall"); } }
      else {
        const bare = F.gates.find(g => !gateAt(g)), wood = stone && F.gates.find(g => { const b = gateAt(g); return b && b.done && b.type === "palisadegate"; });
        if (bare && !sites.some(b => b.tx === bare.x && b.ty === bare.y)) {  if (!raise(stone && res.stone > 60 ? "gate" : "palisadegate", bare) && !danger(bare) && ++F.tries > 30) { F.tries = 0; F.gates = null; F.at = now + 20; } }
        if (F.gates && open < 14) {
          // Zuerst muss der Ring dicht sein. Alle 15 Sekunden wird vom Dorf aus nachgesehen, ob es irgendwo hinausgeht: gefällter Wald, eingerissene Stücke, neue Häuser davor
          if (F.grow) { if (now - F.look > 12) { F.look = now; m.ring = cmd.ring(); const o = new Set(m.ring.out), left = me.buildings.filter(b => o.has(b.id) && b.done && !CAMPS.includes(b.type) && dist(b, home) < 34).length; if (!left || now > F.grow.until) { cmd.log(left ? "Erweiterung aufgegeben" : "Neuer Ring geschlossen"); F.grow = null; F.shut = !left; F.growAt = now + (left ? 420 : 150); if (!left) m.clear = "erweitert"; } } }
          else if (now - F.look > 15) { const p = cmd.planWall(12, reach, 130, 0); if (p) { if (p.walls.length) { const same = F.walls && F.walls.length === p.walls.length; F.wait = same ? (F.wait || 0) + 1 : 0; adopt(p); if (F.wait > 4 && F.gates.length < 5) { F.wait = 0; const q = cmd.planWall(12, reach, 130, 1); if (q && q.gates.length) { F.gates = F.gates.concat(q.gates); adopt(q); cmd.log("Weiteres Tor"); } } } F.shut = !p.walls.length; F.look = now; if (F.shut && !F.told) { F.told = true; cmd.log("Wall geschlossen"); } } else { F.look = now; if (++F.tries > 12) { F.tries = 0; F.gates = null; } } }
          let crew = null, n = 0; const c = cmd.cost("palisade");
          const gap = holes[0]; if (gap && !F.shut && F.gates) F.walls.sort((a, b) => dist({ x: a[0], y: a[1] }, gap) - dist({ x: b[0], y: b[1] }, gap));
          if (!F.shut && F.gates) for (const [x, y] of F.walls) { if (n > 11 || !ok(c, true)) break; if (!cmd.canPlace("palisade", x, y, false) || danger({ x, y })) continue; crew = crew || soldiers({ x, y }, 4) || workers({ x, y }, 4); if (!crew.length) break; if (cmd.build("palisade", x, y, ids(crew), false, n > 0)) { take(c); n++; } }
          // Erst der dichte Ring wird Stück für Stück zu Stein
          else if (F.shut && stone && open < 6) { if (wood && res.stone > 60) raise("gate", wood); else { const cs = cmd.cost("wall"); for (const b of me.buildings.filter(b => b.type === "palisade" && b.done).sort((a, b) => dist(a, gap || front0 || home) - dist(b, gap || front0 || home)).slice(0, 6)) { if (!ok(cs, false) || danger(b)) break; crew = crew || soldiers(b, 4) || workers(b, 2); if (!crew.length) break; if (cmd.build("wall", b.tx, b.ty, ids(crew), false, n > 0)) { take(cs); n++; } } } }
        }
      }
    }
    // Tore besetzen: je drei Bogenschützen
    const rim = m.ring && m.ring.outer.length ? new Set(m.ring.outer) : null;     // nur der äußere Ring wird besetzt
    if (m.n % 6 === 0 && (threat.length || now > (m.down || 0))) { const bows = mil.filter(u => (u.type === "archer" || u.type === "axethrower") && u.job === "idle" && !u.fighting && dist(u, home) < 30); let spare = bows.length - (threat.length ? 0 : 3); for (const g of me.buildings) if (g.done && g.shelter === 3 && g.guests < 3 && ["gate", "palisadegate"].includes(g.type) && (!rim || rim.has(g.id)) && spare > 0) { const c = bows.sort((a, b) => dist(a, g) - dist(b, g)).splice(0, Math.min(spare, 3 - g.guests)); if (c.length && cmd.shelter(ids(c), g.id)) spare -= c.length; }
      // Rom stellt auch auf Mauern und Palisaden Schützen, dort, wo der Feind steht, sonst neben den Toren
      const posts = me.buildings.filter(b => b.done && b.shelter === 1 && BARRIER.includes(b.type) && (!rim || rim.has(b.id))); let up = posts.reduce((k, b) => k + b.guests, 0); const cap = threat.length ? 14 : m.mood === 0 ? 6 : 3;
      if (posts.length && spare > 0 && up < cap) { const gts = me.buildings.filter(b => b.done && (b.type === "gate" || b.type === "palisadegate")), at = threat[0] || front0 && nearest(gts, front0) || front0 || home; for (const p of posts.filter(b => !b.guests).sort((a, b) => dist(a, at) - dist(b, at))) { if (spare <= 0 || up >= cap || !bows.length) break; const u = bows.sort((a, b) => dist(a, p) - dist(b, p)).shift(); if (cmd.shelter([u.id], p.id)) { spare--; up++; } } } }
  }
  // Türme bestücken: Geschütze zuerst auf den Turm, der dem Feind am nächsten steht; ohne Geschütz steigen bei Gefahr Bogenschützen hinauf
  if (L.micro && m.n % 6 === 3 && (threat.length || m.guard && now > (m.down || 0))) { const tw = me.buildings.filter(b => b.done && b.mounts && b.mount < b.mounts), up = me.buildings.reduce((k, b) => k + (b.engines || 0), 0), at = threat[0] || front0 || home;
    if (tw.length) { tw.sort((a, b) => dist(a, at) - dist(b, at)); const free = u => u.job === "idle" && !u.fighting && dist(u, home) < 32, guns = mil.filter(u => GUNS.includes(u.type)), g = guns.filter(free), t = tw.find(b => !b.mount);
      if (t && g.length && up < (me.faction === "roman" ? 3 : 2) && (guns.length > 1 || threat.length || m.mood === 0)) { const u = g.sort((a, b) => dist(a, t) - dist(b, t))[0]; if (cmd.shelter([u.id], t.id)) cmd.log("Geschütz auf den Turm", u.type); }
      else if (threat.length) { const b = mil.filter(u => (u.type === "archer" || u.type === "axethrower") && free(u)).sort((a, b) => dist(a, tw[0]) - dist(b, tw[0])).slice(0, tw[0].mounts - tw[0].mount); if (b.length) cmd.shelter(ids(b), tw[0].id); } } }
  // Besatzung wieder herunterholen: vor dem eigenen Feldzug, aus Werken, die gleich fallen, und von Seiten, an denen niemand mehr steht
  if (L.micro && m.n % 3 === 1) { const manned = me.buildings.filter(b => b.done && ((b.guests && BARRIER.includes(b.type)) || b.mount)), off = (b, why) => { if (b.guests && BARRIER.includes(b.type)) cmd.release([b.id]); if (b.mount) cmd.unmount([b.id]); cmd.log("Besatzung herunter", why, b.type); };
    const falls = manned.filter(b => b.hp < 0.3 && b.attacked), idle = threat.length ? manned.filter(b => !falls.includes(b) && !near(b, 14) && dist(b, nearest(threat, b)) > 20) : [];
    for (const b of falls) off(b, "fällt"); if (idle.length && now > (m.shift || 0)) { m.shift = now + 20; for (const b of idle.slice(0, 4)) off(b, "Seitenwechsel"); }
    if (!threat.length && m.state === "build" && now > (m.down || 0) && now - (m.hitAt || 0) > 25 && now - m.lastAttack > L.gap * 0.7 && now > L.firstAttack * 0.8 && mil.length >= 8 && manned.length) { m.down = now + 120; let gate = false, gun = m.mood !== 0;   // eine Torwache und bei Befestigern ein Turmgeschütz bleiben oben
      for (const b of manned) { if (!gate && b.shelter === 3 && b.guests) { gate = true; continue; } if (!gun && b.engines) { gun = true; continue; } off(b, "Feldzug"); } } }
  if (!threat.length) { if (now - (m.calm || now) > 60 && m.n % 20 === 7) { const t = me.buildings.filter(b => b.mount && !b.engines); if (t.length) cmd.unmount(ids(t)); } m.calm = m.calm || now; } else m.calm = 0;
  // Brücken mit Zweck: zu Rohstoffen, die daheim fehlen, und als Aufmarschweg zum Gegner. Wer sonst gar nicht hinüberkommt, hat es eilig.
  if (L.every < 5 && m.n % 6 === 1 && now > (m.bridgeAt || 90) && threat.length < 3 && vill.length > 8 && !sites.some(s => s.type === "bridge")) { m.bridgeAt = now + 15; m.spans = m.spans || [];
    let p = null, why = ""; if (m.across && res.wood > 200) { p = cmd.planBridge(m.across.x, m.across.y); why = "Siedlung"; if (p) p.goal = m.across; m.across = null; }
    // Reiche Vorkommen am anderen Ufer: nicht erst, wenn daheim alles leer ist
    if (!p && L.micro && me.age >= 2 && !m.claim && res.wood > 420) for (const k of ["gold", "stone"]) if (!p) { p = cmd.planBridge(k); why = k; if (p) p.goal = { x: p.tx, y: p.ty, kind: k }; }
    for (const k of ["gold", "stone"]) if (!p && (k === "gold" || me.age > 1) && !cmd.findNode(k, home.x, home.y, 45)) { p = cmd.planBridge(k); why = k; if (p && p.gain < 25) p = null; }
    if (!p && (me.age > 1 || mil.length > 5)) { const foe = nearest(me.enemies.filter(e => e.building && e.type === "towncenter"), home) || nearest(me.enemies.filter(e => e.building), home), t = foe || nearest(guesses(me).filter(g => !cmd.explored(g.x, g.y)), home) || { x: me.W / 2, y: me.H / 2 }; p = cmd.planBridge(t.x, t.y); why = foe ? "Aufmarsch" : "Erkundung"; if (p && (p.gain < 9999 ? p.gain < 35 || res.wood < 350 || !L.micro : false)) p = null; }
    if (p && !danger(p) && m.spans.filter(q => dist(q, p) < 7).length < 4 && m.spans.length < 14) { const c = { wood: (cmd.cost("bridge").wood || 30) * p.parts.length }; if (!ok(c, true)) { if (p.gain === 9999) keep.wood = Math.max(keep.wood, c.wood); } else { const w = workers(p, 3); if (w.length) { let n = 0; for (const q of p.parts) if (cmd.build("bridge", q.x, q.y, ids(w), false, n > 0)) n++; if (n) { take(c); m.spans.push({ x: p.x, y: p.y }); if (p.goal && p.goal.kind) m.claim = p.goal; m.bridgeAt = now + 45; cmd.log("Brücke", why, p.len, "breit"); } } } } }
  // Am anderen Ufer angekommen: Abbau einrichten
  if (m.claim && m.n % 5 === 3 && !threat.length && cmd.linked(m.claim.x, m.claim.y)) { const g = m.claim, t = g.kind === "stone" ? "quarry" : "mine"; if (B(t).some(b => dist(b, g) < 9)) { if (!m.claimed) { m.claimed = 1; cmd.log("Abbau jenseits des Wassers", g.kind, Math.round(g.x), Math.round(g.y)); } } else if (!sites.some(s => s.type === t) && !danger(g)) put(t, g, 0, 7, 0, 3, true); }
  // Reparieren, wo keine Gefahr droht
  if (m.n % 6 === 0 && !threat.length) { const b = me.buildings.find(x => x.done && x.hp < 0.75 && !m.hit[x.id] && !near(x, 16) && x.type !== "farm" && x.type !== "chinampa" && !danger(x)); if (b && !vill.some(v => v.job === "build" && v.target === b.id) && res.wood > 60) cmd.work(ids(workers(b, 2)), b.id); }

  // ---- Dorfbewohner ----
  for (const t of tcs) if (!(threat.length > mil.length + 2 && civ > 14) && civ + t.items.filter(i => i === "villager").length < target && t.items.length < (vill.length > 12 ? 2 : 1) && spend.food >= 50 && !(keep.food && vill.length > 24)) { if (cmd.train("villager", [t.id])) spend.food -= 50; }
  // Bedarf -> Verteilung
  const W = me.age === 1 ? { food: 0.52, wood: 0.4, gold: vill.length > 9 ? 0.16 : 0, stone: 0 } : me.age === 2 ? { food: 0.42, wood: 0.27, gold: 0.29, stone: 0.05 } : { food: 0.4, wood: 0.22, gold: 0.34, stone: B("castle").length ? 0.05 : 0.1 };
  if (upWish) { if (res.food < ageCost.food) W.food += 0.15; if (res.gold < ageCost.gold) W.gold += 0.15; }
  if (saving) { W.wood += 0.16; W.stone += 0.05; }
  if (me.age === 2 && res.wood < 80) W.wood += 0.08;                       // ohne Holz keine Felder und keine Gebäude
  // Vor dem Winter füllt ein kluges Volk die Speicher, im Winter schickt es mehr Leute auf die mageren Felder
  const z = me.season, lean = L.micro && z && z.farm < 0.9 && z.left > 90, store = L.micro && z && z.farm >= 0.9 && z.next < 0.9 && z.left < 480 ? 700 : 0;
  if (store) { W.food += 0.08; if (m.stored !== me.season.id) cmd.log("Wintervorrat", res.food); } if (lean) W.food += 0.06; m.stored = store ? me.season.id : 0;
  for (const r in W) W[r] *= Math.max(0.12, Math.min(1.35, 1.35 - (res[r] - (keep[r] || 0) - (r === "food" ? store : 0)) / (r === "stone" ? 450 : 520)));   // Überfluss bremst, Mangel zieht Arbeiter an
  if (m.none) for (const r in m.none) if (m.none[r] > now) W[r] = 0;
  const count = { food: 0, wood: 0, gold: 0, stone: 0 }; for (const v of vill) if (v.job === "gather" || v.job === "deposit") count[v.res || "food"]++;
  const sum = Object.values(W).reduce((a, b) => a + b, 0) || 1, lack = r => W[r] / sum * vill.length - count[r];
  const farms = done("farm").concat(done("chinampa")), freeFarms = farms.filter(f => f.free);
  const send = (v, r) => {
    if (r === "food") {
      const seat = nearest(tcs, v) || home, b = cmd.findNode("food", seat.x, seat.y, 20), h = cmd.findNode("hunt", seat.x, seat.y, 18); let n = b && h ? (b.dist < h.dist + 4 ? b : h) : b || h;
      if (n && !danger(n) && dist(nearest(tcs.concat(done("mill"), done("farmstead")), n) || home, n) < 14) { cmd.gather(v.id, n.id); return true; }
      const f = nearest(freeFarms.filter(x => !danger(x)), v); if (f) { freeFarms.splice(freeFarms.indexOf(f), 1); cmd.gather(v.id, f.id); return true; }
      if (cmd.can("chinampa") && B("chinampa").length < 12 && ok(cmd.cost("chinampa"), true) && !(m.noshore > now)) { const p = cmd.placeNear("chinampa", home.x, home.y, 0, 24, 0, lines.concat(m.roads || [])); if (!p || danger(p)) m.noshore = now + 40; else if (cmd.build("chinampa", p.x, p.y, [v.id])) { take(cmd.cost("chinampa")); busy.add(v.id); return true; } }   // Ufer zuerst: der Ertrag ist besser
      const hofs = done("farmstead").sort((a, b) => dist(a, v) - dist(b, v)); if (hofs.length && B("farm").length + B("chinampa").length < 26 && ok(cmd.cost("farm"), true) && !(m.nofield > now)) { let p = null; for (const h of hofs) if (!danger(h) && (p = cmd.placeNear("farm", h.x, h.y, 0, 11, 0, lines.concat(m.roads || [])))) break; if (!p) m.nofield = now + 25; if (p && cmd.build("farm", p.x, p.y, [v.id])) { take(cmd.cost("farm")); busy.add(v.id); return true; } }
      return false;
    }
    // Wer im Zweitlager wohnt, arbeitet auch dort, solange es etwas zu holen gibt
    const seat = nearest(tcs, v) || home, all = done(r === "wood" ? "lumbercamp" : r === "gold" ? "mine" : "quarry"), local = tcs.length > 1 ? all.filter(c => nearest(tcs, c) === seat) : [], camps = local.some(c => cmd.findNode(r, c.x, c.y, 10)) ? local : all, at = nearest(camps, v) || home; let n = null;
    for (const c of camps.concat([camps === local ? seat : home])) { const q = cmd.findNode(r, c.x, c.y, 14); if (q && !danger(q) && (!n || q.dist < n.dist)) n = q; }
    n = n || cmd.findNode(r, at.x, at.y, 50); if (n && !danger(n)) { cmd.gather(v.id, n.id); return true; }
    m.none = m.none || {}; m.none[r] = now + 45; return false; };
  const order = () => Object.keys(W).filter(r => W[r] > 0).sort((a, b) => lack(b) - lack(a));
  for (const v of vill) if (v.job === "idle" && !busy.has(v.id)) for (const r of order()) if (send(v, r)) { count[r]++; busy.add(v.id); break; }
  if (m.n % 4 === 0) { const o = order(), hi = o[0], lo = o[o.length - 1]; if (hi && lack(hi) > 1.4) { const from = Object.keys(count).sort((a, b) => lack(a) - lack(b))[0]; if (from !== hi && lack(from) < -0.6) { const v = vill.find(u => u.job === "gather" && u.res === from && u.carry < 3 && !busy.has(u.id)); if (v && send(v, hi)) busy.add(v.id); } } }
  // Gefahr für die Dorfbewohner: mit Wehrpflicht greifen sie zu den Waffen, sonst fliehen sie zum Dorfzentrum
  const strong = mil.filter(u => dist(u, home) < 25).length, raid = threat.filter(e => !SIEGE.includes(e.type));
  if (raid.length) { if (raid.length > 3 && now - (m.alarm || 0) > 60) m.beaten = (m.beaten || 0) + 1; m.alarm = now; }
  if (raid.length > strong * 0.8 && raid.length < civ && me.techs.conscription === 2) {
    const need = Math.min(Math.floor(res.wood / 10), Math.ceil(raid.length * 1.6) - strong - militia.length, Math.floor(vill.length * 0.6)), e = nearest(raid, home);
    if (need > 0) { const c = vill.filter(v => dist(v, e) < 24 && v.hp > 0.5).sort((a, b) => dist(a, e) - dist(b, e)).slice(0, need); if (c.length) { cmd.arm(ids(c)); c.forEach(v => busy.add(v.id)); cmd.log("Miliz", c.length); } }
  }
  if (militia.length) { const e = raid.length ? nearest(raid, militia[0]) : null; if (e) { const f = militia.filter(u => !u.fighting); if (f.length && m.n % 2 === 0) cmd.attackMove(ids(f), e.x, e.y); } else if (now - (m.alarm || 0) > 12) { const stay = mil.length < 6 && now - m.alarm < 60 ? 4 : 0; if (militia.length > stay) cmd.disarm(ids(militia.slice(stay))); } }   // Gefahr vorbei: zurück an die Arbeit, bei schwachem Heer bleibt kurz eine Wache
  if (tcs.length) flee(vill.filter(v => !busy.has(v.id) && dist(v, home) > 6 && (v.attacked || (L.micro && danger(v))) && near(v, L.micro ? 7 : 4)));

  // ---- Forschung ----
  if (goal) { const c = cmd.cost(goal); let have = true; for (const r in c) if (spend[r] < c[r]) have = false; if (have && cmd.research(goal)) { for (const r in c) keep[r] -= c[r]; take(c); m.techAt = now + (me.age === 1 ? 30 : 14); } }

  // ---- Truppen: Zusammensetzung nach Vorliebe und Gegner ----
  const n = {}; for (const u of mil) n[u.type] = (n[u.type] || 0) + 1; for (const b of me.buildings) for (const i of b.items) n[i] = (n[i] || 0) + 1;
  const see = t => m.seen[t] || 0, inf = see("spearman") + see("swordsman") + see("legionary") + see("berserker") + see("samurai") + see("jaguar") + see("eagle"), far = see("archer") + see("axethrower") + see("atlatl");
  const want = {}; for (const t of LINE.concat(me.unique)) if (S[t]) want[t] = S[t]; for (const t in plan.units) want[t] = plan.units[t].want || 1;   // Truppen aus Mods
  const more = (t, v) => { if (want[t]) want[t] += v; };
  more("spearman", (see("cavalry") + see("yabusame") + see("horsearcher") + see("keshig")) * 0.9); more("archer", inf * 0.16); more("axethrower", inf * 0.12); more("yabusame", (see("catapult") + see("scorpio")) * 0.5); more("horsearcher", inf * 0.12 + (see("catapult") + see("scorpio")) * 0.4 - (see("archer") + see("yabusame")) * 0.25); more("eagle", far * 0.3 + see("yabusame") * 0.3 + (see("catapult") + see("scorpio")) * 0.6); more("atlatl", (see("legionary") + see("samurai") + see("keshig") + see("cavalry") + see("yabusame")) * 0.35 + see("horsearcher") * 0.5); more("keshig", (far + see("yabusame") + see("horsearcher")) * 0.7); more("cavalry", far * 0.35 + (see("catapult") + see("ram") + see("scorpio")) * 0.6); more("swordsman", see("spearman") * 0.2); more(me.unique, see("swordsman") * 0.15);
  if (me.age >= 2) want.spearman *= 0.7;
  const totalMil = mil.length, milCap = me.popLimit - target, pressing = threat.length > mil.length;
  const armyWish = me.age === 1 ? 4 : 999;
  if (totalMil < Math.min(armyWish, milCap) || pressing) {
    if (me.age >= 2 && done("siegeworks").length && totalMil > 7) for (const t in S.siege) { const cap = t === "ram" && m.walled > now ? 5 : me.age === 2 ? Math.min(2, S.siege[t]) : S.siege[t]; if ((n[t] || 0) < cap && cmd.can(t) && ok(cmd.cost(t)) && cmd.train(t)) take(cmd.cost(t)); }
    const types = Object.keys(want).filter(t => cmd.can(t)).sort((a, b) => (n[a] || 0) / want[a] - (n[b] || 0) / want[b]); let free = me.buildings.reduce((k, b) => k + (b.done && b.items.length < 2 && ["barracks", "archery", "stable"].includes(b.type) ? 1 : 0), 0);
    // Fehlt das Gold für die gewünschte Truppe, wird gespart statt mit Speeren aufgefüllt; bei Gefahr oder vollen Lagern zählt jeder Mann
    const share = t => (n[t] || 0) / want[t], plenty = threat.length > 3 || (res.food > 550 && res.wood > 350);
    for (let i = 0; i < 4 && free > 0; i++) for (const t of types) { const c = cmd.cost(t); if (!ok(c, pressing)) continue; if (!plenty && !pressing && share(t) > share(types[0]) * 1.3 + 2) continue; const at = AT[t] || (plan.units[t] && plan.units[t].at) || "barracks", b = done(at).filter(x => x.items.length < 2)[0]; if (!b) continue; if (cmd.train(t, [b.id])) { b.items.push(t); take(c); n[t] = (n[t] || 0) + 1; free--; break; } }
  }
  if (m.n % 15 === 1) { const G = m.fort && m.fort.gates && (front0 ? nearest(m.fort.gates, front0) : m.fort.gates[0]), r = !G && front0 ? { x: home.x + (front0.x - home.x) * 0.7, y: home.y + (front0.y - home.y) * 0.7 } : G ? { x: home.x + (G.x - home.x) * 0.65, y: home.y + (G.y - home.y) * 0.65 } : { x: home.x + (me.W / 2 - home.x) * 0.32, y: home.y + (me.H / 2 - home.y) * 0.32 }, p = cmd.placeNear("house", r.x, r.y, 0, 8, 1) || r; if (!m.rally || dist(m.rally, home) > 30 || dist(p, m.rally) > 7 && now - (m.rallyAt || -999) > 240 && m.state !== "attack") { m.rally = { x: p.x + 1, y: p.y + 1 }; m.rallyAt = now; } const pb = me.buildings.filter(b => b.done && ["barracks", "archery", "stable", "siegeworks"].includes(b.type)); if (pb.length) cmd.rally(ids(pb), m.rally.x, m.rally.y); }
  const rally = m.rally || toward;

  // ---- Gunst gegen Segen: im Gefecht für die Krieger, bei vollem Vorrat in ruhiger Zeit für die Ernte ----
  if (me.blessings.length && !me.blessed && m.n % 2 === 0) { const t = done("temple")[0], pick = id => { const i = me.blessings.findIndex(b => b.id === id); return i >= 0 && me.favor >= me.blessings[i].cost ? i : -1; };
    if (t) { const f = mil.filter(u => u.fighting), hurt = f.filter(u => u.hp < 0.6).length; let i = -1; if (f.length > 5) { if (hurt > f.length * 0.4) i = pick("serpent"); if (i < 0) i = pick("sun"); } else if (me.favor > 85 && !threat.length) i = pick("rain"); if (i >= 0) { cmd.bless([t.id], i); cmd.log("Segen", me.blessings[i].id, me.favor); } } }

  // ---- Kundschafter und Lagebild ----
  const known = me.enemies.filter(e => e.building && e.type !== "bridge" && !BARRIER.includes(e.type) && !me.rivals.some(r => r.id === e.owner && r.defeated));
  // Was wissen wir über die Stärke der anderen? Gesehenes bleibt im Gedächtnis und verblasst langsam.
  m.intel = m.intel || {}; const force = l => l.reduce((a, u) => a + (POWER[u.type] || (u.type.startsWith("hero_") ? 3.5 : 1)) * (0.4 + 0.6 * u.hp), 0);
  { const v = {}; for (const e of foes) if (e.military) (v[e.owner] = v[e.owner] || []).push(e); for (const o in v) { const p = force(v[o]), q = m.intel[o] = m.intel[o] || { p: 0, t: 0 }; if (p >= q.p) { q.p = p; q.t = now; } } for (const o in m.intel) m.intel[o].p *= 0.9975; }
  // Aussichtslos: kein Heer, kaum noch Volk, und der Feind steht mit Übermacht im Land. Nach zwei Minuten streckt das Volk die Waffen.
  const site = o => { const k = known.filter(e => e.owner === o); return k.find(e => e.type === "towncenter") || k[0]; };
  const guard = (o, t) => (m.intel[o] ? m.intel[o].p : 0) + known.reduce((a, e) => a + (e.owner === o && FORT[e.type] && dist(e, t) < 14 ? FORT[e.type] : 0), 0);
  const runner = cmd.can("scout") ? "scout" : "eaglescout", scouts = me.units.filter(u => u.type === "scout" || u.type === "eaglescout"), found = me.rivals.filter(r => r.defeated || known.some(e => e.owner === r.id)).length;
  if (scouts.length < (found < me.rivals.length && me.W > 150 && me.age > 1 ? 2 : 1) && L.every < 5 && vill.length > 8 && now > (m.scoutAt || 0) && !threat.length && cmd.can(runner) && ok(cmd.cost(runner))) { if (cmd.train(runner)) { take(cmd.cost(runner)); m.scoutAt = now + 150; } }
  for (const u of scouts) {
    const foe = nearest(foes.filter(e => e.military && dist(e, u) < 7), u);
    if (foe || u.attacked) { if (m.n % 2 === 0) { const e = foe || nearest(forts, u) || { x: me.W / 2, y: me.H / 2 }, dx = u.x - e.x, dy = u.y - e.y, l = Math.hypot(dx, dy) || 1, c = (v, M) => Math.max(3, Math.min(M - 4, v)); cmd.move(u.id, c(u.x + dx / l * 9 + (home.x - u.x) * 0.1, me.W), c(u.y + dy / l * 9 + (home.y - u.y) * 0.1, me.H)); } continue; }
    if (u.job !== "idle") continue;
    if (found < me.rivals.length) { const other = scouts.filter(o => o !== u), p = guesses(me).filter(p => !cmd.explored(p.x, p.y)).sort((a, b) => dist(a, u) - dist(b, u) - (other.length ? (dist(a, other[0]) - dist(b, other[0])) * 0.7 : 0))[0]; if (p && (m.tryT || 0) < 3) { m.tryT = (m.tryT || 0) + 1; cmd.move(u.id, p.x, p.y); } else { m.tryT = 0; cmd.explore(u.id); } continue; }
    const old = me.rivals.filter(r => !r.defeated && site(r.id)).sort((a, b) => ((m.spy || {})[a.id] || 0) - ((m.spy || {})[b.id] || 0))[0];     // reihum nachsehen, was die Nachbarn treiben
    if (old && now - ((m.spy || {})[old.id] || 0) > 70) { m.spy = m.spy || {}; m.spy[old.id] = now; const t = site(old.id), a = cmd.random() * 6.283, c = (v, M) => Math.max(3, Math.min(M - 4, v)); cmd.move(u.id, c(t.x + Math.cos(a) * 12, me.W), c(t.y + Math.sin(a) * 12, me.H)); } else cmd.explore(u.id);
  }

  // ---- Held ----
  const hero = me.units.find(u => u.hero);
  if (hero) { m.heroT = now;
    if (hero.ready) { const hurt = me.units.filter(u => u.hp < 0.5 && dist(u, hero) < hero.healRange); if (hurt.length >= 6 || hero.hp < 0.45) { if (cmd.ability(hero.id)) cmd.log("Heilruf", hurt.length); } }
    // Verwundet zieht er sich zurück und kommt erst wieder, wenn er genesen ist
    // Jeder zweite Held ficht bis zum Ende, die anderen weichen erst schwer verwundet
    if (m.brave === undefined || m.braveId !== hero.id) { m.braveId = hero.id; m.brave = cmd.random() < 0.5; } if (hero.hp < 0.28 && !m.brave) m.heroRest = true; else if (hero.hp > 0.8) m.heroRest = false; if (m.heroRest && hero.job !== "move" && dist(hero, home) > 8) cmd.move(hero.id, home.x, home.y); }
  else if (heroWish) {
    if (m.pick === undefined || m.fell !== m.heroT) { m.pick = Math.floor(cmd.random() * 4); m.fell = m.heroT; }     // jede Partie, und nach jedem Tod, eine neue Wahl
    const id = "hero_" + me.faction + HEROES[m.pick]; if (cmd.can(id) && ok(cmd.cost(id), true) && cmd.train(id)) { take(cmd.cost(id)); m.heroT = now; cmd.log("Held", id); } }

  // ---- Heer ----
  // Überfall: eine Reiterschar sucht entlegene Lager und Felder heim, während das Heer sammelt
  if (m.raid) { const g = mil.filter(u => m.raid.ids.includes(u.id)), near = g.length ? foes.filter(e => e.military && dist(e, g[0]) < 8).length : 0; if (g.length < 2 || now > m.raid.end || near > g.length || threat.length > 3) { if (g.length) cmd.move(ids(g), rally.x, rally.y); m.raid = null; m.raidAt = now + 90; } else if (m.n % 3 === 0) { const t = foes.filter(e => e.type === "villager" && dist(e, g[0]) < 9)[0], idle = g.filter(u => !u.fighting); if (t) cmd.attack(ids(g.filter(u => u.target !== t.id)), t.id); else if (idle.length) cmd.attackMove(ids(idle), m.raid.x, m.raid.y); } }
  else if (L.micro && me.age >= 2 && now > me.peace && now > (m.raidAt || L.firstAttack - 60) && !threat.length && m.state === "build") { const fit = mil.filter(u => u.hp > 0.6 && !u.fighting && dist(u, rally) < 14), cav = fit.filter(u => RIDER[u.type] || u.type === "shinobi"), foot = fit.filter(u => ["berserker", "archer", "axethrower", "swordsman", "eagle", "jaguar"].includes(u.type)).sort((a, b) => (b.type === "eagle") - (a.type === "eagle"));
    const band = cav.length >= 3 ? cav.slice(0, 7) : mil.length >= 9 && foot.length >= 5 ? cav.concat(foot).slice(0, 6) : [];   // ohne Reiterei zieht eine kleine Schar zu Fuß los
    if (band.length) { const soft = known.filter(e => ["lumbercamp", "mine", "quarry", "mill", "farmstead", "farm", "chinampa", "fishery", "forester", "bakery", "smelter"].includes(e.type) && !forts.some(f => f.type !== "towncenter" && dist(f, e) < 9)), t = nearest(soft.filter(e => !e.id || cmd.reach(home.x + 4, home.y + 4, e.id) || cmd.reach(rally.x, rally.y, e.id)), home); if (t) { m.raid = { ids: ids(band), x: t.x, y: t.y, end: now + (cav.length >= 3 ? 75 : 110) }; cmd.move(m.raid.ids, t.x, t.y); cmd.log("Überfall", t.type, Math.round(t.x), Math.round(t.y), band.length); } } }
  // Schuss und weg: Reiterschützen (gallop) traben vor Nahkämpfern davon, schießen dabei weiter und kehren um, sobald Luft ist
  const run = []; if (L.micro) { m.kite = m.kite || {}; const near = foes.filter(e => e.military && !e.building && !["archer", "axethrower", "atlatl", "yabusame", "horsearcher", "cavalry", "keshig", ...SIEGE].includes(e.type));
    for (const u of mil) if (u.type === "horsearcher" && !(m.raid && m.raid.ids.includes(u.id))) { const e = near.length && nearest(near, u), d = e ? dist(e, u) : 99, on = m.kite[u.id] > now;
      if (d < 2.6 && u.hp > 0.1) { const a = Math.atan2(u.y - e.y, u.x - e.x) + (u.id % 2 ? 0.5 : -0.5), x = Math.max(3, Math.min(me.W - 4, u.x + Math.cos(a) * 5)), y = Math.max(3, Math.min(me.H - 4, u.y + Math.sin(a) * 5)); if (!["water", "mountain", null].includes(cmd.terrain(x, y))) { cmd.move([u.id], x, y); m.kite[u.id] = now + 3; m.kites = (m.kites || 0) + 1; run.push(u.id); } }
      else if (on && d < 4) run.push(u.id); else if (m.kite[u.id]) { delete m.kite[u.id]; if (e && d < 12) cmd.attackMove([u.id], e.x, e.y); } } }
  // Feste Wache an der Hintertür: ein paar Speere bleiben dort, auch wenn das Heer auszieht
  const door = holes.find(b => !front0 || dist(b, m.rally || home) > 11); if (!door || mil.length < 12 || threat.length > 2) m.watch = null;
  else if (m.n % 5 === 2 || !m.watch) { const l = dist(door, home) || 1, p = { x: door.x + (home.x - door.x) / l * 3, y: door.y + (home.y - door.y) / l * 3 }, want = mil.length > 30 ? 7 : 4, old = m.watch ? mil.filter(u => m.watch.ids.includes(u.id)) : [];
    const add = mil.filter(u => !old.includes(u) && !u.hero && !u.fighting && u.hp > 0.5 && !SIEGE.includes(u.type) && dist(u, home) < 32 && u.job !== "shelter" && u.job !== "inside").sort((a, b) => (dist(a, p) - (a.type === "spearman" ? 12 : 0)) - (dist(b, p) - (b.type === "spearman" ? 12 : 0))).slice(0, Math.max(0, want - old.length)), team = old.concat(add);
    if (team.length) { if (!m.watch) cmd.log("Wache an der Hintertür", team.length, Math.round(p.x), Math.round(p.y)); m.watch = { ids: ids(team) }; const go = team.filter(u => !u.fighting && u.job === "idle" && dist(u, p) > 5 || add.includes(u)); if (go.length) cmd.attackMove(ids(go), p.x, p.y); } }
  // Rom duldet keine fremde Brücke an seinem Ufer: erst die Bauleute verjagen, dann das Bauwerk einreißen
  const alien = me.faction === "roman" && L.micro ? me.enemies.filter(e => e.type === "bridge" && core.some(b => dist(b, e) < 20)) : [];
  if (m.wreckAt && !me.enemies.some(e => e.id === m.wreckAt)) { cmd.log("Fremde Brücke eingerissen"); m.wreckAt = 0; }
  if (!alien.length || threat.length > 4 || now < (m.wreckIn || 0)) m.wreck = null;
  else if (m.n % 3 === 0 || !m.wreck) { const free = mil.filter(u => !u.hero && u.hp > 0.4 && !["shelter", "inside"].includes(u.job) && dist(u, home) < 45 && !(m.state === "attack" && m.host && m.host.includes(u.id)) && !(m.watch && m.watch.ids.includes(u.id))), old = m.wreck ? free.filter(u => m.wreck.ids.includes(u.id)) : [];
    const b = alien.find(e => m.wreck && e.id === m.wreck.at && cmd.reach(home.x + 3, home.y + 3, e.id)) || nearest(alien.filter(e => cmd.reach(home.x + 3, home.y + 3, e.id)), home), at = b || nearest(alien, home), foe = nearest(foes.filter(e => dist(e, at) < 9), at), pack = foes.filter(e => e.military && dist(e, at) < 12).length;
    const team = old.concat(free.filter(u => !old.includes(u)).sort((a, c) => dist(a, at) - (SIEGE.includes(a.type) ? 15 : 0) - dist(c, at) + (SIEGE.includes(c.type) ? 15 : 0)).slice(0, Math.max(0, 8 - old.length)));
    if (team.length < 4 || pack > team.length * 1.4) { m.wreck = null; m.wreckIn = now + 25; } else { if (!m.wreck) cmd.log("Fremde Brücke am eigenen Ufer", Math.round(at.x), Math.round(at.y)); m.wreck = { ids: ids(team), at: b ? b.id : 0 }; if (b) m.wreckAt = b.id; const go = team.filter(u => !u.fighting);
      if (go.length) { if (foe) cmd.attackMove(ids(go), foe.x, foe.y); else if (b) cmd.attack(ids(go), b.id); else { const l = dist(at, home) || 1, k = Math.max(0, l - 6) / l; const late = go.filter(u => dist(u, at) > 12 && u.job === "idle"); if (late.length) cmd.attackMove(ids(late), home.x + (at.x - home.x) * k, home.y + (at.y - home.y) * k); } } } }
  const away = run.concat(m.watch ? m.watch.ids : [], m.wreck ? m.wreck.ids : [], m.raid ? m.raid.ids : [],hero && m.heroRest ? [hero.id] : [], m.rear ? m.rear.ids : []);
  // Nachhut: hält den Verfolger auf, bis die anderen fort sind, und löst sich dann selbst
  if (m.rear && now > m.rear.end) { cmd.move(m.rear.ids, rally.x, rally.y); m.rear = null; }
  const withdraw = (list, why) => { const pack = foes.filter(e => e.military && list.some(u => dist(u, e) < 12)), e = pack.length ? nearest(pack, list[0]) : null;
    const line = e && L.micro && list.length >= 6 ? list.filter(u => !SIEGE.includes(u.type) && !["archer", "axethrower", "atlatl", "yabusame", "horsearcher"].includes(u.type) && !u.hero && u.hp > 0.45).sort((a, b) => dist(a, e) - dist(b, e)).slice(0, Math.ceil(list.length * 0.3)) : [];
    if (line.length > 2) { m.rear = { ids: ids(line), end: now + 7 }; cmd.attackMove(m.rear.ids, e.x, e.y, drill("stand", e)); } else line.length = 0;
    const go = list.filter(u => !line.includes(u)); if (go.length) cmd.move(ids(go), rally.x, rally.y); cmd.log("Rückzug", list.length, why, "Nachhut", line.length); };
  if (m.recall) m.recall.ids = m.recall.ids.filter(i => mil.some(u => u.id === i));
  const flying = m.recall ? m.recall.ids : [];
  // Ins Feld zieht das Heer, das gemeinsam aufgebrochen ist. Wer später ausgebildet wird, sammelt sich daheim und rückt als Trupp nach.
  const troops = mil.filter(u => !away.includes(u.id)), army = m.state === "attack" && m.host ? troops.filter(u => m.host.includes(u.id)) : troops, pop = army.length, rest = troops.filter(u => !army.includes(u));
  // Rom geht unter Beschuss ins Schilddach, sonst in Manipeln; der Norden stürmt im Eberkopf und steht in der Schildreihe; Japan stößt als Pfeilspitze vor und umfasst im Halbmond
  const shot = p => foes.filter(e => (e.type === "archer" || e.type === "axethrower" || e.type === "atlatl" || e.type === "yabusame" || e.type === "horsearcher") && dist(e, p) < 14).length + known.filter(e => FORT[e.type] && dist(e, p) < 9).length * 3;
  const drill = (what, p) => me.age < 2 || !me.faction || !MARCH[me.faction] ? 0 : what === "march" ? MARCH[me.faction] : what === "stand" ? STAND[me.faction] : me.faction !== "japan" && shot(p) > (me.faction === "roman" ? 2 : 5) ? 5 : CHARGE[me.faction];
  const goAll = (list, p) => { const f = list.filter(u => !u.fighting); if (f.length) cmd.attackMove(ids(f), p.x, p.y, drill("charge", p)); };
  // Das eigene Dorf geht vor: reichen die Verteidiger nicht, eilt so viel vom Angriffsheer heim wie nötig (die Nächsten zuerst)
  if (threat.length) {
    const e = nearest(threat, home), guard = troops.filter(u => !flying.includes(u.id) && (dist(u, e) < 24 || rest.includes(u))), far = army.filter(u => !guard.includes(u) && !flying.includes(u.id)).sort((a, b) => dist(a, e) - dist(b, e));
    const lack = Math.ceil(threat.length * 1.5) + 1 - guard.length - militia.length - flying.length;
    // Ein kleiner Überfall hält keinen Feldzug auf: Wer dem Feind schon näher ist als dem eigenen Dorf, kehrt nur bei ernster Gefahr um
    const deep = m.state === "attack" && m.mark && far.length && dist(far[far.length >> 1], m.mark) < dist(far[far.length >> 1], home), grave = threat.length > 1 && (!deep || threat.length >= 6 && threat.length > guard.length * 1.5);
    if (lack > 0 && far.length && (grave || !deep && core.some(b => b.attacked))) { const go = far.slice(0, far.length - lack < 6 ? far.length : lack); m.recall = { ids: flying.concat(ids(go)), t: now }; if (go.length === far.length && m.state === "attack") { m.state = "build"; m.lastAttack = now - L.gap * 0.6; m.flank = null; } cmd.log("Rückruf", go.length, "gegen", threat.length); }
    const back = m.recall ? army.filter(u => m.recall.ids.includes(u.id)) : []; if (m.recall) m.recall.t = now;
    const run = back.filter(u => dist(u, e) > 16 && !u.attacked && !u.fighting && (u.job !== "move" || m.n % 8 === 0)); if (run.length) cmd.move(ids(run), e.x, e.y);
    if (m.n % 2 === 0) goAll(guard.concat(back.filter(u => dist(u, e) <= 16)), e);
    if (pop < threat.length && threat.length <= 4 && me.age === 1) cmd.attack(ids(vill.filter(v => dist(v, e) < 7).slice(0, 5)), e.id);
    if (m.state !== "attack") return;
  } else if (m.recall && now - m.recall.t > 8) m.recall = null;
  // Gewonnenes Gefecht: Wer den Gegner geschlagen hat, setzt nach, bevor der neue Truppen ausgebildet hat
  const clash = foes.filter(e => e.military && army.some(u => dist(u, e) < 13)); if (clash.length >= 4) { m.clash = { n: Math.max(clash.length, m.clash ? m.clash.n : 0), t: now, who: clash[0].owner }; }
  const won = L.micro && m.clash && !clash.length && now - m.clash.t > 1 && now - m.clash.t < 40 && pop >= 8 && !threat.length ? m.clash : null;
  const size = Math.round((me.age === 1 ? 7 : me.age === 2 ? 13 : 22) * L.wave * S.size) + Math.min(14, m.wave * 2), full = me.pop > me.popLimit - 8;
  const siege = army.filter(u => u.type === "ram" || u.type === "catapult").length;
  const free = (t, c) => !t.id || cmd.reach(c.x, c.y, t.id);
  const open = () => guesses(me).filter(p => !cmd.explored(p.x, p.y) && !(m.dead || []).some(q => q[0] === p.x && q[1] === p.y));
  const aim = () => { // nächstes bekanntes Gebäude des gewählten Rivalen; hinter Mauern nur, wenn etwas dabei ist, das sie bricht
    const kept = m.mark && known.find(e => e.id === m.mark.id); if (kept && now - m.mark.t < 150 && (siege || cmd.reach(m.mark.fx, m.mark.fy, kept.id))) return kept;   // einmal gewählt, bleibt das Ziel, bis es fällt
    const fix = e => { const c = army.length ? army[army.length >> 1] : home; if (e && e.id) m.mark = { id: e.id, x: e.x, y: e.y, fx: c.x, fy: c.y, t: now }; return e; };
    if (known.length) { if (!known.some(e => e.owner === m.foe)) m.foe = nearest(known, home).owner; const c = army.length ? army[army.length >> 1] : home, k = known.filter(e => e.owner === m.foe).sort((a, b) => dist(a, c) - dist(b, c));
      const o = k.slice(0, 12).find(e => free(e, c)); if (o) return fix(o); const stone = me.enemies.some(e => e.owner === m.foe && (e.type === "wall" || e.type === "gate")); if (!stone || siege) return fix(k[0]);
      m.walled = now + 240; return known.filter(e => e.owner !== m.foe).sort((a, b) => dist(a, c) - dist(b, c)).slice(0, 12).map(e => free(e, c) ? fix(e) : null).find(Boolean) || null; }
    // Suche ins Blaue: Wer nach angemessener Zeit nicht ankommt, steht vor Bergen oder Wasser und sucht anderswo weiter
    const c = army.length ? army[army.length >> 1] : home, h = m.hunt; if (h && now > h.end && !cmd.explored(h.x, h.y)) { m.dead = (m.dead || []).concat([[h.x, h.y]]); m.hunt = null; cmd.log("Kein Weg dorthin", Math.round(h.x), Math.round(h.y)); }
    const g = nearest(open(), home); if (g && (!m.hunt || m.hunt.x !== g.x || m.hunt.y !== g.y)) m.hunt = { x: g.x, y: g.y, end: now + 40 + dist(c, g) * 1.6 }; return g; };
  // Wen angreifen? Den, bei dem die eigene Kraft am weitesten reicht. Entfernung zählt mit.
  const weigh = () => { let best = null; for (const r of me.rivals) { const t = !r.defeated && site(r.id); if (!t) continue; let q = force(army) / (guard(r.id, t) + 2.5) / (1 + dist(t, home) / 250); if (!free(t, rally) && me.enemies.some(e => e.owner === r.id && e.type === "wall")) { m.walled = now + 240; if (siege < 2) { if (L.micro && !full && now < (m.noRam || 0)) continue; q *= 0.25; } } if (!best || q > best.q) best = { q, id: r.id, t }; } return best; };
  // Wer überfallen wurde oder klar schwächer ist, reißt die feindliche Brücke vor der eigenen Tür ein. Ein Stück genügt, dann klafft die Lücke
  if (m.state === "build" && L.micro && !threat.length && m.n % 4 === 1) {
    if (m.rend) { const b = me.enemies.find(e => e.id === m.rend.id), team = army.filter(u => m.rend.ids.includes(u.id)); if (!b || !team.length || danger(b) || now > m.rend.end) { cmd.log(b ? "Brücke stehen gelassen" : "Brücke eingerissen"); m.rend = null; m.rendAt = now + 120; if (team.length) cmd.move(ids(team), rally.x, rally.y); } else { const lazy = team.filter(u => u.job === "idle"); if (lazy.length) cmd.attack(ids(lazy), b.id); } }
    else if (now > (m.rendAt || 0) && pop >= 6 && me.enemies.some(e => e.type === "bridge")) { m.rendAt = now + 20; const w = weigh();
      if (now - (m.hitAt || -999) < 240 || w && w.q < 0.5) { const b = nearest(me.enemies.filter(e => e.type === "bridge" && dist(e, home) < 50 && !danger(e) && cmd.reach(rally.x, rally.y, e.id)), home);
        if (b) { const team = army.filter(u => !SIEGE.includes(u.type) && !u.fighting).sort((p, q) => dist(p, b) - dist(q, b)).slice(0, 8); if (team.length > 3 && cmd.attack(ids(team), b.id)) { m.rend = { id: b.id, ids: ids(team), end: now + 90 }; cmd.log("Reißt Brücke ein", Math.round(b.x), Math.round(b.y)); } } } } }
  if (m.state === "build") {
    const early = me.age === 1 && !full, ripe = !early && pop >= size && now > L.firstAttack && now > m.lastAttack + L.gap * S.gap;
    let go = pop && now > me.peace && (full || ripe), w = null;
    if (L.micro && pop && now > me.peace && m.n % 3 === 0) {   // nicht blindlings: Kräfte vergleichen. Zögern hat aber ein Ende, und eine gute Gelegenheit wird sofort genutzt.
      w = weigh(); const waited = now - Math.max(L.firstAttack, m.lastAttack + L.gap), need = Math.max(0.45, 1.15 - Math.max(0, waited) / 260);
      if (go && w && !full && w.q < need) go = false; if (go && full && w && siege < 2 && m.walled > now && w.q < 0.6 && now - m.lastAttack < 300) go = false;
      if (!go && won && w && !early && w.q > 0.75 && now > L.firstAttack * 0.8) { go = m.chase = true; m.clash = null; cmd.log("Setzt nach", w.id, "mit", pop); }
      if (!go && w && !early && pop >= 8 && w.q > 2 && now > L.firstAttack * 0.8 && now > m.lastAttack + 45) { go = true; cmd.log("Gelegenheit", w.id); } }
    else if (L.micro) go = false;
    if (go && L.micro && !full && (me.weather === "storm" || me.weather === "gale" && done("archery").length) && now - m.lastAttack < 420) go = false;   // bei Gewitter und Sturm wartet ein kluger Feldherr
    // Kein Weg hinüber und keine Mauer schuld daran: erst die Brücke, dann das Heer
    if (go && known.length && L.micro) { const t = w && w.t || nearest(known, home); if (t.id && !cmd.reach(rally.x, rally.y, t.id) && !me.enemies.some(e => BARRIER.includes(e.type))) go = false; }
    if (go && !known.length && now < L.firstAttack + 600 + me.W * 2) go = false;      // ohne Kunde vom Feind kein Feldzug; erst nach langer Zeit sucht das Heer selbst
    if (go) { m.state = "attack"; m.grit = cmd.random() < 0.35 ? 99 : 1.6 + cmd.random() * 0.9; m.host = ids(army);   // Mut dieser Welle: ein Drittel ficht den Angriff bis zum Ende aus
      m.relief = null; m.reg = { x: rally.x, y: rally.y, end: now + 50 }; m.regAt = 0; m.launched = pop; m.wave++; m.lastAttack = now; const wd = me.enemies.find(e => e.type === "wonder"); m.foe = wd ? wd.owner : w ? w.id : undefined; m.flank = null; m.odds = 0; m.plan = null; m.choose = L.micro && pop >= 9; cmd.log("Angriff", m.wave, "mit", pop);
      // Bereitstellung: das Heer sammelt sich erst außer Sicht des Ziels, dann geht es gemeinsam los
      m.mark = null; const t = aim(), chase = m.chase; m.chase = false; m.muster = null; if (chase) { m.reg = null; m.choose = false; if (t) goAll(army, t); } else if (t && dist(t, rally) > 34) { const l = dist(t, rally); let p = null, bq = -1e9; m.sides = m.sides || [];
      // Welche Seite? Feindliche Türme und die zuletzt genommene Richtung zählen dagegen, ein langer Umweg auch.
      const base = Math.atan2(rally.y - t.y, rally.x - t.x); for (const da of [0, 0.6, -0.6, 1.2, -1.2]) { const a = base + da, x = t.x + Math.cos(a) * 24, y = t.y + Math.sin(a) * 24; if (x < 5 || y < 5 || x > me.W - 6 || y > me.H - 6) continue; const g = cmd.terrain(x, y); if (!g || g === "water" || g === "mountain") continue;
        if (known.some(e => FORT[e.type] && dist(e, { x, y }) < 13)) continue; const w = cmd.route(rally.x, rally.y, x, y); if (!w.length || w.length * 2 > l * 1.7 + 14) continue;
        const forts = known.reduce((k, e) => k + (FORT[e.type] && w.some(q => dist(q, e) < 9) ? FORT[e.type] : 0), 0), q = -w.length * 0.05 - forts * 0.8 - m.sides.filter(o => Math.abs(Math.sin((o - a) / 2)) < 0.25).length * 1.6 + cmd.random() * 1.5; if (q > bq) { bq = q; p = { x, y, a }; } }
      if (p) { m.sides.push(p.a); if (m.sides.length > 3) m.sides.shift(); } if (p) { m.muster = { x: p.x, y: p.y, t: now, end: now + 90 + l * 2 }; cmd.log("Sammeln", Math.round(p.x), Math.round(p.y)); } } }
    else if (m.n % 5 === 0) { const far = army.filter(u => u.job === "idle" && !u.fighting && dist(u, rally) > 9); if (far.length) cmd.attackMove(ids(far), rally.x, rally.y); }
  }
  if (m.state === "attack") {
    // Nachschub: erst als Trupp sammeln, dann geschlossen zum Heer
    if (rest.length && !threat.length && pop) { const R = m.relief, mid = nearest(army, { x: army.reduce((a, u) => a + u.x, 0) / pop, y: army.reduce((a, u) => a + u.y, 0) / pop }), ready = rest.filter(u => dist(u, rally) < 12);
      if (R) { const g = rest.filter(u => R.includes(u.id)), here = g.filter(u => dist(u, mid) < 14); if (!g.length) m.relief = null; else if (here.length * 2 > g.length) { m.host = m.host.concat(ids(g)); m.launched += g.length; m.relief = null; cmd.log("Verstärkung", g.length); } else if (m.n % 5 === 0) { const f = g.filter(u => !u.fighting); if (f.length) cmd.attackMove(ids(f), mid.x, mid.y, 0); } }
      else if (ready.length >= Math.max(6, pop * 0.35)) { m.relief = ids(ready); cmd.log("Nachschub", ready.length); }
      if (m.n % 5 === 2) { const f = rest.filter(u => !(m.relief && m.relief.includes(u.id)) && u.job === "idle" && !u.fighting && dist(u, rally) > 9); if (f.length) cmd.attackMove(ids(f), rally.x, rally.y); } }
    if (won) { m.clash = null; const t = aim(), g = m.foe !== undefined && site(m.foe) ? guard(m.foe, site(m.foe)) : 0; if (t && force(army) > g * 0.7) { m.reg = m.muster = m.plan = null; m.regAt = now + 25; m.choose = false; goAll(army, t); cmd.log("Setzt nach", Math.round(t.x), Math.round(t.y)); } }
    const front = army.filter(u => dist(u, rally) > 14), around = foes.filter(e => e.military && front.some(u => dist(u, e) < 13)), near = around.length, mine = force(front), theirs = force(around) + known.reduce((a, e) => a + (FORT[e.type] && front.some(u => dist(u, e) < 7) ? FORT[e.type] : 0), 0);
    // geordneter Rückzug, bevor das Heer aufgerieben ist: sammeln, verstärken, wiederkommen
    m.odds = L.micro && !full && theirs > mine * (m.grit || 1.8) && near > 2 ? (m.odds || 0) + 1 : 0;
    if (!pop || m.odds > 1 || (L.micro && (m.grit || 0) < 9 && pop < m.launched * 0.4 && near > pop * 1.5)) { m.flank = m.muster = m.plan = null; m.state = "build"; m.lastAttack = now; m.odds = 0; if (pop) withdraw(army, "gegen " + near); return; }
    // Der Gegner ist gebrochen: in Trupps aufteilen und mehrere Höfe zugleich nehmen, statt mit dem ganzen Heer von Haus zu Haus zu ziehen
    if (L.micro && !threat.length && near < 3 && mine > 12 && !known.some(e => e.type === "castle" && dist(e, front[0] || home) < 16)) { const T = known.filter(e => e.type !== "castle"), foe = Math.max(0, ...Object.values(m.intel).map(i => i.p)), men = army.filter(u => !SIEGE.includes(u.type)), k = Math.min(4, T.length, Math.floor(men.length / 8));
      if (k > 1 && mine > foe * 3) { m.reg = m.muster = m.plan = null; if (m.n % 4 === 0) { const heart = T.filter(e => e.type === "towncenter"), c = nearest(men, rally), goals = heart.slice(0, 1); let left = men.slice();
          while (goals.length < k) { const o = T.filter(e => !goals.includes(e) && !goals.some(g => dist(g, e) < 10)).sort((a, b) => dist(a, c) - dist(b, c))[0]; if (!o) break; goals.push(o); }
          const share = Math.ceil(men.length / goals.length); goals.forEach((g, i) => { left.sort((a, b) => dist(a, g) - dist(b, g)); const team = left.splice(0, share).filter(u => !u.fighting); if (team.length) cmd.attackMove(ids(team), g.x, g.y); if (!i) goAll(army.filter(u => SIEGE.includes(u.type)), g); }); if (m.mop !== goals.length) { m.mop = goals.length; cmd.log("Aufräumen", goals.length, "Trupps"); } } return; } }
    // nichts mehr bekannt: ausschwärmen und die Karte absuchen. Steht vor dem Zusammenbleiben, sonst ruft das Aufschließen die Sucher gleich wieder zurück
    if (!known.length && !open().length) { m.reg = m.muster = null; for (const u of army) if (u.job === "idle" && !u.fighting) { let p = null; for (let i = 0; i < 20; i++) { p = { x: 3 + cmd.random() * (me.W - 6), y: 3 + cmd.random() * (me.H - 6) }; if (!cmd.visible(p.x, p.y) && cmd.linked(p.x, p.y)) break; p = null; } if (p) cmd.attackMove(u.id, p.x, p.y); } return; }
    // Zusammenbleiben: zieht sich der Zug auseinander, wartet die Spitze, bis alle aufgeschlossen haben. Ohne Not kämpft niemand allein.
    const line = army.filter(u => !SIEGE.includes(u.type)), nl = line.length;   // Belagerungsgerät ist viel langsamer und schließt erst am Sammelplatz auf
    if (nl > 3 && !threat.length) { const xs = line.map(u => u.x).sort((a, b) => a - b), ys = line.map(u => u.y).sort((a, b) => a - b), c = nearest(line, { x: xs[nl >> 1], y: ys[nl >> 1] }), part = p => line.filter(u => dist(u, p) < 9).length / nl, hot = near > 2 || front.filter(u => u.attacked).length > pop * 0.25;
      if (!m.reg && now > (m.regAt || 0) && part(c) < 0.7 && !(hot && part(c) > 0.45)) { m.reg = { x: c.x, y: c.y, end: now + 40 }; cmd.log("Aufschließen", Math.round(part(c) * 100)); }
      if (m.reg) { if (part(m.reg) >= 0.85 || now > m.reg.end || hot && part(m.reg) > 0.6) { m.reg = null; m.regAt = now + 20; } else { if (m.n % 3 === 0) { const g = line.filter(u => !u.fighting && dist(u, m.reg) > 6); if (g.length) cmd.attackMove(ids(g), m.reg.x, m.reg.y, near > 2 ? drill("stand", m.reg) : 0); } return; } } }
    if (m.muster) { const M = m.muster, slow = threat.length ? [] : army.filter(u => dist(u, M) > 7), hit = near > 2 && front.filter(u => u.attacked).length > pop * 0.2;
      if (hit || now > M.end || slow.length < pop * 0.15) { m.muster = null; const w = L.micro && m.foe !== undefined && site(m.foe); if (w && !full && !hit && mine < guard(m.foe, w) * 0.65) { m.state = "build"; m.lastAttack = now; withdraw(army, "vor " + Math.round(guard(m.foe, w))); return; } cmd.log("Sturm", pop); }
      else { if (m.n % 4 === 0) { const g = slow.filter(u => u.job === "idle" && !u.fighting); if (g.length) cmd.attackMove(ids(g), M.x, M.y, drill("march", M)); } return; } }
    // Schlachtplan: nach dem Sammeln entscheidet sich jedes Volk nach seiner Art für Sturm, Zange, Lockvogel oder Belagerung
    const gear = army.filter(u => SIEGE.includes(u.type)), mid = nl ? nearest(line, { x: line.reduce((a, u) => a + u.x, 0) / nl, y: line.reduce((a, u) => a + u.y, 0) / nl }) : army[0];
    if (m.choose && !m.muster && !threat.length) { const t = aim(), d = t ? dist(mid, t) : 0; if (t && d < 40) { m.choose = false;
      const dx = (t.x - mid.x) / (d || 1), dy = (t.y - mid.y) / (d || 1), clip = v => Math.max(4, Math.min(me.W - 5, v)), P = S.plans, w = { storm: P.storm, pincer: nl >= 11 && d > 14 ? P.pincer : 0, decoy: nl >= 9 && d > 14 && foes.length + (m.intel[m.foe] ? m.intel[m.foe].p : 0) > 3 ? P.decoy : 0, siege: gear.length && nl >= 6 ? P.siege : 0 };
      let z = cmd.random() * (w.storm + w.pincer + w.decoy + w.siege), k = "storm"; for (const n in w) { z -= w[n]; if (z <= 0) { k = n; break; } }
      const C = { x: mid.x, y: mid.y }; if (k !== "storm") m.plan = { k, x: C.x, y: C.y, t: now };
      if (k === "pincer") { const fast = line.filter(u => !u.hero).sort((a, b) => (RIDER[b.type] || 0) - (RIDER[a.type] || 0)), two = nl >= 20, q = Math.floor(nl * (two ? 0.25 : 0.34)); m.plan.wings = (two ? [1, -1] : [m.wave % 2 ? 1 : -1]).map((side, i) => ({ ids: ids(fast.slice(i * q, i * q + q)), x: clip(t.x - dx * 3 - dy * 15 * side), y: clip(t.y - dy * 3 + dx * 15 * side) })); m.plan.end = now + 50;
        for (const g of m.plan.wings) cmd.move(g.ids, g.x, g.y, MARCH[me.faction] || 1); cmd.log("Zange", m.plan.wings.length, "Flügel", q); }
      if (k === "decoy") { const bait = line.filter(u => u.hp > 0.7 && !u.hero).sort((a, b) => (RIDER[b.type] || 0) - (RIDER[a.type] || 0) || (b.type === "shinobi") - (a.type === "shinobi")).slice(0, 3); m.plan.bait = ids(bait); m.plan.out = true; m.plan.end = now + 24; cmd.attackMove(m.plan.bait, t.x, t.y); cmd.log("Lockvogel", bait.length); }
      if (k === "siege") { m.plan.end = now + 170; cmd.log("Belagerung", gear.length, "Geschütze"); } } }
    if (m.plan && threat.length) m.plan = null;
    if (m.plan) { const Q = m.plan, t = aim(), hold = l => { const g = l.filter(u => !u.fighting && dist(u, Q) > 3.5); if (m.n % 4 === 0 && g.length) cmd.attackMove(ids(l.filter(u => !u.fighting)), Q.x, Q.y, drill("stand", Q)); }, hitBy = near > 2 && line.filter(u => u.attacked).length > nl * 0.2;
      if (!t) m.plan = null;
      else if (Q.k === "pincer") { const wing = Q.wings.flatMap(g => g.ids), there = Q.wings.every(g => { const l = army.filter(u => g.ids.includes(u.id)); return !l.length || l.filter(u => dist(u, g) < 7).length * 2 > l.length; });
        if (there || hitBy || now > Q.end || army.some(u => wing.includes(u.id) && u.attacked)) { m.plan = null; goAll(line, t); cmd.log("Zange schließt"); } else { hold(line.filter(u => !wing.includes(u.id))); return; } }
      else if (Q.k === "decoy") { const b = army.filter(u => Q.bait.includes(u.id)), main = line.filter(u => !Q.bait.includes(u.id)), chase = foes.filter(e => e.military && dist(e, Q) < 11).length;
        if (Q.out && (!b.length || b.some(u => u.attacked) || foes.filter(e => e.military && b.some(u => dist(u, e) < 8)).length > 2 || now > Q.end)) { Q.out = false; Q.end = now + 20; if (b.length) cmd.move(ids(b), Q.x, Q.y); }
        if (!Q.out && (chase > 2 && b.every(u => dist(u, Q) < 9) || now > Q.end) || hitBy && !Q.out) { m.plan = null; goAll(line, chase ? nearest(foes.filter(e => e.military), Q) : t); cmd.log("Falle zu", chase); } else { hold(main); return; } }
      else if (Q.k === "siege") { const G = gear.length ? nearest(gear, t) : null, goal = G && nearest(me.enemies.filter(e => e.building && e.owner === m.foe && (FORT[e.type] || BARRIER.includes(e.type)) && dist(e, t) < 20), G);
        if (!G || now > Q.end || !goal && !known.some(e => e.owner === m.foe && dist(e, G) < 14)) { m.plan = null; cmd.log("Sturm nach Belagerung", pop); }
        else { const at = goal || t; if (m.n % 4 === 0) { const g = gear.filter(u => !u.fighting); if (goal && g.length) cmd.attack(ids(g), goal.id); else if (g.length) cmd.attackMove(ids(g), at.x, at.y); }
          // Die Truppe steht als Schirm vor den Geschützen und weicht erst, wenn der Feind ausfällt
          const l = dist(G, at) || 1, k = Math.min(3, l * 0.4); Q.x = G.x + (at.x - G.x) / l * k; Q.y = G.y + (at.y - G.y) / l * k; const sally = foes.filter(e => e.military && dist(e, G) < 8);
          if (sally.length > 1) { if (m.n % 2 === 0) goAll(line, nearest(sally, G)); } else hold(line);
          if (!Q.tower && me.faction === "roman" && cmd.can("tower") && res.stone > 150) { const dig = army.filter(u => u.type === "legionary" && !u.fighting).slice(0, 4), p = dig.length > 2 && cmd.placeNear("tower", G.x - (at.x - G.x) / l * 3, G.y - (at.y - G.y) / l * 3, 0, 6, 1); if (p && cmd.build("tower", p.x, p.y, ids(dig))) { take(cmd.cost("tower")); Q.tower = true; cmd.log("Belagerungsturm"); } }
          return; } } }
    const flank = [].concat(m.recall ? m.recall.ids : []), homeGuard = threat.length ? nearest(threat, home) : null; if (homeGuard) for (const u of army) if (dist(u, homeGuard) < 24) flank.push(u.id);
    if (m.n % 3 === 0) { const t = aim(); if (t) { const main = army.filter(u => !flank.includes(u.id)), lead = main.filter(u => u.type !== "ram" && u.type !== "catapult"), sl = main.filter(u => u.type === "ram" || u.type === "catapult");
      const go = main;
      // Belagerung hält Anschluss: Spitze wartet, wenn sie zu weit voraus ist
      const s0 = sl.length ? nearest(sl, t) : null, l0 = lead.length ? nearest(lead, t) : null;
      if (s0 && l0 && dist(l0, t) > 13 && dist(l0, t) < dist(s0, t) - 11 && !near) { cmd.attackMove(ids(lead.filter(u => !u.fighting && dist(u, t) < dist(s0, t) - 8)), s0.x, s0.y); goAll(sl, t); }
      else { const idle = go.filter(u => u.job === "idle" || (m.n % 12 === 0 && !u.fighting)); const f = idle.filter(u => !u.fighting), foot = f.filter(u => u.type !== "ram" && u.type !== "catapult"), gear = f.filter(u => !foot.includes(u)), close = foot.length && dist(foot[0], t) < 22;
        const ride = close ? foot.filter(u => RIDER[u.type]) : []; if (ride.length > 2) { cmd.attackMove(ids(ride), t.x, t.y, me.faction === "japan" || me.faction === "mongol" ? 6 : me.age > 1 ? 3 : 0); foot.splice(0, foot.length, ...foot.filter(u => !ride.includes(u))); }   // Reiter preschen in eigenem Tempo vor
        if (foot.length) cmd.attackMove(ids(foot), t.x, t.y, close ? drill("charge", t) : drill("march", t)); if (gear.length) cmd.attackMove(ids(gear), t.x, t.y); } }
      else if (known.length && (!near || !army.some(u => u.fighting)) && L.micro) { m.state = "build"; m.lastAttack = now; m.noRam = now + 240; m.flank = null; if (front.length) cmd.move(ids(front), rally.x, rally.y); cmd.log("Rückzug", pop, "vor Mauern"); } }   // Mauern ohne Belagerungsgerät: umkehren und Rammen holen
  }
});
