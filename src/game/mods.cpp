// Mods: Ordner oder einzelne .js-Dateien, per Klick an und aus. Fehler treffen nur den Mod, der sie macht.
#include "app.h"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <sstream>
namespace fs = std::filesystem; using namespace sim;
static bool has(const std::vector<std::string>& v, const std::string& s) { return std::find(v.begin(), v.end(), s) != v.end(); }
static std::vector<std::string> split(const std::string& s) { std::vector<std::string> v; std::stringstream q(s); std::string x; while (std::getline(q, x, ',')) if (!x.empty() && !has(v, x)) v.push_back(x); return v; }
void App::scanMods() {
  mods.clear(); std::error_code ec; auto on = split(set.mods);
  for (bool own : {false, true}) { std::vector<fs::path> l; for (auto& e : fs::directory_iterator(own ? home + "/mods" : res + "/mods", ec)) if (e.path().filename().string()[0] != '.') l.push_back(e.path()); std::sort(l.begin(), l.end());
    for (auto& p : l) { Mod m; m.path = p.string(); m.own = own; m.id = p.stem().string(); m.name = m.id; std::replace(m.id.begin(), m.id.end(), ',', '_'); if (std::any_of(mods.begin(), mods.end(), [&](auto& q) { return q.id == m.id; })) m.id += "_eigen";
      if (fs::is_directory(p, ec)) { bool js_ = false; for (auto& f : fs::directory_iterator(p, ec)) js_ |= f.path().extension() == ".js"; if (!js_ && !fs::exists(p / "lang", ec)) continue; std::ifstream i(p / "mod.txt"); std::string s; while (std::getline(i, s)) { auto k = s.find(':'); if (k == std::string::npos) continue; std::string a = s.substr(0, k), b = s.substr(std::min(s.size(), s.find_first_not_of(' ', k + 1))); if (a == "name") m.name = b; else if (a == "text") m.desc = b; else if (a == "stil") m.style = b; else if (a == "von") m.author = b; else if (a == "version") m.version = b; } }
      else if (p.extension() != ".js") continue; else { std::ifstream i(p); std::string s; std::getline(i, s); if (s.rfind("//", 0) == 0) m.desc = s.substr(std::min(s.size(), s.find_first_not_of("/ "))); }
      m.on = has(on, m.id); mods.push_back(m); } }
  std::stable_sort(mods.begin(), mods.end(), [&](const Mod& a, const Mod& b) { auto pos = [&](const Mod& m) { return std::find(on.begin(), on.end(), m.id) - on.begin(); }; return a.on && b.on && pos(a) < pos(b); }); }
void App::useLang(const std::string& id) { std::vector<std::string> d; for (auto& m : mods) d.push_back(m.path); lang::use(id, d); }
// Lädt Grunddaten und eingeschaltete Mods. Scheitert die Mischung, wird Mod für Mod geprüft und nur der fehlerhafte abgeschaltet.
bool App::loadData() {
  std::vector<std::string> use; for (auto& m : mods) if (m.on) use.push_back(m.path); Defs d; std::string e = js.load(d, res + "/data", use);
  if (!e.empty()) { use.clear(); for (auto& m : mods) if (m.on) { auto t = use; t.push_back(m.path); Defs x; if (auto q = js.load(x, res + "/data", t); q.empty()) use = t; else { m.on = false; m.err = q.substr(0, q.find('\n')); std::fprintf(stderr, "Mod %s: %s\n", m.id.c_str(), q.c_str()); say("Mod abgeschaltet: " + m.name); } } d = {}; e = js.load(d, res + "/data", use); }
  if (!e.empty()) { std::fprintf(stderr, "%s\n", e.c_str()); return false; }
  js.errorCount = 0; defs = std::move(d); set.mods.clear(); for (auto& m : mods) if (m.on) set.mods += (set.mods.empty() ? "" : ",") + m.id;
  int nf = int(defs.factions.size()); setup.faction = std::clamp(setup.faction, 0, nf - 1); for (int& f : setup.foe) if (f >= nf) f = ANYFOE; preKey.clear(); icons.clear(); tab = 0; return true; }
