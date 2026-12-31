"""Bauteile der nahen Gebäudefassung. Gleiche Aufrufe und Maße wie die einfachen Helfer in buildings.py."""
import math
from mathutils import Vector
from kit import (Mat, rot, hi, TEAM, TEAM_PLAIN, STONE, MARBLE, PLASTER_W, WOOD, WOOD_DARK, WOOD_LIGHT, ROOF_RED, STRAW, STEEL, IRON, BRONZE, GOLD,
                 LEATHER, LINEN, LEAFM, SOILM, FIRE, DARK, PLAIN, PLASTER, METAL, CLAY, GRAIN, ASHLAR, SOIL, ROCK, THATCH, GLOW)

BEAM, BEAM_D, BEAM_L = Mat("Beam", "#805a34", GRAIN), Mat("BeamDark", "#4f361f", GRAIN), Mat("BeamLight", "#b08855", GRAIN)
LOGM = Mat("LogGrain", "#7b5431", GRAIN); ENDM = Mat("LogEndG", "#c39a63", PLAIN)
MARB = Mat("MarbleA", "#ddd6c6", ASHLAR); LIME_S = Mat("Limestone", "#bdb19a", ASHLAR); GREY_S = Mat("Greystone", "#8f8b83", ASHLAR); DARK_S = Mat("Darkstone", "#6f6c67", ASHLAR)
BRICK = Mat("Brick", "#a85f3f", CLAY); LACQ = Mat("Lacq", "#a33226", GRAIN); PAPER = Mat("Paper", "#efe6cd", PLAIN); GLIM = Mat("Glim", "#2a211a", PLAIN)
SHUT = {"roman": Mat("Shutter", "#5d7a6a", GRAIN), "viking": BEAM, "japan": BEAM_D, "mongol": BEAM, "aztec": BEAM}
GRASS_T = Mat("Tuft", "#6f8b3c", PLAIN)


def V(*a): return Vector(a)


def blocks(p, a, b, z, h, depth, mat, size=.17, side=1, bevel=.012):
    """Quaderreihe von a nach b (x,y); steht nach rechts der Laufrichtung vor"""
    a, b = V(*a, 0), V(*b, 0); L = (b - a).length; d = (b - a) / L; ang = math.degrees(math.atan2(d.y, d.x)); rng = p.model.rng; x = 0
    while x < L - 1e-4:
        w = min(L - x, size * rng.uniform(.75, 1.3));
        if L - x - w < size * .4: w = L - x
        c = a + d * (x + w / 2); p.box((w - .008, depth * rng.uniform(.9, 1.12), h * rng.uniform(.93, 1.0)), (c.x, c.y, z + h / 2), mat.tint(rng.uniform(.84, 1.1)), bevel=bevel, r=rot(z=ang)); x += w


def ringblocks(p, x, y, w, d, z, h, depth, mat, size=.17):
    for a, b in (((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)), ((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2))): blocks(p, (x + a[0], y + a[1]), (x + b[0], y + b[1]), z, h, depth, mat, size)


def quoins(p, x, y, w, d, z, h, mat, s=.13, step=.115):
    """Eckquader im Wechsel lang/kurz"""
    n = max(2, round(h / step)); k = h / n; rng = p.model.rng
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(n): lx, ly = (s * 1.25, s * .75) if (i + (sx > 0)) % 2 else (s * .75, s * 1.25); p.box((lx, ly, k * .94), (x + sx * (w / 2 - lx / 2 + .014), y + sy * (d / 2 - ly / 2 + .014), z + k * (i + .5)), mat.tint(rng.uniform(.86, 1.1)), bevel=.009)


