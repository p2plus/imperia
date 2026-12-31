#pragma once
// Neue Darstellung: Filament (Metal) zeichnet die Welt in einen gemeinsamen Speicher, den das OpenGL-Fenster von raylib nur noch anzeigt.
// Oberfläche, Symbole und Bildschirmfotos bleiben dadurch unverändert. Sammeln der Szene: Renderer, siehe render.h.
#include "render.h"
namespace gfx {
class Fila {
public:
  Fila(); ~Fila();
  bool init(const std::string& assets, const std::vector<Vtx>& v, const std::vector<uint32_t>& i, std::string& err);
  void world(int w, int h);   // neue Karte: alle Bodenstücke verwerfen
  void chunk(int cx, int cy, int nx, int ny, const std::vector<Vtx>& v, const std::vector<uint16_t>& ix, const std::vector<Vtx>& wv, const std::vector<uint16_t>& wx);
  unsigned frame(Renderer& r, float time, const Sky& s, const Quality& q, const std::vector<Particle>& ps, const float grass[3], bool cut);   // liefert die OpenGL-Textur (GL_TEXTURE_RECTANGLE) mit dem fertigen Bild
  void senden();   // das vorbereitete Bild an die Grafikkarte geben
private:
  struct Impl; Impl* d;
};
}
