"""IMPERIA – Einheitenmodelle für Römer, Wikinger und Japaner.

Konventionen (siehe MODELLE.md): Front = -Y, x>0 ist die linke Seite der Figur.
Arme hängen in Ruhelage; Schwerter/Äxte/Werkzeuge zeigen nach vorn-unten und damit bei
gehobenem Arm (Drehung um X, negativ) nach vorn-oben. Speere stehen senkrecht.
"""
import math
from mathutils import Vector
from kit import (Model, Mat, rot, TEAM, TEAM_PLAIN, WOOD, WOOD_DARK, WOOD_LIGHT, STEEL, IRON, BRONZE, GOLD,
                 LEATHER, LINEN, SKIN_A, HAIR, STRAW, ROCKM, DARK, PLAIN, CLOTH, METAL, PLANKS, THATCH, TILES)

FACTIONS = ("roman", "viking", "japan")

SKIN_J = Mat("SkinJ", "#dcae80", SKIN_A.kind)
SKIN_V = Mat("SkinV", "#dda183", SKIN_A.kind)
BLOND = Mat("Blond", "#c99a4a", PLAIN)
RED_HAIR = Mat("RedHair", "#a4481f", PLAIN)
BLACK_HAIR = Mat("BlackHair", "#1d1a1c", PLAIN)
RED_LEATHER = Mat("RedLeather", "#96321f", PLAIN)
MAIL = Mat("Mail", "#767d85", METAL)
LACQUER = Mat("Lacquer", "#3b343c", METAL)
LACQUER_RED = Mat("LacquerRed", "#7e2620", PLAIN)
INDIGO = Mat("Indigo", "#2f3654", CLOTH)
WOOL = Mat("Wool", "#6e5d45", CLOTH)
WOOL_DARK = Mat("WoolDark", "#46403a", CLOTH)
FUR = Mat("Fur", "#8a7258", THATCH)
BEAR = Mat("Bear", "#4e3523", THATCH)
BEAR_L = Mat("BearLight", "#8b6a45", THATCH)
HIDE = Mat("Hide", "#9a7650", CLOTH)
ROPE = Mat("Rope", "#b39a66", THATCH)
BONE = Mat("Bone", "#e6ddc4", PLAIN)
SASH = Mat("SashWhite", "#e8e2d2", CLOTH)
EYE = DARK


def V(x, y, z):
    return Vector((x, y, z))