def door(p, f, x, y, z0, w=.32, h=.5):
    rng = p.model.rng; n = max(3, round(w / .075))
    if f == "japan":
        p.box((w + .11, .07, .055), (x, y, z0 + h + .035), BEAM_D, bevel=.008); p.box((w + .11, .085, .035), (x, y, z0 + .017), BEAM_D)
        for s in (-1, 1): p.box((.045, .07, h), (x + s * (w / 2 + .028), y, z0 + h / 2), BEAM_D, bevel=.006)
        p.box((w, .03, h), (x, y, z0 + h / 2), PAPER)
        for s in (-1, 1):
            cx = x + s * w / 4; oy = y - .02 - (.012 if s > 0 else 0)
            for i in range(4): p.box((.011, .014, h * .62), (cx - w / 4 + w / 2 * i / 3 * .96 + .006, oy, z0 + h * .66), BEAM_D)
            for i in range(5): p.box((w / 2, .014, .011), (cx, oy, z0 + h * (.36 + .15 * i)), BEAM_D)
            p.box((w / 2 - .01, .018, h * .32), (cx, oy, z0 + h * .17), BEAM, bevel=.004)
        return
    if f == "roman":
        A = MARB; r = w / 2; p.box((w + .02, .03, h), (x, y + .004, z0 + h / 2), GLIM)
        for s in (-1, 1): 
            p.box((.06, .075, h * .98), (x + s * (r + .03), y - .006, z0 + h * .49), A, bevel=.008); p.box((.085, .095, .035), (x + s * (r + .03), y - .006, z0 + h), A, bevel=.006)
        k = 9
        for i in range(k): a = math.pi * (i + .5) / k; p.box((r * .40, .085, .058), (x + math.cos(a) * (r + .034), y - .008, z0 + h + math.sin(a) * (r + .034)), A.tint(rng.uniform(.88, 1.06) * (1.1 if i == k // 2 else 1)), r=rot(y=-math.degrees(a) + 90), bevel=.006)
        p.cyl(r, r, .03, (x, y + .002, z0 + h), BEAM_D.tint(.8), seg=14, r=rot(x=90))
        for i in range(5): a = math.pi * (i + .5) / 5; p.box((r * .9, .014, .012), (x + math.cos(a) * r * .5, y - .02, z0 + h + math.sin(a) * r * .5), BRONZE, r=rot(y=-math.degrees(a)))
        wood = BEAM
        p.box((w + .22, .12, .035), (x, y - .06, z0 + .012), A, bevel=.008)
    else:
        wood = BEAM; k = BEAM_L
        for s in (-1, 1):              # geschnitzte Pfosten mit Bandmuster
            px = x + s * (w / 2 + .035); p.box((.075, .08, h + .05), (px, y - .012, z0 + h / 2), k, bevel=.010)
            zz = [V(px + .018 * (1 if i % 2 else -1), y - .056, z0 + .06 + (h - .08) * i / 7) for i in range(8)]; p.tube(zz, .008, BEAM_D, seg=4, smooth=False); p.tube([V(2 * px - q.x, q.y, q.z) for q in zz], .008, BEAM_D, seg=4, smooth=False)
        p.box((w + .22, .095, .075), (x, y - .012, z0 + h + .035), k, bevel=.012); p.box((w + .16, .12, .03), (x, y - .03, z0 + .01), BEAM_D, bevel=.006)
    for i in range(n): p.box((w / n - .006, .035, h - .01), (x - w / 2 + w * (i + .5) / n, y - .008, z0 + h / 2), wood.tint(rng.uniform(.8, 1.08)), bevel=.004)
    for zz in (.22, .74): p.box((w - .01, .012, .028), (x, y - .031, z0 + h * zz), IRON if f == "viking" else BRONZE, bevel=.003)
    for i in range(n): 
        for zz in (.22, .74): p.ball(.0085, (x - w / 2 + w * (i + .5) / n, y - .039, z0 + h * zz), IRON.tint(.7) if f == "viking" else GOLD, seg=4, rings=3)
    p.cyl(.022, .022, .008, (x + w * .16, y - .036, z0 + h * .48), IRON.tint(.8), seg=8, r=rot(x=90))


def window(p, f, x, y, z, w=.16, h=.2, side="y"):
    s0 = 1
    with p.at((x, y, z), rot(z=90) if side == "x" else None):
        if f == "japan":
            p.box((w + .06, .035, h + .06), (0, 0, 0), BEAM_D, bevel=.005); p.box((w, .045, h), (0, 0, 0), PAPER)
            for sy in (-1, 1):
                for i in range(1, 4): p.box((.010, .012, h), (-w / 2 + w * i / 4, sy * .024, 0), BEAM_D)
                for i in range(1, 3): p.box((w, .012, .010), (0, sy * .024, -h / 2 + h * i / 3), BEAM_D)
                p.box((w + .12, .07, .022), (0, sy * .02, h / 2 + .035), BEAM_D, r=rot(x=sy * 12), bevel=.004); p.box((w + .08, .06, .02), (0, sy * .012, -h / 2 - .035), BEAM_D)
            return
        fr = MARB if f == "roman" else BEAM_L; p.box((w, .025, h), (0, 0, 0), GLIM)
        for sy in (-1, 1):
            oy = sy * .012
            for s in (-1, 1): p.box((.026, .045, h + .02), (s * (w / 2 + .010), oy, 0), fr, bevel=.004)
            p.box((w + .085, .055, .032), (0, oy, h / 2 + .018), fr, bevel=.005); p.box((w + .10, .075, .026), (0, oy * 1.4, -h / 2 - .016), fr, bevel=.005)
            p.box((.012, .02, h), (0, sy * .010, 0), BEAM_D); p.box((w, .02, .012), (0, sy * .010, .01), BEAM_D)
            for s in (-1, 1):          # aufgeklappte Läden
                with p.at((s * (w / 2 + .026), sy * .032, 0), rot(z=s * sy * 14)):
                    p.box((w * .48, .012, h), (s * w * .24, 0, 0), SHUT[f], bevel=.003)
                    for q in (-.3, .3): p.box((w * .44, .018, .014), (s * w * .24, sy * .002, h * q), SHUT[f].tint(.75))


def column(p, x, y, z0, h, r=.07, mat=None):
    """kannelierte Säule mit Basis und Volutenkapitell"""
    M = MARB; p.box((r * 2.9, r * 2.9, .028), (x, y, z0 + .014), M, bevel=.005); p.cyl(r * 1.32, r * 1.18, .026, (x, y, z0 + .041), M, seg=11); p.cyl(r * 1.14, r * 1.02, .02, (x, y, z0 + .064), M, seg=11)
    k = 11; H = h - .15; secs = []
    for t, q in ((0, 1.0), (.35, .97), (1, .82)): secs.append([V(x + math.cos(a) * r * q * (1 if j % 2 else .87), y + math.sin(a) * r * q * (1 if j % 2 else .87), z0 + .07 + H * t) for j, a in ((j, math.pi * j / k) for j in range(2 * k))])
    c = V(x, y, 0)
    for A, B in zip(secs, secs[1:]):
        for j in range(2 * k): q = (j + 1) % (2 * k); o = (A[j] + A[q]) / 2 - c; p.raw([(A[j], A[q], B[q], B[j])], M, 1.0 if j % 2 else .96, False, V(o.x, o.y, 0))
    zt = z0 + .07 + H; p.cyl(r * .86, r * 1.15, .03, (x, y, zt + .012), M, seg=11); p.box((r * 2.75, r * 2.3, .034), (x, y, zt + .042), M, bevel=.006); p.box((r * 2.95, r * 2.95, .02), (x, y, zt + .068), M, bevel=.004)
    for s in (-1, 1): p.cyl(r * .42, r * .42, r * 2.4, (x + s * r * 1.22, y, zt + .030), M.tint(.95), seg=7, r=rot(x=90))


def hallbody(p, f, w, d, h, x, y, z, W, base, axis, door_w, log=.105):
    """Wände samt Sockel; z = Oberkante des Sockels"""
    rng = p.model.rng
    if f == "roman":
        ringblocks(p, x, y, w + .05, d + .05, z - base, base, .10, LIME_S, .19); p.box((w, d, h), (x, y, z + h / 2), W, cuts=1); quoins(p, x, y, w, d, z, h - .05, LIME_S)
        p.box((w + .035, d + .035, .10), (x, y, z + .05), Mat("Ochre2", "#b97f45", PLASTER)); p.box((w + .05, d + .05, .018), (x, y, z + .108), MARB)
        p.box((w + .09, d + .09, .03), (x, y, z + h - .016), MARB, bevel=.006); p.box((w + .05, d + .05, .04), (x, y, z + h - .055), MARB.tint(.93), bevel=.006)
        for sy in (-1, 1):             # Zahnschnitt
            for i in range(round(w / .085)): p.box((.036, .026, .03), (x - w / 2 + .085 * (i + .5), y + sy * (d / 2 + .034), z + h - .092), MARB)
        for sx in (-1, 1):
            for i in range(round(d / .085)): p.box((.026, .036, .03), (x + sx * (w / 2 + .034), y - d / 2 + .085 * (i + .5), z + h - .092), MARB)
        for _ in range(max(2, round((w + d) * 1.6))):          # abgeplatzter Putz: Ziegel schauen heraus
            onx = rng.random() < w / (w + d); s = rng.choice((-1, 1)); u = rng.uniform(-.40, .40); zz = z + rng.uniform(.18, max(.2, h - .16))
            for k in range(rng.randint(3, 6)):
                du, dz = rng.uniform(-.07, .07), round(rng.uniform(-1.4, 1.4)) * .034; q = (.072, .012, .026)
                p.box(q if onx else (q[1], q[0], q[2]), (x + u * w + du, y + s * (d / 2 + .001), zz + dz) if onx else (x + s * (w / 2 + .001), y + u * d + du, zz + dz), BRICK.tint(rng.uniform(.8, 1.15)))
    elif f == "viking":
        for a, b in ((w, d),): ringstones(p, x, y, w + .06, d + .06, z - base, base * 1.05, GREY_S)
        p.box((w - .05, d - .05, h), (x, y, z + h / 2), WOOD_DARK); n = max(3, round(h / log)); r = h / n / 2; ov = .075
        for i in range(n):             # Blockbau: Stämme überkreuzen sich an den Ecken
            zz = z + r * (2 * i + 1)
            for s in (-1, 1):
                for al, le, c in ((0, w, (x, y + s * (d / 2 - .02), zz - r * .35)), (1, d, (x + s * (w / 2 - .02), y, zz + r * .35))):
                    q = r * rng.uniform(.98, 1.12); e = le + 2 * ov * rng.uniform(.8, 1.15); R = rot(y=90) if al == 0 else rot(x=90); p.cyl(q, q * .96, e, c, LOGM.tint(rng.uniform(.82, 1.12)), seg=6, r=R, caps=False)
                    for t in (-1, 1): o = V(t * e / 2, 0, 0) if al == 0 else V(0, t * e / 2, 0); p.cyl(q * .98, q * .80, .014, V(*c) + o, ENDM.tint(rng.uniform(.75, 1)), seg=6, r=R, smooth=False)
    else:
        ringstones(p, x, y, w + .07, d + .07, z - base, base * 1.02, GREY_S); p.box((w - .03, d - .03, h), (x, y, z + h / 2), W, cuts=1); nx = max(2, round(w / .5)); ny = max(2, round(d / .5))
        posts = [(x - w / 2 + w * i / nx, y + s * d / 2) for i in range(nx + 1) for s in (-1, 1)] + [(x + s * w / 2, y - d / 2 + d * i / ny) for i in range(1, ny) for s in (-1, 1)]
        for px, py in posts:
            p.box((.056, .056, h), (px, py, z + h / 2), BEAM_D.tint(rng.uniform(.9, 1.1)), bevel=.006); p.box((.10, .10, .024), (px, py, z + h - .062), BEAM, bevel=.005)      # Konsolen
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): p.box((.04, .04, .026), (px + sx * .055, py + sy * .055, z + h - .038), BEAM)
        for zz, t in ((h - .012, .045), (h * .80, .030), (.135, .030)): p.box((w + .045, d + .045, t), (x, y, z + zz), BEAM_D, bevel=.005)
        q = .062 if w < 1.3 else .105
        for s in (-1, 1):              # Bretterverschalung unten
            for i in range(round(w / q)): p.box((q - .006, .016, .115), (x - w / 2 + q * (i + .5), y + s * (d / 2 + .004), z + .06), BEAM.tint(rng.uniform(.8, 1.1)))
            for i in range(round(d / q)): p.box((.016, q - .006, .115), (x + s * (w / 2 + .004), y - d / 2 + q * (i + .5), z + .06), BEAM.tint(rng.uniform(.8, 1.1)))


def ringstones(p, x, y, w, d, z, h, mat):
    """Sockel aus Feldsteinen"""
    rng = p.model.rng; p.box((w - .06, d - .06, h), (x, y, z + h / 2), DARK_S)
    for ln, fx in ((w, lambda u, s: (x + u, y + s * (d / 2 - .02))), (d, lambda u, s: (x + s * (w / 2 - .02), y + u))):
        for s in (-1, 1):
            u = -ln / 2
            while u < ln / 2: k = rng.uniform(.09, .16); q = fx(min(u + k / 2, ln / 2 - .02), s); p.ball(k * .56, (*q, z + h * .5), mat.tint(rng.uniform(.75, 1.15)), seg=4, rings=3, smooth=False, squash=(1, 1, h / k * .98), r=rot(z=rng.uniform(0, 90))); u += k * .92


def gablewall(p, f, w, h, pos, mat, axis):
    """verzierter Giebel; axis = Blickrichtung wie Part.gable"""
    rng = p.model.rng; out = 1 if (pos[0] if axis == 'x' else pos[1]) >= 0 else -1
    with p.at(pos, rot(z=90) if axis == 'x' else None):
        if f == "viking":              # senkrechte Bohlen
            n = max(4, round(w / .10))
            for i in range(n):
                a = -w / 2 + w * i / n; b = a + w / n - .006; za, zb = h * (1 - abs(a) / (w / 2)), h * (1 - abs(b) / (w / 2)); pts = [(a, 0), (b, 0), (b, zb)] + ([(0, h)] if a < 0 < b else []) + [(a, za)]; pts = [q for i_, q in enumerate(pts) if q[1] > .002 or i_ < 2]
                if len(pts) > 2: p.poly(pts, .06 + .014 * (i % 2), (0, 0, 0), LOGM.tint(rng.uniform(.78, 1.08)))
            for s in (-1, 1): p.cyl(w * .10, w * .10, .012, (0, s * .042, h * .42), BEAM_L, seg=10, r=rot(x=90)); p.cyl(w * .055, w * .055, .016, (0, s * .044, h * .42), GLIM, seg=8, r=rot(x=90))
            p.box((w * .98, .09, .05), (0, 0, .02), BEAM_D, bevel=.008)
        else:
            p.poly([(-w / 2, 0), (w / 2, 0), (0, h)], .06, (0, 0, 0), mat)
            for s in (-1, 1): p.cyl(w * .085, w * .085, .014, (0, s * .034, h * .40), MARB, seg=10, r=rot(x=90)); p.cyl(w * .058, w * .058, .018, (0, s * .036, h * .40), GLIM, seg=10, r=rot(x=90)); p.box((w * .12, .012, .012), (0, s * .046, h * .40), BEAM_D); p.box((.012, .012, w * .12), (0, s * .046, h * .40), BEAM_D)


def dragon(p, base, dirx, s=.26):
    """geschnitzter Drachenkopf auf der Giebelspitze (Umriss in der x/z-Ebene, blickt nach dirx)"""
    o = [(-.10, -.20), (.10, -.20), (.13, .10), (.22, .38), (.36, .52), (.62, .50), (.92, .40), (.98, .48), (.74, .60), (.95, .68), (.90, .78), (.62, .82), (.44, .96), (.20, 1.12), (.26, .90), (.02, .92), (.08, .74), (-.10, .62), (-.04, .46), (-.16, .22)]
    p.poly([(a * s * dirx, b * s) for a, b in o], .052, base, BEAM_L, bevel=.006)
    for q in (-1, 1): p.ball(.016, (base[0] + .50 * s * dirx, base[1] + q * .030, base[2] + .68 * s), GOLD, seg=5, rings=4)
    p.poly([(a * s * dirx, b * s) for a, b in ((.80, .50), (1.18, .42), (1.08, .52), (1.2, .56), (.80, .56))], .016, base, Mat("Tongue", "#9c2f22", PLAIN))


def finials(p, w, d, h, pos, axis, over):
    L = (w if axis == 'x' else d) / 2 + over
    with p.at(pos, rot(z=0 if axis == 'x' else 90)):
        for e in (1, -1): dragon(p, (e * (L + .02), 0, h + .05), e, min(.34, .16 + h * .16))


# ------------------------------------------------------------------ Boden
def patch(p, w, d, mat, z=.026, x=0, y=0, n=44):
    """unregelmäßiger Bodenfleck, läuft an den Rändern ins Gelände aus"""
    rng = p.model.rng; ph = [rng.uniform(0, 6.28) for _ in range(4)]; R0, R1 = [], []; n = n if hi() else 18
    for i in range(n):
        a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); q = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5); k = 1 + .035 * math.sin(3 * a + ph[0]) + .03 * math.sin(5 * a + ph[1]) + .022 * math.sin(9 * a + ph[2]); ex, ey = w / 2 * c * q * k, d / 2 * s * q * k
        R0.append(V(x + ex, y + ey, -.02)); R1.append(V(x + ex * .90, y + ey * .90, z))
    m = V(x, y, z)
    for i in range(n): j = (i + 1) % n; p.raw([(R0[i], R0[j], R1[j], R1[i]), (R1[i], R1[j], m)], mat, 1.0, True, V(0, 0, 1))


