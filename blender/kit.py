"""IMPERIA – Modellbaukasten für Blender (headless).

Koordinaten beim Modellieren: Blender-Standard, Z oben, Blickrichtung/Front = -Y.
Maßstab: 1 Einheit = 1 Spielfeld-Kachel. Ein Mensch ist etwa 0.80 hoch.
Export nach Spielkoordinaten (Y oben, Front = +Z): (x, y, z) -> (x, z, -y).

Benutzung:
    m = Model("roman_house")
    p = m.part("base")                       # Teil mit Drehpunkt (0,0,0)
    a = m.part("arm_r", pivot=(.12,0,.55))   # Punkte werden trotzdem in MODELLkoordinaten angegeben
    p.box((2,2,1), (0,0,.5), STONE, bevel=.03)
    m.finish()                               # AO backen, Mesh + Materialien anlegen, .impm schreiben
"""
import bpy, bmesh, math, struct, os, random, zlib
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "models")

# ---- Oberflächenarten: der Spiel-Shader zeichnet dazu passende Muster ----
PLAIN, STONEWORK, PLANKS, TILES, THATCH, METAL, CLOTH, PLASTER, LEAF, BARK, SKIN, GLOW, ROCK, SOIL, BLADE, CLAY, GRAIN, ASHLAR = range(18)
KIND_NAMES = ["Plain", "Stonework", "Planks", "Tiles", "Thatch", "Metal", "Cloth", "Plaster", "Leaf", "Bark",
              "Skin", "Glow", "Rock", "Soil", "Blade", "Clay", "Grain", "Ashlar"]

# Zwei Fassungen je Modell: LOD 0 = nah (alle Einzelteile), LOD 1 = fern und Schattenwurf (vereinfacht).
# Jede Modellfunktion läuft zweimal; Helfer fragen hi() und bauen entsprechend. DENSE = Rundungsfaktor der nahen Fassung.
LOD, DENSE, TRIM = 0, 1.0, False   # TRIM: Gebäude – nie sichtbare Flächen weglassen (Kamera blickt immer von oben)


def hi(): return LOD == 0


def segs_(n):
    """Segmentzahl runder Körper je Fassung; bewusst kantige (<= 4) bleiben"""
    if n <= 4: return n
    return max(n, round(n * DENSE)) if LOD == 0 else max(5 if n > 6 else 4, round(n * .7))


class Mat:
    """Material: sRGB-Farbe (Hex) + Oberflächenart. team=True -> wird im Spiel in der Teamfarbe eingefärbt."""
    def __init__(self, name, hexcol, kind=PLAIN, team=False):
        self.name, self.kind, self.team = name, kind, team
        h = hexcol.lstrip("#")
        self.rgb = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

    def tint(self, f):
        """hellere/dunklere Variante (gleiche Oberfläche)"""
        m = Mat.__new__(Mat)
        m.name, m.kind, m.team = self.name, self.kind, self.team
        m.rgb = tuple(max(0, min(1, c * f)) for c in self.rgb)
        return m

    def as_(self, kind):
        """gleiche Farbe, andere Oberfläche"""
        m = self.tint(1); m.kind = kind; m.name = self.name + KIND_NAMES[kind]; return m


