#pragma once
// Darstellung: eigener OpenGL-3.3-Renderer (Instancing, Schatten, HDR, Nachbearbeitung). raylib liefert nur Fenster und 2D.
#include "sim/world.h"
#include <cmath>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>
namespace gfx {
struct V3 { float x = 0, y = 0, z = 0; V3 operator+(V3 o) const { return {x + o.x, y + o.y, z + o.z}; } V3 operator-(V3 o) const { return {x - o.x, y - o.y, z - o.z}; } V3 operator*(float k) const { return {x * k, y * k, z * k}; } };
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; } inline float length(V3 a) { return std::sqrt(dot(a, a)); } inline V3 norm(V3 a) { float l = length(a); return l > 1e-9f ? a * (1 / l) : V3{0, 1, 0}; }
struct V2f { float x = 0, z = 0; };
struct M4 { float m[16] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1};   // spaltenweise
  M4 operator*(const M4& b) const { M4 r; for (int c = 0; c < 4; c++) for (int i = 0; i < 4; i++) { float s = 0; for (int k = 0; k < 4; k++) s += m[k * 4 + i] * b.m[c * 4 + k]; r.m[c * 4 + i] = s; } return r; }
  static M4 move(float x, float y, float z) { M4 r; r.m[12] = x; r.m[13] = y; r.m[14] = z; return r; } static M4 move(V3 v) { return move(v.x, v.y, v.z); } static M4 scale(float x, float y, float z) { M4 r; r.m[0] = x; r.m[5] = y; r.m[10] = z; return r; } static M4 scale(float s) { return scale(s, s, s); }
  static M4 rx(float a) { M4 r; float c = std::cos(a), s = std::sin(a); r.m[5] = c; r.m[6] = s; r.m[9] = -s; r.m[10] = c; return r; } static M4 ry(float a) { M4 r; float c = std::cos(a), s = std::sin(a); r.m[0] = c; r.m[2] = -s; r.m[8] = s; r.m[10] = c; return r; } static M4 rz(float a) { M4 r; float c = std::cos(a), s = std::sin(a); r.m[0] = c; r.m[1] = s; r.m[4] = -s; r.m[5] = c; return r; }
  static M4 persp(float fovy, float asp, float n, float f); static M4 ortho(float l, float r, float b, float t, float n, float f); static M4 look(V3 eye, V3 at, V3 up); M4 inverse() const; };
struct Part { std::string name; V3 pivot; uint32_t first = 0, count = 0, base = 0, farFirst = 0, farCount = 0; bool bare = false; };   // bare: Arm ohne Waffe oder Schild, darf den Ellbogen beugen
struct Model { std::vector<Part> parts; V3 lo, hi; int part(const char* n) const { for (size_t i = 0; i < parts.size(); i++) if (parts[i].name == n) return int(i); return -1; } };
struct Cam { V3 target; float dist = 26, yaw = 0, pitch = .92f, fov = .62f; V3 eye() const; };   // yaw 0 = Blick nach Norden
struct Quality { float scale = 1, bright = 1; int shadow = 2048; bool refl = true, ao = true, vol = true, blur = true, bloom = true, detail = true, grass = true; };
struct Sky { V3 sun{-.5f, .78f, .42f}, col{3.3f, 2.95f, 2.4f}; float cloud = 0, wet = 0, snow = 0, wind = .2f, haze = .0012f, vol = .012f, flash = 0; V3 lift{0, 0, .012f}, gain{1.02f, 1, .97f}; float sat = 1.14f, exp = .82f; V3 leaf{.30f, .14f, .03f}, turf{.16f, .15f, .06f}; float leafA = 0, turfA = 0, bare = 0, bloom = 1; };
struct Particle { V3 p, v; float life = 1, max = 1, size = .2f, grow = 0, grav = 0, drag = 0; float r = 1, g = 1, b = 1, a = 1; int kind = 0; float rot = 0; };   // kind 0 Rauch (weich), 1 Glut (additiv), 2 Strich (Regen), 3 Flocke
struct Vtx { float p[3], n[3]; uint8_t c[4]; float k, t; }; static_assert(sizeof(Vtx) == 36);
class Fila;
struct Tint { uint32_t team = 0xFFFFFF; float sway = 0, mark = 0, opacity = 1; };

