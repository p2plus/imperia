#include "platform.h"
#include "scene.h"
#include "script/script.h"
#include "raylib.h"
#include <cstdio>
#include <cstring>
int main(int argc, char** argv) {
  auto opt = [&](const char* n, const char* d) { for (int i = 1; i + 1 < argc; i++) if (!std::strcmp(argv[i], n)) return (const char*)argv[i + 1]; return d; }; std::string res = platform::resources();
  sim::Defs d; script::Script sc; if (auto e = sc.load(d, res + "/data"); !e.empty()) { std::fprintf(stderr, "%s\n", e.c_str()); return 1; }
  sim::World w; w.brain = &sc; sim::Config c; c.seed = std::strtoull(opt("--seed", "11"), nullptr, 10); c.climate = atoi(opt("--climate", "0")); for (const char* f : {opt("--a", "roman"), opt("--b", "viking")}) { sim::PlayerCfg p; p.faction = f; p.ai = true; p.difficulty = 2; c.players.push_back(p); } if (auto e = w.init(d, c); !e.empty()) { std::fprintf(stderr, "%s\n", e.c_str()); return 1; }
  int secs = atoi(opt("--secs", "300")); for (int i = 0; i < secs * 20 && !w.over; i++) { w.step(); w.events.clear(); } if (int k = d.findWeather(opt("--weather", "")); k >= 0) w.weather = k;
  SetTraceLogLevel(LOG_WARNING); SetConfigFlags(FLAG_WINDOW_HIDDEN | FLAG_WINDOW_HIGHDPI); InitWindow(1440, 860, "x"); gfx::Renderer r; std::string err; if (!r.init(res + "/assets", err)) { std::fprintf(stderr, "%s\n", err.c_str()); return 1; }
  gfx::Scene s; s.quiet = true; s.showAll = !std::strcmp(opt("--all", "1"), "1"); s.reset(&w, &r, 0); gfx::Quality q; q.scale = float(atof(opt("--scale", "1"))); gfx::Cam cam; cam.dist = float(atof(opt("--dist", "24"))); cam.yaw = float(atof(opt("--yaw", "0")));
  int who = atoi(opt("--player", "0")); auto p = w.players[who].start; cam.target = {float(p.x) / 1024 + float(atof(opt("--dx", "0"))), 0, float(p.y) / 1024 + float(atof(opt("--dy", "0")))}; cam.target.y = r.ground(cam.target.x, cam.target.z); double t0 = 0;
  for (int f = 0; f < 90; f++) { if (f % 3 == 0) { s.beforeStep(); w.step(); s.afterStep(); w.events.clear(); } r.updateFog(0, .3f, s.showAll); r.setCam(cam, GetRenderWidth(), GetRenderHeight()); BeginDrawing(); s.draw(float(f % 3) / 3, 1 / 60.f, {}, 0, {}, q, 0); if (f == 89) { std::printf("%.1f ms/Bild  ", (GetTime() - t0) * 1000 / 58); Image im = LoadImageFromScreen(); ExportImage(im, opt("--out", "x.png")); } EndDrawing(); if (f == 31) t0 = GetTime(); }
  std::printf("%dx%d, %d Aufrufe, %d Dreiecke\n", GetRenderWidth(), GetRenderHeight(), r.drawn, r.tris); }
