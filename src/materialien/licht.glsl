// Gemeinsam für alle Oberflächen: Nebel des Krieges und kleine Helfer
vec4 global(int i) { return texelFetch(materialParams_inst, ivec2(i, 0), 0); }
float streu(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float sicht(vec2 w) { vec2 m = global(3).yz; vec2 b = smoothstep(vec2(-.2), vec2(1.2), w) * smoothstep(vec2(-.2), vec2(1.2), m - w); return texture(materialParams_nebel, w / m).r * b.x * b.y; }
vec4 schleier(float v) { return vec4(vec3(mix(.42, 1., smoothstep(.5, 1., v)) * smoothstep(.02, .45, v)), 1.); }
vec3 grau(vec3 c, float v) { return mix(vec3(dot(c, vec3(.3, .59, .11))), c, mix(.45, 1., smoothstep(.5, 1., v))); }
// Normale aus Weltgradienten der Texturkoordinate
vec3 kippen(vec3 N, vec3 P, vec2 uv, vec2 n) { vec3 dx = dFdx(P), dy = dFdy(P); vec2 a = dFdx(uv), b = dFdy(uv); vec3 q = cross(dy, N), r = cross(N, dx), T = q * a.x + r * b.x, U = q * a.y + r * b.y; float s = inversesqrt(max(max(dot(T, T), dot(U, U)), 1e-20)); return normalize(T * s * n.x + U * s * n.y + N * sqrt(max(1. - dot(n, n), .05))); }