def pave(p, w, d, mat, x=0, y=0, z=.03, size=.21, skip=None, ragged=True):
    """Plattenpflaster aus einzelnen Steinen, Rand ausgefranst"""
    if not hi(): return patch(p, w, d, mat, z + .008, x, y)
    rng = p.model.rng; patch(p, w * 1.0, d * 1.0, SOILM.tint(1.15), z - .008, x, y); ny = round(d / size); 
    for j in range(ny):
        yy = -d / 2 + d * (j + .5) / ny; u = -w / 2 + rng.uniform(0, .1)
        while u < w / 2 - .06:
            k = min(size * rng.uniform(.75, 1.55), w / 2 - u); c = u + k / 2; e = max(abs(c) / (w / 2), abs(yy) / (d / 2)); u += k
            if ragged and e > .80 and rng.random() < (e - .80) * 3.6 or skip and skip(x + c, y + yy): continue
            a, b = k / 2 - .008, d / ny / 2 - .008; j_ = lambda: rng.uniform(-.012, .012); h = z + rng.uniform(0, .010); t = [V(x + c + sx * a + j_(), y + yy + sy * b + j_(), h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = rng.uniform(.80, 1.12)
            p.raw([t], mat, f, False, V(0, 0, 1)); m = V(x + c, y + yy, 0)
            for i in range(4): q, r_ = t[i], t[(i + 1) % 4]; o = (q + r_) / 2 - m; p.raw([(q, r_, r_ - V(0, 0, .02) + o * .06, q - V(0, 0, .02) + o * .06)], mat, f * .8, False, V(o.x, o.y, 0))


def clutter(p, w, d, n=10, flowers=True):
    """Kiesel, Grasbüschel und Blumen am Rand des Grundstücks"""
    if not hi(): return
    rng = p.model.rng
    for _ in range(n):
        s = rng.choice((-1, 1)); u = rng.uniform(-.48, .48); x, y = (u * w, s * d * rng.uniform(.44, .49)) if rng.random() < .5 else (s * w * rng.uniform(.44, .49), u * d); k = rng.random()
        if k < .4: p.ball(rng.uniform(.018, .04), (x, y, .015), GREY_S.tint(rng.uniform(.8, 1.2)), seg=4, rings=3, squash=(1.2, 1, .7), smooth=False)
        else:
            for _ in range(5): a = rng.uniform(0, 6.28); o = V(math.cos(a), math.sin(a), 0); q = V(x, y, 0) + o * .012; e = q + o * rng.uniform(.02, .045) + V(0, 0, rng.uniform(.05, .10)); t = V(-o.y, o.x, 0) * .008; p.raw([(q - t, q + t, e)], GRASS_T, rng.uniform(.8, 1.25), False, o + V(0, 0, .5))
            if flowers and k > .75: p.ball(.014, (x, y, .09), rng.choice((GOLD.as_(PLAIN), LINEN.as_(PLAIN), LACQ.as_(PLAIN))), seg=4, rings=3)


# ------------------------------------------------------------------ Requisiten
def crate(p, x, y, z=0, s=.2, mat=None):
    rng = p.model.rng
    with p.at((x, y, z), rot(z=rng.uniform(-9, 9))):
        p.box((s * .90, s * .90, s * .96), (0, 0, s / 2), BEAM.tint(.8))
        for i in range(3):
            for sy in (-1, 1): p.box((s * .94, .012, s * .27), (0, sy * s * .455, s * (.18 + .31 * i)), BEAM.tint(rng.uniform(.9, 1.12)), bevel=.003); p.box((.012, s * .94, s * .27), (sy * s * .455, 0, s * (.18 + .31 * i)), BEAM.tint(rng.uniform(.9, 1.12)), bevel=.003)
            p.box((s * .30, s * .94, .014), (s * .315 * (i - 1), 0, s * .985), BEAM.tint(rng.uniform(.95, 1.15)), bevel=.003)
        for sx in (-1, 1):
            for sy in (-1, 1): p.box((s * .15, s * .15, s), (sx * s * .44, sy * s * .44, s / 2), BEAM_L, bevel=.005)


def barrel(p, x, y, z=0, r=.09, h=.22):
    M = BEAM; pr = ((0, .80), (.22, .96), (.5, 1.03), (.78, .96), (1, .80)); k = 12; rng = p.model.rng; T = [rng.uniform(.84, 1.1) for _ in range(k)]
    P = [[V(x + math.cos(2 * math.pi * j / k) * r * q, y + math.sin(2 * math.pi * j / k) * r * q, z + h * t) for j in range(k)] for t, q in pr]; c = V(x, y, 0)
    for A, B in zip(P, P[1:]):
        for j in range(k): q = (j + 1) % k; o = (A[j] + A[q]) / 2 - c; p.raw([(A[j], A[q], B[q], B[j])], M, T[j], False, V(o.x, o.y, 0))
    p.cyl(r * .78, r * .78, .01, (x, y, z + h * .965), BEAM_L, seg=9)
    for t, q in ((.10, .90), (.28, 1.0), (.72, 1.0), (.90, .90)): p.cyl(r * q * 1.02, r * q * 1.02, .017, (x, y, z + h * t), IRON, seg=9, caps=False)


def sack(p, x, y, z=0, r=.09):
    p.ball(r, (x, y, z + r * .72), LINEN, seg=8, rings=6, squash=(1.05, .9, .92), rough=.16); p.cyl(.030, .020, .03, (x, y, z + r * 1.60), LINEN.tint(.9), seg=6); p.cyl(.026, .026, .012, (x, y, z + r * 1.66), LEATHER, seg=6); p.cyl(.018, .046, .035, (x, y, z + r * 1.92), LINEN, seg=6, caps=False)


def logs(p, x, y, n=4, L=.8, r=.075, axis='x'):
    row = n; z = r; rng = p.model.rng
    with p.at((x, y, 0), rot(z=0 if axis == 'x' else 90)):
        while row > 0:
            for i in range(row):
                o = rng.uniform(-.03, .03); c = (o, (i - (row - 1) / 2) * r * 2, z); q = r * rng.uniform(.92, 1.0); p.cyl(q, q * .95, L, c, LOGM.tint(rng.uniform(.75, 1.1)), seg=7, r=rot(y=90)); 
                for k in (.80, .42): p.cyl(q * k, q * k, L + .008 + (.006 if k < .5 else 0), c, ENDM.tint(1 if k > .5 else .82), seg=7, r=rot(y=90), smooth=False)
            row -= 1; z += r * 1.74


def fence(p, x0, y0, x1, y1, h=.24, mat=None):
    rng = p.model.rng; L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / .33)); M = BEAM if mat is None or mat.name != "RedLacquer" else LACQ
    for i in range(n + 1): px, py = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; q = h * rng.uniform(.98, 1.12); p.cyl(.026, .023, q, (px, py, q / 2), M.tint(rng.uniform(.8, 1.05)), seg=6, r=rot(rng.uniform(-3, 3), rng.uniform(-3, 3))); p.cyl(.023, .004, .022, (px, py, q + .008), ENDM, seg=6)
    for z in (h * .42, h * .82):
        for i in range(n): a, b = i / n, (i + 1) / n; p.tube([(x0 + (x1 - x0) * (a - .02), y0 + (y1 - y0) * (a - .02), z + rng.uniform(-.012, .012)), (x0 + (x1 - x0) * (b + .02), y0 + (y1 - y0) * (b + .02), z + rng.uniform(-.012, .012))], .015, M.tint(rng.uniform(.9, 1.15)), seg=5)


