#pragma once
// IMPERIA – Simulation. Deterministisch, ohne Grafik. Eingaben ausschließlich über World::issue(Command).
#include <map>
#include "defs.h"
#include <array>
#include <functional>
#include <memory>

namespace sim {
using Id = uint32_t;                 // 0 = nichts. Rohstoffvorkommen haben das oberste Bit gesetzt.
constexpr Id NODE = 0x80000000u;
inline bool isNode(Id i) { return i & NODE; }

struct Rng { uint64_t s = 1;
  uint32_t next() { s += 0x9E3779B97F4A7C15ull; uint64_t z = s; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return uint32_t((z ^ (z >> 31)) >> 32); }
  int range(int a, int b) { return a + int(next() % uint32_t(b - a + 1)); }        // einschließlich
  double unit() { return next() / 4294967296.0; } };

enum Terrain : uint8_t { GRASS, SAND, WATER, MOUNTAIN, DIRT, FORD, MARSH, HEATH, LOAM, SCREE, NTERRAIN };   // FORD: flaches Wasser, begehbar, bremst. MARSH: Sumpf, bremst, kein Baugrund. HEATH: karge Heide. LOAM: Schwarzerde. SCREE: Geröll, bremst Reiter und Wagen
enum class NodeType : uint8_t { Tree, Gold, Stone, Berries, Deer, COUNT };

struct Node {
  NodeType type = NodeType::Tree; uint8_t variant = 0; bool alive = false; bool walking = false;   // Deer: walking = lebt noch
  int16_t tx = 0, ty = 0; V2 pos, dest, dir{0, ONE}; int amount = 0, maxAmount = 0, hp = 0; int timer = 0; int gatherers = 0;
};

enum class Ord : uint8_t { None, Move, AttackMove, Attack, Gather, Build, Deposit, Shelter, Explore, Patrol, Settle };
struct Order { Ord type = Ord::None; Id target = 0; V2 pos; int16_t def = -1; };

enum class Act : uint8_t { Idle, Walk, Attack, Chop, Mine, Farm, Pick, Hammer, Hunt };              // nur Darstellung

struct QItem { bool tech = false; int16_t def = 0; int progress = 0; int total = 1; };

struct Ent {
  Id id = 0; bool alive = false, building = false; int16_t def = -1; int8_t owner = -1;
  V2 pos; V2 dir{0, ONE}; int hp = 0;            // hp in 1/100
  int cooldown = 0; Id target = 0; Id skip = 0; Id attacker = 0;   // skip = zuletzt unerreichbares Ziel
  int attackedAt = -100000;
  uint8_t seenBy = 0;
  // --- Einheit ---
  std::vector<Order> orders; std::vector<V2> path; int pathIdx = 0;
  bool wantPath = false, pathPartial = false, hold = false; int noPathUntil = 0;
  Id pathTarget = 0; V2 pathGoal; int pathRange = 0;
  V2 anchor; V2 lastPos; int stuck = 0; int swingAt = -1000;
  uint8_t carryType = 0; int carry = 0; uint8_t gatherKind = 0; bool returning = false; V2 workPos; uint8_t workNode = 0;
  Act act = Act::Idle;
  // --- Gebäude ---
  int16_t tx = 0, ty = 0; uint8_t w = 1, h = 1; bool done = true, started = true; int progress = 0;    // progress in Promille-Schritten (time*1000)
  int builders = 0, buildersNow = 0;
  std::vector<QItem> queue; Order rally; int food = 0; Id farmer = 0; int gateOpen = 0; uint8_t served = 0;   // served: Bit 0 benötigtes Gebäude in der Nähe, Bit 1 Ertragsgebäude in der Nähe
  Id inside = 0; int guests = 0;   // Einheit: Gebäude, in dem sie Schutz sucht; Gebäude: Zahl der Schutzsuchenden
  int chase = 0;  // so lange läuft die Einheit schon einem Fliehenden nach, ohne ihn zu erreichen
  int16_t squad = 0; V2 slot;   // marschiert im Verband (Nummer + 1); Platz darin: x nach rechts, y nach vorn
  int pace = 0;   // Marschtempo in Formation, 0 = eigenes
  int sink = 0;   // Sekunden, die sie schon im Sumpf festsitzt
  int burn = 0; int8_t burnBy = -1;              // brennt noch so viele Schritte
  int panicUntil = 0, readyAt = 0; int16_t aura = 0;   // Panik bis; Heilruf wieder bereit ab; Held, der ausstrahlt (Definition + 1)
  uint8_t spotted = 0;  // Bit je Spieler: hat den Getarnten entdeckt
  int16_t kills = 0;    // besiegte Einheiten, siehe World::veteran
  int16_t stance = 0;   // Volksformation: Technologie + 1, 0 = keine
  int8_t zeal = 0;              // Haltung: 0 verteidigen (kehrt zurück), 1 Angriff bei Sichtweite, 2 nicht von selbst angreifen
  int16_t cargo = 0;            // Wagen: geladenes Gebäude + 1; Gebäude: richtet sich selbst auf, Wert = Zustand in Promille
  int fresh = 0;                // frische Pferde bis zu diesem Schritt
  int litUntil = 0;             // Leuchtfeuer brennt bis zu diesem Schritt
  int mount = 0, engines = 0;   // Turm: belegtes Gewicht auf der Plattform und Zahl der Geschütze darauf
  Id lair = 0;          // Einheit: Tor, dessen Hinterhalt sie bildet; Tor: gerade im Einsatz
 
