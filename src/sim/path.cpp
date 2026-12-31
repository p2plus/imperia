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
}
bool clearLine(const World& w, V2 a, V2 b, int player, bool dry) {
  V2 d = b - a; int L = len(d); int n = L / 200 + 1; const int R = 300;
  for (int i = 0; i <= n; i++) {
    int x = a.x + int(int64_t(d.x) * i / n), y = a.y + int(int64_t(d.y) * i / n);
    if (dry && (w.mire(x / ONE, y / ONE) || w.mire((x - R) / ONE, (y - R) / ONE) || w.mire((x + R) / ONE, (y - R) / ONE) || w.mire((x - R) / ONE, (y + R) / ONE) || w.mire((x + R) / ONE, (y + R) / ONE))) return false;
    if (!w.passable((x - R) / ONE, (y - R) / ONE, player) || !w.passable((x + R) / ONE, (y - R) / ONE, player) ||
        !w.passable((x - R) / ONE, (y + R) / ONE, player) || !w.passable((x + R) / ONE, (y + R) / ONE, player)) return false;
  }
  return true;
}

uint32_t World::component(int p, int x, int y) {
  if (!inMap(x, y)) return 0;
  auto& c = comp[p];
  if (compVer[p] != mapVersion || c.size() != size_t(W * H)) {
    c.assign(W * H, 0); compVer[p] = mapVersion; uint32_t n = 0; std::vector<int> st; auto& cs = compSize[p]; cs.assign(1, 0);
    for (int i = 0; i < W * H; i++) {
      if (c[i] || !passable(i % W, i / W, p) || mire(i % W, i / W)) continue;
      c[i] = ++n; cs.push_back(0); st.push_back(i);
      while (!st.empty()) { int k = st.back(); st.pop_back(); cs[n]++; int kx = k % W, ky = k / W;
        for (int d = 0; d < 4; d++) { int a = kx + DX[d], b = ky + DY[d]; if (inMap(a, b) && !c[idx(a, b)] && passable(a, b, p) && !mire(a, b)) { c[idx(a, b)] = n; st.push_back(idx(a, b)); } } }
    }
  }
  return c[idx(x, y)];
}

// Ein kleiner toter Winkel hinter der Mauer darf abgeschnitten werden, das Dorf selbst oder der Weg hinaus nie
bool World::sealsOff(int p, int tx, int ty, int w, int h) {
  auto in = [&](int x, int y) { return x >= tx && x < tx + w && y >= ty && y < ty + h; };
  auto site = [&](int i) { const Ent* o = get(occ[size_t(i)]); return o && o->building && !o->started && def(*o).line && !def(*o).gate && !def(*o).bridge; };   // geplante Mauerstücke zählen schon mit
  uint32_t my = 0; int s = -1, tiles = 0; for (int y = ty; y < ty + h; y++) for (int x = tx; x < tx + w; x++) if (uint32_t c = component(p, x, y)) { my = c; tiles++; }
  if (!my) return false;                        // Fläche ist schon gesperrt (Mauer ersetzt Palisade): ändert nichts
  // größtes Reststück suchen: von jedem freien Nachbarn aus fluten, bis eines (fast) das ganze Gebiet erfasst
  std::vector<uint8_t> seen(size_t(W) * H, 0); std::vector<int> st; uint8_t mark = 0; const int need = int(compSize[size_t(p)][my]) - tiles - 700;
  for (int y = ty - 1; y <= ty + h; y++) for (int x = tx - 1; x <= tx + w; x++) { if (in(x, y) || component(p, x, y) != my || seen[size_t(s = idx(x, y))] || site(s)) continue;
    int n = 0; mark++; seen[size_t(s)] = mark; st.assign(1, s); while (!st.empty()) { int k = st.back(); st.pop_back(); n++; for (int d = 0; d < 4; d++) { int a = k % W + DX[d], b = k / W + DY[d]; if (!inMap(a, b) || in(a, b) || seen[size_t(idx(a, b))] || component(p, a, b) != my || site(idx(a, b))) continue; seen[size_t(idx(a, b))] = mark; st.push_back(idx(a, b)); } }
    if (n >= need) { for (auto& e : ents) if (e.alive && !e.building && !e.inside && e.owner == p && !in(e.cx(), e.cy()) && component(p, e.cx(), e.cy()) == my && seen[size_t(idx(e.cx(), e.cy()))] != mark && !site(idx(e.cx(), e.cy()))) return true;   // niemand bleibt in der Nische zurück
      return false; } }
  return true;
}

bool World::reaches(int p, V2 from, Id b) {
  const Ent* t = get(b); if (!t) return false; uint32_t my = component(p, from.x / ONE, from.y / ONE); if (!my) return true;
  for (int y = t->ty - 1; y <= t->ty + t->h; y++) for (int x = t->tx - 1; x <= t->tx + t->w; x++) if (component(p, x, y) == my) return true;
  return false;
}

