#include "world.h"
#include <algorithm>
#include <climits>
#include <cmath>
namespace sim {
const char* resName(int r) { static const char* n[] = {"Nahrung", "Holz", "Gold", "Stein"}; return n[r & 3]; }
static int gatherRes(int k) { return k <= G_HUNT ? FOOD : k == G_WOOD ? WOOD : k == G_GOLD ? GOLD : STONE; }
static int nodeKind(NodeType t) { switch (t) { case NodeType::Tree: return G_WOOD; case NodeType::Gold: return G_GOLD; case NodeType::Stone: return G_STONE; case NodeType::Deer: return G_HUNT; default: return G_FOOD; } }
constexpr int MELEE_REACH = 380;      // Zuschlag zum eigenen Radius gegen Einheiten
constexpr size_t MAX_ENTS = 8192;

// ---------------------------------------------------------------- Aufbau
std::string World::init(const Defs& d, const Config& c) {
  *this = World(*this);   // Zeiger behalten, Rest wird unten gesetzt
  defs = &d; rng.s = c.seed * 0x9E3779B97F4A7C15ull + 12345; seed = c.seed; tick = 0; popLimit = c.popLimit; reveal = c.reveal; over = false; winner = -1; for (int r = 0; r < NRES; r++) price[r] = r == STONE ? 1300 : 1000; ents.clear(); freeSlots.clear(); projs.clear(); pending.clear(); pathQueue.clear(); events.clear(); mapVersion = 1; statStuck = statPaths = 0; climate = std::clamp(c.climate, 0, 2); season = d.seasons.empty() ? 0 : std::max(0, c.season) % int(d.seasons.size()); seasonUntil = d.seasons.empty() ? 1 << 30 : d.seasons[size_t(season)].length; weatherOn = c.weather && !d.weathers.empty(); weather = 0; weatherUntil = 60 * TPS; mission = c.mission; goalDone.clear(); fired.clear();
  nPlayers = int(c.players.size()); if (nPlayers < 1 || nPlayers > MAXP) return "Spielerzahl muss 1 bis 8 sein";
  ents.reserve(MAX_ENTS); players = {};
  std::vector<int> leaderUse(d.factions.size(), 0);
  for (int p = 0; p < nPlayers; p++) { auto& P = players[p]; auto& pc = c.players[p]; P.active = true; P.ai = pc.ai; P.faction = d.findFaction(pc.faction); if (P.faction < 0) return "Volk '" + pc.faction + "' gibt es nicht";
    P.team = pc.team >= 0 ? pc.team : p; P.peace = pc.peace; P.difficulty = std::clamp(pc.difficulty, 0, NLEVELS - 1); auto& L = d.factions[P.faction].leaders; P.name = !pc.name.empty() ? pc.name : L.empty() ? d.factions[P.faction].name : L[size_t(leaderUse[P.faction]++) % L.size()];
    P.techs.assign(d.techs.size(), 0); P.techQueued.assign(d.techs.size(), 0); P.gatherBonus = pc.ai && pc.difficulty >= NLEVELS - 1 ? 1250 : 1000;     // nur die höchste Stufe erhält einen Sammelbonus
    for (int r = 0; r < NRES; r++) P.res[r] = d.rules.start[r] * 1000; if (mission < 0 && d.rules.age > 1) { P.age = d.rules.age; for (size_t t = 0; t < d.techs.size(); t++) if (d.techs[t].ageUp && d.techs[t].ageUp <= P.age) P.techs[t] = 1; } P.st.ageTick[1] = 0; P.brain = "{}";
    if (mission >= 0) { auto& mp = d.missions[mission].players[p]; for (int r = 0; r < NRES; r++) P.res[r] = mp.res[r] * 1000; P.age = std::clamp(mp.age, 1, 3); for (size_t t = 0; t < d.techs.size(); t++) if (d.techs[t].ageUp && d.techs[t].ageUp <= P.age) P.techs[t] = 1; }
    recomputeStats(p); }
  if (mission >= 0) { auto& M = d.missions[mission]; goalDone.assign(M.goals.size(), 0); fired.assign(M.triggers.size(), 0); if (int k = d.findWeather(M.weather); k >= 0) { weather = k; weatherUntil = 1 << 30; } }
  std::string err; bool ok = false; for (int t = 0; t < 40 && !ok; t++) { err.clear(); ok = generateMap(c, err); }
  if (!ok) return "Karte konnte nicht erzeugt werden: " + err;
  for (int p = 0; p < nPlayers; p++) { auto& P = players[p]; P.explored.assign(size_t(W) * H, 0); P.visible = P.explored; int sx = P.start.x / ONE, sy = P.start.y / ONE;
    spawnBuilding(p, d.towncenter, sx - 2, sy - 2, false, true); V2 out = V2{W * ONE / 2, H * ONE / 2} - P.start;
    const int nv = d.rules.villagers; for (int i = 0; i <= nv; i++) { double a = std::atan2(out.y, out.x) + (i - nv * .5) * std::min(.32, 5.6 / nv); int def = i == nv ? d.find("spearman") : d.villager; if (i == nv) for (size_t q = 0; q < d.defs.size(); q++) if (!d.defs[q].isBuilding && (d.defs[q].tags & d.tagBit("scout")) && d.has(P.faction, int(q))) { def = int(q); break; } if (def < 0) def = d.villager;
      V2 pos = freeSpotNear({P.start.x + int(std::cos(a) * 3.3 * ONE), P.start.y + int(std::sin(a) * 3.3 * ONE)}, p, 6); spawnUnit(p, def, pos); }
    if (mission < 0) for (auto& u : d.rules.units) if (int k = d.find(u.first); d.has(P.faction, k)) for (int i = 0; i < u.second && ents.size() < MAX_ENTS; i++) spawnUnit(p, k, freeSpotNear({P.start.x + (out.x > 0 ? 1 : -1) * (4 * ONE + i / 5 * 700), P.start.y + (i % 5 - 2) * 700}, p, 8));
    if (mission >= 0) for (auto& u : d.missions[mission].players[p].units) for (int i = 0; i < u.second && ents.size() < MAX_ENTS; i++) spawnUnit(p, d.find(u.first), freeSpotNear({P.start.x + (out.x > 0 ? 1 : -1) * (4 * ONE + i / 5 * 700), P.start.y + (i % 5 - 2) * 700}, p, 8)); }
  updateFog(); events.clear(); return "";
}

void World::recomputeStats(int p) {
  auto& P = players[p]; for (size_t t = 0; t < P.techs.size(); t++) if (defs->techs[t].free && defs->techs[t].age <= P.age && defs->hasTech(P.faction, int(t))) P.techs[t] = 1;   // Kampfweisen des Volkes
  std::vector<Stats> old = P.stats; P.stats.assign(defs->defs.size(), {}); P.plunder = 0;
  std::vector<const Effect*> fx; for (auto& e : defs->factions[P.faction].effects) fx.push_back(&e);
  for (size_t t = 0; t < P.techs.size(); t++) if (P.techs[t]) for (auto& e : defs->techs[t].effects) fx.push_back(&e);
  for (auto* e : fx) if (e->stat == StatId::Plunder) P.plunder += int(e->add);
  for (size_t i = 0; i < defs->defs.size(); i++) {
    const Def& d = defs->defs[i]; double v[int(StatId::Plunder)]; v[0] = d.hp; v[1] = d.attack; v[2] = d.range; v[3] = d.reload; v[4] = d.armorM; v[5] = d.armorP; v[6] = d.speed; v[7] = d.los; v[8] = d.carry; v[9] = d.build; v[10] = d.train; v[11] = d.regen;
    for (int g = 0; g < NGATHER; g++) v[int(StatId::Gather0) + g] = d.gather[g];
    for (int pass = 0; pass < 2; pass++) for (auto* e : fx) if (e->stat != StatId::Plunder && defs->matches(d, e->sel)) { if (!pass) v[int(e->stat)] += e->add; else v[int(e->stat)] *= e->mul; }
    auto r = [](double x) { return int(std::floor(x + .5)); }; Stats& s = P.stats[i];
    s.hp = std::max(1, r(v[0])); s.attack = r(v[1]); s.range = r(v[2] * ONE); s.reload = std::max(4, r(v[3] * TPS)); s.armorM = r(v[4]); s.armorP = r(v[5]); s.speed = r(v[6] * ONE / TPS); s.los = std::max(1, r(v[7])); s.carry = r(v[8] * 1000); s.build = r(v[9] * 1000); s.train = r(v[10] * 1000); s.regen = r(v[11] * 100);
    for (int g = 0; g < NGATHER; g++) s.gather[g] = r(v[int(StatId::Gather0) + g] * 1000 / TPS);
  }
  if (P.cheat(CH_GATHER)) for (auto& s : P.stats) for (int& g : s.gather) g *= 5;
  if (!old.empty()) for (auto& e : ents) if (e.alive && e.owner == p && old[e.def].hp != P.stats[e.def].hp) e.hp = int(int64_t(e.hp) * P.stats[e.def].hp / old[e.def].hp);
}

Ent& World::spawnUnit(int p, int def, V2 pos) {
  pos = {std::clamp(pos.x, 0, W * ONE - 1), std::clamp(pos.y, 0, H * ONE - 1)};
  uint32_t slot; uint32_t gen = 1;
  if (!freeSlots.empty()) { slot = freeSlots.back(); freeSlots.pop_back(); gen = (ents[slot].id >> 16) + 1; if (gen > 0x7FFF) gen = 1; }
  else { slot = uint32_t(ents.size()); ents.emplace_back(); }
  Ent& e = ents[slot]; e = Ent{}; e.id = slot | gen << 16; e.alive = true; e.def = int16_t(def); e.owner = int8_t(p); e.pos = e.anchor = e.lastPos = pos; e.hp = players[p].stats[def].hp * 100;
  if (e.id == 0) e.id = 1u << 16;
  return e;
}
void World::setTiles(const Ent& b, bool on) {
  const Def& d = def(b); for (int y = b.ty; y < b.ty + b.h; y++) for (int x = b.tx; x < b.tx + b.w; x++) { int i = idx(x, y); occ[i] = on ? b.id : 0; if (d.bridge && d.gate) block[i] = terrain[i] == WATER && !(on && b.done) ? 1 : on && b.done ? (b.gateOpen >= 0 ? 4 : 3) : 0; else if (!d.walkable) block[i] = on && b.started ? (d.gate && b.done && b.gateOpen >= 0 ? 4 : 3) : 0; else if (d.bridge) block[i] = terrain[i] == WATER && !(on && b.done) ? 1 : 0; }
  mapVersion++;
}
Ent& World::spawnBuilding(int p, int df, int tx, int ty, bool rot, bool done) {
  Ent& e = spawnUnit(p, df, {0, 0}); const Def& d = defs->defs[df]; e.building = true; e.w = uint8_t(rot ? d.h : d.w); e.h = uint8_t(rot ? d.w : d.h); e.tx = int16_t(tx); e.ty = int16_t(ty);
  e.pos = e.anchor = {tx * ONE + e.w * ONE / 2, ty * ONE + e.h * ONE / 2}; e.done = e.started = done; e.progress = done ? d.time * 1000 : 0; e.food = done ? d.food * 1000 : 0; if (!done) e.hp /= 10;
  setTiles(e, true); if (done) serve(e); return e;
}
void World::ejectUnits(const Ent& b) {
  for (auto& u : ents) if (u.alive && !u.building && !u.inside && u.cx() >= b.tx && u.cx() < b.tx + b.w && u.cy() >= b.ty && u.cy() < b.ty + b.h) { u.pos = freeSpotNear(u.pos, u.owner, 8); if (!u.path.empty()) { u.path.clear(); u.pathIdx = 0; } }
}
V2 World::freeSpotNear(V2 p, int player, int maxR) const {
  int cx = p.x / ONE, cy = p.y / ONE; if (passable(cx, cy, player) && !mire(cx, cy)) return p;
  int64_t best = INT64_MAX; V2 bp = p;
  for (int r = 1; r <= maxR; r++) { for (int y = cy - r; y <= cy + r; y++) for (int x = cx - r; x <= cx + r; x++) { if (std::max(std::abs(x - cx), std::abs(y - cy)) != r || !passable(x, y, player) || mire(x, y)) continue;
      V2 q{std::clamp(p.x, x * ONE + 320, x * ONE + ONE - 320), std::clamp(p.y, y * ONE + 320, y * ONE + ONE - 320)}; int64_t d = len2(q - p); if (d < best) { best = d; bp = q; } }
    if (best != INT64_MAX) return bp; }
  return p;
}
void World::removeNode(int i) { Node& n = nodes[i]; if (!n.alive) return; n.alive = false; if (n.type != NodeType::Deer) { int k = idx(n.tx, n.ty); nodeAt[k] = 0; block[k] = 0; mapVersion++; } int last = 0; if (n.type == NodeType::Gold || n.type == NodeType::Stone) { last = 1; for (auto& o : nodes) if (o.alive && o.type == n.type && len(o.pos - n.pos) < 7 * ONE) { last = 0; break; } if (last && veins.size() < 64) veins.push_back({uint8_t(n.type), tick + rng.range(45, 100) * TPS}); }
  events.push_back({EvType::NodeGone, -1, n.pos, NODE | uint32_t(i), int16_t(last), int(n.type), {}}); }   // def = 1: letztes Stück des Vorkommens

// ---------------------------------------------------------------- Abfragen
V2 World::targetPos(Id t) const { if (auto* e = get(t)) return e->pos; if (auto* n = node(t)) return n->pos; return {}; }
int World::distTo(const Ent& u, Id t) const {
  auto rect = [&](int x0, int y0, int x1, int y1) { int dx = std::max({x0 - u.pos.x, 0, u.pos.x - x1}), dy = std::max({y0 - u.pos.y, 0, u.pos.y - y1}); return len({dx, dy}); };
  if (auto* e = get(t)) { if (e->building) return rect(e->tx * ONE, e->ty * ONE, (e->tx + e->w) * ONE, (e->ty + e->h) * ONE); return std::max(0, len(e->pos - u.pos) - def(*e).radius); }
  if (auto* n = node(t)) { if (n->type == NodeType::Deer) return std::max(0, len(n->pos - u.pos) - 200); return rect(n->tx * ONE, n->ty * ONE, (n->tx + 1) * ONE, (n->ty + 1) * ONE); }
  return INT_MAX;
}
bool World::visibleEnt(int p, const Ent& e) const { if (!e.building) return sees(p, e); for (int y = e.ty; y < e.ty + e.h; y++) for (int x = e.tx; x < e.tx + e.w; x++) if (visible(p, x, y)) return true; return false; }
bool World::available(int p, int k) const { const Def& d = defs->defs[k]; return defs->has(players[p].faction, k) && d.age <= players[p].age && (d.tech < 0 || players[p].techs[d.tech]); }
std::string World::lockReason(int p, int k) const { const Def& d = defs->defs[k]; static const char* z[] = {"", "Zeit der Siedler", "Zeit der Feldherren", "Zeit der Imperien"}; if (d.age > players[p].age) return z[std::min(3, d.age)]; return d.tech >= 0 && !players[p].techs[d.tech] ? defs->techs[d.tech].name : ""; }
static int rectDistTiles(const Ent& a, const Ent& b) { return std::max({a.tx - (b.tx + b.w), b.tx - (a.tx + a.w), a.ty - (b.ty + b.h), b.ty - (a.ty + a.h), 0}); }
bool World::supported(int p, int k, int tx, int ty, int w, int h, int range, bool done) const {
  for (auto& e : ents) if (e.alive && e.building && e.def == k && e.owner == p && (e.done || !done)) { int dx = std::max({e.tx - (tx + w), tx - (e.tx + e.w), 0}), dy = std::max({e.ty - (ty + h), ty - (e.ty + e.h), 0}); if (std::max(dx, dy) <= range) return true; }
  return false;
}
void World::serve(Ent& b) { const Def& d = def(b); if (d.needs >= 0 || d.boost >= 0) b.served = uint8_t((d.needs >= 0 && supported(b.owner, d.needs, b.tx, b.ty, b.w, b.h, d.needsRange, true) ? 1 : 0) | (d.boost >= 0 && supported(b.owner, d.boost, b.tx, b.ty, b.w, b.h, d.needsRange, true) ? 2 : 0)); }
bool World::bridgeAnchored(int k, int tx, int ty, bool rot) const {
  const Def& d = defs->defs[k]; int w = rot ? d.h : d.w, h = rot ? d.w : d.h; if (!d.bridge) return true;
  for (int y = ty - 1; y <= ty + h; y++) for (int x = tx - 1; x <= tx + w; x++) { if (!inMap(x, y) || ((x < tx || x >= tx + w) && (y < ty || y >= ty + h))) continue; int i = idx(x, y); if (terrain[i] != WATER && terrain[i] != MOUNTAIN) return true; const Ent* o = get(occ[i]); if (o && def(*o).bridge) return true; }
  return false;
}
int World::countDone(int p, int k) const { int n = 0; for (auto& e : ents) n += e.alive && e.owner == p && e.def == k && e.done; return n; }
bool World::techAvailable(int p, int t, std::string* why) const {
  auto& P = players[p]; const Tech& T = defs->techs[t]; auto no = [&](std::string s) { if (why) *why = std::move(s); return false; };
  if (!defs->hasTech(P.faction, t)) return no("Kennt dein Volk nicht");
  if (P.techs[t]) return no("Bereits erforscht");
  if (T.free) return no("Kommt mit dem Zeitalter von selbst");
  if (P.techQueued[t]) return no("Wird bereits erforscht");
  if (T.age > P.age) return no("Benötigt Zeitalter " + std::to_string(T.age));
  if (T.ageUp && T.ageUp != P.age + 1) return no("Nicht verfügbar");
  for (int r : T.require) if (!P.techs[r]) return no("Benötigt " + defs->techs[r].name);
  if (T.needCount) { int have = 0; for (int b : T.needOf) have += countDone(p, b) > 0; if (have < T.needCount) { std::string s = "Benötigt " + std::to_string(T.needCount) + " von: "; for (size_t i = 0; i < T.needOf.size(); i++) s += (i ? ", " : "") + defs->defs[T.needOf[i]].name; return no(s); } }
  return true;
}
bool World::canAfford(int p, const Cost& c, int* missing) const { for (int r = 0; r < NRES; r++) if (players[p].res[r] < c.r[r] * 1000) { if (missing) *missing = r; return false; } return true; }
void World::pay(int p, const Cost& c, int permille) { for (int r = 0; r < NRES; r++) players[p].res[r] += c.r[r] * permille; }
void World::refuse(int p, const char* why, V2 pos) { events.push_back({EvType::Refused, int8_t(p), pos, 0, -1, 0, why}); }
bool World::canPlace(int p, int k, int tx, int ty, bool rot, bool needExplored) const {
  const Def& d = defs->defs[k]; int w = rot ? d.h : d.w, h = rot ? d.w : d.h; const int rim = d.line && !d.bridge ? 0 : 1;   /* Mauern reichen bis an die Kartenkante, sonst bliebe dort ein Schlupfloch */ if (tx < rim || ty < rim || tx > W - rim - w || ty > H - rim - h) return false; int lo = 255, hi = 0, wet = 0;
  if (d.bridge && d.gate) {   // Brückenkastell: ersetzt das erste oder letzte Stück einer eigenen Brücke
    const Ent* o = get(occ[idx(tx, ty)]); if (!o || o->owner != p || !o->done || !def(*o).bridge || def(*o).gate || o->tx != tx || o->ty != ty || o->w != w || o->h != h) return false; int land = 0;
    for (int k = 0; k < w; k++) for (int y : {ty - 1, ty + h}) { int i = idx(tx + k, y); land += terrain[i] != WATER && terrain[i] != MOUNTAIN && !occ[i]; } for (int k = 0; k < h; k++) for (int x : {tx - 1, tx + w}) { int i = idx(x, ty + k); land += terrain[i] != WATER && terrain[i] != MOUNTAIN && !occ[i]; } return land > 1; }
  for (int y = ty; y < ty + h; y++) for (int x = tx; x < tx + w; x++) { int i = idx(x, y); if ((terrain[i] == WATER && !d.bridge) || terrain[i] == MOUNTAIN || nodeAt[i]) return false; if (d.bridge) { wet += terrain[i] == WATER || terrain[i] == FORD || terrain[i] == MARSH; } else if (terrain[i] == FORD || (terrain[i] == MARSH && !d.bridge)) return false; if (needExplored && !explored(p, x, y)) return false;
    lo = std::min(lo, int(height[i])); hi = std::max(hi, int(height[i])); if (hi - lo > 18 && w * h > 1 && !d.bridge) return false;   // zu steil
    if (occ[i]) { const Ent* o = get(occ[i]); // Tor in die eigene Mauer oder Palisade, Mauer anstelle der eigenen Palisade
      const Def* b = o ? &def(*o) : nullptr; if (b && o->owner == p && d.gate && b->gate && d.hp > b->hp && o->tx == tx && o->ty == ty && o->w == w && o->h == h) continue;
      if (!(b && o->owner == p && b->line && !b->bridge && (d.gate || (d.line && !d.bridge && d.hp > b->hp)))) return false; } }
  if (d.bridge && !wet) { for (int y = ty - 1; y <= ty + h; y++) for (int x = tx - 1; x <= tx + w; x++) if (inMap(x, y) && ((x >= tx && x < tx + w) || (y >= ty && y < ty + h))) wet += terrain[idx(x, y)] == WATER || terrain[idx(x, y)] == FORD || terrain[idx(x, y)] == MARSH; if (!wet) return false; }   // Widerlager: ganz an Land, aber direkt am Wasser
  if (d.shore) { int n = 0; for (int y = ty - 1; y <= ty + h; y++) for (int x = tx - 1; x <= tx + w; x++) if (inMap(x, y) && (terrain[idx(x, y)] == WATER || terrain[idx(x, y)] == FORD)) n++; if (n < d.shore) return false; }
  return d.needs < 0 || supported(p, d.needs, tx, ty, w, h, d.needsRange, false);
}
bool World::keepsOpen(int k, int tx, int ty, bool rot) const {
  const Def& d = defs->defs[k]; if (d.walkable) return true; int w = rot ? d.h : d.w, h = rot ? d.w : d.h; constexpr int M = 12; int x0 = tx - M, y0 = ty - M, bw = w + 2 * M, bh = h + 2 * M;
  auto open = [&](int x, int y) { return inMap(x, y) && !(block[idx(x, y)] & 3); }; auto in = [&](int x, int y) { return x >= tx && y >= ty && x < tx + w && y < ty + h; };
  // vorher verbundene Randfelder müssen es nachher auch sein: erst mit freiem, dann mit belegtem Bauplatz fluten
  std::vector<uint8_t> was(size_t(bw * bh), 0), now = was; std::vector<int> st; auto flood = [&](std::vector<uint8_t>& m, int sx, int sy, bool built) { st.assign(1, (sy - y0) * bw + sx - x0); m[size_t(st[0])] = 1; while (!st.empty()) { int c = st.back(); st.pop_back(); int cx = c % bw, cy = c / bw; static const int D4[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}; for (auto& o : D4) { int nx = cx + o[0], ny = cy + o[1]; if (nx < 0 || ny < 0 || nx >= bw || ny >= bh) continue; int i = ny * bw + nx; if (m[size_t(i)] || !open(nx + x0, ny + y0) || (built && in(nx + x0, ny + y0))) continue; m[size_t(i)] = 1; st.push_back(i); } } };
  flood(was, tx, ty, false); bool first = true; for (int y = ty - 1; y <= ty + h; y++) for (int x = tx - 1; x <= tx + w; x++) { if (in(x, y) || !open(x, y)) continue; size_t i = size_t((y - y0) * bw + x - x0); if (!was[i]) continue; if (first) { flood(now, x, y, true); first = false; } else if (!now[i]) return false; }
  return !first;
}
Id World::nearestNode(int p, int kind, V2 pos, int maxTiles, bool needReach, Id skip, const V2* from) const {   // from = Standort der Einheit für die Erreichbarkeit
  Id best = 0; int64_t bd = int64_t(maxTiles) * ONE * maxTiles * ONE; auto* self = const_cast<World*>(this); V2 o = from ? *from : pos; uint32_t my = needReach ? self->component(p, o.x / ONE, o.y / ONE) : 0;
  if (needReach && !my) { int sz = 0; for (int dy = -4; dy <= 4; dy++) for (int dx = -4; dx <= 4; dx++) { uint32_t c = self->component(p, o.x / ONE + dx, o.y / ONE + dy); if (c && compSize[size_t(p)][c] > sz) { sz = int(compSize[size_t(p)][c]); my = c; } } }   // Standort ist bebaut: größtes Gebiet daneben
  for (size_t i = 0; i < nodes.size(); i++) { const Node& n = nodes[i]; if (!n.alive || (NODE | uint32_t(i)) == skip || nodeKind(n.type) != kind) continue; int64_t d = len2(n.pos - pos); if (d >= bd || !explored(p, n.tx, n.ty)) continue;
    int lim = n.type == NodeType::Tree ? 2 : n.type == NodeType::Deer ? 5 : 4; if (n.gatherers >= lim) continue;
    if (needReach && my) { bool ok = false; int ax = n.walking ? n.pos.x / ONE : n.tx, ay = n.walking ? n.pos.y / ONE : n.ty;   // auch lebendes Wild kann hinter einem Zaun stehen
      for (int dy = -1; dy <= 1 && !ok; dy++) for (int dx = -1; dx <= 1; dx++) if (self->component(p, ax + dx, ay + dy) == my && (n.type != NodeType::Deer || len(V2{(ax + dx) * ONE + 512, (ay + dy) * ONE + 512} - n.pos) <= 1250)) { ok = true; break; } if (!ok) continue; }
    bd = d; best = NODE | uint32_t(i); }
  return best;
}
Id World::nearestDrop(int p, int r, V2 pos) const { Id best = 0; int64_t bd = INT64_MAX; for (auto& e : ents) if (e.alive && e.building && e.owner == p && e.done && (def(e).drop >> r & 1)) { int dx = std::max({e.tx * ONE - pos.x, 0, pos.x - (e.tx + e.w) * ONE}), dy = std::max({e.ty * ONE - pos.y, 0, pos.y - (e.ty + e.h) * ONE}); int64_t d = len2({dx, dy}); if (d < bd) { bd = d; best = e.id; } } return best; }

// ---------------------------------------------------------------- Befehle
void World::clearPath(Ent& e) { e.path.clear(); e.pathIdx = 0; e.wantPath = false; e.pathTarget = 0; e.pathGoal = {-1, -1}; e.pathPartial = false; }
void World::unpost(Ent& e) { if (Ent* b = get(e.inside)) { if (mounted(e)) { b->mount = std::max(0, b->mount - mountOf(e)); if (mountOf(e) > 2) b->engines = std::max(0, b->engines - 1); } else b->guests = std::max(0, b->guests - 1); } e.inside = 0; }
void World::leave(Ent& e) {
  Ent* b = get(e.inside); const bool post = posted(e); unpost(e); if (!b) return;
  V2 to = post ? players[b->owner].start : e.workPos.x ? e.workPos : b->pos;   // Posten steigen auf der Dorfseite ab
  V2 q = b->pos + withLen(to - b->pos, (std::max(b->w, b->h) + 1) * ONE / 2 + ONE / 2); q.x = std::clamp(q.x + int(e.id % 7) * 90 - 270, ONE, W * ONE - ONE); q.y = std::clamp(q.y + int(e.id % 5) * 90 - 180, ONE, H * ONE - ONE); e.pos = freeSpotNear(q, e.owner, 8); e.lastPos = e.anchor = e.pos;
}
Id World::freePost(const Ent& f) const {
  Id best = 0; int bd = 14 * ONE; for (auto& b : ents) if (b.alive && b.building && b.done && b.owner == f.owner && b.id != f.id && guardOf(b) && b.guests < roomOf(b)) { int d = len(b.pos - f.pos); if (d < bd) { bd = d; best = b.id; } }
  return best;
}
// which: 0 alle, 1 nur Schutzsuchende und Torwachen, 2 nur die Besatzung der Plattform
void World::releaseAll(Ent& b, int which) { for (auto& e : ents) if (e.alive && e.inside == b.id && (!which || (which == 2) == mounted(e))) { leave(e); setOrder(e, {}, false); if (e.workPos.x && e.def == defs->villager) setOrder(e, {Ord::Gather, 0, e.workPos, -1}, false); } }
void World::setOrder(Ent& e, const Order& o, bool queue) {
  if (e.inside) leave(e);
  if (queue && !e.orders.empty()) { if (e.orders.size() < 40) e.orders.push_back(o); return; }
  e.pace = 0; e.stance = 0; e.squad = 0; e.orders.clear(); if (o.type != Ord::None) e.orders.push_back(o);
  e.target = e.skip = 0; e.stuck = 0; e.returning = false; e.workNode = 0xFF; e.anchor = e.pos; clearPath(e);
}
void World::nextOrder(Ent& e) { if (!e.orders.empty()) e.orders.erase(e.orders.begin()); if (e.orders.empty()) e.pace = 0; e.squad = 0; e.target = e.skip = 0; e.stuck = 0; e.returning = false; e.workNode = 0xFF; e.anchor = e.pos; clearPath(e); }

void World::applyCommand(const Command& c) {
  if (c.player < 0 || c.player >= nPlayers || players[c.player].defeated || over) return;
  auto& P = players[c.player]; std::vector<Ent*> us; for (Id id : c.units) if (Ent* e = get(id); e && e->owner == c.player) us.push_back(e);
  auto units = [&](auto f) { for (Ent* e : us) if (!e->building && !e->lair) f(*e); };
  switch (c.type) {
    case CmdType::Move: case CmdType::AttackMove: {
      std::vector<Ent*> g; units([&](Ent& e) { g.push_back(&e); });
      V2 goal{std::clamp(c.pos.x, 300, W * ONE - 300), std::clamp(c.pos.y, 300, H * ONE - 300)}; Ord t = c.type == CmdType::Move ? Ord::Move : Ord::AttackMove;
      const int want = c.def >= 5 ? formTech(c.player, c.def - 4) + 1 : 0;
      if (P.ai && !c.queue) std::erase_if(g, [&](Ent* e) { return (!want || e->stance == want || !(def(*e).tags & defs->techs[size_t(want - 1)].form.tags)) && e->orders.size() == 1 && e->orders[0].type == t && len(e->orders[0].pos - goal) < 4 * ONE; });   // schon dorthin unterwegs: Reihen nicht ständig neu ordnen
      if (g.empty()) break;
      int64_t sx = 0, sy = 0; for (auto* e : g) { sx += e->pos.x; sy += e->pos.y; } V2 mid{int(sx / int64_t(g.size())), int(sy / int64_t(g.size()))}; V2 f = withLen(goal - mid, ONE); if (!f.x && !f.y) f = {0, ONE}; V2 r{-f.y, f.x};
      auto lat = [&](Ent* e) { V2 d = e->pos - mid; return (int64_t(d.x) * r.x + int64_t(d.y) * r.y); };
      std::stable_sort(g.begin(), g.end(), [&](Ent* a, Ent* b) { return stats(*a).range < stats(*b).range; });    // Nahkampf vorn
      int n = int(g.size()), cols = n <= 3 ? n : std::max(2, int(isqrt64(n * 2 - 1)) + 1); int maxR = 0, slow = INT_MAX; for (auto* e : g) { maxR = std::max(maxR, def(*e).radius); if (!(def(*e).tags & defs->tagBit("siege"))) slow = std::min(slow, stats(*e).speed); } int sp = maxR * 2 + 150;
      int form = c.def; if (form >= 1 && form <= 3 && players[c.player].age < 2) form = -1;   // Schlachtordnungen lernt ein Volk erst in der Zeit der Feldherren
      int ft = form == 5 || form == 6 ? formTech(c.player, form - 4) : -1; const Form* F = ft >= 0 ? &defs->techs[size_t(ft)].form : nullptr; int fit = 0; if (F) for (auto* e : g) fit += (def(*e).tags & F->tags) != 0; if (fit < 5) { F = nullptr; ft = -1; } if (form >= 5 && !F) form = 0; const bool wedge = form == 3 || (F && F->shape == 3);
      if (F) { std::stable_partition(g.begin(), g.end(), [&](Ent* e) { return (def(*e).tags & F->tags) != 0; }); if (F->shape == 0) sp = maxR * 2 + 60; else if (F->shape == 4) { sp = maxR * 2 + 330; cols = std::max(4, std::min(n, (n + 2) / 3)); } else if (F->shape == 1) { sp = maxR * 2 + 60; cols = std::max(4, std::min(n, (fit + 1) / 2)); } }
      if (form == 1) cols = std::max(2, std::min(n, std::max(6, (n + 1) / 2))); else if (form == 2) cols = n > 16 ? 3 : 2; else if (form == 4) sp = sp * 2 + 200; if (n < 3) form = std::min(form, 0);
      // Ab fünf Mann zieht eine Ordnung als Verband los. Wer mit demselben Ziel nachkommt, schließt hinten an.
      int sq = 0, back = 0; const bool army = n >= 5 && std::all_of(g.begin(), g.end(), [&](Ent* e) { return (def(*e).tags & defs->tagBit("military")) != 0; }); if (((form >= 1 && form != 4) || (form == 0 && c.def >= 0) || (c.def < 0 && !P.ai && t == Ord::AttackMove)) && (army || n < 5) && !c.queue) {
        for (size_t i = 0; i < squads.size() && !sq; i++) if (squads[i].on && squads[i].owner == c.player && squads[i].type == t && len(squads[i].goal - goal) < 4 * ONE && len(squads[i].pos - mid) < 10 * ONE) sq = int(i) + 1;
        if (sq) { for (auto& e : ents) if (e.alive && e.squad == sq && std::find(g.begin(), g.end(), &e) == g.end()) back = std::min(back, e.slot.y - sp); if (back < -14 * ONE) sq = 0; }
        else if (n >= 5) { Ent* near = g[0]; for (auto* e : g) if (len2(e->pos - mid) < len2(near->pos - mid)) near = e; V2 to = freeSpotNear(goal, c.player, 6); auto path = marchPath(c.player, near->pos, to);
          if (path.size() > 3) { for (size_t i = 0; i < squads.size() && !sq; i++) if (!squads[i].on) sq = int(i) + 1; if (!sq && squads.size() < 2000) { squads.emplace_back(); sq = int(squads.size()); }
            if (sq) { Squad& S = squads[size_t(sq - 1)]; S = Squad{}; S.on = true; S.owner = int8_t(c.player); S.type = t; S.pos = near->pos; S.goal = goal; S.path = std::move(path); S.face = withLen(S.path[std::min<size_t>(5, S.path.size() - 1)] - S.pos, ONE); if (!S.face.x && !S.face.y) S.face = f; S.speed = std::max(1, (slow == INT_MAX ? stats(*g[0]).speed : slow) * (F ? F->speed : 100) / 100 * 88 / 100); f = S.face; r = {-f.y, f.x}; } } } }
      std::vector<int> rows; for (int left = n, k = 0; left > 0; k++) { int m = std::min(left, wedge ? 2 * k + 1 : cols); rows.push_back(m); left -= m; }   // Keil: 1, 3, 5, …
      int done = 0; for (int row = 0; row < int(rows.size()); row++) { auto a = g.begin() + done, b = a + rows[size_t(row)]; done += rows[size_t(row)]; std::stable_sort(a, b, [&](Ent* p, Ent* q) { return lat(p) < lat(q); }); int m = int(b - a);
        for (int i = 0; i < m; i++) { Ent& e = **(a + i); int ox = (2 * i - m + 1) * sp / 2, oy = -row * sp; if (F && F->shape == 2) { int k = std::abs(2 * i - m + 1); oy += k * k * sp / std::max(3, m * 2); }   // Flügel ziehen vor, die Mitte hängt zurück
          if (F && F->shape == 4 && row % 2) ox += sp / 2;                                                        // Haufen auf Lücke
          V2 q{goal.x + int((int64_t(r.x) * ox + int64_t(f.x) * oy) / ONE), goal.y + int((int64_t(r.y) * ox + int64_t(f.y) * oy) / ONE)};
          if (n == 1) q = goal; uint32_t my = component(c.player, e.cx(), e.cy()); if (my && component(c.player, q.x / ONE, q.y / ONE) != my && component(c.player, goal.x / ONE, goal.y / ONE) == my) q = goal; else q = freeSpotNear(q, c.player, 6);
          e.hold = false; setOrder(e, {t, 0, q, -1}, c.queue); if (c.def >= 0 && n > 1 && slow < INT_MAX) e.pace = slow; if (F && !c.queue && (def(e).tags & F->tags)) e.stance = int16_t(ft + 1); if (sq && !(def(e).tags & defs->tagBit("siege"))) { e.squad = int16_t(sq); e.slot = {ox, oy + back}; e.pace = 0; } } }
      break; }
    case CmdType::Attack: { Ent* t = get(c.target); Node* n = node(c.target); units([&](Ent& e) { e.hold = false; if (t && hostile(c.player, t->owner) && stats(e).attack > 0) { if (t->building && !canHurt(def(e), def(*t))) return; auto keep = e.stance; setOrder(e, {Ord::Attack, c.target, t->pos, -1}, c.queue); e.stance = keep; } else if (n && n->type == NodeType::Deer && e.def == defs->villager) setOrder(e, {Ord::Gather, c.target, n->pos, -1}, c.queue); }); break; }
    case CmdType::Gather: { Node* n = node(c.target); Ent* f = get(c.target); if (f && !(f->building && f->owner == c.player && def(*f).food > 0)) f = nullptr; if (!n && !f) break;
      units([&](Ent& e) { if (stats(e).carry > 0) { setOrder(e, {Ord::Gather, c.target, n ? n->pos : f->pos, -1}, c.queue); if (f && !f->done) e.orders.back().type = Ord::Build; } else setOrder(e, {Ord::Move, 0, freeSpotNear(n ? n->pos : f->pos, c.player, 4), -1}, c.queue); }); break; }
    case CmdType::Build: { Ent* t = get(c.target); if (!t || t->owner != c.player) break; if (!t->building && !(def(*t).tags & defs->tagBit("siege"))) break; units([&](Ent& e) { if (mayBuild(e, t->def)) setOrder(e, {Ord::Build, c.target, t->pos, -1}, c.queue); }); break; }
    case CmdType::Deposit: { Ent* t = get(c.target); if (!t || t->owner != c.player || !t->building) break; units([&](Ent& e) { if (e.carry > 0) setOrder(e, {Ord::Deposit, c.target, t->pos, -1}, c.queue); }); break; }
    case CmdType::Place: {
      if (c.def < 0 || size_t(c.def) >= defs->defs.size() || !defs->defs[c.def].isBuilding || !available(c.player, c.def)) break;
      const Def& d = defs->defs[c.def]; int tx = c.pos.x, ty = c.pos.y, miss = 0; std::vector<Ent*> b; units([&](Ent& e) { if (mayBuild(e, c.def)) b.push_back(&e); }); if (b.empty()) break;
      if (!canPlace(c.player, c.def, tx, ty, c.rotated) || !bridgeAnchored(c.def, tx, ty, c.rotated)) { refuse(c.player, d.needs >= 0 && !supported(c.player, d.needs, tx, ty, c.rotated ? d.h : d.w, c.rotated ? d.w : d.h, d.needsRange, false) ? (d.name + " braucht " + defs->defs[d.needs].name + " in der Nähe").c_str() : "Hier kann nicht gebaut werden", {std::clamp(tx, 0, W - 1) * ONE, std::clamp(ty, 0, H - 1) * ONE}); break; }
      if (!canAfford(c.player, costOf(c.player, c.def), &miss)) { static const char* t[] = {"Nicht genug Nahrung", "Nicht genug Holz", "Nicht genug Gold", "Nicht genug Stein"}; refuse(c.player, t[miss]); break; }
      if (players[c.player].ai && d.line && !d.gate && !d.bridge && sealsOff(c.player, tx, ty, d.w, d.h)) break;   // die KI mauert sich nicht selbst ein
      if (ents.size() >= MAX_ENTS && freeSlots.empty()) break;
      pay(c.player, costOf(c.player, c.def)); int w = c.rotated ? d.h : d.w, h = c.rotated ? d.w : d.h;
      for (int y = ty; y < ty + h; y++) for (int x = tx; x < tx + w; x++) if (Ent* o = get(occ[idx(x, y)])) { if (o->guests || o->mount) releaseAll(*o); setTiles(*o, false); o->alive = false; freeSlots.push_back(o->id & 0xFFFF); }
      Ent& s = spawnBuilding(c.player, c.def, tx, ty, c.rotated, false); if (d.bridge && d.gate) ejectUnits(s); events.push_back({EvType::Placed, c.player, s.pos, s.id, c.def, 0, {}}); for (Ent* e : b) setOrder(*e, {Ord::Build, s.id, s.pos, -1}, c.queue); break; }
    case CmdType::Stop: units([&](Ent& e) { e.hold = false; setOrder(e, {}, false); }); break;
    case CmdType::Stance: units([&](Ent& e) { e.hold = false; e.zeal = int8_t(std::clamp(int(c.def), 0, 2)); if (e.zeal == 2) { e.target = 0; clearPath(e); } if (e.orders.empty()) e.anchor = e.pos; }); break;
    case CmdType::Patrol: {   // hin und her zwischen hier und dort; mit Umschalt kommen weitere Punkte dazu und die Runde schließt sich
      int64_t sx = 0, sy = 0, k = 0; units([&](Ent& e) { sx += e.pos.x; sy += e.pos.y; k++; }); if (!k) break; const V2 mid{int(sx / k), int(sy / k)}, to{std::clamp(c.pos.x, 300, W * ONE - 300), std::clamp(c.pos.y, 300, H * ONE - 300)};
      units([&](Ent& e) { if (stats(e).attack <= 0) return; V2 q = to + (e.pos - mid); if (len(e.pos - mid) > 5 * ONE) q = to; q = freeSpotNear({std::clamp(q.x, 300, W * ONE - 300), std::clamp(q.y, 300, H * ONE - 300)}, e.owner, 6); e.hold = false;
        if (c.queue && !e.orders.empty() && e.orders.back().type == Ord::Patrol) { if (e.orders.size() < 16) e.orders.push_back({Ord::Patrol, 0, q, -1}); return; } const V2 from = e.pos; setOrder(e, {Ord::Patrol, 0, q, -1}, c.queue); e.orders.push_back({Ord::Patrol, 0, from, -1}); }); break; }
    case CmdType::Hold: units([&](Ent& e) { setOrder(e, {}, false); e.hold = true; }); break;
    case CmdType::Train: { if (c.def < 0 || size_t(c.def) >= defs->defs.size()) break; const Def& d = defs->defs[c.def]; if (d.isBuilding || !available(c.player, c.def)) break; if (d.hero.on && hasHero(c.player)) { refuse(c.player, defs->rules.heroes > 1 ? "Mehr Helden folgen dir nicht" : "Nur ein Held zur selben Zeit"); break; }
      if (d.hero.on && tick < players[c.player].heroAt) { refuse(c.player, ("Neuer Held erst in " + std::to_string((players[c.player].heroAt - tick) / TPS + 1) + " s").c_str()); break; }
      Ent* b = nullptr; for (Ent* e : us) if (e->building && e->done && (e->def == d.trainAt || e->def == d.trainAlso) && e->queue.size() < 10 && (!b || e->queue.size() < b->queue.size())) b = e; if (!b) break;
      int miss = 0; if (!canAfford(c.player, costOf(c.player, c.def), &miss)) { static const char* t[] = {"Nicht genug Nahrung", "Nicht genug Holz", "Nicht genug Gold", "Nicht genug Stein"}; refuse(c.player, t[miss]); break; }
      pay(c.player, costOf(c.player, c.def)); b->queue.push_back({false, c.def, 0, d.time}); break; }
    case CmdType::Research: { if (c.def < 0 || size_t(c.def) >= defs->techs.size()) break; const Tech& t = defs->techs[c.def]; Ent* b = nullptr; for (Ent* e : us) if (e->building && e->done && e->def == t.at && e->queue.size() < 10 && (!b || e->queue.size() < b->queue.size())) b = e; if (!b) break;
      std::string why; if (!techAvailable(c.player, c.def, &why)) { refuse(c.player, why.c_str()); break; } int miss = 0; if (!canAfford(c.player, t.cost, &miss)) { static const char* m[] = {"Nicht genug Nahrung", "Nicht genug Holz", "Nicht genug Gold", "Nicht genug Stein"}; refuse(c.player, m[miss]); break; }
      pay(c.player, t.cost); P.techQueued[c.def] = 1; b->queue.push_back({true, c.def, 0, t.time}); break; }
    case CmdType::Cancel: { Ent* b = us.empty() ? nullptr : us[0]; size_t i = size_t(c.def); if (!b || !b->building || c.def < 0 || i >= b->queue.size()) break; QItem q = b->queue[i]; if (q.tech) P.techQueued[q.def] = 0; pay(c.player, q.tech ? defs->techs[q.def].cost : costOf(c.player, q.def), 1000); b->queue.erase(b->queue.begin() + std::ptrdiff_t(i)); break; }
    case CmdType::Rally: if (c.pos.x < 0 || c.pos.y < 0 || c.pos.x >= W * ONE || c.pos.y >= H * ONE) break; for (Ent* e : us) if (e->building) { if (c.target == e->id) e->rally = {}; else if (node(c.target)) e->rally = {Ord::Gather, c.target, node(c.target)->pos, -1}; else if (Ent* t = get(c.target); t && t->owner == c.player && t->building && def(*t).food > 0) e->rally = {Ord::Gather, c.target, t->pos, -1}; else e->rally = {Ord::Move, 0, c.pos, -1}; } break;
    case CmdType::Delete: for (Ent* e : us) if (e->alive) { if (e->building && !e->done && !e->cargo) pay(c.player, costOf(c.player, e->def), 1000 - int(int64_t(e->progress) / std::max(1, def(*e).time))); kill(*e, -1); } break;
    case CmdType::Trade: { int r = c.def & 3; bool buy = c.def >= NRES; if (c.def < 0 || c.def >= 2 * NRES || r == GOLD || !canTrade(c.player)) break; int g = tradeGold(r, buy);
      if (buy ? P.have(GOLD) < g : P.have(r) < 100) { refuse(c.player, buy ? "Nicht genug Gold" : "Nicht genug zum Verkaufen"); break; }
      P.res[GOLD] += (buy ? -g : g) * 1000; P.res[r] += buy ? 100000 : -100000; price[r] = std::clamp(price[r] + (buy ? 30 : -30), 200, 4000); events.push_back({EvType::Deposit, c.player, P.start, 0, -1, GOLD, {}}); break; }
    case CmdType::Resign: P.defeated = true; P.defeatedAt = tick; for (auto& e : ents) if (e.alive && e.owner == c.player) kill(e, -1); events.push_back({EvType::Defeated, c.player, P.start, 0, -1, 1, {}}); checkVictory(); break;
    case CmdType::Cheat: applyCheat(c.player, c.def); break;
    case CmdType::Shelter: { Ent* b = get(c.target); if (!b || b->owner != c.player || !b->building || !b->done || (!roomOf(*b) && !def(*b).mounts)) break; int deck = def(*b).mounts - b->mount; uint32_t post = guardOf(*b); int room = roomOf(*b) - b->guests; if (post && defs->factions[players[b->owner].faction].wallPosts) room = 40;   // die Übrigen verteilen sich auf die Mauer daneben
      units([&](Ent& e) { if (int m = post || e.inside ? 0 : def(*b).mounts ? mountOf(e) : 0) { if (m > deck) return; deck -= m; setOrder(e, {Ord::Shelter, b->id, b->pos, -1}, c.queue); return; }
        if ((post ? !(def(e).tags & post) : e.def != defs->villager) || e.inside || room-- <= 0) return; setOrder(e, {Ord::Shelter, b->id, b->pos, -1}, c.queue); }); break; }
    case CmdType::Ability: for (Ent* e : us) { if (e->building) { if (c.def >= 0) { bless(*e, c.def); break; } continue; } auto& h = def(*e).hero; if (e->building || !h.on || tick < e->readyAt || h.heal <= 0) continue; if (!healCall(*e)) refuse(c.player, "Niemand in der Nähe ist verletzt"); } break;
    case CmdType::Explore: { uint32_t t = defs->tagBit("scout"); units([&](Ent& e) { if (def(e).tags & t) { e.hold = false; setOrder(e, {Ord::Explore, 0, e.pos, -1}, c.queue); } }); break; }
    case CmdType::Pack: for (Ent* e : us) { if (!e->building) continue; if (mayPack(*e)) pack(*e); else if (e->done && def(*e).packs && defs->factions[size_t(P.faction)].wagon >= 0) refuse(c.player, "Unter Beschuss oder im Feuer lässt sich nichts verladen", e->pos); } break;
    case CmdType::Settle: units([&](Ent& e) {   // pos = Kachel wie bei Place; mehrere Wagen suchen sich beim Ankommen selbst Platz
      if (!e.cargo) return; const Def& b = defs->defs[size_t(e.cargo - 1)]; if (c.pos.x < 1 || c.pos.y < 1 || c.pos.x + b.w >= W || c.pos.y + b.h >= H) return; setOrder(e, {Ord::Settle, 0, {c.pos.x * ONE + b.w * ONE / 2, c.pos.y * ONE + b.h * ONE / 2}, -1}, c.queue); }); break;
    case CmdType::Release: for (Id i : c.units) if (Ent* b = get(i); b && b->owner == c.player && b->building && (c.def == 1 ? b->mount : b->guests)) releaseAll(*b, c.def == 1 ? 2 : 1); break;
    case CmdType::Arm: case CmdType::Disarm: {   // Dorfbewohner greifen zu den Waffen oder kehren an ihre alte Arbeit zurück
      bool arm = c.type == CmdType::Arm; units([&](Ent& e) { int k = def(e).arms; if (k < 0 || (e.def == defs->villager) != arm) return; if (arm) { int miss = 0; if (!available(c.player, k)) { refuse(c.player, ("Benötigt " + lockReason(c.player, k)).c_str(), e.pos); return; } if (!canAfford(c.player, costOf(c.player, k), &miss)) { refuse(c.player, "Nicht genug Rohstoffe für Waffen", e.pos); return; } pay(c.player, costOf(c.player, k)); }
        int64_t hp = e.hp; int was = maxHp(e); e.def = int16_t(k); e.hp = std::max(1, int(hp * maxHp(e) / std::max(1, was))); e.cooldown = 0; e.hold = false; setOrder(e, {}, false); if (!arm && e.workPos.x) setOrder(e, {Ord::Gather, 0, e.workPos, -1}, false); events.push_back({EvType::Work, e.owner, e.pos, e.id, e.def, arm ? 12 : 10, {}}); }); break; }
  }
}

// ---------------------------------------------------------------- Verbände
V2 World::squadSpot(const Squad& s, const Ent& e, int* room) const {   // room: so genau muss der Platz getroffen werden, an Engstellen großzügiger
  const V2 r{-s.face.y, s.face.x}; auto at = [&](int x, int y) { return V2{s.pos.x + int((int64_t(r.x) * x + int64_t(s.face.x) * y) / ONE), s.pos.y + int((int64_t(r.y) * x + int64_t(s.face.y) * y) / ONE)}; };
  // An Engstellen rückt der Verband zusammen: erst halbe, dann viertel Breite, zuletzt auf den Punkt selbst
  for (int k : {1, 2, 4}) { V2 q = at(e.slot.x / k, e.slot.y); if (passable(q.x / ONE, q.y / ONE, e.owner) && clearLine(*this, s.pos, q, e.owner)) { if (room) *room = k == 1 ? 90 : k * 200; return q; } } if (room) *room = 1800; return s.pos;
}
void World::tickSquads() {
  if (squads.empty()) return; struct Sum { int n = 0, late = 0, busy = 0; }; std::vector<Sum> sum(squads.size());
  for (auto& e : ents) if (e.alive && e.squad) { auto& S = squads[size_t(e.squad - 1)]; if (!S.on || S.owner != e.owner || e.orders.empty() || e.orders[0].type != S.type) { e.squad = 0; continue; } int d = len(squadSpot(S, e) - e.pos); if (d > 12 * ONE && !e.target && S.wait > 8 * TPS) { e.squad = 0; continue; } auto& q = sum[size_t(e.squad - 1)]; q.n++; if (e.target && tick - e.swingAt < 4 * TPS) q.busy++; else if (e.target) {} else if (d > ONE * 5 / 2) q.late++; }
  for (size_t i = 0; i < squads.size(); i++) { auto& S = squads[i]; if (!S.on) continue; auto& q = sum[i]; S.count = q.n; if (q.n < 3 || S.rest > 3 * TPS) { S.on = false; S.path.clear(); continue; }
    // Die Spitze wartet auf Nachzügler, und im Gefecht bleibt der Rest geschlossen stehen
    S.halt = q.busy * 4 > q.n || (q.late * 4 > q.n && S.wait < 14 * TPS); if (S.halt) { if (++S.wait > 15 * TPS && (q.busy * 4 <= q.n || S.type == Ord::AttackMove)) {   /* langes Gefecht: die hinteren Reihen greifen einzeln ein, statt zu warten */ S.on = false; S.path.clear(); } continue; } S.wait = std::max(0, S.wait - 2);
    if (S.at >= int(S.path.size())) { S.rest++; continue; }
    while (S.at + 1 < int(S.path.size()) && len(S.path[size_t(S.at + 1)] - S.pos) < 5 * ONE && clearLine(*this, S.pos, S.path[size_t(S.at + 1)], S.owner)) S.at++;
    V2 d = S.path[size_t(S.at)] - S.pos; int L = len(d); if (L <= S.speed) { S.pos = S.path[size_t(S.at)]; S.at++; } else S.pos = S.pos + withLen(d, S.speed);
    if (L > 40) { V2 w = withLen(d, ONE), k{S.face.x * 11 + w.x, S.face.y * 11 + w.y}; if (k.x || k.y) S.face = withLen(k, ONE); } }   // langsam einschwenken
}
// Hält die Einheit an ihrem Platz. false = kein Verband (mehr), dann geht sie allein weiter.
bool World::squadStep(Ent& e) {
  auto& S = squads[size_t(e.squad - 1)]; if (!S.on) { if (S.at >= int(S.path.size()) && S.count >= 3) nextOrder(e); e.squad = 0; return e.orders.empty(); }
  int room = 90; V2 q = squadSpot(S, e, &room); int L = len(q - e.pos); if (S.halt) room = std::max(room, 500); if (L < room) { clearPath(e); e.stuck = 0; e.pace = 0; if (!S.halt && !S.rest) { V2 k{e.dir.x * 3 + S.face.x, e.dir.y * 3 + S.face.y}; if (len(k) > ONE / 2) e.dir = withLen(k, ONE); if (room <= 90) e.act = Act::Walk; } return true; }
  // Wer seinem Platz voraus ist, bleibt stehen und lässt den Verband herankommen, statt kehrtzumachen
  { V2 d = q - e.pos; int64_t ahead = int64_t(d.x) * S.face.x + int64_t(d.y) * S.face.y; if (ahead < 0 && L < 4 * ONE && !S.halt && !S.rest) { clearPath(e); e.stuck = 0; e.dir = S.face; return true; } }
  const V2 was = e.dir; if (L < 5 * ONE && clearLine(*this, e.pos, q, e.owner, !rides(e))) { clearPath(e); e.path.assign(1, q); e.pace = L < ONE / 2 ? std::max(12, std::max(L / 6, S.speed * 5 / 4)) : 0; advance(e); V2 aim = L < ONE ? S.face : e.dir, k{was.x * 3 + aim.x, was.y * 3 + aim.y}; e.dir = len(k) > ONE / 2 ? withLen(k, ONE) : aim; clearPath(e); e.pace = 0; }
  else { e.pace = 0; goTo(e, 0, q, 300); }
  return true;
}

// ---------------------------------------------------------------- Bewegung
bool World::advance(Ent& e) {                       // true = Weg zu Ende
  if (e.pathIdx >= int(e.path.size())) return true;
  int sp = stats(e).speed; if (e.pace > 0 && !e.target) sp = std::min(sp, e.pace); if (haste >> e.owner & 1 && (def(e).tags & defs->tagBit("military")) && !(def(e).tags & defs->tagBit("siege"))) sp = sp * 120 / 100;   // das Leuchtfeuer ruft
  if (tick < e.fresh) sp = sp * 6 / 5;   // Pferdewechsel an der Örtöö
  if (!e.orders.empty() && e.orders[0].type == Ord::Move && e.attackedAt > 0 && tick - e.attackedAt < 4 * TPS && !(def(e).tags & defs->tagBit("siege"))) sp = std::max(sp, stats(e).speed) * 115 / 100;   // wer unter Beschuss abzieht, rennt
  // Furten bremsen, die eigene Brücke hat festen Belag und bringt zügig hinüber
  if (auto* B = blessed(e.owner); B && (def(e).tags & defs->tagBit("military"))) sp = sp * B->speed / 100; if (int k = defs->factions[size_t(players[e.owner].faction)].greenwood; k && (def(e).tags & (defs->tagBit("infantry") | defs->tagBit("archer"))) && thicket(e.cx(), e.cy())) sp = sp * (100 + k) / 100;
  if (auto* F = form(e)) sp = sp * F->speed / 100; if (auto* A = aura(e)) sp = sp * A->speed / 100; sp = sp * sky().speed / 1000; if (int k = defs->factions[players[e.owner].faction].thicket; k && (def(e).tags & defs->tagBit("cavalry")) && thicket(e.cx(), e.cy())) sp = sp * (100 - k) / 100; { int here = idx(e.cx(), e.cy()); const bool heavy = (def(e).tags & (defs->tagBit("cavalry") | defs->tagBit("siege"))) != 0; if (terrain[here] == FORD && !occ[here]) sp = sp * 6 / 10; else if (terrain[here] == MARSH && !occ[here]) sp = sp * (rides(e) ? 85 : 55) / 100; else if (terrain[here] == SCREE && heavy) sp = sp * 75 / 100; else if (occ[here]) if (const Ent* b = get(occ[here]); b && b->done && def(*b).bridge && !hostile(e.owner, b->owner)) sp = sp * 5 / 4; } V2 d = e.path[e.pathIdx] - e.pos; { V2 ahead = e.pos + withLen(d, ONE); int up = heightAt(ahead) - heightAt(e.pos); if (up > 1) sp = sp * (1000 - std::min(280, up * 45)) / 1000; }   // bergauf langsamer
  int L = len(d); e.act = Act::Walk;
  if (L < ONE * 3 / 4 && L > sp && e.pathIdx + 1 < int(e.path.size()) && clearLine(*this, e.pos, e.path[e.pathIdx + 1], e.owner, !rides(e))) { e.pathIdx++; d = e.path[e.pathIdx] - e.pos; L = len(d); }   // Wegpunkt im Gedränge knapp verfehlt: weiter statt darum herum kreisen
  while (L <= sp && e.pathIdx + 1 < int(e.path.size())) { e.pathIdx++; d = e.path[e.pathIdx] - e.pos; L = len(d); }
  bool last = L <= sp; V2 m = last ? d : withLen(d, sp); V2 np = e.pos + m; if (L > 20) e.dir = withLen(d, ONE);
  bool inside = !passable(e.cx(), e.cy(), e.owner);
  if (!inside && !walkable(e, np.x / ONE, np.y / ONE)) {   // etwas wurde in den Weg gebaut
    if (walkable(e, np.x / ONE, e.cy()) && std::abs(m.x) > 8) np.y = e.pos.y; else if (walkable(e, e.cx(), np.y / ONE) && std::abs(m.y) > 8) np.x = e.pos.x; else { V2 c{e.cx() * ONE + ONE / 2, e.cy() * ONE + ONE / 2}, k = c - e.pos; e.pos = len(k) <= sp ? c : e.pos + withLen(k, sp); e.path.clear(); e.pathIdx = 0; e.pathGoal = {-1, -1}; return false; }   // an einer Ecke hängen geblieben: zur Kachelmitte rücken und neu planen
  }
  e.pos = np; if (last) { e.pathIdx++; return e.pathIdx >= int(e.path.size()); } return false;
}
bool World::goTo(Ent& e, Id target, V2 pos, int range) {
  int d = target ? distTo(e, target) : len(pos - e.pos);
  if (d <= range) { e.path.clear(); e.pathIdx = 0; e.wantPath = false; e.pathGoal = {-1, -1}; e.stuck = 0; return true; }
  V2 goal = target ? targetPos(target) : pos; bool moved = e.pathTarget != target || e.pathGoal.x < 0 || len2(goal - e.pathGoal) > int64_t(ONE) * ONE;
  if (moved && !e.wantPath && (e.path.empty() || e.pathTarget != target || (tick + int(e.id & 7)) % 8 == 0 || e.pathGoal.x < 0)) requestPath(e, target, goal, range);
  if (e.wantPath && e.path.empty()) return false;
  bool end = advance(e);
  if (end && !e.wantPath && !e.pathPartial) { int nd = target ? distTo(e, target) : len(pos - e.pos); if (nd > range && (tick + int(e.id & 3)) % 4 == 0) requestPath(e, target, goal, range); }
  return false;
}
template <class F> void World::nearby(V2 p, int r, F&& f) const {
  int C = 2 * ONE, x0 = std::max(0, (p.x - r) / C), x1 = std::min(gridW - 1, (p.x + r) / C), y0 = std::max(0, (p.y - r) / C), y1 = std::min(gridW - 1, (p.y + r) / C);
  for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) for (int k = gridStart[y * gridW + x]; k < gridStart[y * gridW + x + 1]; k++) { const Ent& o = ents[gridItems[k]]; if (o.alive) f(o, gridItems[k]); }
}
void World::buildGrid() {
  gridW = (std::max(W, H) + 1) / 2 + 1; gridStart.assign(size_t(gridW) * gridW + 1, 0); auto cell = [&](const Ent& e) { return (e.pos.y / (2 * ONE)) * gridW + e.pos.x / (2 * ONE); }; int n = 0;
  for (auto& e : ents) if (e.alive && !e.building && !e.inside) { gridStart[cell(e) + 1]++; n++; } for (size_t i = 1; i < gridStart.size(); i++) gridStart[i] += gridStart[i - 1];
  gridItems.resize(n); std::vector<int> at(gridStart.begin(), gridStart.end() - 1); for (size_t i = 0; i < ents.size(); i++) if (ents[i].alive && !ents[i].building && !ents[i].inside) gridItems[at[cell(ents[i])]++] = int(i);
}
void World::separate() {
  auto ghost = [&](const Ent& e) { return !e.orders.empty() && (e.orders[0].type == Ord::Gather || e.orders[0].type == Ord::Build || e.orders[0].type == Ord::Deposit); };
  for (size_t i = 0; i < ents.size(); i++) { Ent& a = ents[i]; if (!a.alive || a.building || a.inside || ghost(a)) continue; int ra = def(a).radius;
    nearby(a.pos, ra + 450, [&](const Ent& bc, int j) { if (size_t(j) <= i) return; Ent& b = ents[j]; if (ghost(b)) return; int R = ra + def(b).radius; V2 d = b.pos - a.pos; int64_t l2 = len2(d); if (l2 >= int64_t(R) * R) return; (void)bc;
      int L = int(isqrt64(l2)); if (L < 8) { d = {int(a.id * 37 % 200) - 100, int(b.id * 53 % 200) - 99}; L = std::max(1, len(d)); }
      bool ma = a.act == Act::Walk, mb = b.act == Act::Walk; int wa = a.act == Act::Attack || a.hold ? 15 : 100, wb = b.act == Act::Attack || b.hold ? 15 : 100; if (hostile(a.owner, b.owner)) { wa = ma ? 100 : 20; wb = mb ? 100 : 20; }
      int push = std::min(R - L < 0 ? 0 : (R - L) / 2 + 4, 70); V2 n{int(int64_t(d.x) * push / L), int(int64_t(d.y) * push / L)}; V2 t{-n.y / 2, n.x / 2}; if (!(ma || mb) || (ma && mb && int64_t(a.dir.x) * b.dir.x + int64_t(a.dir.y) * b.dir.y > -int64_t(ONE) * ONE / 4) || (ma && mb && a.pathGoal.x >= 0 && len2(a.pathGoal - b.pathGoal) < int64_t(ONE) * ONE * 2)) t = {0, 0};   // seitlich ausweichen nur bei Gegenverkehr, sonst drehen sich Marschreihen umeinander
      auto mv = [&](Ent& e, V2 v, int w, int o) { V2 q{e.pos.x + v.x * 2 * w / (w + o), e.pos.y + v.y * 2 * w / (w + o)}; if (walkable(e, q.x / ONE, q.y / ONE) && (!mire(q.x / ONE, q.y / ONE) || mire(e.cx(), e.cy()))) e.pos = q; };
      mv(a, V2{0, 0} - n - (ma ? t : V2{}), wa, wb); mv(b, n + (mb ? t : V2{}), wb, wa); }); }
}

