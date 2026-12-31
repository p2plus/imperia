#include "script.h"
#include "quickjs.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <sstream>
namespace script {
using namespace sim;
namespace fs = std::filesystem;

// Registrierung in JS; kein Zufall und keine Uhr, damit Partien reproduzierbar bleiben (Zufall: cmd.random()).
static const char* PRELUDE = R"JS(
(function (g) {
  const R = { units: new Map(), buildings: new Map(), techs: new Map(), factions: new Map(), weathers: new Map(), missions: new Map(), think: null };
  const merge = (a, b) => { const o = Object.assign({}, a); for (const k in b) o[k] = (b[k] && typeof b[k] === "object" && !Array.isArray(b[k]) && o[k] && typeof o[k] === "object" && !Array.isArray(o[k])) ? merge(o[k], b[k]) : b[k]; return o; };
  const def = kind => (id, d) => { if (typeof id !== "string" || !id || !d || typeof d !== "object") throw new Error(kind + ": id und Beschreibung nötig"); R[kind].set(id, Object.assign({ id }, d)); };
  g.unit = def("units"); g.building = def("buildings"); g.tech = def("techs"); g.faction = def("factions"); g.weather = def("weathers"); g.mission = def("missions");
  g.patch = (id, d) => { let hit = false; for (const k of ["units", "buildings", "techs", "factions", "weathers", "missions"]) if (R[k].has(id)) { R[k].set(id, merge(R[k].get(id), typeof d === "function" ? d(R[k].get(id)) : d)); hit = true; } if (!hit) throw new Error("patch: '" + id + "' gibt es nicht"); };
  g.ai = f => { if (typeof f !== "function") throw new Error("ai: Funktion erwartet"); R.think = f; };
  g.__registry = () => ({ units: [...R.units.values()], buildings: [...R.buildings.values()], techs: [...R.techs.values()], factions: [...R.factions.values()], weathers: [...R.weathers.values()], missions: [...R.missions.values()] });
  g.__think = (me, cmd) => { if (R.think) R.think(me, cmd); };
  Math.random = () => { throw new Error("Math.random ist gesperrt – cmd.random() verwenden"); };
  delete g.Date;
})(globalThis);
)JS";

struct Script::Impl {
  JSRuntime* rt = nullptr; JSContext* ctx = nullptr; JSValue cmd = JS_UNDEFINED, thinkFn = JS_UNDEFINED; bool ready = false;
  World* w = nullptr; int p = 0; long budget = 0; bool verbose = false; const std::function<void(int, const std::vector<std::string>&)>* sink = nullptr;
  Impl() { open(); }
  ~Impl() { close(); }
  void open() {
    rt = JS_NewRuntime(); JS_SetMemoryLimit(rt, 256u << 20); JS_SetMaxStackSize(rt, 1u << 20); ctx = JS_NewContext(rt); JS_SetContextOpaque(ctx, this);
    // Abbruch nach fester Zahl von Prüfpunkten statt nach Zeit: bleibt deterministisch
    JS_SetInterruptHandler(rt, [](JSRuntime*, void* o) { return --static_cast<Impl*>(o)->budget < 0 ? 1 : 0; }, this);
  }
  void close() { JS_FreeValue(ctx, cmd); JS_FreeValue(ctx, thinkFn); cmd = thinkFn = JS_UNDEFINED; JS_FreeContext(ctx); JS_FreeRuntime(rt); ready = false; }
  std::string error() {
    JSValue e = JS_GetException(ctx); std::string s = str(e); JSValue st = JS_GetPropertyStr(ctx, e, "stack"); if (!JS_IsUndefined(st)) s += "\n" + str(st); JS_FreeValue(ctx, st); JS_FreeValue(ctx, e); return s;
  }
  std::string str(JSValueConst v) { const char* c = JS_ToCString(ctx, v); std::string s = c ? c : ""; if (c) JS_FreeCString(ctx, c); else JS_FreeValue(ctx, JS_GetException(ctx)); return s; }
  // --- Lesen mit Vorgaben ---
  struct Obj { Impl& d; JSValue v; Obj(Impl& d_, JSValue v_) : d(d_), v(v_) {} Obj(const Obj&) = delete; ~Obj() { JS_FreeValue(d.ctx, v); }
    bool has(const char* k) const { JSValue x = JS_GetPropertyStr(d.ctx, v, k); bool r = !JS_IsUndefined(x) && !JS_IsNull(x); JS_FreeValue(d.ctx, x); return r; }
    double num(const char* k, double def = 0) const { JSValue x = JS_GetPropertyStr(d.ctx, v, k); double r = def; if (!JS_IsUndefined(x)) { if (JS_ToFloat64(d.ctx, &r, x) || !std::isfinite(r)) r = def; } JS_FreeValue(d.ctx, x); return r; }
    bool flag(const char* k) const { JSValue x = JS_GetPropertyStr(d.ctx, v, k); bool r = JS_ToBool(d.ctx, x) > 0; JS_FreeValue(d.ctx, x); return r; }
    std::string text(const char* k, const char* def = "") const { JSValue x = JS_GetPropertyStr(d.ctx, v, k); std::string r = JS_IsUndefined(x) || JS_IsNull(x) ? def : d.str(x); JS_FreeValue(d.ctx, x); return r; }
    Obj sub(const char* k) const { return Obj(d, JS_GetPropertyStr(d.ctx, v, k)); }
    int64_t size() const { int64_t n = 0; if (JS_IsArray(v)) JS_GetLength(d.ctx, v, &n); return n; }
    Obj at(int64_t i) const { return Obj(d, JS_GetPropertyUint32(d.ctx, v, uint32_t(i))); }
    std::vector<std::string> list(const char* k) const { std::vector<std::string> r; Obj a = sub(k); for (int64_t i = 0; i < a.size(); i++) { Obj x = a.at(i); r.push_back(d.str(x.v)); } return r; }
    std::vector<std::string> keys() const { std::vector<std::string> r; JSPropertyEnum* t = nullptr; uint32_t n = 0; if (JS_IsObject(v) && !JS_GetOwnPropertyNames(d.ctx, &t, &n, v, JS_GPN_STRING_MASK | JS_GPN_ENUM_ONLY)) { for (uint32_t i = 0; i < n; i++) { const char* c = JS_AtomToCString(d.ctx, t[i].atom); if (c) { r.push_back(c); JS_FreeCString(d.ctx, c); } } JS_FreePropertyEnum(d.ctx, t, n); } return r; }
  };
};

static const char* RES[] = {"food", "wood", "gold", "stone"};
static const char* GATHER[] = {"food", "farm", "hunt", "wood", "gold", "stone"};
static int statIndex(const std::string& s) {
  static const char* n[] = {"hp", "attack", "range", "reload", "armorMelee", "armorPierce", "speed", "los", "carry", "buildRate", "trainTime", "regen"};
  for (int i = 0; i < 12; i++) if (s == n[i]) return i;
  if (s.rfind("gather.", 0) == 0) for (int g = 0; g < NGATHER; g++) if (s.substr(7) == GATHER[g]) return int(StatId::Gather0) + g;
  return s == "plunder" ? int(StatId::Plunder) : -1;
}

