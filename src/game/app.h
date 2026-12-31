#pragma once
// Anwendung: Fenster, Eingabe, Oberfläche, Spielsitzung
#include "platform.h"
#include "raylib.h"
#undef GOLD   // raylib-Farbe, stößt sich mit dem Rohstoff
#include "scene.h"
#include "script/script.h"
#include "lang.h"
#include <deque>
#include <map>
#include <set>
struct Input { Vector2 m{0, 0}, dm{0, 0}; bool down[3] = {}, pressed[3] = {}, released[3] = {}; std::set<int> hit, held; bool shift = false, ctrl = false, cmd = false; std::string text; float wheel = 0, panX = 0, panY = 0, zoom = 0, rot = 0; bool focus = true; };
enum KeyAct { K_UP, K_LEFT, K_DOWN, K_RIGHT, K_ROTL, K_ROTR, K_PAUSE, K_SLOWER, K_FASTER, K_IDLE, K_IDLEMIL, K_CENTER, K_ARMY, K_EVENT, K_TURN, K_TREE, K_GOALS, K_SAVE, K_LOAD, K_DELETE, K_GRID, K_COUNT = K_GRID + 15 };
struct KeyInfo { const char* name; int def; }; extern const KeyInfo KEYS[K_COUNT];
struct Mod { std::string id, name, desc, style, author, version, path, err; bool on = false, own = false; };
struct Settings { std::string lang, mods; int graphics = 2; float scale = 0; bool fullscreen = false, vsync = true, fps = false, edge = true, bars = false, shake = true, tips = true, blur = true, invert = false, away = true, flash = true, units = true; int scroll = 0, colors = 0, pace = 1, save_ = 2, miniSize = 1, scheme = 0; float ui = 1, sfx = .8f, music = .5f, camSpeed = 1, bright = 1; int key[K_COUNT]; std::set<std::string> done; std::string last; Settings(); void load(const std::string& f); void save(const std::string& f) const; };
constexpr int ANYFOE = 99;   // Gegner „Zufall“: eigener Wert, damit neue Völker ihn nicht verschieben
struct Setup { std::string pack() const; void unpack(const std::string& s); int faction = 0, enemies = 1, foe[7] = {ANYFOE, ANYFOE, ANYFOE, ANYFOE, ANYFOE, ANYFOE, ANYFOE}, level[7] = {2, 2, 2, 2, 2, 2, 2}, mission = 1, size = 0, map = 0, climate = 0, teams = 0, pop = 1, season = 0; bool weather = true, reveal = false; uint32_t seed = 0; };
struct Font2 { Font s[3]; int px[3] = {0, 0, 0}; };
struct App {
  // ---- Grundlagen ----
  sim::Defs defs; script::Script js; gfx::Renderer ren; gfx::Scene scene; Settings set; Setup setup; Input in; std::string res, home; float dt = 0, time = 0, S = 1; int W = 0, H = 0; float dpi = 1; bool quit = false, hidden = false;
  enum class Scr { Main, Skirmish, Campaign, Briefing, Load, Settings, Help, Tree, Game, Mods } scr = Scr::Main, back = Scr::Main; int tab = 0, brief = -1, rebinding = -1; float scrollY = 0; std::string notice; float noticeT = 0;
  std::vector<Mod> mods; int modsWait = 0; void scanMods(); void useLang(const std::string& id); bool loadData(); void applyMods(); void dropMods(); void drop(const std::vector<std::string>& files); std::string installMod(const std::string& file); void modsMenu();
  // ---- Oberfläche ----
  Font2 title, text, bold; struct Hot { std::string label; Rectangle r; }; std::vector<Hot> hots, hotsPrev; std::string tip; std::vector<std::string> tipLines; bool overUI = false; std::map<std::string, Texture2D> icons; const void* slide = nullptr; uint32_t accent[4] = {0xB3392FFF, 0x3F6E8CFF, 0x8E2B45FF, 0};
  Color c(uint32_t rgba) const { return GetColor(rgba); } float tw(const Font2& f, const std::string& s, float px) const; void put(const Font2& f, const std::string& s, float x, float y, float px, Color k, int align = 0); float wrap(const std::string& s, Rectangle r, float px, Color k, bool draw = true);
  void panel(Rectangle r, bool strong = true); bool button(const std::string& label, Rectangle r, bool on = true, bool sel = false, int style = 0); bool toggle(const std::string& label, Rectangle r, bool& v); bool slider(const std::string& label, Rectangle r, float& v, float lo, float hi, const std::string& show); bool choice(const std::string& label, Rectangle r, int& v, const std::vector<std::string>& o, float split = .42f); void hint(Rectangle r, const std::string& t, std::vector<std::string> l = {}); void drawTip(); Texture2D icon(const std::string& id, int player = 0, int faction = -1); void image(const std::string& id, Rectangle r, Color k = WHITE, int faction = -1); bool over(Rectangle r) const { return CheckCollisionPointRec(in.m, r); } void say(const std::string& s) { notice = s; noticeT = 3.5f; }
  // ---- Sitzung ----
  std::unique_ptr<sim::World> w; bool demo = true, paused = false, menu = false, ended = false, spectate = false; float acc = 0; int speed = 1; std::string mission; gfx::Cam cam, want; std::vector<sim::Id> sel; std::vector<sim::Id> group[10]; float groupT[10] = {}; sim::Id hover = 0; bool boxing = false; Vector2 boxA{0, 0}; float clickT = -9; sim::Id clickE = 0; int mode = 0, place = -1, page = 0; bool rot = false, wallDrag = false; int wx = 0, wy = 0; int bridgeX = 0, bridgeY = 0; std::vector<gfx::Preview> preview;   // mode 1 Angriff, 2 Sammelpunkt, 3 Reparieren
  sim::V2 raidAt{0, 0}; int raidEnd = 0; void scoreboard();
  int form = 0; struct Msg { std::string s; float t; Color c; sim::V2 pos; }; std::deque<Msg> msgs; struct Ping { sim::V2 p; float t; Color c; }; std::vector<Ping> pings; sim::V2 lastEvent{0, 0}; bool hasEvent = false; float alarmT = -99, autosave = 0; Texture2D mini{}; std::vector<Color> miniPx; bool miniRes = false; float miniT = 0, fogT = 0; bool midPan = false; int musicTrack = -2; float endT = 0; std::vector<sim::Command> sent; bool showGoals = true; bool watch = false; float dirT = 0; bool regie = true; int dirN = 0, watchLog = 0; bool chat = false, cheatList = false; std::string chatText; gfx::Quality quality; float slowT = 0, slowSum = 0; int slowN = 0;
  bool init(int argc, char** argv); void frame(); void run(); void shutdown();
  std::string start(const sim::Config& c, bool isDemo); void begin(bool isDemo); void startDemo(); void startSkirmish(); void startWatch(); void lookAs(int p); int eye = 0; void director(); void startMission(int m); std::string saveGame(const std::string& name); std::string loadGame(const std::string& file); struct SaveInfo { std::string file, name, date; long long t; }; std::vector<SaveInfo> saves() const; void leave();
  void poll(); void camera(); void simulate(); void events(); void render(); void applyQuality(); void window(); void music();
  void console(); void consolePanel(); void hud(); void topBar(); void minimap(Rectangle r); void info(Rectangle r); void commands(Rectangle r); void goals(); void messages(); void bars(); void pauseMenu(); std::string cropText(const sim::Ent& e) const; void endScreen(); void control(); void hotkeys(); void order(gfx::V3 g, sim::Id target, bool attack); void click(bool dbl); void selectBox(); void prune(); void focusOn(sim::V2 p); void message(const std::string& s, Color c, sim::V2 pos = {}); sim::Id pickAt(Vector2 m) const; std::vector<gfx::Preview> placement(gfx::V3 g); void doPlace(gfx::V3 g);
  Texture2D pre{}; std::string preKey, preErr; std::vector<sim::V2> preAt; int preW = 0; void preview_(Rectangle r); sim::Config skirmishConfig(); void teams();
  void mainMenu(); void skirmish(); void campaign(); void briefing(); void loadMenu(); void settingsMenu(); void help(); void tree(); void header(const std::string& t); void backButton();
  sim::Command cmd(sim::CmdType t, const std::vector<sim::Id>& u) const { sim::Command k; k.type = t; k.player = 0; k.units = u; k.queue = in.shift; return k; } void issue(const sim::Command& k) { if (!demo && !spectate) w->issue(k); }
  std::vector<sim::Id> mine(bool building) const; std::string soilText(int d) const; bool grid(int slot, Rectangle area, const std::string& ic, const std::string& name, bool on, std::vector<std::string> tipL, int badge = 0, bool active = false, float progress = -1); std::vector<std::string> costLines(const sim::Cost& c, int time) const; void applyScheme(); int gridKey(int slot, const std::string& ic, const std::string& name); std::set<int> usedKeys; std::string keyLabel(int a) const { return platform::keyName(set.key[a]); } bool hit(int a) const { return in.hit.count(set.key[a]) > 0; } bool held(int a) const { return in.held.count(set.key[a]) > 0; }
  // ---- Fernsteuerung für Prüfungen ----
  std::deque<std::string> play; int waitF = 0; bool scripted = false; int failures = 0; std::string shot; void playStep(); double benchT = 0; std::vector<float> bench; bool benching = false;
};
std::string clockText(int seconds); Color mapColor(const sim::World& w, size_t i); extern const char* AGE[4]; extern const char* LEVELS[sim::NLEVELS];
