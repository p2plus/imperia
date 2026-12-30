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
  roman: { spearman: 1, swordsman: 1, legionary: 3.2, archer: 1.6, cavalry: 1.1, towers: 3, rush: 0 },
  viking: { spearman: 0.8, swordsman: 0.6, berserker: 2.8, archer: 1.9, cavalry: 1.1, towers: 1, rush: 1 },
  japan: { spearman: 1, swordsman: 0.8, samurai: 2.6, archer: 2.0, cavalry: 1.1, towers: 1, rush: 0 },
};
const TECHS = ["loom", "doubleaxe", "plow", "blades1", "goldmining", "armor1", "wheelbarrow", "conscription", "plunder", "fortification", "spearman2", "coinage", "bowsaw", "croprotation", "arrows1", "legionary2", "berserker2", "samurai2", "testudo", "bushido", "swordsman2", "archer2", "cavalry2", "medicine", "blades2", "armor2", "arrows2", "leather1", "horseshoe", "masonry", "ballistics", "ram2", "stonemining"];
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const nearest = (list, p) => { let b = null, bd = 1e9; for (const e of list) { const d = dist(e, p); if (d < bd) { bd = d; b = e; } } return b; };
const ids = l => l.map(u => u.id);

function guesses(me) {               // Startplätze liegen gleichmäßig auf einem Ring – das weiß auch jeder Mensch
  const c = { x: me.W / 2, y: me.H / 2 }, dx = me.start.x - c.x, dy = me.start.y - c.y, r = [];
  const box = Math.max(Math.abs(dx), Math.abs(dy)), len = Math.hypot(dx, dy), stretch = Math.min(1.18, len / box);
  for (let i = 1; i < me.players; i++) {
    const a = Math.atan2(dy, dx) + 2 * Math.PI * i / me.players, k = Math.min(1.18, 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))));
    const id = (me.id + i) % me.players; if (!me.rivals.some(v => v.id === id && !v.defeated)) continue;   // Verbündete sind kein Ziel
    r.push({ x: Math.max(3, Math.min(me.W - 4, c.x + Math.cos(a) * len / stretch * k)), y: Math.max(3, Math.min(me.H - 4, c.y + Math.sin(a) * len / stretch * k)) });
  }
  return r;
}

