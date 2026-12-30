// Partien KI gegen KI ohne Grafik, parallel über alle Kerne.
//   imperia_headless [--seeds N] [--seed0 S] [--size 96] [--level 0..2] [--minutes 75] [--only roman-viking] [--ffa] [--verbose]
#include "script/script.h"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <thread>
using namespace sim;
struct Job { std::vector<std::string> f; uint64_t seed; int winner = -1; int ticks = 0, stuck = 0, paths = 0, frozen = 0, kiErr = 0; std::string info; double ms = 0; };
int main(int argc, char** argv) {
  auto opt = [&](const char* n, const char* d) { for (int i = 1; i + 1 < argc; i++) if (!std::strcmp(argv[i], n)) return argv[i + 1]; return const_cast<char*>(d); }; auto has = [&](const char* n) { for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], n)) return true; return false; };
  int seeds = std::atoi(opt("--seeds", "4")), size = std::atoi(opt("--size", "96")), level = std::atoi(opt("--level", "1")), minutes = std::atoi(opt("--minutes", "75")); uint64_t s0 = std::strtoull(opt("--seed0", "1"), nullptr, 10); std::string only = opt("--only", ""), data = opt("--data", IMPERIA_DATA); bool verbose = has("--verbose");
  const char* F[] = {"roman", "viking", "japan"}; std::vector<Job> jobs;
  if (has("--ffa")) for (int s = 0; s < seeds; s++) jobs.push_back({{F[s % 3], F[(s + 1) % 3], F[(s + 2) % 3], F[s % 3]}, s0 + s});
  else for (int a = 0; a < 3; a++) for (int b = has("--cross") ? a + 1 : a; b < 3; b++) for (int s = 0; s < seeds; s++) { if (!only.empty() && only != std::string(F[a]) + "-" + F[b]) continue; bool sw = s & 1; jobs.push_back({{F[sw ? b : a], F[sw ? a : b]}, s0 + s}); }   // Seiten abwechselnd
  std::atomic<size_t> next{0}; std::vector<std::thread> th; int nt = verbose ? 1 : std::max(1, std::min(8, int(std::thread::hardware_concurrency()) - 2));
  for (int t = 0; t < nt; t++) th.emplace_back([&] { for (size_t i; (i = next++) < jobs.size();) { Job& j = jobs[i]; Defs d; script::Script sc; sc.verbose = verbose; if (auto e = sc.load(d, data); !e.empty()) { std::fprintf(stderr, "%s\n", e.c_str()); std::exit(2); }
    World w; w.brain = &sc; Config c; c.seed = j.seed; c.size = size; c.climate = int(j.seed % 3); for (auto& f : j.f) { PlayerCfg p; p.faction = f; p.ai = true; p.difficulty = level; c.players.push_back(p); } if (auto e = w.init(d, c); !e.empty()) { std::fprintf(stderr, "%s\n", e.c_str()); std::exit(2); }
    struct T { Id id = 0; V2 pos; int since = 0; bool told = false; }; std::vector<T> tr; auto t0 = std::chrono::steady_clock::now();
    while (!w.over && w.tick < minutes * 60 * TPS) { w.step(); w.events.clear();
      if (w.tick % 100 == 0) { tr.resize(w.ents.size()); for (size_t k = 0; k < w.ents.size(); k++) { auto& e = w.ents[k]; auto& q = tr[k];     // eingefroren = Auftrag, untätig, 40 s kein Fortschritt
          if (!e.alive || e.building || e.orders.empty() || (e.act != Act::Idle && e.act != Act::Walk) || q.id != e.id || len(e.pos - q.pos) > 300) { q = {e.id, e.pos, w.tick, false}; continue; }
          if (!q.told && w.tick - q.since > 40 * TPS) { q.told = true; j.frozen++; if (verbose) { auto t = e.orders[0].target; auto* n = w.node(t); auto* b = w.get(t); std::printf("   fest: %s Auftrag %d bei %d,%d Tick %d  Ziel %s Abstand %d trägt %d zurück %d Weg %d/%zu teil %d wartet %d Art %d Holz %d\n", w.def(e).id.c_str(), int(e.orders[0].type), e.cx(), e.cy(), w.tick, n ? "Vorkommen" : b ? w.def(*b).id.c_str() : "-", t ? w.distTo(e, t) : -1, e.carry, e.returning, e.pathIdx, e.path.size(), e.pathPartial, e.wantPath, e.gatherKind, w.players[e.owner].have(WOOD)); } } } } }
    if (verbose && !w.over) for (int p = 0; p < w.nPlayers; p++) { std::printf("Rest Spieler %d: %.300s\n", p, w.players[p].brain.c_str()); std::map<std::string, int> c2; for (auto& e : w.ents) if (e.alive && e.owner == p) { c2[w.def(e).id + (e.building ? "" : "/" + std::to_string(e.orders.empty() ? 0 : int(e.orders[0].type)))]++; if (w.players[p].pop < 40) std::printf("  %s@%d,%d", w.def(e).id.c_str(), e.cx(), e.cy()); } for (auto& [k, n] : c2) std::printf("  %s:%d", k.c_str(), n); std::printf("\n"); }
    j.ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count(); j.ticks = w.tick; j.winner = w.over ? w.winner : -1; j.stuck = w.statStuck; j.paths = w.statPaths; j.kiErr = sc.errorCount;
    for (int p = 0; p < w.nPlayers; p++) { auto& P = w.players[p]; int g = 0; for (int r = 0; r < NRES; r++) g += P.st.gathered[r] / 1000; char b[160]; std::snprintf(b, sizeof b, " | %-6s Z%d %d:%02d/%d:%02d max%3d ges%6d t%d v%d g%d", j.f[p].c_str(), P.age, P.st.ageTick[2] / 1200, P.st.ageTick[2] / 20 % 60, P.st.ageTick[3] / 1200, P.st.ageTick[3] / 20 % 60, P.st.maxPop, g, P.st.killed, P.st.lost, P.st.razed); j.info += b; } } });
  for (auto& t : th) t.join();
  std::map<std::string, std::array<int, 3>> mat; std::map<std::string, std::array<int, 2>> tot; int open = 0, frozen = 0, stuck = 0, err = 0; double tk = 0, ms = 0; int sideWin[4] = {};
  for (auto& j : jobs) { std::printf("seed %3llu %5.1f min  Sieger %-7s fest %d stau %d%s\n", (unsigned long long)j.seed, j.ticks / 1200.0, j.winner < 0 ? "KEINER" : j.f[j.winner].c_str(), j.frozen, j.stuck, j.info.c_str()); frozen += j.frozen; stuck += j.stuck; err += j.kiErr; tk += j.ticks; ms += j.ms;
    if (j.winner < 0) open++; else sideWin[j.winner]++;
    for (size_t p = 0; p < j.f.size(); p++) if (j.f.size() == 2 ? j.f[0] != j.f[1] : true) { tot[j.f[p]][1]++; if (int(p) == j.winner) tot[j.f[p]][0]++; }
    if (j.f.size() == 2 && j.f[0] != j.f[1]) { std::string a = std::min(j.f[0], j.f[1]), b = std::max(j.f[0], j.f[1]); auto& m = mat[a + "-" + b]; if (j.winner < 0) m[2]++; else m[j.f[j.winner] == a ? 0 : 1]++; } }
  std::printf("\n%zu Partien, %d ohne Ende, Ø %.1f min Spielzeit, %.0f× Echtzeit je Kern, eingefroren %d, Staus %d, KI-Fehler %d, Siege je Startplatz %d/%d/%d/%d\n", jobs.size(), open, tk / 1200 / double(jobs.size()), tk * 50 / ms, frozen, stuck, err, sideWin[0], sideWin[1], sideWin[2], sideWin[3]);
  for (auto& [k, m] : mat) std::printf("  %-14s %d : %d%s\n", k.c_str(), m[0], m[1], m[2] ? (" (offen " + std::to_string(m[2]) + ")").c_str() : ""); for (auto& [k, m] : tot) std::printf("  %-7s %d/%d = %.0f %%\n", k.c_str(), m[0], m[1], 100.0 * m[0] / m[1]);
  return open || err ? 1 : 0;
}