def shield(p, x, y, z, r=.13, side="y"):
    with p.at((x, y, z), rot(z=90) if side == "x" else None):
        k = 12; p.cyl(r, r, .022, (0, 0, 0), BEAM, seg=12, r=rot(x=90))
        for s in (-1, 1):
            for i in range(8):
                a, b = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8; q = lambda u, m: V(math.cos(u) * m, s * .013, math.sin(u) * m); p.raw([(q(a, r * .24), q(a, r * .90), q((a + b) / 2, r * .94), q(b, r * .90), q(b, r * .24))], TEAM_PLAIN if i % 2 else LINEN, 1, False, V(0, s, 0))
            for i in range(8): a = 2 * math.pi * i / 8; p.ball(.008, (math.cos(a) * r * .97, s * .016, math.sin(a) * r * .97), IRON, seg=4, rings=3)
        p.cyl(r * 1.05, r * 1.05, .032, (0, 0, 0), IRON.tint(.8), seg=12, r=rot(x=90), caps=False); p.ball(r * .30, (0, 0, 0), STEEL, seg=8, rings=5, squash=(1, 1.15, 1)); p.cyl(r * .36, r * .36, .034, (0, 0, 0), IRON, seg=9, r=rot(x=90))


def banner(p, x, y, z, w=.2, h=.5, side="y"):
    """Tuch mit Falten, Borte und Quasten"""
    with p.at((x, y, z), rot(z=90) if side == "x" else None):
        p.cyl(.013, .013, w + .09, (0, 0, h / 2 + .008), BEAM_D, seg=6, r=rot(y=90))
        for s in (-1, 1): p.ball(.02, (s * (w / 2 + .05), 0, h / 2 + .008), GOLD, seg=6, rings=4)
        n = 8
        def at(i, t): u = -1 + 2 * i / n; bot = -h * .30 - (h * .20) * (1 - abs(u)); return V(u * w / 2, .012 * math.cos(i * 1.57) * (.4 + .6 * t), h / 2 * (1 - t) + bot * t)
        for s in (-1, 1):
            o = V(0, s * .007, 0)
            for i in range(n):
                for a, b, mt in ((0, .86, TEAM), (.86, 1, GOLD.as_(PLAIN))): p.raw([(at(i, a) + o, at(i + 1, a) + o, at(i + 1, b) + o, at(i, b) + o)], mt, 1.0 if i % 2 else .86, False, V(0, s, 0))
            p.cyl(w * .20, w * .20, .004, (0, s * .024, h * .12), GOLD.as_(PLAIN), seg=10, r=rot(x=90)); p.cyl(w * .13, w * .13, .006, (0, s * .025, h * .12), TEAM, seg=8, r=rot(x=90))