std::vector<V2> World::route(V2 from, V2 to) const {
  auto open = [&](int i) { return terrain[size_t(i)] != WATER && terrain[size_t(i)] != MOUNTAIN && terrain[size_t(i)] != MARSH && !nodeAt[size_t(i)]; };
  auto near = [&](V2 t) { t = {std::clamp(t.x, 0, W - 1), std::clamp(t.y, 0, H - 1)}; for (int r = 0; r < 12; r++) for (int y = t.y - r; y <= t.y + r; y++) for (int x = t.x - r; x <= t.x + r; x++) if (inMap(x, y) && open(idx(x, y))) return idx(x, y); return -1; };
  int a = near(from), b = near(to); std::vector<V2> out; if (a < 0 || b < 0) return out;
  std::vector<int> prev(size_t(W) * H, -1), q{b}; prev[size_t(b)] = b;      // vom Ziel her fluten, dann vom Start aus ablesen
  for (size_t h = 0; h < q.size() && prev[size_t(a)] < 0; h++) { int k = q[h], x = k % W, y = k / W; static const int X[8] = {1, -1, 0, 0, 1, 1, -1, -1}, Y[8] = {0, 0, 1, -1, 1, -1, 1, -1};
    for (int d = 0; d < 8; d++) { int u = x + X[d], v = y + Y[d]; if (!inMap(u, v) || prev[size_t(idx(u, v))] >= 0 || !open(idx(u, v)) || (d > 3 && (!open(idx(u, y)) || !open(idx(x, v))))) continue; prev[size_t(idx(u, v))] = k; q.push_back(idx(u, v)); } }
  if (prev[size_t(a)] < 0) return out; for (int k = a;; k = prev[size_t(k)]) { out.push_back({k % W, k / W}); if (k == b) break; }
  return out;
}