class Renderer {
  friend class Fila; std::unique_ptr<Fila> fila; unsigned bildProg = 0;
public:
  Renderer(); ~Renderer(); bool modern = false; std::string modernErr;   // modern: vor init() setzen, zeichnet mit Filament statt mit dem alten OpenGL-Weg
  std::vector<std::string> extra;   // Modellordner der Mods: nur neue Namen, vorhandene Modelle bleiben
  bool init(const std::string& assets, std::string& err); void shutdown();
  void setWorld(const sim::World* w, uint32_t seed); void retile(int x0, int y0, int x1, int y1);   // Gelände neu bauen
  void updateFog(int player, float dt, bool all); float vis(float x, float z) const;
  float ground(float x, float z) const; float bed(float x, float z) const;   // ground: worauf man steht (auch Brücken), bed: Gelände selbst
  static constexpr float WATER = -1.12f;
  int model(const std::string& name) const { auto i = byName.find(name); return i == byName.end() ? -1 : i->second; } const Model& get(int i) const { return models[i]; }
  void add(int model, int part, const M4& m, const Tint& t = {}); void addAll(int model, const M4& m, const Tint& t = {});
  void line(V3 a, V3 b, float w, uint32_t rgba); void ring(V3 c, float r, float w, uint32_t rgba, int seg = 32, float dash = 0); void quad(V3 a, V3 b, V3 c, V3 d, uint32_t rgba);   // Markierungen am Boden
  void setCam(const Cam& c, int w, int h);                       // vor add() aufrufen: bestimmt sichtbaren Ausschnitt
  bool seen(float x, float z, float r) const { return x > vx0 - r && x < vx1 + r && z > vz0 - r && z < vz1 + r; }
  void frame(float time, const Sky& s, const Quality& q, const std::vector<Particle>& ps, bool cut);
  void present();   // nach der Oberfläche, vor dem Fenstertausch
  V3 rayDir(float sx, float sy) const; bool pick(float sx, float sy, V3& hit) const; bool project(V3 p, float& sx, float& sy) const;     // Pixel des Fensters (0..w, 0..h)
  unsigned icon(int model, uint32_t team, int size, bool portrait, float yaw = .55f);                 // rendert in eine neue Textur
  // Messung je Abschnitt: wartet nach jedem Schritt auf die Grafikkarte, nur für "bench teile"
  enum Slot { SIM, INPUT, BUILD, SHADOW, MIRROR, WORLD, UNITS, WATERFX, POST, HUD, SWAP, NSLOT }; bool probing = false; double spent[NSLOT] = {}, probeAt = 0; int probeN = 0; void mark(int slot); void dump(const std::string& file); std::string dumpTo, filmTo; int filmN = 0; bool dumpFull = false;
  int drawn = 0, tris = 0; int viewer = 0; bool seeAll = false, unitMode = false;   // unitMode: folgende add() sind Einheiten und scheinen durch Verdeckung
  const Cam& cam() const { return camera; }
  float vx0 = 0, vx1 = 0, vz0 = 0, vz1 = 0;
private:
  struct Target { unsigned fbo = 0, col = 0, dep = 0; int w = 0, h = 0; }; struct Prog { unsigned id = 0; std::unordered_map<std::string, int> u; int loc(const char* n); };
  struct Chunk { unsigned vao = 0, vbo = 0, ibo = 0, wvao = 0, wvbo = 0, wibo = 0; int n = 0, wn = 0; bool dirty = true; };
  struct OV { V3 p; uint8_t c[4]; }; struct Batch { int model, part; bool unit, far; std::vector<float> inst; };
  bool program(Prog& p, const char* vs, const char* fs, std::string& err, bool main); std::string read(const std::string& f) const; void target(Target& t, int w, int h, int fmt, bool depth); void drop(Target& t);
  std::vector<float> worn, wornShown; float wearT = 0;
public:
  void tread(float x, float z, float a); void wearStep(float dt);   // Trampelpfade: Tritte sammeln, geänderte Stücke nach und nach neu zeichnen
  float wornAt(float x, float z) const { return W ? worn[size_t(std::clamp(int(z), 0, H - 1)) * W + std::clamp(int(x), 0, W - 1)] : 0; }
private:
  void buildChunk(int cx, int cy); void corners(int x0, int y0, int x1, int y1); void common(Prog& p, const Sky& s, float time); float farAt = 31; void batches(bool upload, int which = -1, bool farAll = false);   // which: -1 alles, 0 Umgebung, 1 Einheiten
  void terrain(bool water); void full(Prog& p, unsigned tex, Target* to, int w, int h);
  std::string dir; const sim::World* world = nullptr; uint32_t seed = 0; int W = 0, H = 0; std::vector<float> corner, fog, deck; std::vector<uint8_t> fogPix; std::vector<Chunk> chunks; int cw = 0, ch = 0;
  std::vector<Model> models; std::unordered_map<std::string, int> byName; unsigned vao = 0, vbo = 0, ibo = 0, inst = 0, ovao = 0, ovbo = 0, pvao = 0, pvbo = 0, qvao = 0, qvbo = 0, fowTex = 0, white = 0;
  Prog pMain, pDepth, pLight, pBlur, pGrade, pFxaa, pOver, pPart; Target tShadow, tRefl, tScene, tLight, tLight2, tBloom, tBloom2, tLdr;
  std::vector<Batch> batch; std::unordered_map<int, int> batchOf; std::vector<OV> over; std::vector<size_t> instAt; Cam camera; M4 view, proj, vp, prevVP; int fw = 1, fh = 1; bool havePrev = false;
};
}