# ------------------------------------------------------------------ Formhelfer
def loft(p, secs, mat, seg=8, smooth=True, cap0=True, cap1=True, phase=0.0):
    """Schlauch mit elliptischen Querschnitten. secs = [(mitte, rx, rq)], rx quer (X), rq senkrecht dazu."""
    C = [Vector(s[0]) for s in secs]
    verts, faces = [], []
    for i, (_, rx, rq) in enumerate(secs):
        d = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()
        u = V(1, 0, 0)
        u = (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        for k in range(seg):
            t = 2 * math.pi * (k + .5) / seg + phase
            verts.append(C[i] + u * (math.cos(t) * rx) + w * (math.sin(t) * rq))
    for i in range(len(secs) - 1):
        a, b = i * seg, (i + 1) * seg
        for k in range(seg):
            j = (k + 1) % seg
            faces.append((a + k, a + j, b + j, b + k))
    if cap0:
        faces.append(tuple(reversed(range(seg))))
    if cap1:
        faces.append(tuple(range((len(secs) - 1) * seg, len(secs) * seg)))
    p.mesh(verts, faces, mat, smooth=smooth)


def joint(p, c, r, mat, squash=(1, 1, 1), seg=6, rings=4):
    p.ball(r, c, mat, seg=seg, rings=rings, squash=squash)


def shell(p, c, rx, ry, a0, a1, z0, z1, mat, flare=1.12, thick=.012, n=6, smooth=False):
    """gebogene Platte als Ringausschnitt; Winkel in Grad, 0 = vorn (-Y), +90 = +X."""
    verts, faces = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        sx, sy = math.sin(a), -math.cos(a)
        for z, k in ((z0, flare), (z1, 1.0)):
            for dr in (0.0, -thick):
                verts.append(V(c[0] + sx * (rx * k + dr), c[1] + sy * (ry * k + dr), z))
    for i in range(n):
        b, d = i * 4, (i + 1) * 4
        faces += [(b, d, d + 2, b + 2), (b + 3, d + 3, d + 1, b + 1), (b + 2, d + 2, d + 3, b + 3), (b + 1, d + 1, d, b)]
    faces += [(0, 2, 3, 1), (n * 4 + 1, n * 4 + 3, n * 4 + 2, n * 4)]
    p.mesh(verts, faces, mat, smooth=smooth)


def curved_shield(p, c, w, h, bulge, mat, thick=.022, nx=6):
    """rechteckig gewölbtes Schild, Vorderseite -Y; c = Mitte der vordersten Linie"""
    verts, faces = [], []
    for i in range(nx + 1):
        u = -1 + 2 * i / nx
        x, y = c[0] + u * w / 2, c[1] + bulge * u * u
        for dz in (-h / 2, h / 2):
            verts += [V(x, y, c[2] + dz), V(x, y + thick, c[2] + dz)]
    for i in range(nx):
        b, d = i * 4, (i + 1) * 4
        faces += [(b, d, d + 2, b + 2), (b + 3, d + 3, d + 1, b + 1), (b + 2, d + 2, d + 3, b + 3), (b + 1, d + 1, d, b)]
    faces += [(0, 2, 3, 1), (nx * 4 + 1, nx * 4 + 3, nx * 4 + 2, nx * 4)]
    p.mesh(verts, faces, mat)


def disc(p, c, r, t, mat, seg=12, sx=1.0, sz=1.0, bevel=0.0):
    """Scheibe mit Achse Y"""
    with p.at(c, None, (sx, 1, sz)):
        p.cyl(r, r, t, (0, 0, 0), mat, seg=seg, r=rot(x=90), smooth=False, bevel=bevel)


def round_shield(p, c, r, boss=IRON, stripes=True, tilt=0):
    with p.at(c, rot(x=tilt)):
        disc(p, (0, 0, 0), r, .022, WOOD_DARK, seg=12)
        disc(p, (0, -.012, 0), r * .84, .008, TEAM_PLAIN, seg=12)
        if stripes:
            p.box((r * .26, .007, r * 1.62), (0, -.0175, 0), LINEN)
            p.box((r * 1.62, .007, r * .26), (0, -.0185, 0), LINEN)
        p.ball(r * .27, (0, -.02, 0), boss, seg=8, rings=5, squash=(1, .7, 1))


def blade(p, hand, d, length, width, mat=STEEL, guard=BRONZE, grip=LEATHER, curve=0.0, tip=.05, thick=.012):
    """Schwert: hand = Griffmitte, d = Richtung (y,z); Klingenfläche liegt in der Y/Z-Ebene (breit sichtbar von der Seite und oben)"""
    d = V(0, d[0], d[1]).normalized()
    n = V(0, -d.z, d.y)           # senkrecht zu d in der Y/Z-Ebene
    if n.z < 0:
        n = -n
    h = Vector(hand)
    p.tube([h - d * .045, h + d * .025], .013, grip, seg=6)
    p.ball(.019, h - d * .052, guard, seg=6, rings=4)
    g = h + d * .032
    p.tube([g - n * .038, g + n * .038], .011, guard, seg=5)
    pts_a, pts_b = [], []
    steps = 3 if curve else 1
    for i in range(steps + 1):
        t = i / steps
        c = g + d * (length * t) + n * (curve * t * t)
        pts_a.append(c + n * width / 2)
        pts_b.append(c - n * width / 2)
    end = g + d * (length + tip) + n * (curve * 1.25)
    outline = pts_a + [end] + list(reversed(pts_b))
    k = len(outline)
    x = V(thick / 2, 0, 0)
    verts = [q + x for q in outline] + [q - x for q in outline]
    faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
    faces += [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    p.mesh(verts, faces, mat)


def axe(p, hand, d=(-1, -.65), length=.19, head=.085, double=False, haft=WOOD_LIGHT, metal=STEEL):
    d = V(0, d[0], d[1]).normalized()
    n = V(0, -d.z, d.y)
    if n.z < 0:
        n = -n
    h = Vector(hand)
    p.tube([h - d * .06, h + d * length], .013, haft, seg=6)
    e = h + d * (length - .03)
    for s in ((-1,) if not double else (-1, 1)):
        outline = [e + d * .02, e - d * .022, e + n * s * head - d * .048, e + n * s * head * 1.18, e + n * s * head + d * .05]
        x = V(.011, 0, 0)
        k = len(outline)
        verts = [q + x for q in outline] + [q - x for q in outline]
        faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
        faces += [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
        p.mesh(verts, faces, metal)
    p.tube([e - d * .028, e + d * .026], .019, IRON, seg=6)


def spear(p, x, y, top=1.02, head=.12, head_w=.032, shaft=WOOD_LIGHT, tassel=None, collar=IRON):
    p.tube([(x, y, .03), (x, y, top - head)], .0125, shaft, seg=6)
    z = top - head
    loft(p, [((x, y, z - .01), .014, .014), ((x, y, z + head * .3), head_w, .012), ((x, y, top + .02), .002, .002)],
         STEEL, seg=6, smooth=False)
    p.cyl(.018, .018, .035, (x, y, z - .02), collar, seg=6)
    if tassel:
        p.cyl(.036, .012, .06, (x, y, z - .065), tassel, seg=7)


def bow(p, hand, upper=.21, lower=.21, depth=.085, mat=WOOD, wrap=LEATHER, tilt=36, recurve=0.0, rad=.018, splay=.75):
    """Bogen: liegt in Ruhelage längs Y (vorderes Ende = späteres oberes Ende), Sehne oberhalb des Griffs."""
    h = Vector(hand)
    a = math.radians(tilt)
    d = V(splay, -math.cos(a), math.sin(a)).normalized()   # zum vorderen (oberen) Ende
    n = V(0, math.sin(a), math.cos(a))       # zur Sehne
    pts, rads = [], []
    for t in (-1, -.72, -.4, 0, .4, .72, 1):
        l = upper if t > 0 else lower
        bend = depth * abs(t) ** 1.7 - (recurve if abs(t) == 1 else 0)
        pts.append(h + d * (t * l) + n * bend)
        rads.append(rad * (1 - .45 * abs(t)))
    p.tube(pts, rads, mat, seg=6)
    p.tube([h - d * .035, h + d * .035], rad * 1.35, wrap, seg=6)
    p.tube([pts[0], h + n * (depth + .012), pts[-1]], .0042, BONE, seg=3)


def quiver(p, base, top, mat=LEATHER, fletch=LINEN, band=TEAM_PLAIN):
    a, b = Vector(base), Vector(top)
    d = (b - a).normalized()
    p.tube([a, b], [.032, .042], mat, seg=7)
    p.tube([b - d * .05, b - d * .02], .046, band, seg=7)
    for i, (dx, dy) in enumerate(((-.022, 0), (.022, .006), (0, -.02), (.004, .022))):
        o = V(dx, dy, 0)
        e = b + d * (.075 + .008 * (i % 2)) + o
        p.tube([b + o * .5, e], .0055, WOOD_LIGHT, seg=4)
        p.tube([e - d * .035, e + d * .018], [.02, .004], fletch if i % 2 else band, seg=4, smooth=False)


# ------------------------------------------------------------------ Körper
class Look:
    """Kleidung der Grundfigur"""

    def __init__(self, skin, tunic, thigh, shin, foot, upper, fore, hand=None, legstyle="bare", belt=LEATHER):
        self.skin, self.tunic, self.thigh, self.shin, self.foot = skin, tunic, thigh, shin, foot
        self.upper, self.fore, self.hand, self.legstyle, self.belt = upper, fore, hand or skin, legstyle, belt


def legs(m, L, bulk=1.0):
    for side, s in (("leg_l", 1), ("leg_r", -1)):
        x = .058 * s
        p = m.part(side, pivot=(x, 0, .36))
        joint(p, (x, 0, .36), .042 * bulk, L.tunic if L.legstyle == "sandal" else L.thigh, seg=6)
        knee = V(x * 1.08, -.012, .20)
        ankle = V(x * 1.12, .006, .055)
        if L.legstyle == "hakama":
            loft(p, [((x, 0, .37), .05, .052), ((x * 1.1, -.008, .25), .058, .062), ((x * 1.15, -.006, .15), .064, .068),
                     (((x * 1.14), .002, .12), .046, .048)], L.thigh, seg=8)
            p.tube([(x * 1.13, .004, .135), ankle], [.037, .027], L.shin, seg=7)
        else:
            if L.legstyle == "sandal":
                p.tube([(x, 0, .37), (x * 1.04, -.006, .285)], [.043 * bulk, .043 * bulk], L.tunic, seg=6)
                p.tube([(x * 1.04, -.006, .29), knee], [.041 * bulk, .032 * bulk], L.thigh, seg=6)
            else:
                p.tube([(x, 0, .37), (x * 1.04, -.006, .29), knee], [.048 * bulk, .045 * bulk, .032 * bulk], L.thigh, seg=6)
            joint(p, knee, .033 * bulk, L.thigh if L.legstyle == "trousers" else L.skin, seg=6, rings=4)
            p.tube([knee, (x * 1.11, .012, .14), ankle], [.031 * bulk, .038 * bulk, .024], L.shin, seg=6)
        # Schuh mit Spitze nach -Y
        fx = x * 1.14
        loft(p, [((fx, .038, .032), .027, .028), ((fx, -.01, .034), .034, .032), ((fx, -.07, .02), .028, .018)],
             L.foot, seg=5)
        if L.legstyle == "sandal":
            for z, r in ((.085, .034), (.12, .040)):
                p.cyl(r - .003, r, .013, (x * 1.11, .01, z), L.foot, seg=6, caps=False)
        elif L.legstyle == "trousers":
            p.cyl(.036, .044, .03, (fx, .006, .098), FUR, seg=6, smooth=False)


def arm(m, side, L, o=V(0, 0, 0), bulk=1.0, sx=.132, out=.026, fwd=.024):
    """baut einen Arm, gibt (Teil, Handposition) zurück"""
    s = 1 if side == "arm_l" else -1
    sh = V(sx * s, 0, .545) + o
    p = m.part(side, pivot=sh)
    el = sh + V(out * s, .006, -.11)
    ha = el + V(.004 * s, -fwd - .012, -.098)
    joint(p, sh, .042 * bulk, L.upper)
    p.tube([sh, sh.lerp(el, .45), el], [.041 * bulk, .037 * bulk, .029 * bulk], L.upper, seg=6)
    joint(p, el, .03 * bulk, L.fore if L.fore is not L.skin else L.skin, seg=5, rings=3)
    p.tube([el, el.lerp(ha, .35), ha], [.029 * bulk, .033 * bulk, .022], L.fore, seg=6)
    joint(p, ha + V(0, -.004, -.008), .033, L.hand, squash=(.92, 1.05, 1.05), seg=6, rings=4)
    return p, ha + V(0, -.004, -.008)


def torso(p, L, o=V(0, 0, 0), bulk=1.0, skirt=True, hem=.275, flare=1.0, belt=True, core=True):
    w = bulk
    if core:
        loft(p, [(V(0, .002, .335) + o, .082 * w, .058), (V(0, 0, .385) + o, .075 * w, .053),
                 (V(0, 0, .42) + o, .07 * w, .05), (V(0, -.004, .485) + o, .097 * w, .066 * w),
                 (V(0, -.002, .535) + o, .115 * w, .065 * w), (V(0, .002, .575) + o, .085 * w, .048),
                 (V(0, .002, .595) + o, .036, .032)], L.tunic, seg=8)
    p.tube([V(0, .004, .57) + o, V(0, -.002, .625) + o], [.036, .032], L.skin, seg=7)
    if skirt:
        loft(p, [(V(0, 0, hem) + o, .113 * w * flare, .082 * flare), (V(0, 0, .33) + o, .096 * w, .07),
                 (V(0, 0, .40) + o, .074 * w, .053)], L.tunic, seg=8, cap0=False, cap1=False)
        loft(p, [(V(0, 0, hem + .003) + o, .106 * w * flare, .076 * flare), (V(0, 0, .37) + o, .07 * w, .05)],
             L.tunic, seg=8, cap0=False, cap1=False)
    if belt:
        loft(p, [(V(0, 0, .378) + o, .081 * w, .059), (V(0, 0, .415) + o, .076 * w, .056)], L.belt, seg=8)
        p.box((.032, .012, .03), V(0, -.06, .396) + o, BRONZE)


HC = V(0, -.006, .678)    # Kopfmitte


def head(p, L, o=V(0, 0, 0), hair=HAIR, beard=None, hairstyle="short"):
    c = HC + o
    loft(p, [(c + V(0, -.012, -.082), .034, .032), (c + V(0, -.006, -.05), .064, .064), (c + V(0, 0, 0), .078, .08),
             (c + V(0, .004, .048), .071, .076), (c + V(0, .006, .078), .036, .042)], L.skin, seg=8)
    # Nase, Augen, Brauen
    n = c + V(0, -.078, -.006)
    p.mesh([n + V(-.014, 0, -.018), n + V(.014, 0, -.018), n + V(0, -.02, -.014), n + V(0, .004, .024)],
           [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], L.skin)
    for s in (1, -1):
        p.box((.017, .01, .014), c + V(.029 * s, -.0755, .008), EYE)
        p.box((.032, .012, .009), c + V(.029 * s, -.076, .025), hair)
        p.ball(.016, c + V(.078 * s, .004, -.006), L.skin, seg=5, rings=3, squash=(.6, 1, 1.2))
    if hairstyle != "none":
        p.ball(.085, c + V(0, .016, .012), hair, seg=7, rings=5, squash=(.99, .96, .94))
    if hairstyle == "long":
        loft(p, [(c + V(0, .05, .0), .075, .04), (c + V(0, .065, -.075), .075, .03), (c + V(0, .07, -.12), .045, .016)],
             hair, seg=7)
    if hairstyle == "topknot":
        p.tube([c + V(0, .03, .085), c + V(0, .052, .13), c + V(0, .02, .15)], [.02, .022, .012], hair, seg=6)
    if beard:
        loft(p, [(c + V(0, -.046, -.032), .066, .034), (c + V(0, -.062, -.07), .056, .03),
                 (c + V(0, -.064, -.125), .016, .012)], beard, seg=8, smooth=False)
        for s in (1, -1):
            p.tube([c + V(0, -.084, -.026), c + V(.035 * s, -.08, -.04), c + V(.048 * s, -.066, -.07)],
                   [.011, .011, .004], beard, seg=4)


def mouth_band(p, o, mat):
    p.box((.038, .01, .009), HC + o + V(0, -.072, -.038), mat)


# ------------------------------------------------------------------ Kopfbedeckungen
def dome(p, c, rx, ry, h, mat, seg=8, low=0.0):
    loft(p, [(c + V(0, 0, -low), rx, ry), (c + V(0, 0, h * .42), rx * .93, ry * .93),
             (c + V(0, 0, h * .76), rx * .68, ry * .68), (c + V(0, 0, h), rx * .2, ry * .2)], mat, seg=seg)


def helmet_roman(p, o, mat=STEEL, crest="long", cheek=True, trim=BRONZE):
    c = HC + o
    b = c + V(0, .004, .026)
    dome(p, b, .09, .094, .08, mat)
    loft(p, [(b + V(0, 0, -.008), .093, .097), (b + V(0, 0, .012), .092, .096)], trim, seg=8, cap0=False, cap1=False)
    shell(p, (0, b.y), .092, .096, 100, 260, b.z - .062, b.z + .004, mat, flare=1.22)
    if cheek:
        for s in (1, -1):
            shell(p, (0, c.y), .086, .09, 50 * s, 82 * s, c.z - .06, c.z + .03, mat, flare=.9, n=2)
    top = b.z + .078
    if crest == "long":      # Busch von vorn nach hinten
        p.box((.022, .1, .022), (0, b.y, top + .004), trim)
        outline = [(-.105, -.01), (-.082, .058), (-.03, .09), (.035, .088), (.09, .052), (.112, -.035), (.08, -.02), (.02, .012), (-.05, .012)]
        with p.at((0, b.y, top), rot(z=90)):
            p.poly(outline, .042, (0, 0, 0), TEAM)
    elif crest == "trans":   # Querbusch (Offiziershelm)
        p.box((.1, .022, .022), (0, b.y, top + .004), trim)
        outline = [(-.125, -.02), (-.105, .056), (-.055, .09), (0, .1), (.055, .09), (.105, .056), (.125, -.02), (.055, .012), (-.055, .012)]
        p.poly(outline, .044, (0, b.y, top), TEAM)
    elif crest == "plume":
        p.cyl(.012, .012, .03, (0, b.y, top + .01), trim, seg=6)
        p.tube([(0, b.y, top + .02), (0, b.y + .01, top + .075), (0, b.y + .06, top + .085), (0, b.y + .11, top + .03)],
               [.02, .038, .032, .008], TEAM, seg=7)


def helmet_viking(p, o, mat=IRON, trim=STEEL, mail=False, wings=False):
    c = HC + o
    b = c + V(0, .004, .024)
    loft(p, [(b, .09, .094), (b + V(0, 0, .04), .08, .084), (b + V(0, 0, .078), .048, .052), (b + V(0, 0, .112), .006, .006)],
         mat, seg=8)
    loft(p, [(b + V(0, 0, -.008), .093, .097), (b + V(0, 0, .016), .0915, .0955)], trim, seg=8, cap0=False, cap1=False)
    p.tube([b + V(0, -.096, .012), b + V(0, -.07, .06), b + V(0, 0, .108), b + V(0, .07, .06), b + V(0, .096, .012)],
           .009, trim, seg=4)
    p.box((.022, .016, .075), b + V(0, -.096, -.03), trim, bevel=.004)
    if mail:
        shell(p, (0, b.y), .092, .096, 75, 285, b.z - .1, b.z, MAIL, flare=1.1)


def jingasa(p, o, mat=STRAW, mon=True):
    c = HC + o + V(0, .004, .048)
    loft(p, [(c, .152, .152), (c + V(0, 0, .03), .11, .11), (c + V(0, 0, .066), .04, .04), (c + V(0, 0, .085), .012, .012)],
         mat, seg=12, smooth=False)
    loft(p, [(c + V(0, 0, -.008), .148, .148), (c + V(0, 0, .004), .156, .156)], LACQUER, seg=12, smooth=False, cap0=False, cap1=False)
    p.ball(.018, c + V(0, 0, .09), LACQUER_RED, seg=6, rings=4)
    if mon:
        loft(p, [(c + V(0, 0, .026), .121, .121), (c + V(0, 0, .046), .082, .082)], TEAM_PLAIN, seg=12, smooth=False,
             cap0=False, cap1=False)
    p.tube([c + V(.085, -.035, -.004), HC + o + V(.035, -.075, -.075), HC + o + V(0, -.07, -.095),
            HC + o + V(-.035, -.075, -.075), c + V(-.085, -.035, -.004)], .006, LINEN, seg=4)


def kabuto(p, o, horns=True, menpo=True, mat=LACQUER):
    c = HC + o
    b = c + V(0, .004, .026)
    dome(p, b, .094, .098, .088, mat)
    p.ball(.016, b + V(0, 0, .09), GOLD, seg=6, rings=4)
    loft(p, [(b + V(0, 0, -.008), .097, .101), (b + V(0, 0, .012), .096, .1)], GOLD, seg=8, cap0=False, cap1=False)
    # Nackenschutz in zwei Stufen
    shell(p, (0, b.y), .112, .116, 80, 280, b.z - .048, b.z + .006, mat, flare=1.25, n=8)
    shell(p, (0, b.y), .132, .136, 88, 272, b.z - .086, b.z - .042, TEAM, flare=1.18, n=8)
    for s in (1, -1):        # Fukigaeshi
        p.box((.012, .045, .05), b + V(.108 * s, -.048, -.012), LACQUER_RED, r=rot(z=-28 * s), bevel=.004)
    # Stirnplatte
    p.box((.09, .016, .03), b + V(0, -.1, .02), LACQUER_RED, bevel=.005)
    if horns:
        for s in (1, -1):
            outline = [(.008 * s, 0), (.03 * s, .0), (.075 * s, .06), (.115 * s, .155), (.078 * s, .13), (.052 * s, .075)]
            p.poly(outline, .012, b + V(0, -.108, .022), GOLD)
        disc(p, b + V(0, -.114, .038), .024, .01, GOLD, seg=8)
    if menpo:
        loft(p, [(c + V(0, -.074, -.028), .056, .018), (c + V(0, -.068, -.056), .048, .022), (c + V(0, -.04, -.082), .024, .02)],
             LACQUER_RED, seg=8, smooth=False)
        p.box((.05, .012, .01), c + V(0, -.093, -.045), BONE)


def hood(p, o, mat, liri=True):
    c = HC + o
    b = c + V(0, .016, .0)
    loft(p, [(b + V(0, .012, -.07), .09, .07), (b + V(0, .008, .0), .096, .09), (b + V(0, .006, .06), .078, .074),
             (b + V(0, .02, .1), .03, .03)], mat, seg=8, cap0=False)
    shell(p, (0, c.y + .008), .094, .096, -62, 62, c.z + .036, c.z + .06, mat, flare=1.02, thick=.02, n=5)
    loft(p, [(V(0, 0, .535) + o, .135, .09), (V(0, .006, .575) + o, .09, .065), (V(0, .006, .605) + o, .05, .045)],
         mat, seg=8, cap0=False)
    if liri:
        p.tube([b + V(0, .06, .07), b + V(0, .14, .02), b + V(0, .16, -.07)], [.032, .018, .004], mat, seg=6)


def fur_collar(p, o, mat=FUR, rx=.128, ry=.082):
    n = 7
    for i in range(n):
        a = 2 * math.pi * i / n
        c = V(math.sin(a) * rx * .82, -math.cos(a) * ry * .85 + .006, .562 - (.01 if abs(math.sin(a)) > .7 else 0)) + o
        p.rock(.048, c, mat, squash=(1.05, .95, .72), rough=.45, sub=1)


def cape(p, o, mat, z0=.2, z1=.565, w=.12, y=.085):
    nx = 4
    verts, faces = [], []
    rows = ((z1, .8, y - .02), ((z0 + z1) / 2, 1.0, y + .025), (z0, 1.18, y + .05))
    for z, k, yy in rows:
        for i in range(nx + 1):
            u = -1 + 2 * i / nx
            q = V(u * w * k, yy - .045 * u * u + (.012 if i % 2 else 0), z) + o
            verts += [q, q + V(0, .014, 0)]
    R = (nx + 1) * 2
    for j in range(2):
        for i in range(nx):
            a, b = j * R + i * 2, (j + 1) * R + i * 2
            faces += [(a + 1, a + 3, b + 3, b + 1), (b, b + 2, a + 2, a)]
        faces += [(j * R, (j + 1) * R, (j + 1) * R + 1, j * R + 1),
                  (j * R + 2 * nx + 1, (j + 1) * R + 2 * nx + 1, (j + 1) * R + 2 * nx, j * R + 2 * nx)]
    for i in range(nx):
        for j, fl in ((0, False), (2, True)):
            a = j * R + i * 2
            f = (a, a + 1, a + 3, a + 2)
            faces.append(tuple(reversed(f)) if fl else f)
    p.mesh(verts, faces, mat)


# ------------------------------------------------------------------ Rüstungen
def segmentata(p, o, mat=STEEL):
    for z0, z1, rx, ry in ((.41, .447, .086, .066), (.447, .484, .1, .074), (.484, .53, .12, .08)):
        loft(p, [(V(0, -.003, z0) + o, rx + .006, ry + .004), (V(0, -.003, z1 - .006) + o, rx, ry)], mat, seg=8,
             smooth=False, cap0=True, cap1=True)
    loft(p, [(V(0, 0, .525) + o, .122, .076), (V(0, .002, .575) + o, .093, .056), (V(0, .002, .592) + o, .048, .042)],
         mat, seg=8, smooth=False)


def pteruges(p, o, mat=RED_LEATHER, n=9, tip=BRONZE):
    for i in range(n):
        a = -180 + 360 * (i + .5) / n
        shell(p, (0, o.y), .092, .067, a - 16, a + 16, .29 + o.z, .39 + o.z, mat, flare=1.27, n=1)
        shell(p, (0, o.y), .12, .087, a - 12, a + 12, .29 + o.z, .303 + o.z, tip, flare=1.01, n=1)


def shoulder_guards(arm_part, side, o, mat, sx=.142, trim=None, up=.0):
    s = 1 if side == "arm_l" else -1
    c = V(sx * s, 0, .557 + up) + o
    for i, (r, dz, dx) in enumerate(((.056, 0, 0), (.051, -.038, .014))):
        loft(arm_part, [(c + V(dx * s, 0, dz - .022), r, r * 1.02), (c + V(dx * s * .5, 0, dz + .006), r * .82, r * .85),
                        (c + V(0, 0, dz + .022), r * .3, r * .3)], mat if i % 2 == 0 or not trim else trim, seg=7, smooth=False, cap0=False)


def mail_shirt(p, o, bulk=1.0, hem=.285):
    loft(p, [(V(0, 0, hem) + o, .117 * bulk, .086), (V(0, 0, .36) + o, .09 * bulk, .066), (V(0, 0, .42) + o, .077 * bulk, .057),
             (V(0, -.004, .485) + o, .103 * bulk, .072), (V(0, -.002, .535) + o, .12 * bulk, .071),
             (V(0, .002, .578) + o, .088 * bulk, .052)], MAIL, seg=8, smooth=False, cap0=False)
    loft(p, [(V(0, 0, hem - .006) + o, .12 * bulk, .089), (V(0, 0, hem + .022) + o, .112 * bulk, .082)], TEAM, seg=8,
         cap0=False, cap1=False)
    loft(p, [(V(0, 0, .378) + o, .092 * bulk, .068), (V(0, 0, .415) + o, .083 * bulk, .062)], LEATHER, seg=8)
    p.box((.036, .014, .032), V(0, -.07, .396) + o, BRONZE, bevel=.004)


def do_armor(p, o, plate=LACQUER, lace=TEAM, hem=.285):
    loft(p, [(V(0, 0, .40) + o, .087, .065), (V(0, -.004, .485) + o, .111, .079), (V(0, -.003, .535) + o, .123, .075),
             (V(0, 0, .558) + o, .112, .066)], plate, seg=8, smooth=False)
    for z, rx, ry in ((.425, .097, .072), (.463, .108, .079), (.502, .118, .082)):
        loft(p, [(V(0, -.004, z) + o, rx, ry), (V(0, -.004, z + .016) + o, rx + .003, ry + .001)], lace, seg=8, smooth=False,
             cap0=False, cap1=False)
    for s in (1, -1):
        p.tube([V(.06 * s, -.066, .54) + o, V(.062 * s, -.03, .592) + o, V(.062 * s, .04, .584) + o], .016, lace, seg=5)
    loft(p, [(V(0, 0, .378) + o, .093, .07), (V(0, 0, .41) + o, .09, .068)], SASH, seg=8)
    # Kusazuri
    for a in (-135, -68, 0, 68, 135, 180):
        shell(p, (0, o.y), .097, .073, a - 27, a + 27, hem + o.z, .385 + o.z, plate, flare=1.28, n=2)
        shell(p, (0, o.y), .12, .09, a - 27, a + 27, hem + .014 + o.z, hem + .032 + o.z, lace, flare=1.04, n=2)


def sode(arm_part, side, o, sx=.142, big=1.0):
    s = 1 if side == "arm_l" else -1
    x = (sx + .042) * s
    for i in range(3):
        z = .572 - i * .037
        arm_part.box((.018, .105 * big, .036), V(x + .006 * i * s, 0, z) + o, LACQUER, r=rot(y=-14 * s), bevel=.004)
        arm_part.box((.02, .108 * big, .009), V(x + (.006 * i + .002) * s, 0, z - .017) + o, TEAM, r=rot(y=-14 * s))
    arm_part.tube([V(sx * s, 0, .585) + o, V(x, 0, .59) + o], .014, LACQUER, seg=5)


def sashimono(p, o, y=.09, top=1.04, w=.15, h=.26):
    p.tube([V(0, y, .40) + o, V(0, y + .015, top) + o], .008, WOOD_DARK, seg=5)
    p.tube([V(-.008, y + .015, top) + o, V(w, y + .015, top) + o], .006, WOOD_DARK, seg=4)
    p.box((w - .012, .014, h), V(w / 2 + .004, y + .015, top - h / 2 - .006) + o, TEAM)
    for dy in (-.0085, .0085):
        disc(p, V(w / 2 + .004, y + .015 + dy, top - h * .45) + o, .043, .005, SASH, seg=8)
    p.ball(.016, V(0, y + .016, top + .012) + o, GOLD, seg=6, rings=4)


# ------------------------------------------------------------------ Fußvolk
def looks(f):
    if f == "mongol":
        import riders
        return riders.look()
    if f == "aztec":
        import warriors
        return warriors.look()
    if f == "roman":
        return Look(SKIN_A, TEAM, SKIN_A, SKIN_A, LEATHER, TEAM, SKIN_A, legstyle="sandal", belt=RED_LEATHER)
    if f == "viking":
        return Look(SKIN_V, TEAM, WOOL, WOOL_DARK, LEATHER, TEAM, LEATHER, legstyle="trousers")
    return Look(SKIN_J, TEAM, INDIGO, LINEN, STRAW, TEAM, SKIN_J, legstyle="hakama", belt=SASH)


TOOLS = ("tool_axe", "tool_pick", "tool_hoe", "tool_hammer", "tool_spear", "carry")


def villager(name):
    f = name.split("_")[0]
    m = Model(name)
    L = looks(f)
    if f == "japan":
        L.upper, L.fore = TEAM, SKIN_J
    b = m.part("body", pivot=(0, 0, .36))
    legs(m, L)
    torso(b, L)
    if f == "roman":
        head(b, L, hair=HAIR)
        c = HC
        dome(b, c + V(0, .008, .04), .09, .093, .058, LEATHER)          # Filzkappe (Pilleus)
        loft(b, [(c + V(0, .008, .03), .094, .097), (c + V(0, .008, .052), .092, .095)], RED_LEATHER, seg=8, cap0=False, cap1=False)
        b.tube([(-.09, -.035, .565), (0, -.075, .49), (.078, -.062, .41)], .014, LINEN, seg=5)
    elif f == "viking":
        head(b, L, hair=BLOND, beard=BLOND, hairstyle="long")
        dome(b, HC + V(0, .006, .032), .092, .096, .074, WOOL)
        loft(b, [(HC + V(0, .006, .022), .098, .102), (HC + V(0, .006, .05), .096, .1)], FUR, seg=8, cap0=False, cap1=False, smooth=False)
        fur_collar(b, V(0, 0, -.004), rx=.11, ry=.072)
    elif f == "mongol":
        import riders
        riders.villager_body(b, L)
    elif f == "aztec":
        import warriors
        warriors.villager_body(b, L)
    else:
        head(b, L, hair=BLACK_HAIR, hairstyle="topknot")
        loft(b, [(HC + V(0, .01, .032), .086, .09), (HC + V(0, .01, .058), .08, .084)], TEAM_PLAIN, seg=8, cap0=False, cap1=False)
        for s in (1, -1):
            b.tube([HC + V(.01 * s, .095, .04), HC + V(.04 * s, .13, -.01)], [.012, .006], TEAM_PLAIN, seg=4)
        for s in (1, -1):    # Kragen des Arbeitsgewands
            b.tube([(.04 * s, -.038, .59), (-.014 * s, -.07, .48), (-.04 * s, -.06, .41)], .012, INDIGO, seg=4)
    al, _ = arm(m, "arm_l", L)
    ar, hand = arm(m, "arm_r", L)
    piv = ar.pivot
    x, y, z = hand

    if name.endswith("_militia"):      # bewaffneter Dorfbewohner: Kampfbeil oder Speer, Holzschild, Lederwams
        loft(b, [((0, 0, .385), .098, .074), ((0, 0, .47), .108, .08), ((0, 0, .555), .112, .076)], LEATHER, seg=8, cap0=False, cap1=False)
        b.tube([(-.1, -.03, .56), (0, -.09, .47), (.09, -.07, .39)], .02, TEAM_PLAIN, seg=5)
        if f != "aztec": dome(b, HC + V(0, .006, .036), .1, .104, .08, IRON if f != "japan" else LACQUER)
        round_shield(al, V(-hand.x, hand.y, hand.z) + V(.042, -.056, .062), .14)
        if f == "japan": spear(ar, x - .012, y - .012, top=.98, head=.12, head_w=.03)
        elif f == "aztec": warriors.macana(ar, hand, L=.24)
        else: axe(ar, hand, d=(-1, -.65), length=.24, head=.1, metal=STEEL)
        return m.finish()

    t = m.part("tool_axe", pivot=piv)
    axe(t, hand, d=(-1, -.6), length=.2, head=.082, metal=STEEL)

    t = m.part("tool_pick", pivot=piv)
    d = V(0, -1, -.6).normalized()
    n = V(0, -d.z, d.y)
    if n.z < 0:
        n = -n
    t.tube([hand - d * .06, hand + d * .2], .013, WOOD, seg=6)
    e = hand + d * .18
    t.tube([e - n * .11 - d * .045, e - n * .055 - d * .008, e, e + n * .055 - d * .008, e + n * .11 - d * .045],
           [.004, .016, .024, .016, .004], IRON, seg=5, smooth=False)

    t = m.part("tool_hoe", pivot=piv)
    d = V(0, -1, -.62).normalized()
    n = V(0, -d.z, d.y)
    if n.z < 0:
        n = -n
    t.tube([hand - d * .08, hand + d * .23], .012, WOOD_LIGHT, seg=6)
    e = hand + d * .225
    t.box((.095, .018, .085), e - n * .035, IRON, r=rot(x=math.degrees(math.atan2(d.z, d.y)) - 90 + 180), bevel=.004)
    t.tube([e - d * .025, e + d * .02], .019, IRON, seg=6)

    t = m.part("tool_hammer", pivot=piv)
    d = V(0, -1, -.6).normalized()
    n = V(0, -d.z, d.y)
    if n.z < 0:
        n = -n
    t.tube([hand - d * .05, hand + d * .15], .013, WOOD_LIGHT, seg=6)
    e = hand + d * .15
    t.tube([e - n * .058, e + n * .058], .033, WOOD_DARK if f != "roman" else IRON, seg=8, smooth=False)
    for s in (1, -1):
        t.tube([e + n * (.045 * s), e + n * (.064 * s)], .036, IRON, seg=8, smooth=False)

    t = m.part("tool_spear", pivot=piv)
    spear(t, x - .012, y - .012, top=.92, head=.1, head_w=.028)

    cr = m.part("carry", pivot=(0, .07, .5))
    loft(cr, [((0, .128, .36), .06, .048), ((0, .145, .45), .085, .065), ((0, .15, .545), .098, .074)], ROPE, seg=7, smooth=False)
    loft(cr, [((0, .15, .53), .104, .08), ((0, .15, .555), .106, .082)], WOOD_DARK, seg=7, smooth=False, cap0=False, cap1=False)
    loft(cr, [((0, .143, .43), .086, .067), ((0, .144, .448), .089, .069)], WOOD_DARK, seg=7, smooth=False, cap0=False, cap1=False)
    for i, (dx, dy, mat) in enumerate(((-.045, -.01, LINEN), (.04, .012, WOOD), (.0, -.015, STRAW))):
        cr.rock(.052, (dx, .15 + dy, .567 + .008 * i), mat, squash=(1, .95, .8), rough=.3, sub=1)
    for dx in (-.028, .03):
        cr.tube([(dx, .12, .52), (dx * 1.8, .19, .65)], .017, WOOD_LIGHT, seg=6)
    for s in (1, -1):
        cr.tube([(.055 * s, .09, .46), (.075 * s, .055, .575), (.066 * s, -.058, .535), (.055 * s, -.056, .43)], .009, LEATHER, seg=3)
    return m.finish(exclude_ao=TOOLS)


def spearman(name):
    f = name.split("_")[0]
    m = Model(name)
    L = looks(f)
    b = m.part("body", pivot=(0, 0, .36))
    if f == "japan":
        L.upper = INDIGO
        L.fore = LACQUER
    legs(m, L)
    torso(b, L, skirt=f != "japan", belt=f == "viking", core=f == "viking")
    al, hl = arm(m, "arm_l", L)
    ar, hr = arm(m, "arm_r", L)
    if f == "roman":
        head(b, L, hairstyle="none")
        mail_shirt(b, V(0, 0, 0), hem=.305)
        helmet_roman(b, V(0, 0, 0), crest="plume", mat=BRONZE, trim=STEEL)
        b.tube([(-.04, -.05, .575), (0, -.07, .56), (.04, -.05, .575)], .016, RED_LEATHER, seg=5)
        # ovaler Auxiliarschild
        c = hl + V(.035, -.052, .08)
        disc(al, c, .112, .024, BRONZE, sz=1.5, seg=14)
        disc(al, c + V(0, -.01, 0), .098, .014, TEAM_PLAIN, sz=1.52, seg=14)
        al.box((.018, .008, .25), c + V(0, -.019, 0), GOLD)
        al.ball(.033, c + V(0, -.022, 0), STEEL, seg=8, rings=5, squash=(1, .7, 1.2))
        spear(ar, hr.x - .012, hr.y - .012, top=1.01, head=.11, collar=BRONZE)
    elif f == "viking":
        head(b, L, hair=RED_HAIR, beard=RED_HAIR, hairstyle="long")
        helmet_viking(b, V(0, 0, 0))
        fur_collar(b, V(0, 0, 0))
        cape(b, V(0, 0, 0), WOOL_DARK, z0=.27)
        round_shield(al, hl + V(.042, -.056, .062), .14)
        spear(ar, hr.x - .012, hr.y - .012, top=1.04, head=.15, head_w=.042)
        for s in (1, -1):   # Flügel an der Speerspitze
            ar.tube([(hr.x - .012, hr.y - .012, .885), (hr.x - .012 + .045 * s, hr.y - .012, .905)], .007, STEEL, seg=4)
    else:
        head(b, L, hair=BLACK_HAIR)
        mouth_band(b, V(0, 0, 0), HAIR)
        do_armor(b, V(0, 0, 0))
        jingasa(b, V(0, 0, 0), mat=LACQUER, mon=True)
        for side, a in (("arm_l", al), ("arm_r", ar)):
            sode(a, side, V(0, 0, 0), big=.85)
        sashimono(b, V(0, 0, 0), top=.93, w=.1, h=.17)
        spear(ar, hr.x - .012, hr.y - .012, top=1.13, head=.13, head_w=.024, shaft=LACQUER_RED, tassel=SASH, collar=GOLD)
    return m.finish()


def swordsman(name):
    f = name.split("_")[0]
    m = Model(name)
    L = looks(f)
    b = m.part("body", pivot=(0, 0, .36))
    if f == "japan":
        L.upper, L.fore = TEAM, LACQUER
    if f == "roman":
        L.fore = LEATHER
    legs(m, L, bulk=1.04)
    torso(b, L, skirt=f != "japan", belt=False, bulk=1.04, core=False)
    al, hl = arm(m, "arm_l", L, bulk=1.05, sx=.147)
    ar, hr = arm(m, "arm_r", L, bulk=1.05, sx=.147)
    O = V(0, 0, 0)
    if f == "roman":
        head(b, L, hairstyle="none")
        # Muskelpanzer aus Leder mit Pteruges
        loft(b, [((0, 0, .38), .088, .066), ((0, 0, .43), .082, .062), ((0, -.004, .49), .112, .078),
                 ((0, -.002, .537), .124, .074), ((0, .002, .575), .093, .055)], BRONZE, seg=8, cap0=False)
        for s in (1, -1):
            b.ball(.05, (.043 * s, -.052, .513), BRONZE, seg=8, rings=5, squash=(1, .55, .72))
        pteruges(b, O)
        loft(b, [((0, 0, .378), .095, .072), ((0, 0, .41), .092, .07)], RED_LEATHER, seg=8)
        helmet_roman(b, O, crest="long", mat=STEEL)
        for side, a in (("arm_l", al), ("arm_r", ar)):
            shoulder_guards(a, side, O, BRONZE, sx=.147, up=-.006)
        cape(b, O, TEAM, z0=.22)
        c = hl + V(.04, -.056, .055)
        disc(al, c, .13, .024, BRONZE, seg=12)
        disc(al, c + V(0, -.01, 0), .114, .014, TEAM_PLAIN, seg=12)
        for k in range(4):
            al.box((.018, .008, .2), c + V(0, -.019 - .0005 * k, 0), GOLD, r=rot(y=45 * k))
        al.ball(.036, c + V(0, -.022, 0), BRONZE, seg=8, rings=5, squash=(1, .7, 1))
        blade(ar, hr, (-1, -.55), .21, .046)
    elif f == "viking":
        head(b, L, hair=HAIR, beard=HAIR, hairstyle="long")
        mail_shirt(b, O, bulk=1.05)
        for side, a in (("arm_l", al), ("arm_r", ar)):
            s = 1 if side == "arm_l" else -1
            loft(a, [((.165 * s, 0, .47), .041, .044), ((.149 * s, 0, .55), .052, .054)], MAIL, seg=8, smooth=False, cap0=False)
        helmet_viking(b, O, mat=STEEL, trim=BRONZE, mail=True)
        fur_collar(b, O, mat=BEAR_L)
        cape(b, O, TEAM, z0=.21)
        round_shield(al, hl + V(.044, -.058, .062), .142, boss=STEEL, stripes=False)
        for k in range(3):
            al.box((.02, .007, .23), hl + V(.044, -.075 - .0006 * k, .062), LINEN, r=rot(y=60 * k + 30))
        al.ball(.036, hl + V(.044, -.08, .062), STEEL, seg=8, rings=5, squash=(1, .7, 1))
        blade(ar, hr, (-1, -.55), .25, .05, guard=IRON)
    else:
        head(b, L, hair=BLACK_HAIR)
        do_armor(b, O, plate=LACQUER_RED)
        kabuto(b, O, horns=False, menpo=False)
        jc = HC + V(0, -.104, .068)
        disc(b, jc, .028, .012, GOLD, seg=8)
        for side, a in (("arm_l", al), ("arm_r", ar)):
            sode(a, side, O, sx=.147)
        sashimono(b, O, top=.96, w=.11, h=.2)
        # Katana zweihändig geführt: rechte Hand, linke mit leerer Schwertscheide
        blade(ar, hr, (-1, -.5), .3, .032, guard=GOLD, grip=INDIGO, curve=.04)
        al.tube([hl + V(.03, -.09, -.005), hl + V(.032, .06, .01), hl + V(.03, .21, .06)], [.02, .018, .012], LACQUER, seg=6)
        al.tube([hl + V(.03, -.15, -.01), hl + V(.03, -.085, -.005)], .015, TEAM_PLAIN, seg=6)
        disc(al, hl + V(.03, -.09, -.005), .028, .01, GOLD, seg=8)
    return m.finish()


def legionary(name):
    m = Model(name)
    L = looks("roman")
    L.fore = SKIN_A
    O = V(0, 0, 0)
    b = m.part("body", pivot=(0, 0, .36))
    legs(m, L, bulk=1.07)
    torso(b, L, bulk=1.05, belt=False, core=False)
    head(b, L, hairstyle="none")
    segmentata(b, O)
    pteruges(b, O)
    loft(b, [((0, 0, .378), .095, .072), ((0, 0, .413), .092, .07)], RED_LEATHER, seg=8)
    b.tube([(-.05, -.048, .578), (0, -.076, .56), (.05, -.048, .578)], .019, TEAM, seg=6)
    helmet_roman(b, O, crest="trans")
    al, hl = arm(m, "arm_l", L, bulk=1.07, sx=.152)
    ar, hr = arm(m, "arm_r", L, bulk=1.07, sx=.152)
    for side, a in (("arm_l", al), ("arm_r", ar)):
        shoulder_guards(a, side, O, STEEL, sx=.152)
    # Scutum
    c = V(hl.x + .03, hl.y - .082, .355)
    curved_shield(al, c, .235, .40, .07, TEAM_PLAIN)
    for dz in (-.194, .194):
        curved_shield(al, c + V(0, -.004, dz), .245, .022, .074, BRONZE, thick=.031)
    al.ball(.04, c + V(0, -.004, 0), BRONZE, seg=8, rings=5, squash=(1, .7, 1))
    al.box((.09, .012, .09), c + V(0, .002, 0), BRONZE, bevel=.005)
    for s in (1, -1):    # Adlerschwingen und Blitze
        for t in (1, -1):
            al.poly([(.02 * s, .03 * t), (.092 * s, .09 * t), (.074 * s, .1 * t), (.015 * s, .06 * t)], .012,
                    c + V(0, .007, 0), GOLD)
        al.box((.014, .012, .12), c + V(0, -.002, .115 * s), GOLD)
    blade(ar, hr, (-1, -.55), .19, .052, guard=WOOD_LIGHT, grip=BONE, tip=.06)
    return m.finish()


def archer(name):
    f = name.split("_")[0]
    m = Model(name)
    L = looks(f)
    O = V(0, 0, 0)
    b = m.part("body", pivot=(0, 0, .36))
    if f == "japan":
        L.upper, L.fore = TEAM, LINEN
    if f == "roman":
        L.fore = LEATHER
    if f == "viking":
        L.upper = WOOL
        L.fore = LEATHER
    legs(m, L, bulk=.96)
    torso(b, L, bulk=.96, skirt=f != "japan")
    al, hl = arm(m, "arm_l", L, sx=.14)
    ar, hr = arm(m, "arm_r", L, sx=.14)
    if f == "roman":
        head(b, L, hairstyle="short")
        dome(b, HC + V(0, .004, .026), .09, .094, .1, BRONZE)
        loft(b, [(HC + V(0, .004, .018), .094, .098), (HC + V(0, .004, .04), .092, .096)], STEEL, seg=8, cap0=False, cap1=False)
        b.cyl(.014, .002, .05, HC + V(0, .004, .14), STEEL, seg=6)
        loft(b, [((0, -.002, .42), .083, .062), ((0, -.004, .49), .105, .074), ((0, -.002, .535), .119, .07),
                 ((0, .002, .568), .097, .056)], LEATHER, seg=8, cap0=False)
        for z, rx, ry in ((.45, .095, .07), (.495, .11, .077)):
            loft(b, [((0, -.004, z), rx, ry), ((0, -.004, z + .012), rx + .004, ry + .002)], RED_LEATHER, seg=8, cap0=False, cap1=False)
        cape(b, O, TEAM, z0=.3, w=.1, y=.075)
        bow(al, hl, upper=.24, lower=.24, depth=.085, recurve=.045, mat=WOOD, wrap=RED_LEATHER)
        quiver(b, (.06, .115, .36), (-.075, .125, .6))
    elif f == "viking":
        head(b, L, hair=BLOND, beard=BLOND, hairstyle="none")
        hood(b, O, TEAM)
        loft(b, [((0, -.002, .41), .08, .062), ((0, -.004, .485), .103, .072), ((0, -.002, .515), .112, .072)],
             LEATHER, seg=8, cap0=False)
        bow(al, hl, upper=.31, lower=.31, depth=.1, mat=WOOD_LIGHT)
        quiver(b, (.085, .09, .28), (-.07, .11, .53), mat=HIDE)
    else:
        head(b, L, hair=BLACK_HAIR)
        jingasa(b, O, mat=STRAW)
        do_armor(b, O, plate=LACQUER, lace=TEAM)
        al.tube([hl + V(0, .02, .075), hl + V(0, .005, .02)], .033, LACQUER, seg=7)
        bow(al, hl, upper=.42, lower=.2, depth=.11, mat=LACQUER_RED, wrap=LINEN, rad=.018)
        quiver(b, (.05, .12, .34), (-.09, .15, .6), mat=LACQUER, fletch=SASH)
    # aufgelegter Pfeil in der Zughand, Spitze nach vorn-unten
    d = V(0, -1, -.55).normalized()
    ar.tube([hr - d * .06, hr + d * .17], .0065, WOOD_LIGHT, seg=4)
    ar.tube([hr + d * .16, hr + d * .215], [.017, .002], STEEL, seg=4, smooth=False)
    ar.tube([hr - d * .075, hr - d * .02], [.02, .006], LINEN, seg=4, smooth=False)
    return m.finish()


def berserker(name):
    m = Model(name)
    O = V(0, 0, 0)
    S = SKIN_V
    L = Look(S, S, TEAM, WOOL_DARK, LEATHER, S, S, legstyle="trousers")
    b = m.part("body", pivot=(0, 0, .36))
    legs(m, L, bulk=1.14)
    torso(b, L, bulk=1.14, skirt=False, belt=False)
    for s in (1, -1):     # Brustmuskeln und Bemalung
        b.ball(.055, (.048 * s, -.047, .515), S, seg=7, rings=4, squash=(1.05, .62, .7))
        b.tube([(.092 * s, -.074, .54), (.052 * s, -.092, .515), (.02 * s, -.082, .48)], .0085, TEAM_PLAIN, seg=4)
    loft(b, [((0, 0, .325), .097, .07), ((0, 0, .36), .098, .071), ((0, 0, .415), .086, .063)], TEAM, seg=8)
    loft(b, [((0, 0, .39), .094, .07), ((0, 0, .428), .09, .066)], LEATHER, seg=8)
    b.ball(.028, (0, -.07, .408), BRONZE, seg=6, rings=4, squash=(1, .6, 1))
    b.poly([(-.05, .395), (.05, .395), (.038, .25), (0, .275), (-.038, .25)], .016, (0, -.085, 0), TEAM)
    head(b, L, hair=RED_HAIR, beard=RED_HAIR, hairstyle="long")
    for s in (1, -1):
        b.box((.05, .008, .011), HC + V(.035 * s, -.079, -.014), TEAM_PLAIN, r=rot(y=18 * s))
    # Bärenkopf als Kapuze
    c = HC + V(0, .012, .06)
    loft(b, [(c + V(0, .07, -.07), .07, .03), (c + V(0, .045, 0), .1, .055), (c + V(0, -.015, .022), .098, .058),
             (c + V(0, -.065, .016), .07, .042)], BEAR, seg=9, smooth=False)
    loft(b, [(c + V(0, -.06, .018), .052, .038), (c + V(0, -.125, .004), .034, .028)], BEAR_L, seg=8, smooth=False)
    b.ball(.018, c + V(0, -.13, .014), DARK, seg=6, rings=4)
    for s in (1, -1):
        b.ball(.032, c + V(.075 * s, .01, .072), BEAR, seg=6, rings=4, squash=(1, .6, 1.1))
        b.ball(.018, c + V(.075 * s, -.006, .072), BEAR_L, seg=5, rings=3, squash=(1, .5, 1))
        b.ball(.012, c + V(.04 * s, -.077, .042), DARK, seg=4, rings=3)
        b.cyl(.001, .009, .028, c + V(.022 * s, -.118, -.03), BONE, seg=5)
    # Fell über Schultern und Rücken
    cape(b, V(0, .008, 0), BEAR, z0=.17, z1=.6, w=.135, y=.082)
    for i in range(6):
        a = math.radians(70 + 220 * i / 5)
        b.rock(.052, (math.sin(a) * .105, -math.cos(a) * .072 + .018, .568), BEAR, squash=(1.1, 1, .75), rough=.55, sub=1)
    for s in (1, -1):   # Pranken vor der Brust
        b.tube([(.1 * s, -.02, .59), (.072 * s, -.074, .555), (.035 * s, -.082, .515)], [.032, .026, .022], BEAR, seg=6, smooth=False)
        for k in (-1, 1):
            b.tube([((.035 + .012 * k) * s, -.092, .515), ((.028 + .014 * k) * s, -.097, .485)], [.006, .001], BONE, seg=4)
    al, hl = arm(m, "arm_l", L, bulk=1.18, sx=.165, out=.028)
    ar, hr = arm(m, "arm_r", L, bulk=1.18, sx=.165, out=.028)
    for a, h, s in ((al, hl, 1), (ar, hr, -1)):
        a.tube([h + V(0, .03, .085), h + V(0, .012, .025)], .033, LEATHER, seg=7)
        a.tube([(.176 * s, .003, .49), (.183 * s, .004, .465)], .043, TEAM_PLAIN, seg=8, smooth=False)
        axe(a, h, d=(-1, -.55), length=.21, head=.095, haft=WOOD_DARK)
    return m.finish()


def samurai(name):
    m = Model(name)
    O = V(0, 0, 0)
    L = looks("japan")
    L.upper, L.fore, L.hand = TEAM, LACQUER, LEATHER
    b = m.part("body", pivot=(0, 0, .36))
    legs(m, L, bulk=1.05)
    for side, s in (("leg_l", 1), ("leg_r", -1)):
        p = m.part(side)
        p.tube([(.066 * s, -.006, .14), (.066 * s, .002, .062)], [.043, .033], LACQUER, seg=7)   # Suneate
        p.tube([(.066 * s, -.042, .135), (.066 * s, -.032, .065)], .007, GOLD, seg=4)
    torso(b, L, skirt=False, belt=False, bulk=1.04, core=False)
    head(b, L, hair=BLACK_HAIR)
    do_armor(b, O, plate=LACQUER, lace=TEAM, hem=.272)
    disc(b, (0, -.082, .522), .022, .012, GOLD, seg=8)
    kabuto(b, O, horns=True, menpo=True)
    sashimono(b, O, y=.1, top=1.09, w=.16, h=.29)
    al, hl = arm(m, "arm_l", L, sx=.155, bulk=1.05)
    ar, hr = arm(m, "arm_r", L, sx=.155, bulk=1.05)
    for side, a in (("arm_l", al), ("arm_r", ar)):
        sode(a, side, O, sx=.155, big=1.12)
    blade(ar, hr, (-1, -.48), .33, .034, guard=GOLD, grip=INDIGO, curve=.05)
    # linke Hand: Wakizashi
    blade(al, hl, (-1, -.5), .17, .028, guard=GOLD, grip=LACQUER_RED, curve=.022)
    al.tube([hl + V(.035, -.06, .02), hl + V(.037, .2, .09)], [.019, .012], LACQUER_RED, seg=6)
    return m.finish()


def shinobi(name):
    """Kundschafter der Nacht: Kapuze, Schärpe in Volksfarbe, gerades Schwert, zweite Klinge am Rücken"""
    m = Model(name); O = V(0, 0, 0); L = looks("japan"); L.upper, L.fore, L.hand = INDIGO, LACQUER, INDIGO; b = m.part("body", pivot=(0, 0, .36))
    legs(m, L, bulk=.94); torso(b, L, skirt=False, belt=False, bulk=.92, core=False); head(b, L, hair=BLACK_HAIR); hood(b, O, INDIGO, liri=False)
    loft(b, [((0, -.002, .30), .112, .086), ((0, -.002, .40), .100, .078), ((0, -.004, .53), .124, .080)], INDIGO, seg=8, cap0=False)
    loft(b, [((0, -.002, .365), .108, .084), ((0, -.002, .405), .106, .083)], TEAM, seg=8, cap0=False)
    b.box((.045, .012, .20), (.06, .092, .28), TEAM, r=rot(x=-10)); b.box((.045, .012, .16), (.10, .088, .30), TEAM, r=rot(x=-14, y=16))
    al, hl = arm(m, "arm_l", L, sx=.138); ar, hr = arm(m, "arm_r", L, sx=.138)
    blade(ar, hr, (-1, -.5), .27, .026, guard=LACQUER, grip=LACQUER_RED, curve=0); blade(al, hl, (-1, -.6), .14, .022, guard=LACQUER, grip=LACQUER_RED, curve=0)
    b.tube([(-.13, .115, .66), (.11, .125, .34)], .014, LACQUER, seg=6); b.tube([(-.13, .115, .66), (-.17, .113, .715)], .011, LACQUER_RED, seg=6)
    return m.finish()


# ------------------------------------------------------------------ Reiter
HORSES = {
    "roman": dict(coat="#8a4a27", dark="#5a2e18", mane="#2b1a12", sock="#d9cfc0", muzzle="#3a2a22", hoof="#2c241f", sc=1.0, mane_k=1.0, leg=1.0),
    "viking": dict(coat="#b59a72", dark="#8a7050", mane="#e6dcc4", sock="#8a7050", muzzle="#5b4a3a", hoof="#3a3029", sc=1.04, mane_k=1.55, leg=1.2),
    "japan": dict(coat="#3b3435", dark="#241f22", mane="#151214", sock="#e9e4da", muzzle="#181416", hoof="#4a3f36", sc=.97, mane_k=1.15, leg=1.05),
    "mongol": dict(coat="#a9814f", dark="#4a3524", mane="#2a1d14", sock="#4a3524", muzzle="#3a2a20", hoof="#2c241f", sc=1.02, mane_k=1.4, leg=1.15),   # kleines, stämmiges Steppenpferd
}


def horse(m, f):
    H = HORSES[f]
    coat = Mat("Coat", H["coat"], PLAIN)
    dark = Mat("CoatDark", H["dark"], PLAIN)
    mane = Mat("Mane", H["mane"], THATCH)
    sock = Mat("Sock", H["sock"], PLAIN)
    muzzle = Mat("Muzzle", H["muzzle"], PLAIN)
    hoof = Mat("Hoof", H["hoof"], PLAIN)
    k, lg = H["sc"], H["leg"]
    b = m.part("body", pivot=(0, 0, .42))
    # Rumpf: Kruppe – Rücken – Brust
    loft(b, [((0, .31, .444), .06, .072), ((0, .275, .448), .1 * k, .112), ((0, .19, .444), .124 * k, .13),
             ((0, .07, .42), .107 * k, .113), ((0, -.05, .414), .11 * k, .118), ((0, -.155, .428), .12 * k, .138),
             ((0, -.228, .428), .095 * k, .118), ((0, -.27, .42), .045, .06)], coat, seg=10)
    # Hals
    loft(b, [((0, -.165, .44), .088 * k, .1), ((0, -.245, .545), .066 * k, .086), ((0, -.29, .64), .05, .068),
             ((0, -.315, .712), .04, .05)], coat, seg=8)
    # Kopf: Schädel – Nasenrücken – Maul
    loft(b, [((0, -.285, .728), .04, .034), ((0, -.33, .722), .06, .068), ((0, -.39, .675), .046, .052),
             ((0, -.452, .618), .032, .036)], coat, seg=7)
    loft(b, [((0, -.45, .62), .034, .038), ((0, -.485, .59), .036, .037), ((0, -.502, .574), .018, .02)], muzzle, seg=6)
    for s in (1, -1):
        b.tube([(.03 * s, -.305, .755), (.043 * s, -.3, .805), (.045 * s, -.308, .835)], [.022, .017, .002], coat, seg=5)
        b.ball(.013, (.052 * s, -.355, .722), DARK, seg=5, rings=3, squash=(.6, 1, 1))
        b.ball(.009, (.026 * s, -.49, .606), DARK, seg=5, rings=3)
    if f != "japan":
        b.box((.022, .01, .09), (0, -.403, .702), sock, r=rot(x=50), bevel=.003)
    # Mähne und Schopf
    mk = H["mane_k"]
    pts = [(-.15, .53), (-.19, .575), (-.232, .642), (-.258, .712), (-.285, .76), (-.318, .778)]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        b.tube([(0, y0 + .012, z0), (.012 * mk, (y0 + y1) / 2 + .022 * mk, (z0 + z1) / 2 + .002), (0, y1 + .01, z1)],
               [.018 * mk, .028 * mk, .016 * mk], mane, seg=4, smooth=False)
    b.tube([(0, -.3, .778), (0, -.345, .768), (.006, -.385, .725)], [.02 * mk, .022 * mk, .004], mane, seg=5, smooth=False)
    if mk > 1.3:   # lange Behänge beim Nordpferd
        for y, z in ((-.195, .565), (-.235, .645), (-.268, .71)):
            b.tube([(.015, y, z), (.066 * k, y - .012, z - .05), (.076 * k, y - .01, z - .11)], [.022, .019, .003], mane, seg=5, smooth=False)
    # Schweif
    b.tube([(0, .31, .49), (0, .37, .475), (0, .4, .38), (0, .398, .26), (0, .38, .17)],
           [.026, .046 * mk, .056 * mk, .042 * mk, .006], mane, seg=5, smooth=False)
    if f == "japan":
        b.tube([(0, .34, .49), (0, .375, .478)], .042, TEAM_PLAIN, seg=8)
    # Beine
    for nm, s, front in (("leg_fl", 1, True), ("leg_fr", -1, True), ("leg_bl", 1, False), ("leg_br", -1, False)):
        x = (.072 if front else .08) * s * k
        if front:
            y = -.172
            p = m.part(nm, pivot=(x, y, .40))
            joint(p, (x, y, .40), .05, coat, squash=(.9, 1.15, 1.15), seg=6)
            p.tube([(x, y, .40), (x, y - .006, .30), (x, y - .002, .215)], [.048 * lg, .033 * lg, .023 * lg], coat, seg=6)
            joint(p, (x, y - .004, .215), .027 * lg, dark, seg=4, rings=3)
            p.tube([(x, y - .004, .215), (x, y + .004, .085)], [.021 * lg, .019 * lg], dark if f != "japan" else coat, seg=5)
            fy = y + .004
        else:
            y = .212
            p = m.part(nm, pivot=(x, y, .43))
            joint(p, (x, y, .43), .062, coat, squash=(.85, 1.15, 1.2), seg=6)
            p.tube([(x, y, .43), (x, y - .026, .33), (x, y + .032, .22), (x, y + .045, .195)],
                   [.063 * lg, .045 * lg, .025 * lg, .023 * lg], coat, seg=6)
            joint(p, (x, y + .044, .2), .027 * lg, dark, seg=4, rings=3)
            p.tube([(x, y + .044, .2), (x, y + .02, .085)], [.022 * lg, .019 * lg], dark if f != "japan" else coat, seg=5)
            fy = y + .02
        joint(p, (x, fy, .085), .024 * lg, sock, seg=4, rings=3)
        p.tube([(x, fy, .085), (x, fy - .022, .045)], [.021 * lg, .022 * lg], sock, seg=5)
        p.cyl(.036 * lg, .027 * lg, .046, (x, fy - .03, .023), hoof, seg=5, smooth=False)
        if f == "viking":   # Kötenbehang
            p.cyl(.042, .024, .06, (x, fy - .018, .068), mane, seg=5, smooth=False)
    return b, coat, mane


def band(b, pts, rad, mat):
    b.tube(pts, rad, mat, seg=3, smooth=False)


def tack(b, f, k):
    leather = {"roman": RED_LEATHER, "viking": LEATHER, "japan": LACQUER_RED, "mongol": RED_LEATHER}[f]
    metal = {"roman": BRONZE, "viking": IRON, "japan": GOLD, "mongol": BRONZE, "aztec": GOLD}[f]
    # Kopfgeschirr
    for y, z, rx, rz in ((-.405, .66, .05, .056), (-.335, .72, .062, .072)):
        d = V(0, -.66, -.55).normalized()
        n = V(0, -d.z, d.y)
        ring = [V(math.cos(t) * rx, y, z) + n * (math.sin(t) * rz) for t in (2 * math.pi * i / 6 for i in range(7))]
        band(b, ring, .0085, leather)
    for s in (1, -1):
        b.ball(.016, (.053 * s, -.41, .648), metal, seg=5, rings=3)
        band(b, [(.052 * s, -.41, .65), (.08 * s, -.27, .64), (.07 * s, -.1, .625)], .0065, leather)
    # Brustgurt
    band(b, [(.122 * k, -.06, .46), (.11 * k, -.21, .43), (.04, -.284, .418), (0, -.29, .418), (-.04, -.284, .418),
             (-.11 * k, -.21, .43), (-.122 * k, -.06, .46)], .013, leather)
    disc(b, (0, -.301, .418), .028, .012, metal, seg=8)
    # Schabracke in Teamfarbe (folgt dem Rücken)
    nx = 6
    for y0, y1, r, z0, mat, off in ((-.085, .14, .128, .0, TEAM, 0.0), (.118, .14, .132, .0, metal, .0)):
        verts, faces = [], []
        a_max = 112 if f != "japan" else 118
        for i in range(nx + 1):
            a = math.radians(-a_max + 2 * a_max * i / nx)
            for y in (y0, y1):
                for dr in (0, -.016):
                    verts.append(V(math.sin(a) * (r * k + dr), y, .424 + math.cos(a) * (r + .012 + dr)))
        for i in range(nx):
            p0, p1 = i * 4, (i + 1) * 4
            faces += [(p0, p1, p1 + 2, p0 + 2), (p0 + 3, p1 + 3, p1 + 1, p0 + 1), (p0 + 2, p1 + 2, p1 + 3, p0 + 3), (p0 + 1, p1 + 1, p1, p0)]
        faces += [(0, 2, 3, 1), (nx * 4 + 1, nx * 4 + 3, nx * 4 + 2, nx * 4)]
        b.mesh(verts, faces, mat)
    # Sattel
    loft(b, [((0, -.045, .562), .062, .026), ((0, .03, .552), .07, .022), ((0, .095, .566), .058, .026)], leather, seg=6, smooth=False)
    if f == "roman":
        for y in (-.055, .1):
            for s in (1, -1):
                b.tube([(.055 * s, y, .56), (.062 * s, y, .615)], .017, leather, seg=5)
    elif f == "japan":
        b.box((.12, .022, .07), (0, -.058, .59), LACQUER, bevel=.008)
        b.box((.13, .022, .075), (0, .11, .59), LACQUER, bevel=.008)
        for s in (1, -1):
            b.tube([(.11 * s, .15, .5), (.12 * s, .26, .42), (.1 * s, .33, .4)], .009, TEAM_PLAIN, seg=4)
            b.cyl(.026, .006, .07, (.098 * s, .33, .365), TEAM_PLAIN, seg=6)
    else:
        loft(b, [((0, .08, .565), .12, .03), ((0, .17, .575), .11, .028)], FUR, seg=8, smooth=False)


def rider_legs(b, f, o):
    L = looks(f)
    for s in (1, -1):
        hip = V(.05 * s, 0, .365) + o
        knee = V(.142 * s, -.1, .29) + o
        foot = V(.15 * s, -.07, .15) + o
        thigh = L.thigh
        b.tube([hip, hip.lerp(knee, .5) + V(.022 * s, 0, .012), knee], [.052, .048, .033], thigh, seg=6)
        joint(b, knee, .036, thigh if f != "roman" else SKIN_A, seg=6, rings=4)
        shin = {"roman": SKIN_A, "viking": WOOL_DARK, "japan": LACQUER, "mongol": LEATHER}[f]
        b.tube([knee, foot], [.033, .025], shin, seg=5)
        loft(b, [(foot + V(0, .035, -.012), .025, .026), (foot + V(0, -.015, -.012), .031, .028), (foot + V(0, -.065, -.022), .024, .018)],
             L.foot if f != "japan" else LEATHER, seg=4)
        if f == "japan":      # Steigbügel
            b.box((.055, .09, .016), foot + V(0, -.025, -.042), LACQUER, bevel=.005)
            b.tube([V(.12 * s, -.02, .53), foot + V(.012 * s, -.02, -.02)], .006, LEATHER, seg=4)


def cavalry(name):
    f = name.split("_")[0]
    m = Model(name)
    b, coat, mane = horse(m, f)
    tack(b, f, HORSES[f]["sc"])
    o = V(0, .022, .225)
    O = o
    L = looks(f)
    if f == "roman":
        L.upper, L.fore = TEAM, SKIN_A
    elif f == "viking":
        L.upper, L.fore = TEAM, LEATHER
    else:
        L.upper, L.fore = TEAM, LACQUER
    rider_legs(b, f, o)
    torso(b, L, o=o, skirt=False, belt=False, core=False)
    al, hl = arm(m, "arm_l", L, o=o, sx=.145)
    ar, hr = arm(m, "arm_r", L, o=o, sx=.145)
    if f == "roman":
        head(b, L, o=o, hairstyle="none")
        mail_shirt(b, o, hem=.35)
        helmet_roman(b, o, crest="long")
        cape(b, o, TEAM, z0=.33, z1=.568, w=.115, y=.11)
        for side, a in (("arm_l", al), ("arm_r", ar)):
            shoulder_guards(a, side, o, STEEL, sx=.145, up=-.008)
        c = hl + V(.046, -.03, .07)
        disc(al, c, .11, .022, BRONZE, sz=1.3, seg=12)
        disc(al, c + V(0, -.01, 0), .095, .012, TEAM_PLAIN, sz=1.32, seg=12)
        al.ball(.032, c + V(0, -.02, 0), BRONZE, seg=8, rings=5, squash=(1, .7, 1))
        al.box((.015, .006, .2), c + V(0, -.017, 0), GOLD)
        blade(ar, hr, (-1, -.4), .31, .045, tip=.06)
    elif f == "viking":
        head(b, L, o=o, hair=BLOND, beard=BLOND, hairstyle="long")
        mail_shirt(b, o, hem=.35)
        helmet_viking(b, o, mat=STEEL, trim=BRONZE)
        fur_collar(b, o, mat=BEAR_L)
        cape(b, o, TEAM, z0=.31, z1=.565, w=.12, y=.11)
        round_shield(al, hl + V(.05, -.035, .06), .125, boss=STEEL)
        axe(ar, hr, d=(-1, -.4), length=.3, head=.1, haft=WOOD_DARK)
    else:
        head(b, L, o=o, hair=BLACK_HAIR)
        do_armor(b, o, hem=.33)
        kabuto(b, o, horns=True, menpo=True)
        for side, a in (("arm_l", al), ("arm_r", ar)):
            sode(a, side, o, sx=.145)
        sashimono(b, o, y=.11, top=1.03, w=.15, h=.25)
        # Naginata, nach vorn-unten geführt
        d = V(0, -1, -.42).normalized()
        ar.tube([hr - d * .17, hr + d * .26], .0125, LACQUER_RED, seg=6)
        blade(ar, hr + d * .29, (d.y, d.z), .14, .038, guard=GOLD, grip=LACQUER, curve=.045)
    return m.finish()


# ------------------------------------------------------------------ Belagerung
def wheel(p, x, y, r, f, n_seg=12):
    """ein Rad mit Achse X; Nabe bei (x,y,r)"""
    s = 1 if x > 0 else -1
    with p.at((x, y, r), rot(y=90)):
        if f == "viking":            # volle Plankenscheibe
            p.cyl(r * .93, r * .93, .058, (0, 0, 0), WOOD, seg=n_seg, smooth=False)
            p.cyl(r, r, .042, (0, 0, 0), WOOD_DARK, seg=n_seg, smooth=False)
            for d in (-.42, .42):
                p.box((r * .12, r * 1.5, .064), (d * r, 0, 0), WOOD_DARK)
            p.cyl(r * .22, r * .16, .11, (0, 0, .012 * s), IRON, seg=8, smooth=False)
        else:
            rim = WOOD_DARK if f == "roman" else LACQUER
            tyre = IRON if f == "roman" else LACQUER
            n = n_seg
            inner, outer = r * .74, r
            verts, faces = [], []
            for i in range(n):
                a = 2 * math.pi * i / n
                for rr in (outer, inner):
                    for z in (-.025, .025):
                        verts.append(V(math.cos(a) * rr, math.sin(a) * rr, z))
            for i in range(n):
                a, b = i * 4, ((i + 1) % n) * 4
                faces += [(a, b, b + 1, a + 1), (a + 3, b + 3, b + 2, a + 2), (a + 1, b + 1, b + 3, a + 3), (a + 2, b + 2, b, a)]
            p.mesh(verts, faces, rim)
            spokes = 6 if f == "roman" else 10
            for i in range(spokes):
                p.box((r * 1.6 / 2, r * (.13 if f == "roman" else .08), .028), (math.cos(2 * math.pi * i / spokes) * r * .4,
                      math.sin(2 * math.pi * i / spokes) * r * .4, 0), WOOD if f == "roman" else LACQUER_RED,
                      r=rot(z=360 * i / spokes))
            p.cyl(r * .24, r * .18, .11, (0, 0, .012 * s), BRONZE if f == "roman" else GOLD, seg=8, smooth=False)


def axle(m, name, y, r, x, f):
    p = m.part(name, pivot=(0, y, r))
    p.tube([(-x - .03, y, r), (x + .03, y, r)], .024, WOOD_DARK, seg=6)
    for s in (1, -1):
        wheel(p, x * s, y, r, f)
    return p


def beam(p, a, b, t, mat, seg=4):
    p.tube([a, b], t * .72 if seg == 4 else t / 2, mat, seg=seg, smooth=seg > 6)


def dragon_head(p, at, s=1.0, mat=WOOD_DARK):
    with p.at(at, None, s):
        p.tube([(0, .03, -.03), (0, -.03, .07), (0, -.02, .15), (0, -.07, .18)], [.045, .036, .03, .028], mat, seg=6, smooth=False)
        loft(p, [((0, -.03, .19), .03, .035), ((0, -.085, .19), .044, .042), ((0, -.19, .17), .02, .018)], mat, seg=6, smooth=False)
        p.tube([(0, -.08, .155), (0, -.17, .11)], [.022, .008], mat, seg=5, smooth=False)
        for k in (1, -1):
            p.ball(.011, (.038 * k, -.105, .21), GOLD, seg=6, rings=4)
            p.tube([(.025 * k, -.06, .215), (.055 * k, -.015, .26), (.05 * k, .03, .27)], [.014, .01, .002], BONE, seg=5)
            p.cyl(.001, .008, .03, (.017 * k, -.165, .143), BONE, seg=4)
        for i, (y, z) in enumerate(((.0, .13), (.01, .085), (.022, .04))):
            p.tube([(0, y, z), (0, y + .055, z + .03)], [.014, .002], GOLD if i == 0 else mat, seg=4, smooth=False)


def banner(p, x, y, z0, z1, w=.13, h=.17, finial=GOLD, pole=WOOD_DARK):
    p.tube([(x, y, z0), (x, y, z1)], .01, pole, seg=5)
    p.tube([(x - w / 2, y - .012, z1 - .03), (x + w / 2, y - .012, z1 - .03)], .007, pole, seg=4)
    p.box((w, .012, h), (x, y - .016, z1 - .035 - h / 2), TEAM)
    p.box((w, .016, .018), (x, y - .016, z1 - .035 - h), finial)
    p.ball(.022, (x, y, z1 + .012), finial, seg=6, rings=4)


def catapult(name):
    f = name.split("_")[0]
    m = Model(name)
    b = m.part("body")
    frame = {"roman": WOOD, "viking": WOOD_DARK, "japan": LACQUER_RED, "mongol": WOOD_LIGHT, "aztec": WOOD_LIGHT}[f]
    cross = {"roman": WOOD_DARK, "viking": WOOD, "japan": LACQUER, "mongol": WOOD_DARK, "aztec": WOOD_DARK}[f]
    metal = {"roman": BRONZE, "viking": IRON, "japan": GOLD, "mongol": BRONZE, "aztec": GOLD}[f]
    seg = 7 if f == "viking" else 4
    for s in (1, -1):
        x = .165 * s
        if f == "viking":
            beam(b, (x, -.46, .2), (x, .48, .2), .105, frame, seg=7)
            for y in (-.465, .485):
                b.cyl(.045, .045, .02, (x, y, .2), WOOD_LIGHT, seg=7, r=rot(x=90), smooth=False)
        else:
            b.box((.075, .95, .09), (x, .01, .2), frame, bevel=.012)
            for y in (-.455, .475):
                b.box((.085, .045, .1), (x, y, .2), metal, bevel=.006)
        # Ständer für den Prellbalken
        beam(b, (x, -.13, .22), (x, -.105, .60), .075, frame, seg=seg)
        beam(b, (x, -.40, .23), (x, -.12, .50), .055, cross, seg=seg)
        beam(b, (x, .16, .23), (x, -.09, .47), .055, cross, seg=seg)
        # Achslager der Wurfspindel mit Spannseil
        b.box((.092, .1, .09), (x, .0, .28), cross, bevel=.012)
        b.cyl(.052, .052, .03, (x + .056 * s, .0, .285), metal, seg=8, r=rot(y=90), smooth=False)
    b.tube([(-.2, .0, .285), (.2, .0, .285)], .026, ROPE, seg=8, smooth=False)
    for x in (-.075, .075):
        b.tube([(x - .03, 0, .285), (x + .03, 0, .285)], .042, ROPE, seg=8, smooth=False)
    b.tube([(-.21, -.105, .6), (.21, -.105, .6)], .036, cross, seg=8, smooth=False)
    b.tube([(-.085, -.092, .598), (.085, -.092, .598)], .048, HIDE if f != "japan" else TEAM, seg=8, smooth=False)
    for y in (-.41, .42):
        b.box((.36, .07, .055), (0, y, .19), cross, bevel=.01)
    # Winde hinten
    b.tube([(-.215, .42, .27), (.215, .42, .27)], .028, cross, seg=8, smooth=False)
    b.tube([(-.05, .42, .27), (.05, .42, .27)], .039, ROPE, seg=8, smooth=False)
    for s in (1, -1):
        b.box((.05, .07, .09), (.185 * s, .42, .245), frame, bevel=.008)
        for a in range(4):
            c = V(.24 * s, .42, .27)
            d = V(0, math.cos(a * math.pi / 2 + .5), math.sin(a * math.pi / 2 + .5)) * .072
            b.tube([c, c + d], .01, WOOD_LIGHT, seg=4)
    # Munitionsvorrat
    for i, (x, y) in enumerate(((-.07, -.31), (.04, -.33), (-.015, -.25))):
        b.rock(.052, (x, y, .268), ROCKM, rough=.25, sub=1)
    b.box((.25, .19, .022), (0, -.3, .21), cross)
    if f == "roman":
        for s in (1, -1):
            for y in (-.17, .13):
                b.box((.022, .2, .14), (.213 * s, y, .235), TEAM_PLAIN, bevel=.006)
                b.ball(.028, (.227 * s, y, .235), BRONZE, seg=6, rings=4, squash=(.5, 1, 1))
        banner(b, .165, -.43, .22, .78)
    elif f == "viking":
        for s in (1, -1):
            for y in (-.2, .02, .22):
                with b.at((.232 * s, y, .235), rot(z=90 * s)):
                    disc(b, (0, 0, 0), .095, .02, TEAM_PLAIN, seg=8)
                    disc(b, (0, -.006, 0), .1, .009, WOOD_LIGHT, seg=8)
                    disc(b, (0, -.012, 0), .075, .008, TEAM_PLAIN, seg=8)
                    b.box((.026, .006, .14), (0, -.018, 0), LINEN)
                    b.ball(.027, (0, -.018, 0), IRON, seg=6, rings=4)
        dragon_head(b, (0, -.48, .2), 1.1)
        b.box((.36, .06, .07), (0, -.475, .2), cross, bevel=.01)
    else:
        for s in (1, -1):
            b.box((.016, .25, .13), (.212 * s, .02, .2), TEAM, bevel=.004)
            disc_x = .224 * s
            b.cyl(.042, .042, .008, (disc_x, .02, .2), SASH, seg=8, r=rot(y=90), smooth=False)
            banner(b, .17 * s, .46, .22, .88, w=.09, h=.3)
        b.tube([(-.26, -.105, .64), (0, -.105, .66), (.26, -.105, .64)], .022, LACQUER, seg=6, smooth=False)
        for s in (1, -1):
            b.ball(.028, (.26 * s, -.105, .64), GOLD, seg=6, rings=4)
    r = .135
    axle(m, "wheel_f", -.30, r, .265, f)
    axle(m, "wheel_b", .29, r, .265, f)
    t = m.part("throw", pivot=(0, 0, .285))
    tip = V(0, .50, .37)
    t.tube([(0, -.04, .278), (0, .2, .315), tip], [.042, .034, .028], cross if f != "viking" else WOOD_LIGHT, seg=6, smooth=False)
    t.tube([(-.05, .0, .285), (.05, .0, .285)], .048, metal, seg=8, smooth=False)
    for y, z in ((.16, .307), (.34, .342)):
        t.tube([(0, y - .015, z - .003), (0, y + .015, z + .003)], .043, metal, seg=6, smooth=False)
    # Löffel mit Stein
    loft(t, [(tip + V(0, .03, -.02), .045, .012), (tip + V(0, .04, .0), .095, .022), (tip + V(0, .045, .022), .105, .012)],
         WOOD_DARK if f != "japan" else LACQUER, seg=8, smooth=False)
    t.rock(.072, tip + V(0, .042, .08), ROCKM, rough=.3, sub=1)
    return m.finish()


def ram_unit(name):
    f = name.split("_")[0]
    m = Model(name)
    b = m.part("body")
    frame = {"roman": WOOD, "viking": WOOD_DARK, "japan": LACQUER_RED, "mongol": WOOD_LIGHT, "aztec": WOOD_LIGHT}[f]
    cross = {"roman": WOOD_DARK, "viking": WOOD, "japan": LACQUER, "mongol": WOOD_DARK, "aztec": WOOD_DARK}[f]
    metal = {"roman": BRONZE, "viking": IRON, "japan": GOLD, "mongol": BRONZE, "aztec": GOLD}[f]
    seg = 7 if f == "viking" else 4
    for s in (1, -1):
        x = .205 * s
        beam(b, (x, -.47, .165), (x, .50, .165), .09, frame, seg=seg)
        for y in (-.41, .01, .43):
            beam(b, (x, y, .17), (x, y, .59), .062, frame, seg=seg)
        beam(b, (x, -.47, .585), (x, .49, .585), .065, cross, seg=seg)
        beam(b, (x, -.40, .20), (x, -.0, .56), .036, cross, seg=seg)
        beam(b, (x, .42, .20), (x, .02, .56), .036, cross, seg=seg)
    for y in (-.41, .01, .43):
        beam(b, (-.22, y, .585), (.22, y, .585), .055, cross, seg=seg)
    if f == "roman":
        b.roof(.49, .9, .25, (0, .01, .61), Mat("RamTile", "#a5492c", TILES), over=.05, thick=.04, axis='y', rows=5, ridge=WOOD_DARK)
        for y in (-.44, .46):
            b.gable(.49, .23, (0, y, .615), WOOD, thick=.03)
            disc(b, (0, y + (-.022 if y < 0 else .022), .70), .07, .012, TEAM_PLAIN, seg=8)
            disc(b, (0, y + (-.03 if y < 0 else .03), .70), .025, .01, GOLD, seg=8)
        for s in (1, -1):
            for y in (-.2, .22):
                curved = V(.262 * s, y, .46)
                b.box((.022, .3, .24), curved, TEAM, bevel=.004)
                b.box((.028, .31, .025), curved + V(0, 0, -.12), BRONZE)
                b.box((.028, .06, .06), curved, GOLD, r=rot(x=45))
    elif f == "viking":
        b.roof(.49, .9, .31, (0, .01, .6), HIDE, over=.05, thick=.042, axis='y', rows=4, ridge=WOOD_DARK)
        for y in (-.47, .49):
            for s in (1, -1):
                beam(b, (.31 * s, y, .57), (-.08 * s, y, .99), .042, WOOD_DARK, seg=6)
        for s in (1, -1):
            for i, y in enumerate((-.29, -.08, .13, .34)):
                with b.at((.268 * s, y, .50), rot(z=90 * s)):
                    disc(b, (0, 0, 0), .103, .022, WOOD_LIGHT, seg=8)
                    disc(b, (0, -.012, 0), .085, .01, TEAM_PLAIN, seg=8)
                    if i % 2:
                        b.box((.028, .007, .16), (0, -.019, 0), LINEN)
                    b.ball(.028, (0, -.019, 0), IRON, seg=6, rings=4)
            # Teamfarbene Stoffbahn über dem Dach
        for y in (-.25, .27):
            for s in (1, -1):
                b.tube([(.278 * s, y, .64), (.012 * s, y, .932)], .034, TEAM, seg=4, smooth=False)
    elif f == "aztec":         # Palmdach über Schilfmatten
        b.roof(.49, .9, .34, (0, .01, .6), Mat("RamThatch", "#b0945a", STRAW.kind), over=.05, thick=.05, axis='y', rows=4, ridge=WOOD_DARK)
        for s in (1, -1): b.box((.018, .84, .22), (.248 * s, .01, .46), TEAM)
    elif f == "mongol":        # gespannte Rohhäute statt eines Dachs
        for i in range(5):
            y0 = -.45 + i * .184
            for k in (1, -1): b.mesh([V(0, y0, .87), V(0, y0 + .19, .87), V(.3 * k, y0 + .19, .6), V(.3 * k, y0, .6), V(0, y0, .85), V(0, y0 + .19, .85), V(.3 * k, y0 + .19, .58), V(.3 * k, y0, .58)], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], TEAM if i in (1, 3) else HIDE.tint(.85 + .1 * (i % 3)))
        b.tube([(0, -.5, .875), (0, .5, .875)], .022, WOOD_DARK, seg=6)
        for y in (-.5, .5): b.cyl(.05, .07, .16, (0, y, .8), Mat("Tail", "#1d1815", PLAIN), seg=7, smooth=False); b.ball(.03, (0, y, .9), GOLD, seg=7, rings=5)
    else:
        roofm = Mat("RamRoof", "#39424c", TILES)
        b.roof(.50, .9, .23, (0, .01, .62), roofm, over=.07, thick=.038, axis='y', curve=.32, rows=5, ridge=LACQUER)
        for y in (-.53, .55):
            b.ball(.035, (0, y, .875), GOLD, seg=8, rings=5)
        for y in (-.43, .45):
            b.gable(.42, .17, (0, y, .625), LACQUER_RED, thick=.028)
        for s in (1, -1):
            b.box((.018, .80, .17), (.248 * s, .01, .50), TEAM)
            for y in (-.22, .24):
                b.cyl(.056, .056, .008, (.262 * s, y, .50), SASH, seg=8, r=rot(y=90), smooth=False)
            banner(b, .205 * s, .50, .2, 1.08, w=.1, h=.3)
    if f == "roman":
        banner(b, 0, .45, .82, 1.1, w=.13, h=.14)
    r = .125
    axle(m, "wheel_f", -.28, r, .295, f)
    axle(m, "wheel_b", .31, r, .295, f)
    # Rammbalken
    rm = m.part("ram", pivot=(0, 0, .33))
    log = WOOD if f != "japan" else WOOD_LIGHT
    rm.tube([(0, -.56, .33), (0, .48, .33)], .078, log, seg=9, smooth=False)
    rm.cyl(.066, .066, .012, (0, .486, .33), WOOD_LIGHT, seg=9, r=rot(x=90), smooth=False)
    for y in (-.47, -.2, .22, .42):
        rm.tube([(0, y - .02, .33), (0, y + .02, .33)], .086, IRON, seg=9, smooth=False)
    for y in (-.24, .25):
        rm.tube([(0, y, .40), (0, y, .54)], .013, ROPE, seg=5)
    if f == "roman":       # Widderkopf aus Bronze
        rm.tube([(0, -.54, .33), (0, -.64, .33)], [.095, .08], BRONZE, seg=9, smooth=False)
        loft(rm, [((0, -.62, .34), .072, .07), ((0, -.71, .31), .044, .048), ((0, -.745, .29), .028, .03)], BRONZE, seg=8, smooth=False)
        for s in (1, -1):
            rm.tube([(.045 * s, -.61, .395), (.105 * s, -.58, .39), (.122 * s, -.62, .32), (.105 * s, -.675, .30), (.09 * s, -.665, .345)],
                    [.028, .03, .025, .017, .006], STEEL, seg=6, smooth=False)
            rm.ball(.012, (.047 * s, -.68, .352), DARK, seg=6, rings=4)
    elif f == "viking":    # Drachenkopf mit Eisenstirn
        rm.tube([(0, -.54, .33), (0, -.6, .33)], .092, IRON, seg=9, smooth=False)
        loft(rm, [((0, -.59, .34), .075, .07), ((0, -.68, .345), .055, .048), ((0, -.76, .32), .03, .026)], IRON, seg=7, smooth=False)
        rm.tube([(0, -.62, .29), (0, -.73, .265)], [.035, .012], IRON, seg=5, smooth=False)
        for s in (1, -1):
            rm.tube([(.05 * s, -.62, .395), (.1 * s, -.58, .46), (.09 * s, -.52, .48)], [.026, .018, .002], BONE, seg=6)
            rm.ball(.014, (.055 * s, -.67, .375), GOLD, seg=6, rings=4)
            for y in (-.68, -.72):
                rm.cyl(.001, .011, .042, (.03 * s, y, .29), BONE, seg=4)
    else:                  # flache Eisenkappe mit vergoldeten Buckeln
        rm.tube([(0, -.54, .33), (0, -.66, .33)], [.092, .108], LACQUER, seg=8, smooth=False)
        disc(rm, (0, -.668, .33), .09, .02, IRON, seg=8)
        rm.ball(.045, (0, -.678, .33), GOLD, seg=8, rings=5, squash=(1, .6, 1))
        for a in range(6):
            t = a * math.pi / 3
            rm.ball(.017, (math.cos(t) * .062, -.679, .33 + math.sin(t) * .062), GOLD, seg=6, rings=4)
        rm.tube([(0, -.55, .33), (0, -.58, .33)], .112, GOLD, seg=8, smooth=False)
    return m.finish()


# ------------------------------------------------------------------ Kundschafter: leichter Reiter ohne Rüstung
def scout(name):
    f = name.split("_")[0]
    m = Model(name)
    b, coat, mane = horse(m, f)
    tack(b, f, HORSES[f]["sc"])
    o = V(0, .022, .225)
    L = looks(f)
    L.upper = LINEN if f != "viking" else WOOL
    rider_legs(b, f, o)
    torso(b, L, o=o, skirt=False, belt=True, core=False)
    al, hl = arm(m, "arm_l", L, o=o, sx=.145)
    ar, hr = arm(m, "arm_r", L, o=o, sx=.145)
    cape(b, o, TEAM, z0=.30, z1=.568, w=.125, y=.11)
    if f == "roman":
        head(b, L, o=o, hair=HAIR)
        dome(b, HC + o + V(0, .008, .035), .092, .095, .06, LEATHER)
    elif f == "viking":
        head(b, L, o=o, hair=RED_HAIR, beard=RED_HAIR, hairstyle="long")
        hood(b, o, WOOL_DARK, liri=False)
    else:
        head(b, L, o=o, hair=BLACK_HAIR)
        jingasa(b, o, mat=STRAW, mon=False)
    # Wimpel an langer Stange, Umhängetasche und Horn: aus der Ferne sofort erkennbar
    x, y = hr.x, hr.y
    ar.tube([(x, y, .42), (x, y, 1.42)], .012, WOOD_LIGHT, seg=5)
    ar.mesh([V(x - .005, y + .01, 1.41), V(x - .005, y + .32, 1.33), V(x - .005, y + .01, 1.23), V(x + .005, y + .01, 1.41), V(x + .005, y + .32, 1.33), V(x + .005, y + .01, 1.23)],
            [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], TEAM_PLAIN)
    b.box((.05, .11, .09), V(-.13, .06, .40) + o, LEATHER)
    b.tube([V(.13, -.04, .43) + o, V(.15, .03, .39) + o, V(.14, .10, .42) + o], [.012, .02, .032], BONE, seg=7)
    return m.finish()


# ------------------------------------------------------------------ Helden: bekannte Gestalt, unverwechselbar geschmückt
_plain = Model
_extra = None


class Model(_plain):          # die Grundfiguren rufen finish() selbst auf; hier kommt der Schmuck dazu
    def finish(self, *a, **k):
        if _extra:
            _extra(self)
        return super().finish(*a, **k)


def dressed(fn, extra):
    def make(name):
        global _extra
        _extra = extra
        try:
            return fn(name)
        finally:
            _extra = None
    return make


def axethrower(name):
    """Axtwerfer: Pelzkragen, offener Helm, Wurfaxt in der Hand, zwei weitere am Rücken"""
    m = Model(name); L = looks("viking"); O = V(0, 0, 0); b = m.part("body", pivot=(0, 0, .36)); L.upper, L.fore = SKIN_A, LEATHER
    legs(m, L, bulk=1.04); torso(b, L, bulk=1.05); al, hl = arm(m, "arm_l", L, sx=.146, bulk=1.1); ar, hr = arm(m, "arm_r", L, sx=.146, bulk=1.1)
    head(b, L, hair=BLOND, beard=BLOND, hairstyle="long"); helmet_viking(b, O, mat=IRON, trim=BRONZE); fur_collar(b, O, mat=BEAR_L)
    loft(b, [((0, -.002, .38), .098, .076), ((0, -.004, .46), .110, .080), ((0, -.002, .52), .122, .076)], TEAM, seg=8, cap0=False)
    b.box((.05, .02, .30), (.035, -.082, .46), LEATHER, r=rot(y=38)); axe(ar, hr, d=(-1, -.35), length=.27, head=.115, haft=WOOD_LIGHT)
    round_shield(al, hl + V(.045, -.03, .05), .105, boss=IRON)
    for s in (1, -1):          # Wurfäxte über Kreuz auf dem Rücken
        b.tube([(.11 * s, .125, .34), (-.10 * s, .135, .64)], .013, WOOD_LIGHT, seg=6); b.box((.10, .018, .075), (-.115 * s, .137, .63), STEEL, bevel=.006, r=rot(y=-20 * s))
    return m.finish()


def yabusame(name):
    """reitender Bogenschütze: breiter Hut, langer Bogen, Köcher, Rückenbanner"""
    m = Model(name); b, coat, mane = horse(m, "japan"); tack(b, "japan", HORSES["japan"]["sc"]); o = V(0, .022, .225); L = looks("japan"); L.upper, L.fore = TEAM, LINEN
    rider_legs(b, "japan", o); torso(b, L, o=o, skirt=False, belt=False, core=False); al, hl = arm(m, "arm_l", L, o=o, sx=.145); ar, hr = arm(m, "arm_r", L, o=o, sx=.145)
    head(b, L, o=o, hair=BLACK_HAIR); jingasa(b, o, mat=LACQUER_RED); do_armor(b, o, plate=LACQUER, lace=TEAM, hem=.33); sode(al, "arm_l", o, sx=.145)
    bow(al, hl, upper=.42, lower=.22, depth=.11, mat=LACQUER_RED, wrap=LINEN, rad=.018); quiver(b, V(-.05, .10, .36) + o, V(.10, .14, .68) + o, mat=LACQUER, fletch=SASH); sashimono(b, o, y=.11, top=1.08, w=.13, h=.30)
    d = V(0, -1, -.35).normalized(); ar.tube([hr - d * .06, hr + d * .2], .0065, WOOD_LIGHT, seg=4)
    return m.finish()


def scorpio(name):
    """Pfeilgeschütz: Lafette auf zwei Rädern, bronzene Torsionsrahmen, gespannte Sehne, langer Bolzen"""
    m = Model(name); b = m.part("body")
    b.box((.09, .74, .07), (0, .02, .42), WOOD, bevel=.012); b.box((.05, .60, .02), (0, -.02, .465), WOOD_DARK)
    for s in (1, -1):
        beam(b, (.05 * s, .02, .40), (.17 * s, -.12, .10), .05, WOOD_DARK); beam(b, (.03 * s, .30, .40), (.05 * s, .50, .04), .045, WOOD_DARK)
        b.box((.10, .09, .22), (.13 * s, -.26, .46), WOOD, bevel=.01); b.cyl(.040, .040, .28, (.13 * s, -.26, .46), ROPE, seg=8); b.cyl(.052, .052, .03, (.13 * s, -.26, .60), BRONZE, seg=8); b.cyl(.052, .052, .03, (.13 * s, -.26, .32), BRONZE, seg=8)
        b.tube([(.15 * s, -.26, .47), (.30 * s, -.19, .47), (.42 * s, -.06, .47)], [.022, .018, .011], WOOD_LIGHT, seg=6); b.tube([(.42 * s, -.06, .47), (0, .22, .485)], .006, ROPE, seg=4)
        b.box((.02, .17, .13), (.205 * s, -.31, .46), TEAM_PLAIN, bevel=.006); b.ball(.024, (.220 * s, -.31, .46), BRONZE, seg=6, rings=4, squash=(.5, 1, 1))
    b.box((.38, .035, .05), (0, -.26, .585), BRONZE, bevel=.008); b.box((.38, .035, .05), (0, -.26, .335), BRONZE, bevel=.008); b.tube([(-.10, .36, .41), (.10, .36, .41)], .022, WOOD_DARK, seg=6)
    banner(b, .06, .33, .42, .92, w=.12, h=.17); axle(m, "wheel_f", -.04, .135, .24, "roman")
    t = m.part("ram", pivot=(0, 0, .49)); t.tube([(0, .20, .49), (0, -.42, .49)], .014, WOOD_LIGHT, seg=5); t.cyl(.026, .002, .11, (0, -.47, .49), STEEL, seg=4, r=rot(x=90), smooth=False); t.box((.09, .10, .006), (0, .16, .49), LINEN)
    return m.finish()


PURPLE = Mat("Purple", "#5b2458", CLOTH)
WHITE = Mat("HeroWhite", "#f0ece2", CLOTH)
NIGHT = Mat("Night", "#1c1d2b", CLOTH)
RIDE = V(0, .022, .225)


def standard(b, o, top, eagle=False):     # Feldzeichen auf dem Rücken
    x, y = .05, .12
    b.tube([V(x, y, .32) + o, V(x, y, top) + o], .013, WOOD_DARK, seg=6)
    b.tube([V(x - .15, y, top - .06) + o, V(x + .15, y, top - .06) + o], .011, GOLD, seg=6)
    b.box((.26, .012, .27), V(x, y, top - .20) + o, TEAM)
    b.box((.28, .016, .022), V(x, y, top - .335) + o, GOLD)
    b.ball(.03, V(x, y, top) + o, GOLD, seg=8, rings=5)
    if eagle:
        for s in (1, -1):
            b.tube([V(x, y, top + .035) + o, V(x + .07 * s, y, top + .075) + o, V(x + .15 * s, y, top + .10) + o], [.03, .024, .006], GOLD, seg=6)
        b.ball(.022, V(x, y - .02, top + .075) + o, GOLD, seg=6, rings=5)


def crown(b, o, mat=GOLD, n=7, r=.098, z=.055):
    c = HC + o
    loft(b, [(c + V(0, .006, z), r, r + .004), (c + V(0, .006, z + .022), r, r + .004)], mat, seg=10, cap0=False, cap1=False, smooth=False)
    for i in range(n):
        t = i * 2 * math.pi / n
        b.ball(.012, c + V(math.cos(t) * r, .006 + math.sin(t) * r, z + .03), mat, seg=5, rings=4)


def staff(ar, x, y, top, kind):
    ar.tube([(x, y, .05), (x, y, top)], .014, WOOD_DARK, seg=6)
    if kind == "rings":
        ar.tube([(x + .055 * math.cos(a * math.pi / 5), y, top + .05 + .055 * math.sin(a * math.pi / 5)) for a in range(11)], .009, GOLD, seg=5)
        for s in (1, -1):
            ar.ball(.016, (x + .04 * s, y, top + .02), GOLD, seg=6, rings=4)
    else:
        for s in (1, -1):
            ar.tube([(x, y, top - .02), (x + .07 * s, y, top + .05), (x + .06 * s, y, top + .15)], [.014, .011, .004], BONE, seg=5)
        ar.ball(.034, (x, y, top + .02), Mat("Rune", "#6fd3c9", METAL), seg=8, rings=6)


def h_corvina(m):
    b = m.part("body"); O = V(0, 0, 0)
    cape(b, O, PURPLE, z0=.10, z1=.57, w=.15, y=.105); standard(b, O, 1.24, eagle=True)


def h_ferrox(m):
    b = m.part("body"); O = V(0, 0, 0)
    cape(b, O, RED_LEATHER, z0=.26, w=.125, y=.1)
    crown(b, O, mat=GOLD, r=.108, z=.02)
    for s in (1, -1):
        b.ball(.05, (.125 * s, 0, .575), GOLD, seg=8, rings=6, squash=(1, 1, .7))
    blade(m.part("arm_l"), V(.15, -.05, .33), (-1, -.4), .30, .042, guard=GOLD, tip=.06)


def h_vulso(m):
    b = m.part("body"); al = m.part("arm_l"); O = V(0, 0, 0)
    cape(b, O, TEAM, z0=.12, w=.14, y=.105); crown(b, O, r=.105, z=.03)
    c = V(.16, -.155, .36)
    disc(al, c, .165, .03, GOLD, sz=1.75, seg=16); disc(al, c + V(0, -.012, 0), .145, .02, TEAM_PLAIN, sz=1.78, seg=16)
    al.box((.022, .012, .46), c + V(0, -.024, 0), GOLD); al.box((.24, .012, .022), c + V(0, -.024, 0), GOLD)
    al.ball(.05, c + V(0, -.03, 0), GOLD, seg=10, rings=6, squash=(1, .7, 1))


def h_sagitta(m):
    b = m.part("body"); O = V(0, 0, 0)
    cape(b, O, WHITE, z0=.13, w=.135, y=.1); crown(b, O, r=.1, z=.045, n=9)


def h_ingrid(m):
    b = m.part("body"); O = V(0, 0, 0)
    for s in (1, -1):          # Flügel am Helm, blonde Zöpfe
        b.tube([HC + V(.09 * s, .02, .05), HC + V(.15 * s, .05, .15), HC + V(.13 * s, .07, .25)], [.028, .026, .004], WHITE, seg=6)
        b.tube([HC + V(.075 * s, -.03, -.03), HC + V(.085 * s, -.07, -.13), HC + V(.075 * s, -.085, -.25)], [.022, .02, .012], BLOND, seg=6)
    cape(b, O, TEAM, z0=.10, z1=.57, w=.15, y=.105); standard(b, O, 1.20)


def h_bjarke(m):
    b = m.part("body")
    for s in (1, -1):
        b.ball(.085, (.135 * s, .01, .575), BEAR, seg=8, rings=6, squash=(1, 1, .8))
        for k in range(3):
            b.tube([(.10 * s + .035 * s * k, -.05, .60), (.105 * s + .04 * s * k, -.095, .635)], [.012, .002], BONE, seg=5)
    cape(b, V(0, 0, 0), BEAR, z0=.10, z1=.59, w=.17, y=.1)


def h_runa(m):
    b = m.part("body"); ar = m.part("arm_r"); O = V(0, 0, 0)
    cape(b, O, INDIGO, z0=.07, z1=.575, w=.15, y=.095)
    for s in (1, -1):
        b.tube([HC + V(.05 * s, .01, .09), HC + V(.12 * s, .02, .18), HC + V(.10 * s, .03, .29)], [.014, .011, .003], BONE, seg=5)
        b.tube([HC + V(.115 * s, .02, .175), HC + V(.17 * s, .02, .22)], [.009, .002], BONE, seg=5)
    staff(ar, -.17, -.05, .98, "rune")


def h_ulfar(m):
    b = m.part("body"); o = RIDE
    cape(b, o, FUR, z0=.24, z1=.58, w=.15, y=.115)
    axe(m.part("arm_l"), V(.16, -.05, .34) + o, d=(-1, -.3), length=.32, head=.11, double=True, haft=WOOD_DARK)
    b.ball(.05, HC + o + V(0, .0, .10), BEAR, seg=7, rings=5)


def h_masako(m):
    b = m.part("body"); O = V(0, 0, 0)
    cape(b, O, TEAM, z0=.10, z1=.57, w=.15, y=.105); standard(b, O, 1.26)
    al = m.part("arm_l")          # Kriegsfächer
    pts = [V(.17, -.07, .34)] + [V(.17 + math.cos(a) * .15, -.10, .36 + math.sin(a) * .15) for a in [math.pi * k / 8 for k in range(9)]]
    n = len(pts); al.mesh(pts + [p + V(0, .012, 0) for p in pts], [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)][::-1], GOLD)
    al.ball(.05, V(.17, -.108, .43), LACQUER_RED, seg=10, rings=6, squash=(1, .2, 1))


def h_raizo(m):
    b = m.part("body"); O = V(0, 0, 0)
    loft(b, [(HC + V(0, .004, -.055), .098, .1), (HC + V(0, .004, .0), .1, .102)], NIGHT, seg=10, cap0=False, cap1=False)
    b.tube([HC + V(.02, .09, -.03), HC + V(.05, .19, -.05), HC + V(.02, .28, -.12)], [.03, .024, .006], LACQUER_RED, seg=5)
    b.tube([HC + V(-.02, .09, -.03), HC + V(-.03, .18, -.08), HC + V(-.05, .25, -.18)], [.028, .022, .006], LACQUER_RED, seg=5)
    for s in (1, -1):          # gekreuzte Scheiden
        b.tube([(.15 * s, .105, .36), (-.15 * s, .12, .70)], .017, NIGHT, seg=6)


def h_chiyo(m):
    b = m.part("body"); O = V(0, 0, 0)
    cape(b, O, WHITE, z0=.06, z1=.575, w=.155, y=.095); hood(b, O, WHITE, liri=False)
    staff(m.part("arm_r"), -.17, -.05, .98, "rings")


def h_genzo(m):
    b = m.part("body"); o = RIDE
    quiver(b, V(-.05, .10, .36) + o, V(.09, .13, .66) + o)
    bow(m.part("arm_l"), V(.16, -.05, .34) + o, upper=.36, lower=.22, mat=LACQUER, wrap=LACQUER_RED)
    crown(b, o, r=.112, z=.02)


HEROES = {
    "roman_hero_1": (swordsman, h_corvina), "roman_hero_2": (swordsman, h_ferrox), "roman_hero_3": (legionary, h_vulso), "roman_hero_4": (archer, h_sagitta),
    "viking_hero_1": (spearman, h_ingrid), "viking_hero_2": (berserker, h_bjarke), "viking_hero_3": (villager, h_runa), "viking_hero_4": (cavalry, h_ulfar),
    "japan_hero_1": (samurai, h_masako), "japan_hero_2": (samurai, h_raizo), "japan_hero_3": (villager, h_chiyo), "japan_hero_4": (cavalry, h_genzo)}

# ------------------------------------------------------------------ Aufträge
ROLES = {"villager": villager, "militia": villager, "spearman": spearman, "swordsman": swordsman, "archer": archer,
         "cavalry": cavalry, "scout": scout, "catapult": catapult, "ram": ram_unit}

JOBS = {f"{f}_{role}": fn for f in FACTIONS for role, fn in ROLES.items()}
JOBS.update({"roman_legionary": legionary, "viking_berserker": berserker, "japan_samurai": samurai, "viking_axethrower": axethrower, "japan_yabusame": yabusame, "japan_shinobi": shinobi, "roman_scorpio": scorpio})
JOBS.update({k: dressed(fn, extra) for k, (fn, extra) in HEROES.items()})
assert len(JOBS) == 46
import riders
JOBS.update(riders.JOBS)
import warriors
JOBS.update(warriors.JOBS)