// ---------------------------------------------------------------- Kampf
Id World::acquire(const Ent& e, int tiles, bool buildings) const {
  Id best = 0; int64_t bd = int64_t(tiles) * ONE * tiles * ONE; const Def& d = def(e); int64_t mn = int64_t(d.minRange) * d.minRange;
  bool shot = d.proj == ProjKind::Arrow && (e.building || e.inside); int own = shot ? rangeOf(e) + (e.building ? std::max(e.w, e.h) * ONE / 2 : postReach(e)) : 0; if (shot) { tiles = (own + WIND_REACH) / ONE + 1; bd = int64_t(tiles) * ONE * tiles * ONE * 3; }
  if (!d.preferBuildings) nearby(e.pos, tiles * ONE, [&](const Ent& o, int) { if (!hostile(e.owner, o.owner) || (shot && len(o.pos - e.pos) > own + windReach(e, o.pos)) || o.id == e.skip || !sees(e.owner, o)) return; int64_t l = len2(o.pos - e.pos); if (l < mn) return; if (!e.building && !(defs->defs[o.def].tags & defs->tagBit("military"))) l = l * 5 / 2; if (l < bd) { bd = l; best = o.id; } });
  if (best || !buildings) return best;
  uint32_t wall = defs->tagBit("wall"), farm = defs->tagBit("farmland"), bridge = defs->tagBit("bridge"); bool part = e.pathPartial;
  for (auto& o : ents) if (o.alive && o.building && o.id != e.skip && hostile(e.owner, o.owner) && (o.seenBy >> e.owner & 1)) { uint32_t t = defs->defs[o.def].tags; int64_t l = distTo(e, o.id); l *= l; if (t & bridge) continue; if (!canHurt(d, defs->defs[o.def])) continue; if (t & wall) { if (!part) continue; } else if (t & farm) l *= 4; else if (part) l *= 9; if (l < bd) { bd = l; best = o.id; } }
  return best;
}
void World::fire(Ent& e, Id target) {
  const Def& d = def(e); const Stats& s = stats(e); auto* F = form(e); int atk = F ? s.attack * F->attack / 100 : s.attack; if (int k = veteran(e)) atk += std::max(k, atk * k / 10); if (auto* A = aura(e)) atk = (atk * A->attack + 50) / 100; if (auto* B = blessed(e.owner); B && !e.building) atk = (atk * B->attack + 50) / 100; e.cooldown = F ? s.reload * F->reload / 100 : s.reload; e.swingAt = tick; V2 tp = targetPos(target);
  if (Ent* t = get(target); t && t->building) tp = {std::clamp(e.pos.x, t->tx * ONE + 200, (t->tx + t->w) * ONE - 200), std::clamp(e.pos.y, t->ty * ONE + 200, (t->ty + t->h) * ONE - 200)};
  if (d.proj != ProjKind::None) { Proj p; p.kind = d.proj; p.from = p.pos = e.pos; p.to = tp; p.target = d.splash ? 0 : target; p.src = e.id; p.owner = e.owner; p.def = e.def; p.attack = atk; p.pct = hillBonus(e.pos, tp); if (p.kind == ProjKind::Arrow) p.pct = p.pct * (100 + windAlong(e.pos, tp) * 20 / ONE) / 100; if (d.fire && fireOk()) { p.fire = true; p.attack += d.fire; } int v = d.proj == ProjKind::Arrow ? 620 : 380; p.total = std::max(3, len(tp - e.pos) / v); projs.push_back(p); events.push_back({EvType::Shoot, e.owner, e.pos, e.id, e.def, int(d.proj), {}}); }
  else if (Ent* t = get(target)) { events.push_back({EvType::Hit, e.owner, tp, e.id, e.def, t->building ? 1 : 0, {}}); hits.push_back({t->id, e.id, e.owner, e.def, atk, hillBonus(e.pos, tp)}); }
}
void World::damage(Ent& v, int atk, const Def& src, int owner, Id srcId, int pct) {
  if (!v.alive || v.inside) return;
  const Def& d = def(v); const Stats& s = stats(v); int arm = src.dmg == PIERCE ? s.armorP : src.dmg == MELEE ? s.armorM : v.building ? 0 : s.armorM; if (auto* A = aura(v); A && src.dmg != SIEGE) arm += A->armor; int dmg = std::max(1, atk - arm); for (auto& b : src.bonus) if (d.tags & b.tag) dmg += b.dmg;
  if (v.building && !canHurt(src, d)) return;                 // Pfeile und Klingen prallen an Mauern ab
  if (auto* F = form(v); F && src.dmg != SIEGE) dmg = std::max(1, dmg * (src.dmg == PIERCE ? F->pierce : F->melee) / 100);
  int loss = owner >= 0 && players[owner].cheat(CH_KILL) ? v.hp : dmg * pct; if (players[v.owner].cheat(CH_GOD)) loss = 0;
  if (int k = veteran(v)) loss = loss * (100 - 8 * k) / 100;
  v.hp -= loss; v.attacker = srcId; if (tick - v.attackedAt > 160) events.push_back({EvType::UnderAttack, v.owner, v.pos, v.id, v.def, v.building, {}}); v.attackedAt = tick;
  if (v.building && owner >= 0 && fireOk()) if (int t = defs->factions[players[owner].faction].torch; t && (src.tags & defs->tagBit("infantry"))) { v.burn = std::max(v.burn, t * TPS); v.burnBy = int8_t(owner); }   // Brandschatzung
  if (v.hp <= 0) { if (tally) { Ent* a = get(srcId); (*tally)[players[size_t(v.owner)].faction << 20 | (a ? a->def + 1 : 0) << 10 | v.def]++; } if (Ent* a = get(srcId); a && !a->building && !v.building && a->id != v.id && (def(*a).tags & defs->tagBit("military")) && a->kills < 1000) { int k = veteran(*a); a->kills = int16_t(a->kills + 1); if (veteran(*a) > k) events.push_back({EvType::Promoted, a->owner, a->pos, a->id, a->def, veteran(*a), {}}); } kill(v, owner); }
}
void World::bless(Ent& t, int nr) {                // Stufentempel: Gunst gegen einen befristeten Segen für das ganze Volk
  auto& P = players[size_t(t.owner)]; auto& B = defs->factions[size_t(P.faction)].blessings; if (!t.building || !t.done || def(t).heal <= 0 || nr < 0 || size_t(nr) >= B.size()) return;
  if (blessed(t.owner)) { refuse(t.owner, "Es wirkt noch ein Segen"); return; } if (P.favor < B[size_t(nr)].cost) { refuse(t.owner, "Nicht genug Gunst"); return; }
  P.favor -= B[size_t(nr)].cost; P.blessing = nr; P.blessedUntil = tick + B[size_t(nr)].time; events.push_back({EvType::Blessed, t.owner, t.pos, t.id, t.def, nr, {}});
}
void World::kill(Ent& e, int by) {
  if (!e.alive) return;
  auto& P = players[e.owner]; const Def& d = def(e);
  unpost(e);
  if (e.building) { setTiles(e, false); if (e.guests || e.mount) releaseAll(e); if (d.bridge) ejectUnits(e); for (auto& q : e.queue) if (q.tech) P.techQueued[q.def] = 0; events.push_back({EvType::BuildingDestroyed, e.owner, e.pos, e.id, e.def, e.w * 16 + e.h, {}});
    for (int p = 0; p < nPlayers; p++) if (p != e.owner && (e.seenBy >> p & 1) && !visibleEnt(p, e)) players[p].ghosts.push_back({e.def, e.owner, e.tx, e.ty, e.w, e.h}); }
  else if (d.hero.on) P.heroAt = tick + d.hero.respawn;
  if (!e.building) events.push_back({EvType::Death, e.owner, e.pos, e.id, e.def, int(std::atan2(double(e.dir.x), double(e.dir.y)) * 1000), {}});
  if (by >= 0 && by != e.owner) { auto& B = players[by]; if (e.building) { B.st.razed++; if (B.plunder && !(d.tags & defs->tagBit("wall"))) { int g = std::max(25, d.cost.total() * B.plunder / 100); B.res[GOLD] += g * 1000; events.push_back({EvType::Deposit, int8_t(by), e.pos, 0, -1, GOLD | g << 8, {}}); } } else { B.st.killed++; if (auto& F = defs->factions[size_t(B.faction)]; F.favor && (d.tags & defs->tagBit("military"))) B.favor = std::min(F.favorMax, B.favor + std::max(1, d.cost.total() * F.favor / 100)); if (int l = defs->factions[B.faction].loot) { int g = d.cost.total() * l / 100; if (g > 0) { B.res[GOLD] += g * 1000; events.push_back({EvType::Deposit, int8_t(by), e.pos, 0, -1, GOLD | g << 8, {}}); } } } if (!e.building) P.st.lost++; }
  e.alive = false; freeSlots.push_back(e.id & 0xFFFF);
}
int World::formTech(int p, int slot) const { auto& P = players[p]; int best = -1; for (size_t i = 0; i < defs->techs.size(); i++) if (P.techs[i] && defs->techs[i].form.on && defs->techs[i].form.slot == slot && (best < 0 || defs->techs[i].age > defs->techs[size_t(best)].age) && (defs->techs[i].faction < 0 || defs->techs[i].faction == P.faction)) best = int(i); return best; }
bool World::doAttack(Ent& e, Id id) {                // false = Ziel verloren/unerreichbar
  Ent* t = get(id); if (!t || t->inside || !hostile(e.owner, t->owner)) return false;
  if (t->building ? !(t->seenBy >> e.owner & 1) : (t->building ? !visible(e.owner, t->cx(), t->cy()) : !sees(e.owner, *t))) return false;
  if (t->building && !canHurt(def(e), def(*t))) return false;
  const Def& d = def(e); int wr = rangeOf(e), range = wr > 0 ? std::max(ONE, wr + windReach(e, targetPos(id))) : t->building ? IN_REACH : d.radius + MELEE_REACH; int dist = distTo(e, id);
  if (d.minRange && dist < d.minRange && !t->building) return false;
  // Verfolgung hat ein Ende: Fußvolk lässt nach fünf Sekunden von Fliehenden ab, Reiter setzen doppelt so lange nach. Ein ausdrücklicher Angriffsbefehl gilt weiter.
  const bool runs = !t->building && t->act == Act::Walk && !t->orders.empty() && t->orders[0].type == Ord::Move;
  if (dist <= range || !runs) e.chase = std::max(0, e.chase - 1); else if (++e.chase > (d.tags & defs->tagBit("cavalry") ? 10 : 5) * TPS && (e.orders.empty() || e.orders[0].type == Ord::AttackMove)) { e.chase = 0; e.skip = id; return false; }
  if (dist <= range) { if (!e.path.empty() || e.wantPath) clearPath(e); e.stuck = 0; e.act = Act::Attack; V2 f = t->pos - e.pos; if (f.x || f.y) e.dir = withLen(f, ONE); if (e.cooldown <= 0) fire(e, id); return true; }
  if (e.hold) return false;
  goTo(e, id, {}, range);
  if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) return false;
  return true;
}

