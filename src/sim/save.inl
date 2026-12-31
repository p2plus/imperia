// Spielstand: feldweise Serialisierung; dieselbe Beschreibung dient Speichern, Laden und Zustands-Hash.
#include <cstring>
#include <type_traits>
namespace sim {
struct Archive {
  enum Mode { Write, Read, Hash } mode = Write; std::vector<uint8_t> out; const uint8_t* in = nullptr; size_t left = 0; bool bad = false; uint64_t h = 1469598103934665603ull;
  void bytes(void* p, size_t n) {
    if (mode == Write) { auto c = static_cast<uint8_t*>(p); out.insert(out.end(), c, c + n); }
    else if (mode == Hash) { auto c = static_cast<uint8_t*>(p); for (size_t i = 0; i < n; i++) { h ^= c[i]; h *= 1099511628211ull; } }
    else { if (bad || n > left) { bad = true; std::memset(p, 0, n); return; } std::memcpy(p, in, n); in += n; left -= n; }
  }
  template <class T> requires std::is_arithmetic_v<T> || std::is_enum_v<T> void one(T& v) { if constexpr (std::is_same_v<T, bool>) { uint8_t b = v; bytes(&b, 1); v = b != 0; } else bytes(&v, sizeof v); }
  void one(std::string& s) { uint32_t n = uint32_t(s.size()); one(n); if (mode == Read) { if (bad || n > left) { bad = true; return; } s.resize(n); } if (n) bytes(s.data(), n); }
  template <class T> void one(std::vector<T>& v) { uint32_t n = uint32_t(v.size()); one(n); if (mode == Read) { if (bad || n > left || (!std::is_same_v<T, uint8_t> && n > (std::is_same_v<T, Ent> ? uint32_t(MAX_ENTS) : 100000u))) { bad = true; return; } v.clear();
      if constexpr (std::is_same_v<T, uint8_t>) v.resize(n); else { for (uint32_t i = 0; i < n && !bad; i++) { v.emplace_back(); one(v.back()); } return; } }   // Elemente einzeln lesen: gefälschte Längen belegen keinen Speicher
    if constexpr (std::is_same_v<T, uint8_t>) { if (n) bytes(v.data(), n); } else for (auto& x : v) one(x); }
  template <class T, size_t N> void one(T (&a)[N]) { for (auto& x : a) one(x); }
  void one(V2& v) { all(v.x, v.y); }
  void one(Rng& r) { one(r.s); }
  void one(Order& o) { all(o.type, o.target, o.pos, o.def); }
  void one(QItem& q) { all(q.tech, q.def, q.progress, q.total); }
  void one(Node& n) { all(n.type, n.variant, n.alive, n.walking, n.tx, n.ty, n.pos, n.dest, n.dir, n.amount, n.maxAmount, n.hp, n.timer, n.gatherers); }
  void one(Proj& p) { all(p.kind, p.from, p.pos, p.to, p.target, p.src, p.owner, p.def, p.attack, p.pct, p.t, p.total, p.fire); }
  void one(World::Vein& v) { all(v.type, v.at); }
  void one(Squad& s) { all(s.on, s.owner, s.type, s.pos, s.goal, s.face, s.path, s.at, s.speed, s.wait, s.rest, s.halt, s.count); }
  void one(Ghost& g) { all(g.def, g.owner, g.tx, g.ty, g.w, g.h); }
  void one(Command& c) { all(c.type, c.player, c.queue, c.rotated, c.units, c.target, c.pos, c.def); }
  void one(Ent& e) { all(e.id, e.alive); if (!e.alive) return; all(e.building, e.def, e.owner, e.pos, e.dir, e.hp, e.cooldown, e.target, e.skip, e.attacker, e.attackedAt, e.seenBy, e.orders, e.path, e.pathIdx, e.wantPath, e.pathPartial, e.hold, e.noPathUntil, e.pathTarget, e.pathGoal, e.pathRange, e.anchor, e.lastPos, e.stuck, e.swingAt,
    e.carryType, e.carry, e.gatherKind, e.returning, e.workPos, e.workNode, e.act, e.tx, e.ty, e.w, e.h, e.done, e.started, e.progress, e.builders, e.buildersNow, e.queue, e.rally, e.food, e.farmer, e.gateOpen, e.served, e.pace, e.chase, e.squad, e.slot, e.inside, e.guests, e.stance, e.burn, e.burnBy, e.panicUntil, e.readyAt, e.aura, e.kills, e.spotted, e.lair, e.mount, e.engines, e.litUntil, e.zeal, e.cargo, e.fresh, e.sink); }
  void one(PlayerStats& s) { all(s.gathered, s.killed, s.lost, s.razed, s.trained, s.built, s.ageTick, s.maxPop); }
  void one(Player& p) { all(p.active, p.ai, p.defeated, p.faction, p.team, p.difficulty, p.name, p.res, p.age, p.pop, p.popCap, p.gatherBonus, p.techs, p.techQueued, p.start, p.st, p.defeatedAt, p.explored, p.visible, p.ghosts, p.brain, p.peace, p.homeless, p.cheats, p.cheated, p.favor, p.blessing, p.blessedUntil, p.heroAt); }
  template <class... T> void all(T&... v) { (one(v), ...); }
};
template <class A> void World::serialize(A& a) {
  a.all(rng, tick, W, H, popLimit, reveal, seed, over, winner, season, seasonUntil, climate, weather, weatherUntil, weatherOn, windDir, wind, boltAt, veins, mission, goalDone, fired, price, terrain, height, block, occ, nodeAt, nodes, ents, freeSlots, projs, nPlayers, pending, squads, pathQueue, statStuck, statPaths);
  for (auto& p : players) a.one(p);
}
uint64_t World::hash() const { Archive a{}; a.mode = Archive::Hash; const_cast<World*>(this)->serialize(a); return a.h; }
// Die Prüfsumme schützt nur vor Zufallsfehlern. Spielstände können weitergegeben werden, daher wird jeder Index geprüft.
bool World::valid() const {
  if (W < 48 || W > 260 || H != W || nPlayers < 1 || nPlayers > MAXP || climate < 0 || climate > 2 || season < 0 || (season && size_t(season) >= defs->seasons.size()) || seasonUntil < 0 || weather < 0 || (weather && size_t(weather) >= defs->weathers.size()) || wind < 0 || wind > 1000 || std::abs(windDir.x) > ONE * 2 || std::abs(windDir.y) > ONE * 2 || veins.size() > 64 || popLimit < 1 || popLimit > 1000 || tick < 0) return false;
  size_t N = size_t(W) * H; int D = int(defs->defs.size()), T = int(defs->techs.size());
  if (terrain.size() != N || height.size() != N || block.size() != N || occ.size() != N || nodeAt.size() != N || ents.size() > MAX_ENTS || nodes.size() > N * 2 || projs.size() > 20000) return false;
  for (int v : price) if (v < 200 || v > 4000) return false;
  if (mission < -1 || mission >= int(defs->missions.size())) return false;
  if (mission >= 0) { auto& M = defs->missions[mission]; if (goalDone.size() != M.goals.size() || fired.size() != M.triggers.size() || size_t(nPlayers) != M.players.size()) return false; }
  auto in = [&](V2 p) { return p.x >= 0 && p.y >= 0 && p.x < W * ONE && p.y < H * ONE; }; auto wide = [](V2 p) { return std::abs(int64_t(p.x)) < (1 << 24) && std::abs(int64_t(p.y)) < (1 << 24); }; auto own = [&](int o) { return o >= 0 && o < nPlayers; };
  auto order = [&](const Order& o) { return o.type <= Ord::Settle && in(o.pos); };
  for (size_t i = 0; i < N; i++) if (terrain[i] >= NTERRAIN || block[i] > 4 || nodeAt[i] < 0 || size_t(nodeAt[i]) > nodes.size() || (occ[i] && (occ[i] & 0xFFFF) >= ents.size())) return false;
  for (auto& n : nodes) if (n.type >= NodeType::COUNT || !in(n.pos) || !wide(n.dest) || !inMap(n.tx, n.ty)) return false;
  for (auto& v : veins) if (v.type >= uint8_t(NodeType::COUNT)) return false;
  for (auto s : freeSlots) if (s >= ents.size() || ents[s].alive) return false;
  for (int p = 0; p < MAXP; p++) { auto& P = players[p]; if (p >= nPlayers) { if (P.active) return false; continue; } if (P.faction < 0 || size_t(P.faction) >= defs->factions.size() || P.team < 0 || P.team > 15 || P.cheats > CH_ALL || P.favor < 0 || P.favor > defs->factions[size_t(P.faction)].favorMax || P.blessing < -1 || P.blessing >= int(defs->factions[size_t(P.faction)].blessings.size()) || P.blessedUntil < 0 || P.difficulty < 0 || P.difficulty >= NLEVELS || P.age < 1 || P.age > 3 || P.techs.size() != size_t(T) || P.techQueued.size() != size_t(T) || P.explored.size() != N || P.visible.size() != N || !in(P.start)) return false;
    for (auto& g : P.ghosts) if (g.def < 0 || g.def >= D || !own(g.owner) || g.tx < 0 || g.ty < 0 || g.tx + g.w > W || g.ty + g.h > H) return false; }   // zuerst die Spieler: roomOf() schlägt gleich ihr Volk nach
  for (size_t i = 0; i < ents.size(); i++) { auto& e = ents[i]; if (!e.alive) continue; if ((e.id & 0xFFFF) != i || isNode(e.id) || e.def < 0 || e.def >= D || !own(e.owner) || !in(e.pos) || !in(e.anchor) || defs->defs[e.def].isBuilding != e.building || e.carryType >= NRES || e.gatherKind >= NGATHER || e.act > Act::Hunt || e.pathIdx < 0 || !wide(e.pathGoal) || !wide(e.workPos) || !order(e.rally) || e.guests < 0 || e.guests > (e.building ? roomOf(e) : 0) || (e.inside && (e.building || !get(e.inside) || !get(e.inside)->building || get(e.inside)->owner != e.owner)) || e.zeal < 0 || e.zeal > 2 || e.cargo < 0 || (e.building ? e.cargo > 1000 || (e.cargo && e.done) : e.cargo > D || (e.cargo && e.def != defs->factions[size_t(players[e.owner].faction)].wagon) || (e.cargo && !defs->defs[size_t(e.cargo - 1)].packs)) || e.burn < 0 || e.burnBy < -1 || e.burnBy >= nPlayers || e.aura < 0 || e.kills < 0 || e.kills > 1000 || e.aura > D || e.stance < 0 || size_t(e.stance) > defs->techs.size() || (e.stance && !defs->techs[size_t(e.stance - 1)].form.on) || e.pace < 0 || e.pace > 100000 || e.orders.size() > 64 || e.queue.size() > 16) return false;
    if (e.building) { auto& b = defs->defs[e.def]; if (!((e.w == b.w && e.h == b.h) || (e.w == b.h && e.h == b.w)) || e.pos.x != e.tx * ONE + e.w * ONE / 2 || e.pos.y != e.ty * ONE + e.h * ONE / 2) return false; }   // Maße und Mitte müssen zur Definition passen
    if (e.building && (e.tx < 0 || e.ty < 0 || e.w < 1 || e.h < 1 || e.tx + e.w > W || e.ty + e.h > H)) return false; for (auto& o : e.orders) if (!order(o) || (o.type == Ord::Settle && (e.building || e.cargo <= 0))) return false; if (e.rally.type == Ord::Settle) return false; for (auto& p : e.path) if (!in(p)) return false;
    for (auto& q : e.queue) if (q.def < 0 || q.def >= (q.tech ? T : D) || (!q.tech && defs->defs[q.def].isBuilding)) return false; }
  std::vector<int> held(ents.size(), 0), up = held, eng = held; for (auto& e : ents) if (e.alive && e.inside) { if (mounted(e)) { up[e.inside & 0xFFFF] += mountOf(e); eng[e.inside & 0xFFFF] += mountOf(e) > 2; if (!mountOf(e)) return false; } else held[e.inside & 0xFFFF]++; }
  for (size_t i = 0; i < ents.size(); i++) if (ents[i].alive && (ents[i].guests != held[i] || ents[i].mount != up[i] || ents[i].engines != eng[i] || up[i] > (ents[i].building ? def(ents[i]).mounts : 0))) return false;   // Schutzsuchende müssen wirklich drin sein
  for (auto& p : projs) if (p.def < 0 || p.def >= D || !own(p.owner) || !in(p.from) || !in(p.pos) || !in(p.to) || p.total < 1 || p.t < 0 || p.kind > ProjKind::Boulder) return false;
  if (squads.size() > 2000) return false; for (auto& s : squads) { if (!own(s.owner) || (s.type != Ord::Move && s.type != Ord::AttackMove) || !in(s.pos) || !in(s.goal) || std::abs(s.face.x) > 2 * ONE || std::abs(s.face.y) > 2 * ONE || s.at < 0 || s.speed < 0 || s.speed > 100000 || s.wait < 0 || s.rest < 0 || s.count < 0) return false; for (auto& p : s.path) if (!in(p)) return false; }
  for (auto& e : ents) if (e.alive && (e.squad < 0 || size_t(e.squad) > squads.size() || std::abs(e.slot.x) > 64 * ONE || std::abs(e.slot.y) > 64 * ONE)) return false;
  for (auto& c : pending) if (c.type > CmdType::Settle || c.units.size() > MAX_ENTS) return false;
  return true;
}
static const uint32_t MAGIC = 0x42504D49;   // "IMPB"
std::vector<uint8_t> World::save() const { Archive a{}; a.mode = Archive::Write; uint32_t m = MAGIC; uint64_t sig = defs->signature(); a.all(m, sig); const_cast<World*>(this)->serialize(a); uint64_t h = hash(); a.one(h); return a.out; }
std::string World::load(const Defs& d, const std::vector<uint8_t>& data) {
  Archive a{}; a.mode = Archive::Read; a.in = data.data(); a.left = data.size(); uint32_t m = 0; uint64_t sig = 0, h = 0; a.all(m, sig);
  if (m != MAGIC) return "Keine IMPERIA-Spielstanddatei"; if (sig != d.signature()) return "Der Spielstand gehört zu anderen Spieldaten (Mods geändert?)";
  World t; t.defs = &d; t.brain = brain; t.serialize(a); a.one(h);
  if (a.bad || a.left) return "Spielstand ist beschädigt"; if (h != t.hash()) return "Spielstand ist beschädigt (Prüfsumme)";
  if (!t.valid()) return "Spielstand ist beschädigt (ungültige Werte)";
  *this = t; for (int p = 0; p < nPlayers; p++) { players[p].stats.clear(); recomputeStats(p); } rebuildDerived(); events.clear(); return "";
}
}