std::string Script::loadSource(Defs& out, const std::vector<std::pair<std::string, std::string>>& files) {
  using Obj = Impl::Obj;
  d->close(); d->open(); JSContext* c = d->ctx; d->budget = 100000;
  auto run = [&](const std::string& name, const std::string& src) -> std::string { JSValue r = JS_Eval(c, src.c_str(), src.size(), name.c_str(), JS_EVAL_TYPE_GLOBAL); bool bad = JS_IsException(r); JS_FreeValue(c, r); return bad ? name + ": " + d->error() : ""; };
  if (auto e = run("prelude.js", PRELUDE); !e.empty()) return e;
  // jede Datei bekommt einen eigenen Block, damit const-Namen nicht kollidieren
  for (auto& f : files) if (auto e = run(f.first, "{" + f.second + "\n}"); !e.empty()) return e;
  Defs D; std::string err; JSValue glob = JS_GetGlobalObject(c); JSValue fn = JS_GetPropertyStr(c, glob, "__registry"); d->thinkFn = JS_GetPropertyStr(c, glob, "__think"); JS_FreeValue(c, glob);
  Obj reg(*d, JS_Call(c, fn, JS_UNDEFINED, 0, nullptr)); JS_FreeValue(c, fn); if (JS_IsException(reg.v)) return d->error();
  auto fail = [&](const std::string& m) { if (err.empty()) err = m; };
  auto cost = [&](const Obj& o) { Cost k; Obj x = o.sub("cost"); for (auto& n : x.keys()) { int r = -1; for (int i = 0; i < NRES; i++) if (n == RES[i]) r = i; if (r < 0) fail("'" + o.text("id") + "': Rohstoff '" + n + "' gibt es nicht"); else k.r[r] = std::max(0, int(x.num(n.c_str()))); } return k; };
  auto effects = [&](const Obj& o) { std::vector<Effect> v; Obj a = o.sub("effects"); for (int64_t i = 0; i < a.size(); i++) { Obj e = a.at(i); int s = statIndex(e.text("stat")); if (s < 0) { fail("'" + o.text("id") + "': stat '" + e.text("stat") + "' gibt es nicht"); continue; } v.push_back({StatId(s), e.text("sel", "all"), e.num("mul", 1), e.num("add", 0)}); } return v; };
  auto time = [](double s) { return std::max(1, int(std::lround(s * TPS))); };
  Obj fa = reg.sub("factions");
  for (int64_t i = 0; i < fa.size(); i++) { Obj o = fa.at(i); Faction f; f.id = o.text("id"); f.name = o.text("name", f.id.c_str()); f.adjective = o.text("adjective"); f.motto = o.text("motto"); f.desc = o.text("desc"); f.uniqueId = o.text("unique"); f.uniqueTechId = o.text("uniqueTech"); f.music = int(o.num("music")); f.order = int(o.num("order", 99)); f.leaders = o.list("leaders"); f.effects = effects(o); f.lacksId = o.list("lacks"); f.wagonId = o.text("wagon"); f.strong = o.list("strong"); f.weak = o.list("weak"); f.wallPosts = std::clamp(int(o.num("wallPosts")), 0, 1); f.torch = std::clamp(int(o.num("torch")), 0, 60); f.thicket = std::clamp(int(o.num("thicket")), 0, 80); { Obj q = o.sub("ambush"); if (JS_IsObject(q.v)) { f.lairUnit = q.text("unit"); f.lairCount = std::clamp(int(q.num("count", 5)), 1, 12); f.lairLo = std::clamp(int(q.num("from", 120)), 10, 3600) * TPS; f.lairHi = std::clamp(int(q.num("to", 180)), 10, 3600) * TPS; if (f.lairHi < f.lairLo) f.lairHi = f.lairLo; } } f.loot = std::clamp(int(o.num("loot")), 0, 200); { Obj q = o.sub("costs"); if (JS_IsObject(q.v)) for (auto& k : q.keys()) f.costMul.push_back({k, std::clamp(q.num(k.c_str(), 1), 0.1, 10.0)}); } D.factions.push_back(f); }
  std::stable_sort(D.factions.begin(), D.factions.end(), [](const Faction& a, const Faction& b) { return a.order < b.order; });   // feste Reihenfolge, damit neue Völker keine Nummern verschieben
  auto entity = [&](const Obj& o, bool bld) {
    Def e; e.id = o.text("id"); e.name = o.text("name", e.id.c_str()); e.desc = o.text("desc"); e.icon = o.text("icon"); e.model = o.text("model", e.id.c_str()); e.isBuilding = bld; e.age = std::clamp(int(o.num("age", 1)), 1, 3); e.time = time(o.num("time", 10)); e.cost = cost(o);
    if (o.has("faction")) { e.faction = D.findFaction(o.text("faction")); if (e.faction < 0) fail("'" + e.id + "': Volk '" + o.text("faction") + "' gibt es nicht"); }
    for (auto& t : o.list("tags")) if (uint32_t b = D.tag(t)) e.tags |= b; else fail("zu viele tags (höchstens 32)");
    e.hp = o.num("hp", 1); e.attack = o.num("attack"); e.range = o.num("range"); e.reload = o.num("reload", 1.6); e.speed = o.num("speed"); e.los = o.num("los", 5); e.carry = o.num("carry"); e.build = o.num("buildRate", bld ? 1 : 0); e.train = o.num("trainTime", 1); e.regen = o.num("regen"); e.stealth = !bld && o.flag("stealth"); e.gallop = !bld && o.flag("gallop"); e.packs = bld && o.flag("packs"); if (!bld) for (auto& t : o.list("builds")) e.builds |= D.tag(t);
    { Obj a = o.sub("armor"); if (JS_IsObject(a.v)) { e.armorM = a.num("melee"); e.armorP = a.num("pierce"); } } { Obj g = o.sub("gather"); if (JS_IsObject(g.v)) for (int k = 0; k < NGATHER; k++) e.gather[k] = g.num(GATHER[k]); }
    std::string t = o.text("type", "melee"); e.dmg = t == "pierce" ? PIERCE : t == "siege" ? SIEGE : MELEE; std::string pr = o.text("projectile"); e.proj = pr == "arrow" ? ProjKind::Arrow : pr == "boulder" ? ProjKind::Boulder : ProjKind::None;
    e.splash = int(o.num("splash") * ONE); e.minRange = int(o.num("minRange") * ONE); { Obj b = o.sub("bonus"); for (auto& k : b.keys()) if (uint32_t bit = D.tag(k)) e.bonus.push_back({bit, int(b.num(k.c_str()))}); }
    e.fire = std::clamp(int(o.num("fire")), 0, 1000); { Obj q = o.sub("hero"); if (JS_IsObject(q.v)) { auto& h = e.hero; h.on = true; auto pc = [&](const char* k) { return std::clamp(int(std::lround(q.num(k, 1) * 100)), 10, 500); }; h.title = q.text("title"); h.pro = q.text("pro"); h.con = q.text("con"); h.heal = std::clamp(int(q.num("heal")), 0, 10000); h.healRange = int(std::clamp(q.num("healRange", 6), 0.0, 20.0) * ONE); h.cooldown = time(std::clamp(q.num("cooldown", 60), 1.0, 3600.0)); h.auraRange = int(std::clamp(q.num("auraRange", 6), 0.0, 20.0) * ONE); h.attack = pc("attack"); h.speed = pc("speed"); h.armor = std::clamp(int(q.num("armor")), 0, 50); h.steadfast = q.flag("steadfast"); } }
    e.techId = o.text("requires"); e.armsId = o.text("arms"); e.radius = std::clamp(int(o.num("radius", .24) * ONE), 50, 700); e.pop = int(o.num("pop", 1)); e.trainAtId = o.text("trainAt"); e.trainAlsoId = o.text("trainAlso"); e.preferBuildings = o.text("prefer") == "building";
    if (bld) { auto s = o.sub("size"); if (s.size() == 2) { Obj a = s.at(0), b = s.at(1); int32_t x = 1, y = 1; JS_ToInt32(c, &x, a.v); JS_ToInt32(c, &y, b.v); e.w = x; e.h = y; } for (auto& r : o.list("drop")) for (int k = 0; k < NRES; k++) if (r == RES[k]) e.drop |= uint8_t(1 << k); e.food = int(o.num("food")); e.walkable = o.flag("walkable"); e.gate = o.flag("gate"); e.line = o.flag("line"); e.bridge = o.flag("bridge"); e.walkable |= e.bridge; e.needsId = o.text("needs"); e.needsRange = std::clamp(int(o.num("needsRange", 8)), 0, 60); e.boostId = o.text("boost"); e.boostRate = std::clamp(o.num("boostRate", 1), 0.1, 10.0); e.market = o.flag("market"); e.shelter = std::clamp(int(o.num("shelter")), 0, 100); e.mounts = std::clamp(int(o.num("mounts")), 0, 12); e.warn = std::clamp(o.num("warn"), 0.0, 30.0); e.beacon = std::clamp(o.num("beacon"), 0.0, 200.0); e.relay = std::clamp(o.num("relay"), 0.0, 30.0); if (o.has("guard")) e.guard = D.tag(o.text("guard")); for (auto& r : o.list("immune")) { if (r == "melee") e.immune |= 1 << MELEE; else if (r == "pierce") e.immune |= 1 << PIERCE; else if (r == "siege") e.immune |= 1 << SIEGE; else fail("'" + e.id + "': immune kennt nur melee, pierce und siege"); } e.heal = std::clamp(o.num("heal"), 0.0, 1000.0); e.healRange = std::clamp(o.num("healRange"), 0.0, 30.0); }
    if (D.find(e.id) >= 0) fail("'" + e.id + "' ist doppelt vergeben"); D.defs.push_back(e); };
  { Obj a = reg.sub("units"); for (int64_t i = 0; i < a.size(); i++) { Obj o = a.at(i); entity(o, false); } } { Obj a = reg.sub("buildings"); for (int64_t i = 0; i < a.size(); i++) { Obj o = a.at(i); entity(o, true); } }
  Obj ta = reg.sub("techs");
  for (int64_t i = 0; i < ta.size(); i++) { Obj o = ta.at(i); Tech t; t.id = o.text("id"); t.name = o.text("name", t.id.c_str()); t.desc = o.text("desc"); t.icon = o.text("icon", "icon_age"); t.atId = o.text("at"); t.age = std::clamp(int(o.num("age", 1)), 1, 3); t.ageUp = int(o.num("ageUp")); t.time = time(o.num("time", 20)); t.cost = cost(o); t.requiresId = o.list("requires"); t.effects = effects(o); { Obj u = o.sub("upgrade"); if (JS_IsObject(u.v)) for (auto& k : u.keys()) t.renames.push_back({k, u.text(k.c_str())}); }
    if (o.has("faction")) { t.faction = D.findFaction(o.text("faction")); if (t.faction < 0) fail("'" + t.id + "': Volk gibt es nicht"); } { Obj n = o.sub("needs"); if (JS_IsObject(n.v)) { t.needCount = int(n.num("count")); t.needId = n.list("of"); } } t.free = o.flag("free"); { Obj q = o.sub("formation"); if (JS_IsObject(q.v)) { auto& F = t.form; F.on = true; F.name = q.text("name", t.name.c_str()); F.desc = q.text("desc"); for (auto& g : q.list("who")) F.tags |= D.tag(g); std::string s = q.text("shape", "block"); F.shape = s == "line" ? 1 : s == "wings" ? 2 : s == "wedge" ? 3 : s == "checker" ? 4 : 0; F.slot = std::clamp(int(q.num("slot", 1)), 1, 2); auto pc = [&](const char* k) { return std::clamp(int(std::lround(q.num(k, 1) * 100)), 10, 300); }; F.melee = pc("melee"); F.pierce = pc("pierce"); F.speed = pc("speed"); F.reload = pc("reload"); F.attack = pc("attack"); } } D.techs.push_back(t); }
  auto pairs = [&](const Obj& o) { std::vector<std::pair<std::string, int>> v; for (auto& k : o.keys()) v.push_back({k, int(o.num(k.c_str()))}); return v; };
  { Obj a = reg.sub("weathers"); for (int64_t i = 0; i < a.size(); i++) { Obj o = a.at(i); WeatherDef w; w.id = o.text("id"); w.name = o.text("name", w.id.c_str()); w.desc = o.text("desc"); w.look = o.text("look", "clear"); w.speed = std::clamp(int(o.num("speed", 1) * 1000), 200, 2000); w.farm = std::clamp(int(o.num("farm", 1) * 1000), 0, 5000); w.range = o.num("range"); w.los = int(o.num("los")); w.fire = !o.has("fire") || o.flag("fire"); w.bolts = o.has("bolts") ? std::max(20, time(o.num("bolts"))) : 0; { Obj q = o.sub("wind"); if (q.size() == 2) { Obj x = q.at(0), y = q.at(1); double u = 0, v = 0; JS_ToFloat64(c, &u, x.v); JS_ToFloat64(c, &v, y.v); w.windMin = std::clamp(int(u * 1000), 0, 1000); w.windMax = std::clamp(int(v * 1000), 0, 1000); } } Obj t = o.sub("time"), c3 = o.sub("chance"); if (t.size() == 2) { Obj x = t.at(0), y = t.at(1); double u = 40, v = 90; JS_ToFloat64(c, &u, x.v); JS_ToFloat64(c, &v, y.v); w.minTime = time(u); w.maxTime = time(v); } for (int k = 0; k < 3 && k < c3.size(); k++) { Obj x = c3.at(k); double u = 0; JS_ToFloat64(c, &u, x.v); w.chance[k] = std::max(0, int(u)); } D.weathers.push_back(w); } }
  { Obj a = reg.sub("missions"); static const char* GT[] = {"conquer", "build", "have", "age", "tech", "gather", "kill", "raze", "survive"};
    for (int64_t i = 0; i < a.size(); i++) { Obj o = a.at(i); Mission m; m.id = o.text("id"); m.campaign = o.text("campaign"); m.title = o.text("title", m.id.c_str()); m.briefing = o.text("briefing"); m.victory = o.text("victory"); m.seed = uint64_t(o.num("seed", 1)); m.size = int(o.num("size", 96)); m.climate = std::clamp(int(o.num("climate")), 0, 2); m.weather = o.text("weather"); m.timeLimit = int(o.num("timeLimit") * TPS);
      Obj ps = o.sub("players"); for (int64_t k = 0; k < ps.size(); k++) { Obj q = ps.at(k); MissionPlayer p; p.faction = q.text("faction"); p.name = q.text("name"); p.difficulty = std::clamp(int(q.num("difficulty", 2)), 0, NLEVELS - 1); p.team = int(q.num("team", -1)); p.peace = int(q.num("peace")); p.age = int(q.num("age", 1)); Obj r = q.sub("res"); if (JS_IsObject(r.v)) for (int z = 0; z < NRES; z++) p.res[z] = int(r.num(RES[z], p.res[z])); p.units = pairs(q.sub("units")); m.players.push_back(p); }
      Obj gs = o.sub("goals"); for (int64_t k = 0; k < gs.size(); k++) { Obj q = gs.at(k); Objective g; std::string t = q.text("type"); int ty = -1; for (int z = 0; z < 9; z++) if (t == GT[z]) ty = z; if (ty < 0) { fail("Mission '" + m.id + "': Zielart '" + t + "' gibt es nicht"); continue; } g.type = Goal(ty); g.text = q.text("text"); g.what = q.text("what"); g.count = std::max(1, int(q.num("count", 1))); m.goals.push_back(g); }
      Obj ts = o.sub("events"); for (int64_t k = 0; k < ts.size(); k++) { Obj q = ts.at(k); Trigger t; t.at = time(q.num("at")); t.text = q.text("text"); t.owner = int(q.num("player", -1)); t.units = pairs(q.sub("units")); t.attack = q.flag("attack"); Obj r = q.sub("res"); if (JS_IsObject(r.v)) for (int z = 0; z < NRES; z++) t.res[z] = int(r.num(RES[z])); m.triggers.push_back(t); }
      D.missions.push_back(m); } }
  for (auto* list : {&D.techs}) for (auto& t : *list) for (auto& e : t.effects) if (e.sel != "all" && e.sel != "player" && D.find(e.sel) < 0 && !D.tagBit(e.sel)) fail("'" + t.id + "': sel '" + e.sel + "' trifft nichts");
  if (err.empty()) err = D.link();
  if (err.empty()) { out = D; d->ready = true; }
  return err;
}

