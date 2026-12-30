// Wegfindung: A* auf Kacheln (Zielbereich statt Einzelkachel), Glättung per Sichtlinie, Zusammenhangsgebiete.
#include "world.h"
#include <algorithm>
#include <climits>
#include <cmath>
namespace sim {
namespace {
struct Scratch { std::vector<int> g, from; std::vector<uint32_t> mark, closed; uint32_t stamp = 0; std::vector<std::pair<uint64_t, int>> heap; };
thread_local Scratch S;
struct Rect { int x0, y0, x1, y1; };   // 1/1024 Kachel
int rectDist(V2 p, const Rect& r) { int dx = std::max({r.x0 - p.x, 0, p.x - r.x1}), dy = std::max({r.y0 - p.y, 0, p.y - r.y1}); return len({dx, dy}); }
const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DY[8] = {0, 0, 1, -1, 1, -1, 1, -1};
bool clearLine(const World& w, V2 a, V2 b, int player) {
  V2 d = b - a; int L = len(d); int n = L / 200 + 1; const int R = 300;
  for (int i = 0; i <= n; i++) {
    int x = a.x + int(int64_t(d.x) * i / n), y = a.y + int(int64_t(d.y) * i / n);
    if (!w.passable((x - R) / ONE, (y - R) / ONE, player) || !w.passable((x + R) / ONE, (y - R) / ONE, player) ||
        !w.passable((x - R) / ONE, (y + R) / ONE, player) || !w.passable((x + R) / ONE, (y + R) / ONE, player)) return false;
  }
  return true;
}
}

uint32_t World::component(int p, int x, int y) {
  if (!inMap(x, y)) return 0;
  auto& c = comp[p];
  if (compVer[p] != mapVersion || c.size() != size_t(W * H)) {
    c.assign(W * H, 0); compVer[p] = mapVersion; uint32_t n = 0; std::vector<int> st; auto& cs = compSize[p]; cs.assign(1, 0);
    for (int i = 0; i < W * H; i++) {
      if (c[i] || !passable(i % W, i / W, p)) continue;
      c[i] = ++n; cs.push_back(0); st.push_back(i);
      while (!st.empty()) { int k = st.back(); st.pop_back(); cs[n]++; int kx = k % W, ky = k / W;
        for (int d = 0; d < 4; d++) { int a = kx + DX[d], b = ky + DY[d]; if (inMap(a, b) && !c[idx(a, b)] && passable(a, b, p)) { c[idx(a, b)] = n; st.push_back(idx(a, b)); } } }
    }
  }
  return c[idx(x, y)];
}

bool World::sealsOff(int p, int tx, int ty, int w, int h) {
  auto in = [&](int x, int y) { return x >= tx && x < tx + w && y >= ty && y < ty + h; };
  auto site = [&](int i) { const Ent* o = get(occ[size_t(i)]); return o && o->building && !o->started && def(*o).line && !def(*o).gate && !def(*o).bridge; };   // geplante Mauerstücke zählen schon mit
  uint32_t my = 0; int s = -1, tiles = 0; for (int y = ty; y < ty + h; y++) for (int x = tx; x < tx + w; x++) if (uint32_t c = component(p, x, y)) { my = c; tiles++; }
  if (!my) return false;                        // Fläche ist schon gesperrt (Mauer ersetzt Palisade): ändert nichts
  // größtes Reststück suchen: von jedem freien Nachbarn aus fluten, bis eines (fast) das ganze Gebiet erfasst
  std::vector<uint8_t> seen(size_t(W) * H, 0); std::vector<int> st; const int need = int(compSize[size_t(p)][my]) - tiles - 40;
  for (int y = ty - 1; y <= ty + h; y++) for (int x = tx - 1; x <= tx + w; x++) { if (in(x, y) || component(p, x, y) != my || seen[size_t(s = idx(x, y))] || site(s)) continue;
    int n = 0; seen[size_t(s)] = 1; st.assign(1, s); while (!st.empty()) { int k = st.back(); st.pop_back(); n++; for (int d = 0; d < 4; d++) { int a = k % W + DX[d], b = k / W + DY[d]; if (!inMap(a, b) || in(a, b) || seen[size_t(idx(a, b))] || component(p, a, b) != my || site(idx(a, b))) continue; seen[size_t(idx(a, b))] = 1; st.push_back(idx(a, b)); } }
    if (n >= need) return false; }
  return true;
}

void World::requestPath(Ent& e, Id target, V2 goal, int range) {
  e.pathTarget = target; e.pathGoal = goal; e.pathRange = range;
  if (!e.wantPath) { e.wantPath = true; pathQueue.push_back(e.id); }
}

void World::servePaths() {
  int budget = 26000; size_t i = 0;             // höchstens so viele Kachel-Expansionen pro Schritt; Rest wartet
  for (; i < pathQueue.size() && budget > 0; i++) {
    Ent* e = get(pathQueue[i]); if (!e || !e->wantPath) continue;
    e->wantPath = false; statPaths++; findPath(*e); budget -= int(S.heap.size()) / 2 + 60 + e->noPathUntil; e->noPathUntil = 0;
  }
  pathQueue.erase(pathQueue.begin(), pathQueue.begin() + std::ptrdiff_t(i));
}

void World::findPath(Ent& e) {
  e.path.clear(); e.pathIdx = 0; e.pathPartial = false; int expanded = 0;
  Rect r{e.pathGoal.x, e.pathGoal.y, e.pathGoal.x, e.pathGoal.y}; int range = e.pathRange; bool exact = !e.pathTarget;
  if (Ent* t = get(e.pathTarget)) {
    if (t->building) r = {t->tx * ONE, t->ty * ONE, (t->tx + t->w) * ONE, (t->ty + t->h) * ONE};
    else { r = {t->pos.x, t->pos.y, t->pos.x, t->pos.y}; range = std::max(range, 740); }
  } else if (Node* n = node(e.pathTarget)) {
    if (n->type != NodeType::Deer) r = {n->tx * ONE, n->ty * ONE, (n->tx + 1) * ONE, (n->ty + 1) * ONE};
    else { r = {n->pos.x, n->pos.y, n->pos.x, n->pos.y}; range = std::max(range, 740); }
  } else if (e.pathTarget) return;
  int sx = e.cx(), sy = e.cy(), gx = e.pathGoal.x / ONE, gy = e.pathGoal.y / ONE; int P = e.owner;
  auto centre = [](int x, int y) { return V2{x * ONE + ONE / 2, y * ONE + ONE / 2}; };
  auto isGoal = [&](int x, int y) { return exact && range < 740 ? (x == gx && y == gy) : rectDist(centre(x, y), r) <= range; };
  if (exact && range < 740 && sx == gx && sy == gy) { e.path.push_back(e.pathGoal); return; }
  if (!exact && isGoal(sx, sy) && passable(sx, sy, P)) { e.path.push_back(centre(sx, sy)); return; }
  // ist das Ziel überhaupt erreichbar?
  uint32_t my = component(P, sx, sy); bool reach = my == 0;
  if (!reach) {
    int m = range / ONE + 1; int x0 = std::max(0, r.x0 / ONE - m), x1 = std::min(W - 1, r.x1 / ONE + m), y0 = std::max(0, r.y0 / ONE - m), y1 = std::min(H - 1, r.y1 / ONE + m);
    for (int y = y0; y <= y1 && !reach; y++) for (int x = x0; x <= x1; x++) if (component(P, x, y) == my && isGoal(x, y)) { reach = true; break; }
  }
  // Angreifer vor einem abgeriegelten Lager: der Weg darf durch bekannte Feindbauten führen (teuer) und endet am ersten Hindernis
  const bool breach = !reach && !e.orders.empty() && (e.orders[0].type == Ord::AttackMove || e.orders[0].type == Ord::Attack);
  auto foeWall = [&](int x, int y) { if (!breach || !inMap(x, y) || passable(x, y, P)) return false; const Ent* o = get(occ[size_t(idx(x, y))]); return o && o->building && hostile(P, o->owner) && (o->seenBy >> P & 1) && !def(*o).bridge; };
  size_t N = size_t(W) * H;
  if (S.g.size() < N) { S.g.assign(N, 0); S.from.assign(N, 0); S.mark.assign(N, 0); S.closed.assign(N, 0); S.stamp = 0; }
  if (++S.stamp == 0) { std::fill(S.mark.begin(), S.mark.end(), 0); std::fill(S.closed.begin(), S.closed.end(), 0); S.stamp = 1; }
  S.heap.clear();
  auto h = [&](int x, int y) { V2 c = centre(x, y); int dx = std::max({r.x0 - c.x, 0, c.x - r.x1}), dy = std::max({r.y0 - c.y, 0, c.y - r.y1});
    int a = std::max(dx, dy), b = std::min(dx, dy); return std::max(0, int((int64_t(a) * 10 + int64_t(b) * 4) / ONE) - range * 14 / ONE); };
  auto push = [&](int f, int i) { S.heap.push_back({(uint64_t(uint32_t(f)) << 32) | uint32_t(i), i}); std::push_heap(S.heap.begin(), S.heap.end(), std::greater<>()); };
  int start = idx(sx, sy); S.g[start] = 0; S.from[start] = -1; S.mark[start] = S.stamp; push(h(sx, sy), start);
  int best = start, bestH = h(sx, sy), found = -1; const int cap = reach || breach ? INT_MAX : 2500;
  while (!S.heap.empty()) {
    int cur = S.heap.front().second; std::pop_heap(S.heap.begin(), S.heap.end(), std::greater<>()); S.heap.pop_back();
    if (S.closed[cur] == S.stamp) continue;
    S.closed[cur] = S.stamp; int x = cur % W, y = cur / W;
    if (cur != start && isGoal(x, y)) { found = cur; break; }
    int hh = h(x, y); if (hh < bestH) { bestH = hh; best = cur; }
    if (++expanded > cap) break;
    bool curBlocked = !passable(x, y, P);
    for (int d = 0; d < 8; d++) {
      int a = x + DX[d], b = y + DY[d], toll = 0; if (!passable(a, b, P)) { if (d >= 4 || !foeWall(a, b)) continue; toll = 80; }
      if (d >= 4 && !curBlocked && (!passable(a, y, P) || !passable(x, b, P))) continue;
      int i = idx(a, b); if (S.closed[i] == S.stamp) continue;
      int ng = S.g[cur] + (d < 4 ? 10 : 14) + toll;
      if (S.mark[i] != S.stamp || ng < S.g[i]) { S.mark[i] = S.stamp; S.g[i] = ng; S.from[i] = cur; push(ng + h(a, b), i); }
    }
  }
  e.noPathUntil = expanded;      // Kosten an servePaths melden
  if (found < 0) { e.pathPartial = true; found = best; }
  std::vector<V2> raw; for (int i = found; i >= 0 && i != start; i = S.from[i]) raw.push_back(centre(i % W, i / W));
  std::reverse(raw.begin(), raw.end());
  if (breach && !e.pathPartial) { e.pathPartial = true; for (size_t i = 0; i < raw.size(); i++) if (!passable(raw[i].x / ONE, raw[i].y / ONE, P)) { raw.resize(i); break; } }
  if (raw.empty()) return;
  if (exact && !e.pathPartial && range < 740) raw.back() = e.pathGoal;
  V2 a = e.pos; size_t k = 0;
  while (k < raw.size()) {
    size_t j = k; while (j + 1 < raw.size() && clearLine(*this, a, raw[j + 1], P)) j++;
    e.path.push_back(raw[j]); a = raw[j]; k = j + 1;
  }
}
}
