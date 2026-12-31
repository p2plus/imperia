#pragma once
// Spieldaten (kommen aus JavaScript) und Ganzzahl-Mathematik der Simulation.
#include <array>
#include <cstdint>
#include <string>
#include <vector>

namespace sim {
constexpr int ONE = 1024;          // 1 Kachel
constexpr int TPS = 20;            // Simulationsschritte pro Sekunde
constexpr int MAXP = 8;

struct V2 { int x = 0, y = 0;
  V2 operator+(V2 o) const { return {x + o.x, y + o.y}; }
  V2 operator-(V2 o) const { return {x - o.x, y - o.y}; }
  bool operator==(const V2&) const = default; };
int64_t isqrt64(int64_t v);
inline int64_t len2(V2 a) { return int64_t(a.x) * a.x + int64_t(a.y) * a.y; }
inline int len(V2 a) { return int(isqrt64(len2(a))); }
inline V2 withLen(V2 a, int l) { int n = len(a); return n ? V2{int(int64_t(a.x) * l / n), int(int64_t(a.y) * l / n)} : V2{0, 0}; }

enum Res : uint8_t { FOOD, WOOD, GOLD, STONE, NRES };
enum GatherKind : uint8_t { G_FOOD, G_FARM, G_HUNT, G_WOOD, G_GOLD, G_STONE, NGATHER };   // Beeren, Feld, Wild, ...
enum DmgType : uint8_t { MELEE, PIERCE, SIEGE };
enum class ProjKind : uint8_t { None, Arrow, Boulder };

struct Cost { int r[NRES] = {0, 0, 0, 0}; int total() const { return r[0] + r[1] + r[2] + r[3]; } };

// Werte, die durch Technologien und Völkerboni veränderlich sind (je Spieler eine eigene Tabelle)
struct Stats {
  int hp = 1, attack = 0, range = 0, reload = 32;     // range in 1/1024 Kachel, reload in Schritten
  int armorM = 0, armorP = 0, speed = 0, los = 0;     // speed in 1/1024 Kachel je Schritt, los in Kacheln
  int carry = 0, build = 1000, train = 1000, regen = 0; // carry in Tausendstel, build/train in Promille, regen in 1/100 LP je Sekunde
  int gather[NGATHER] = {0, 0, 0, 0, 0, 0};           // Tausendstel je Schritt
};

struct Bonus { uint32_t tag; int dmg; };

// Fähigkeit und Ausstrahlung eines Helden
struct Hero { bool on = false; int heal = 0, healRange = 0, cooldown = 0, respawn = 0; int auraRange = 0, attack = 100, speed = 100, armor = 0; bool steadfast = false; std::string title, pro, con; };   // heal in LP; attack/speed in Prozent; steadfast: Truppen im Umkreis geraten nicht in Panik   // chance je Klima
struct Def {                        // Einheit oder Gebäude
  std::string id, name, desc, icon, model;            // model: abweichender Modellname (Mods)
  bool isBuilding = false;
  int faction = -1;                 // -1 = alle
  int age = 1, time = 0;            // time in Schritten
  Cost cost;
  uint32_t tags = 0;
  // Grundwerte als Fließkomma für die Technologie-Rechnung (Kacheln, Sekunden)
  double hp = 1, attack = 0, range = 0, reload = 1.6, armorM = 0, armorP = 0, speed = 0, los = 5, carry = 0, build = 1, train = 1, regen = 0;
  double gather[NGATHER] = {0, 0, 0, 0, 0, 0};
  DmgType dmg = MELEE; ProjKind proj = ProjKind::None; int splash = 0, minRange = 0;
  std::vector<Bonus> bonus;
  int radius = 240, pop = 1;
  int trainAt = -1, trainAlso = -1; std::string trainAtId, trainAlsoId;   // trainAlso: zweite Ausbildungsstätte (z. B. Festung)
  bool preferBuildings = false; int fire = 0; Hero hero;   // fire: Zusatzschaden durch Brandpfeile, solange das Wetter sie zulässt
  // Gebäude
  int w = 1, h = 1; uint8_t drop = 0; int food = 0;
  int shore = 0; double yield = 1;   // shore: so viele Uferkacheln muss der Rand berühren; yield: Ertrag eines Feldes
  // Werkstatt: alle `every` Schritte `amount` von `out`, kostet `fuel` Holz. per: zählt bewirtschaftete Felder im Umkreis (höchstens max). plants: pflanzt stattdessen Bäume
  struct Craft { int out = -1, amount = 0, every = 0, fuel = 0, range = 7, max = 1; bool fields = false, plants = false; } craft;
  bool gallop = false;       // schießt auch in Bewegung
  int wonder = 0;            // Gebäude: steht es so viele Schritte, gewinnt sein Bündnis
  bool packs = false;        // Gebäude: lässt sich von einem Wandervolk auf Wagen laden
  bool stealth = false; std::string buildsSel; uint32_t builds = 0;   // stealth: unsichtbar, bis er zuschlägt oder entdeckt wird; builds: Soldaten dürfen Gebäude mit diesen Merkmalen errichten
  bool walkable = false, gate = false, line = false, market = false, bridge = false; double heal = 0, healRange = 0; int shelter = 0, mounts = 0; double warn = 0, beacon = 0, relay = 0;   // relay: Reiter in diesem Umkreis bekommen frische Pferde
  uint32_t guard = 0; uint8_t immune = 0;   // guard: statt Dorfbewohnern beziehen Einheiten mit diesem Merkmal Posten und schießen selbst; immune: Bit je Schadensart, die nichts ausrichtet; shelter: so viele Dorfbewohner finden im Gebäude Schutz
    // heal: LP je Sekunde im Umkreis (Kacheln)
  std::string needsId, boostId, techId, armsId; int needs = -1, boost = -1, tech = -1, arms = -1, needsRange = 8; double boostRate = 1;   // needs: braucht dieses Gebäude in der Nähe; boost: Ertrag steigt neben diesem Gebäude; tech: erst nach dieser Technologie; arms: wird durch Bewaffnen/Entlassen zu dieser Einheit
};

enum class StatId : uint8_t { Hp, Attack, Range, Reload, ArmorM, ArmorP, Speed, Los, Carry, Build, Train, Regen, Gather0, Plunder = Gather0 + NGATHER };
struct Effect { StatId stat; std::string sel; double mul = 1, add = 0; };

// Volksformation, wird von einer Technologie freigeschaltet. Werte in Prozent.
struct Form { bool on = false; std::string name, desc; uint32_t tags = 0; int shape = 0, slot = 1, melee = 100, pierce = 100, speed = 100, reload = 100, attack = 100; };   // shape: 0 dicht, 1 breite Reihen, 2 Flügel nach vorn, 3 Keil, 4 versetzte Haufen; slot: 1 Schlachtordnung, 2 Angriffsbewegung; melee/pierce: erlittener Schaden

struct Tech {
  Form form; bool free = false;   // free: kommt mit dem Zeitalter von selbst
  std::string id, name, desc, icon, atId;
  int at = -1, age = 1, ageUp = 0, faction = -1, time = 0;
  Cost cost; std::vector<std::string> requiresId; std::vector<int> require;
  int needCount = 0; std::vector<std::string> needId; std::vector<int> needOf;
  std::vector<Effect> effects; std::vector<std::pair<std::string, std::string>> renames; std::vector<int> renameOf;   // Aufwertung: Einheit bekommt neuen Namen und Rang
};

struct Blessing { std::string id, name, desc, icon; int cost = 50, time = 40 * TPS, attack = 100, speed = 100, gather = 100, mend = 0; };   // Segen gegen Gunst: Werte in Prozent, mend in Hundertstel LP je Sekunde
struct Faction {
  std::string id, name, adjective, motto, desc, uniqueId, uniqueTechId; int music = 0, order = 99;
  std::vector<std::string> crops, leaders; std::vector<Effect> effects;
  std::vector<std::string> lacksId, strong, weak;     // was dieses Volk nicht kennt; Stärken und Schwächen für die Anzeige
  std::vector<uint8_t> noDef, noTech; std::vector<std::pair<std::string, double>> costMul; int loot = 0, wallPosts = 0, torch = 0, thicket = 0; std::string wagonId; int wagon = -1;   // Wandervolk: diese Einheit trägt abgebaute Gebäude
  int favor = 0, favorMax = 100, greenwood = 0; std::vector<Blessing> blessings;   // favor: Gunst in Prozent des Werts besiegter Krieger; greenwood: Fußvolk ist zwischen Bäumen um so viel Prozent schneller
  std::string lairUnit; int lairCount = 0, lairLo = 0, lairHi = 0;   // Hinterhalt am Palisadentor: Einheit, Zahl je Seite, Pause in Schritten
    // torch: so viele Sekunden brennen Gebäude nach einem Hieb des Fußvolks
     // wallPosts: so viele Bogenschützen finden auf jedem Mauer- und Palisadenstück Platz; Preisfaktoren; loot: Beute in Prozent des Werts besiegter Einheiten
};

struct WeatherDef { std::string id, name, desc, look; int speed = 1000, farm = 1000; double range = 0; int los = 0; int minTime = 40 * TPS, maxTime = 90 * TPS; int chance[3] = {0, 0, 0}; bool fire = true; int windMin = 0, windMax = 250, bolts = 0; };   // fire: Brandpfeile möglich; wind: Stärke in Promille; bolts: mittlerer Abstand der Blitzeinschläge in Schritten, 0 = keine
struct SeasonDef { std::string id, name, desc; int length = 1200 * TPS; int farm[3] = {1000, 1000, 1000}; std::vector<std::array<int, 3>> chance; };   // farm: Feldertrag je Klima in Promille; chance: Wetterhäufigkeit, schon mit den Vorgaben aus dem Wetter verrechnet
enum class Goal : uint8_t { Conquer, Build, Have, Age, Tech, Gather, Kill, Raze, Survive };
struct Objective { Goal type = Goal::Conquer; std::string text, what; int ref = -1, count = 1; };
struct Trigger { int at = 0; std::string text; int owner = -1; std::vector<std::pair<std::string, int>> units; int res[NRES] = {0, 0, 0, 0}; bool attack = false; };
struct MissionPlayer { std::string faction, name; int difficulty = 0, team = -1, peace = 0, age = 1; int res[NRES] = {200, 250, 100, 100}; std::vector<std::pair<std::string, int>> units; };
struct Mission { std::string id, campaign, title, briefing, victory; uint64_t seed = 1; int size = 96, climate = 0, timeLimit = 0; std::string weather; std::vector<MissionPlayer> players; std::vector<Objective> goals; std::vector<Trigger> triggers; };

struct Rules { int start[4] = {200, 250, 100, 100}, age = 1, villagers = 5, heroes = 1; std::vector<std::pair<std::string, int>> units; };   // rules({...}) in den Daten: Startvorräte, Startzeitalter, Startleute, zusätzliche Einheiten, Helden zugleich
struct Defs {
  Rules rules;
  std::vector<WeatherDef> weathers; std::vector<SeasonDef> seasons; std::vector<Mission> missions;
  std::vector<Def> defs; std::vector<Tech> techs; std::vector<Faction> factions; std::vector<std::string> tags;
  int find(const std::string& id) const; int findTech(const std::string& id) const; int findFaction(const std::string& id) const; int findWeather(const std::string& id) const; int findMission(const std::string& id) const;
  uint32_t tag(const std::string& t);                 // legt an
  uint32_t tagBit(const std::string& t) const;        // 0, wenn unbekannt
  bool matches(const Def& d, const std::string& sel) const;
  bool has(int fac, int def) const; bool hasTech(int fac, int tech) const;   // kennt das Volk Einheit, Gebäude, Technologie?
  int room(int fac, int def) const { const Def& d = defs[def]; return d.line && size_t(fac) < factions.size() && factions[fac].wallPosts ? factions[fac].wallPosts : d.shelter; }   // Plätze im oder auf dem Gebäude
  uint32_t guard(int fac, int def) const { const Def& d = defs[def]; return d.line && size_t(fac) < factions.size() && factions[fac].wallPosts ? tagBit("archer") : d.guard; }
  Cost costFor(int fac, int def) const;               // Preis mit den Aufschlägen und Nachlässen des Volkes
  std::string link();                                 // Verweise auflösen, prüfen; Rückgabe = Fehlertext ("" = ok)
  uint64_t signature() const;                         // für Spielstände: ändert sich, wenn Mods Reihenfolge oder Werte ändern
  // häufig benutzte
  int villager = -1, towncenter = -1, house = -1, farm = -1, wall = -1, gate = -1;
};
}
