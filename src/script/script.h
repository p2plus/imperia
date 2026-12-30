#pragma once
#include <functional>
// JavaScript-Anbindung (quickjs-ng): lädt die Spieldaten und führt die KI aus.
#include "sim/world.h"
#include <memory>
namespace script {
class Script : public sim::Brain {
public:
  Script(); ~Script() override;
  // Lädt data/*.js, data/factions/*.js, data/ai/*.js und danach alle Mods. Rückgabe = Fehlertext ("" = ok).
  std::string load(sim::Defs& out, const std::string& dataDir, const std::vector<std::string>& modDirs = {});
  std::string loadSource(sim::Defs& out, const std::vector<std::pair<std::string, std::string>>& files);   // (Name, Quelltext)
  void think(sim::World& w, int player) override;
  std::vector<std::string> modsLoaded;      // Dateinamen
  std::string lastError; int errorCount = 0; bool verbose = false;
  std::function<void(int, const std::vector<std::string>&)> sink;   // cmd.log der KI, nur für Anzeige
  struct Impl;
private:
  std::unique_ptr<Impl> d;
};
}