void App::applyMods() {
  sel.clear(); hover = 0; scene.reset(nullptr, &ren, 0); w.reset(); if (!loadData()) { quit = true; return; } startDemo();
  if (!w) { for (auto& m : mods) if (m.on) { m.on = false; m.err = "Damit lässt sich keine Partie starten"; } say("Mods abgeschaltet: keine Partie möglich"); if (loadData()) startDemo(); }
  else if (js.errorCount) { std::string l = js.lastError.substr(0, js.lastError.find('\n')); for (auto& m : mods) if (m.on) m.err = "Computergegner: " + l; }
  if (!w) quit = true; if (!scripted || !hidden) set.save(home + "/einstellungen.txt"); scr = Scr::Mods; back = Scr::Main; }
// Ziehen und ablegen: Ordner, .js oder .zip aufs Fenster
void App::dropMods() {
  if (!IsFileDropped()) return; FilePathList l = LoadDroppedFiles(); std::string last; for (unsigned i = 0; i < l.count; i++) last = installMod(l.paths[i]); UnloadDroppedFiles(l); if (scr == Scr::Game && !demo) { say(last); return; } auto keep = mods; scanMods(); for (auto& m : mods) for (auto& k : keep) if (k.path == m.path) m.on = k.on; useLang(lang::current()); scr = Scr::Mods; back = Scr::Main; say(last); }
std::string App::installMod(const std::string& file) {
  std::error_code ec; fs::path p(file); std::string x = p.extension().string(); for (char& ch : x) ch = char(std::tolower(static_cast<unsigned char>(ch))); fs::path to = fs::path(home) / "mods" / p.filename();
  for (const char* f : {".mpq", ".w3x", ".w3m", ".sc2mod", ".sc2map", ".scx", ".scm", ".big", ".mix", ".slp", ".drs", ".aoe2mod", ".dat", ".civ5mod", ".civ6mod", ".modinfo", ".scx2", ".aoe2scenario"}) if (x == f) return "Dateien anderer Spiele kann IMPERIA nicht lesen, nur eigene Mods";
  if (x == ".zip") to = fs::path(home) / "mods" / p.stem(); if (fs::exists(to, ec)) return "Gibt es schon: " + p.stem().string();
  if (fs::is_directory(p, ec)) { bool ok = fs::exists(p / "lang", ec); for (auto& f : fs::directory_iterator(p, ec)) ok |= f.path().extension() == ".js"; if (!ok) return "Kein IMPERIA-Mod: keine .js-Datei darin"; fs::copy(p, to, fs::copy_options::recursive | fs::copy_options::skip_symlinks, ec); }
  else if (x == ".js") fs::copy_file(p, to, ec);
  else if (x == ".zip") { if (!platform::unzip(file, to.string())) { fs::remove_all(to, ec); return "Archiv lässt sich nicht öffnen"; } std::vector<fs::path> in_; for (auto& f : fs::directory_iterator(to, ec)) if (f.path().filename() != "__MACOSX") in_.push_back(f.path()); if (in_.size() == 1 && fs::is_directory(in_[0], ec)) { fs::path t = to; t += ".neu"; fs::rename(in_[0], t, ec); fs::remove_all(to, ec); fs::rename(t, to, ec); } bool ok = fs::exists(to / "lang", ec); for (auto& f : fs::directory_iterator(to, ec)) ok |= f.path().extension() == ".js"; if (!ok) { fs::remove_all(to, ec); return "Kein IMPERIA-Mod: keine .js-Datei darin"; } }
  else return "Kein IMPERIA-Mod: Ordner, .js oder .zip ablegen";
  return ec ? "Kopieren fehlgeschlagen" : "Mod hinzugefügt: " + p.stem().string(); }