std::string Script::load(Defs& out, const std::string& dir, const std::vector<std::string>& mods) {
  std::vector<std::pair<std::string, std::string>> files; std::error_code ec; modsLoaded.clear();
  auto add = [&](const std::string& p, bool mod) { std::vector<fs::path> l; for (auto& e : fs::directory_iterator(p, ec)) if (e.path().extension() == ".js" && e.path().filename().string()[0] != '.') l.push_back(e.path()); std::sort(l.begin(), l.end());
    for (auto& f : l) { std::ifstream in(f, std::ios::binary); std::stringstream s; s << in.rdbuf(); files.push_back({f.filename().string(), s.str()}); if (mod) modsLoaded.push_back(f.filename().string()); } };
  add(dir, false); add(dir + "/factions", false); add(dir + "/ai", false); if (files.empty()) return "Keine Spieldaten in " + dir;
  for (auto& m : mods) add(m, true);
  return loadSource(out, files);
}

// ---------------------------------------------------------------- KI-Schnittstelle: sieht nur, was der Spieler auch sieht
struct Api {
  using Impl = Script::Impl; using A = JSValueConst*;
  static Impl& d(JSContext* c) { return *static_cast<Impl*>(JS_GetContextOpaque(c)); }
  static double num(JSContext* c, int n, A a, int i, double def = 0) { double v = def; if (i < n && !JS_IsUndefined(a[i])) { if (JS_ToFloat64(c, &v, a[i])) { JS_FreeValue(c, JS_GetException(c)); v = def; } if (!std::isfinite(v)) v = def; } return v; }
  static std::string str(JSContext* c, int n, A a, int i) { return i < n ? d(c).str(a[i]) : ""; }
  static std::vector<Id> ids(JSContext* c, int n, A a, int i) { std::vector<Id> r; if (i >= n) return r; if (!JS_IsArray(a[i])) { double v = num(c, n, a, i); if (v > 0) r.push_back(Id(v)); return r; } int64_t l = 0; JS_GetLength(c, a[i], &l); for (int64_t k = 0; k < std::min<int64_t>(l, 500); k++) { JSValue x = JS_GetPropertyUint32(c, a[i], uint32_t(k)); double v = 0; JS_ToFloat64(c, &v, x); JS_FreeValue(c, x); if (v > 0) r.push_back(Id(v)); } return r; }
  static int tile(double v) { return int(std::floor(std::clamp(v, -10.0, 1000.0) * ONE)); }
  static JSValue xy(JSContext* c, double x, double y) { JSValue o = JS_NewObject(c); JS_SetPropertyStr(c, o, "x", JS_NewFloat64(c, x)); JS_SetPropertyStr(c, o, "y", JS_NewFloat64(c, y)); return o; }
  static JSValue order(JSContext* c, int n, A a, CmdType t, bool target) { auto& I = d(c); Command k; k.type = t; k.player = int8_t(I.p); k.units = ids(c, n, a, 0); if (k.units.empty()) return JS_FALSE; if (target) { k.target = Id(num(c, n, a, 1)); if (auto* e = I.w->get(k.target)) k.pos = e->pos; } else { k.pos = {tile(num(c, n, a, 1)), tile(num(c, n, a, 2))}; if (t == CmdType::Move || t == CmdType::AttackMove) { k.def = int16_t(std::clamp(num(c, n, a, 3, -1), -1.0, 5.0)); k.queue = num(c, n, a, 4) != 0; } } I.w->issue(k); return JS_TRUE; }
#define FN(name) static JSValue name(JSContext* c, JSValueConst, int n, A a)
  FN(move) { return order(c, n, a, CmdType::Move, false); } FN(attackMove) { return order(c, n, a, CmdType::AttackMove, false); } FN(attack) { return order(c, n, a, CmdType::Attack, true); }
  FN(gather) { return order(c, n, a, CmdType::Gather, true); } FN(work) { return order(c, n, a, CmdType::Build, true); } FN(rally) { return order(c, n, a, CmdType::Rally, false); } FN(remove) { return order(c, n, a, CmdType::Delete, false); }
  FN(arm) { auto& I = d(c); int v = I.w->defs->defs[I.w->defs->villager].arms; if (v < 0 || !I.w->available(I.p, v)) return JS_FALSE; return order(c, n, a, CmdType::Arm, true); }
  FN(disarm) { return order(c, n, a, CmdType::Disarm, true); }
  FN(shelter) { return order(c, n, a, CmdType::Shelter, true); }     // shelter(ids, gebäude): in Deckung gehen
  FN(release) { return order(c, n, a, CmdType::Release, true); }     // release([gebäude]): alle kehren an ihre Arbeit zurück
  FN(ability) { return order(c, n, a, CmdType::Ability, false); }    // ability(ids): Heilruf des Helden
  FN(pack) { return order(c, n, a, CmdType::Pack, true); }         // pack([gebäude]): Lager auf Wagen laden (nur Wandervölker)
  FN(settle) { auto& I = d(c); Command k; k.type = CmdType::Settle; k.player = int8_t(I.p); k.units = ids(c, n, a, 0); k.pos = {int(num(c, n, a, 1)), int(num(c, n, a, 2))}; if (k.units.empty()) return JS_FALSE; I.w->issue(k); return JS_TRUE; }   // settle(wagen, x, y): dort wieder aufschlagen, x und y wie bei build
  FN(patrol) { return order(c, n, a, CmdType::Patrol, false); }     // patrol(ids, x, y): zwischen hier und dort hin und her
  FN(explore) { return order(c, n, a, CmdType::Explore, true); }     // explore(ids): Kundschafter erkunden selbstständig
  FN(reach) { auto& I = d(c); return JS_NewBool(c, I.w->reaches(I.p, {tile(num(c, n, a, 0)), tile(num(c, n, a, 1))}, Id(num(c, n, a, 2)))); }   // reach(x, y, gebäude): Weg frei, ohne Mauern einzureißen?
  // planWall(innen, außen, höchstens, tore) -> { walls: [{x,y}], gates: [{x,y,v}] } oder null
  FN(planWall) { auto& I = d(c); World::WallPlan w; if (!I.w->planWall(I.p, int(std::clamp(num(c, n, a, 0, 12), 5.0, 30.0)), int(std::clamp(num(c, n, a, 1, 22), 8.0, 40.0)), int(std::clamp(num(c, n, a, 2, 60), 1.0, 200.0)), int(std::clamp(num(c, n, a, 3, 2), 0.0, 6.0)), w, num(c, n, a, 4) != 0)) return JS_NULL;
    JSValue o = JS_NewObject(c), l = JS_NewArray(c), g = JS_NewArray(c); uint32_t k = 0; for (auto& t : w.walls) JS_SetPropertyUint32(c, l, k++, xy(c, t.x, t.y)); k = 0; for (auto& t : w.gates) { JSValue q = xy(c, t.pos.x, t.pos.y); JS_SetPropertyStr(c, q, "v", JS_NewBool(c, t.rot)); JS_SetPropertyUint32(c, g, k++, q); } JS_SetPropertyStr(c, o, "walls", l); JS_SetPropertyStr(c, o, "gates", g); return o; }
  FN(canPlace) { auto& I = d(c); int k = I.w->defs->find(str(c, n, a, 0)); int x = int(num(c, n, a, 1)), y = int(num(c, n, a, 2)); bool rot = num(c, n, a, 3) != 0; return JS_NewBool(c, k >= 0 && I.w->defs->defs[k].isBuilding && I.w->canPlace(I.p, k, x, y, rot) && (I.w->defs->defs[k].line || I.w->defs->defs[k].gate || I.w->occ[I.w->idx(x, y)] || I.w->keepsOpen(k, x, y, rot))); }   // Mauern sollen Wege versperren; gegen das eigene Einmauern wacht sealsOff
  FN(unmount) { auto& I = d(c); Command k; k.type = CmdType::Release; k.player = int8_t(I.p); k.units = ids(c, n, a, 0); k.def = 1; if (k.units.empty()) return JS_FALSE; I.w->issue(k); return JS_TRUE; }   // Geschütze und Schützen kommen vom Turm herunter
  // ring() -> Nummern: inner = eigene Wallstücke, an die von außen niemand mehr kommt, outer = der wirkliche Außenring, out = Gebäude vor dem Wall
  FN(ring) { auto& I = d(c); World::Ring r; I.w->ring(I.p, r); JSValue o = JS_NewObject(c); auto put = [&](const char* k, const std::vector<Id>& v) { JSValue l = JS_NewArray(c); uint32_t i = 0; for (Id q : v) JS_SetPropertyUint32(c, l, i++, JS_NewFloat64(c, double(q))); JS_SetPropertyStr(c, o, k, l); }; put("inner", r.inner); put("outer", r.outer); put("out", r.out); return o; }
  FN(ambushSpot) { auto& I = d(c); V2 t; bool r = false; if (!I.w->ambushSpot(I.p, t, r)) return JS_NULL; JSValue o = xy(c, t.x, t.y); JS_SetPropertyStr(c, o, "v", JS_NewBool(c, r)); return o; }   // Tor in den eigenen Wall, wo ein Hinterhalt möglich ist
  FN(linked) { auto& I = d(c); return JS_NewBool(c, I.w->linked(I.p, int(std::clamp(num(c, n, a, 0), 0.0, 1000.0)), int(std::clamp(num(c, n, a, 1), 0.0, 1000.0)))); }   // führt ein Fußweg von daheim dorthin?
  // planBridge(x, y) oder planBridge("gold"): beste Querung dorthin mit Bauteilen in Baureihenfolge, null = keine
  FN(planBridge) { auto& I = d(c); World& w = *I.w; V2 to; if (n > 0 && JS_IsString(a[0])) { std::string s = str(c, n, a, 0); Id id = w.farNode(I.p, s == "gold" ? int(NodeType::Gold) : s == "stone" ? int(NodeType::Stone) : int(NodeType::Tree)); Node* q = w.node(id); if (!q) return JS_NULL; to = {q->tx, q->ty}; } else to = {std::clamp(tile(num(c, n, a, 0)) / ONE, 0, w.W - 1), std::clamp(tile(num(c, n, a, 1)) / ONE, 0, w.H - 1)};
    World::Crossing k; if (!w.planBridge(I.p, to, k)) return JS_NULL; JSValue o = xy(c, k.at.x, k.at.y), l = JS_NewArray(c); JS_SetPropertyStr(c, o, "tx", JS_NewInt32(c, to.x)); JS_SetPropertyStr(c, o, "ty", JS_NewInt32(c, to.y)); JS_SetPropertyStr(c, o, "len", JS_NewInt32(c, k.len)); JS_SetPropertyStr(c, o, "gain", JS_NewInt32(c, k.gain)); JS_SetPropertyStr(c, o, "v", JS_NewBool(c, k.vert)); uint32_t m = 0; auto piece = [&](int t) { JS_SetPropertyUint32(c, l, m++, xy(c, k.at.x + (k.vert ? 0 : t), k.at.y + (k.vert ? t : 0))); };
    const V2 s{w.players[I.p].start.x / ONE, w.players[I.p].start.y / ONE}; uint32_t my = w.component(I.p, k.at.x - (k.vert ? 0 : 1), k.at.y - (k.vert ? 1 : 0)), hm = 0; for (int r = 0; r < 7 && !hm; r++) for (int y = s.y - r; y <= s.y + r && !hm; y++) for (int x = s.x - r; x <= s.x + r && !hm; x++) hm = w.component(I.p, x, y);
    if (my == hm) for (int t = -1;; t += 2) { piece(t); if (t + 1 >= k.len - 1) break; } else for (int t = k.len - 1;; t -= 2) { piece(t); if (t <= 0) break; } JS_SetPropertyStr(c, o, "parts", l); return o; }
  FN(terrain) { auto& I = d(c); int x = int(std::floor(num(c, n, a, 0, -1))), y = int(std::floor(num(c, n, a, 1, -1))); if (!I.w->explored(I.p, x, y)) return JS_NULL; static const char* t[] = {"grass", "sand", "water", "mountain", "dirt", "ford"}; const Ent* b = I.w->get(I.w->occ[I.w->idx(x, y)]); return JS_NewString(c, b && I.w->def(*b).bridge && b->done ? "bridge" : t[std::min<int>(5, I.w->terrain[I.w->idx(x, y)])]); }
  FN(train) { auto& I = d(c); int k = I.w->defs->find(str(c, n, a, 0)); if (k < 0 || !I.w->available(I.p, k) || !I.w->canAfford(I.p, I.w->costOf(I.p, k))) return JS_FALSE; Command m; m.type = CmdType::Train; m.player = int8_t(I.p); m.def = int16_t(k); if (n > 1) m.units = ids(c, n, a, 1); else for (auto& e : I.w->ents) if (e.alive && e.owner == I.p && e.building && e.done && (e.def == I.w->defs->defs[k].trainAt || e.def == I.w->defs->defs[k].trainAlso)) m.units.push_back(e.id); if (m.units.empty()) return JS_FALSE; I.w->issue(m); return JS_TRUE; }
  FN(research) { auto& I = d(c); int k = I.w->defs->findTech(str(c, n, a, 0)); if (k < 0 || !I.w->techAvailable(I.p, k) || !I.w->canAfford(I.p, I.w->defs->techs[k].cost)) return JS_FALSE; Command m; m.type = CmdType::Research; m.player = int8_t(I.p); m.def = int16_t(k); for (auto& e : I.w->ents) if (e.alive && e.owner == I.p && e.building && e.done && e.def == I.w->defs->techs[k].at) m.units.push_back(e.id); if (m.units.empty()) return JS_FALSE; I.w->issue(m); return JS_TRUE; }
  FN(build) { auto& I = d(c); int k = I.w->defs->find(str(c, n, a, 0)); if (k < 0) return JS_FALSE; Command m; m.type = CmdType::Place; m.player = int8_t(I.p); m.def = int16_t(k); m.pos = {int(num(c, n, a, 1)), int(num(c, n, a, 2))}; m.units = ids(c, n, a, 3); m.rotated = num(c, n, a, 4) != 0; m.queue = num(c, n, a, 5) != 0; if (m.units.empty() || !I.w->available(I.p, k) || !I.w->canAfford(I.p, I.w->costOf(I.p, k)) || !I.w->canPlace(I.p, k, m.pos.x, m.pos.y, m.rotated)) return JS_FALSE; I.w->issue(m); return JS_TRUE; }
  FN(trade) { auto& I = d(c); bool buy = str(c, n, a, 0) == "buy"; std::string s = str(c, n, a, 1); for (int r = 0; r < NRES; r++) if (r != GOLD && s == RES[r]) { if (!I.w->canTrade(I.p)) return JS_FALSE; Command m; m.type = CmdType::Trade; m.player = int8_t(I.p); m.def = int16_t(r + (buy ? NRES : 0)); I.w->issue(m); return JS_TRUE; } return JS_FALSE; }
  FN(can) { auto& I = d(c); std::string s = str(c, n, a, 0); int k = I.w->defs->find(s); if (k >= 0) return JS_NewBool(c, I.w->available(I.p, k)); k = I.w->defs->findTech(s); return JS_NewBool(c, k >= 0 && I.w->techAvailable(I.p, k) && I.w->countDone(I.p, I.w->defs->techs[k].at) > 0); }
  FN(cost) { auto& I = d(c); std::string s = str(c, n, a, 0); const Cost* k = nullptr; Cost own; int i = I.w->defs->find(s); if (i >= 0) { own = I.w->costOf(I.p, i); k = &own; } else if ((i = I.w->defs->findTech(s)) >= 0) k = &I.w->defs->techs[i].cost; JSValue o = JS_NewObject(c); for (int r = 0; r < NRES; r++) JS_SetPropertyStr(c, o, RES[r], JS_NewInt32(c, k ? k->r[r] : 0)); return o; }
  // route(x1, y1, x2, y2): Anmarschweg als Punkte alle zwei Kacheln, leer, wenn kein Landweg besteht
  FN(route) { auto& I = d(c); auto t = [&](int i) { return int(std::clamp(num(c, n, a, i), 0.0, 1000.0)); }; auto r = I.w->route({t(0), t(1)}, {t(2), t(3)}); JSValue o = JS_NewArray(c); uint32_t k = 0; for (size_t i = 0; i < r.size(); i += 2) JS_SetPropertyUint32(c, o, k++, xy(c, r[i].x + .5, r[i].y + .5)); return o; }
  FN(findNode) { auto& I = d(c); std::string s = str(c, n, a, 0); int k = -1; for (int g = 0; g < NGATHER; g++) if (s == GATHER[g]) k = g; if (k < 0 || k == G_FARM) return JS_NULL; double x = num(c, n, a, 1), y = num(c, n, a, 2); Id id = I.w->nearestNode(I.p, k, {tile(x), tile(y)}, int(std::clamp(num(c, n, a, 3, 20), 1.0, 250.0)), true); if (!id) return JS_NULL; V2 q = I.w->node(id)->pos; double nx = double(q.x) / ONE, ny = double(q.y) / ONE; JSValue o = xy(c, nx, ny); JS_SetPropertyStr(c, o, "id", JS_NewFloat64(c, id)); JS_SetPropertyStr(c, o, "dist", JS_NewFloat64(c, std::sqrt((nx - x) * (nx - x) + (ny - y) * (ny - y)))); return o; }
  // Bauplatz: nächste freie Stelle um (x,y) mit Abstand gap zu Gebäuden; minR hält Abstand zur Mitte
  FN(placeNear) { auto& I = d(c); World& w = *I.w; int k = w.defs->find(str(c, n, a, 0)); if (k < 0) return JS_NULL; double x = num(c, n, a, 1), y = num(c, n, a, 2), r0 = num(c, n, a, 3), r1 = std::min(30.0, num(c, n, a, 4, 12)); int gap = std::clamp(int(num(c, n, a, 5, 1)), 0, 3); const Def& D = w.defs->defs[k]; double best = 1e18; int bx = 0, by = 0; std::vector<int> road; if (n > 6 && JS_IsArray(a[6])) for (uint32_t i = 0; i < 1200; i++) { JSValue q = JS_GetPropertyUint32(c, a[6], i); if (JS_IsUndefined(q)) { JS_FreeValue(c, q); break; } int32_t z = 0; JS_ToInt32(c, &z, q); JS_FreeValue(c, q); road.push_back(std::clamp<int32_t>(z, -4, 4096)); }
    std::vector<uint8_t> hold; if (!road.empty()) { hold.assign(size_t(w.W) * w.H, 0); for (size_t i = 0; i + 1 < road.size(); i += 2) for (int v = road[i + 1] - 1; v <= road[i + 1] + 1; v++) for (int u = road[i] - 1; u <= road[i] + 1; u++) if (w.inMap(u, v)) hold[size_t(w.idx(u, v))] = 1; }   // [x, y, x, y …]: Straßen, die frei bleiben
    auto my = w.component(I.p, int(w.players[I.p].start.x / ONE) - 3, int(w.players[I.p].start.y / ONE)); (void)my;
    for (int ty = int(y - r1) - D.h; ty <= y + r1; ty++) for (int tx = int(x - r1) - D.w; tx <= x + r1; tx++) { double cx = tx + D.w * .5 - x, cy = ty + D.h * .5 - y, q = cx * cx + cy * cy; if (q < r0 * r0 || q > r1 * r1 || q >= best || !w.canPlace(I.p, k, tx, ty, false)) continue; bool ok = true; if (!hold.empty()) for (int v = ty; v < ty + D.h && ok; v++) for (int u = tx; u < tx + D.w && ok; u++) ok = !hold[size_t(w.idx(u, v))]; if (!ok) continue;
      for (int v = ty - gap; v < ty + D.h + gap && ok; v++) for (int u = tx - gap; u < tx + D.w + gap; u++) if (w.inMap(u, v) && (w.occ[w.idx(u, v)] || (gap && w.nodeAt[w.idx(u, v)] && w.nodes[w.nodeAt[w.idx(u, v)] - 1].type != NodeType::Tree && w.explored(I.p, u, v)))) { ok = false; break; } if (!ok || !w.keepsOpen(k, tx, ty, false)) continue; best = q; bx = tx; by = ty; }
    return best > 1e17 ? JS_NULL : xy(c, bx, by); }
  FN(explored) { auto& I = d(c); return JS_NewBool(c, I.w->explored(I.p, int(num(c, n, a, 0)), int(num(c, n, a, 1)))); }
  FN(visible) { auto& I = d(c); return JS_NewBool(c, I.w->visible(I.p, int(num(c, n, a, 0)), int(num(c, n, a, 1)))); }
  FN(random) { (void)n; (void)a; return JS_NewFloat64(c, d(c).w->rng.unit()); }
  FN(log) { auto& I = d(c); if (I.sink && *I.sink) { std::vector<std::string> v; for (int i = 0; i < n; i++) v.push_back(I.str(a[i])); (*I.sink)(I.p, v); } if (I.verbose) { std::printf("[KI %d %5ds] ", I.p, I.w->tick / TPS); for (int i = 0; i < n; i++) std::printf("%s ", I.str(a[i]).c_str()); std::printf("\n"); } return JS_UNDEFINED; }
#undef FN
  static JSValue make(JSContext* c) {
    JSValue o = JS_NewObject(c); struct F { const char* n; JSCFunction* f; int l; }; static const F fs[] = {{"trade", trade, 2}, {"planBridge", planBridge, 2}, {"linked", linked, 2}, {"ambushSpot", ambushSpot, 0}, {"unmount", unmount, 1}, {"patrol", patrol, 3}, {"pack", pack, 1}, {"settle", settle, 3}, {"ring", ring, 0}, {"move", move, 3}, {"attackMove", attackMove, 3}, {"arm", arm, 1}, {"disarm", disarm, 1}, {"shelter", shelter, 2}, {"release", release, 1}, {"explore", explore, 1}, {"ability", ability, 1}, {"reach", reach, 3}, {"planWall", planWall, 5}, {"route", route, 4}, {"canPlace", canPlace, 4}, {"terrain", terrain, 2}, {"attack", attack, 2}, {"gather", gather, 2}, {"work", work, 2}, {"rally", rally, 3}, {"remove", remove, 1}, {"train", train, 1}, {"research", research, 1}, {"build", build, 4}, {"can", can, 1}, {"cost", cost, 1}, {"findNode", findNode, 4}, {"placeNear", placeNear, 6}, {"explored", explored, 2}, {"visible", visible, 2}, {"random", random, 0}, {"log", log, 1}};
    for (auto& f : fs) JS_SetPropertyStr(c, o, f.n, JS_NewCFunction(c, f.f, f.n, f.l)); return o; }
};