bool World::linked(int p, int x, int y) {
  const V2 s{players[p].start.x / ONE, players[p].start.y / ONE}; uint32_t home = 0; for (int r = 0; r < 7 && !home; r++) for (int v = s.y - r; v <= s.y + r && !home; v++) for (int u = s.x - r; u <= s.x + r && !home; u++) home = component(p, u, v);
  if (home) for (int v = y - 3; v <= y + 3; v++) for (int u = x - 3; u <= x + 3; u++) if (component(p, u, v) == home) return true; return false;
}
Id World::farNode(int p, int kind) {
  Id best = 0; int64_t bd = INT64_MAX; for (size_t i = 0; i < nodes.size(); i++) { auto& n = nodes[i]; if (!n.alive || !explored(p, n.tx, n.ty) || int(n.type) != kind) continue; int64_t l = len2(n.pos - players[p].start); if (l < bd && !linked(p, n.tx, n.ty)) { bd = l; best = NODE | Id(i); } } return best;
}
// Eine Brücke ist zwei Kacheln breit und steht an beiden Enden auf festem Land. Furten zählen als Wasser, sonst endete sie mitten im Fluss.
bool World::spanFrom(int p, int x, int y, int dir, Crossing& out) const {
  static const int X[4] = {1, -1, 0, 0}, Y[4] = {0, 0, 1, -1}; const int dx = X[dir], dy = Y[dir], sx = dir > 1, sy = dir < 2, bridge = defs->find("bridge"); if (bridge < 0) return false;
  auto on = [&](int t, int l) { return V2{x + dx * t + sx * l, y + dy * t + sy * l}; }; auto in = [&](V2 q) { return inMap(q.x, q.y) && explored(p, q.x, q.y); };
  auto wet = [&](V2 q) { const int g = terrain[size_t(idx(q.x, q.y))]; return g == WATER || g == FORD || g == MARSH; };   // Sumpf steht unter Wasser und trägt keinen Brückenkopf
  auto free = [&](int t) { for (int l = 0; l < 2; l++) { const V2 q = on(t, l); if (!in(q)) return false; const size_t i = size_t(idx(q.x, q.y)); if (wet(q) || terrain[i] == MOUNTAIN || nodeAt[i] || occ[i]) return false; } return true; };
  // Ein fertiges Teil in gleicher Flucht gilt als Ufer: so lässt sich eine zerstörte Lücke schließen, aber keine Abzweigung mitten im Fluss bauen
  auto deck = [&](int t, int s) { const V2 q = on(t, 0), r = on(t, 1), b = on(t + s * 2, 0); if (!in(q) || !in(r) || !in(b)) return false; const Ent* o = get(occ[size_t(idx(q.x, q.y))]); if (!o || !o->done || !def(*o).bridge || occ[size_t(idx(r.x, r.y))] != o->id) return false; const Ent* n = get(occ[size_t(idx(b.x, b.y))]); return !wet(b) || (n && def(*n).bridge); };
  const bool d0 = deck(0, -1); if (!d0 && !free(0)) return false; int L = 0; bool deep = false, d1 = false;
  for (;; L++) { if (L > 12) return false; if (L && ((d1 = deck(L + 1, 1)) || free(L + 1))) break; bool any = false;
    for (int l = 0; l < 2; l++) { const V2 q = on(L + 1, l); if (!in(q)) return false; const size_t i = size_t(idx(q.x, q.y)); if (occ[i] || nodeAt[i] || terrain[i] == MOUNTAIN) return false; any |= wet(q); deep |= terrain[i] == WATER; } if (!any) return false; }
  if (!deep) return false; int from = d0 ? 1 : 0, to = d1 ? L : L + 1; if ((to - from + 1) & 1) { if (!d1 && free(to + 1)) to++; else if (!d0 && free(from - 1)) from--; else return false; }
  const V2 a = on(from, 0), b = on(to, 0); out.at = {std::min(a.x, b.x), std::min(a.y, b.y)}; out.vert = dir > 1; out.len = L; out.parts = (to - from + 1) / 2; out.gain = 0;
  for (int i = 0; i < out.parts; i++) { const V2 q = out.piece(i); if (!canPlace(p, bridge, q.x, q.y, false)) return false; } return true;
}
bool World::spanNear(int p, int x, int y, int dir, Crossing& out) const {
  int best = INT_MAX; Crossing k; for (int e = 0; e < 4; e++) { if (dir >= 0 && e != dir) continue; const int dx = e == 0 ? 1 : e == 1 ? -1 : 0, dy = e == 2 ? 1 : e == 3 ? -1 : 0;
    for (int t = 4; t >= -13; t--) if (spanFrom(p, x + dx * t, y + dy * t, e, k)) { const int off = t > 0 ? t : std::max(0, -t - k.len - 1), cost = k.len + off * 3; if (off < 5 && cost < best) { best = cost; out = k; } } } return best < INT_MAX;
}
bool World::planBridge(int p, V2 to, Crossing& out) {
  const V2 h{players[p].start.x / ONE, players[p].start.y / ONE}; const size_t N = size_t(W) * H; static const int X[4] = {1, -1, 0, 0}, Y[4] = {0, 0, 1, -1};
  auto land = [&](int x, int y) { return inMap(x, y) && explored(p, x, y) && terrain[size_t(idx(x, y))] != WATER && terrain[size_t(idx(x, y))] != MOUNTAIN && (passable(x, y, p) || nodeAt[size_t(idx(x, y))]); };
  auto flood = [&](V2 s, bool loose) { std::vector<int> d(N, -1), q; for (int r = 0; r < 7 && q.empty(); r++) for (int y = s.y - r; y <= s.y + r && q.empty(); y++) for (int x = s.x - r; x <= s.x + r; x++) if (inMap(x, y) && (loose ? land(x, y) : passable(x, y, p) && explored(p, x, y))) { d[size_t(idx(x, y))] = 0; q.push_back(idx(x, y)); break; }
    for (size_t i = 0; i < q.size(); i++) { int k = q[i]; for (int e = 0; e < 4; e++) { int a = k % W + X[e], b = k / W + Y[e]; if (inMap(a, b) && d[size_t(idx(a, b))] < 0 && (loose ? land(a, b) : passable(a, b, p) && explored(p, a, b))) { d[size_t(idx(a, b))] = d[size_t(k)] + 1; q.push_back(idx(a, b)); } } } return d; };
  auto A = flood(h, false), B = flood(to, false); int direct = -1; for (int r = 0; r < 4 && direct < 0; r++) for (int y = to.y - r; y <= to.y + r; y++) for (int x = to.x - r; x <= to.x + r; x++) if (inMap(x, y) && A[size_t(idx(x, y))] >= 0) direct = A[size_t(idx(x, y))];
  // Größe der freien Fläche hinter jeder Landung: eine Lichtung im Uferwald taugt nicht als Brückenkopf
  std::vector<int> room(N, 0); { std::vector<int> q; for (size_t s = 0; s < N; s++) { if (room[s] || !passable(int(s) % W, int(s) / W, p)) continue; q.assign(1, int(s)); room[s] = 1; for (size_t i = 0; i < q.size(); i++) for (int e = 0; e < 4; e++) { const int a = q[i] % W + X[e], b = q[i] / W + Y[e]; if (inMap(a, b) && !room[size_t(idx(a, b))] && passable(a, b, p)) { room[size_t(idx(a, b))] = 1; q.push_back(idx(a, b)); } } for (int k : q) room[size_t(k)] = int(q.size()); } }
  int best = INT_MAX; Crossing k;
  // Erst eine Landung mit freiem Weg zum Ziel suchen, dann eine, bei der noch Wald zu fällen ist, zuletzt irgendein anderes Ufer in der Richtung
  for (int pass = 0; pass < 3 && best == INT_MAX; pass++) { if (pass == 1) B = flood(to, true);
  for (int y = 2; y < H - 3; y++) for (int x = 2; x < W - 3; x++) { int a = A[size_t(idx(x, y))]; if (a < 0) continue;
    for (int e = 0; e < 4; e++) { if (A[size_t(idx(x + (e > 1), y + (e < 2)))] < 0 || !spanFrom(p, x, y, e, k)) continue; const int L = k.len, u = x + X[e] * (L + 1), v = y + Y[e] * (L + 1), b = B[size_t(idx(u, v))]; int cost;
      if (b >= 0) cost = a + b + L * 5; else if (pass == 2 && direct < 0 && A[size_t(idx(u, v))] < 0) cost = 4000 + a / 2 + int(isqrt64(int64_t(u - to.x) * (u - to.x) + int64_t(v - to.y) * (v - to.y))) + L * 5 + std::max(0, 200 - room[size_t(idx(u, v))]) * 3; else continue;
      if (cost < best) { best = cost; out = k; out.gain = direct < 0 ? 9999 : direct - (a + b); } } } }
  return best < INT_MAX;
}