// ---------------------------------------------------------------- Arbeit
void World::deposit(Ent& e) { if (e.carry <= 0) return; players[e.owner].res[e.carryType] += e.carry; players[e.owner].st.gathered[e.carryType] += e.carry; events.push_back({EvType::Deposit, e.owner, e.pos, e.id, -1, e.carryType | (e.carry / 1000) << 8, {}}); e.carry = 0; }
bool World::afterGather(Ent& e, Order& o) {          // nächstes gleichartiges Vorkommen suchen
  int k = e.gatherKind; V2 at = e.workPos.x ? e.workPos : e.pos; Id n = 0;
  if (k == G_FARM) { int64_t bd = int64_t(12 * ONE) * 12 * ONE; for (auto& b : ents) if (b.alive && b.building && b.owner == e.owner && b.done && def(b).food > 0 && (def(b).needs < 0 || (b.served & 1))) { Ent* f = get(b.farmer); if (f && f != &e && !f->orders.empty() && f->orders[0].target == b.id) continue; int64_t d = len2(b.pos - at); if (d < bd && b.id != o.target) { bd = d; n = b.id; } } }
  else { n = nearestNode(e.owner, k, at, 13, true, e.skip, &e.pos); if (!n && (k == G_FOOD || k == G_HUNT)) n = nearestNode(e.owner, k == G_FOOD ? G_HUNT : G_FOOD, at, 10, true, e.skip, &e.pos); }
  if (!n) return false; o.target = n; o.pos = targetPos(n); clearPath(e); e.stuck = 0; if (Node* q = node(n)) q->gatherers++; return true;
}
void World::doGather(Ent& e, Order& o) {
  const Stats& s = stats(e); Node* n = node(o.target); Ent* f = get(o.target); if (f && (!f->building || f->owner != e.owner || def(*f).food <= 0)) f = nullptr;
  int kind = n ? nodeKind(n->type) : f ? int(G_FARM) : int(e.gatherKind); int rs = gatherRes(kind);
  if (e.carry >= s.carry && e.carryType == rs) e.returning = true;
  if (e.returning) { Id d = nearestDrop(e.owner, e.carryType, e.pos); if (!d || e.carry <= 0) { e.returning = false; if (!d) { nextOrder(e); return; } }
    else { if (goTo(e, d, {}, IN_REACH)) { deposit(e); e.returning = false; clearPath(e); if (e.orders.size() > 1) { nextOrder(e); return; } } else if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) nextOrder(e); return; } }
  if (!n && !f) { if (!afterGather(e, o)) { if (e.carry > 0) e.returning = true; else nextOrder(e); } return; }
  if (f) {
    if (!f->done) { o.type = Ord::Build; return; }
    if (def(*f).needs >= 0 && !(f->served & 1)) { e.gatherKind = G_FARM; if (e.carry > 0 && e.carryType == FOOD) { e.returning = true; return; } if (!afterGather(e, o)) { refuse(e.owner, (def(*f).name + " braucht " + defs->defs[def(*f).needs].name + " in der Nähe").c_str(), f->pos); nextOrder(e); } return; }
    Ent* w = get(f->farmer); if (w && w != &e && !w->orders.empty() && w->orders[0].type == Ord::Gather && w->orders[0].target == f->id) { e.gatherKind = G_FARM; e.workPos = f->pos; if (!afterGather(e, o)) nextOrder(e); return; }
    f->farmer = e.id; if (e.workNode != 1 || (tick + int(e.id)) % 130 == 0) { e.workNode = 1; e.workPos = {f->tx * ONE + rng.range(400, f->w * ONE - 400), f->ty * ONE + rng.range(400, f->h * ONE - 400)}; }
    if (!goTo(e, 0, e.workPos, 160)) { if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) nextOrder(e); return; }
  } else {
    e.workPos = n->pos;
    if (n->walking) { e.gatherKind = G_HUNT; if (e.carryType == FOOD && e.carry >= s.carry) { e.returning = true; return; }
      if (goTo(e, o.target, {}, 3 * ONE)) { e.act = Act::Hunt; e.dir = withLen(n->pos - e.pos, ONE); if (e.cooldown <= 0) { e.cooldown = 30; e.swingAt = tick; n->hp -= 4; n->timer = 40; n->dest = n->pos + withLen(n->pos - e.pos, 3 * ONE); events.push_back({EvType::Shoot, e.owner, e.pos, e.id, e.def, 9, {}}); Proj p; p.from = p.pos = e.pos; p.to = n->pos; p.owner = e.owner; p.def = e.def; p.attack = 0; p.total = std::max(3, len(n->pos - e.pos) / 620); projs.push_back(p); if (n->hp <= 0) { n->walking = false; n->tx = int16_t(n->pos.x / ONE); n->ty = int16_t(n->pos.y / ONE); } } }
      else if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) { if (!afterGather(e, o)) nextOrder(e); }
      return; }
    if (!goTo(e, o.target, {}, n->type == NodeType::Deer ? 1250 : IN_REACH)) { if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) { e.gatherKind = uint8_t(kind); e.skip = o.target; n->gatherers += 9; if (!afterGather(e, o)) nextOrder(e); } return; }
    e.dir = withLen(n->pos - e.pos, ONE); if (!e.dir.x && !e.dir.y) e.dir = {0, ONE};
  }
  // ernten
  if (e.carryType != rs) { e.carry = 0; e.carryType = uint8_t(rs); }
  e.gatherKind = uint8_t(kind); int amt = int(int64_t(s.gather[kind]) * players[e.owner].gatherBonus / 1000); if (auto* B = blessed(e.owner)) amt = amt * B->gather / 100; if (f) { amt = int(amt * def(*f).yield + .5) * sky().farm / 1000; amt = amt * soil(f->tx, f->ty, f->w, f->h) / 1000; if (auto* z = seasonDef()) amt = amt * z->farm[climate] / 1000; if (f->served & 2) amt = int(amt * def(*f).boostRate + .5); } static const Act acts[] = {Act::Pick, Act::Farm, Act::Pick, Act::Chop, Act::Mine, Act::Mine}; e.act = acts[kind];
  int& src = f ? f->food : n->amount;
  if (f && src <= 0) { e.act = Act::Idle; if ((tick + int(e.id)) % 10 == 0 && canAfford(e.owner, costOf(e.owner, f->def))) { pay(e.owner, costOf(e.owner, f->def)); f->food = def(*f).food * 1000; events.push_back({EvType::Regrow, e.owner, f->pos, f->id, f->def, 0, {}}); } else if (e.carry > 0) e.returning = true; return; }
  amt = std::min({amt, src, s.carry - e.carry}); src -= amt; e.carry += amt; if ((tick + int(e.id)) % 24 == 0) events.push_back({EvType::Work, e.owner, e.pos, e.id, e.def, kind, {}});
  if (n && n->amount <= 0) removeNode(int(o.target & ~NODE));
}
void World::startWork(Ent& b) { b.started = true; setTiles(b, true); if (!def(b).walkable) ejectUnits(b); }
void World::completeBuilding(Ent& b) { b.done = true; if (def(b).wonder && !over) { b.readyAt = tick + def(b).wonder; b.seenBy = 0xFF; events.push_back({EvType::Message, b.owner, b.pos, b.id, b.def, 0, players[size_t(b.owner)].name + " vollendet: " + def(b).name + "!"}); } if (b.cargo) b.hp = std::max(1, std::min(b.hp, int(int64_t(maxHp(b)) * b.cargo / 1000))); b.cargo = 0; b.progress = def(b).time * 1000; b.food = def(b).food * 1000; setTiles(b, true); serve(b); for (auto& o : ents) if (o.alive && o.building && o.owner == b.owner && (def(o).needs == b.def || def(o).boost == b.def)) serve(o); players[b.owner].st.built++; events.push_back({EvType::Completed, b.owner, b.pos, b.id, b.def, 0, {}}); }
bool World::mayPack(const Ent& b) const {
  return b.alive && b.building && b.done && def(b).packs && b.burn <= 0 && tick - b.attackedAt > 8 * TPS && defs->factions[size_t(players[b.owner].faction)].wagon >= 0;
}
void World::pack(Ent& b) {
  const Def& d = def(b); auto& P = players[b.owner]; int df = defs->factions[size_t(P.faction)].wagon, p = b.owner, k = b.def; int64_t hp = b.hp, mh = std::max(1, maxHp(b)); V2 pos = b.pos;
  if (b.guests || b.mount) releaseAll(b);
  for (auto& q : b.queue) { if (q.tech) P.techQueued[q.def] = 0; pay(p, q.tech ? defs->techs[q.def].cost : costOf(p, q.def), 1000); }
  setTiles(b, false); b.alive = false; freeSlots.push_back(b.id & 0xFFFF); for (auto& o : ents) if (o.alive && o.building && o.owner == p && (def(o).needs == k || def(o).boost == k)) serve(o);
  Ent& e = spawnUnit(p, df, pos); e.cargo = int16_t(k + 1); e.hp = std::max(1, int(maxHp(e) * hp / mh)); events.push_back({EvType::Work, int8_t(p), pos, e.id, int16_t(df), 12, {}});
}
void World::settle(Ent& e, V2 at) {
  if (e.building || e.cargo <= 0 || size_t(e.cargo) > defs->defs.size()) { nextOrder(e); return; }   // nur ein beladener Wagen kann siedeln
  int k = e.cargo - 1, p = e.owner; const Def& d = defs->defs[size_t(k)]; int tx = (at.x - d.w * ONE / 2) / ONE, ty = (at.y - d.h * ONE / 2) / ONE; int64_t hp = e.hp, mh = std::max(1, maxHp(e));
  auto fits = [&](int x, int y) { if (!canPlace(p, k, x, y, false) || !keepsOpen(k, x, y, false)) return false; for (int v = y; v < y + d.h; v++) for (int u = x; u < x + d.w; u++) if (occ[idx(u, v)]) return false; return true; };
  bool ok = false; for (int r = 0; r <= 5 && !ok; r++) for (int y = ty - r; y <= ty + r && !ok; y++) for (int x = tx - r; x <= tx + r && !ok; x++) if (std::max(std::abs(x - tx), std::abs(y - ty)) == r && fits(x, y)) { tx = x; ty = y; ok = true; }
  if (!ok) { refuse(p, "Hier ist kein Platz für das Lager", e.pos); nextOrder(e); return; }
  e.alive = false; freeSlots.push_back(e.id & 0xFFFF); Ent& b = spawnBuilding(p, k, tx, ty, false, false); b.cargo = int16_t(std::clamp(hp * 1000 / mh, int64_t(1), int64_t(1000))); b.hp = std::max(1, int(int64_t(b.hp) * b.cargo / 1000)); startWork(b); events.push_back({EvType::Placed, int8_t(p), b.pos, b.id, int16_t(k), 0, {}});
}
void World::doBuild(Ent& e, Order& o) {
  Ent* b = get(o.target); bool fin = !b || b->owner != e.owner || (b->done && b->hp >= maxHp(*b)), lost = false;
  if (!fin) {
    if (!goTo(e, b->id, {}, b->building ? IN_REACH : 700)) { if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) { fin = true; lost = true; } else return; }
    else { e.act = Act::Hammer; V2 f = b->pos - e.pos; if (f.x || f.y) e.dir = withLen(f, ONE); if (!b->started) startWork(*b); if ((tick + int(e.id)) % 20 == 0) events.push_back({EvType::Work, e.owner, e.pos, e.id, e.def, 10, {}});
      const Def& d = def(*b); int total = std::max(1, d.time) * 1000, mh = maxHp(*b); b->buildersNow++; int n = std::max(1, b->builders);
      if (!b->done) { int inc = int(int64_t(stats(e).build) * (n + 2) / (3 * n)); if (players[e.owner].cheat(CH_FAST)) inc = total; b->progress += inc; b->hp = std::min(mh, b->hp + int(int64_t(mh) * 9 / 10 * inc / total) + 1); if (b->progress >= total) completeBuilding(*b); }
      else { b->burn = std::max(0, b->burn - 6); int dh = std::max(1, int(int64_t(mh) * stats(e).build / total / 2)); dh = std::min(dh, mh - b->hp); auto& P = players[e.owner]; bool ok = true; int c[NRES]; Cost dc = costOf(e.owner, b->def); for (int r = 0; r < NRES; r++) { c[r] = int(int64_t(dc.r[r]) * 500 * dh / mh); if (dc.r[r] && !c[r]) c[r] = 1; if (P.res[r] < c[r]) ok = false; } if (!ok) { if (tick % 60 == 0) refuse(e.owner, "Zu wenig Rohstoffe für die Reparatur"); return; } for (int r = 0; r < NRES; r++) P.res[r] -= c[r]; b->hp += dh; }
      return; }
  }
  // fertig: sinnvoll weitermachen
  bool was = b && b->done && b->building && b->owner == e.owner; const Def* d = was ? &def(*b) : nullptr; Id bid = b ? b->id : 0; V2 bp = b ? b->pos : e.pos;
  if (e.orders.size() > 1) { nextOrder(e); return; }
  Id nb = 0; int64_t bd = int64_t(10 * ONE) * 10 * ONE; for (auto& k : ents) if (k.alive && k.building && !k.done && k.owner == e.owner && k.id != bid && mayBuild(e, k.def) && (!lost || reaches(e.owner, e.pos, k.id))) { int64_t l = len2(k.pos - e.pos); if (l < bd) { bd = l; nb = k.id; } }
  if (nb) { o.target = nb; clearPath(e); e.stuck = 0; return; }
  if (!stats(e).carry) { nextOrder(e); return; }      // Soldaten kehren in die Reihe zurück
  if (d && d->food > 0) { o = {Ord::Gather, bid, bp, -1}; e.gatherKind = G_FARM; clearPath(e); return; }
  if (d && d->drop) { static const int order[] = {G_WOOD, G_GOLD, G_STONE, G_FOOD, G_HUNT}; for (int k : order) if ((d->drop >> gatherRes(k) & 1) && d->drop != 15) if (Id n = nearestNode(e.owner, k, bp, 9, true)) { o = {Ord::Gather, n, targetPos(n), -1}; e.gatherKind = uint8_t(k); clearPath(e); return; } }
  nextOrder(e);
}