# ------------------------------------------------------------------ Mauerwerk
def masonry(p, size, pos, mat, taper=1.0, course=.15, accent=.16, corner=True):
    """Quadermauer: Kern mit Eckquadern und einzelnen vorstehenden Steinen"""
    if not hi(): p.box(size, pos, mat, taper=taper); return
    w, d, h = size; x, y, z = pos; z0 = z - h / 2; rng = p.model.rng; A = mat.as_(ASHLAR); p.box(size, pos, mat, taper=taper, cuts=1); n = max(1, round(h / course)); tp = taper if isinstance(taper, (int, float)) else 1
    for i in range(n):
        k = 1 + (tp - 1) * (i + .5) / n; W, D = w * k, d * k; zz = z0 + h * (i + .5) / n
        if corner:
            for sx in (-1, 1):
                for sy in (-1, 1): lx, ly = (.22, .13) if (i + (sx * sy > 0)) % 2 else (.13, .22); lx, ly = min(lx, W * .3), min(ly, D * .3); p.box((lx, ly, h / n * .92), (x + sx * (W / 2 - lx / 2 + .016), y + sy * (D / 2 - ly / 2 + .016), zz), A.tint(rng.uniform(.84, 1.1)), bevel=.012)
        for s in (-1, 1):
            for ln, onx in ((W, True), (D, False)):
                for _ in range(max(0, round(ln * accent * 6))):
                    if rng.random() > .55 or ln < .5: continue
                    k_ = rng.uniform(.12, .22); u = rng.uniform(-ln / 2 + .28, ln / 2 - .28) if ln > .6 else 0; q = (k_, .03, h / n * .84); p.box(q if onx else (q[1], q[0], q[2]), (x + u, y + s * D / 2, zz) if onx else (x + s * W / 2, y + u, zz), A.tint(rng.uniform(.80, 1.14)), bevel=.008)