Script::Script() : d(std::make_unique<Impl>()) {}
Script::~Script() = default;

void Script::think(World& w, int p) {
  if (!d->ready) return;
  JSContext* c = d->ctx; d->w = &w; d->p = p; d->budget = 3000; d->verbose = verbose; d->sink = &sink; if (JS_IsUndefined(d->cmd)) d->cmd = Api::make(c);
  auto& P = w.players[p]; const Defs& D = *w.defs; uint32_t mil = D.tagBit("military");
  auto num = [&](JSValue o, const char* k, double v) { JS_SetPropertyStr(c, o, k, JS_NewFloat64(c, v)); }; auto str = [&](JSValue o, const char* k, const std::string& s) { JS_SetPropertyStr(c, o, k, JS_NewStringLen(c, s.data(), s.size())); }; auto flag = [&](JSValue o, const char* k, bool b) { JS_SetPropertyStr(c, o, k, JS_NewBool(c, b)); };
  JSValue me = JS_NewObject(c); num(me, "id", p); num(me, "tick", w.tick); num(me, "time", double(w.tick) / TPS); num(me, "age", P.age); { JSValue q = JS_NewObject(c); for (int r = 0; r < NRES; r++) if (r != GOLD) { JSValue t = JS_NewObject(c); num(t, "buy", w.tradeGold(r, true)); num(t, "sell", w.tradeGold(r, false)); JS_SetPropertyStr(c, q, RES[r], t); } JS_SetPropertyStr(c, me, "prices", q); } num(me, "difficulty", P.difficulty); flag(me, "nomad", D.factions[size_t(P.faction)].wagon >= 0); num(me, "pop", P.pop); num(me, "popCap", P.popCap); num(me, "popLimit", w.popLimit); num(me, "peace", P.peace); str(me, "weather", w.sky().id); num(me, "wind", w.wind / 1000.0); num(me, "W", w.W); num(me, "H", w.H); num(me, "players", w.nPlayers); str(me, "faction", D.factions[P.faction].id); str(me, "unique", D.factions[P.faction].uniqueId); str(me, "uniqueTech", D.factions[P.faction].uniqueTechId);
  { JSValue r = JS_NewObject(c); for (int i = 0; i < NRES; i++) num(r, RES[i], P.have(i)); JS_SetPropertyStr(c, me, "res", r); } JS_SetPropertyStr(c, me, "start", Api::xy(c, double(P.start.x) / ONE, double(P.start.y) / ONE));
  { JSValue t = JS_NewObject(c); for (size_t i = 0; i < P.techs.size(); i++) if (P.techs[i] || P.techQueued[i]) num(t, D.techs[i].id.c_str(), P.techs[i] ? 2 : 1); JS_SetPropertyStr(c, me, "techs", t); }
  { JSValue r = JS_NewArray(c); uint32_t k = 0; for (int q = 0; q < w.nPlayers; q++) if (w.hostile(p, q)) { JSValue o = JS_NewObject(c); num(o, "id", q); flag(o, "defeated", w.players[q].defeated); JS_SetPropertyUint32(c, r, k++, o); } JS_SetPropertyStr(c, me, "rivals", r); }
  JSValue us = JS_NewArray(c), bs = JS_NewArray(c), es = JS_NewArray(c); uint32_t nu = 0, nb = 0, ne = 0;
  auto base = [&](const Ent& e) { JSValue o = JS_NewObject(c); num(o, "id", e.id); str(o, "type", w.def(e).id); num(o, "x", double(e.pos.x) / ONE); num(o, "y", double(e.pos.y) / ONE); num(o, "hp", double(e.hp) / w.maxHp(e)); return o; };
  static const char* jobs[] = {"idle", "move", "attackMove", "attack", "gather", "build", "deposit", "shelter", "explore", "patrol", "settle"};
  for (auto& e : w.ents) { if (!e.alive || (e.owner == p && e.lair && !e.building)) continue;   // der Hinterhalt handelt von selbst
    if (e.owner == p) { JSValue o = base(e);
      if (e.building) { flag(o, "done", e.done); flag(o, "packable", w.mayPack(e)); num(o, "queue", double(e.queue.size())); num(o, "tx", e.tx); num(o, "ty", e.ty); num(o, "w", e.w); num(o, "h", e.h); num(o, "builders", e.builders); num(o, "guests", e.guests); num(o, "shelter", w.roomOf(e)); num(o, "mounts", w.def(e).mounts); num(o, "mount", e.mount); num(o, "engines", e.engines); flag(o, "lit", w.tick < e.litUntil); if (w.def(e).gate) num(o, "ambush", w.ambushState(e)); flag(o, "attacked", w.tick - e.attackedAt < 100); JSValue q = JS_NewArray(c); uint32_t k = 0; for (auto& i : e.queue) { auto& s = i.tech ? D.techs[i.def].id : D.defs[i.def].id; JS_SetPropertyUint32(c, q, k++, JS_NewStringLen(c, s.data(), s.size())); } JS_SetPropertyStr(c, o, "items", q); if (w.def(e).food) { const Ent* f = w.get(e.farmer); flag(o, "free", (w.def(e).needs < 0 || (e.served & 1)) && !(f && !f->orders.empty() && f->orders[0].type == Ord::Gather && f->orders[0].target == e.id)); } JS_SetPropertyUint32(c, bs, nb++, o); }
      else { Ord t = e.orders.empty() ? Ord::None : e.orders[0].type; str(o, "job", e.inside ? "inside" : jobs[int(t)]); num(o, "target", e.orders.empty() ? 0 : e.orders[0].target); if (t == Ord::Gather) { const Node* n = w.node(e.orders[0].target); static const char* nk[] = {"wood", "gold", "stone", "food", "food"}; str(o, "res", n ? nk[int(n->type)] : e.gatherKind == G_WOOD ? "wood" : e.gatherKind == G_GOLD ? "gold" : e.gatherKind == G_STONE ? "stone" : "food"); } flag(o, "fighting", e.target != 0 || t == Ord::Attack); flag(o, "military", w.def(e).tags & mil); flag(o, "attacked", w.tick - e.attackedAt < 100); num(o, "carry", e.carry / 1000); if (e.cargo > 0) str(o, "cargo", D.defs[size_t(e.cargo - 1)].id); if (w.def(e).hero.on) { flag(o, "hero", true); flag(o, "ready", w.tick >= e.readyAt); num(o, "healRange", double(w.def(e).hero.healRange) / ONE); } JS_SetPropertyUint32(c, us, nu++, o); } }
    else if (w.hostile(p, e.owner) && !e.inside && (e.building ? (e.seenBy >> p & 1) != 0 : w.sees(p, e))) { bool vis = w.visibleEnt(p, e); JSValue o = base(e); if (!vis) num(o, "hp", 1); num(o, "owner", e.owner); flag(o, "building", e.building); flag(o, "visible", vis); flag(o, "military", w.def(e).tags & mil); JS_SetPropertyUint32(c, es, ne++, o); } }
  for (auto& g : P.ghosts) { JSValue o = JS_NewObject(c); num(o, "id", 0); str(o, "type", D.defs[g.def].id); num(o, "x", g.tx + g.w * .5); num(o, "y", g.ty + g.h * .5); num(o, "hp", 1); num(o, "owner", g.owner); flag(o, "building", true); flag(o, "visible", false); flag(o, "military", false); JS_SetPropertyUint32(c, es, ne++, o); }
  JS_SetPropertyStr(c, me, "units", us); JS_SetPropertyStr(c, me, "buildings", bs); JS_SetPropertyStr(c, me, "enemies", es);
  JSValue mem = JS_ParseJSON(c, P.brain.c_str(), P.brain.size(), "brain"); if (JS_IsException(mem)) { d->error(); mem = JS_NewObject(c); } JS_SetPropertyStr(c, me, "mem", mem);
  JSValueConst args[] = {me, d->cmd}; JSValue r = JS_Call(c, d->thinkFn, JS_UNDEFINED, 2, args);
  if (JS_IsException(r)) { lastError = d->error(); if (errorCount++ < 5) std::fprintf(stderr, "KI-Fehler: %s\n", lastError.c_str()); }
  JS_FreeValue(c, r); d->budget = 3000; JSValue m2 = JS_GetPropertyStr(c, me, "mem"); JSValue js = JS_JSONStringify(c, m2, JS_UNDEFINED, JS_UNDEFINED); if (JS_IsString(js)) P.brain = d->str(js); else if (JS_IsException(js)) d->error(); JS_FreeValue(c, js); JS_FreeValue(c, m2); JS_FreeValue(c, me);
}
}