  int cx() const { return pos.x / ONE; } int cy() const { return pos.y / ONE; }
};

struct Proj { ProjKind kind = ProjKind::Arrow; V2 from, pos, to; Id target = 0, src = 0; int8_t owner = 0; int16_t def = 0; int attack = 0, pct = 100; int t = 0, total = 1; bool fire = false; };

// Verband auf dem Marsch: ein gedachter Punkt zieht den Weg entlang, jeder hält seinen Platz dazu
struct Squad { bool on = false; int8_t owner = 0; Ord type = Ord::Move; V2 pos, goal, face{0, ONE}; std::vector<V2> path; int at = 0, speed = 0, wait = 0, rest = 0; bool halt = false; int count = 0; };

struct Ghost { int16_t def; int8_t owner; int16_t tx, ty; uint8_t w, h; };   // im Nebel gemerktes, inzwischen zerstörtes Gebäude

struct PlayerStats { int gathered[NRES] = {0, 0, 0, 0}; int killed = 0, lost = 0, razed = 0, trained = 0, built = 0; int ageTick[4] = {0, 0, 0, 0}; int maxPop = 0; };

// Geheimcodes: Schalter je Spieler, siehe cheats.inl
enum CheatBit : uint32_t { CH_FAST = 1, CH_GATHER = 2, CH_GOD = 4, CH_KILL = 8, CH_POP = 16, CH_MAP = 32, CH_ALL = 63 };
struct CheatInfo { const char *code, *name, *desc; uint32_t bit; }; extern const std::vector<CheatInfo> CHEATS; int findCheat(const std::string& text);
struct Player {
  bool active = false, ai = false, defeated = false; int faction = 0, team = 0, difficulty = 1; std::string name;
  int res[NRES] = {0, 0, 0, 0};       // in Tausendstel
  int age = 1, pop = 0, popCap = 0, gatherBonus = 1000, plunder = 0, favor = 0, blessing = -1, blessedUntil = 0, heroAt = 0 /* nach dem Tod eines Helden: ab wann der nächste antreten darf */; std::vector<uint8_t> techs, techQueued;
  std::vector<Stats> stats; V2 start; PlayerStats st; int defeatedAt = 0;
  std::vector<uint8_t> explored; std::vector<uint8_t> visible; std::vector<Ghost> ghosts;
  std::string brain;                 // Gedächtnis der KI (JSON)
  int homeless = 0;                  // Schritte ohne Gebäude
  int peace = 0;                     // KI greift vorher nicht an (Sekunden)
  uint32_t cheats = 0; bool cheated = false;
  bool cheat(uint32_t b) const { return !ai && (cheats & b); }
  int have(int r) const { return res[r] / 1000; }
};

enum class CmdType : uint8_t { Move, AttackMove, Attack, Gather, Build, Place, Deposit, Stop, Hold, Train, Cancel, Research, Rally, Delete, Resign, Trade, Cheat, Arm, Disarm, Shelter, Release, Explore, Ability, Patrol, Stance, Pack, Settle };   // Move/AttackMove: def = Formation (-1 frei, 0 Block, 1 Linie, 2 Kolonne, 3 Keil, 4 locker, 5 Volksformation), Arm/Disarm: Dorfbewohner <-> Miliz
     // Trade: def = Rohstoff (+4 = kaufen), immer 100 Stück gegen Gold
struct Command { CmdType type = CmdType::Stop; int8_t player = 0; bool queue = false, rotated = false; std::vector<Id> units; Id target = 0; V2 pos; int16_t def = -1; };

enum class EvType : uint8_t { Hit, Shoot, Death, BuildingDestroyed, Placed, Completed, Trained, Researched, AgeUp, UnderAttack, Work, Deposit, Impact, Defeated, Victory, Refused, NodeGone, PopLimit, Regrow, Weather, Message, GoalDone, Cheat, Bolt, Panic, Heal, Found, Promoted, Ambush, Alarm, Blessed, Season };
struct Event { EvType type; int8_t player = -1; V2 pos; Id id = 0; int16_t def = -1; int a = 0; std::string text; };

constexpr int NLEVELS = 5;            // sehr leicht, leicht, mittel, schwer, legendär
struct PlayerCfg { std::string faction = "roman"; bool ai = false; int team = -1; int difficulty = 2; std::string name; int peace = 0; };
struct Config { uint64_t seed = 1; int size = 96; int climate = 0; bool weather = true; int mission = -1;   // Klima: 0 gemäßigt, 1 nordisch, 2 südlich
  std::vector<PlayerCfg> players; int popLimit = 120; bool reveal = false; int map = 0; int season = 1; };   // map: 0 Mischland, 1 Seenland, 2 Hochland, 3 Waldland, 4 Steppe, 5 Flussland, 6 Stromland (ohne Furt), 7 Schatzinsel, 8 Seenplatte, 9 Großer See, 10 Inselreich, 11 Zwillingsstrom
constexpr int NMAPS = 12;

struct SimTest;   // Zugriff der Komponententests
struct Brain { virtual ~Brain() = default; virtual void think(struct World& w, int player) = 0; };

struct World {
  const Defs* defs = nullptr; Brain* brain = nullptr;
  Rng rng; int tick = 0; int W = 0, H = 0; int popLimit = 120; bool reveal = false; uint64_t seed = 0;
  bool over = false; int winner = -1;          // winner = Team
  int season = 0, seasonUntil = 0;   // laufende Jahreszeit (Nummer in defs->seasons) und wann sie endet
  int climate = 0, weather = 0, weatherUntil = 0; bool weatherOn = true; V2 windDir{ONE, 0}; int wind = 100, boltAt = 0; struct Vein { uint8_t type; int at; }; std::vector<Vein> veins;   // Windrichtung (wohin), Stärke in Promille; veins: neue Vorkommen, die noch entdeckt werden wollen
  int mission = -1; std::vector<uint8_t> goalDone, fired; int price[NRES] = {1000, 1000, 1000, 1300};   // Marktpreise: Gold je 100 Stück, in Zehnteln
  std::vector<uint8_t> terrain, height;        // height: Hügel bremsen bergauf und geben Kampfvorteil
  std::vector<uint8_t> block;                  // 0 frei, 1 Gelände, 2 Vorkommen, 3 Gebäude, 4 Tor
  std::vector<Id> occ;                         // Gebäude auf der Kachel (auch begehbare und Baustellen)
  std::vector<int> nodeAt;                     // Index+1
  std::vector<Node> nodes; std::vector<Ent> ents; std::vector<uint32_t> freeSlots;
  std::vector<Proj> projs; std::array<Player, MAXP> players; int nPlayers = 0;
  std::vector<Command> pending; std::vector<uint32_t> pathQueue; uint32_t mapVersion = 1;
  std::map<int, int>* tally = nullptr;   // nur Messung: Volk des Opfers << 20 | (Def des Täters + 1) << 10 | Def des Opfers -> Zahl
  int statStuck = 0, statPaths = 0; int maxIdleMove = 0;   // Messwerte
  // nicht Teil des Zustands:
  std::vector<Event> events; std::vector<Command>* recorder = nullptr;