ai((me, cmd) => {
  const L = LEVEL[me.difficulty] || LEVEL[2], S = STYLE[me.faction] || STYLE.roman, m = me.mem, now = me.time;
  m.n = (m.n || 0) + 1; if (m.n % L.every) return;
  const res = me.res, vill = me.units.filter(u => u.type === "villager"), mil = me.units.filter(u => u.military && u.type !== "militia"), militia = me.units.filter(u => u.type === "militia"), civ = vill.length + militia.length;
  const B = t => me.buildings.filter(b => b.type === t), done = t => B(t).filter(b => b.done), tcs = done("towncenter"), home = tcs[0] || me.buildings.find(b => b.done) || me.start;
  if (!m.seen) { m.seen = {}; m.wave = 0; m.state = "build"; m.lastAttack = 0; m.bad = {}; }

  // ---- Lage ----
  const foes = me.enemies.filter(e => e.visible && !e.building), core = me.buildings.filter(b => !["wall", "gate", "palisade", "palisadegate", "bridge"].includes(b.type));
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
  const busy = new Set(), workers = (p, n) => { const f = vill.filter(v => !busy.has(v.id) && !["build", "inside", "shelter"].includes(v.job)).sort((a, b) => (dist(a, p) + (a.job === "idle" ? -6 : 0) + (a.carry > 5 ? 3 : 0)) - (dist(b, p) + (b.job === "idle" ? -6 : 0) + (b.carry > 5 ? 3 : 0))).slice(0, n); f.forEach(v => busy.add(v.id)); return f; };
  const sites = me.buildings.filter(b => !b.done);
  // Zuflucht: die dem Feind abgewandte Seite des Dorfzentrums; alle gemeinsam, damit jeder einen eigenen Platz bekommt
  const flee = list => { list = list.filter(v => v.job !== "move" && v.job !== "shelter" && v.job !== "inside"); if (!list.length) return;
    // zuerst in ein Gebäude (Dorfzentrum, Festung, Turm), das näher liegt als der Feind; nur wer keinen Platz findet, läuft
    for (const h of me.buildings.filter(b => b.done && b.shelter > b.guests && b.hp > 0.3)) { let room = h.shelter - h.guests - vill.filter(v => v.job === "shelter" && v.target === h.id).length; const c = list.filter(v => dist(v, h) < 26).sort((a, b) => dist(a, h) - dist(b, h)).slice(0, Math.max(0, room)); if (c.length) { cmd.shelter(ids(c), h.id); c.forEach(v => busy.add(v.id)); list = list.filter(v => !c.includes(v)); } }
    if (!list.length) return; const e = nearest(foes.filter(f => f.military), list[0]) || { x: me.W / 2, y: me.H / 2 }, dx = home.x - e.x, dy = home.y - e.y, l = Math.hypot(dx, dy) || 1; cmd.move(ids(list), home.x + dx / l * 4.5, home.y + dy / l * 4.5); list.forEach(v => busy.add(v.id)); };
  // Entwarnung: hinaus an die Arbeit, sobald rundum Ruhe ist; Arbeit weit weg vom Kampf läuft die ganze Zeit weiter
  m.quiet = m.quiet || {}; for (const h of me.buildings) if (h.guests) { if (near(h, 13)) m.quiet[h.id] = now; else if (now - (m.quiet[h.id] || 0) > 5) cmd.release([h.id]); }
  // Wer an einem umkämpften oder beschossenen Gebäude repariert, lässt es stehen, solange dort Feinde sind
  { const g = vill.filter(v => { if (v.job !== "build") return false; const b = me.buildings.find(x => x.id === v.target); return b && b.done && (near(b, 11) || danger(b)); }); if (g.length) { flee(g); } }
  for (const s of sites) {
    const crew = vill.filter(v => v.job === "build" && v.target === s.id);
    if (danger(s)) {        // unter Beschuss baut niemand weiter: Trupp abziehen, hoffnungslose Baustellen aufgeben (Rohstoffe zurück)
      if (crew.length && dist(s, home) > 5) flee(crew);
      if (s.type !== "towncenter" && dist(s, home) > 12 && m.hot.some(h => dist(h, s) < 5)) { cmd.remove(s.id); m.bad[s.type] = now + 40; }
      continue; }
    const on = vill.filter(v => v.job === "build" && v.target === s.id).length, want = s.type === "towncenter" ? 5 : s.w >= 3 && s.type !== "farm" ? 3 : 1; if (on < want) { const w = workers(s, want - on); if (w.length) cmd.work(ids(w), s.id); } }
  const put = (type, at, r0, r1, gap, n, hard) => {
    if (!cmd.can(type)) return false; const c = cmd.cost(type); if (!ok(c, hard)) return false;
    if ((m.bad[type] || 0) > now) return false;
    const p = cmd.placeNear(type, at.x, at.y, r0, r1, gap); if (!p) { m.bad[type] = now + 12; return false; } if (danger(p)) { m.bad[type] = now + 15; return false; }
    const w = workers(p, n); if (!w.length) return false; if (cmd.build(type, p.x, p.y, ids(w))) { take(c); return true; } return false; };
  const queued = me.buildings.reduce((n, b) => n + b.items.length, 0), prod = done("barracks").length + done("archery").length + done("stable").length + done("siegeworks").length;
  const pendingHouses = sites.filter(s => s.type === "house").length;
  if (me.popCap < me.popLimit && me.popCap + pendingHouses * 10 - me.pop < 3 + prod * 2 + Math.min(queued, 4) && pendingHouses < (me.age > 1 ? 2 : 1)) put("house", home, 5, 18, 1, me.age > 1 ? 2 : 1, true);
  if (!tcs.length && !B("towncenter").length) put("towncenter", home, 0, 20, 1, 6, true);

  // Lager an die Vorkommen
  const camp = (type, kind, first) => {
    if (sites.some(s => s.type === type)) return; const own = B(type), drops = own.concat(tcs), from = own.length ? own[own.length - 1] : home;
    let n = cmd.findNode(kind, from.x, from.y, 45); if (!n) n = cmd.findNode(kind, home.x, home.y, 60); if (!n || danger(n)) return; const d = nearest(drops, n);
    if (!d || dist(d, n) > (own.length ? 8 : first)) put(type, n, 0, 6, 0, 2, true); };
  if (m.n % 3 === 0) {
    if (vill.length >= 7 || B("lumbercamp").length) camp("lumbercamp", "wood", 4.5);
    if (vill.length >= 10 * L.vill) { const b = cmd.findNode("food", home.x, home.y, 22); if (b && b.dist > 6 && !B("mill").length) put("mill", b, 0, 6, 0, 2, true); }
    // Bauernhof vor dem ersten Feld, weitere, wenn rundum kein Platz mehr ist
    const hofs = B("farmstead"); if (vill.length >= 11 * L.vill && !hofs.length) put("farmstead", home, 4, 12, 0, 2, true) || put("farmstead", home, 4, 20, 0, 2, true); else if (hofs.length && hofs.length < 4 && m.nofield > now && !sites.some(s => s.type === "farmstead")) put("farmstead", home, 5, 22, 0, 2, true);
    if (me.age > 1 && !B("mill").length && B("farm").length > 4 && hofs.length) put("mill", hofs[0], 0, 9, 0, 2);
    if (vill.length >= 12 * L.vill) { camp("mine", "gold", 5); if (me.age > 1) { const s = cmd.findNode("stone", home.x, home.y, 40); if (s && !sites.length && !danger(s) && !B("quarry").some(b => dist(b, s) < 8)) put("quarry", s, 0, 7, 0, 2); } }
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
    if (res.stone >= 150 && B("tower").length < S.towers && vill.length > 20 * L.vill && !upWish) { const spots = B("lumbercamp").concat(B("mine"), B("quarry")); const p = spots[B("tower").length % Math.max(1, spots.length)] || home; put("tower", p, 1.5, 6, 0, 2); }
    if (tcs.length === 1 && B("towncenter").length === 1 && res.wood > 700 && res.stone > 250 && me.age === 3) { const g = cmd.findNode("gold", home.x, home.y, 60) || home; put("towncenter", g, 3, 10, 1, 5); }
  }
  // Wehranlage: Querwall mit Tor auf der Seite zur Kartenmitte. Erst Palisaden, nach der Befestigungslehre Steinmauern an derselben Stelle.
  if (L.micro && me.age >= 2 && !threat.length && !upWish && m.n % 5 === 0 && civ > 20 * L.vill) {
    if (!m.wall) { const sx = Math.abs(me.W / 2 - home.x) >= Math.abs(me.H / 2 - home.y), k = sx ? Math.sign(me.W / 2 - home.x) || 1 : Math.sign(me.H / 2 - home.y) || 1; m.wall = { v: sx, at: Math.round((sx ? home.x : home.y) + 15 * k), mid: Math.round(sx ? home.y : home.x), i: 0, stone: 0 }; }
    const w = m.wall, xy = o => w.v ? [w.at, w.mid + o] : [w.mid + o, w.at], stone = me.techs.fortification === 2 && w.i > 20;
    if (w.i === 0) { for (const o of [0, 1, -1, 2, -2, 3, -3, 4, -4]) { const [x, y] = xy(o - 1); if (cmd.canPlace("palisadegate", x, y, w.v) && ok(cmd.cost("palisadegate"))) { const c = workers({ x, y }, 2); if (c.length && cmd.build("palisadegate", x, y, ids(c), w.v)) { take(cmd.cost("palisadegate")); w.gate = o; w.i = 1; } break; } } if (!w.i) { w.tries = (w.tries || 0) + 1; if (w.tries > 6) { w.at += Math.sign((w.v ? home.x : home.y) - w.at); w.tries = 0; } } }
    else if (stone && !w.gate2 && B("palisadegate").length && ok(cmd.cost("gate"))) { const [x, y] = xy(w.gate - 1), c = workers({ x, y }, 2); w.gate2 = 1; if (c.length && cmd.canPlace("gate", x, y, w.v) && cmd.build("gate", x, y, ids(c), w.v)) take(cmd.cost("gate")); }   // steinernes Tor an die Stelle des hölzernen
    else if (w.i <= 20 || (stone && w.stone < 20 && res.stone > 140)) { const type = w.i <= 20 ? "palisade" : "wall"; let c = null, n = 0;
      while ((type === "wall" ? w.stone < 20 : w.i <= 20) && n < 7) { const k = type === "wall" ? w.stone++ : w.i++ - 1, o = (k % 2 ? 1 : -1) * ((k >> 1) + 2) + w.gate, [x, y] = xy(o); if (!ok(cmd.cost(type)) || danger({ x, y }) || !cmd.canPlace(type, x, y, false)) continue; c = c || workers({ x, y }, 2); if (!c.length) break; if (cmd.build(type, x, y, ids(c), false, n > 0)) { take(cmd.cost(type)); n++; } } } }
  // Brücke: kürzeste Stelle über einen langen Wasserlauf in der Nähe
  if (L.micro && me.age >= 2 && res.wood > 420 && !threat.length && !upWish && !B("bridge").length && now > (m.bridgeAt || 0)) { m.bridgeAt = now + 90; const T = (x, y) => cmd.terrain(x, y), land = t => t && t !== "water" && t !== "mountain", hx = Math.round(home.x), hy = Math.round(home.y); let best = null;
    for (let y = hy - 24; y <= hy + 24; y += 2) for (let x = hx - 24; x <= hx + 24; x += 2) for (const v of [false, true]) { const at = (a, b) => v ? T(x + b, y + a) : T(x + a, y + b); if (at(0, 0) !== "water" || !land(at(-1, 0)) || !land(at(-1, 1))) continue; let len = 1; while (len < 9 && at(len, 0) === "water") len++; if (len > 7 || !land(at(len, 0)) || !land(at(len, 1))) continue; let long = true; for (const s of [-1, 1]) for (let k = 2; k < 8; k += 2) { let wet = false; for (let a = -4; a < len + 4; a++) if (at(a, s * k) === "water") { wet = true; break; } if (!wet) long = false; } if (!long || danger({ x, y })) continue; const d = dist({ x, y }, home) + len * 2; if (!best || d < best.d) best = { x, y, v, len, d }; }
    if (best) { const c = workers(best, 3); if (c.length) { for (let a = -1, n = 0; a < best.len; a += 2, n++) cmd.build("bridge", best.v ? best.x : best.x + a, best.v ? best.y + a : best.y, ids(c), false, n > 0); take({ wood: 30 * Math.ceil((best.len + 1) / 2) }); cmd.log("Brücke", best.x, best.y, best.len); } } }
  // Reparieren, wo keine Gefahr droht
  if (m.n % 6 === 0 && !threat.length) { const b = me.buildings.find(x => x.done && x.hp < 0.75 && !m.hit[x.id] && !near(x, 16) && x.type !== "wall" && x.type !== "palisade" && x.type !== "farm" && !danger(x)); if (b && !vill.some(v => v.job === "build" && v.target === b.id) && res.wood > 60) cmd.work(ids(workers(b, 2)), b.id); }

  // ---- Dorfbewohner ----
  for (const t of tcs) if (civ + t.items.filter(i => i === "villager").length < target && t.items.length < (vill.length > 12 ? 2 : 1) && spend.food >= 50 && !(keep.food && vill.length > 24)) { if (cmd.train("villager", [t.id])) spend.food -= 50; }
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
      if (n && !danger(n) && dist(nearest(tcs.concat(done("mill"), done("farmstead")), n) || home, n) < 14) { cmd.gather(v.id, n.id); return true; }
      const f = nearest(freeFarms.filter(x => !danger(x)), v); if (f) { freeFarms.splice(freeFarms.indexOf(f), 1); cmd.gather(v.id, f.id); return true; }
      const hofs = done("farmstead"); if (hofs.length && B("farm").length < 26 && ok(cmd.cost("farm"), true) && !(m.nofield > now)) { let p = null; for (const h of hofs) if (!danger(h) && (p = cmd.placeNear("farm", h.x, h.y, 0, 11, 0))) break; if (!p) m.nofield = now + 25; if (p && cmd.build("farm", p.x, p.y, [v.id])) { take(cmd.cost("farm")); busy.add(v.id); return true; } }
      return false;
    }
    const camps = done(r === "wood" ? "lumbercamp" : r === "gold" ? "mine" : "quarry"), at = nearest(camps, v) || home; let n = null;
    for (const c of camps.concat([home])) { const q = cmd.findNode(r, c.x, c.y, 14); if (q && !danger(q) && (!n || q.dist < n.dist)) n = q; }
    n = n || cmd.findNode(r, at.x, at.y, 50); if (n && !danger(n)) { cmd.gather(v.id, n.id); return true; }
    m.none = m.none || {}; m.none[r] = now + 45; return false; };
  const order = () => Object.keys(W).filter(r => W[r] > 0).sort((a, b) => lack(b) - lack(a));
  for (const v of vill) if (v.job === "idle" && !busy.has(v.id)) for (const r of order()) if (send(v, r)) { count[r]++; busy.add(v.id); break; }
  if (m.n % 4 === 0) { const o = order(), hi = o[0], lo = o[o.length - 1]; if (hi && lack(hi) > 1.4) { const from = Object.keys(count).sort((a, b) => lack(a) - lack(b))[0]; if (from !== hi && lack(from) < -0.6) { const v = vill.find(u => u.job === "gather" && u.res === from && u.carry < 3 && !busy.has(u.id)); if (v && send(v, hi)) busy.add(v.id); } } }
  // Gefahr für die Dorfbewohner: mit Wehrpflicht greifen sie zu den Waffen, sonst fliehen sie zum Dorfzentrum
  const strong = mil.filter(u => dist(u, home) < 25).length, raid = threat.filter(e => e.type !== "ram" && e.type !== "catapult");
  if (raid.length) m.alarm = now;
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
  const known = me.enemies.filter(e => e.building && !["wall", "gate", "palisade", "palisadegate", "bridge"].includes(e.type) && !me.rivals.some(r => r.id === e.owner && r.defeated));
  if (!m.points) m.points = guesses(me).concat([{ x: me.W / 2, y: me.H / 2 }, { x: me.W * .2, y: me.H * .2 }, { x: me.W * .8, y: me.H * .2 }, { x: me.W * .8, y: me.H * .8 }, { x: me.W * .2, y: me.H * .8 }]);
  let scout = mil.find(u => u.id === m.scout); if (!scout && now < 240 && mil.length === 1) { scout = mil[0]; m.scout = scout.id; }
  if (scout && m.points.length && now < 260 && !threat.length) { const p = m.points[0]; if (cmd.explored(p.x, p.y) || dist(scout, p) < 4 || (m.scoutT || 0) > 90) { m.points.push(m.points.shift()); m.scoutT = 0; m.pt = (m.pt || 0) + 1; if (m.pt > 8) m.points = []; } else { m.scoutT = (m.scoutT || 0) + 1; if (scout.job === "idle" || m.scoutT === 1) cmd.move(scout.id, p.x, p.y); } } else if (scout) { m.scout = 0; cmd.move(scout.id, rally.x, rally.y); }

  // ---- Heer ----
  // Überfall: eine Reiterschar sucht entlegene Lager und Felder heim, während das Heer sammelt
  if (m.raid) { const g = mil.filter(u => m.raid.ids.includes(u.id)), near = g.length ? foes.filter(e => e.military && dist(e, g[0]) < 8).length : 0; if (g.length < 2 || now > m.raid.end || near > g.length || threat.length > 3) { if (g.length) cmd.move(ids(g), rally.x, rally.y); m.raid = null; m.raidAt = now + 90; } else if (m.n % 3 === 0) { const t = foes.filter(e => e.type === "villager" && dist(e, g[0]) < 9)[0], idle = g.filter(u => !u.fighting); if (t) cmd.attack(ids(g.filter(u => u.target !== t.id)), t.id); else if (idle.length) cmd.attackMove(ids(idle), m.raid.x, m.raid.y); } }
  else if (L.micro && me.age >= 2 && now > me.peace && now > (m.raidAt || L.firstAttack - 60) && !threat.length && m.state === "build") { const fit = mil.filter(u => u.hp > 0.6 && u.id !== m.scout && !u.fighting && dist(u, rally) < 14), cav = fit.filter(u => u.type === "cavalry"), foot = fit.filter(u => ["berserker", "archer", "swordsman"].includes(u.type));
    const band = cav.length >= 3 ? cav.slice(0, 7) : mil.length >= 9 && foot.length >= 5 ? cav.concat(foot).slice(0, 6) : [];   // ohne Reiterei zieht eine kleine Schar zu Fuß los
    if (band.length) { const soft = known.filter(e => ["lumbercamp", "mine", "quarry", "mill", "farmstead", "farm"].includes(e.type) && !forts.some(f => f.type !== "towncenter" && dist(f, e) < 9)), t = nearest(soft, home); if (t) { m.raid = { ids: ids(band), x: t.x, y: t.y, end: now + (cav.length >= 3 ? 75 : 110) }; cmd.move(m.raid.ids, t.x, t.y); cmd.log("Überfall", t.type, Math.round(t.x), Math.round(t.y), band.length); } } }
  const away = m.raid ? m.raid.ids : [];
  if (m.recall) m.recall.ids = m.recall.ids.filter(i => mil.some(u => u.id === i));
  const flying = m.recall ? m.recall.ids : [];
  const army = mil.filter(u => u.id !== m.scout && !away.includes(u.id)), pop = army.length;
  const goAll = (list, p) => { const f = list.filter(u => !u.fighting); if (f.length) cmd.attackMove(ids(f), p.x, p.y); };
  // Das eigene Dorf geht vor: reichen die Verteidiger nicht, eilt so viel vom Angriffsheer heim wie nötig (die Nächsten zuerst)
  if (threat.length) {
    const e = nearest(threat, home), guard = army.filter(u => !flying.includes(u.id) && dist(u, e) < 24), far = army.filter(u => !guard.includes(u) && !flying.includes(u.id)).sort((a, b) => dist(a, e) - dist(b, e));
    const lack = Math.ceil(threat.length * 1.5) + 1 - guard.length - militia.length - flying.length;
    if (lack > 0 && far.length && (threat.length > 1 || core.some(b => b.attacked))) { const go = far.slice(0, far.length - lack < 6 ? far.length : lack); m.recall = { ids: flying.concat(ids(go)), t: now }; if (go.length === far.length && m.state === "attack") { m.state = "build"; m.lastAttack = now - L.gap * 0.6; m.flank = null; } cmd.log("Rückruf", go.length, "gegen", threat.length); }
    const back = m.recall ? army.filter(u => m.recall.ids.includes(u.id)) : []; if (m.recall) m.recall.t = now;
    const run = back.filter(u => dist(u, e) > 16 && (u.job !== "move" || m.n % 8 === 0)); if (run.length) cmd.move(ids(run), e.x, e.y);
    if (m.n % 2 === 0) goAll(guard.concat(back.filter(u => dist(u, e) <= 16)), e);
    if (pop < threat.length && threat.length <= 4 && me.age === 1) cmd.attack(ids(vill.filter(v => dist(v, e) < 7).slice(0, 5)), e.id);
    if (m.state !== "attack") return;
  } else if (m.recall && now - m.recall.t > 8) m.recall = null;
  const size = Math.round((me.age === 1 ? 7 : me.age === 2 ? 13 : 22) * L.wave) + Math.min(14, m.wave * 2), full = me.pop > me.popLimit - 8;
  const aim = () => { // bekanntes Gebäude des nächstgelegenen Rivalen, Militär zuerst wenn nah beieinander
    if (known.length) { let own = m.foe; if (!known.some(e => e.owner === own)) { own = nearest(known, home).owner; m.foe = own; } const k = known.filter(e => e.owner === own), c = army.length ? army[army.length >> 1] : home; return nearest(k, c); }
   
    return guesses(me).filter(p => !cmd.explored(p.x, p.y))[0] || null; };
  if (m.state === "build") {
    const early = me.age === 1 && !full;
    if (pop && now > me.peace && (full || (!early && pop >= size && now > L.firstAttack && now > m.lastAttack + L.gap * (S.rush ? 0.5 : 1)))) { m.state = "attack"; m.launched = pop; m.wave++; m.lastAttack = now; m.foe = undefined; m.flank = null; m.split = L.micro && pop >= 16; cmd.log("Angriff", m.wave, "mit", pop); }
    else if (m.n % 5 === 0) { const far = army.filter(u => u.job === "idle" && !u.fighting && dist(u, rally) > 9); if (far.length) cmd.attackMove(ids(far), rally.x, rally.y); }
  }
  if (m.state === "attack") {
    const front = army.filter(u => dist(u, rally) > 14), near = foes.filter(e => e.military && front.some(u => dist(u, e) < 9)).length;
    // geordneter Rückzug, bevor das Heer aufgerieben ist: sammeln, verstärken, wiederkommen
    if (!pop || (L.micro && pop < m.launched * 0.5 && near > pop * 1.3)) { m.flank = null; m.state = "build"; m.lastAttack = now; if (pop) cmd.move(ids(army), rally.x, rally.y); return; }
    // nichts mehr bekannt: ausschwärmen und die Karte absuchen
    if (!known.length && !guesses(me).some(p => !cmd.explored(p.x, p.y))) { for (const u of army) if (u.job === "idle" && !u.fighting) { let p = null; for (let i = 0; i < 8; i++) { p = { x: 3 + cmd.random() * (me.W - 6), y: 3 + cmd.random() * (me.H - 6) }; if (!cmd.visible(p.x, p.y)) break; } cmd.attackMove(u.id, p.x, p.y); } return; }
    // Zangenangriff: ein Drittel des Heeres umgeht das Ziel und fällt ihm in die Seite
    if (m.split && m.n % 3 === 0) { const t = aim(), f = army.filter(u => u.type !== "ram" && u.type !== "catapult"); if (t && f.length > 9 && dist(f[0], t) > 24) { const dx = t.x - f[0].x, dy = t.y - f[0].y, l = Math.hypot(dx, dy), s = m.wave % 2 ? 1 : -1, c = v => Math.max(4, Math.min(me.W - 5, v)); const g = f.filter((u, i) => i % 3 === 0); m.flank = { ids: ids(g), x: c(t.x - dx / l * 5 - dy / l * 16 * s), y: c(t.y - dy / l * 5 + dx / l * 16 * s), end: now + 55 }; cmd.move(m.flank.ids, m.flank.x, m.flank.y, 0); cmd.log("Zange", g.length); } if (t) m.split = false; }
    if (m.flank) { const g = army.filter(u => m.flank.ids.includes(u.id)); if (!g.length || now > m.flank.end || g.some(u => u.attacked || dist(u, m.flank) < 5)) m.flank = null; }
    const flank = (m.flank ? m.flank.ids : []).concat(m.recall ? m.recall.ids : []), homeGuard = threat.length ? nearest(threat, home) : null; if (homeGuard) for (const u of army) if (dist(u, homeGuard) < 24) flank.push(u.id);
    if (m.n % 3 === 0) { const t = aim(); if (t) { const main = army.filter(u => !flank.includes(u.id)), lead = main.filter(u => u.type !== "ram" && u.type !== "catapult"), sl = main.filter(u => u.type === "ram" || u.type === "catapult");
      const fresh = main.filter(u => dist(u, rally) < 10 && u.job === "idle"); const grp = main.filter(u => !fresh.includes(u)); const go = grp.length > 3 && fresh.length < 5 ? grp : main;
      // Belagerung hält Anschluss: Spitze wartet, wenn sie zu weit voraus ist
      const s0 = sl.length ? nearest(sl, t) : null, l0 = lead.length ? nearest(lead, t) : null;
      if (s0 && l0 && dist(l0, t) > 13 && dist(l0, t) < dist(s0, t) - 11 && !near) { cmd.attackMove(ids(lead.filter(u => !u.fighting && dist(u, t) < dist(s0, t) - 8)), s0.x, s0.y); goAll(sl, t); }
      else { const idle = go.filter(u => u.job === "idle" || (m.n % 12 === 0 && !u.fighting)); if (idle.length) cmd.attackMove(ids(idle.filter(u => !u.fighting)), t.x, t.y); } } }
  }
});