def merlon(p, w, d, h, pos, mat, cap=None):
    x, y, z = pos
    if not hi(): p.box((w, d, h), pos, mat); return
    A = mat.as_(ASHLAR); p.box((w, d, h), pos, A.tint(p.model.rng.uniform(.9, 1.08)), bevel=.014); p.box((w + .035, d + .035, .035), (x, y, z + h / 2 + .010), (cap or mat).as_(ASHLAR).tint(1.08), bevel=.010, taper=.86)


def corbels(p, w, d, z, mat, step=.17, out=.055):
    """Konsolenfries unter dem Wehrgang"""
    if not hi(): return
    A = mat.as_(ASHLAR)
    for ln, onx in ((w, True), (d, False)):
        n = max(2, round(ln / step))
        for i in range(n):
            u = -ln / 2 + ln * (i + .5) / n
            for s in (-1, 1):
                for k, (o, hh) in enumerate(((out * .5, .055), (out, .045))): c = (u, s * ((d if onx else w) / 2 + o / 2), z - .05 + k * .05); q = (.07, o + .02, hh); p.box(q if onx else (q[1], q[0], q[2]), c if onx else (c[1], c[0], c[2]), A, bevel=.007)


def torch(p, x, y, z, s=-1):
    p.tube([(x, y, z), (x, y + s * .07, z + .10)], .012, IRON, seg=5); p.cyl(.018, .032, .045, (x, y + s * .075, z + .12), IRON, seg=6); p.cyl(.026, .003, .08, (x, y + s * .075, z + .175), FIRE, seg=6)