TEAM = Mat("Team", "#d8d8d8", CLOTH, team=True)          # Stoff in Teamfarbe
TEAM_PLAIN = Mat("TeamPaint", "#d0d0d0", PLAIN, team=True)  # Farbe/Schild in Teamfarbe
STONE = Mat("Stone", "#a8a196", STONEWORK)
MARBLE = Mat("Marble", "#ddd6c6", PLAIN)
PLASTER_W = Mat("Plaster", "#e2d6bd", PLASTER)
WOOD = Mat("Wood", "#8a6239", PLANKS)
WOOD_DARK = Mat("WoodDark", "#54381f", PLANKS)
WOOD_LIGHT = Mat("WoodLight", "#b48a55", PLANKS)
ROOF_RED = Mat("RoofRed", "#b5532f", TILES)
ROOF_SLATE = Mat("RoofSlate", "#4d5863", TILES)
STRAW = Mat("Straw", "#a08653", THATCH)
TURF = Mat("Turf", "#6d8240", THATCH)
STEEL = Mat("Steel", "#a9b0b8", METAL)
IRON = Mat("Iron", "#5d6268", METAL)
BRONZE = Mat("Bronze", "#b98a3e", METAL)
GOLD = Mat("Gold", "#e3b23c", METAL)
LEATHER = Mat("Leather", "#7a4b28", PLAIN)
LINEN = Mat("Linen", "#d9cba6", CLOTH)
SKIN_A = Mat("Skin", "#d9a47c", SKIN)
HAIR = Mat("Hair", "#4a3220", PLAIN)
ROCKM = Mat("Rock", "#8d8a84", ROCK)
SOILM = Mat("Soil", "#6d4c30", SOIL)
LEAFM = Mat("Leaf", "#55803a", LEAF)
BARKM = Mat("Bark", "#6b4e34", BARK)
FIRE = Mat("Fire", "#ffb347", GLOW)
DARK = Mat("Dark", "#1c1714", PLAIN)      # Türöffnungen, Fenster


def rot(x=0, y=0, z=0):
    """Euler-Winkel in Grad"""
    return Euler((math.radians(x), math.radians(y), math.radians(z)))


