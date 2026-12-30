#pragma once
// macOS: Trackpad-Gesten, Ordner, Tastenbeschriftung
#include <string>
namespace platform {
struct Gesture { float panX = 0, panY = 0, zoom = 0, rotate = 0, wheel = 0; };   // seit dem letzten Abruf
void init(); Gesture take(); std::string resources(); std::string userDir(); std::string keyName(int key); float refresh();
}