def rack(p, x, y, z=0, w=.6, a=0, kind="spear"):
    """Waffenständer"""
    with p.at((x, y, z), rot(z=a)):
        for s in (-1, 1): p.tube([(s * w / 2, -.07, 0), (s * w / 2, .02, .36)], .018, BEAM_D, seg=5); p.tube([(s * w / 2, .10, 0), (s * w / 2, .02, .36)], .018, BEAM_D, seg=5)
        for zz in (.12, .33): p.tube([(-w / 2 - .03, .015 - (.36 - zz) * .2, zz), (w / 2 + .03, .015 - (.36 - zz) * .2, zz)], .014, BEAM, seg=5)
        n = max(3, round(w / .12))
        for i in range(n):
            u = -w / 2 + w * (i + .5) / n
            if kind == "spear": p.tube([(u, -.12, .01), (u, .03, .60)], .010, BEAM_L, seg=5); p.poly([(-.022, 0), (.022, 0), (0, .10)], .010, (u, .031, .60), STEEL, r=rot(x=-14))
            else: p.poly([(-.017, 0), (.017, 0), (.014, .34), (0, .39), (-.014, .34)], .010, (u, -.095, .06), STEEL, r=rot(x=-14)); p.box((.09, .022, .018), (u, -.10, .06), BRONZE, r=rot(x=-14)); p.tube([(u, -.105, .05), (u, -.118, -.0)], .011, LEATHER, seg=5)