// ---------------------------------------------------------------- Einheiten und Gebäude
bool World::healCall(Ent& e) {                      // eigene und verbündete Truppen im Umkreis, der Held selbst eingeschlossen
  auto& h = def(e).hero; int n = 0; const int team = players[e.owner].team; auto mend = [&](Ent& o) { o.hp = std::min(maxHp(o), o.hp + h.heal * 100); o.burn = 0; n++; };
  nearby(e.pos, h.healRange, [&](const Ent& o, int k) { if (o.id == e.id || o.building || players[o.owner].team != team || len(o.pos - e.pos) > h.healRange || (def(o).tags & defs->tagBit("siege")) || o.hp >= maxHp(o)) return; mend(ents[size_t(k)]); });
  if (e.hp < maxHp(e)) mend(e); if (!n) return false; e.readyAt = tick + h.cooldown; events.push_back({EvType::Heal, e.owner, e.pos, e.id, e.def, h.healRange, {}}); return true;
}
// Zwischen Bäumen, Vorkommen und eigenen Gebäuden eingeschlossen: durchzwängen. Feindliche Mauern halten weiterhin fest.
bool World::unjam(Ent& e) {
  uint32_t my = component(e.owner, e.cx(), e.cy()); auto& cnt = compSize[e.owner]; if (my && cnt[my] > 40) return false;
  int64_t bd = INT64_MAX; V2 to{}; for (int y = e.cy() - 6; y <= e.cy() + 6; y++) for (int x = e.cx() - 6; x <= e.cx() + 6; x++) { if (!inMap(x, y)) continue; int i = idx(x, y); if (const Ent* b = get(occ[i]); b && hostile(b->owner, e.owner) && block[i]) return false;
    uint32_t c = component(e.owner, x, y); if (!c || c == my || cnt[c] <= 40) continue; V2 q{x * ONE + 512, y * ONE + 512}; int64_t d = len2(q - e.pos); if (d < bd) { bd = d; to = q; } }
  if (bd == INT64_MAX) return false; e.pos = to; clearPath(e); e.stuck = 0; return true;
}
void World::tickUnit(Ent& e) {
  const Stats& s = stats(e); const Def& d = def(e); if (e.cooldown > 0) e.cooldown--; if (s.regen && e.hp < s.hp * 100 && tick % 4 == 0) e.hp = std::min(s.hp * 100, e.hp + s.regen * 4 / TPS); if (tick % TPS == 0 && e.hp < s.hp * 100) if (auto* B = blessed(e.owner); B && B->mend) e.hp = std::min(s.hp * 100, e.hp + B->mend); if (veteran(e) == 2 && e.hp < s.hp * 100 && tick % TPS == 0) e.hp = std::min(s.hp * 100, e.hp + 50);
  bool walking = e.act == Act::Walk, still = e.act == Act::Idle; e.act = Act::Idle; int phase = (tick + int(e.id & 0xFFFF)); bool mil = d.tags & defs->tagBit("military"); bool scan = phase % 8 == 0;
  if (e.burn > 0) { if (e.inside || !sky().fire) e.burn = 0; else if (--e.burn % 5 == 0 && !players[e.owner].cheat(CH_GOD)) { e.hp -= (d.tags & defs->tagBit("siege") ? 100 : 40); if (e.hp <= 0) { kill(e, e.burnBy); return; } } }   // Holz brennt länger und heißer
  if (e.panicUntil) { if (panics(e) && !e.inside) { e.target = 0; if (!e.path.empty() && advance(e)) { e.path.clear(); e.pathIdx = 0; } return; } e.panicUntil = 0; clearPath(e); }
  if (const Ent* g = get(e.inside); g && posted(e)) {      // auf dem Tor: sicher, weiter Blick, zwei Kacheln mehr Reichweite
    if (tick % TPS == int(e.id % TPS)) e.hp = std::min(s.hp * 100, e.hp + 50); Ent* t = get(e.target); const int up = postReach(e); int reach = std::max(ONE, rangeOf(e) + up + (t ? windReach(e, t->pos) : 0));
    if (!t || t->inside || distTo(e, e.target) > reach || distTo(e, e.target) < d.minRange || (t->building ? !visible(e.owner, t->cx(), t->cy()) : !sees(e.owner, *t))) { e.target = 0; if (scan) e.target = acquire(e, (rangeOf(e) + up) / ONE, false); t = get(e.target); }
    if (t) { e.act = Act::Attack; e.dir = withLen(t->pos - e.pos, ONE); if (e.cooldown <= 0) fire(e, t->id); } return; }
  if (e.inside) { if (tick % TPS == int(e.id % TPS)) e.hp = std::min(s.hp * 100, e.hp + 100); return; }      // in Deckung: ausruhen
  if (phase % 40 == 0 && !e.orders.empty() && still && unjam(e)) return;
  // Sumpf: zu Fuß sinkt jeder ein, Reiter erst, wenn sie nicht mehr in Bewegung sind. Nach zwei Sekunden kostet es Leben
  if (phase % 20 == 0 && !e.inside) { if (!mire(e.cx(), e.cy()) || players[e.owner].cheat(CH_GOD)) e.sink = 0; else if (rides(e) && len(e.pos - e.lastPos) > s.speed * 8) e.sink = 0;
    else { e.sink = std::min(e.sink + 1, 100); if (!e.hold && (e.act != Act::Walk || rides(e)) && (e.orders.empty() || e.orders[0].type != Ord::Move)) { const V2 dry = freeSpotNear(e.pos, e.owner, 10); e.target = 0; clearPath(e); if (len(dry - e.pos) > 100 && e.orders.size() < 16) { e.anchor = dry; e.orders.insert(e.orders.begin(), Order{Ord::Move, 0, dry, -1}); } }
      if (e.sink == 2) { bool first = true; for (auto& u : ents) first &= !(u.alive && !u.building && u.owner == e.owner && u.id != e.id && u.sink > 1); if (first) refuse(e.owner, "Truppen versinken im Sumpf", e.pos); }
      if (e.sink > 2) { e.hp -= maxHp(e) / 10; if (e.hp <= 0) { kill(e, -1); return; } } } }
  if (phase % 20 == 0) { if (walking && !e.path.empty()) { const auto soil = terrain[size_t(idx(e.cx(), e.cy()))]; const int able = (e.pace > 0 ? std::min(s.speed, e.pace) : s.speed) * (soil == MARSH || soil == FORD || soil == SCREE ? 5 : 10) / 10; if (len(e.pos - e.lastPos) < able * 4) e.stuck++; else if (e.stuck > 0) e.stuck--; } e.lastPos = e.pos;
    if (e.stuck && !e.orders.empty()) { Order& o = e.orders[0]; bool near = (o.type == Ord::Move || o.type == Ord::AttackMove || o.type == Ord::Patrol) && len(o.pos - e.pos) < 2 * ONE + ONE / 2;
      if (!near && e.stuck >= 2 && (o.type == Ord::Move || o.type == Ord::AttackMove) && len(o.pos - e.pos) < 6 * ONE + ONE / 2) {   // Ein großes Heer hat nicht auf einem Punkt Platz: Wer im Gedränge der eigenen Leute mit freiem Blick aufs Ziel steht, ist da
        int pals = 0; for (auto& u : ents) if (u.alive && !u.building && !u.inside && u.id != e.id && u.owner == e.owner && len2(u.pos - e.pos) < int64_t(ONE) * ONE * 9 / 4) pals++; near = pals >= 6 && clearLine(*this, e.pos, o.pos, e.owner); }
      if (near && e.stuck >= 2) { patrolOn(e); return; } if (e.stuck == 3 || e.stuck == 6) { e.path.clear(); e.pathGoal = {-1, -1}; } if (e.stuck >= 10) { statStuck++; if (e.target) { e.target = 0; e.stuck = 0; } else { patrolOn(e); return; } } } else if (e.stuck >= 6) { e.target = 0; clearPath(e); e.stuck = 0; } }
  // Ein Held stirbt nicht sinnlos: schwer verwundet ruft er um Heilung, sonst löst er sich vom Feind und geht heim. Ausdrückliche Befehle gehen vor.
  const bool weak = d.hero.on && !e.hold && e.hp < maxHp(e) * 20 / 100;
  if (weak && phase % 10 == 0 && tick - e.attackedAt < 5 * TPS) {
    if (d.hero.heal > 0 && tick >= e.readyAt) healCall(e);
    else if (e.orders.empty() || e.orders[0].type == Ord::AttackMove) { V2 to = players[e.owner].start; int64_t bd = INT64_MAX; for (auto& b : ents) if (b.alive && b.building && b.done && b.owner == e.owner && (b.def == defs->towncenter || def(b).heal > 0)) if (int64_t l = len2(b.pos - e.pos); l < bd) { bd = l; to = b.pos; } if (len(to - e.pos) > 7 * ONE) { setOrder(e, {Ord::Move, 0, freeSpotNear(to + withLen(to - e.pos, 3 * ONE), e.owner, 8), -1}, false); return; } }
  }
  if (e.orders.empty()) {
    if (!mil) { Ent* a = get(e.attacker); if (a && !a->building && tick - e.attackedAt < 60 && distTo(e, a->id) < 2 * ONE) e.target = a->id; if (e.target && !doAttack(e, e.target)) { e.target = 0; clearPath(e); } if (e.target && distTo(e, e.target) > 4 * ONE) e.target = 0; return; }
    if (!e.target && !scan) return; if (e.zeal == 2 && !e.hold) { e.target = 0; return; }
    if (!e.target || (scan && phase % 32 == 0)) { Id t = acquire(e, e.hold ? std::max(1, s.range / ONE + 1) : weak ? 2 : e.zeal == 1 ? s.los + 3 : s.los, d.preferBuildings); if (t && !(e.hold && distTo(e, t) > std::max(s.range, 700))) { if (!e.target || !get(e.target) || get(e.target)->building || distTo(e, t) + ONE < distTo(e, e.target)) e.target = t; }
      if (!e.target && !e.hold) if (Ent* a = get(e.attacker); a && tick - e.attackedAt < 100 && hostile(e.owner, a->owner) && visible(e.owner, a->cx(), a->cy())) e.target = a->id; }
    if (e.zeal == 1 && !e.hold && !e.target) e.anchor = e.pos;   // Angriff bei Sichtweite: setzt nach und bleibt, wo der Kampf endet
    if (e.target) { if (len(e.pos - e.anchor) > (e.zeal == 1 ? 40 : 9) * ONE || !doAttack(e, e.target)) { e.target = 0; clearPath(e); if (!e.hold && e.zeal != 1 && len(e.pos - e.anchor) > 2 * ONE) { V2 a = e.anchor; e.orders.push_back({Ord::Move, 0, a, -1}); } } }
    return;
  }
  Order& o = e.orders[0];
  switch (o.type) {
    case Ord::Move:
      if (d.gallop && s.attack > 0 && e.cooldown <= 0 && phase % 4 == 0 && walking) if (Id t = acquire(e, s.range / ONE + 1, false); t && distTo(e, t) <= rangeOf(e)) { fire(e, t); e.cooldown = e.cooldown * 5 / 4; }   // Schuss aus dem Sattel
      if (e.squad && squadStep(e)) break;
      if (phase % 5 == 0 && len(o.pos - e.pos) < 3 * ONE) {   // Platz schon besetzt: danebenstehen genügt, statt endlos zu schieben
        bool taken = false; int R = d.radius + 90; nearby(e.pos, R + 450, [&](const Ent& q, int) { if (q.id != e.id && q.owner == e.owner && q.orders.empty() && len2(q.pos - e.pos) < int64_t(R + def(q).radius) * (R + def(q).radius) && len2(q.pos - o.pos) < len2(e.pos - o.pos)) taken = true; });
        if (taken) { nextOrder(e); break; } }
      if (goTo(e, 0, o.pos, 130) || (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size()))) nextOrder(e); break;
    case Ord::AttackMove: case Ord::Patrol: {
      if (scan && (!e.target || phase % 32 == 0)) { Id t = acquire(e, e.squad && s.range < 2 * ONE ? std::min(s.los, 4) : s.los, true); if (t && t != e.target) { Ent *a = get(t), *b = get(e.target); if (!b || (b->building && !a->building) || (a->building == b->building && distTo(e, t) + ONE < distTo(e, e.target))) { e.target = t; clearPath(e); } } }
      if (e.target) { if (!doAttack(e, e.target)) { bool p = e.pathPartial; if (p) e.skip = e.target; e.target = 0; clearPath(e); e.pathPartial = p; if (p) { Id t = acquire(e, s.los + 3, true); if (t) e.target = t; else patrolOn(e); } } break; }
      if (e.squad && squadStep(e)) break;
      if (goTo(e, 0, o.pos, 130)) patrolOn(e); else if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) { e.target = acquire(e, s.los + 3, true); if (!e.target) nextOrder(e); } break; }
    case Ord::Attack: if (!doAttack(e, o.target)) { bool blocked = get(o.target) && e.pathPartial; if (blocked) { Id t = acquire(e, s.los, true); if (t && t != o.target) { o = {Ord::AttackMove, 0, targetPos(o.target), -1}; e.target = t; clearPath(e); break; } } nextOrder(e); } break;
    case Ord::Gather: doGather(e, o); break;
    case Ord::Build: doBuild(e, o); break;
    case Ord::Shelter: { Ent* b = get(o.target); if (b && b->done && b->owner == e.owner && b->guests >= roomOf(*b) && guardOf(*b)) if (Id q = freePost(*b)) { o.target = q; b = get(q); o.pos = b->pos; clearPath(e); }
      if (!b || !b->done || b->owner != e.owner || !fits(e, *b)) { nextOrder(e); break; }
      if (goTo(e, b->id, {}, IN_REACH)) { if (e.carry > 0 && (def(*b).drop >> e.carryType & 1)) deposit(e); nextOrder(e); e.inside = b->id; e.pos = b->pos; const bool deck = mounted(e); if (deck && mountOf(e) < 3) e.pos.x += (b->mount == 0 ? 0 : b->mount == 1 ? -1 : 1) * 280; if (def(*b).gate && !deck) for (int k = 0; k < 3; k++) { int o = (k == 0 ? 0 : k == 1 ? -1 : 1) * 900; V2 q = b->pos + (b->w >= b->h ? V2{o, 0} : V2{0, o}); bool used = false; for (auto& x : ents) used |= x.alive && x.id != e.id && x.inside == b->id && x.pos.x == q.x && x.pos.y == q.y; if (!used) { e.pos = q; break; } }
        if (deck) { b->mount += mountOf(e); b->engines += mountOf(e) > 2; } else b->guests++; e.anchor = e.lastPos = e.pos; e.hold = false; } else if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) nextOrder(e); break; }
    case Ord::Settle: if (goTo(e, 0, o.pos, 3 * ONE / 2)) { settle(e, o.pos); return; } if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) { refuse(e.owner, "Der Wagen kommt dort nicht hin", e.pos); nextOrder(e); } break;
    case Ord::Explore: {                              // selbstständig erkunden: nächstes unbekanntes, erreichbares Stück; Feinden ausweichen
      bool there = goTo(e, 0, o.pos, ONE) || (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())); if (!there && !(phase % 20 == 0 && explored(e.owner, o.pos.x / ONE, o.pos.y / ONE) && len(o.pos - e.pos) < 6 * ONE)) break;
      auto& P = players[e.owner]; uint32_t my = component(e.owner, e.cx(), e.cy()); int64_t best = INT64_MAX; V2 to{};
      for (int y = 2; y < H - 2; y += 3) for (int x = 2; x < W - 2; x += 3) { if (P.explored[size_t(idx(x, y))] || component(e.owner, x, y) != my) continue; V2 q{x * ONE + 512, y * ONE + 512}; int64_t l = len(q - e.pos) + len(q - P.start) / 2; for (auto& f : ents) if (f.alive && f.building && hostile(e.owner, f.owner) && (f.seenBy >> e.owner & 1) && stats(f).attack > 0 && len(f.pos - q) < 10 * ONE) l += 60 * ONE; if (l < best) { best = l; to = q; } }
      if (best == INT64_MAX) { nextOrder(e); break; } o.pos = to; clearPath(e); break; }
    case Ord::Deposit: { Ent* b = get(o.target); if (!b || !b->done || e.carry <= 0 || !(def(*b).drop >> e.carryType & 1)) { nextOrder(e); break; } if (goTo(e, o.target, {}, IN_REACH)) { deposit(e); Order back{Ord::Gather, 0, e.workPos, -1}; bool had = e.workPos.x && e.orders.size() == 1; nextOrder(e); if (had) e.orders.push_back(back); } else if (!e.wantPath && e.pathPartial && e.pathIdx >= int(e.path.size())) nextOrder(e); break; }
    default: nextOrder(e);
  }
}
// gateOpen < 0 = verriegelt (Restzeit). Feindliche Krieger vor dem Tor schließen es für alle; ein überlegener Ausfall der eigenen Truppen öffnet es wieder.
// Wegpunkt erledigt. Eine Patrouille hängt ihn hinten wieder an, so läuft die Runde endlos.
void World::patrolOn(Ent& e) { if (e.orders.empty()) return; const Order o = e.orders[0]; const bool loop = o.type == Ord::Patrol; nextOrder(e); if (loop) e.orders.push_back(o); }
void World::guardGate(Ent& e) {
  if ((tick + int(e.id & 0xFFFF)) % 5) return; int foes = 0, own = 0; const uint32_t mil = defs->tagBit("military");
  nearby(e.pos, 7 * ONE, [&](const Ent& u, int) { if (!(def(u).tags & mil)) return; int l = len(u.pos - e.pos); if (hostile(e.owner, u.owner)) { if (l < 6 * ONE && sees(e.owner, u)) foes++; } else if (l < 7 * ONE) own++; });
  const bool shut = foes > 0 && own * 2 < foes * 3, was = e.gateOpen < 0;
  if (shut) e.gateOpen = -4 * TPS; else if (was) e.gateOpen = foes ? 0 : std::min(0, e.gateOpen + 5);
  if ((e.gateOpen < 0) != was) { setTiles(e, true); events.push_back({EvType::Work, e.owner, e.pos, e.id, e.def, 11, {}}); }
}
void World::keepWatch(Ent& e) {
  const Def& d = def(e); if (tick < e.readyAt || (d.beacon > 0 && !fireOk())) return; int n = 0; const int R = int(d.warn * ONE); const uint32_t mil = defs->tagBit("military");
  nearby(e.pos, R, [&](const Ent& u, int) { n += hostile(e.owner, u.owner) && !u.inside && (def(u).tags & mil) && len(u.pos - e.pos) <= R && sees(e.owner, u); }); if (n < 3) return;
  e.readyAt = tick + (d.beacon > 0 ? 90 : 40) * TPS; events.push_back({EvType::Alarm, e.owner, e.pos, e.id, e.def, n, {}}); if (d.beacon <= 0) return;
  // Von Feuer zu Feuer: jedes in Sichtweite eines brennenden wird ebenfalls entzündet
  std::vector<Id> q{e.id}; e.litUntil = tick + 30 * TPS;
  for (size_t h = 0; h < q.size(); h++) { const V2 at = get(q[h])->pos; for (auto& o : ents) if (o.alive && o.building && o.done && o.owner == e.owner && def(o).beacon > 0 && tick >= o.litUntil && len(o.pos - at) <= int(def(o).beacon * ONE)) { o.litUntil = tick + 30 * TPS; o.readyAt = tick + 90 * TPS; q.push_back(o.id); } }
}
void World::tickBuilding(Ent& e) {
  e.builders = e.buildersNow; e.buildersNow = 0;
  if (!e.done && e.cargo) {   // ein verlegtes Lager stellt sich in zehn Sekunden von selbst auf
    int total = std::max(1, def(e).time) * 1000, inc = total / (10 * TPS) + 1; e.progress += inc; int cap = int(int64_t(maxHp(e)) * e.cargo / 1000); if (e.hp < cap) e.hp = std::min(cap, e.hp + int(int64_t(cap) * 9 / 10 * inc / total) + 1); if (e.progress >= total) completeBuilding(e); }
  if (!e.done) return;
  const Def& d = def(e); if (d.needs >= 0 && (tick + int(e.id & 0xFFFF)) % 20 == 0) serve(e); const Stats& s = stats(e); auto& P = players[e.owner]; if (e.cooldown > 0) e.cooldown--;
  if (s.attack > 0 && e.cooldown <= 0 && (tick + int(e.id & 0xFFFF)) % 4 == 0) { if (Id t = acquire(e, rangeOf(e) / ONE + std::max(e.w, e.h) / 2, false)) { fire(e, t); e.cooldown = e.cooldown * 10 / (10 + std::min(10, e.guests)); } }   // Schutzsuchende schießen mit
  if (e.burn > 0) { if (!sky().fire) e.burn = std::max(0, e.burn - 6); else e.burn--; if (e.burn % 5 == 0 && !players[e.owner].cheat(CH_GOD)) { e.hp -= std::max(1, s.hp * 100 / 1000); if (e.hp <= 0) { kill(e, e.burnBy); return; } } }   // brennt, bis das Feuer ausgeht, Regen fällt oder jemand löscht
  if (s.regen && e.hp < s.hp * 100 && e.burn <= 0 && tick - e.attackedAt > 5 * TPS && (tick + int(e.id & 0xFFFF)) % TPS == 0) e.hp = std::min(s.hp * 100, e.hp + s.regen);   // Baumeister bessern von selbst aus
  if (d.gate) guardGate(e);
  if (d.relay > 0 && (tick + int(e.id & 0xFFFF)) % 10 == 0) { const int R = int(d.relay * ONE); const uint32_t cav = defs->tagBit("cavalry"); for (auto& u : ents) if (u.alive && !u.building && !u.inside && u.owner == e.owner && (def(u).tags & cav) && len(u.pos - e.pos) <= R) u.fresh = tick + 20 * TPS; }
  if (d.craft.every && (tick + int(e.id & 0xFFFF) * 7) % d.craft.every == 0) craft(e);
  if (d.warn > 0 && (tick + int(e.id & 0xFFFF)) % 10 == 0) keepWatch(e);
  if (d.gate && e.gateOpen >= 0) { bool own = false; nearby(e.pos, 2 * ONE + ONE / 2, [&](const Ent& u, int) { own |= !hostile(e.owner, u.owner) && len(u.pos - e.pos) < 2 * ONE + ONE / 2; }); int o = e.gateOpen; e.gateOpen = own ? std::min(10, o + 1) : std::max(0, o - 1); if (own && o == 0) events.push_back({EvType::Work, e.owner, e.pos, e.id, e.def, 11, {}}); }
  if (d.heal > 0 && (tick + int(e.id & 0xFFFF)) % TPS == 0) nearby(e.pos, int(d.healRange * ONE), [&](const Ent& o, int k) { if (players[o.owner].team == P.team && len(o.pos - e.pos) <= int(d.healRange * ONE) && !(def(o).tags & defs->tagBit("siege"))) ents[k].hp = std::min(maxHp(o), o.hp + int(d.heal * 100)); });
  if (e.queue.empty()) return;
  QItem& q = e.queue[0]; q.total = q.tech ? defs->techs[q.def].time : std::max(1, defs->defs[q.def].time * s.train / 1000);
  if (q.progress < q.total) q.progress = P.cheat(CH_FAST) ? q.total : q.progress + 1;
  if (q.progress < q.total) return;
  if (q.tech) { int t = q.def; e.queue.erase(e.queue.begin()); finishTech(e.owner, t); return; }
  int pop = defs->defs[q.def].pop; if (P.pop + pop > P.popCap) { if (tick % 200 == 0) events.push_back({EvType::PopLimit, e.owner, e.pos, e.id, -1, P.popCap >= popLimit, {}}); return; }
  if (ents.size() >= MAX_ENTS && freeSlots.empty()) return;
  V2 to = e.rally.type != Ord::None ? e.rally.pos : V2{e.pos.x, e.pos.y + e.h * ONE}; V2 best{}; int64_t bd = INT64_MAX;      // Ausgang auf der Seite des Sammelpunkts
  for (int r = 1; r < 6 && bd == INT64_MAX; r++) for (int y = e.ty - r; y < e.ty + e.h + r; y++) for (int x = e.tx - r; x < e.tx + e.w + r; x++) { if (x >= e.tx - r + 1 && x < e.tx + e.w + r - 1 && y >= e.ty - r + 1 && y < e.ty + e.h + r - 1) continue; if (!passable(x, y, e.owner) || mire(x, y)) continue; V2 c{x * ONE + 512, y * ONE + 512}; int64_t l = len2(c - to); if (l < bd) { bd = l; best = c; } }
  if (bd == INT64_MAX) return;
  int df = q.def; e.queue.erase(e.queue.begin()); Order ral = e.rally; P.pop += pop; Id bid = e.id; Ent& u = spawnUnit(e.owner, df, best); P.st.trained++; events.push_back({EvType::Trained, u.owner, u.pos, u.id, u.def, int(bid), {}});
  if (ral.type == Ord::Gather) { if (stats(u).carry > 0) { if (Node* n = node(ral.target)) u.gatherKind = uint8_t(nodeKind(n->type)); else if (get(ral.target)) u.gatherKind = G_FARM; u.workPos = ral.pos; setOrder(u, ral, false); if (!node(ral.target) && !get(ral.target)) { int k = nodeAt[idx(ral.pos.x / ONE, ral.pos.y / ONE)]; u.orders[0].target = k ? NODE | uint32_t(k - 1) : 0; if (!k) for (int g : {G_WOOD, G_GOLD, G_STONE, G_FOOD}) if (Id n = nearestNode(u.owner, g, ral.pos, 5, true)) { u.gatherKind = uint8_t(g); u.orders[0].target = n; break; } } } else setOrder(u, {Ord::Move, 0, freeSpotNear(ral.pos, u.owner, 5), -1}, false); }
  else if (ral.type == Ord::Move) setOrder(u, {Ord::Move, 0, freeSpotNear({ral.pos.x + rng.range(-900, 900), ral.pos.y + rng.range(-900, 900)}, u.owner, 5), -1}, false);
}
bool World::canTrade(int p) const { for (auto& e : ents) if (e.alive && e.building && e.done && e.owner == p && def(e).market) return true; return false; }
int World::rank(int p, int k) const { int n = 0; for (size_t t = 0; t < defs->techs.size(); t++) if (players[p].techs[t]) for (int r : defs->techs[t].renameOf) n += r == k; return n; }
const std::string& World::nameOf(int p, int k) const { const std::string* n = &defs->defs[k].name; int age = -1; for (size_t t = 0; t < defs->techs.size(); t++) if (auto& T = defs->techs[t]; players[p].techs[t]) for (size_t i = 0; i < T.renameOf.size(); i++) if (T.renameOf[i] == k && T.age > age) { age = T.age; n = &T.renames[i].second; } return *n; }
void World::finishTech(int p, int t) {
  auto& P = players[p]; const Tech& T = defs->techs[t]; P.techs[t] = 1; P.techQueued[t] = 0; if (T.ageUp > P.age) { P.age = T.ageUp; P.st.ageTick[std::min(3, P.age)] = tick; events.push_back({EvType::AgeUp, int8_t(p), P.start, 0, int16_t(t), P.age, {}}); } else events.push_back({EvType::Researched, int8_t(p), P.start, 0, int16_t(t), 0, {}}); recomputeStats(p);
}
void World::tickProjectiles() {
  for (size_t i = 0; i < projs.size();) { Proj& p = projs[i]; p.t++; if (Ent* t = get(p.target); t && !t->building) p.to = t->pos; p.pos = {p.from.x + int(int64_t(p.to.x - p.from.x) * p.t / p.total), p.from.y + int(int64_t(p.to.y - p.from.y) * p.t / p.total)};
    if (p.t < p.total) { i++; continue; }
    Proj q = p; projs.erase(projs.begin() + std::ptrdiff_t(i)); const Def& d = defs->defs[q.def]; if (q.attack <= 0) continue;
    events.push_back({EvType::Impact, q.owner, q.to, q.target, q.def, int(q.kind), {}});
    if (d.splash) { std::vector<int> hit; nearby(q.to, d.splash + 400, [&](const Ent& o, int k) { if (hostile(q.owner, o.owner) && len(o.pos - q.to) <= d.splash + defs->defs[o.def].radius) hit.push_back(k); }); for (int k : hit) { int L = len(ents[k].pos - q.to); damage(ents[k], q.attack, d, q.owner, q.src, (L < d.splash / 2 ? 100 : 55) * q.pct / 100); }
      int tx = q.to.x / ONE, ty = q.to.y / ONE; if (inMap(tx, ty)) if (Ent* b = get(occ[idx(tx, ty)]); b && hostile(q.owner, b->owner)) damage(*b, q.attack, d, q.owner, q.src, q.pct); }
    else if (Ent* t = get(q.target)) { if (q.fire && !t->inside) { t->burn = (def(*t).tags & defs->tagBit("siege") ? 8 : 4) * TPS; t->burnBy = q.owner; } damage(*t, q.attack, d, q.owner, q.src, q.pct); } }
}
void World::tickDeer() {
  for (auto& n : nodes) { if (n.type != NodeType::Deer || !n.alive || !n.walking) continue;
    if (--n.timer > 0 && n.dest == n.pos) continue;
    if (n.dest == n.pos) { n.timer = rng.range(60, 260); V2 h{n.tx * ONE + 512, n.ty * ONE + 512}; n.dest = {h.x + rng.range(-3 * ONE, 3 * ONE), h.y + rng.range(-3 * ONE, 3 * ONE)}; continue; }
    V2 d = n.dest - n.pos; int L = len(d), sp = n.hp < 9 ? 70 : 22; V2 q = L <= sp ? n.dest : n.pos + withLen(d, sp); if (!passable(q.x / ONE, q.y / ONE, -1) || q.x < 0 || q.y < 0) { n.dest = n.pos; continue; } if (L > 4) n.dir = withLen(d, ONE); n.pos = q; }
}
void World::tickCloak() {   // Kundschafter und Wehrbauten entdecken Getarnte aus der Ferne, alle anderen erst aus nächster Nähe
  uint32_t scout = defs->tagBit("scout"); for (auto& e : ents) { if (!e.alive || !defs->defs[e.def].stealth) continue; e.spotted = 0;
    for (auto& o : ents) { if (!o.alive || !o.done || players[o.owner].team == players[e.owner].team || (e.spotted >> o.owner & 1)) continue; const Def& d = def(o); int r = d.tags & scout ? 7 * ONE : o.building ? (d.warn > 0 ? 10 * ONE : d.attack > 0 ? 6 * ONE : 0) : 3 * ONE / 2; if (r && len(o.pos - e.pos) < r) for (int p = 0; p < nPlayers; p++) if (players[p].team == players[o.owner].team) e.spotted |= uint8_t(1 << p); } }
}
void World::updateFog() {
  static thread_local std::vector<std::vector<int8_t>> spans;   // je Radius halbe Zeilenbreiten
  if (spans.empty()) { spans.resize(32); for (int r = 0; r < 32; r++) for (int y = -r; y <= r; y++) spans[r].push_back(int8_t(isqrt64(r * r + r - y * y))); }
  for (int p = 0; p < nPlayers; p++) if (players[p].active) std::fill(players[p].visible.begin(), players[p].visible.end(), 0);
  for (auto& e : ents) { if (!e.alive) continue; int r = std::clamp(e.done ? sightOf(e) + sky().los : 1, e.done ? 2 : 1, 31); int cx = e.cx(), cy = e.cy();
    for (int p = 0; p < nPlayers; p++) { if (players[p].team != players[e.owner].team) continue; auto& P = players[p]; for (int y = -r; y <= r; y++) { int yy = cy + y; if (yy < 0 || yy >= H) continue; int w = spans[r][y + r], a = std::max(0, cx - w), b = std::min(W - 1, cx + w); for (int x = a; x <= b; x++) { P.visible[idx(x, yy)] = 1; P.explored[idx(x, yy)] = 1; } } } }
  for (int p = 0; p < nPlayers; p++) if (players[p].cheat(CH_MAP)) { std::fill(players[p].visible.begin(), players[p].visible.end(), 1); std::fill(players[p].explored.begin(), players[p].explored.end(), 1); }
  for (auto& e : ents) if (e.alive && e.building) for (int p = 0; p < nPlayers; p++) if (!(e.seenBy >> p & 1) && (p == e.owner || visibleEnt(p, e))) e.seenBy |= uint8_t(1 << p);
  for (int p = 0; p < nPlayers; p++) { auto& g = players[p].ghosts; for (size_t i = 0; i < g.size();) { bool v = false; for (int y = g[i].ty; y < g[i].ty + g[i].h && !v; y++) for (int x = g[i].tx; x < g[i].tx + g[i].w; x++) if (visible(p, x, y)) { v = true; break; } if (v) g.erase(g.begin() + std::ptrdiff_t(i)); else i++; } }
}
Config World::missionConfig(const Defs& d, int k) {
  const Mission& M = d.missions[k]; Config c; c.seed = M.seed; c.size = M.size; c.climate = M.climate; c.mission = k; for (size_t i = 0; i < M.players.size(); i++) { auto& m = M.players[i]; PlayerCfg p; p.faction = m.faction; p.ai = i > 0; p.team = m.team; p.difficulty = m.difficulty; p.name = m.name; p.peace = m.peace; c.players.push_back(p); } return c;
}
int World::goalProgress(int g) const {
  const Objective& o = defs->missions[mission].goals[g]; const Player& P = players[0]; int n = 0;
  switch (o.type) { case Goal::Build: return countDone(0, o.ref); case Goal::Have: for (auto& e : ents) n += e.alive && !e.building && e.owner == 0 && e.def == o.ref; return n; case Goal::Age: return P.age; case Goal::Tech: return P.techs[o.ref]; case Goal::Gather: return P.st.gathered[o.ref] / 1000; case Goal::Kill: return P.st.killed; case Goal::Raze: return P.st.razed; case Goal::Survive: return tick / TPS;
    case Goal::Conquer: for (int p = 1; p < nPlayers; p++) n += hostile(0, p) && !players[p].defeated; return n ? 0 : 1; }
  return 0;
}
void World::tickWeather() {
  if (tick >= seasonUntil && !defs->seasons.empty()) { season = (season + 1) % int(defs->seasons.size()); auto& z = defs->seasons[size_t(season)]; seasonUntil = tick + z.length; events.push_back({EvType::Season, -1, {}, 0, int16_t(season), 0, z.name}); }
  const SeasonDef* Z = seasonDef(); auto chance = [&](size_t i) { return Z && i < Z->chance.size() ? Z->chance[i][size_t(climate)] : defs->weathers[i].chance[climate]; };
  if (weatherOn && sky().bolts > 0) {                      // Blitze suchen Metall, treffen aber hin und wieder jeden
    if (boltAt <= tick - 60 * TPS) boltAt = tick + rng.range(2 * TPS, sky().bolts);
    if (tick >= boltAt) { boltAt = tick + sky().bolts / 2 + rng.range(0, sky().bolts); uint32_t metal = defs->tagBit("metal"); int sum = 0; for (auto& e : ents) if (e.alive && !e.building && !e.inside) sum += def(e).tags & metal ? 6 : 1;
      if (sum) { int k = rng.range(1, sum); for (auto& e : ents) if (e.alive && !e.building && !e.inside && (k -= def(e).tags & metal ? 6 : 1) <= 0) { bolt(e.pos, e.id); break; } } } }
  if (!weatherOn || tick < weatherUntil) return;
  int total = 0; for (size_t i = 0; i < defs->weathers.size(); i++) total += chance(i); if (!total) { weatherUntil = tick + 60 * TPS; return; }
  int r = rng.range(1, total), k = 0; for (; k + 1 < int(defs->weathers.size()); k++) { r -= chance(size_t(k)); if (r <= 0) break; }
  bool change = k != weather; weather = k; auto& w = defs->weathers[k]; weatherUntil = tick + rng.range(w.minTime, std::max(w.minTime, w.maxTime)); wind = rng.range(w.windMin, std::max(w.windMin, w.windMax)); { V2 v{0, 0}; while (len(v) < 100) v = {rng.range(-ONE, ONE), rng.range(-ONE, ONE)}; windDir = withLen(v, ONE); } if (change) events.push_back({EvType::Weather, -1, {}, 0, int16_t(k), 0, w.name});
}
// Einschlag: der Getroffene, die Umstehenden, und wer es sieht, läuft davon (nicht neben einem standhaften Helden)
void World::bolt(V2 at, Id first) {
  events.push_back({EvType::Bolt, -1, at, first, -1, 0, {}}); uint32_t siege = defs->tagBit("siege"); std::vector<Id> hit, scared; nearby(at, 5 * ONE, [&](const Ent& o, int) { if (o.building || o.inside) return; int l = len(o.pos - at); if (l < ONE * 5 / 4) hit.push_back(o.id); if (l < 9 * ONE / 2 && !(def(o).tags & siege) && !def(o).hero.on && !(aura(o) && aura(o)->steadfast)) scared.push_back(o.id); });
  for (Id i : hit) if (Ent* e = get(i); e && !players[e->owner].cheat(CH_GOD)) { e->hp -= (i == first ? rng.range(45, 85) : rng.range(12, 28)) * 100; if (e->hp <= 0) kill(*e, -1); }
  for (Id i : scared) if (Ent* e = get(i)) { V2 d = e->pos - at; if (len(d) < 40) d = {rng.range(-ONE, ONE), rng.range(-ONE, ONE) | 1}; clearPath(*e); e->target = 0; e->panicUntil = tick + rng.range(3 * TPS, 6 * TPS); V2 to = e->pos + withLen(d, 6 * ONE); to = {std::clamp(to.x, 2 * ONE, (W - 2) * ONE), std::clamp(to.y, 2 * ONE, (H - 2) * ONE)}; for (int k = 6; k > 0 && !passable(to.x / ONE, to.y / ONE, e->owner); k--) to = {e->pos.x + (to.x - e->pos.x) * 3 / 4, e->pos.y + (to.y - e->pos.y) * 3 / 4}; e->path = {to}; e->pathIdx = 0; events.push_back({EvType::Panic, e->owner, e->pos, e->id, e->def, 0, {}}); }
}
bool World::hasHero(int p) const { int n = 0; for (auto& e : ents) if (e.alive && e.owner == p) { n += !e.building && def(e).hero.on; for (auto& q : e.queue) n += !q.tech && defs->defs[size_t(q.def)].hero.on; } return n >= defs->rules.heroes; }
// Welche Wallstücke halten wirklich etwas ab? Von weit draußen fluten; was die Flut nicht berührt, liegt hinter einem anderen Ring und darf weg.
void World::ring(int p, Ring& r) const {
  r = {}; const V2 c{players[p].start.x / ONE, players[p].start.y / ONE}; std::vector<uint8_t> wet(size_t(W) * H, 0); std::vector<int> q; auto cheb = [&](int x, int y) { return std::max(std::abs(x - c.x), std::abs(y - c.y)); };
  auto line = [&](const Ent& o) { return o.owner == p && o.done && !def(o).bridge && (def(o).line || def(o).gate); };
  auto open = [&](int x, int y) { const size_t i = size_t(idx(x, y)); const Ent* o = get(occ[i]); if (o && line(*o)) return false; if (terrain[i] == MOUNTAIN || (terrain[i] == WATER && !(o && def(*o).bridge))) return false; int n = nodeAt[i]; return !n || nodes[size_t(n - 1)].type != NodeType::Tree; };
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (cheb(x, y) > 42 && open(x, y)) { wet[size_t(idx(x, y))] = 1; q.push_back(idx(x, y)); }
  for (size_t h = 0; h < q.size(); h++) for (int e = 0; e < 4; e++) { static const int X[4] = {1, -1, 0, 0}, Y[4] = {0, 0, 1, -1}; int a = q[h] % W + X[e], b = q[h] / W + Y[e]; if (inMap(a, b) && !wet[size_t(idx(a, b))] && open(a, b)) { wet[size_t(idx(a, b))] = 1; q.push_back(idx(a, b)); } }
  for (auto& e : ents) { if (!e.alive || !e.building || e.owner != p || !e.done || def(e).bridge || cheb(e.cx(), e.cy()) > 42) continue; bool touch = false; const int m = line(e) ? 1 : 0; for (int y = e.ty - m; y < e.ty + e.h + m; y++) for (int x = e.tx - m; x < e.tx + e.w + m; x++) touch |= inMap(x, y) && wet[size_t(idx(x, y))]; if (m) (touch ? r.outer : r.inner).push_back(e.id); else if (touch) r.out.push_back(e.id); }
}
// ------------------------------------------------------------------ Hinterhalt am Palisadentor
bool World::woods(const Ent& g, V2 toward, std::vector<V2>& left, std::vector<V2>& right) const {
  const bool ns = g.h > g.w; const int cx = g.cx(), cy = g.cy(); int trees[2] = {0, 0}; std::vector<std::pair<int, V2>> spot[2]; const V2 f = toward - g.pos;
  for (int a = -9; a <= 9; a++) for (int b = -5; b <= 5; b++) { if (std::abs(a) < 2) continue; int x = cx + (ns ? b : a), y = cy + (ns ? a : b); if (!inMap(x, y)) continue; const int s = a > 0; auto tree = [&](int u, int v) { int q = inMap(u, v) ? nodeAt[size_t(idx(u, v))] : 0; return q && nodes[size_t(q - 1)].alive && nodes[size_t(q - 1)].type == NodeType::Tree; };
    if (tree(x, y)) { trees[s]++; continue; } if (!passable(x, y, g.owner)) continue; bool by = false; for (int v = -1; v <= 1; v++) for (int u = -1; u <= 1; u++) by |= tree(x + u, y + v); if (!by) continue;
    const V2 q{x * ONE + ONE / 2, y * ONE + ONE / 2}, w = q - g.pos; const bool ahead = int64_t(w.x) * f.x + int64_t(w.y) * f.y > 0; spot[s].push_back({len(w) + (ahead ? 0 : 12 * ONE), q}); }
  for (int s = 0; s < 2; s++) { std::stable_sort(spot[s].begin(), spot[s].end(), [](auto& a, auto& b) { return a.first < b.first; }); for (auto& q : spot[s]) (s ? right : left).push_back(q.second); }
  return trees[0] > 3 && trees[1] > 3 && !left.empty() && !right.empty();
}
int World::ambushState(const Ent& g) const {
  const auto& F = defs->factions[players[g.owner].faction]; if (F.lairCount < 1 || !g.done || !def(g).gate || def(g).bridge || defs->find(F.lairUnit) < 0) return -2; if (g.lair) return -3; std::vector<V2> l, r; if (!woods(g, g.pos + (g.pos - players[g.owner].start), l, r)) return -1; return g.readyAt > tick ? (g.readyAt - tick) / TPS + 1 : 0;
}
bool World::ambushSpot(int p, V2& at, bool& rot) const {
  const int k = defs->find("palisadegate"); if (k < 0 || defs->factions[players[p].faction].lairCount < 1) return false; auto own = [&](int x, int y) { const Ent* o = inMap(x, y) ? get(occ[size_t(idx(x, y))]) : nullptr; return o && o->owner == p && o->done && def(*o).line && !def(*o).bridge; }; int64_t best = INT64_MAX;
  for (auto& e : ents) { if (!e.alive || !e.building || e.owner != p || !own(e.tx, e.ty)) continue; for (int v = 0; v < 2; v++) { const int dx = v ? 0 : 1, dy = v ? 1 : 0; if (!own(e.tx + dx, e.ty + dy) || !own(e.tx - dx, e.ty - dy)) continue; const V2 t{e.tx - dx, e.ty - dy}; if (!passable(e.tx + dy, e.ty + dx, p) || !passable(e.tx - dy, e.ty - dx, p) || !canPlace(p, k, t.x, t.y, v != 0)) continue;
      Ent g; g.pos = e.pos; g.owner = int8_t(p); g.w = v ? 1 : 3; g.h = v ? 3 : 1; std::vector<V2> l, r; if (!woods(g, g.pos + (g.pos - players[p].start), l, r)) continue; int64_t q = len2(e.pos - V2{W * ONE / 2, H * ONE / 2}); if (q < best) { best = q; at = t; rot = v != 0; } } }
  return best < INT64_MAX;
}
void World::tickAmbush() {
  const uint32_t mil = defs->tagBit("military"); std::vector<Id> gates, men; for (auto& e : ents) if (e.alive) { if (e.building ? def(e).gate && e.done && defs->factions[players[e.owner].faction].lairCount > 0 : e.lair != 0) (e.building ? gates : men).push_back(e.id); }
  auto foe = [&](int p, V2 at, int r, bool armed, int* n) { Id best = 0; int bd = r + 1; nearby(at, r, [&](const Ent& u, int) { if (!hostile(p, u.owner) || u.inside || (armed && !(def(u).tags & mil)) || (armed ? cloaked(p, u) : !sees(p, u))) return; int l = len(u.pos - at); if (l > r) return; if (n) ++*n; if (l < bd || (l == bd && u.id < best)) { bd = l; best = u.id; } }); return best; };
  for (Id id : men) { Ent& e = *get(id); const Ent* g = get(e.lair); const V2 post = g ? g->pos : e.workPos; Id t = foe(e.owner, post, 14 * ONE, false, nullptr);
    if (t) { e.chase = 0; e.readyAt = 0; if (!e.target && (e.orders.empty() || e.orders[0].type == Ord::Move)) setOrder(e, {Ord::AttackMove, 0, get(t)->pos, -1}, false); continue; }
    // Kein Feind mehr da: zurück in den Wald und verschwinden
    if (!e.readyAt) e.readyAt = tick + 12 * TPS; if (len(e.pos - e.workPos) > ONE * 3 / 2 && tick < e.readyAt) { if (e.orders.empty() || e.orders[0].type != Ord::Move) setOrder(e, {Ord::Move, 0, e.workPos, -1}, false); continue; }
    events.push_back({EvType::Ambush, e.owner, e.pos, e.id, e.def, 0, {}}); e.alive = false; freeSlots.push_back(e.id & 0xFFFF); }
  // Die Lauernden im Wald sehen selbst, wer anrückt: das Tor allein blickt nur vier Kacheln weit
  for (Id id : gates) { Ent& g = *get(id); const auto& F = defs->factions[players[g.owner].faction]; if (def(g).bridge) continue;
    if (g.lair) { bool any = false; for (auto& u : ents) any |= u.alive && !u.building && u.lair == g.id; if (!any) { g.lair = 0; g.readyAt = tick + F.lairLo + rng.range(0, F.lairHi - F.lairLo); } continue; }
    if (tick < g.readyAt || ents.size() + size_t(F.lairCount) * 2 >= MAX_ENTS) continue; int n = 0; Id t = foe(g.owner, g.pos, 7 * ONE, true, &n); if (n < 3) continue; const int df = defs->find(F.lairUnit); if (df < 0) continue;
    std::vector<V2> side[2]; if (!woods(g, get(t)->pos, side[0], side[1])) continue; g.lair = g.id; const V2 at = g.pos, to = get(t)->pos; const int p = g.owner; events.push_back({EvType::Ambush, int8_t(p), at, id, int16_t(df), 1, {}});
    for (auto& s : side) for (int k = 0; k < F.lairCount; k++) { V2 q = s[size_t(k) % s.size()]; q.x += (k / int(s.size())) * 90; Ent& u = spawnUnit(p, df, q); u.lair = id; u.workPos = u.anchor = q; setOrder(u, {Ord::AttackMove, 0, to, -1}, false); } }   // ab hier ist g ungültig, spawnUnit kann umziehen
}
void World::tickHeroes() {                                // Ausstrahlung einmal je Sekunde neu bestimmen
  std::vector<const Ent*> hs; for (auto& e : ents) if (e.alive && !e.building) { if (def(e).hero.on && !e.inside) hs.push_back(&e); e.aura = 0; }
  for (auto* h : hs) { auto& H1 = def(*h).hero; if (H1.auraRange > 0) nearby(h->pos, H1.auraRange, [&](const Ent& o, int k) { if (!o.building && o.id != h->id && players[o.owner].team == players[h->owner].team && len(o.pos - h->pos) <= H1.auraRange && !o.aura) ents[size_t(k)].aura = int16_t(h->def + 1); }); }
}
int World::soil(int tx, int ty, int w, int h) const { int s = 0, n = 0; for (int y = ty; y < ty + h; y++) for (int x = tx; x < tx + w; x++) if (inMap(x, y)) { const auto t = terrain[size_t(idx(x, y))]; s += t == LOAM ? 1250 : t == HEATH ? 800 : 1000; n++; } return n ? s / n : 1000; }
// Werkstätten arbeiten ohne eigene Leute. Gleiche Werkstätten im Umkreis von 9 Kacheln teilen sich Fang und Erz.
int World::craftYield(const Ent& b, const char** why) const {
  const Def& d = def(b); const auto& k = d.craft; const char* w = nullptr; if (!why) why = &w; if (!k.every || !b.done) return 0;
  if (d.needs >= 0 && !(b.served & 1)) { *why = "braucht ein Nachbargebäude"; return 0; }
  if (k.fuel && players[b.owner].res[WOOD] < (k.fuel + 60) * 1000) { *why = "zu wenig Holz"; return 0; }   // die letzten 60 Holz bleiben zum Bauen
  if (k.plants) { int n = 0; for (int y = b.cy() - k.range; y <= b.cy() + k.range; y++) for (int x = b.cx() - k.range; x <= b.cx() + k.range; x++) if (inMap(x, y)) if (int q = nodeAt[size_t(idx(x, y))]) n += nodes[size_t(q - 1)].type == NodeType::Tree; if (n >= k.max) *why = "der Wald steht dicht"; return n < k.max; }
  int amount = k.amount * 1000;
  if (k.fields) { int n = 0; for (auto& f : ents) if (f.alive && f.building && f.done && f.owner == b.owner && def(f).food > 0 && rectDistTiles(b, f) <= k.range && get(f.farmer)) n++; n = std::min(n, k.max); if (!n) { *why = "keine bestellten Felder in der Nähe"; return 0; } amount *= n; }
  else { int same = 0; for (auto& o : ents) same += o.alive && o.building && o.done && o.def == b.def && rectDistTiles(b, o) <= 9; amount /= std::max(1, same); }
  return amount;
}
void World::craft(Ent& b) {
  const auto& k = def(b).craft; const int amount = craftYield(b); if (!amount) return; auto& P = players[b.owner];
  if (k.plants) { auto clear = [&](int x, int y) { size_t i = size_t(idx(x, y)); return !block[i] && !occ[i] && !nodeAt[i] && (terrain[i] == GRASS || terrain[i] == LOAM); };
    for (int t = 0; t < 12; t++) { int x = b.cx() + rng.range(-k.range, k.range), y = b.cy() + rng.range(-k.range, k.range); if (x < 3 || y < 3 || x >= W - 3 || y >= H - 3 || !clear(x, y)) continue;
      bool ok = true; for (int v = -1; v <= 1; v++) for (int u = -1; u <= 1; u++) ok &= !occ[size_t(idx(x + u, y + v))]; const V2 c{x * ONE + 512, y * ONE + 512}; for (auto& e : ents) if (e.alive && !e.building && len(e.pos - c) < ONE) ok = false; if (!ok || sealsOff(b.owner, x, y, 1, 1)) continue;   // nie an Hauswänden, nie auf Füßen, nie als Riegel
      Node n; n.type = NodeType::Tree; n.alive = true; n.tx = int16_t(x); n.ty = int16_t(y); n.pos = n.dest = c; n.amount = n.maxAmount = 100 * 1000; n.variant = uint8_t(rng.range(0, 255)); n.hp = 9; nodes.push_back(n); nodeAt[size_t(idx(x, y))] = int(nodes.size()); block[size_t(idx(x, y))] = 2; mapVersion++; return; }
    return; }
  P.res[WOOD] -= k.fuel * 1000; P.res[k.out] += amount; P.st.gathered[k.out] += amount; events.push_back({EvType::Deposit, b.owner, b.pos, b.id, -1, k.out | (amount / 1000) << 8, {}});
}
// Ist ein Gold- oder Steinvorkommen abgebaut, taucht nach einer Weile anderswo ein neues auf. Finden muss man es selbst.
void World::tickVeins() {
  if (veins.empty()) return; uint32_t land = 0; { V2 c = players[0].start; for (int r = 0; r < 8 && !land; r++) for (int y = c.y / ONE - r; y <= c.y / ONE + r && !land; y++) for (int x = c.x / ONE - r; x <= c.x / ONE + r && !land; x++) if (inMap(x, y)) land = component(0, x, y); }
  for (size_t i = 0; i < veins.size(); i++) { if (tick < veins[i].at) continue; auto t = NodeType(veins[i].type);
    for (int tries = 0; tries < 40; tries++) { int x = rng.range(8, W - 9), y = rng.range(8, H - 9); if (block[size_t(idx(x, y))] || occ[size_t(idx(x, y))] || !component(0, x, y) || !land || component(0, x, y) != land) continue;
      V2 c{x * ONE + 512, y * ONE + 512}; bool free = true; for (auto& e : ents) if (e.alive && e.building && len(e.pos - c) < 9 * ONE) { free = false; break; } if (free) for (auto& n : nodes) if (n.alive && (n.type == NodeType::Gold || n.type == NodeType::Stone) && len(n.pos - c) < 9 * ONE) { free = false; break; } if (!free) continue;
      std::vector<int> spots; for (int b = y - 2; b <= y + 2; b++) for (int a = x - 2; a <= x + 2; a++) { int k = idx(a, b); if ((a - x) * (a - x) + (b - y) * (b - y) < 6 && !block[size_t(k)] && !occ[size_t(k)] && !nodeAt[size_t(k)] && terrain[size_t(k)] != FORD && terrain[size_t(k)] != MARSH) spots.push_back(k); } if (spots.size() < 14) continue;
      bool crowd = false; for (auto& e : ents) crowd |= e.alive && !e.building && len(e.pos - c) < 4 * ONE; if (crowd) continue;
      for (int k = 0; k < 5; k++) { int j = rng.range(0, int(spots.size()) - 1), q = spots[size_t(j)]; spots.erase(spots.begin() + j); Node n; n.type = t; n.alive = true; n.tx = int16_t(q % W); n.ty = int16_t(q / W); n.pos = n.dest = {n.tx * ONE + 512, n.ty * ONE + 512}; n.amount = n.maxAmount = (t == NodeType::Gold ? 520 : 380) * 1000; n.variant = uint8_t(rng.range(0, 255)); n.hp = 9; nodes.push_back(n); nodeAt[size_t(q)] = int(nodes.size()); block[size_t(q)] = 2; }
      mapVersion++; events.push_back({EvType::Found, -1, c, 0, -1, int(t), {}}); veins.erase(veins.begin() + std::ptrdiff_t(i)); return; }
    veins[i].at = tick + 20 * TPS; return; }
}
void World::tickMission() {
  if (mission < 0 || over) return; auto& M = defs->missions[mission];
  for (size_t i = 0; i < M.triggers.size(); i++) { auto& t = M.triggers[i]; if (fired[i] || tick < t.at) continue; fired[i] = 1; if (!t.text.empty()) events.push_back({EvType::Message, 0, {}, 0, -1, 0, t.text}); if (t.owner < 0 || players[t.owner].defeated) continue;
    auto& P = players[t.owner]; for (int r = 0; r < NRES; r++) P.res[r] += t.res[r] * 1000; V2 mid{W * ONE / 2, H * ONE / 2}, at = P.start; Command go; go.type = CmdType::AttackMove; go.player = int8_t(t.owner); go.pos = players[0].start; at = at + withLen(mid - at, 7 * ONE);
    for (auto& u : t.units) for (int n = 0; n < u.second && (ents.size() < MAX_ENTS || !freeSlots.empty()); n++) go.units.push_back(spawnUnit(t.owner, defs->find(u.first), freeSpotNear({at.x + rng.range(-1500, 1500), at.y + rng.range(-1500, 1500)}, t.owner, 10)).id); if (t.attack) pending.push_back(go); }
  bool all = true; for (size_t g = 0; g < M.goals.size(); g++) { if (!goalDone[g] && goalProgress(int(g)) >= M.goals[g].count) { goalDone[g] = 1; events.push_back({EvType::GoalDone, 0, {}, 0, -1, int(g), M.goals[g].text}); } all &= goalDone[g] != 0; }
  bool lost = players[0].defeated || (M.timeLimit && tick >= M.timeLimit && !all); if (!all && !lost) return;
  over = true; winner = lost ? (nPlayers > 1 ? players[1].team : -1) : players[0].team; if (winner == players[0].team && lost) winner = -1; events.push_back({EvType::Victory, int8_t(winner), {}, 0, -1, winner, {}});
}
void World::checkVictory() {
  if (over || (nPlayers < 2 && mission < 0)) return;
  int mil = defs->defs[defs->villager].arms; uint32_t minor = defs->tagBit("bridge") | defs->tagBit("wall") | defs->tagBit("farmland") | defs->tagBit("tower") | defs->tagBit("lookout"), core = defs->tagBit("core"); std::array<bool, MAXP> alive{}, base{};
  for (auto& e : ents) if (e.alive && (e.building ? !(def(e).tags & minor) || def(e).tags & core : e.def == defs->villager || e.def == mil || e.cargo)) { alive[e.owner] = true; if (e.building || e.cargo) base[e.owner] = true; }   // auch ein Lager auf Rädern ist eine Heimat
  // ohne Gebäude bleiben 90 Sekunden für einen Neuanfang, danach ist das Volk besiegt
  for (int p = 0; p < nPlayers; p++) { auto& P = players[p]; if (base[p]) P.homeless = 0; else if ((P.homeless += 20) > 90 * TPS) alive[p] = false; }
  for (int p = 0; p < nPlayers; p++) if (!players[p].defeated && !alive[p]) { players[p].defeated = true; players[p].defeatedAt = tick; events.push_back({EvType::Defeated, int8_t(p), players[p].start, 0, -1, 0, {}}); for (auto& e : ents) if (e.alive && e.owner == p) kill(e, -1); }
  int team = -1; bool multi = false; for (int p = 0; p < nPlayers; p++) if (!players[p].defeated) { if (team >= 0 && team != players[p].team) multi = true; team = players[p].team; }
  if (mission < 0) for (auto& e : ents) if (e.alive && e.building && e.done && def(e).wonder) { if (!e.readyAt) e.readyAt = tick + def(e).wonder; if (tick < e.readyAt) continue; over = true; winner = players[size_t(e.owner)].team; events.push_back({EvType::Victory, int8_t(winner), {}, 0, -1, winner, {}}); return; }   // Weltwunder
  if (mission >= 0) return;            // Missionen entscheidet tickMission
  if (!multi) { over = true; winner = team; events.push_back({EvType::Victory, int8_t(team), {}, 0, -1, team, {}}); }
}