  // --- Ablauf ---
  std::string init(const Defs& d, const Config& c);
  void issue(const Command& c) { pending.push_back(c); }
  void step();
  uint64_t hash() const;
  std::vector<uint8_t> save() const; std::string load(const Defs& d, const std::vector<uint8_t>& data);

  // --- Abfragen ---
  int idx(int x, int y) const { return y * W + x; }
  bool inMap(int x, int y) const { return x >= 0 && y >= 0 && x < W && y < H; }
  Ent* get(Id id) { if (!id || isNode(id)) return nullptr; uint32_t s = id & 0xFFFF; return s < ents.size() && ents[s].alive && ents[s].id == id ? &ents[s] : nullptr; }
  const Ent* get(Id id) const { return const_cast<World*>(this)->get(id); }
  Node* node(Id id) { if (!isNode(id)) return nullptr; uint32_t s = id & ~NODE; return s < nodes.size() && nodes[s].alive ? &nodes[s] : nullptr; }
  const Node* node(Id id) const { return const_cast<World*>(this)->node(id); }
  const Def& def(const Ent& e) const { return defs->defs[e.def]; }
  const Stats& stats(const Ent& e) const { return players[e.owner].stats[e.def]; }
  int maxHp(const Ent& e) const { return stats(e).hp * 100; }
  bool hostile(int a, int b) const { return a >= 0 && b >= 0 && players[a].team != players[b].team; }
  bool visible(int p, int x, int y) const { return inMap(x, y) && (reveal || players[p].visible[idx(x, y)]); }
  bool sees(int p, const Ent& e) const { return visible(p, e.cx(), e.cy()) && !cloaked(p, e); }   // Einheiten: im Blick und nicht getarnt
  bool cloaked(int p, const Ent& e) const { return defs->defs[e.def].stealth && players[p].team != players[e.owner].team && !(e.spotted >> p & 1) && tick - e.swingAt > 4 * TPS && tick - e.attackedAt > 4 * TPS; }
  bool mayBuild(const Ent& e, int def) const { return stats(e).build > 0 && (stats(e).carry > 0 || (defs->defs[e.def].builds & defs->defs[def].tags)); }
  void tickCloak();
  int soil(int tx, int ty, int w, int h) const;   // Güte des Ackerbodens in Tausendsteln
  void craft(Ent& b);                            // Werkstatt: erzeugt Rohstoffe oder pflanzt Bäume
  int craftYield(const Ent& b, const char** why = nullptr) const;   // Ertrag des nächsten Arbeitsgangs, 0 = ruht
  bool visibleEnt(int p, const Ent& e) const;     // Gebäude: irgendeine Kachel
  bool explored(int p, int x, int y) const { return inMap(x, y) && (reveal || players[p].explored[idx(x, y)]); }
  void guardGate(Ent& e);                         // Tor verriegeln, solange der Feind davorsteht
  const Blessing* blessed(int p) const { auto& P = players[size_t(p)]; auto& B = defs->factions[size_t(P.faction)].blessings; return tick < P.blessedUntil && P.blessing >= 0 && size_t(P.blessing) < B.size() ? &B[size_t(P.blessing)] : nullptr; }   // Segen, der gerade wirkt
  void bless(Ent& temple, int nr);
  bool thicket(int x, int y) const { int k = 0; for (int v = y - 1; v <= y + 1; v++) for (int u = x - 1; u <= x + 1; u++) if (inMap(u, v)) if (int n = nodeAt[size_t(idx(u, v))]; n && nodes[size_t(n - 1)].type == NodeType::Tree) k++; return k >= 2; }   // zwischen Bäumen
  bool passable(int x, int y, int player) const { if (!inMap(x, y)) return false; int i = idx(x, y); uint8_t b = block[i]; if (!b) return true; if (b != 4 || player < 0) return false; const Ent* g = get(occ[i]); return g && players[g->owner].team == players[player].team; }
  // Offener Sumpf ohne Brücke darüber: Fußvolk und Geschütze versinken, Reiter kommen nur im Galopp hindurch
  bool mire(int x, int y) const { return inMap(x, y) && terrain[size_t(idx(x, y))] == MARSH && !occ[size_t(idx(x, y))]; }
  bool rides(const Ent& e) const { return (defs->defs[size_t(e.def)].tags & defs->tagBit("cavalry")) != 0; }
  bool walkable(const Ent& e, int x, int y) const { return passable(x, y, e.owner) && (!mire(x, y) || rides(e) || mire(e.cx(), e.cy())); }   // wer schon drinsteckt, darf hinaus
  int distTo(const Ent& u, Id target) const;      // Abstand Einheit -> Rand des Ziels, 1/1024 Kachel; INT32_MAX wenn weg
  V2 targetPos(Id target) const;
  Cost costOf(int p, int def) const { return defs->costFor(players[p].faction, def); }   // Preis für dieses Volk
  int roomOf(const Ent& b) const { return defs->room(players[b.owner].faction, b.def); } uint32_t guardOf(const Ent& b) const { return defs->guard(players[b.owner].faction, b.def); }
  Id freePost(const Ent& from) const;       // nächster freier Mauerposten in der Nähe, 0 = keiner
  static int veteran(const Ent& e) { return e.kills >= 8 ? 2 : e.kills >= 3 ? 1 : 0; }   // Rang aus besiegten Gegnern: je Stufe +10 % Angriff, 8 % weniger Schaden, Stufe 2 heilt langsam
  bool available(int p, int def) const;           // Volk + Zeitalter
  bool techAvailable(int p, int tech, std::string* why = nullptr) const;
  bool canAfford(int p, const Cost& c, int* missing = nullptr) const;
  bool canPlace(int p, int def, int tx, int ty, bool rot, bool needExplored = true) const;
  bool supported(int p, int need, int tx, int ty, int w, int h, int range, bool done) const;   // steht ein Gebäude dieser Art nah genug?
  bool bridgeAnchored(int def, int tx, int ty, bool rot) const;   // Brückenteil schließt an Land oder an ein anderes Brückenteil an
  std::string lockReason(int p, int def) const;   // warum (noch) nicht verfügbar
  const Form* form(const Ent& e) const { return e.stance > 0 ? &defs->techs[size_t(e.stance - 1)].form : nullptr; }
  int formTech(int p, int slot = 1) const;                   // beste bekannte Volksformation (1 Schlachtordnung, 2 Angriffsbewegung) oder -1
  bool mayPack(const Ent& b) const;                          // Wandervolk: Lager jetzt abbaubar?
  void pack(Ent& b); void settle(Ent& e, V2 at);             // Gebäude wird Wagen und umgekehrt
  bool healCall(Ent& e);                                     // Heilruf des Helden, false = niemand verletzt
  static bool canHurt(const Def& src, const Def& v) { return !(v.immune >> src.dmg & 1); }
  struct WallPlan { std::vector<V2> walls; struct Gate { V2 pos; bool rot; }; std::vector<Gate> gates; };
  // Brückenstelle: gerade Querung vom eigenen Ufer aus. gain = gesparter Weg in Kacheln, 9999 = Ziel ist sonst nicht erreichbar
  // Brücke von Ufer zu Ufer: erstes Teil (kleinste Koordinate), Anzahl der Teile, Wasserbreite
  struct Crossing { V2 at; bool vert = false; int len = 0, gain = 0, parts = 0; V2 piece(int i) const { return {at.x + (vert ? 0 : i * 2), at.y + (vert ? i * 2 : 0)}; } };
  bool spanFrom(int p, int x, int y, int dir, Crossing& out) const;   // von der Landkachel (x, y) in Richtung 0 +x, 1 -x, 2 +y, 3 -y bis aufs feste Land gegenüber
  bool spanNear(int p, int x, int y, int dir, Crossing& out) const;   // kürzeste vollständige Brücke bei dieser Kachel, dir -1 = jede Richtung
  bool planBridge(int p, V2 target, Crossing& out);         // Ziel als Kachel
  // Hinterhalt: -2 dieses Tor kann keinen, -1 ihm fehlt der Wald auf beiden Seiten, 0 bereit, >0 Sekunden bis dahin, -3 im Einsatz
  // Türme mit Plattform: ein Geschütz (Gewicht 3) oder drei Bogenschützen (je 1). Beide sehen und schießen von oben weiter.
  int mountOf(const Ent& e) const { const Def& d = def(e); return e.building || e.lair ? 0 : d.tags & defs->tagBit("siege") ? (d.range > 0 ? 3 : 0) : d.tags & defs->tagBit("archer") ? 1 : 0; }
  bool mounted(const Ent& e) const { const Ent* b = get(e.inside); return b && !guardOf(*b) && e.def != defs->villager; }
  bool posted(const Ent& e) const { const Ent* b = get(e.inside); return b && (guardOf(*b) || e.def != defs->villager); }
  bool fits(const Ent& e, const Ent& b) const { if (uint32_t g = guardOf(b)) return (def(e).tags & g) && b.guests < roomOf(b); if (e.def == defs->villager) return b.guests < roomOf(b); int m = mountOf(e); return m && b.mount + m <= def(b).mounts; }
  int postReach(const Ent& e) const { return mounted(e) && mountOf(e) > 2 ? 3 * ONE : 2 * ONE; }
  int sightOf(const Ent& e) const { return stats(e).los + (e.engines ? 4 : e.mount ? 2 : 0); }
  uint32_t haste = 0;           // je Spieler ein Bit: sein Leuchtfeuer brennt (jeden Schritt neu bestimmt)
  void unpost(Ent& e); void keepWatch(Ent& e);             // Spähturm und Leuchtfeuer melden anrückende Krieger
  struct Ring { std::vector<Id> inner, outer, out; }; void ring(int p, Ring& r) const;
  int ambushState(const Ent& gate) const; bool woods(const Ent& gate, V2 toward, std::vector<V2>& left, std::vector<V2>& right) const; void tickAmbush();
  bool ambushSpot(int p, V2& at, bool& rot) const;          // drei eigene Palisaden in einer Reihe mit Wald links und rechts
  bool linked(int p, int x, int y);                         // Fußweg vom Startplatz in die Nähe dieser Kachel?
  Id farNode(int p, int kind);                              // nächstes erkundetes Vorkommen, zu dem noch kein Weg führt
  std::vector<Squad> squads;
  V2 squadSpot(const Squad& s, const Ent& e, int* room = nullptr) const;         // wo dieser Platz gerade auf der Karte liegt
  std::vector<V2> route(V2 from, V2 to) const;   // Anmarschweg über Land in Kacheln, Gebäude zählen nicht als Hindernis
  bool planWall(int p, int rIn, int rOut, int maxLen, int nGates, WallPlan& out, bool fresh = false);   // kürzester geschlossener Ring um das Dorf, nutzt Wald, Wasser und Fels; Tore nur an Wege nach draußen
  bool reaches(int p, V2 from, Id building);                 // kommt man heran, ohne etwas einzureißen?
  bool sealsOff(int p, int tx, int ty, int w, int h);        // trennt ein Bau hier ein größeres Gebiet ab? (ganze Karte)
  bool keepsOpen(int def, int tx, int ty, bool rot) const;   // lässt der Bau alle Wege ringsum offen?
  int countDone(int p, int def) const;
  int tradeGold(int res, bool buy) const { return price[res] * (buy ? 120 : 75) / 1000; }   // Gold je 100 Stück
  bool canTrade(int p) const; int rank(int p, int def) const; const std::string& nameOf(int p, int def) const;   // Rang und Name nach Aufwertungen
  static constexpr int IN_REACH = 768;            // Arbeits-/Nahkampfreichweite zu Rechtecken (0.75 Kachel)
  Id nearestNode(int p, int kind, V2 pos, int maxTiles, bool needReach, Id skip = 0, const V2* from = nullptr) const;   // kind = GatherKind (außer Farm)
  Id nearestDrop(int p, int res, V2 pos) const;
  void leave(Ent& e); void releaseAll(Ent& b, int which = 0);             // Schutzgebäude verlassen
  uint32_t component(int p, int x, int y);        // Zusammenhangsgebiet für Spieler p (0 = blockiert)

