// Zufallskarten: Startplätze auf einem Ring, gleiche Startvorräte für alle, Rest aus Rauschen; Verbindung wird garantiert.
#include "world.h"
#include <algorithm>
#include <cmath>
namespace sim {
namespace {
struct Noise { uint64_t s;
  double h(int x, int y) const { uint64_t z = s ^ (uint64_t(uint32_t(x)) * 0x9E3779B97F4A7C15ull) ^ (uint64_t(uint32_t(y)) * 0xC2B2AE3D27D4EB4Full); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return double((z ^ (z >> 31)) >> 40) / double(1 << 24); }
  double at(double x, double y) const { int ix = int(std::floor(x)), iy = int(std::floor(y)); double fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    double a = h(ix, iy), b = h(ix + 1, iy), c = h(ix, iy + 1), d = h(ix + 1, iy + 1); return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy; }
  double fbm(double x, double y) const { return at(x, y) * .55 + at(x * 2.1 + 17, y * 2.1 - 5) * .28 + at(x * 4.3 - 31, y * 4.3 + 11) * .17; } };
}

bool World::generateMap(const Config& c, std::string& err) {
  W = H = c.size; size_t N = size_t(W) * H; if (W < 48 || W > 260) { err = "Kartengröße ungültig"; return false; }
  struct Style { double water, mountain, dirt, forest, relief; }; static const Style styles[NMAPS] = {{.345, .665, .66, .585, 1}, {.44, .72, .68, .60, 1}, {.29, .585, .62, .60, 1.45}, {.32, .69, .70, .50, 1}, {.27, .72, .55, .67, 1.1}, {.25, .74, .68, .59, 1}, {.22, .76, .68, .59, 1}, {.24, .74, .66, .59, 1},
    {.24, .74, .68, .59, 1}, {.22, .74, .66, .59, 1}, {.18, .76, .66, .60, 1}, {.22, .75, .66, .59, 1}};
  const Style& S = styles[std::clamp(c.map, 0, NMAPS - 1)];
  terrain.assign(N, GRASS); height.assign(N, 100); block.assign(N, 0); occ.assign(N, 0); nodeAt.assign(N, 0); nodes.clear();
  Noise el{rng.next() * 7919ull + 1}, fo{rng.next() * 104729ull + 3}, mo{rng.next() * 15485863ull + 5};
  int n = nPlayers; double base = rng.unit() * 6.28318530718, R = W * (n == 2 ? .34 : .35); std::vector<std::pair<double, double>> st;
  for (int i = 0; i < n; i++) { double a = base + 6.28318530718 * i / n; double ca = std::cos(a), sa = std::sin(a); double k = std::min(1.18, 1 / std::max(std::fabs(ca), std::fabs(sa)));   // Richtung Ecken etwas weiter hinaus
    st.push_back({W / 2.0 + ca * R * k, H / 2.0 + sa * R * k}); }
  auto dStart = [&](double x, double y) { double b = 1e9; for (auto& s : st) b = std::min(b, std::hypot(x - s.first, y - s.second)); return b; };
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
    double e = el.fbm(x / 21.0, y / 21.0), m = mo.fbm(x / 15.0, y / 15.0), ds = dStart(x, y); double safe = std::clamp((ds - 15) / 7, 0.0, 1.0); int i = idx(x, y);
    e = .5 + (e - .5) * safe; m *= safe; height[i] = uint8_t(std::clamp(100 + (e - .5) * 200 * (e > .5 ? S.relief : 1), 0.0, 255.0));
    if (e < S.water) terrain[i] = WATER; else if (e < S.water + .027) terrain[i] = SAND; else if (m > S.mountain && e > .42) terrain[i] = MOUNTAIN; else if (el.fbm(x / 9.0 + 90, y / 9.0) > S.dirt) terrain[i] = DIRT;
  }
  // einzelne Kacheln glätten
  for (int it = 0; it < 2; it++) { auto t = terrain; for (int y = 1; y < H - 1; y++) for (int x = 1; x < W - 1; x++) for (Terrain k : {WATER, MOUNTAIN}) {
    int c4 = 0; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) if (dx || dy) c4 += terrain[idx(x + dx, y + dy)] == k; int i = idx(x, y); if (terrain[i] == k && c4 < 3) t[i] = k == WATER ? SAND : GRASS; else if (terrain[i] != k && c4 > 5) t[i] = k; }
    terrain = t; }
  // Flussland: je ein Flussarm zwischen zwei Startplätzen, von der Mitte zum Rand; überall gleich, mit Furt. Um die Mitte bleibt Land.
  const bool deep = c.map == 6 || c.map == 10 || c.map == 11; if ((c.map == 5 || c.map == 6) && n > 1) { double ph = rng.unit() * 6.283, ford = R * .62; std::vector<std::pair<double, double>> arm(N, {99, 0}); auto dir = [&](int p) { return base + 6.28318530718 * (p + .5) / n; };
    for (int p = 0; p < n; p++) { double a = dir(p), ca = std::cos(a), sa = std::sin(a); for (double t = deep ? 0 : 8; t < W; t += .4) { double off = 3.2 * std::sin(t * .16 + ph) * std::clamp((t - 8) / 8, 0.0, 1.0), x = W / 2.0 + ca * t - sa * off, y = H / 2.0 + sa * t + ca * off; for (int v = int(y) - 5; v <= int(y) + 5; v++) for (int u = int(x) - 5; u <= int(x) + 5; u++) if (inMap(u, v)) { double d = std::hypot(u + .5 - x, v + .5 - y); auto& q = arm[size_t(idx(u, v))]; if (d < q.first) q = {d, t}; } } }
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = size_t(idx(x, y)); auto [d, t] = arm[i]; if (dStart(x + .5, y + .5) < 13) continue; if (d < 2.1) terrain[i] = !deep && t > ford && t < ford + 6 ? FORD : WATER; else if (d < 3.4 && terrain[i] != WATER) terrain[i] = SAND; if (d < 4.5) height[i] = uint8_t(std::clamp(int(height[i]), 92, 100)); if (d < 7 && t > ford - 2 && t < ford + 8 && d >= 2.1 && (terrain[i] == WATER || terrain[i] == MOUNTAIN)) terrain[i] = DIRT; } }
  // ---- Karten mit viel Wasser. Alles hängt an den Startplätzen, so hat jeder die gleichen Wege. ----
  const double cx0 = W / 2.0, cy0 = H / 2.0; auto calm = [&](size_t i, int lo, int hi) { height[i] = uint8_t(std::clamp(int(height[i]), lo, hi)); }; auto dry = [&](size_t i) { if (terrain[i] == WATER || terrain[i] == MOUNTAIN) terrain[i] = GRASS; calm(i, 97, 116); };
  if (c.map == 8) {   // Seenplatte: viele Seen, dazwischen Bäche mit Furten. Zu Fuß geht es überall hin, mit Brücken schneller
    struct Lake { double x, y, r; }; std::vector<Lake> l; const int want = W * W / 900; for (int k = 0; k < 4000 && int(l.size()) < want; k++) { Lake q{8 + rng.unit() * (W - 16), 8 + rng.unit() * (H - 16), 4.5 + rng.unit() * 3.5}; bool ok2 = dStart(q.x, q.y) > 15 + q.r; for (auto& o : l) ok2 &= std::hypot(o.x - q.x, o.y - q.y) > o.r + q.r + 7; if (ok2) l.push_back(q); }
    auto wet = [&](int u, int v, bool ford) { if (!inMap(u, v) || dStart(u + .5, v + .5) < 14) return; size_t i = size_t(idx(u, v)); if (terrain[i] != WATER) terrain[i] = ford ? FORD : WATER; calm(i, 92, 98); };
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (auto& q : l) { double d = std::hypot(x + .5 - q.x, y + .5 - q.y) + (el.fbm(x / 6.0 + 11, y / 6.0) - .5) * 5; if (d < q.r) wet(x, y, false); else if (d < q.r + 1.6) { size_t i = size_t(idx(x, y)); if (terrain[i] != WATER && dStart(x + .5, y + .5) > 13) { terrain[i] = SAND; calm(i, 94, 104); } } }
    for (size_t a = 0; a < l.size(); a++) { size_t b = a; double bd = 34; for (size_t k = 0; k < l.size(); k++) if (k > a) if (double d = std::hypot(l[k].x - l[a].x, l[k].y - l[a].y); d < bd) { bd = d; b = k; } if (b == a) continue; const double dx = (l[b].x - l[a].x) / bd, dy = (l[b].y - l[a].y) / bd;
      for (double t = 0; t < bd; t += .4) { double o = 1.6 * std::sin(t * .35 + double(a)), px = l[a].x + dx * t - dy * o, py = l[a].y + dy * t + dx * o; bool ford = std::fabs(t - bd / 2) < 2.6; for (int v = int(py) - 2; v <= int(py) + 2; v++) for (int u = int(px) - 2; u <= int(px) + 2; u++) if (std::hypot(u + .5 - px, v + .5 - py) < 1.5) wet(u, v, ford); } } }
  if (c.map == 9) {   // Großer See: man kann außen herum, der kurze Weg und das Gold führen über die Inselkette
    const double lake = W * .235; std::vector<std::array<double, 3>> is{{cx0, cy0, W * .055 + 1.5}}; for (int p = 0; p < n; p++) for (double f : {.0, .5}) { if (f == .5 && n > 4) continue; double a = base + 6.28318530718 * (p + f) / n, ca = std::cos(a), sa = std::sin(a), px = cx0, py = cy0; for (int q = 0; q < 12; q++) { const double t = (px - cx0) * ca + (py - cy0) * sa + 9, ex = cx0 + ca * t - px, ey = cy0 + sa * t - py, go = q ? 8.5 : W * .055 + 7.5; if (std::fabs(ex) > std::fabs(ey)) px += ex > 0 ? go : -go; else py += ey > 0 ? go : -go; if (std::hypot(px - cx0, py - cy0) > lake) break; is.push_back({px, py, 3.2}); } }   /* Stufen längs der Achsen, damit jede Brücke gerade passt */
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = size_t(idx(x, y)); if (dStart(x + .5, y + .5) < 12) continue; double d = std::hypot(x + .5 - cx0, y + .5 - cy0) + (el.fbm(x / 13.0, y / 13.0) - .5) * 7; if (d > lake + 6) continue; if (d > lake) { if (terrain[i] == WATER || terrain[i] == MOUNTAIN) terrain[i] = d < lake + 2 ? SAND : DIRT; calm(i, 94, 106); continue; } double k = 1e9; for (auto& q : is) k = std::min(k, std::hypot(x + .5 - q[0], y + .5 - q[1]) - q[2]); if (k < 0) { terrain[i] = k > -1.2 ? SAND : GRASS; calm(i, 98, 108); } else { terrain[i] = WATER; height[i] = 92; } } }
  if (c.map == 10) {   // Inselreich: jeder sitzt auf seiner Insel, in der Mitte liegt eine freie. Ohne Brücke kommt niemand irgendwohin
    auto site = st; site.push_back({cx0, cy0}); const double mid = R * .18;   // die Mitte bekommt weniger Land als die Reiche
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = size_t(idx(x, y)); double a = 1e9, b = 1e9; for (size_t k = 0; k < site.size(); k++) { double d = std::hypot(x + .5 - site[k].first, y + .5 - site[k].second) + (k + 1 == site.size() ? mid : 0); if (d < a) { b = a; a = d; } else b = std::min(b, d); } double gap = (b - a) + (el.fbm(x / 12.0, y / 12.0) - .5) * 6, edge = std::min({x, y, W - 1 - x, H - 1 - y}) + (el.fbm(x / 9.0 + 50, y / 9.0) - .5) * 7;
      if (dStart(x + .5, y + .5) < 13) continue; if (gap < 5.4 || edge < 4) { terrain[i] = WATER; height[i] = 92; } else if (gap < 8 || edge < 6) { terrain[i] = SAND; calm(i, 94, 102); } else if (terrain[i] == WATER) dry(i); } }
  if (c.map == 11 && n > 1) {   // Zwillingsstrom: zwei tiefe Flüsse nebeneinander teilen die Karte, der Streifen dazwischen gehört niemandem
    const double A[2] = {base + 6.28318530718 * .5 / n, base + 6.28318530718 * (n / 2 + .5) / n}; const double half = 7.5 + W * .015, ph = rng.unit() * 6.283;
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { double d = 1e9; for (double a : A) { double ca = std::cos(a), sa = std::sin(a), t = std::max(0.0, (x + .5 - cx0) * ca + (y + .5 - cy0) * sa); d = std::min(d, std::hypot(x + .5 - cx0 - ca * t, y + .5 - cy0 - sa * t)); } d += 1.6 * std::sin((x + y) * .11 + ph) + (el.fbm(x / 10.0, y / 10.0) - .5) * 3; size_t i = size_t(idx(x, y)); const double off = std::fabs(d - half);
      if (dStart(x + .5, y + .5) < 12) continue; if (off < 2.2) { terrain[i] = WATER; height[i] = 92; } else if (off < 3.6) { if (terrain[i] != WATER || d < half) terrain[i] = SAND; calm(i, 94, 102); } else if (d < half) dry(i); else if (off < 7 && (terrain[i] == WATER || terrain[i] == MOUNTAIN)) terrain[i] = DIRT; } }
  // Schatzinsel: ein Wassergraben um die Mitte, das reichste Vorkommen liegt innen
  const double isle = W * (n > 3 ? .13 : .115); if (c.map == 7) for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { double d = std::hypot(x + .5 - W / 2.0, y + .5 - H / 2.0) + (el.fbm(x / 15.0, y / 15.0) - .5) * isle * .95 + (el.fbm(x / 5.0 + 40, y / 5.0) - .5) * 1.6; size_t i = size_t(idx(x, y)); if (d < isle) { if (terrain[i] == WATER || terrain[i] == MOUNTAIN) terrain[i] = GRASS; height[i] = uint8_t(std::clamp(int(height[i]), 98, 118)); } else if (d < isle + 4.2) { terrain[i] = WATER; height[i] = 92; } else if (d < isle + 7) { terrain[i] = d < isle + 5.4 ? SAND : terrain[i] == WATER || terrain[i] == MOUNTAIN ? DIRT : terrain[i]; height[i] = uint8_t(std::clamp(int(height[i]), 94, 108)); } }
  // Engstellen: wo der Weg eines Reiches zur Mitte auf tiefes Wasser trifft, liegen sich zwei gerade Ufer gegenüber. Dort passt immer eine Brücke
  std::vector<uint8_t> bay(N, 0);   // hier wächst nichts
  if (deep) for (int p = 0; p < n; p++) { const double dx = W / 2.0 - st[p].first, dy = H / 2.0 - st[p].second, L = std::hypot(dx, dy); int a = -1; for (int k = 0; k <= int(L); k++) { const int x = int(st[p].first + dx * k / L), y = int(st[p].second + dy * k / L); const bool wet = terrain[idx(x, y)] == WATER; if (wet && a < 0) a = k; if (wet || a < 0) continue;
      if (k - a >= 3) { const double m = (a + k - 1) / 2.0; const int mx = int(st[p].first + dx * m / L), my = int(st[p].second + dy * m / L); const bool hor = std::fabs(dx) > std::fabs(dy); for (int s = -2; s <= 2; s++) for (int e : {-1, 1}) for (int t = e < 0 ? 1 : 0; t < 14; t++) { const int u = mx + (hor ? e * t : s), v = my + (hor ? s : e * t); if (!inMap(u, v)) break; auto& q = terrain[idx(u, v)]; if (t <= 2) q = WATER; else { if (t > 5 && q != WATER && q != MOUNTAIN) break; if (q == WATER || q == MOUNTAIN || t < 5) q = SAND; } bay[size_t(idx(u, v))] = t < 6; height[idx(u, v)] = uint8_t(t <= 2 ? 92 : 97); } } a = -1; } }
  auto solid = [&](int i) { return terrain[i] == WATER || terrain[i] == MOUNTAIN; };
  // Verbindung aller Startplätze zur Mitte
  auto flood = [&](int sx, int sy) { std::vector<uint8_t> f(N, 0); std::vector<int> q{idx(sx, sy)}; f[q[0]] = 1; while (!q.empty()) { int k = q.back(); q.pop_back(); int x = k % W, y = k / W;
    const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1}; for (int d = 0; d < 4; d++) { int a = x + dx[d], b = y + dy[d]; if (inMap(a, b) && !f[idx(a, b)] && !solid(idx(a, b))) { f[idx(a, b)] = 1; q.push_back(idx(a, b)); } } } return f; };
  for (int i = 1; i < n && !deep; i++) {
    auto f = flood(int(st[0].first), int(st[0].second)); if (f[idx(int(st[i].first), int(st[i].second))]) continue;
    for (int leg = 0; leg < 2; leg++) { auto a = st[leg ? i : 0]; double tx = W / 2.0, ty = H / 2.0; int L = int(std::hypot(tx - a.first, ty - a.second)) * 2;
      for (int k = 0; k <= L; k++) { double wob = std::sin(k * .13) * 2.0; int cx = int(a.first + (tx - a.first) * k / L + wob), cy = int(a.second + (ty - a.second) * k / L - wob);
        for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++) if (dx * dx + dy * dy < 7 && inMap(cx + dx, cy + dy)) { int j = idx(cx + dx, cy + dy); if (solid(j)) terrain[j] = terrain[j] == WATER ? SAND : DIRT; } } } }
  // Auf Stromland liegt jedes Reich an seinem eigenen Ufer, auf der Schatzinsel gehört die Insel mit zum Spiel
  auto reach = flood(int(st[0].first), int(st[0].second)); auto also = [&](int x, int y) { auto g = flood(x, y); for (size_t i = 0; i < N; i++) reach[i] |= g[i]; }; if (deep) for (int i = 1; i < n; i++) also(int(st[size_t(i)].first), int(st[size_t(i)].second)); if (c.map == 7 || c.map >= 9) also(W / 2, H / 2);
  for (size_t i = 0; i < N; i++) if (solid(int(i))) block[i] = 1;

  auto firm = [&](int x, int y) { int k = 0; for (int v = y - 1; v <= y + 1; v++) for (int u = x - 1; u <= x + 1; u++) k += inMap(u, v) && (terrain[idx(u, v)] == WATER || terrain[idx(u, v)] == FORD); return !k; };   // Ufer und schmale Landzungen liegen im Bild unter Wasser
  auto freeTile = [&](int x, int y) { return x > 1 && y > 1 && x < W - 2 && y < H - 2 && !block[idx(x, y)] && terrain[idx(x, y)] != FORD && !bay[size_t(idx(x, y))] && !nodeAt[idx(x, y)] && reach[idx(x, y)]; };
  auto put = [&](NodeType t, int x, int y) { Node d; d.type = t; d.alive = true; d.tx = int16_t(x); d.ty = int16_t(y); d.pos = d.dest = {x * ONE + ONE / 2, y * ONE + ONE / 2};
    static const int amt[] = {100, 520, 380, 170, 160}; d.amount = d.maxAmount = amt[int(t)] * 1000; d.variant = uint8_t(rng.range(0, 255)); d.hp = 9; int i = idx(x, y);
    if (t == NodeType::Deer) { d.walking = true; double a = rng.unit() * 6.283; d.dir = {int(std::cos(a) * ONE), int(std::sin(a) * ONE)}; d.timer = rng.range(20, 200); } else { nodeAt[i] = int(nodes.size()) + 1; block[i] = 2; }
    nodes.push_back(d); };
  auto cluster = [&](NodeType t, double cx, double cy, int count, double clear) {   // zusammenhängender Haufen, nächster freier Platz zuerst
    std::vector<std::pair<double, int>> c2; for (int y = int(cy) - 12; y <= cy + 12; y++) for (int x = int(cx) - 12; x <= cx + 12; x++) if (inMap(x, y) && freeTile(x, y) && firm(x, y) && dStart(x + .5, y + .5) > clear) c2.push_back({std::hypot(x + .5 - cx, y + .5 - cy) + fo.h(x, y) * .7, idx(x, y)});
    std::sort(c2.begin(), c2.end()); int k = 0; for (auto& p : c2) { if (k >= count) break; put(t, p.second % W, p.second / W); k++; } return k == count; };
  // Startvorräte: gleiche Winkel/Abstände relativ zur Kartenmitte
  double jit = rng.unit() * 1.0 - .5; bool ok = true;
  struct Item { NodeType t; double ang, dist; int count; }; const Item items[] = {
    {NodeType::Berries, .9 + jit, 7.2, 6}, {NodeType::Gold, -.9 + jit, 9.5, 5}, {NodeType::Stone, 2.0 + jit, 10, 4}, {NodeType::Tree, 2.9 + jit, 11, 42}, {NodeType::Tree, -1.9 + jit, 11.5, 42}, {NodeType::Tree, .1 + jit, 13.5, 26},
    {NodeType::Deer, -2.6 + jit, 10, 5}, {NodeType::Gold, .45 + jit, 19, 6}, {NodeType::Stone, -.5 + jit, 20, 4}, {NodeType::Deer, 1.6 + jit, 17, 4}, {NodeType::Berries, -1.4 + jit, 17, 6}, {NodeType::Tree, 1.4 + jit, 15, 30}};
  for (auto& it : items) for (int p = 0; p < n; p++) { double to = std::atan2(H / 2.0 - st[p].second, W / 2.0 - st[p].first) + it.ang;
    ok &= cluster(it.t, std::clamp(st[p].first + std::cos(to) * it.dist, 4.0, W - 5.0), std::clamp(st[p].second + std::sin(to) * it.dist, 4.0, H - 5.0), it.count, 5.2); }
  if (!ok) { err = "Startvorräte passen nicht"; return false; }
  if (c.map == 7) { for (int k = 0; k < 3; k++) { double a = base + k * 2.094; cluster(NodeType::Gold, W / 2.0 + std::cos(a) * isle * .55, H / 2.0 + std::sin(a) * isle * .55, 5 + n, 14); } cluster(NodeType::Stone, W / 2.0, H / 2.0, 8 + n, 14); }
  if (c.map == 9) for (int k = 0; k < 2; k++) cluster(k ? NodeType::Stone : NodeType::Gold, W / 2.0 + (k ? 3 : -3), H / 2.0, 6 + n, 14);
  if (c.map == 10) { cluster(NodeType::Gold, W / 2.0 - 3, H / 2.0 - 2, 8 + 2 * n, 14); cluster(NodeType::Berries, W / 2.0, H / 2.0 + 5, 8, 14); }
  if (c.map == 11) for (int e = 0; e < 2; e++) for (int k = 1; k < 3; k++) { double a = base + 6.28318530718 * ((e ? n / 2 : 0) + .5) / n; cluster(k == 1 ? NodeType::Gold : NodeType::Stone, W / 2.0 + std::cos(a) * R * .42 * k, H / 2.0 + std::sin(a) * R * .42 * k, 6 + n, 14); }
  // umkämpfte Mitte
  cluster(NodeType::Gold, W / 2.0, H / 2.0, 5 + n, 14); cluster(NodeType::Stone, W / 2.0 + 5, H / 2.0 + 4, 4 + n, 14);
  for (int p = 0; p < n; p++) { double a = base + 6.28318530718 * (p + .5) / n; cluster(NodeType::Gold, W / 2.0 + std::cos(a) * R * .95, H / 2.0 + std::sin(a) * R * .95, 5, 16); cluster(NodeType::Deer, W / 2.0 + std::cos(a) * R * .6, H / 2.0 + std::sin(a) * R * .6, 4, 14); }
  // Wälder
  for (int y = 2; y < H - 2; y++) for (int x = 2; x < W - 2; x++) { double ds = dStart(x + .5, y + .5); if (ds < 14 || !freeTile(x, y) || !firm(x, y)) continue; if (c.map == 9) if (double q = std::hypot(x + .5 - W / 2.0, y + .5 - H / 2.0); q < W * .235 && q > W * .055 - 1) continue; double f = fo.fbm(x / 10.0, y / 10.0); double edge = std::min({x, y, W - x, H - y}) < 5 ? .06 : 0;
    if (f + edge > S.forest && fo.h(x + 900, y) < .93) put(NodeType::Tree, x, y); else if (fo.h(x - 700, y + 300) < .008) put(NodeType::Tree, x, y); }
  // Wald darf keinen Startplatz abschneiden: Wege zur Mitte freischlagen
  for (int p = 0; p < n; p++) { players[p].start = {int(st[p].first) * ONE, int(st[p].second) * ONE}; }
  auto open = [&]() { std::vector<uint8_t> f(N, 0); std::vector<int> q{idx(int(st[0].first), int(st[0].second))}; f[q[0]] = 1; while (!q.empty()) { int k = q.back(); q.pop_back(); int x = k % W, y = k / W; const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
    for (int d = 0; d < 4; d++) { int a = x + dx[d], b = y + dy[d]; if (inMap(a, b) && !f[idx(a, b)] && !block[idx(a, b)]) { f[idx(a, b)] = 1; q.push_back(idx(a, b)); } } } return f; };
  // kürzester Weg über Bäume hinweg (Baum kostet 8), Bäume auf dem Weg entfernen – zwei Kacheln breit
  auto carve = [&](int a, int b, bool ore = false) { std::vector<int> dist(N, 1 << 29), from(N, -1); std::vector<std::pair<int, int>> hp{{0, a}}; dist[a] = 0; auto gt = std::greater<>();
    while (!hp.empty()) { auto [dd, k] = hp.front(); std::pop_heap(hp.begin(), hp.end(), gt); hp.pop_back(); if (dd > dist[k]) continue; if (k == b) break; int x = k % W, y = k / W; const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
      for (int d = 0; d < 4; d++) { int u = x + dx[d], v = y + dy[d]; if (u < 2 || v < 2 || u >= W - 2 || v >= H - 2) continue; int j = idx(u, v); if (block[j] == 1) continue; int nd = dd + (block[j] == 2 ? (nodes[nodeAt[j] - 1].type == NodeType::Tree ? 8 : 400) : 1); if (nd < dist[j]) { dist[j] = nd; from[j] = k; hp.push_back({nd, j}); std::push_heap(hp.begin(), hp.end(), gt); } } }
    for (int k = b; k >= 0; k = from[k]) for (int dy = 0; dy < 3; dy++) for (int dx = 0; dx < 3; dx++) { int u = k % W + dx - 1, v = k / W + dy - 1; if (inMap(u, v) && nodeAt[idx(u, v)] && (ore || nodes[nodeAt[idx(u, v)] - 1].type == NodeType::Tree)) { int j = idx(u, v); nodes[nodeAt[j] - 1].alive = false; nodeAt[j] = 0; block[j] = 0; } } };
  if (!deep) for (int p = 0; p < n; p++) carve(idx(int(st[p].first), int(st[p].second)), idx(int(st[(p + 1) % n].first), int(st[(p + 1) % n].second)));
  // Auf den Wasserkarten bleibt an jedem Ufer, das einem Reich zugewandt ist, ein Weg durch den Wald frei
  std::vector<int> quay; if (c.map == 6 || c.map >= 9) for (int p = 0; p < n; p++) { int a = -1, b = -1, q = -1; const int L = int(std::hypot(W / 2.0 - st[p].first, H / 2.0 - st[p].second)); for (int k = 0; k <= L + 1; k++) { const int x = int(st[p].first + (W / 2.0 - st[p].first) * k / std::max(1, L)), y = int(st[p].second + (H / 2.0 - st[p].second) * k / std::max(1, L)); const bool land = k <= L && inMap(x, y) && block[idx(x, y)] != 1; if (k <= L && inMap(x, y) && terrain[idx(x, y)] == WATER) q = -1; if (land) { b = idx(x, y); if (q < 0) q = b; if (a < 0) a = b; } else if (a >= 0) { if (a != b && k <= L) carve(a, b, a != idx(int(st[p].first), int(st[p].second))); a = -1; } } if (q >= 0) quay.push_back(q); }
  if (c.map > 6) for (size_t k = 1; k < quay.size(); k++) carve(quay[0], quay[k], true);   // quer über das Land in der Mitte, um die Vorkommen herum
  auto f = open(); if (!deep) for (int p = 0; p < n; p++) if (!f[idx(int(st[p].first), int(st[p].second))]) { err = "Startplätze nicht verbunden"; return false; }
  // entfernte Bäume endgültig streichen
  std::vector<Node> keep; std::fill(nodeAt.begin(), nodeAt.end(), 0); for (auto& d : nodes) if (d.alive) { keep.push_back(d); if (d.type != NodeType::Deer) nodeAt[idx(d.tx, d.ty)] = int(keep.size()); } nodes = keep;
  // Bodenarten zuletzt: Sie ändern nichts an Wegen und Vorkommen. Sumpf in den Niederungen, Geröll am Fuß der Berge, Heide und Schwarzerde in großen Flecken
  auto soilOk = [&](int i) { return terrain[size_t(i)] == GRASS || terrain[size_t(i)] == DIRT; };
  for (int y = 1; y < H - 1; y++) for (int x = 1; x < W - 1; x++) { const int i = idx(x, y); const double ds = dStart(x + .5, y + .5); if (!soilOk(i) || ds < 12) continue; const bool far = ds > 17; int rock = 0; for (int v = -2; v <= 2; v++) for (int u = -2; u <= 2; u++) if (inMap(x + u, y + v)) rock += terrain[size_t(idx(x + u, y + v))] == MOUNTAIN;
    const double a = mo.fbm(x / 8.0 + 300, y / 8.0), b = fo.fbm(x / 16.0 + 500, y / 16.0); if (ds > 25 && !nodeAt[size_t(i)] && height[size_t(i)] <= 88 && a > .47) terrain[size_t(i)] = MARSH; else if (far && rock > 2 && a > .42) terrain[size_t(i)] = SCREE; else if (terrain[size_t(i)] == GRASS && b > .635) terrain[size_t(i)] = HEATH; else if (terrain[size_t(i)] == GRASS && b < .36) terrain[size_t(i)] = LOAM; }
  // Durch Sumpf führt kein Fußweg: Wo er Land abschneidet, bleibt ein Knüppeldamm aus festem Boden, drei Kacheln breit
  for (int round = 0; round < 80; round++) { std::vector<int> lab(N, 0), size(1, 0), big(1, 0), st0; auto dry = [&](int i) { return !block[size_t(i)] && terrain[size_t(i)] != MARSH; }; static const int DX4[4] = {1, -1, 0, 0}, DY4[4] = {0, 0, 1, -1};
    for (int i = 0; i < int(N); i++) if (dry(i) && !lab[size_t(i)]) { const int k = int(size.size()); size.push_back(0); lab[size_t(i)] = k; st0.assign(1, i); while (!st0.empty()) { const int q = st0.back(); st0.pop_back(); size[size_t(k)]++; for (int d = 0; d < 4; d++) { const int a = q % W + DX4[d], b = q / W + DY4[d]; if (inMap(a, b) && dry(idx(a, b)) && !lab[size_t(idx(a, b))]) { lab[size_t(idx(a, b))] = k; st0.push_back(idx(a, b)); } } } }
    bool cut = false; std::vector<uint8_t> done(size.size(), 0); for (int i = 0; i < int(N) && !cut; i++) { const int k = lab[size_t(i)]; if (!k || done[size_t(k)]) continue; done[size_t(k)] = 1; std::vector<int> from(N, -2), q; for (int j = 0; j < int(N); j++) if (lab[size_t(j)] == k) { from[size_t(j)] = -1; q.push_back(j); }
      for (size_t h = 0; h < q.size() && !cut; h++) for (int d = 0; d < 4 && !cut; d++) { const int a = q[h] % W + DX4[d], b = q[h] / W + DY4[d]; if (!inMap(a, b) || from[size_t(idx(a, b))] != -2 || block[size_t(idx(a, b))]) continue; from[size_t(idx(a, b))] = q[h]; q.push_back(idx(a, b));
        if (lab[size_t(idx(a, b))] && lab[size_t(idx(a, b))] != k) { cut = true; for (int j = idx(a, b); j >= 0; j = from[size_t(j)]) for (int v = -1; v <= 1; v++) for (int u = -1; u <= 1; u++) if (inMap(j % W + u, j / W + v)) { auto& t = terrain[size_t(idx(j % W + u, j / W + v))]; if (t == MARSH) t = DIRT; } } } }
    if (!cut) break; }
  for (int p = 0; p < n; p++) {   // jedes Reich findet guten Ackerboden in der Nähe, gleich groß für alle
    int best = -1, bx = 0, by = 0; const int sx = int(st[p].first), sy = int(st[p].second); for (int y = sy - 13; y <= sy + 13; y++) for (int x = sx - 13; x <= sx + 13; x++) { const double d = std::hypot(x - sx, y - sy); if (d < 8 || d > 13) continue; int k = 0; for (int v = -3; v <= 3; v++) for (int u = -3; u <= 3; u++) if (u * u + v * v < 12 && inMap(x + u, y + v)) { const size_t q = size_t(idx(x + u, y + v)); k += !block[q] && !nodeAt[q] && (terrain[q] == GRASS || terrain[q] == LOAM || terrain[q] == HEATH); } if (k > best) { best = k; bx = x; by = y; } }
    for (int v = -3; v <= 3; v++) for (int u = -3; u <= 3; u++) if (u * u + v * v < 12 && inMap(bx + u, by + v)) { auto& q = terrain[size_t(idx(bx + u, by + v))]; if (q == GRASS || q == DIRT || q == HEATH) q = LOAM; } }
  return true;
}
}
