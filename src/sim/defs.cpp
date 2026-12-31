#include "defs.h"
#include <algorithm>
#include <cmath>
#include <cstring>
namespace sim {
int64_t isqrt64(int64_t v) {
  if (v <= 0) return 0;
  int64_t r = int64_t(std::sqrt(double(v)));
  while (r * r > v) --r;
  while ((r + 1) * (r + 1) <= v) ++r;
  return r;
}
int Defs::find(const std::string& id) const { for (size_t i = 0; i < defs.size(); i++) if (defs[i].id == id) return int(i); return -1; }
int Defs::findTech(const std::string& id) const { for (size_t i = 0; i < techs.size(); i++) if (techs[i].id == id) return int(i); return -1; }
int Defs::findFaction(const std::string& id) const { for (size_t i = 0; i < factions.size(); i++) if (factions[i].id == id) return int(i); return -1; }
int Defs::findWeather(const std::string& id) const { for (size_t i = 0; i < weathers.size(); i++) if (weathers[i].id == id) return int(i); return -1; }
int Defs::findMission(const std::string& id) const { for (size_t i = 0; i < missions.size(); i++) if (missions[i].id == id) return int(i); return -1; }
uint32_t Defs::tagBit(const std::string& t) const { for (size_t i = 0; i < tags.size(); i++) if (tags[i] == t) return 1u << i; return 0; }
uint32_t Defs::tag(const std::string& t) {
  if (uint32_t b = tagBit(t)) return b;
  if (tags.size() >= 32) return 0;
  tags.push_back(t); return 1u << (tags.size() - 1);
}
bool Defs::matches(const Def& d, const std::string& sel) const { return sel == "all" || sel == d.id || (d.tags & tagBit(sel)); }

bool Defs::has(int f, int k) const { auto& F = factions[f]; return (defs[k].faction < 0 || defs[k].faction == f) && !(size_t(k) < F.noDef.size() && F.noDef[k]); }
bool Defs::hasTech(int f, int k) const { auto& F = factions[f]; return (techs[k].faction < 0 || techs[k].faction == f) && !(size_t(k) < F.noTech.size() && F.noTech[k]); }
Cost Defs::costFor(int f, int k) const { const Def& d = defs[k]; double m = 1; if (!d.hero.on) for (auto& [sel, v] : factions[f].costMul) if (matches(d, sel)) m *= v; Cost c = d.cost; if (m != 1) for (int& r : c.r) r = r ? std::max(1, int(std::floor(r * m / 5 + .5)) * 5) : 0; return c; }

std::string Defs::link() {
  for (auto& [q, n] : rules.units) if (int k = find(q); k < 0 || defs[size_t(k)].isBuilding) return "rules: Einheit '" + q + "' gibt es nicht";
  for (auto& f : factions) { f.wagon = f.wagonId.empty() ? -1 : find(f.wagonId); if (!f.wagonId.empty() && (f.wagon < 0 || defs[f.wagon].isBuilding)) return "Volk '" + f.id + "': wagon '" + f.wagonId + "' ist keine Einheit"; }
  for (auto& f : factions) { f.noDef.assign(defs.size(), 0); f.noTech.assign(techs.size(), 0); for (auto& id : f.lacksId) { int a = find(id), b = findTech(id); if (a < 0 && b < 0) return "Volk '" + f.id + "': lacks '" + id + "' gibt es nicht"; if (a >= 0) f.noDef[a] = 1; if (b >= 0) f.noTech[b] = 1; } if (int q = find("towncenter"), v = find("villager"); (q >= 0 && f.noDef[q]) || (v >= 0 && f.noDef[v])) return "Volk '" + f.id + "': Dorfzentrum und Dorfbewohner sind Pflicht"; }
  for (auto& d : defs) {
    if (!d.trainAtId.empty()) { d.trainAt = find(d.trainAtId); if (d.trainAt < 0) return "Einheit '" + d.id + "': trainAt '" + d.trainAtId + "' gibt es nicht"; }
    if (!d.trainAlsoId.empty()) { d.trainAlso = find(d.trainAlsoId); if (d.trainAlso < 0) return "Einheit '" + d.id + "': trainAlso '" + d.trainAlsoId + "' gibt es nicht"; }
    auto ref = [&](const std::string& s, int& k) { k = s.empty() ? -1 : find(s); return s.empty() || k >= 0; };
    if (!ref(d.needsId, d.needs) || !ref(d.boostId, d.boost) || !ref(d.armsId, d.arms)) return "'" + d.id + "': Verweis in needs, boost oder arms gibt es nicht";
    if ((d.needs >= 0 && !defs[d.needs].isBuilding) || (d.boost >= 0 && !defs[d.boost].isBuilding) || (d.arms >= 0 && (d.isBuilding || defs[d.arms].isBuilding))) return "'" + d.id + "': needs und boost brauchen ein Gebäude, arms eine Einheit";
    d.tech = d.techId.empty() ? -1 : findTech(d.techId); if (!d.techId.empty() && d.tech < 0) return "'" + d.id + "': requires '" + d.techId + "' gibt es nicht";
    if (!d.isBuilding && d.speed <= 0) return "Einheit '" + d.id + "': speed fehlt";
    if (d.isBuilding && (d.w < 1 || d.h < 1 || d.w > 8 || d.h > 8)) return "Gebäude '" + d.id + "': size ungültig";
    if (d.hp < 1) return "'" + d.id + "': hp ungültig";
  }
  for (auto& t : techs) {
    t.at = find(t.atId); if (t.at < 0) return "Technologie '" + t.id + "': at '" + t.atId + "' gibt es nicht";
    t.require.clear(); t.needOf.clear(); t.renameOf.clear();
    for (auto& r : t.renames) { int k = find(r.first); if (k < 0) return "Technologie '" + t.id + "': upgrade '" + r.first + "' gibt es nicht"; t.renameOf.push_back(k); }
    for (auto& r : t.requiresId) { int k = findTech(r); if (k < 0) return "Technologie '" + t.id + "': requires '" + r + "' gibt es nicht"; t.require.push_back(k); }
    for (auto& r : t.needId) { int k = find(r); if (k < 0) return "Technologie '" + t.id + "': needs '" + r + "' gibt es nicht"; t.needOf.push_back(k); }
  }
  for (auto& m : missions) {
    if (m.players.empty() || m.players.size() > size_t(MAXP)) return "Mission '" + m.id + "': 1 bis 8 Spieler nötig";
    if (!m.weather.empty() && findWeather(m.weather) < 0) return "Mission '" + m.id + "': Wetter '" + m.weather + "' gibt es nicht";
    auto units = [&](const std::vector<std::pair<std::string, int>>& l) { for (auto& u : l) if (int k = find(u.first); k < 0 || defs[k].isBuilding || u.second < 0 || u.second > 200) return false; return true; };
    for (auto& p : m.players) if (findFaction(p.faction) < 0 || !units(p.units)) return "Mission '" + m.id + "': Volk oder Einheit unbekannt";
    for (auto& t : m.triggers) if (t.owner >= int(m.players.size()) || !units(t.units)) return "Mission '" + m.id + "': Ereignis ungültig";
    if (m.goals.empty()) return "Mission '" + m.id + "': keine Ziele";
    for (auto& g : m.goals) { if (g.type == Goal::Build || g.type == Goal::Have) g.ref = find(g.what); else if (g.type == Goal::Tech) g.ref = findTech(g.what); else if (g.type == Goal::Gather) { static const char* r[] = {"food", "wood", "gold", "stone"}; for (int i = 0; i < NRES; i++) if (g.what == r[i]) g.ref = i; } else continue; if (g.ref < 0) return "Mission '" + m.id + "': Ziel '" + g.what + "' gibt es nicht"; }
  }
  if (factions.empty()) return "keine Völker definiert";
  villager = find("villager"); towncenter = find("towncenter"); house = find("house"); farm = find("farm"); wall = find("wall"); gate = find("gate");
  if (villager < 0 || towncenter < 0) return "'villager' und 'towncenter' müssen existieren";
  return "";
}
uint64_t Defs::signature() const {
  uint64_t h = 1469598103934665603ull;
  auto b = [&](const void* p, size_t n) { auto c = static_cast<const unsigned char*>(p); for (size_t i = 0; i < n; i++) { h ^= c[i]; h *= 1099511628211ull; } };
  auto s = [&](const std::string& x) { b(x.data(), x.size() + 1); };
  auto f = [&](double x) { b(&x, sizeof x); };
  for (int v : rules.start) f(v); f(rules.age); f(rules.villagers); f(rules.heroes); for (auto& [q, n] : rules.units) { s(q); f(n); }
  for (auto& d : defs) { s(d.id); f(d.wonder); f(d.hp); f(d.attack); f(d.range); f(d.reload); f(d.armorM); f(d.armorP); f(d.speed); f(d.los); f(d.time); b(d.cost.r, sizeof d.cost.r); f(d.w * 16 + d.h); f(d.heal); f(d.healRange); f(d.shelter); f(d.mounts); f(d.warn); f(d.beacon); f(d.relay); f(d.shore); f(d.yield); f(d.hero.respawn); if (auto& k = d.craft; k.every) for (int v : {k.out, k.amount, k.every, k.fuel, k.range, k.max, int(k.fields), int(k.plants)}) f(v); f(d.fire); if (auto& h = d.hero; h.on) for (int v : {h.heal, h.healRange, h.cooldown, h.auraRange, h.attack, h.speed, h.armor, int(h.steadfast)}) f(v); f(d.guard); f(d.stealth); f(d.gallop); f(d.packs); f(int(d.builds)); f(d.immune); f(d.market); s(d.trainAtId); s(d.trainAlsoId); s(d.needsId); s(d.boostId); s(d.techId); s(d.armsId); f(d.needsRange); f(d.boostRate); f(d.bridge); for (double g : d.gather) f(g); }
  for (auto& t : techs) { s(t.id); f(t.time); b(t.cost.r, sizeof t.cost.r); if (auto& q = t.form; q.on) for (int v : {int(q.tags), q.shape, q.melee, q.pierce, q.speed, q.reload, q.attack}) f(v); for (auto& e : t.effects) { s(e.sel); f(int(e.stat)); f(e.mul); f(e.add); } }
  for (auto& x : factions) { s(x.id); f(x.loot); f(x.wallPosts); f(x.torch); f(x.thicket); f(x.favor); f(x.favorMax); f(x.greenwood); for (auto& q : x.blessings) { s(q.id); for (int v : {q.cost, q.time, q.attack, q.speed, q.gather, q.mend}) f(v); } s(x.wagonId); s(x.lairUnit); f(x.lairCount); f(x.lairLo); f(x.lairHi); for (auto& l : x.lacksId) s(l); for (auto& [q, v] : x.costMul) { s(q); f(v); } for (auto& e : x.effects) { s(e.sel); f(int(e.stat)); f(e.mul); f(e.add); } }
  for (auto& q : seasons) { s(q.id); f(q.length); for (int v : q.farm) f(v); for (auto& c : q.chance) for (int v : c) f(v); }
  for (auto& w : weathers) { s(w.id); f(w.speed); f(w.farm); f(w.range); f(w.los); f(w.fire); f(w.windMin); f(w.windMax); f(w.bolts); }
  for (auto& m : missions) { s(m.id); f(m.timeLimit); f(double(m.players.size())); for (auto& p : m.players) s(p.faction); for (auto& g : m.goals) { f(int(g.type)); s(g.what); f(g.count); } for (auto& t : m.triggers) { f(t.at); f(t.owner); for (auto& u : t.units) { s(u.first); f(u.second); } } }
  return h;
}
}