  static Config missionConfig(const Defs& d, int mission);
  const SeasonDef* seasonDef() const { return size_t(season) < defs->seasons.size() ? &defs->seasons[size_t(season)] : nullptr; } int seasonLeft() const { return std::max(0, seasonUntil - tick); }
  const WeatherDef& sky() const { static const WeatherDef clear; return size_t(weather) < defs->weathers.size() ? defs->weathers[weather] : clear; }
  int heightAt(V2 p) const { int x = p.x / ONE, y = p.y / ONE; return inMap(x, y) ? height[idx(x, y)] : 100; }
  static constexpr int HILL = 7;                  // ab diesem Höhenunterschied zählt die Lage
  int hillBonus(V2 from, V2 to) const { int d = heightAt(from) - heightAt(to); return d >= HILL ? 120 : d <= -HILL ? 85 : 100; }   // Schaden in Prozent
  static constexpr int WIND_REACH = ONE * 7 / 4, GALE = 600;
  bool fireOk() const { return sky().fire && wind < GALE; }     // Regen, Schnee, Gewitter und starker Wind löschen Brandpfeile
  int windAlong(V2 from, V2 to) const { V2 d = withLen(to - from, ONE); return int((int64_t(d.x) * windDir.x + int64_t(d.y) * windDir.y) / ONE * wind / 1000); }   // −ONE … ONE: gegen oder mit dem Wind
  int windReach(const Ent& e, V2 to) const { return def(e).proj == ProjKind::Arrow ? int(int64_t(windAlong(e.pos, to)) * WIND_REACH / ONE) : 0; }
  const Hero* aura(const Ent& e) const { return e.aura > 0 ? &defs->defs[size_t(e.aura - 1)].hero : nullptr; }
  bool hasHero(int p) const;                                  // lebt oder wird gerade ausgebildet
  bool panics(const Ent& e) const { return tick < e.panicUntil; }
  void bolt(V2 at, Id first); void tickHeroes(); void tickVeins();
  int rangeOf(const Ent& e) const { int r = stats(e).range; if (r > 0) r += e.engines ? ONE * 3 / 2 : e.mount ? ONE : 0;   // besetzte Türme reichen weiter
    return r > 0 ? std::max(ONE, r + int(sky().range * ONE)) : 0; }
  int goalProgress(int g) const;                  // Zählerstand eines Missionsziels (Spieler 0)

