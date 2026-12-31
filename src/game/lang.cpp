#include "lang.h"
#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <set>
#include <unordered_map>
namespace fs = std::filesystem;
namespace lang {
namespace {
struct Pattern { std::vector<std::string> part; std::string to; size_t weight = 0; };
std::vector<Info> langs = {{"de", "Deutsch"}}; std::string cur = "de", dir_, recFile; std::unordered_map<std::string, std::string> table, cache; std::vector<Pattern> pats; std::set<std::string> missing;
bool letters(const std::string& s) { int run = 0; for (unsigned char ch : s) { run = std::isalpha(ch) || ch >= 0xC3 ? run + 1 : 0; if (run >= 2) return true; } return false; }
void read(const std::string& f) {
  std::ifstream in(f); std::string l; while (std::getline(in, l)) {
    if (!l.empty() && l.back() == '\r') l.pop_back(); if (l.empty() || l[0] == '#' || l[0] == '@') continue; auto p = l.find(" => "); if (p == std::string::npos) continue; std::string a = l.substr(0, p), b = l.substr(p + 4);
    if (a.find("{}") == std::string::npos) { table[a] = b; continue; }
    Pattern q; q.to = b; size_t i = 0; for (size_t k; (k = a.find("{}", i)) != std::string::npos; i = k + 2) q.part.push_back(a.substr(i, k - i)); q.part.push_back(a.substr(i)); for (auto& x : q.part) q.weight += x.size(); pats.push_back(q); } }
bool find(const std::string& s, std::string& out, int depth);
// Eingesetzte Teile werden selbst übersetzt; Namen und Zahlen bleiben, wie sie sind
std::string inner(const std::string& s, int depth) { std::string o; if (!letters(s)) return s; if (find(s, o, depth + 1)) return o; if (!recFile.empty()) missing.insert(s); return s; }
bool match(const Pattern& q, const std::string& s, std::vector<std::string>& got) {
  if (s.compare(0, q.part[0].size(), q.part[0])) return false; const std::string& end = q.part.back(); if (s.size() < q.part[0].size() + end.size() || s.compare(s.size() - end.size(), end.size(), end)) return false;
  size_t i = q.part[0].size(), stop = s.size() - end.size(); got.clear(); for (size_t k = 1; k + 1 < q.part.size(); k++) { size_t f = s.find(q.part[k], i); if (f == std::string::npos || f + q.part[k].size() > stop) return false; got.push_back(s.substr(i, f - i)); i = f + q.part[k].size(); }
  got.push_back(s.substr(i, stop - i)); return true; }
bool find(const std::string& s, std::string& out, int depth) {
  if (auto it = table.find(s); it != table.end()) { out = it->second; return true; } if (depth > 5) return false;
  size_t a = 0; if (s[0] == '*' || s[0] == '!') a = 1; while (a < s.size() && s[a] == ' ') a++; if (!s.compare(a, 2, "+ ")) a += 2; else if (!s.compare(a, 4, "– ") || !s.compare(a, 4, "− ")) a += 4; else { size_t n = a; while (n < s.size() && std::isdigit(static_cast<unsigned char>(s[n]))) n++; if (n > a && n < s.size() && s[n] == ' ') a = n + 1; } /* „18 Legionär“ */ size_t b = s.size(); while (b > a && s[b - 1] == ' ') b--;
  if (a || b < s.size()) {   // Vorsätze und Leerzeichen bleiben stehen
    std::string o; if (b <= a || !find(s.substr(a, b - a), o, depth + 1)) return false; out = s.substr(0, a) + o + s.substr(b); return true; }
  std::vector<std::string> got; for (auto& q : pats) if (match(q, s, got)) { out.clear(); size_t n = 0; for (size_t i = 0; i < q.to.size(); i++) { if (q.to[i] == '{') { size_t e = q.to.find('}', i); if (e != std::string::npos && e - i < 4) { size_t k = e == i + 1 ? n++ : size_t(std::atoi(q.to.c_str() + i + 1) - 1); if (k < got.size()) out += inner(got[k], depth); i = e; continue; } } out += q.to[i]; } return true; }
  // Aufzählungen: nur wenn jeder Teil bekannt ist oder keine Wörter enthält
  for (const char* sep : {"  ", " · ", ". ", ": ", ", ", " / ", " ("}) { std::string d = sep, o; size_t i = 0, k; bool any = false, ok = true; if (s.find(d) == std::string::npos) continue; while (ok) { k = s.find(d, i); std::string t = s.substr(i, k == std::string::npos ? k : k - i), x; if (!letters(t)) x = t; else if (find(t, x, depth + 1) || (k != std::string::npos && d == ". " && find(t + ".", x, depth + 1) && (x.pop_back(), true))) any = true; else ok = false; o += x; if (k == std::string::npos) break; o += d; i = k + d.size(); } if (ok && any) { out = o; return true; } }
  return false; }
}
void scan(const std::string& d) { dir_ = d; langs = {{"de", "Deutsch"}}; std::error_code ec; std::vector<fs::path> l; for (auto& e : fs::directory_iterator(d, ec)) if (e.path().extension() == ".txt") l.push_back(e.path()); std::sort(l.begin(), l.end()); for (auto& p : l) { std::ifstream in(p); std::string h; std::getline(in, h); langs.push_back({p.stem().string(), h.rfind("@name ", 0) == 0 ? h.substr(6) : p.stem().string()}); } }
const std::vector<Info>& all() { return langs; }
const std::string& current() { return cur; }
void use(const std::string& id, const std::vector<std::string>& extra) { table.clear(); cache.clear(); pats.clear(); cur = "de"; for (auto& l : langs) if (l.id == id) cur = id; if (cur == "de") return; read(dir_ + "/" + cur + ".txt"); for (auto& d : extra) read(d + "/lang/" + cur + ".txt"); std::stable_sort(pats.begin(), pats.end(), [](auto& a, auto& b) { return a.weight > b.weight; }); }
const std::string& tr(const std::string& s) {
  if (cur == "de" || !letters(s)) return s; if (auto it = cache.find(s); it != cache.end()) return it->second; if (cache.size() > 6000) cache.clear();
  std::string o; if (!find(s, o, 0)) { o = s; if (!recFile.empty()) missing.insert(s); } return cache.emplace(s, o).first->second; }
void record(const std::string& f) { recFile = f; }
void flush() { if (recFile.empty()) return; std::ofstream o(recFile, std::ios::app); for (auto& s : missing) o << s << "\n"; }
}