// Marschweg eines Verbandes: wie route(), aber um Gebäude herum und durch eigene Tore
std::vector<V2> World::marchPath(int p, V2 from, V2 to) const {
  std::vector<V2> out; int a = idx(from.x / ONE, from.y / ONE), b = idx(to.x / ONE, to.y / ONE); auto open = [&](int x, int y) { return inMap(x, y) && passable(x, y, p) && !mire(x, y); }; if (!open(a % W, a / W) || !open(b % W, b / W)) return out;
  std::vector<int> prev(size_t(W) * H, -1), q{b}; prev[size_t(b)] = b;
  for (size_t h = 0; h < q.size() && prev[size_t(a)] < 0; h++) { int k = q[h], x = k % W, y = k / W; static const int X[8] = {1, -1, 0, 0, 1, 1, -1, -1}, Y[8] = {0, 0, 1, -1, 1, -1, 1, -1};
    for (int d = 0; d < 8; d++) { int u = x + X[d], v = y + Y[d]; if (!open(u, v) || prev[size_t(idx(u, v))] >= 0 || (d > 3 && (!open(u, y) || !open(x, v)))) continue; prev[size_t(idx(u, v))] = k; q.push_back(idx(u, v)); } }
  if (prev[size_t(a)] < 0) return out; for (int k = a; k != b; k = prev[size_t(k)]) out.push_back({(k % W) * ONE + ONE / 2, (k / W) * ONE + ONE / 2}); out.push_back(to); return out;
}