class Part:
    def __init__(self, model, name, pivot=(0, 0, 0)):
        self.model, self.name, self.pivot = model, name, Vector(pivot)
        self.faces = []   # (liste Vector, Mat, farbfaktor, smooth, normals|None)
        self._xf = [Matrix.Identity(4)]

    # -- Transform-Stapel: with p.at((x,y,z), rot(...), scale): ... --
    def at(self, loc=(0, 0, 0), r=None, s=1.0):
        part = self
        sc = s if isinstance(s, (tuple, list)) else (s, s, s)
        M = Matrix.Translation(Vector(loc)) @ (r.to_matrix().to_4x4() if r else Matrix.Identity(4)) @ Matrix.Diagonal((*sc, 1))

        class Ctx:
            def __enter__(self): part._xf.append(part._xf[-1] @ M); return part
            def __exit__(self, *a): part._xf.pop()
        return Ctx()

    def _emit(self, bm, mat, M, smooth=False, jitter=.06):
        """bmesh übernehmen (wird freigegeben)"""
        T = self._xf[-1] @ M
        flip = T.determinant() < 0
        f = 1 + self.model.rng.uniform(-jitter, jitter)
        bm.normal_update()
        out = []
        for face in bm.faces:
            vs = [T @ v.co for v in face.verts]
            if flip: vs.reverse()
            # bmesh liefert Flächen in schwankender Reihenfolge: kanonisch ordnen, damit die Dateien bitgleich reproduzierbar sind
            k = min(range(len(vs)), key=lambda i: tuple(vs[i])); vs = vs[k:] + vs[:k]
            out.append((tuple(c for v in vs for c in v), vs))
        out.sort(key=lambda o: o[0])
        self.faces += [(vs, mat, f, smooth) for _, vs in out]
        bm.free()

    @staticmethod
    def _M(pos, r): return Matrix.Translation(Vector(pos)) @ (r.to_matrix().to_4x4() if r else Matrix.Identity(4))

    # -- Grundkörper. pos = MITTELPUNKT --
    def box(self, size, pos, mat, bevel=0.0, r=None, taper=1.0, segs=1, cuts=0):
        """Quader; taper = Größe der Oberseite relativ zur Unterseite (Zahl oder (x,y)); cuts = Unterteilung für besseres AO"""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        tx, ty = taper if isinstance(taper, (tuple, list)) else (taper, taper)
        for v in bm.verts:
            k = v.co.z > 0
            v.co.x *= size[0] * (tx if k else 1); v.co.y *= size[1] * (ty if k else 1); v.co.z *= size[2]
        if bevel < .008 and TRIM: bevel = 0          # unter Pixelgröße
        if bevel > 0:
            bevel = min(bevel, min(size) * .45)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segs, profile=.6, affect='EDGES', clamp_overlap=True)
        if cuts: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        self._emit(bm, mat, self._M(pos, r)); return self

    def cyl(self, r1, r2, h, pos, mat, seg=10, r=None, smooth=True, caps=True, bevel=0.0):
        """Zylinder/Kegelstumpf entlang Z; r1 unten, r2 oben"""
        bm = bmesh.new(); seg = segs_(seg)
        bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=max(r1, 1e-4), radius2=max(r2, 1e-4), depth=h)
        if bevel > 0:
            ed = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
            bmesh.ops.bevel(bm, geom=ed, offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
        self._emit(bm, mat, self._M(pos, r), smooth); return self

    def ball(self, rad, pos, mat, seg=10, rings=7, r=None, smooth=True, squash=(1, 1, 1), rough=0.0):
        """Ellipsoid; rough = Knubbeligkeit (Laub, Felsen)"""
        seg, rings = segs_(seg), max(3, segs_(rings)); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
        off = Vector((self.model.rng.uniform(-50, 50),) * 3)
        for v in bm.verts:
            k = 1 + rough * noise.noise(v.co * 2.2 + off)
            v.co = Vector((v.co.x * rad * squash[0] * k, v.co.y * rad * squash[1] * k, v.co.z * rad * squash[2] * k))
        self._emit(bm, mat, self._M(pos, r), smooth); return self

    def rock(self, rad, pos, mat, squash=(1, 1, .8), rough=.6, sub=2, r=None):
        """kantiger Fels (Ikosaeder)"""
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        off = Vector((self.model.rng.uniform(-50, 50),) * 3)
        for v in bm.verts:
            k = 1 + rough * noise.noise(v.co * 1.3 + off)
            v.co = Vector((v.co.x * rad * squash[0] * k, v.co.y * rad * squash[1] * k, v.co.z * rad * squash[2] * k))
        self._emit(bm, mat, self._M(pos, r), False); return self

    def poly(self, pts, thick, pos, mat, r=None, bevel=0.0, smooth=False):
        """2D-Umriss (x,z), entlang Y um thick extrudiert (mittig) – Giebel, Schilde, Klingen, Bögen"""
        bm = bmesh.new(); a = thick / 2
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if area < 0: pts = list(reversed(pts))
        fr = [bm.verts.new((x, -a, z)) for x, z in pts]; bk = [bm.verts.new((x, a, z)) for x, z in pts]
        bm.faces.new(fr); bm.faces.new(list(reversed(bk)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts); bm.faces.new((fr[j], fr[i], bk[i], bk[j]))
        if bevel > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
        self._emit(bm, mat, self._M(pos, r), smooth); return self

    def tube(self, pts, rad, mat, seg=6, smooth=True):
        """Rohr entlang Punktliste; rad = Zahl oder Liste je Punkt"""
        seg = segs_(seg); P = [Vector(p) for p in pts]; R = rad if isinstance(rad, (list, tuple)) else [rad] * len(P)
        bm = bmesh.new(); rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u)
            rings.append([bm.verts.new(p + (u * math.cos(t) + w * math.sin(t)) * max(R[i], 1e-4)) for t in (2 * math.pi * k / seg for k in range(seg))])
        for a, b in zip(rings, rings[1:]):
            for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        self._emit(bm, mat, Matrix.Identity(4), smooth); return self

    def mesh(self, verts, faces, mat, smooth=False, r=None, pos=(0, 0, 0)):
        """freies Mesh (Normalen werden nach außen gedreht, wenn geschlossen)"""
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
        for f in faces: bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        self._emit(bm, mat, self._M(pos, r), smooth); return self

    def raw(self, faces, mat, f=1.0, smooth=False, ref=None):
        """fertige Flächen übernehmen; ref = Richtung, in die ihre Normalen ungefähr zeigen sollen"""
        T = self._xf[-1]
        for vs in faces:
            vs = [Vector(v) for v in vs]
            if ref is not None:
                n = Vector((0, 0, 0))
                for i in range(1, len(vs) - 1): n += (vs[i] - vs[0]).cross(vs[i + 1] - vs[0])
                if n.dot(ref) < 0: vs.reverse()
            self.faces.append(([T @ v for v in vs], mat, f, smooth))
        return self

    def sub(self):
        """eigener Zufall für einen Bauabschnitt: nahe und ferne Fassung bleiben danach im Gleichschritt"""
        m = self.model

        class Ctx:
            def __enter__(s): s.old = m.rng; m.rng = random.Random(s.old.random()); return m.rng
            def __exit__(s, *a): m.rng = s.old
        return Ctx()

    def roof(self, w, d, h, pos, mat, over=.12, thick=.07, curve=0.0, axis='x', hip=0.0, rows=5, ridge=None):
        """Dach: nah aus einzelnen Ziegeln bzw. Strohlagen (roofs.py), fern als gestufte Flächen"""
        with self.sub():
            if hi() and min(w, d) > .3 and mat.kind in (TILES, THATCH):
                import roofs
                return roofs.build(self, w, d, h, pos, mat, over, thick, curve, axis, hip, rows, ridge)
            return self.roof_far(w, d, h, pos, mat, over, thick, curve, axis, hip, rows, ridge)

    def roof_far(self, w, d, h, pos, mat, over=.12, thick=.07, curve=0.0, axis='x', hip=0.0, rows=5, ridge=None):
        """Satteldach. First läuft entlang `axis`; w,d = Grundmaß (x,y); pos = Mitte der Traufebene (Unterkante).
        over = Überstand, curve>0 = geschwungen (japanisch, Traufe zieht hoch), hip 0..1 = Abwalmung an den Firstenden,
        rows = Ziegel-/Schindelreihen als echte Stufen, ridge = Material für Firstbalken"""
        L, W = (w, d) if axis == 'x' else (d, w)
        L += 2 * over; W += 2 * over
        T = self._M(pos, rot(z=0 if axis == 'x' else 90))
        n = max(2, rows)

        def prof(t):   # t 0 = Traufe .. 1 = First -> (halbe Breite, Höhe, halbe Länge)
            z = h * (t - curve * math.sin(math.pi * t) * .55 * (1 - .15 * t))
            return (W / 2 * (1 - t), z, L / 2 - hip * (W / 2) * t)
        cols = 6 if curve > 0 else 2
        for s in (1, -1):
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                y0, z0, l0 = prof(t0); y1, z1, l1 = prof(t1)
                step = thick * .45
                bm = bmesh.new(); g = []
                for (y, z, l, dz) in ((y0, z0, l0, step), (y1, z1, l1, step * .1), (y0, z0, l0, -thick * .55), (y1, z1, l1, -thick * .55)):
                    row = []
                    for c in range(cols + 1):
                        u = -1 + 2 * c / cols
                        lift = curve * h * .55 * abs(u) ** 3 * (1 - (t0 if y == y0 else t1)) ** 2
                        row.append(bm.verts.new((u * l, -y * s, z + dz + lift)))
                    g.append(row)
                def q(a, b, c, d_): bm.faces.new((a, b, c, d_))
                for c in range(cols):
                    q(g[0][c], g[0][c + 1], g[1][c + 1], g[1][c]); q(g[2][c + 1], g[2][c], g[3][c], g[3][c + 1])
                    q(g[2][c], g[2][c + 1], g[0][c + 1], g[0][c]); q(g[1][c], g[1][c + 1], g[3][c + 1], g[3][c])
                for c in (0, cols):
                    f = (g[0][c], g[1][c], g[3][c], g[2][c]); bm.faces.new(f if c else tuple(reversed(f)))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                self._emit(bm, mat, T, jitter=.05)
        if hip > 0:
            for e in (1, -1):
                for i in range(n):
                    t0, t1 = i / n, (i + 1) / n
                    y0, z0, l0 = prof(t0); y1, z1, l1 = prof(t1)
                    lf0 = curve * h * .55 * (1 - t0) ** 2; lf1 = curve * h * .55 * (1 - t1) ** 2; st = thick * .45
                    v = [(e * l0, -y0, z0 + lf0 + st), (e * l0, y0, z0 + lf0 + st), (e * l1, y1, z1 + lf1 + st * .1), (e * l1, -y1, z1 + lf1 + st * .1),
                         (e * l0, -y0, z0 + lf0 - thick * .55), (e * l0, y0, z0 + lf0 - thick * .55), (e * l1, y1, z1 + lf1 - thick * .55), (e * l1, -y1, z1 + lf1 - thick * .55)]
                    bm = bmesh.new(); vs = [bm.verts.new(p) for p in v]
                    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)): bm.faces.new([vs[k] for k in f])
                    if y1 < 1e-5: bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
                    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                    self._emit(bm, mat, T, jitter=.05)
        if ridge:
            l = 2 * prof(1)[2]; z = prof(1)[1]
            with self.at(pos, rot(z=0 if axis == 'x' else 90)):
                self.box((l + .06, thick * 1.7, thick * 1.7), (0, 0, z + thick * .35), ridge, bevel=thick * .4)
        return self

    def gable(self, w, h, pos, mat, thick=.06, axis='y'):
        """Giebeldreieck (Wandstück unter dem Dach). axis = Blickrichtung der Fläche ('y' vorn/hinten, 'x' seitlich)"""
        return self.poly([(-w / 2, 0), (w / 2, 0), (0, h)], thick, pos, mat, r=rot(z=90) if axis == 'x' else None)

    def mirror_x(self, other):
        """alle Flächen von `other` an X gespiegelt übernehmen (z. B. leg_r aus leg_l)"""
        for vs, mat, f, sm in other.faces:
            self.faces.append(([Vector((-v.x, v.y, v.z)) for v in reversed(vs)], mat, f, sm))
        return self


