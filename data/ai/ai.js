// IMPERIA – Computergegner. Wird je KI-Spieler einmal pro Spielsekunde aufgerufen.
// me  = eigene Lage und alles, was dieser Spieler SIEHT (kein Blick durch den Nebel).
// cmd = Befehle, dieselben wie für Menschen. me.mem = Gedächtnis (wird mit dem Spielstand gespeichert).
const LEVEL = [
  { vill: 0.40, every: 4, wave: 0.4, firstAttack: 960, gap: 320, techs: false, trainers: 1, micro: false },   // 0 sehr leicht
  { vill: 0.55, every: 3, wave: 0.6, firstAttack: 600, gap: 200, techs: false, trainers: 1, micro: false },   // 1 leicht
  { vill: 0.85, every: 1, wave: 0.9, firstAttack: 420, gap: 110, techs: true, trainers: 2, micro: true },     // 2 mittel
  { vill: 1.0, every: 1, wave: 1.0, firstAttack: 330, gap: 70, techs: true, trainers: 3, micro: true },       // 3 schwer
  { vill: 1.1, every: 1, wave: 1.0, firstAttack: 300, gap: 50, techs: true, trainers: 4, micro: true },       // 4 legendär (einziger Vorteil: +25 % Sammeln, siehe World::init)
];
// Vorlieben je Volk: Gewichte der Truppen und wie früh angegriffen wird
const STYLE = {
  roman: { spearman: 1, swordsman: 1, legionary: 3.2, archer: 1.6, cavalry: 0.8, towers: 3, rush: 0 },
  viking: { spearman: 0.8, swordsman: 0.6, berserker: 2.8, archer: 1.9, cavalry: 0.9, towers: 1, rush: 1 },
  japan: { spearman: 1, swordsman: 0.8, samurai: 2.6, archer: 2.0, cavalry: 0.8, towers: 1, rush: 0 },
};
const TECHS = ["loom", "doubleaxe", "plow", "blades1", "goldmining", "armor1", "wheelbarrow", "plunder", "spearman2", "coinage", "bowsaw", "croprotation", "arrows1", "legionary2", "berserker2", "samurai2", "testudo", "bushido", "swordsman2", "archer2", "conscription", "cavalry2", "medicine", "blades2", "armor2", "arrows2", "leather1", "horseshoe", "masonry", "ballistics", "ram2", "stonemining"];
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const nearest = (list, p) => { let b = null, bd = 1e9; for (const e of list) { const d = dist(e, p); if (d < bd) { bd = d; b = e; } } return b; };
const ids = l => l.map(u => u.id);

function guesses(me) {               // Startplätze liegen gleichmäßig auf einem Ring – das weiß auch jeder Mensch
  const c = { x: me.W / 2, y: me.H / 2 }, dx = me.start.x - c.x, dy = me.start.y - c.y, r = [];
  const box = Math.max(Math.abs(dx), Math.abs(dy)), len = Math.hypot(dx, dy), stretch = Math.min(1.18, len / box);
  for (let i = 1; i < me.players; i++) {
    const a = Math.atan2(dy, dx) + 2 * Math.PI * i / me.players, k = Math.min(1.18, 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))));
    r.push({ x: Math.max(3, Math.min(me.W - 4, c.x + Math.cos(a) * len / stretch * k)), y: Math.max(3, Math.min(me.H - 4, c.y + Math.sin(a) * len / stretch * k)) });
  }
  return r;
}

