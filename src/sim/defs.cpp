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
uint32_t Defs::tagBit(const std::string& t) const { for (size_t i = 0; i < tags.size(); i++) if (tags[i] == t) return 1u << i; return 0; }
uint32_t Defs::tag(const std::string& t) {
  if (uint32_t b = tagBit(t)) return b;
  if (tags.size() >= 32) return 0;
  tags.push_back(t); return 1u << (tags.size() - 1);
}
bool Defs::matches(const Def& d, const std::string& sel) const { return sel == "all" || sel == d.id || (d.tags & tagBit(sel)); }

std::string Defs::link() {
  for (auto& d : defs) {
    if (!d.trainAtId.empty()) { d.trainAt = find(d.trainAtId); if (d.trainAt < 0) return "Einheit '" + d.id + "': trainAt '" + d.trainAtId + "' gibt es nicht"; }
    if (!d.isBuilding && d.speed <= 0) return "Einheit '" + d.id + "': speed fehlt";
    if (d.isBuilding && (d.w < 1 || d.h < 1 || d.w > 8 || d.h > 8)) return "Gebäude '" + d.id + "': size ungültig";
    if (d.hp < 1) return "'" + d.id + "': hp ungültig";
  }
  for (auto& t : techs) {
    t.at = find(t.atId); if (t.at < 0) return "Technologie '" + t.id + "': at '" + t.atId + "' gibt es nicht";
    t.require.clear(); t.needOf.clear();
    for (auto& r : t.requiresId) { int k = findTech(r); if (k < 0) return "Technologie '" + t.id + "': requires '" + r + "' gibt es nicht"; t.require.push_back(k); }
    for (auto& r : t.needId) { int k = find(r); if (k < 0) return "Technologie '" + t.id + "': needs '" + r + "' gibt es nicht"; t.needOf.push_back(k); }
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
  for (auto& d : defs) { s(d.id); f(d.hp); f(d.attack); f(d.range); f(d.reload); f(d.armorM); f(d.armorP); f(d.speed); f(d.los); f(d.time); b(d.cost.r, sizeof d.cost.r); f(d.w * 16 + d.h); for (double g : d.gather) f(g); }
  for (auto& t : techs) { s(t.id); f(t.time); b(t.cost.r, sizeof t.cost.r); for (auto& e : t.effects) { s(e.sel); f(int(e.stat)); f(e.mul); f(e.add); } }
  for (auto& x : factions) { s(x.id); for (auto& e : x.effects) { s(e.sel); f(int(e.stat)); f(e.mul); f(e.add); } }
  return h;
}
}
