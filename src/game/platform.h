#pragma once
#include <cstdint>
// macOS: Trackpad-Gesten, Ordner, Tastenbeschriftung
#include <string>
namespace platform {
bool unzip(const std::string& file, const std::string& to, uintmax_t maxBytes, size_t maxFiles); void openFolder(const std::string& path);
bool german();         // Systemsprache
bool displayAwake();   // falsch, wenn der Bildschirm schläft: Dann lässt sich kein Fenster öffnen
struct Gesture { float panX = 0, panY = 0, zoom = 0, rotate = 0, wheel = 0; };   // seit dem letzten Abruf
void init(); Gesture take(); std::string resources(); std::string userDir(); std::string keyName(int key); float refresh();
}
