#pragma once
// Sprachen: Der deutsche Text ist der Schlüssel, übersetzt wird erst beim Zeichnen. Spielregeln, Spielstände und Prüfskripte sehen davon nichts.
#include <string>
#include <vector>
namespace lang {
struct Info { std::string id, name; };
void scan(const std::string& dir);                                  // sucht <dir>/*.txt, erste Zeile „@name English“
const std::vector<Info>& all();                                     // Deutsch steht immer vorn
void use(const std::string& id, const std::vector<std::string>& extra = {});   // extra: Ordner der Mods mit eigenen Tabellen
const std::string& current();
const std::string& tr(const std::string& s);
void record(const std::string& file);                               // Prüfung: alles Gezeichnete ohne Übersetzung sammeln
void flush();
}