void App::modsMenu() {
  header("Mods"); float x = float(W) / 2 - 560 * S, y = 104 * S, wd = 1120 * S, h = float(H) - y - 92 * S, rh = 74 * S; panel({x, y, wd, h}); float mx = std::max(0.f, float(mods.size()) * (rh + 8 * S) + 20 * S - h); scrollY = std::clamp(scrollY - in.panY - in.wheel * 40 * S, 0.f, mx); bool changed = false;
  if (mods.empty()) put(text, "Noch keine Mods", float(W) / 2, y + h * .45f, 22 * S, c(0xB9A98BFF), 1);
  BeginScissorMode(int(x), int(y + 3 * S), int(wd), int(h - 6 * S));
  for (size_t i = 0; i < mods.size(); i++) { auto& m = mods[i]; Rectangle r{x + 14 * S, y + 12 * S + float(i) * (rh + 8 * S) - scrollY, wd - 28 * S, rh}; if (r.y + rh < y || r.y > y + h) continue; const bool full = r.y >= y && r.y + rh <= y + h;
    DrawRectangleRec(r, c(m.on ? 0x3F4A24D0 : 0x1F1711D0)); DrawRectangleLinesEx(r, (m.on ? 2.f : 1.2f) * S, c(m.on ? 0xA8E878FF : 0x7D623AFF)); put(title, m.name, r.x + 18 * S, r.y + 7 * S, 23 * S, c(0xF7D892FF)); float tx = r.x + 30 * S + tw(title, m.name, 23 * S); if (!m.style.empty()) { put(text, m.style, tx, r.y + 12 * S, 16 * S, c(0xC9A4F0FF)); tx += tw(text, m.style, 16 * S) + 14 * S; } if (m.own) put(text, "eigener", tx, r.y + 12 * S, 15 * S, c(0x8FB8E8FF));
    wrap(m.err.empty() ? m.desc : m.err, {r.x + 18 * S, r.y + 35 * S, r.width - 220 * S, 0}, 15.5f * S, c(m.err.empty() ? 0xE8DCC4FF : 0xFF8A70FF)); std::string by = (m.version.empty() ? "" : "v" + m.version) + (m.author.empty() ? "" : "  " + m.author); put(text, by, r.x + r.width - 18 * S, r.y + 54 * S, 13 * S, c(0xA8987CFF), 2);
    Rectangle b{r.x + r.width - 178 * S, r.y + 10 * S, 160 * S, 38 * S}; if (button(m.on ? "Eingeschaltet" : "Einschalten", b, full && !modsWait, m.on)) { m.on = !m.on; m.err.clear(); changed = true; } if (full) hots.push_back({"Mod " + m.id, b}); }
  EndScissorMode(); if (mx > 0) { float bh = h * h / (h + mx); DrawRectangleRec({x + wd - 8 * S, y + 4 * S + (h - bh - 8 * S) * scrollY / mx, 4 * S, bh}, c(0xA98A52C0)); }
  float by = float(H) - 66 * S; if (button("Mod-Ordner öffnen", {x + 250 * S, by, 220 * S, 42 * S}) && !hidden) platform::openFolder(home + "/mods"); if (button("Neu einlesen", {x + 482 * S, by, 170 * S, 42 * S})) { scanMods(); useLang(lang::current()); changed = true; }
  bool any = std::any_of(mods.begin(), mods.end(), [](auto& m) { return m.on; }); if (button("Alle aus", {x + 664 * S, by, 120 * S, 42 * S}, any)) { for (auto& m : mods) m.on = false; changed = true; } put(text, "Ordner, .js oder .zip aufs Fenster ziehen", x + wd, by + 12 * S, 16 * S, c(0xB9A98BFF), 2);
  if (changed) { modsWait = 2; } else if (modsWait && !--modsWait) { applyMods(); return; }   // erst das Bild mit dem neuen Schalter, dann die kurze Ladezeit
  if (modsWait) { panel({float(W) / 2 - 190 * S, float(H) / 2 - 34 * S, 380 * S, 68 * S}); put(title, "Welt wird erschaffen …", float(W) / 2, float(H) / 2 - 13 * S, 26 * S, c(0xF7D892FF), 1); } else backButton(); }
