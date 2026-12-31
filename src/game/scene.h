#pragma once
// Szene: übersetzt den Zustand der Simulation in Modelle, Animationen, Effekte und Klänge. Liest nur, verändert die Simulation nie.
#include "audio.h"
#include "render.h"
#include <random>
namespace gfx {
inline uint32_t TEAM[8] = {0x2F6BE0, 0xD23A2E, 0xE3B62B, 0x38A04A, 0x8E4FC7, 0xF07F22, 0x2FC2C9, 0xE07BB0};
// 4 gegen 4: kühle Farben gegen warme, damit man Freund und Feind sofort trennt
// Palette 1: auch bei Rot-Grün-Schwäche unterscheidbar
inline void teamColors(bool two, bool safe = false) { static const uint32_t s[8] = {0x0072B2, 0xD55E00, 0xF0E442, 0xCC79A7, 0x56B4E9, 0xE69F00, 0x009E73, 0xE8E8E8}, t[8] = {0x0072B2, 0x56B4E9, 0x009E73, 0xE8E8E8, 0xD55E00, 0xE69F00, 0xF0E442, 0xCC79A7}; if (safe) { for (int i = 0; i < 8; i++) TEAM[i] = (two ? t : s)[i]; return; } static const uint32_t a[2][8] = {{0x2F6BE0, 0xD23A2E, 0xE3B62B, 0x38A04A, 0x8E4FC7, 0xF07F22, 0x2FC2C9, 0xE07BB0}, {0x2F6BE0, 0x2FC2C9, 0x38A04A, 0x8E4FC7, 0xD23A2E, 0xF07F22, 0xE3B62B, 0xE07BB0}}; for (int i = 0; i < 8; i++) TEAM[i] = a[two][i]; }
struct Preview { int def = -1; int tx = 0, ty = 0; bool rot = false, ok = false; };
class Scene {
public:
  bool calm = false;   // kein Aufblitzen bei Gewitter
  void reset(const sim::World* w, Renderer* r, int viewer); void beforeStep(); void afterStep();          // um jeden Simulationsschritt
  void draw(float alpha, float dt, const std::vector<sim::Id>& sel, sim::Id hover, const std::vector<Preview>& pv, const Quality& q, int viewer);
  V3 at(const sim::Ent& e) const; void marker(V3 p, uint32_t rgba) { marks.push_back({p, .7f, rgba}); } int modelOf(int player, int def) const; float height(const sim::Ent& e) const;
  Sky sky; std::vector<Particle> parts; bool showAll = false, quiet = false; float battle = 0; bool cut = true; float shake = 0; int rainAmount = 900;
private:
  struct Vis { sim::Id id = 0; V2f prev, cur; float yaw = 0, move = 0; bool flat = false; float gait = 0, run = 0, bank = 0, pose[8] = {}; }; /* gait: Übergang Stand–Gang, pose: geglättete Gelenkwinkel */ struct Corpse { int model; V3 p; float yaw, t; uint32_t team; bool horse; float scale; int fall = 0; };
  struct Debris { int model; V3 p, v; float a, b, va, vb, s, life; uint32_t team; }; struct Fall { int model; V3 p; float yaw, s, t; }; struct Ruin { int model; V3 p; float t, w, h, yaw, hgt; uint32_t team; int age; }; struct Mark { V3 p; float t; uint32_t c; };
  float rnd(float a, float b) { return std::uniform_real_distribution<float>(a, b)(gen); } void emit(const Particle& p) { if (parts.size() < 6000) parts.push_back(p); } void dust(V3 p, int n, float r, float s); void sparks(V3 p, int n); void sound(audio::Sfx s, sim::V2 at, float vol = 1);
  void unit(const sim::Ent& e, float alpha, float dt); void building(const sim::Ent& e, float dt); void nature(float dt, const Quality& q); void effects(float dt, const Quality& q); public: void settle() { for (int i = 0; i < 600; i++) weather(.1f); } private: bool offSeason(const std::string& part) const; void weather(float dt); bool canSee(sim::V2 p) const;
  M4 ground(V3 p, float yaw, float s = 1) const { return M4::move(p) * M4::ry(yaw) * M4::scale(s); }
  const sim::World* w = nullptr; Renderer* r = nullptr; int me = 0; float time = 0, alphaNow = 0; std::vector<Vis> vis; std::vector<V2f> deerPrev; std::vector<std::vector<int>> cells; int cellW = 0; size_t nodeCount = 0; std::vector<std::vector<int>> models;
  std::vector<Corpse> corpses; std::vector<Debris> debris; std::vector<Fall> falls; std::vector<Ruin> ruins; std::vector<Mark> marks; std::mt19937 gen{7}; float last[64] = {}; float flashT = 0; std::vector<int> deer; std::vector<uint8_t> cover; std::vector<float> fade;   // Bäume vor Einheiten werden durchscheinend
 
  int mTree[4], mBerry, mGold, mStone, mDeer, mDeerDead, mRock[2], mGrass[2], mFlower, mReed, mMount[2], mArrow, mBoulder, mAxe, mBush, mFern, mLog, mPebbles, mFlowerB, mScaffold, mRubble, mRally, mHeather, mMarsh;
};
}