ai((me, cmd) => {
  const L = LEVEL[me.difficulty] || LEVEL[2], S = STYLE[me.faction] || STYLE.roman, m = me.mem, now = me.time;
  m.n = (m.n || 0) + 1; if (m.n % L.every) return;
  const res = me.res, vill = me.units.filter(u => u.type === "villager"), mil = me.units.filter(u => u.military);
  const B = t => me.buildings.filter(b => b.type === t), done = t => B(t).filter(b => b.done), tcs = done("towncenter"), home = tcs[0] || me.buildings.find(b => b.done) || me.start;
  if (!m.seen) { m.seen = {}; m.wave = 0; m.state = "build"; m.lastAttack = 0; m.bad = {}; }

  // ---- Lage ----
  const foes = me.enemies.filter(e => e.visible && !e.building), core = me.buildings.filter(b => b.type !== "wall" && b.type !== "gate");
  if (m.n % 5 === 0) { for (const k in m.seen) m.seen[k] *= 0.97; for (const e of foes) if (e.military) m.seen[e.type] = Math.min(12, (m.seen[e.type] || 0) + 0.2); }
  const threat = foes.filter(e => e.military && core.some(b => dist(b, e) < 11));
  const raiders = threat.filter(e => e.type !== "ram" || true);

  // ---- Reserven: für Aufstieg sparen ----
  const target = Math.round([0, 19, 34, 46][me.age] * L.vill), ageTech = me.age === 1 ? "age2" : me.age === 2 ? "age3" : null, ageCost = ageTech ? cmd.cost(ageTech) : null;
  const upWish = ageTech && !me.techs[ageTech] && vill.length >= Math.round([0, 15, 27][me.age] * L.vill) && !(threat.length > 3 && threat.length > mil.length);
  let keep = { food: 0, wood: 0, gold: 0, stone: 0 };
  if (upWish) { if (cmd.can(ageTech)) { if (cmd.research(ageTech)) cmd.log("Aufstieg", ageTech); else keep = { ...ageCost }; } }
  // Forschung: die nächste wichtige Technologie auswählen und dafür ansparen, sonst frisst die Ausbildung alles auf
  const ECO = ["loom", "doubleaxe", "plow", "goldmining", "wheelbarrow", "bowsaw", "croprotation", "coinage"];
  let goal = null; if (L.techs && !upWish && !threat.length && now > (m.techAt || 0)) { goal = TECHS.find(t => !me.techs[t] && (ECO.includes(t) ? vill.length > 12 : mil.length > 7) && cmd.can(t)); if (goal) { const c = cmd.cost(goal); for (const r in c) keep[r] += c[r]; } }
  const spend = { ...res };
  const ok = (c, hard) => { for (const r in c) if (c[r] && spend[r] - (hard ? 0 : keep[r]) < c[r]) return false; return true; };
  const take = c => { for (const r in c) spend[r] -= c[r]; };

  // ---- Bauen ----
  const busy = new Set(), workers = (p, n) => { const f = vill.filter(v => !busy.has(v.id) && v.job !== "build").sort((a, b) => (dist(a, p) + (a.job === "idle" ? -6 : 0) + (a.carry > 5 ? 3 : 0)) - (dist(b, p) + (b.job === "idle" ? -6 : 0) + (b.carry > 5 ? 3 : 0))).slice(0, n); f.forEach(v => busy.add(v.id)); return f; };
  const sites = me.buildings.filter(b => !b.done);
  for (const s of sites) { const on = vill.filter(v => v.job === "build" && v.target === s.id).length, want = s.type === "towncenter" ? 5 : s.w >= 3 && s.type !== "farm" ? 3 : 1; if (on < want && !threat.some(e => dist(e, s) < 7)) { const w = workers(s, want - on); if (w.length) cmd.work(ids(w), s.id); } }
  const put = (type, at, r0, r1, gap, n, hard) => {
    if (!cmd.can(type)) return false; const c = cmd.cost(type); if (!ok(c, hard)) return false;
    if ((m.bad[type] || 0) > now) return false;
    const p = cmd.placeNear(type, at.x, at.y, r0, r1, gap); if (!p) { m.bad[type] = now + 12; return false; }
    const w = workers(p, n); if (!w.length) return false; if (cmd.build(type, p.x, p.y, ids(w))) { take(c); return true; } return false; };
  const queued = me.buildings.reduce((n, b) => n + b.items.length, 0), prod = done("barracks").length + done("archery").length + done("stable").length + done("siegeworks").length;
  const pendingHouses = sites.filter(s => s.type === "house").length;
  if (me.popCap < me.popLimit && me.popCap + pendingHouses * 10 - me.pop < 3 + prod * 2 + Math.min(queued, 4) && pendingHouses < (me.age > 1 ? 2 : 1)) put("house", home, 5, 18, 1, me.age > 1 ? 2 : 1, true);
  if (!tcs.length && !B("towncenter").length) put("towncenter", home, 0, 20, 1, 6, true);

  // Lager an die Vorkommen
  const camp = (type, kind, first) => {
    if (sites.some(s => s.type === type)) return; const own = B(type), drops = own.concat(tcs), from = own.length ? own[own.length - 1] : home;
    let n = cmd.findNode(kind, from.x, from.y, 45); if (!n) n = cmd.findNode(kind, home.x, home.y, 60); if (!n) return; const d = nearest(drops, n);
    if (!d || dist(d, n) > (own.length ? 8 : first)) put(type, n, 0, 6, 0, 2, true); };
  if (m.n % 3 === 0) {
    if (vill.length >= 7 || B("lumbercamp").length) camp("lumbercamp", "wood", 4.5);
    if (vill.length >= 10 * L.vill) { const b = cmd.findNode("food", home.x, home.y, 22); if (b && !B("mill").length) put("mill", b, 0, 6, 0, 2, true); else if (!B("mill").length) put("mill", home, 5, 12, 1, 2, true); }
    if (vill.length >= 12 * L.vill) { camp("mine", "gold", 5); if (me.age > 1) { const s = cmd.findNode("stone", home.x, home.y, 40); if (s && !sites.length && !B("mine").some(b => dist(b, s) < 8) && !tcs.some(b => dist(b, s) < 8)) put("mine", s, 0, 6, 0, 2); } }
  }
  const toward = { x: home.x + (me.W / 2 - home.x) * 0.25, y: home.y + (me.H / 2 - home.y) * 0.25 };
  const military = (type, n) => { if (B(type).length < n && !sites.some(s => s.type === type)) return put(type, toward, 0, 18, 1, 3); };
  if (vill.length >= 13 * L.vill) military("barracks", 1);
  if (me.age >= 2) {
    if (done("barracks").length) { if (S.archer >= 1.5) { military("archery", 1); military("smithy", 1); military("stable", 1); } else { military("smithy", 1); military("stable", 1); military("archery", 1); } }
    if (done("archery").length + done("stable").length) military("siegeworks", 1);
    if (res.wood > 450 && L.trainers > 1) { military("barracks", L.trainers); if (S.archer > 2) military("archery", 2); }
    if (vill.length > 24 * L.vill && res.wood > 260) military("market", 1);
    if (me.age === 3 && L.trainers > 1) { if (mil.length > 8) military("temple", 1); if (res.stone > 420) military("castle", S.towers > 1 ? 2 : 1); }
    if (done("market").length && m.n % 4 === 0) {        // Überschuss verkaufen, Mangel decken
      for (const r of ["wood", "food", "stone"]) if (res[r] > (r === "stone" && !B("castle").length ? 900 : 700) + (keep[r] || 0) && me.prices[r].sell > 35) { cmd.trade("sell", r); break; }
      if (res.gold > 700 + keep.gold) { const r = ["food", "wood"].sort((a, b) => res[a] - res[b])[0]; if (res[r] < 200 && me.prices[r].buy < 200) cmd.trade("buy", r); } }
    if (me.age === 3 && res.wood > 600) military("siegeworks", 2);
    if (res.stone >= 150 && B("tower").length < S.towers && vill.length > 20 * L.vill && !upWish) { const spots = B("lumbercamp").concat(B("mine")); const p = spots[B("tower").length % Math.max(1, spots.length)] || home; put("tower", p, 1.5, 6, 0, 2); }
    if (tcs.length === 1 && B("towncenter").length === 1 && res.wood > 700 && res.stone > 250 && me.age === 3) { const g = cmd.findNode("gold", home.x, home.y, 60) || home; put("towncenter", g, 3, 10, 1, 5); }
  }
  // Reparieren, wenn Ruhe ist
  if (!threat.length && m.n % 6 === 0) { const b = me.buildings.find(x => x.done && x.hp < 0.75 && x.type !== "wall" && x.type !== "farm"); if (b && !vill.some(v => v.job === "build" && v.target === b.id) && res.wood > 60) cmd.work(ids(workers(b, 2)), b.id); }

  // ---- Dorfbewohner ----
  for (const t of tcs) if (vill.length + t.items.filter(i => i === "villager").length < target && t.items.length < (vill.length > 12 ? 2 : 1) && spend.food >= 50 && !(keep.food && vill.length > 24)) { if (cmd.train("villager", [t.id])) spend.food -= 50; }
  // Bedarf -> Verteilung
  const W = me.age === 1 ? { food: 0.52, wood: 0.4, gold: vill.length > 9 ? 0.16 : 0, stone: 0 } : me.age === 2 ? { food: 0.42, wood: 0.27, gold: 0.29, stone: 0.05 } : { food: 0.4, wood: 0.22, gold: 0.34, stone: B("castle").length ? 0.05 : 0.1 };
  if (upWish) { if (res.food < ageCost.food) W.food += 0.15; if (res.gold < ageCost.gold) W.gold += 0.15; }
  for (const r in W) W[r] *= Math.max(0.12, Math.min(1.35, 1.35 - (res[r] - (keep[r] || 0)) / (r === "stone" ? 450 : 520)));   // Überfluss bremst, Mangel zieht Arbeiter an
  if (m.none) for (const r in m.none) if (m.none[r] > now) W[r] = 0;
  const count = { food: 0, wood: 0, gold: 0, stone: 0 }; for (const v of vill) if (v.job === "gather" || v.job === "deposit") count[v.res || "food"]++;
  const sum = Object.values(W).reduce((a, b) => a + b, 0) || 1, lack = r => W[r] / sum * vill.length - count[r];
  const farms = done("farm"), freeFarms = farms.filter(f => f.free);
  const send = (v, r) => {
    if (r === "food") {
      const b = cmd.findNode("food", home.x, home.y, 20), h = cmd.findNode("hunt", home.x, home.y, 18); let n = b && h ? (b.dist < h.dist + 4 ? b : h) : b || h;
      if (n && dist(nearest(tcs.concat(done("mill")), n) || home, n) < 14) { cmd.gather(v.id, n.id); return true; }
      const f = nearest(freeFarms, v); if (f) { freeFarms.splice(freeFarms.indexOf(f), 1); cmd.gather(v.id, f.id); return true; }
      if (B("farm").length < 26 && ok(cmd.cost("farm"), true)) { const c = nearest(done("mill"), home), at = B("farm").length % 2 && c ? c : home; const p = cmd.placeNear("farm", at.x, at.y, 0, 13, 0) || cmd.placeNear("farm", home.x, home.y, 0, 20, 0); if (p && cmd.build("farm", p.x, p.y, [v.id])) { take(cmd.cost("farm")); busy.add(v.id); return true; } }
      return false;
    }
    const camps = done(r === "wood" ? "lumbercamp" : "mine"), at = nearest(camps, v) || home; let n = null;
    for (const c of camps.concat([home])) { const q = cmd.findNode(r, c.x, c.y, 14); if (q && (!n || q.dist < n.dist)) n = q; }
    n = n || cmd.findNode(r, at.x, at.y, 50); if (n) { cmd.gather(v.id, n.id); return true; }
    m.none = m.none || {}; m.none[r] = now + 45; return false; };
  const order = () => Object.keys(W).filter(r => W[r] > 0).sort((a, b) => lack(b) - lack(a));
  for (const v of vill) if (v.job === "idle" && !busy.has(v.id)) for (const r of order()) if (send(v, r)) { count[r]++; busy.add(v.id); break; }
  if (m.n % 4 === 0) { const o = order(), hi = o[0], lo = o[o.length - 1]; if (hi && lack(hi) > 1.4) { const from = Object.keys(count).sort((a, b) => lack(a) - lack(b))[0]; if (from !== hi && lack(from) < -0.6) { const v = vill.find(u => u.job === "gather" && u.res === from && u.carry < 3 && !busy.has(u.id)); if (v && send(v, hi)) busy.add(v.id); } } }
  // Angegriffene Dorfbewohner fliehen zum Dorfzentrum
  if (L.micro) for (const v of vill) if (v.attacked && v.job !== "move" && tcs.length && dist(v, home) > 6 && foes.some(e => e.military && dist(e, v) < 4)) cmd.move(v.id, home.x + 3, home.y + 3);

  // ---- Forschung ----
  if (goal) { const c = cmd.cost(goal); let have = true; for (const r in c) if (spend[r] < c[r]) have = false; if (have && cmd.research(goal)) { for (const r in c) keep[r] -= c[r]; take(c); m.techAt = now + (me.age === 1 ? 30 : 14); } }

  // ---- Truppen: Zusammensetzung nach Vorliebe und Gegner ----
  const n = {}; for (const u of mil) n[u.type] = (n[u.type] || 0) + 1; for (const b of me.buildings) for (const i of b.items) n[i] = (n[i] || 0) + 1;
  const see = t => m.seen[t] || 0, inf = see("spearman") + see("swordsman") + see("legionary") + see("berserker") + see("samurai");
  const want = {}; for (const t of ["spearman", "swordsman", "archer", "cavalry", me.unique]) want[t] = S[t] || 1;
  want.spearman += see("cavalry") * 0.9; want.archer += inf * 0.16; want.cavalry += see("archer") * 0.35 + (see("catapult") + see("ram")) * 0.6; want.swordsman += see("spearman") * 0.2; want[me.unique] += see("swordsman") * 0.15;
  if (me.age >= 2) want.spearman *= 0.7;
  const totalMil = mil.length, milCap = me.popLimit - target, pressing = threat.length > mil.length;
  const armyWish = me.age === 1 ? 4 : 999;
  if (totalMil < Math.min(armyWish, milCap) || pressing) {
    if (me.age >= 2 && done("siegeworks").length && totalMil > 7) { if ((n.ram || 0) < (me.age === 2 ? 2 : 3) && ok(cmd.cost("ram"))) { if (cmd.train("ram")) take(cmd.cost("ram")); } if (me.age === 3 && (n.catapult || 0) < 3 && ok(cmd.cost("catapult"))) { if (cmd.train("catapult")) take(cmd.cost("catapult")); } }
    const types = Object.keys(want).filter(t => cmd.can(t)).sort((a, b) => (n[a] || 0) / want[a] - (n[b] || 0) / want[b]); let free = me.buildings.reduce((k, b) => k + (b.done && b.items.length < 2 && ["barracks", "archery", "stable"].includes(b.type) ? 1 : 0), 0);
    for (let i = 0; i < 4 && free > 0; i++) for (const t of types) { const c = cmd.cost(t); if (!ok(c, pressing)) continue; const at = { spearman: "barracks", swordsman: "barracks", archer: "archery", cavalry: "stable" }[t] || "barracks", b = done(at).filter(x => x.items.length < 2)[0]; if (!b) continue; if (cmd.train(t, [b.id])) { b.items.push(t); take(c); n[t] = (n[t] || 0) + 1; free--; break; } }
  }
  if (m.n % 15 === 1) { const r = { x: home.x + (me.W / 2 - home.x) * 0.32, y: home.y + (me.H / 2 - home.y) * 0.32 }, p = cmd.placeNear("house", r.x, r.y, 0, 8, 1) || r; m.rally = { x: p.x + 1, y: p.y + 1 }; const pb = me.buildings.filter(b => b.done && ["barracks", "archery", "stable", "siegeworks"].includes(b.type)); if (pb.length) cmd.rally(ids(pb), m.rally.x, m.rally.y); }
  const rally = m.rally || toward;

  // ---- Kundschafter: sucht die Gegner ----
  const known = me.enemies.filter(e => e.building && e.type !== "wall" && e.type !== "gate" && !me.rivals.some(r => r.id === e.owner && r.defeated));
  if (!m.points) m.points = guesses(me).concat([{ x: me.W / 2, y: me.H / 2 }, { x: me.W * .2, y: me.H * .2 }, { x: me.W * .8, y: me.H * .2 }, { x: me.W * .8, y: me.H * .8 }, { x: me.W * .2, y: me.H * .8 }]);
  let scout = mil.find(u => u.id === m.scout); if (!scout && now < 240 && mil.length === 1) { scout = mil[0]; m.scout = scout.id; }
  if (scout && m.points.length && now < 260 && !threat.length) { const p = m.points[0]; if (cmd.explored(p.x, p.y) || dist(scout, p) < 4 || (m.scoutT || 0) > 90) { m.points.push(m.points.shift()); m.scoutT = 0; m.pt = (m.pt || 0) + 1; if (m.pt > 8) m.points = []; } else { m.scoutT = (m.scoutT || 0) + 1; if (scout.job === "idle" || m.scoutT === 1) cmd.move(scout.id, p.x, p.y); } } else if (scout) { m.scout = 0; cmd.move(scout.id, rally.x, rally.y); }

  // ---- Heer ----
  const army = mil.filter(u => u.id !== m.scout), pop = army.length;
  const goAll = (list, p) => { const f = list.filter(u => !u.fighting); if (f.length) cmd.attackMove(ids(f), p.x, p.y); };
  if (threat.length && !(m.state === "attack" && threat.length < 4)) {
    const e = nearest(threat, home), near = m.state === "attack" ? army.filter(u => dist(u, home) < 30) : army; if (m.n % 2 === 0) goAll(near, e); if (m.state === "attack" && threat.length > pop) { m.state = "build"; m.lastAttack = now; }
    if (pop < threat.length && threat.length <= 4 && me.age === 1) cmd.attack(ids(vill.filter(v => dist(v, e) < 7).slice(0, 5)), e.id);
    return;
  }
  const size = Math.round((me.age === 1 ? 7 : me.age === 2 ? 13 : 22) * L.wave) + Math.min(14, m.wave * 2), full = me.pop > me.popLimit - 8;
  const aim = () => { // bekanntes Gebäude des nächstgelegenen Rivalen, Militär zuerst wenn nah beieinander
    if (known.length) { let own = m.foe; if (!known.some(e => e.owner === own)) { own = nearest(known, home).owner; m.foe = own; } const k = known.filter(e => e.owner === own), c = army.length ? army[army.length >> 1] : home; return nearest(k, c); }
   
    return guesses(me).filter(p => !cmd.explored(p.x, p.y))[0] || null; };
  if (m.state === "build") {
    const early = me.age === 1 && !full;
    if (pop && now > me.peace && (full || (!early && pop >= size && now > L.firstAttack && now > m.lastAttack + L.gap * (S.rush ? 0.5 : 1)))) { m.state = "attack"; m.launched = pop; m.wave++; m.lastAttack = now; m.foe = undefined; cmd.log("Angriff", m.wave, "mit", pop); }
    else if (m.n % 5 === 0) { const far = army.filter(u => u.job === "idle" && !u.fighting && dist(u, rally) > 9); if (far.length) cmd.attackMove(ids(far), rally.x, rally.y); }
  }
  if (m.state === "attack") {
    const front = army.filter(u => dist(u, rally) > 14), near = foes.filter(e => e.military && front.some(u => dist(u, e) < 9)).length;
    if (!pop || (pop < m.launched * 0.35 && near > pop && L.micro)) { m.state = "build"; m.lastAttack = now; if (pop) cmd.move(ids(army), rally.x, rally.y); return; }
    // nichts mehr bekannt: ausschwärmen und die Karte absuchen
    if (!known.length && !guesses(me).some(p => !cmd.explored(p.x, p.y))) { for (const u of army) if (u.job === "idle" && !u.fighting) { let p = null; for (let i = 0; i < 8; i++) { p = { x: 3 + cmd.random() * (me.W - 6), y: 3 + cmd.random() * (me.H - 6) }; if (!cmd.visible(p.x, p.y)) break; } cmd.attackMove(u.id, p.x, p.y); } return; }
    if (m.n % 3 === 0) { const t = aim(); if (t) { const lead = army.filter(u => u.type !== "ram" && u.type !== "catapult"), sl = army.filter(u => u.type === "ram" || u.type === "catapult");
      const fresh = army.filter(u => dist(u, rally) < 10 && u.job === "idle"); const grp = army.filter(u => !fresh.includes(u)); const go = grp.length > 3 && fresh.length < 5 ? grp : army;
      // Belagerung hält Anschluss: Spitze wartet, wenn sie zu weit voraus ist
      const s0 = sl.length ? nearest(sl, t) : null, l0 = lead.length ? nearest(lead, t) : null;
      if (s0 && l0 && dist(l0, t) > 13 && dist(l0, t) < dist(s0, t) - 11 && !near) { cmd.attackMove(ids(lead.filter(u => !u.fighting && dist(u, t) < dist(s0, t) - 8)), s0.x, s0.y); goAll(sl, t); }
      else { const idle = go.filter(u => u.job === "idle" || (m.n % 12 === 0 && !u.fighting)); if (idle.length) cmd.attackMove(ids(idle.filter(u => !u.fighting)), t.x, t.y); } } }
  }
});