class Model:
    registry = []

    def __init__(self, name):
        self.name, self.parts = name, []
        self.rng = random.Random(zlib.crc32(name.encode()))   # reproduzierbar

    def part(self, name, pivot=(0, 0, 0)):
        for p in self.parts:
            if p.name == name: return p
        p = Part(self, name, pivot); self.parts.append(p); return p

    # -- fertigstellen --
    far = {}

    def _proportions(self, k=.80):
        """Menschen: Kopf samt Helm und Haar auf erwachsene Größe verkleinern. Gemessen wird ab dem Hals, damit nichts abreißt."""
        by = {p.name: p for p in self.parts}
        if "arm_l" not in by or "body" not in by: return
        y0, neck = by["arm_l"].pivot.y, by["arm_l"].pivot.z + .062; b = by["body"]
        def near(v): return v.z > neck and abs(v.y - y0) < .24 and (abs(v.x) < .2 or v.z > neck + .07)
        out = []
        for f in b.faces:
            vs = [Vector(v) for v in f[0]]; c = sum(vs, Vector()) / len(vs)
            if near(c): vs = [Vector((v.x * k, y0 + (v.y - y0) * k, neck + (v.z - neck) * k)) if v.z > neck else v for v in vs]
            out.append((vs,) + tuple(f[1:]))
        b.faces[:] = out

    def finish(self, ground=True, ao=True, ao_dist=.7, exclude_ao=()):
        self._proportions()
        baked = self._bake(ground, ao, ao_dist, exclude_ao)
        if LOD: Model.far[self.name] = baked; return self
        far = Model.far.pop(self.name, {}); parts = [p for p in self.parts if p.faces]
        blob = [b"IMPM", struct.pack("<II", 2, len(parts))]; tris = tf = 0
        for p in parts:
            V, I = baked[p.name]; FV, FI = far.get(p.name, ([], []))
            if len(FI) > .85 * len(I): FV, FI = [], []        # lohnt sich nicht: das Spiel nimmt dann überall die nahe Fassung
            nm = p.name.encode(); pv = p.pivot; blob.append(struct.pack("<B", len(nm)) + nm + struct.pack("<3f", pv.x, pv.z, -pv.y))
            for v, i in ((V, I), (FV, FI)): blob.append(struct.pack("<II", len(v), len(i))); blob += v; blob.append(struct.pack(f"<{len(i)}H", *i))
            tris += len(I) // 3; tf += len(FI or I) // 3
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, self.name + ".impm"), "wb") as fh: fh.write(b"".join(blob))
        self._to_blender(parts); self.tris = tris; Model.registry.append(self)
        print(f"  {self.name:28s} {len(parts):2d} Teile {tris:6d} Dreiecke, fern {tf:5d}", flush=True); return self

    def _bake(self, ground, ao, ao_dist, exclude_ao):
        parts = [p for p in self.parts if p.faces]; out = {}
        V, F = [], []
        for p in parts:
            if p.name in exclude_ao: continue
            for vs, *_ in p.faces:
                i = len(V); V += vs; F.append(tuple(range(i, i + len(vs))))
        if ground:
            i = len(V); s = 20; V += [Vector((-s, -s, -.002)), Vector((s, -s, -.002)), Vector((s, s, -.002)), Vector((-s, s, -.002))]; F.append((i, i + 1, i + 2, i + 3))
        tree = BVHTree.FromPolygons(V, F) if ao else None
        dirs = []
        for k in range(20):   # Fibonacci-Halbkugel, kosinusgewichtet
            u = (k + .5) / 20; phi = k * 2.399963; rr = math.sqrt(u); dirs.append((rr * math.cos(phi), rr * math.sin(phi), math.sqrt(1 - u)))
        cache = {}

        def occl(co, n):
            key = (round(co.x, 3), round(co.y, 3), round(co.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key in cache: return cache[key]
            t = n.orthogonal().normalized(); b = n.cross(t); o = co + n * .006; hit = 0.0
            for x, y, z in dirs:
                r = tree.ray_cast(o, t * x + b * y + n * z, ao_dist)
                if r[0] is not None: hit += 1 - .5 * r[3] / ao_dist
            cache[key] = v = max(.12, 1 - hit / len(dirs) * .95); return v

        if TRIM and tree:
            for p in parts:
                if p.name in ("door", "flag", "spin"): continue
                keep = []
                for face in p.faces:
                    vs = face[0]
                    if face[1].kind == SOIL: keep.append(face); continue
                    n = Vector((0, 0, 0)); c = sum(vs, Vector((0, 0, 0))) / len(vs)
                    for i in range(1, len(vs) - 1): n += (vs[i] - vs[0]).cross(vs[i + 1] - vs[0])
                    if n.length < 1e-10: continue
                    big = n.length > .05; n.normalize()
                    if n.z < -.95 or c.z < -.03: continue
                    t = n.orthogonal().normalized(); b = n.cross(t); seen = big
                    for q in [c] + [c + (v - c) * .82 for v in vs]:
                        if any(tree.ray_cast(q + n * .004, t * x + b * y + n * z, .30)[0] is None for x, y, z in dirs[::2]): seen = True; break
                    if seen: keep.append(face)
                p.faces = keep
        for p in parts:
            # weiche Normalen je Material über Positionen mitteln
            acc = {}
            def key(v): return (round(v.x, 4), round(v.y, 4), round(v.z, 4))
            data = []
            for idx, (vs, mat, f, sm) in enumerate(p.faces):
                n = Vector((0, 0, 0))
                for i in range(len(vs)):
                    a, b = vs[i], vs[(i + 1) % len(vs)]
                    n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
                if n.length < 1e-10: continue
                data.append((vs, mat, f, sm, n.normalized()))
                if sm:
                    for v in vs: acc.setdefault(key(v), []).append(n)
            verts, index, idxs = [], {}, []
            for vs, mat, f, sm, n in data:
                ids = []
                for v in vs:
                    nn = n
                    if sm:
                        s = Vector((0, 0, 0))
                        for m2 in acc[key(v)]:
                            if m2.normalized().dot(n) > .45: s += m2
                        if s.length > 1e-9: nn = s.normalized()
                    q = v - p.pivot; a = occl(v, nn) if ao and p.name not in exclude_ao else 1.0
                    c = [max(0, min(255, round(ch * f * 255))) for ch in mat.rgb]
                    rec = struct.pack("<6f4B2f", q.x, q.z, -q.y, nn.x, nn.z, -nn.y, *c, round(a * 255), float(mat.kind), 1.0 if mat.team else 0.0)
                    if rec not in index: index[rec] = len(verts); verts.append(rec)
                    ids.append(index[rec])
                for i in range(1, len(ids) - 1):
                    if len(set((ids[0], ids[i], ids[i + 1]))) == 3: idxs += [ids[0], ids[i], ids[i + 1]]
            assert len(verts) < 65536, f"{self.name}/{p.name}: zu viele Punkte ({len(verts)})"
            out[p.name] = (verts, idxs)
        return out

    def _to_blender(self, parts):
        """echte Blender-Objekte mit benannten Materialien (Teamfarbe = Material 'Team') – für Vorschau und .blend"""
        col = bpy.data.collections.new(self.name); bpy.context.scene.collection.children.link(col); self.collection = col
        root = bpy.data.objects.new(self.name, None); col.objects.link(root); self.root = root
        for p in parts:
            me = bpy.data.meshes.new(f"{self.name}.{p.name}"); V, F, mats, mi, cols = [], [], [], [], []
            for vs, mat, f, sm in p.faces:
                i = len(V); V += [tuple(v - p.pivot) for v in vs]; F.append(tuple(range(i, i + len(vs))))
                if mat.name not in mats: mats.append(mat.name)
                mi.append(mats.index(mat.name)); c = (.13, .32, .78) if mat.team else mat.rgb
                cols += [tuple((max(0, min(1, x * f))) for x in c) + (1,)] * len(vs)
                if mat.name not in bpy.data.materials:
                    bm_ = bpy.data.materials.new(mat.name); bm_.diffuse_color = (*mat.rgb, 1); bm_["kind"] = KIND_NAMES[mat.kind]; bm_["team"] = mat.team
            me.from_pydata(V, [], F)
            for n in mats: me.materials.append(bpy.data.materials[n])
            me.polygons.foreach_set("material_index", mi)
            at = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
            flat = [x for c in cols for x in c]; at.data.foreach_set("color_srgb", flat)
            ob = bpy.data.objects.new(f"{self.name}.{p.name}", me); ob.location = p.pivot; ob.parent = root; col.objects.link(ob)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); Model.registry.clear()


def preview(path, models=None, cols=6, cell=3.0, size=(1800, 1200)):
    """Kontaktbogen (Workbench, Vertexfarben, Cavity) zum Ansehen"""
    ms = models or Model.registry; sc = bpy.context.scene
    show = {m.name for m in ms}
    for m in Model.registry: m.collection.hide_render = m.name not in show
    rows = math.ceil(len(ms) / cols)
    for i, m in enumerate(ms): m.root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    pitch = 1.32
    for i, m in enumerate(ms):          # jedes Modell mittig in seine Zelle, große verkleinert
        pts = [o.matrix_world @ Vector(c) for o in m.collection.all_objects if o.type == 'MESH' for c in o.bound_box]
        w = max(max(p.x for p in pts) - min(p.x for p in pts), max(p.y for p in pts) - min(p.y for p in pts), .9 * (max(p.z for p in pts) - min(p.z for p in pts))) if pts else 1
        k = min(1.6, cell * .70 / max(.01, w)); m.root.scale = (k, k, k); m.root.rotation_euler = (0, 0, -.45)
        m.root.location = ((i % cols - (cols - 1) / 2) * cell, -(i // cols) * cell * pitch, -k * min((p.z for p in pts), default=0))
    cam = bpy.data.objects.get("PrevCam") or bpy.data.objects.new("PrevCam", bpy.data.cameras.new("PrevCam"))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; asp = size[0] / size[1]
    cam.data.ortho_scale = max(cols * cell * 1.02, (rows * cell * pitch * .66 + cell * .35) * asp)
    tgt = Vector((0, -(rows - 1) * cell * pitch / 2, cell * .3)); d = Vector((0, -1, .85)).normalized()
    cam.location = tgt + d * 60; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = 300; sc.camera = cam
    r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x, r.resolution_y = size; r.filepath = path; r.image_settings.file_format = 'PNG'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sh.shadow_intensity = .4
    sh.background_type = 'VIEWPORT'; sh.background_color = (.42, .47, .40); sh.use_world_space_lighting = False; sc.view_settings.exposure = .75; sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = '8'
    bpy.ops.render.render(write_still=True)
    for m in Model.registry: m.root.location = (0, 0, 0); m.root.scale = (1, 1, 1); m.root.rotation_euler = (0, 0, 0); m.collection.hide_render = False