// Ring um das Dorf als kleinster Schnitt: jede freie Kachel kostet ein Mauerstück, Wald, Wasser und Fels sind umsonst.
bool World::planWall(int p, int rIn, int rOut, int maxLen, int nGates, WallPlan& out, bool fresh) {
  out = {}; V2 c = players[p].start; for (auto& e : ents) if (e.alive && e.owner == p && e.def == defs->towncenter) { c = e.pos; break; }
  int cx = c.x / ONE, cy = c.y / ONE, R = rOut + 1, B = 2 * R + 1, x0 = cx - R, y0 = cy - R; size_t N = size_t(B) * B; auto at = [&](int x, int y) { return size_t(y - y0) * B + size_t(x - x0); };
  uint32_t my = 0; for (int r = 2; r < 7 && !my; r++) for (int y = cy - r; y <= cy + r && !my; y++) for (int x = cx - r; x <= cx + r; x++) if ((my = component(p, x, y))) break;
  std::vector<uint8_t> ride(size_t(W) * H, 0); if (my) { std::vector<int> f; for (int r = 2; r < 7 && f.empty(); r++) for (int y = cy - r; y <= cy + r && f.empty(); y++) for (int x = cx - r; x <= cx + r; x++) if (component(p, x, y) == my) { f.push_back(idx(x, y)); ride[size_t(f[0])] = 1; break; }   // wohin Reiter kommen, also auch durch Sumpf
    for (size_t h = 0; h < f.size(); h++) for (int d = 0; d < 4; d++) { const int a = f[h] % W + DX[d], b = f[h] / W + DY[d]; if (inMap(a, b) && !ride[size_t(idx(a, b))] && passable(a, b, p)) { ride[size_t(idx(a, b))] = 1; f.push_back(idx(a, b)); } } }
  enum : uint8_t { SOLID, FREE, FIX, SRC, SINK }; std::vector<uint8_t> kind(N, SOLID);
  std::vector<const Ent*> own; for (auto& e : ents) if (e.alive && e.building && e.owner == p && !def(e).line && !def(e).gate && !def(e).bridge && len(e.pos - c) < (rOut - 5) * ONE) own.push_back(&e);
  for (int y = y0; y < y0 + B; y++) for (int x = x0; x < x0 + B; x++) { if (!inMap(x, y)) continue; int i = idx(x, y), cheb = std::max(std::abs(x - cx), std::abs(y - cy)); uint8_t& k = kind[at(x, y)]; const Ent* o = get(occ[i]);
    if (o && (def(*o).line || def(*o).gate) && !def(*o).bridge && o->owner == p) {   // fresh: so planen, als stünde noch kein Wall; vorhandene Stücke dürfen mitbenutzt werden
      if (!fresh) continue; bool in = cheb <= rIn; for (auto* b : own) in |= x >= b->tx - 3 && y >= b->ty - 3 && x < b->tx + b->w + 3 && y < b->ty + b->h + 3; k = in ? SRC : cheb >= rOut ? SINK : FREE; continue; }
    // Halt geben nur Wasser, Fels und dichter Wald. Adern, Steine, Beeren und Einzelbäume verschwinden mit der Zeit: die Mauer hält Abstand
    bool gone = false; if (int nd = nodeAt[size_t(i)]) { if (nodes[size_t(nd - 1)].type != NodeType::Tree) gone = true; else { int thick = 0; for (int b = y - 2; b <= y + 2; b++) for (int a = x - 2; a <= x + 2; a++) { if (!inMap(a, b)) { thick++; continue; } int m = nodeAt[size_t(idx(a, b))]; thick += (m && nodes[size_t(m - 1)].type == NodeType::Tree) || terrain[size_t(idx(a, b))] == WATER || terrain[size_t(idx(a, b))] == MOUNTAIN; } gone = thick < 11; } }
    if (!gone && !passable(x, y, p) && !(o && o->owner == p)) continue; if (!gone && !o && my && !ride[size_t(i)]) continue;   /* Sumpf hält nur Fußvolk auf, Reiter kämen hindurch: der Ring zählt ihn nicht als Mauer */ bool by = false; for (int d = 0; d < 8 && !by && !gone; d++) { int a = x + DX[d], b = y + DY[d]; if (!inMap(a, b)) continue; if (int m = nodeAt[size_t(idx(a, b))]; m && nodes[size_t(m - 1)].type != NodeType::Tree) by = true; if (const Ent* q = get(occ[size_t(idx(a, b))]); q && !def(*q).line && !def(*q).gate && !def(*q).bridge) by = true; }
    bool in = cheb <= rIn; for (auto* b : own) if (x >= b->tx - 3 && y >= b->ty - 3 && x < b->tx + b->w + 3 && y < b->ty + b->h + 3) in = true;
    k = in ? SRC : cheb >= rOut ? SINK : o || terrain[i] == FORD || terrain[i] == MARSH || gone || by ? FIX : FREE; }
  std::vector<int> q; static const int OX[4] = {1, -1, 0, 0}, OY[4] = {0, 0, 1, -1};
  auto onRing = [&](int c) { return c > rIn && (c - rIn - 2) % 3 == 0; };
  auto base = kind; struct Gate { V2 t; bool rot; int sg, score; };   // t = Mitte, sg = Richtung nach draußen
  // Tore sind feste Stücke des Rings: innen davor gehört zum Dorf, draußen davor zur Welt, die Mauer schließt von selbst an
  auto solve = [&](const std::vector<Gate>& gs, int lim, std::vector<V2>& walls) -> int {
  walls.clear(); kind = base; for (auto& g : gs) { V2 u = g.rot ? V2{0, 1} : V2{1, 0}, n = g.rot ? V2{1, 0} : V2{0, 1}; for (int w = -1; w <= 1; w++) for (int d = -2; d <= 3; d++) { V2 q{g.t.x + u.x * w + n.x * d * g.sg, g.t.y + u.y * w + n.y * d * g.sg}; uint8_t& k = kind[at(q.x, q.y)]; if (d == 0) k = SOLID; else if (k != SOLID) k = d < 0 ? SRC : SINK; } }
  // Fluss auf geteilten Knoten: 2i = hinein, 2i+1 = hinaus. used = Fluss durch die Kachel, flow = Fluss über die vier Kanten
  std::vector<std::array<int16_t, 4>> flow(N, {0, 0, 0, 0}); std::vector<int16_t> used(N, 0); std::vector<int> prev(N * 2); int total = 0;
  // Mauern folgen geraden Fluchten: Kacheln auf den Bauringen (alle drei Kacheln ein Quadrat um das Dorf) sind billiger als Treppen dazwischen
  auto cap = [&](size_t i) { if (kind[i] != FREE) return 30000; int c = std::max(std::abs(int(i) % B - R), std::abs(int(i) / B - R)); return onRing(c) ? 1 : 3; };
  auto bfs = [&]() -> int { std::fill(prev.begin(), prev.end(), -1); q.clear(); for (size_t i = 0; i < N; i++) if (kind[i] == SRC) { prev[i * 2 + 1] = -2; q.push_back(int(i * 2 + 1)); }
    for (size_t h = 0; h < q.size(); h++) { int n = q[h]; size_t i = size_t(n) / 2; int x = int(i) % B, y = int(i) / B; auto go = [&](int m) { if (prev[size_t(m)] == -1) { prev[size_t(m)] = n; q.push_back(m); } };
      if (n & 1) { for (int d = 0; d < 4; d++) { int a = x + OX[d], b = y + OY[d]; if (a < 0 || b < 0 || a >= B || b >= B) continue; size_t j = size_t(b) * B + size_t(a); if (kind[j] == SOLID || kind[j] == SRC) continue; if (kind[j] == SINK) { prev[j * 2] = n; return int(j * 2); } go(int(j * 2)); } if (used[i] > 0) go(int(i * 2)); }
      else { if (used[i] < cap(i)) go(int(i * 2 + 1)); for (int d = 0; d < 4; d++) { int a = x + OX[d], b = y + OY[d]; if (a < 0 || b < 0 || a >= B || b >= B) continue; size_t j = size_t(b) * B + size_t(a); if (flow[j][size_t(d ^ 1)] > 0) go(int(j * 2 + 1)); } } }
    return -1; };
  for (int end; (end = bfs()) >= 0;) { if (++total > lim * 3) return -1;
    for (int n = end; prev[size_t(n)] >= 0; n = prev[size_t(n)]) { int m = prev[size_t(n)]; size_t i = size_t(m) / 2, j = size_t(n) / 2; if (i == j) { used[i] = int16_t(used[i] + ((m & 1) ? -1 : 1)); continue; } int dx = int(j % size_t(B)) - int(i % size_t(B)), dy = int(j / size_t(B)) - int(i / size_t(B)); size_t d = dx == 1 ? 0 : dx == -1 ? 1 : dy == 1 ? 2 : 3; if (m & 1) flow[i][d]++; else flow[j][d ^ 1]--; } }
  if (!total) return 0;
  // Schnitt nächst der Quelle liegt eng am Dorf; hier der nächst der Senke: mehr Platz innen
  std::vector<uint8_t> back(N * 2, 0); q.clear(); for (size_t i = 0; i < N; i++) if (kind[i] == SINK) { back[i * 2] = 1; q.push_back(int(i * 2)); }
  for (size_t h = 0; h < q.size(); h++) { int n = q[h]; size_t i = size_t(n) / 2; int x = int(i) % B, y = int(i) / B; auto go = [&](size_t m) { if (!back[m]) { back[m] = 1; q.push_back(int(m)); } };
    if (n & 1) { if (used[i] < cap(i)) go(i * 2); for (int d = 0; d < 4; d++) { int a = x + OX[d], b = y + OY[d]; if (a < 0 || b < 0 || a >= B || b >= B) continue; size_t j = size_t(b) * B + size_t(a); if (kind[j] != SOLID && kind[j] != SINK && flow[i][size_t(d)] > 0) go(j * 2); } }
    else { if (kind[i] != SINK && used[i] > 0) go(i * 2 + 1); for (int d = 0; d < 4; d++) { int a = x + OX[d], b = y + OY[d]; if (a < 0 || b < 0 || a >= B || b >= B) continue; size_t j = size_t(b) * B + size_t(a); if (kind[j] != SOLID && kind[j] != SINK) go(j * 2 + 1); } } }
  for (size_t i = 0; i < N; i++) if (kind[i] == FREE && back[i * 2 + 1] && !back[i * 2]) { V2 t{x0 + int(i % size_t(B)), y0 + int(i / size_t(B))}; walls.push_back(t); }
  if (int(walls.size()) > lim) return -1;
  // Ecken schließen: wo zwei Stücke nur über Eck stehen, füllt ein drittes die Fuge
  { std::vector<uint8_t> on(N, 0); for (auto t : walls) on[at(t.x, t.y)] = 1; for (size_t k = 0, n = walls.size(); k < n; k++) for (int sx : {-1, 1}) { V2 t = walls[k]; if (t.x + sx < x0 || t.x + sx >= x0 + B || t.y + 1 >= y0 + B || !on[at(t.x + sx, t.y + 1)] || on[at(t.x + sx, t.y)] || on[at(t.x, t.y + 1)]) continue; for (V2 f : {V2{t.x + sx, t.y}, V2{t.x, t.y + 1}}) if (kind[at(f.x, f.y)] == FREE) { on[at(f.x, f.y)] = 1; walls.push_back(f); break; } } }
  return int(walls.size()); };
  // Zieht sich lichter Wald vom Dorf bis nach draußen, gibt es sonst gar keinen Ring: dann hält er vorläufig mit, und die KI bessert nach, sobald er gefällt ist
  if (solve({}, maxLen, out.walls) < 0) { for (int y = y0; y < y0 + B; y++) for (int x = x0; x < x0 + B; x++) if (inMap(x, y) && base[at(x, y)] == FIX) if (int m = nodeAt[size_t(idx(x, y))]; m && nodes[size_t(m - 1)].type == NodeType::Tree) base[at(x, y)] = SOLID;
    if (solve({}, maxLen, out.walls) < 0) { out = {}; return false; } }
  if (nGates <= 0) return true;
  out.walls.clear();
  // Wohin führt ein Tor? Weglänge zur Kartenmitte, gemessen von dort aus
  auto spread = [&](std::vector<int>& away, auto open) { away.assign(size_t(W) * H, -1); q.clear(); for (int r = 0; r < W / 2 && q.empty(); r++) for (int y = H / 2 - r; y <= H / 2 + r && q.empty(); y++) for (int x = W / 2 - r; x <= W / 2 + r; x++) if (inMap(x, y) && component(p, x, y) == my && open(x, y)) { away[size_t(idx(x, y))] = 0; q.push_back(idx(x, y)); break; }
    for (size_t h = 0; h < q.size(); h++) { int k = q[h]; for (int d = 0; d < 4; d++) { int a = k % W + OX[d], b = k / W + OY[d]; if (inMap(a, b) && away[size_t(idx(a, b))] < 0 && passable(a, b, p) && !mire(a, b) && open(a, b)) { away[size_t(idx(a, b))] = away[size_t(k)] + 1; q.push_back(idx(a, b)); } } } };
  std::vector<int> away, after; spread(away, [](int, int) { return true; });
  int gd = defs->find("palisadegate"); if (gd < 0) return false; std::vector<Gate> cs;
  for (int y = cy - rOut + 4; y <= cy + rOut - 4; y++) for (int x = cx - rOut + 4; x <= cx + rOut - 4; x++) for (bool rot : {false, true}) { int dx = x - cx, dy = y - cy, out1 = std::abs(rot ? dx : dy), along = std::abs(rot ? dy : dx); if (out1 < rIn + 1 || out1 > rOut - 4 || along > out1 - 1) continue;
    int sg = (rot ? dx : dy) > 0 ? 1 : -1; V2 u = rot ? V2{0, 1} : V2{1, 0}, n = rot ? V2{1, 0} : V2{0, 1}; bool ok = true;
    for (int w = -1; w <= 1 && ok; w++) for (int d = -2; d <= 3 && ok; d++) { V2 t{x + u.x * w + n.x * d * sg, y + u.y * w + n.y * d * sg}; ok = inMap(t.x, t.y) && t.x > 2 && t.y > 2 && t.x < W - 3 && t.y < H - 3 && away[size_t(idx(t.x, t.y))] >= 0 && base[at(t.x, t.y)] != SOLID && (d != 0 || base[at(t.x, t.y)] == FREE) && (d <= 0 || base[at(t.x, t.y)] != SRC); }
    if (!ok || !canPlace(p, gd, x - u.x, y - u.y, rot)) continue;
    int room = 0; V2 f{x + n.x * 6 * sg, y + n.y * 6 * sg}; for (int b = f.y - 4; b <= f.y + 4; b++) for (int a = f.x - 4; a <= f.x + 4; a++) room += inMap(a, b) && (away[size_t(idx(a, b))] >= 0 || (mire(a, b) && ride[size_t(idx(a, b))])); if (room < 45) continue;   // draußen freies Feld, keine Waldschneise
    cs.push_back({{x, y}, rot, sg, away[size_t(idx(x + n.x * 3 * sg, y + n.y * 3 * sg))] - room / 3 + (onRing(out1) ? 0 : 6)}); }
  std::stable_sort(cs.begin(), cs.end(), [](const Gate& a, const Gate& b) { return a.score < b.score; });
  auto far = [](V2 a, V2 b) { return std::abs(a.x - b.x) + std::abs(a.y - b.y); }; std::vector<Gate> gs; std::vector<V2> walls;
  int miss = 0;   // abgeschnittenes Land; dorthin führt notfalls ein weiteres Tor
  for (int round = 0; round < nGates + 2 && (round < nGates || miss > 150); round++) { int bm = 0; std::vector<V2> tried; const Gate* pick = nullptr; int best = INT_MAX; std::vector<V2> bw; int lead = INT_MAX;
    for (auto& g : cs) { if (int(tried.size()) >= (round < nGates ? 18 : 40) && (pick || round || int(tried.size()) >= 90)) break; bool skip = false; for (auto& o : gs) skip |= far(o.t, g.t) < 18; for (auto t : tried) skip |= far(t, g.t) < 4; if (skip) continue; tried.push_back(g.t); if (lead == INT_MAX) lead = g.score;
      auto with = gs; with.push_back(g); int n = solve(with, maxLen, walls); if (n < 0) continue; int cost = n * 2 + (round ? 0 : (g.score - lead) * 2); if (cost >= best) continue;
      std::vector<uint8_t> shut(size_t(W) * H, 0); for (auto t : walls) shut[size_t(idx(t.x, t.y))] = 1; for (auto& o : with) for (int w = -1; w <= 1; w++) shut[size_t(idx(o.t.x + (o.rot ? 0 : w), o.t.y + (o.rot ? w : 0)))] = 1; spread(after, [&](int x, int y) { return !shut[size_t(idx(x, y))]; });
      bool ok = true; for (auto& o : with) ok &= (round >= nGates || after[size_t(idx(o.t.x + (o.rot ? 3 * o.sg : 0), o.t.y + (o.rot ? 0 : 3 * o.sg)))] >= 0) && after[size_t(idx(o.t.x - (o.rot ? o.sg : 0), o.t.y - (o.rot ? 0 : o.sg)))] < 0; if (!ok) continue;
      std::vector<uint8_t> in(size_t(W) * H, 0); q.clear(); for (int r = 2; r < 7 && q.empty(); r++) for (int y = cy - r; y <= cy + r && q.empty(); y++) for (int x = cx - r; x <= cx + r; x++) if (component(p, x, y) == my && my) { in[size_t(idx(x, y))] = 1; q.push_back(idx(x, y)); break; }   // vom Dorfzentrum aus muss jedes Tor erreichbar sein
      for (size_t h = 0; h < q.size(); h++) { int k = q[h]; for (int d = 0; d < 4; d++) { int a = k % W + OX[d], b = k / W + OY[d]; if (inMap(a, b) && !in[size_t(idx(a, b))] && passable(a, b, p) && !mire(a, b) && !shut[size_t(idx(a, b))]) { in[size_t(idx(a, b))] = 1; q.push_back(idx(a, b)); } } }
      int lost = 0; { std::vector<uint8_t> out1(size_t(W) * H, 0); q.clear(); for (auto& o : with) { int k = idx(o.t.x + (o.rot ? 3 * o.sg : 0), o.t.y + (o.rot ? 0 : 3 * o.sg)); if (in[size_t(k)]) ok = false; else if (!out1[size_t(k)]) { out1[size_t(k)] = 1; q.push_back(k); } }
        for (size_t h = 0; h < q.size(); h++) { int k = q[h]; for (int d = 0; d < 4; d++) { int a = k % W + OX[d], b = k / W + OY[d]; if (inMap(a, b) && !out1[size_t(idx(a, b))] && passable(a, b, p) && !mire(a, b) && !shut[size_t(idx(a, b))]) { out1[size_t(idx(a, b))] = 1; q.push_back(idx(a, b)); } } }
        for (int i = 0; i < W * H; i++) if (comp[size_t(p)][size_t(i)] == my) lost += !(out1[size_t(i)] || in[size_t(i)] || shut[size_t(i)]); }   // der Ring darf niemandem den einzigen Weg abschneiden
      for (auto& o : with) ok &= in[size_t(idx(o.t.x - (o.rot ? o.sg : 0), o.t.y - (o.rot ? 0 : o.sg)))] != 0; if (!ok) continue;
      if (lost > 150) cost += 200 + lost; else if (round >= nGates) cost -= 200; if (cost >= best) continue; bm = lost; best = cost; pick = &g; bw = walls; }
    if (!pick) break; gs.push_back(*pick); out.walls = bw; miss = bm; }
  if (gs.empty() || miss > 150) { out = {}; return false; } for (auto& g : gs) out.gates.push_back({{g.t.x - (g.rot ? 0 : 1), g.t.y - (g.rot ? 1 : 0)}, g.rot});
  V2 o = gs[0].t; std::stable_sort(out.walls.begin(), out.walls.end(), [&](V2 a, V2 b) { return len2(a - o) < len2(b - o); });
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
  const bool breach = !reach && !e.orders.empty() && (e.orders[0].type == Ord::AttackMove || e.orders[0].type == Ord::Patrol || e.orders[0].type == Ord::Attack);
  auto foeWall = [&](int x, int y) { if (!breach || !inMap(x, y) || passable(x, y, P)) return false; const Ent* o = get(occ[size_t(idx(x, y))]); return o && o->building && hostile(P, o->owner) && (o->seenBy >> P & 1) && (!def(*o).bridge || def(*o).gate) && canHurt(def(e), def(*o)); };
  size_t N = size_t(W) * H;
  if (S.g.size() < N) { S.g.assign(N, 0); S.from.assign(N, 0); S.mark.assign(N, 0); S.closed.assign(N, 0); S.stamp = 0; }
  if (++S.stamp == 0) { std::fill(S.mark.begin(), S.mark.end(), 0); std::fill(S.closed.begin(), S.closed.end(), 0); S.stamp = 1; }
  S.heap.clear();
  auto h = [&](int x, int y) { V2 c = centre(x, y); int dx = std::max({r.x0 - c.x, 0, c.x - r.x1}), dy = std::max({r.y0 - c.y, 0, c.y - r.y1});
    int a = std::max(dx, dy), b = std::min(dx, dy); return std::max(0, int((int64_t(a) * 10 + int64_t(b) * 4) / ONE) - range * 14 / ONE); };
  auto push = [&](int f, int i) { S.heap.push_back({(uint64_t(uint32_t(f)) << 32) | uint32_t(i), i}); std::push_heap(S.heap.begin(), S.heap.end(), std::greater<>()); };
  int start = idx(sx, sy); S.g[start] = 0; S.from[start] = -1; S.mark[start] = S.stamp; push(h(sx, sy), start);
  int best = start, bestH = h(sx, sy), found = -1; const int cap = reach || breach ? INT_MAX : 2500;
  // Großzügige Wege: Abstand zu Mauern, Wald und Hauswänden halten, Gedränge umgehen, und jeder nimmt eine eigene Spur
  const bool heavy = (def(e).tags & (defs->tagBit("cavalry") | defs->tagBit("siege"))) != 0;   // Sumpf, Furt und Geröll kosten so viel Weg, wie sie Zeit kosten, sofern man sie schon kennt
  const bool rider = rides(e); auto comfort = [&](int a, int b) { int t = 0; const size_t here = size_t(idx(a, b)); const auto soil = terrain[here]; const int mud = occ[here] || soil < FORD || !explored(P, a, b) ? 0 : soil == FORD ? 6 : soil == MARSH ? (rider ? 4 : 40) : soil == SCREE && heavy ? 3 : 0; for (int d = 0; d < 8; d++) { int u = a + DX[d], v = b + DY[d]; if (!inMap(u, v) || block[size_t(idx(u, v))]) t++; }
    int k = t >= 4 ? 7 : t ? 4 : 0; if (size_t c = size_t(b / 2) * size_t(gridW) + size_t(a / 2); c + 1 < gridStart.size()) { int n = gridStart[c + 1] - gridStart[c]; if (n > 2) k += std::min(12, (n - 2) * 3); }
    uint32_t q = (uint32_t(e.id) & 7) * 73856093u ^ uint32_t(a >> 2) * 19349663u ^ uint32_t(b >> 2) * 83492791u; return k + mud + int((q >> 9) % 3); };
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
      if (!rider && !mire(x, y) && (mire(a, b) || (d >= 4 && (mire(a, y) || mire(x, b))))) continue;   // zu Fuß führt kein Weg hinein, nur hinaus
      int i = idx(a, b); if (S.closed[i] == S.stamp) continue;
      int ng = S.g[cur] + (d < 4 ? 10 : 14) + toll + comfort(a, b);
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
  auto lineCost = [&](V2 p, V2 q) { V2 d = q - p; int L = len(d), n = L / ONE + 1; int64_t c = int64_t(L) * 10 / ONE; for (int i = 1; i <= n; i++) c += comfort(std::clamp((p.x + int(int64_t(d.x) * i / n)) / ONE, 0, W - 1), std::clamp((p.y + int(int64_t(d.y) * i / n)) / ONE, 0, H - 1)); return int(c); };
  auto gAt = [&](V2 p) { return S.g[size_t(idx(p.x / ONE, p.y / ONE))]; }; int ga = 0;
  while (k < raw.size()) {
    size_t j = k; while (j + 1 < raw.size() && clearLine(*this, a, raw[j + 1], P, !rider) && lineCost(a, raw[j + 1]) <= gAt(raw[j + 1]) - ga + 12) j++;
    e.path.push_back(raw[j]); a = raw[j]; ga = gAt(a); k = j + 1;
  }
}
}
