// Gemeinsam für alle Modelle: Lage, Teamfarbe und Gelenke aus der Instanztabelle (je Instanz 4 Texel).
// Die ersten 12 Texel der Tabelle tragen die Werte für das ganze Bild, siehe Fila::frame.
vec4 global(int i) { return texelFetch(materialParams_inst, ivec2(i, 0), 0); }
mat4 instanz(out float team, out float mark, out float sway, out float deck) {
  int i = (materialParams.base + getInstanceIndex()) * 4; mat4 M; for (int c = 0; c < 4; c++) M[c] = texelFetch(materialParams_inst, ivec2((i + c) % 2048, (i + c) / 2048), 0);
  team = M[0][3]; mark = M[1][3]; sway = M[2][3]; deck = M[3][3]; M[0][3] = 0.; M[1][3] = 0.; M[2][3] = 0.; M[3][3] = 1.; return M; }
vec3 farbe24(float t) { return vec3(floor(t / 65536.), floor(mod(t, 65536.) / 256.), mod(t, 256.)) / 255.; }
// Gelenke: sway < 0 trägt Art und Winkel. 1 Knie, 2 Ellbogen, 3 Pferdebein, 4 Werkzeug in der Hand, 5 Umhang im Laufwind; sway > 0 Fahnen
void gelenk(inout vec3 p, inout vec3 nrm, float k, float sway, vec3 o, float T, float wind) {
  if (sway < 0.) { float kind = floor(-sway / 100.), an = mod(-sway, 100.) - 10.;
    if (kind > 4.5) { if (k > 5.5 && k < 6.5 && p.z < -.045) { float w = clamp(.22 - p.y, 0., .5); p.z -= an * w * (.55 + .30 * sin(T * 8. + p.y * 11. + o.x * 3.)); p.y += an * w * .22; } }
    else { float jy = kind < 1.5 ? -.16 : kind < 2.5 ? -.11 : kind < 3.5 ? -.19 : -.11, w = kind > 3.5 ? 1. : smoothstep(jy + .035, jy - .035, p.y), a = an * w, c = cos(a), s = sin(a); p.y -= jy; p = vec3(p.x, p.y * c - p.z * s, p.y * s + p.z * c); p.y += jy; nrm = vec3(nrm.x, nrm.y * c - nrm.z * s, nrm.y * s + nrm.z * c); } }
  else if (sway > 0.) { float a = p.x * sway; p.z += sin(p.x * 9. - T * (5. + wind * 3.) + o.x * 3.) * .10 * a * (1. + wind); p.y += cos(p.x * 7. - T * 4.) * .03 * a; } }