  // --- intern, aber für Tests zugänglich ---
  Ent& spawnUnit(int p, int def, V2 pos); Ent& spawnBuilding(int p, int def, int tx, int ty, bool rot, bool done);
  void kill(Ent& e, int byPlayer); void damage(Ent& victim, int attack, const Def& src, int srcOwner, Id srcId, int percent = 100);
  bool valid() const;                              // prüft einen geladenen Zustand vollständig
  void applyCommand(const Command& c); void recomputeStats(int p); void finishTech(int p, int tech); void applyCheat(int p, int k); void dropQueued(int p, int t); void updateFog(); void serve(Ent& b);
  void removeNode(int i); bool generateMap(const Config& c, std::string& err);

private:
  friend struct SimTest;
  void tickUnit(Ent& e); void tickBuilding(Ent& e); void tickProjectiles(); void tickDeer(); void separate(); void servePaths(); void checkVictory(); void buildGrid(); void tickWeather(); void tickMission(); bool unjam(Ent& e);
  void setOrder(Ent& e, const Order& o, bool queue); void nextOrder(Ent& e); void patrolOn(Ent& e); void clearPath(Ent& e);
  bool goTo(Ent& e, Id target, V2 pos, int range);                    // true = in Reichweite
  bool advance(Ent& e); void requestPath(Ent& e, Id target, V2 goal, int range);
  void findPath(Ent& e); void doGather(Ent& e, Order& o); void doBuild(Ent& e, Order& o); bool doAttack(Ent& e, Id target);
  Id acquire(const Ent& e, int rangeTiles, bool buildings) const; void fire(Ent& e, Id target); void completeBuilding(Ent& b); void setTiles(const Ent& b, bool on);
  void tickSquads(); bool squadStep(Ent& e); std::vector<V2> marchPath(int p, V2 from, V2 to) const;
  void ejectUnits(const Ent& b); V2 freeSpotNear(V2 p, int player, int maxR) const; void deposit(Ent& e); void pay(int p, const Cost& c, int permille = -1000);
  void refuse(int p, const char* why, V2 pos = {}); bool afterGather(Ent& e, Order& o); void rebuildDerived(); void startWork(Ent& b); 
  struct HitQ { Id victim, src; int8_t owner; int16_t def; int attack, pct; }; std::vector<HitQ> hits;   // nur innerhalb eines Schritts
  std::vector<int> gridStart, gridItems; int gridW = 0; template <class F> void nearby(V2 p, int r, F&& f) const;
  std::array<std::vector<uint32_t>, MAXP> comp; std::array<uint32_t, MAXP> compVer{}; std::array<std::vector<int>, MAXP> compSize;
  friend struct Archive; template <class A> void serialize(A& a);
};
const char* resName(int r);
bool clearLine(const World& w, V2 a, V2 b, int player, bool dry = true);   // freie Bahn für eine Einheit
}
