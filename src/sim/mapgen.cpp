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
  struct Style { double water, mountain, dirt, forest, relief; }; static const Style styles[NMAPS] = {{.345, .665, .66, .585, 1}, {.44, .72, .68, .60, 1}, {.29, .585, .62, .60, 1.45}, {.32, .69, .70, .50, 1}, {.27, .72, .55, .67, 1.1}, {.25, .74, .68, .59, 1}, {.22, .76, .68, .59, 1}, {.24, .74, .66, .59, 1}};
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
  const bool deep = c.map == 6; if ((c.map == 5 || deep) && n > 1) { double ph = rng.unit() * 6.283, ford = R * .62; std::vector<std::pair<double, double>> arm(N, {99, 0}); auto dir = [&](int p) { return base + 6.28318530718 * (p + .5) / n; };
    for (int p = 0; p < n; p++) { double a = dir(p), ca = std::cos(a), sa = std::sin(a); for (double t = deep ? 0 : 8; t < W; t += .4) { double off = 3.2 * std::sin(t * .16 + ph) * std::clamp((t - 8) / 8, 0.0, 1.0), x = W / 2.0 + ca * t - sa * off, y = H / 2.0 + sa * t + ca * off; for (int v = int(y) - 5; v <= int(y) + 5; v++) for (int u = int(x) - 5; u <= int(x) + 5; u++) if (inMap(u, v)) { double d = std::hypot(u + .5 - x, v + .5 - y); auto& q = arm[size_t(idx(u, v))]; if (d < q.first) q = {d, t}; } } }
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = size_t(idx(x, y)); auto [d, t] = arm[i]; if (dStart(x + .5, y + .5) < 13) continue; if (d < 2.1) terrain[i] = !deep && t > ford && t < ford + 6 ? FORD : WATER; else if (d < 3.4 && terrain[i] != WATER) terrain[i] = SAND; if (d < 4.5) height[i] = uint8_t(std::clamp(int(height[i]), 92, 100)); if (d < 7 && t > ford - 2 && t < ford + 8 && d >= 2.1 && (terrain[i] == WATER || terrain[i] == MOUNTAIN)) terrain[i] = DIRT; } }
  // Schatzinsel: ein Wassergraben um die Mitte, das reichste Vorkommen liegt innen
  const double isle = W * (n > 3 ? .13 : .115); if (c.map == 7) for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { double d = std::hypot(x + .5 - W / 2.0, y + .5 - H / 2.0) + (el.fbm(x / 15.0, y / 15.0) - .5) * isle * .95 + (el.fbm(x / 5.0 + 40, y / 5.0) - .5) * 1.6; size_t i = size_t(idx(x, y)); if (d < isle) { if (terrain[i] == WATER || terrain[i] == MOUNTAIN) terrain[i] = GRASS; height[i] = uint8_t(std::clamp(int(height[i]), 98, 118)); } else if (d < isle + 4.2) { terrain[i] = WATER; height[i] = 92; } else if (d < isle + 7) { terrain[i] = d < isle + 5.4 ? SAND : terrain[i] == WATER || terrain[i] == MOUNTAIN ? DIRT : terrain[i]; height[i] = uint8_t(std::clamp(int(height[i]), 94, 108)); } }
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
  auto reach = flood(int(st[0].first), int(st[0].second)); auto also = [&](int x, int y) { auto g = flood(x, y); for (size_t i = 0; i < N; i++) reach[i] |= g[i]; }; if (deep) for (int i = 1; i < n; i++) also(int(st[size_t(i)].first), int(st[size_t(i)].second)); if (c.map == 7) also(W / 2, H / 2);
  for (size_t i = 0; i < N; i++) if (solid(int(i))) block[i] = 1;

  auto freeTile = [&](int x, int y) { return x > 1 && y > 1 && x < W - 2 && y < H - 2 && !block[idx(x, y)] && terrain[idx(x, y)] != FORD && !nodeAt[idx(x, y)] && reach[idx(x, y)]; };
  auto put = [&](NodeType t, int x, int y) { Node d; d.type = t; d.alive = true; d.tx = int16_t(x); d.ty = int16_t(y); d.pos = d.dest = {x * ONE + ONE / 2, y * ONE + ONE / 2};
    static const int amt[] = {100, 520, 380, 170, 160}; d.amount = d.maxAmount = amt[int(t)] * 1000; d.variant = uint8_t(rng.range(0, 255)); d.hp = 9; int i = idx(x, y);
    if (t == NodeType::Deer) { d.walking = true; double a = rng.unit() * 6.283; d.dir = {int(std::cos(a) * ONE), int(std::sin(a) * ONE)}; d.timer = rng.range(20, 200); } else { nodeAt[i] = int(nodes.size()) + 1; block[i] = 2; }
    nodes.push_back(d); };
  auto cluster = [&](NodeType t, double cx, double cy, int count, double clear) {   // zusammenhängender Haufen, nächster freier Platz zuerst
    std::vector<std::pair<double, int>> c2; for (int y = int(cy) - 12; y <= cy + 12; y++) for (int x = int(cx) - 12; x <= cx + 12; x++) if (inMap(x, y) && freeTile(x, y) && dStart(x + .5, y + .5) > clear) c2.push_back({std::hypot(x + .5 - cx, y + .5 - cy) + fo.h(x, y) * .7, idx(x, y)});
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
  // umkämpfte Mitte
  cluster(NodeType::Gold, W / 2.0, H / 2.0, 5 + n, 14); cluster(NodeType::Stone, W / 2.0 + 5, H / 2.0 + 4, 4 + n, 14);
  for (int p = 0; p < n; p++) { double a = base + 6.28318530718 * (p + .5) / n; cluster(NodeType::Gold, W / 2.0 + std::cos(a) * R * .95, H / 2.0 + std::sin(a) * R * .95, 5, 16); cluster(NodeType::Deer, W / 2.0 + std::cos(a) * R * .6, H / 2.0 + std::sin(a) * R * .6, 4, 14); }
  // Wälder
  for (int y = 2; y < H - 2; y++) for (int x = 2; x < W - 2; x++) { double ds = dStart(x + .5, y + .5); if (ds < 14 || !freeTile(x, y)) continue; double f = fo.fbm(x / 10.0, y / 10.0); double edge = std::min({x, y, W - x, H - y}) < 5 ? .06 : 0;
    if (f + edge > S.forest && fo.h(x + 900, y) < .93) put(NodeType::Tree, x, y); else if (fo.h(x - 700, y + 300) < .008) put(NodeType::Tree, x, y); }
  // Wald darf keinen Startplatz abschneiden: Wege zur Mitte freischlagen
  for (int p = 0; p < n; p++) { players[p].start = {int(st[p].first) * ONE, int(st[p].second) * ONE}; }
  auto open = [&]() { std::vector<uint8_t> f(N, 0); std::vector<int> q{idx(int(st[0].first), int(st[0].second))}; f[q[0]] = 1; while (!q.empty()) { int k = q.back(); q.pop_back(); int x = k % W, y = k / W; const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
    for (int d = 0; d < 4; d++) { int a = x + dx[d], b = y + dy[d]; if (inMap(a, b) && !f[idx(a, b)] && !block[idx(a, b)]) { f[idx(a, b)] = 1; q.push_back(idx(a, b)); } } } return f; };
  // kürzester Weg über Bäume hinweg (Baum kostet 8), Bäume auf dem Weg entfernen – zwei Kacheln breit
  auto carve = [&](int a, int b) { std::vector<int> dist(N, 1 << 29), from(N, -1); std::vector<std::pair<int, int>> hp{{0, a}}; dist[a] = 0; auto gt = std::greater<>();
    while (!hp.empty()) { auto [dd, k] = hp.front(); std::pop_heap(hp.begin(), hp.end(), gt); hp.pop_back(); if (dd > dist[k]) continue; if (k == b) break; int x = k % W, y = k / W; const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
      for (int d = 0; d < 4; d++) { int u = x + dx[d], v = y + dy[d]; if (u < 2 || v < 2 || u >= W - 2 || v >= H - 2) continue; int j = idx(u, v); if (block[j] == 1) continue; int nd = dd + (block[j] == 2 ? (nodes[nodeAt[j] - 1].type == NodeType::Tree ? 8 : 60) : 1); if (nd < dist[j]) { dist[j] = nd; from[j] = k; hp.push_back({nd, j}); std::push_heap(hp.begin(), hp.end(), gt); } } }
    for (int k = b; k >= 0; k = from[k]) for (int dy = 0; dy < 3; dy++) for (int dx = 0; dx < 3; dx++) { int u = k % W + dx - 1, v = k / W + dy - 1; if (inMap(u, v) && nodeAt[idx(u, v)] && nodes[nodeAt[idx(u, v)] - 1].type == NodeType::Tree) { int j = idx(u, v); nodes[nodeAt[j] - 1].alive = false; nodeAt[j] = 0; block[j] = 0; } } };
  if (!deep) for (int p = 0; p < n; p++) carve(idx(int(st[p].first), int(st[p].second)), idx(int(st[(p + 1) % n].first), int(st[(p + 1) % n].second)));
  auto f = open(); if (!deep) for (int p = 0; p < n; p++) if (!f[idx(int(st[p].first), int(st[p].second))]) { err = "Startplätze nicht verbunden"; return false; }
  // entfernte Bäume endgültig streichen
  std::vector<Node> keep; std::fill(nodeAt.begin(), nodeAt.end(), 0); for (auto& d : nodes) if (d.alive) { keep.push_back(d); if (d.type != NodeType::Deer) nodeAt[idx(d.tx, d.ty)] = int(keep.size()); } nodes = keep;
  return true;
}
}
