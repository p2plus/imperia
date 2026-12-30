// Geheimcodes. Sie laufen als normaler Befehl durch die Simulation (deterministisch, speicherbar) und gelten nur für den
// Spieler, der sie eingibt. Computergegner können sie nicht auslösen, und kein Code wirkt auf ein anderes Volk (auch nicht auf Verbündete).
namespace sim {
const std::vector<CheatInfo> CHEATS = {
  {"speisekammer", "Speisekammer", "1000 Nahrung", 0}, {"holzweg", "Holzweg", "1000 Holz", 0}, {"goldrausch", "Goldrausch", "1000 Gold", 0}, {"steinreich", "Steinreich", "1000 Stein", 0},
  {"fuellhorn", "Füllhorn", "10 000 von allem", 0}, {"zeitsprung", "Zeitsprung", "Sofort ins nächste Zeitalter", 0}, {"universalgenie", "Universalgenie", "Alle Technologien deines Volkes", 0}, {"wunderheilung", "Wunderheilung", "Heilt alle Einheiten und Gebäude", 0},
  {"donnerwagen", "Donnerwagen", "Ein Schnellfeuer-Katapult am Dorfzentrum", 0}, {"veni vidi vici", "Veni, vidi, vici", "Sofortiger Sieg", 0},
  {"blitzbau", "Blitzbau", "Bauen, Ausbilden und Forschen ohne Wartezeit", CH_FAST}, {"fleissig", "Fleißig", "Dorfbewohner sammeln fünfmal so schnell", CH_GATHER}, {"unsterblich", "Unsterblich", "Dein Volk nimmt keinen Schaden", CH_GOD},
  {"hammerschlag", "Hammerschlag", "Jeder deiner Treffer ist tödlich", CH_KILL}, {"volksfest", "Volksfest", "Volle Bevölkerung ohne Häuser", CH_POP}, {"adlerauge", "Adlerauge", "Deckt die ganze Karte auf", CH_MAP}};
int findCheat(const std::string& in) {
  auto norm = [](const std::string& s) { std::string r; for (size_t i = 0; i < s.size(); i++) { auto a = static_cast<unsigned char>(s[i]), b = i + 1 < s.size() ? static_cast<unsigned char>(s[i + 1]) : static_cast<unsigned char>(0);
      if (a == 0xC3 && b) { r += b == 0xBC || b == 0x9C ? "ue" : b == 0xA4 || b == 0x84 ? "ae" : b == 0xB6 || b == 0x96 ? "oe" : b == 0x9F ? "ss" : ""; i++; } else if (a >= 'A' && a <= 'Z') r += char(a + 32); else if ((a >= 'a' && a <= 'z') || (a >= '0' && a <= '9')) r += char(a); } return r; };
  std::string k = norm(in); if (!k.empty()) for (size_t i = 0; i < CHEATS.size(); i++) if (norm(CHEATS[i].code) == k) return int(i); return -1;
}
void World::applyCheat(int p, int k) {
  auto& P = players[p]; if (P.ai || k < 0 || size_t(k) >= CHEATS.size()) return; const CheatInfo& C = CHEATS[size_t(k)]; const std::string code = C.code; bool on = true;
  auto give = [&](int r, int n) { P.res[r] = std::min(P.res[r] + n * 1000, 1000000000); };
  if (C.bit) { P.cheats ^= C.bit; on = P.cheats & C.bit; if (C.bit == CH_GATHER) recomputeStats(p); if (C.bit == CH_MAP) updateFog(); }
  else if (k < NRES) give(k == 0 ? FOOD : k == 1 ? WOOD : k == 2 ? GOLD : STONE, 1000);
  else if (code == "fuellhorn") for (int r = 0; r < NRES; r++) give(r, 10000);
  else if (code == "zeitsprung") { int t = -1; for (size_t i = 0; i < defs->techs.size(); i++) if (auto& T = defs->techs[i]; T.ageUp == P.age + 1 && (T.faction < 0 || T.faction == P.faction)) t = int(i); if (t < 0) { refuse(p, "Dein Volk ist schon im letzten Zeitalter"); return; } dropQueued(p, t); finishTech(p, t); }
  else if (code == "universalgenie") { for (size_t i = 0; i < defs->techs.size(); i++) if (auto& T = defs->techs[i]; !T.ageUp && (T.faction < 0 || T.faction == P.faction)) { dropQueued(p, int(i)); P.techs[i] = 1; } recomputeStats(p); }
  else if (code == "wunderheilung") { for (auto& e : ents) if (e.alive && e.owner == p && e.done) e.hp = maxHp(e); }
  else if (code == "donnerwagen") { int d = defs->find("thunderwagon"); if (d < 0 || (ents.size() >= MAX_ENTS && freeSlots.empty())) { refuse(p, "Kein Platz für den Donnerwagen"); return; } V2 at = P.start; for (auto& e : ents) if (e.alive && e.owner == p && e.def == defs->towncenter) { at = {e.pos.x, e.pos.y + (e.h / 2 + 1) * ONE}; break; } at = {std::clamp(at.x, 0, W * ONE - 1), std::clamp(at.y, 0, H * ONE - 1)}; at = freeSpotNear(at, p, 12); if (!passable(at.x / ONE, at.y / ONE, p)) { refuse(p, "Kein Platz für den Donnerwagen"); return; } spawnUnit(p, d, at); }
  else { for (int o = 0; o < nPlayers; o++) { auto& O = players[o]; if (O.defeated || !hostile(p, o)) continue; O.defeated = true; O.defeatedAt = tick; for (auto& e : ents) if (e.alive && e.owner == o) kill(e, p); events.push_back({EvType::Defeated, int8_t(o), O.start, 0, -1, 0, {}}); }
    if (mission >= 0) std::fill(goalDone.begin(), goalDone.end(), uint8_t(1)); if (!over) { over = true; winner = P.team; events.push_back({EvType::Victory, int8_t(winner), {}, 0, -1, winner, {}}); } }
  P.cheated = true; events.push_back({EvType::Cheat, int8_t(p), P.start, 0, int16_t(k), on, {}});
}
// laufende Forschung entfernen und bezahlte Kosten erstatten, damit nichts doppelt erforscht wird
void World::dropQueued(int p, int t) {
  for (auto& e : ents) if (e.alive && e.building && e.owner == p) std::erase_if(e.queue, [&](const QItem& q) { if (!q.tech || q.def != t) return false; pay(p, defs->techs[size_t(t)].cost, 1000); return true; }); players[p].techQueued[size_t(t)] = 0;
}
}