void World::step() {
  haste = 0; for (auto& e : ents) if (e.alive && e.building && tick < e.litUntil) haste |= 1u << e.owner;
 
  tick++; if (events.size() > 20000) events.clear();
  if (brain && !over) for (int p = 0; p < nPlayers; p++) if (players[p].ai && !players[p].defeated && (tick + p * 5) % 20 == 0) brain->think(*this, p);
  if (!pending.empty()) { auto cs = std::move(pending); pending.clear(); for (auto& c : cs) { if (recorder) recorder->push_back(c); applyCommand(c); } }
  // Bevölkerung
  for (int p = 0; p < nPlayers; p++) players[p].pop = players[p].popCap = 0;
  for (auto& e : ents) if (e.alive) { auto& P = players[e.owner]; if (e.building) { if (e.done && !(def(e).pop == 1)) P.popCap += def(e).pop; } else if (!e.lair) { P.pop += def(e).pop; if (e.cargo && defs->defs[size_t(e.cargo - 1)].pop > 1) P.popCap += defs->defs[size_t(e.cargo - 1)].pop; } }
  for (int p = 0; p < nPlayers; p++) { auto& P = players[p]; P.popCap = P.cheat(CH_POP) ? popLimit : std::min(P.popCap, popLimit); P.st.maxPop = std::max(P.st.maxPop, P.pop); }
  if (tick % 20 == 1) { for (auto& n : nodes) n.gatherers = 0; for (auto& e : ents) if (e.alive && !e.building && !e.orders.empty() && e.orders[0].type == Ord::Gather) if (Node* n = node(e.orders[0].target)) n->gatherers++; }
  buildGrid(); servePaths(); tickSquads();
  size_t cnt = ents.size(); hits.clear();
  // Reihenfolge wechselt pseudozufällig je Schritt, Nahkampftreffer wirken gleichzeitig: kein Startplatz hat den ersten Schlag
  bool rev = (uint32_t(tick) * 2654435761u) >> 31; for (size_t k = 0; k < cnt; k++) { size_t i = rev ? cnt - 1 - k : k; if (ents[i].alive) { if (ents[i].building) tickBuilding(ents[i]); else tickUnit(ents[i]); } }
  for (auto& h : hits) if (Ent* v = get(h.victim)) damage(*v, h.attack, defs->defs[h.def], h.owner, h.src, h.pct);
  buildGrid(); separate(); tickProjectiles(); tickDeer(); if (tick % 5 == 0) updateFog(); if (tick % 10 == 0) tickCloak(); if (tick % 20 == 0) { checkVictory(); tickMission(); tickHeroes(); tickVeins(); tickAmbush(); } tickWeather();
}
void World::rebuildDerived() { ents.reserve(MAX_ENTS); compVer.fill(0); mapVersion++; for (auto& c : comp) c.clear(); buildGrid(); }
}
#include "save.inl"
#include "cheats.inl"
