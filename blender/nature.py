"""IMPERIA – Naturobjekte (Vertrag: blender/MODELLE.md, Abschnitt „Natur“).
Jede Funktion bekommt den Modellnamen, baut das Modell und ruft m.finish() auf.
Zufall nur über m.rng (reproduzierbar)."""
import random
import math
import math
from mathutils import Vector, noise
from kit import Model, Mat, rot, PLAIN, LEAF, BARK, ROCK, METAL, WOOD, WOOD_DARK, WOOD_LIGHT, STONE, STEEL, LINEN, TEAM, ROCKM, LEAFM, BARKM

# ---- Materialien ----
BIRCH = Mat("Birch", "#e9e4d6", BARK)
BIRCH_LEAF = Mat("BirchLeaf", "#9bc34f", LEAF)
BLOSSOM = Mat("Blossom", "#f0a6c0", LEAF)
PINE = Mat("PineNeedle", "#2d5a3a", LEAF)
BERRY = Mat("Berry", "#c81e2b", PLAIN)
REED = Mat("Reed", "#8d9b4f", PLAIN)
CATTAIL = Mat("Cattail", "#6b4a2b", PLAIN)
HALM = Mat("Halm", "#6d8a43", 14)      # Grashalme: Licht vom Boden (Shader)
FLOWER = Mat("Flower", "#f2c230", PLAIN)
STONE_N = Mat("StoneNat", "#a39f96", ROCK)
SNOW = Mat("RockPeak", "#d3cfc6", ROCK)
FUR = Mat("DeerFur", "#8f6038", PLAIN)
FUR_LT = Mat("DeerBelly", "#d9c59f", PLAIN)
ANTLER = Mat("Antler", "#e5d9b8", PLAIN)
HOOF = Mat("Hoof", "#2b211b", PLAIN)
TAIL = Mat("DeerTail", "#f4efe3", PLAIN)
DEER_EYE = Mat("DeerEye", "#120d0a", PLAIN)
GOLD_ORE = Mat("GoldOre", "#f5c42c", METAL)


def _leaf(p, c, d, t, s, mat, f, w=.44, lift=.3):
    """ein Zweig aus drei spitzen Blättern, der an der Krone anliegt und mit den Spitzen absteht. d = nach außen, t = Wuchsrichtung"""
    b = d.cross(t).normalized(); o = c - t * s * .42 + d * s * .03
    for a, L, g in ((0, 1.12, 1.06), (.80, .92, .90), (-.80, .92, 1.0)):
        u = (t * math.cos(a) + b * math.sin(a)); v = d.cross(u).normalized(); h = d * s * (lift if a == 0 else lift * .62)
        q = [o, o + u * s * L * .48 + v * s * w * .46 + d * s * .12, o + u * s * L + h, o + u * s * L * .48 - v * s * w * .46 + d * s * .12]
        if (q[1] - q[0]).cross(q[3] - q[0]).dot(d) < 0: q = [q[0], q[3], q[2], q[1]]
        p.faces.append(([p._xf[-1] @ x for x in q], mat, f * g, False))


def _foliage(p, base, balls, leaves=22, size=.62, core=.62):
    """balls: (x, y, z, Radius, Farbfaktor, Stauchung). Dunkler Kern, darüber dachziegelartig geschichtete Blattbüschel: unten dunkel, oben hell"""
    rng = p.model.rng; z0 = min(b[2] - b[3] for b in balls); z1 = max(b[2] + b[3] for b in balls)
    for x, y, z, rad, f, sq in balls:
        p.ball(rad * .86, (x, y, z), base.tint(f * core), seg=6, rings=4, squash=sq, rough=.1)
        n = max(9, round(leaves * rad / .42)); off = rng.uniform(0, 6.28)
        for i in range(n):
            u = 1 - (i + .5) / n * 1.72; r = math.sqrt(max(0, 1 - u * u)); a = i * 2.399963 + off; d = Vector((r * math.cos(a), r * math.sin(a), u)).normalized()
            c = Vector((x + d.x * rad * sq[0], y + d.y * rad * sq[1], z + d.z * rad * sq[2])) * 1.0
            t = Vector((d.x, d.y, -.9)) if u < .8 else Vector((math.cos(a), math.sin(a), 0)); t += Vector((rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.uniform(-.2, .3))); t = (t - d * t.dot(d)).normalized()
            k = (c.z - z0) / max(.01, z1 - z0); _leaf(p, c, d, t, rad * size * rng.uniform(1.0, 1.35), base, f * (.70 + .52 * k) * rng.uniform(.88, 1.12))


# ---------------- Bäume ----------------
def tree_oak(name):
    m = Model(name); p = m.part("base")
    p.cyl(.09, .06, 1.05, (0, 0, .525), BARKM, seg=6)
    p.tube([(0, 0, .7), (.22, .08, 1.05), (.36, .14, 1.3)], [.035, .028, .018], BARKM, seg=5)
    p.tube([(0, 0, .6), (-.24, -.05, .9)], [.03, .02], BARKM, seg=5)
    _foliage(p, LEAFM, [
        (0, 0, 1.62, .56, 1.0, (1, 1, .85)),
        (.34, .1, 1.38, .4, .85, (1, 1, .9)),
        (-.36, -.08, 1.44, .42, 1.12, (1, 1, .9)),
        (.08, -.3, 1.85, .38, .95, (1, 1, .9)),
        (-.1, .25, 1.28, .36, .78, (1, 1, .9)),
    ])
    m.finish()


def tree_pine(name):
    m = Model(name); p = m.part("base"); rng = m.rng
    p.cyl(.06, .03, 1.5, (0, 0, .75), BARKM, seg=6)
    z = .46; r = .66
    for i in range(7):                                # Astquirle: gezackt, Spitzen hängen durch, nach oben kürzer
        n = 9 - i // 2; off = rng.uniform(0, 6.28); top = Vector((0, 0, z + .40 - i * .015)); ring = []
        for k in range(n * 2):
            a = off + k * math.pi / n; tip = k % 2 == 0; q = r * (rng.uniform(.9, 1.12) if tip else .60); ring.append(Vector((math.cos(a) * q, math.sin(a) * q, z - (.10 if tip else -.05) + rng.uniform(-.02, .02))))
        for k in range(n * 2): p.faces.append(([top, ring[k], ring[(k + 1) % (n * 2)]], PINE, (.74 + .075 * i) * (1.10 if k % 2 else .92) * rng.uniform(.94, 1.06), False))
        p.faces.append((ring[::-1], PINE, .42, False)); z += .235 - i * .008; r *= .80
    m.finish()


def tree_birch(name):
    m = Model(name); p = m.part("base")
    p.cyl(.045, .035, 2.0, (0, 0, 1.0), BIRCH, seg=6)
    for z in (.5, .95, 1.4):                          # dunkle Rindenbänder
        p.cyl(.047, .047, .05, (0, 0, z), BARKM, seg=6)
    _foliage(p, BIRCH_LEAF, [
        (0, 0, 1.75, .36, 1.0, (1, 1, 1.1)),
        (.2, .05, 2.0, .27, 1.1, (1, 1, 1)),
        (-.22, 0, 1.5, .28, .9, (1, 1, 1)),
        (.05, -.2, 1.4, .25, 1.05, (1, 1, 1)),
    ])
    m.finish()


def tree_cherry(name):
    m = Model(name); p = m.part("base")
    p.cyl(.07, .045, 1.1, (0, 0, .55), BARKM, seg=6)
    p.tube([(0, 0, .8), (.28, 0, 1.35)], [.03, .02], BARKM, seg=5)
    p.tube([(0, 0, .9), (-.3, .05, 1.45)], [.03, .02], BARKM, seg=5)
    _foliage(p, BLOSSOM, [
        (0, 0, 1.62, .5, 1.0, (1, 1, .9)),
        (.3, .1, 1.85, .36, 1.08, (1, 1, .9)),
        (-.34, 0, 1.7, .36, .9, (1, 1, .9)),
        (.02, -.28, 1.5, .34, 1.12, (1, 1, .9)),
        (-.12, .2, 2.0, .3, .96, (1, 1, .9)),
    ])
    m.finish()


# ---------------- Beeren, Gras, Blumen, Schilf ----------------
def berries(name):
    m = Model(name); p = m.part("base")
    _foliage(p, LEAFM, [
        (0, 0, .26, .3, 1.0, (1.25, 1.0, .75)),
        (-.22, .06, .2, .2, .85, (1, 1, .8)),
        (.24, -.02, .2, .2, 1.12, (1, 1, .8)),
    ])
    for x, y, z in [(-.1, -.27, .36), (.12, -.25, .34), (-.2, -.2, .18), (.2, -.24, .22), (.02, -.3, .2), (.1, -.1, .45)]:
        p.ball(.045, (x, y, z), BERRY, seg=5, rings=3)
    m.finish()


def _blades(name, count, spread, low, high, seed):
    """Horst aus schmalen, gebogenen Halmen: viele dünne statt weniger breiter Dreiecke"""
    m = Model(name); p = m.part("base"); g = random.Random(seed); mats = [HALM.tint(t) for t in (.86, 1.0, 1.18)]
    for k in range(count):
        a, r = g.uniform(0, 6.283), spread * math.sqrt(g.random()); x, y = math.cos(a) * r, math.sin(a) * r; h = g.uniform(low, high) * (1.1 - .45 * r / spread); t = g.uniform(0, 6.283); bow = h * g.uniform(.25, .7); w = g.uniform(.010, .017)
        dx, dy = math.cos(t), math.sin(t); sx, sy = -dy * w, dx * w; mx, my = x + dx * bow * .32, y + dy * bow * .32
        p.mesh([(x - sx, y - sy, 0), (x + sx, y + sy, 0), (mx + sx * .8, my + sy * .8, h * .6), (mx - sx * .8, my - sy * .8, h * .6), (x + dx * bow, y + dy * bow, h)], [(0, 1, 2, 3), (3, 2, 4)], mats[k % 3])
    m.finish()


def grass_a(name): _blades(name, 15, .30, .12, .23, 5)


def grass_b(name): _blades(name, 20, .38, .09, .28, 9)


def flower_a(name):
    m = Model(name); p = m.part("base")
    p.tube([(0, 0, 0), (0, 0, .34)], .012, HALM, seg=4)
    p.ball(.07, (0, 0, .38), FLOWER, seg=5, rings=3)
    m.finish()


BLOOM = [Mat("BloomW", "#f3efe2", PLAIN), Mat("BloomV", "#8a6fd0", PLAIN), Mat("BloomR", "#d8473a", PLAIN)]
FERN = Mat("Fern", "#6f9a48", LEAF)
MOSS = Mat("Moss", "#6f8a3c", LEAF)
LITTER = Mat("Litter", "#8a6233", PLAIN)


def flower_b(name):
    """Blütenteppich: kleine Blüten in drei Farben zwischen kurzen Halmen"""
    m = Model(name); p = m.part("base"); rng = m.rng
    for i in range(9):
        a = rng.uniform(0, 6.28); r = .38 * math.sqrt(rng.random()); x, y, h = r * math.cos(a), r * math.sin(a), rng.uniform(.14, .26)
        p.faces.append(([Vector((x - .012, y, 0)), Vector((x + .012, y, 0)), Vector((x, y, h))], HALM, 1.0, False)); c = BLOOM[i % 3]; s = rng.uniform(.035, .05)
        p.faces.append(([Vector((x - s, y - s, h)), Vector((x + s, y - s, h)), Vector((x + s, y + s, h + .02)), Vector((x - s, y + s, h + .02))], c, rng.uniform(.9, 1.1), False))
    m.finish()


def bush(name):
    m = Model(name); p = m.part("base")
    _foliage(p, LEAFM, [(0, 0, .2, .27, .92, (1.15, 1, .8)), (.24, .08, .15, .19, 1.08, (1, 1, .85)), (-.2, -.1, .13, .17, .82, (1, 1, .85))], leaves=20, size=.7)
    m.finish()


def fern(name):
    """Wedel: gebogene Mittelrippe mit paarigen, spitz zulaufenden Fiedern"""
    m = Model(name); p = m.part("base"); rng = m.rng; up = Vector((0, 0, 1))
    for i in range(9):
        a = i * .698 + rng.uniform(-.2, .2); L = rng.uniform(.27, .40); d = Vector((math.cos(a), math.sin(a), 0)); b = Vector((-d.y, d.x, 0)); f = rng.uniform(.85, 1.25); h = rng.uniform(.5, .75)
        at = lambda t: d * (L * t) + up * (L * h * 4 * t * (1 - t * .86) * .62 + .01)
        for k in range(5):
            t0 = .10 + k * .17; t1 = t0 + .15; w = L * .30 * math.sin(math.pi * (.22 + k * .15)); g = f * (.8 + .09 * k)
            for s in (-1, 1):
                tip = at(min(1, t1 + .04)) + b * (s * w) - up * (w * .28); q = [at(t0), tip, at(t1)] if s < 0 else [at(t0), at(t1), tip]; p.faces.append((q, FERN, g, False))
        q = at(.93); p.faces.append(([q - b * .012, q + d * L * .1 - up * .02, q + b * .012], FERN, f * 1.2, False))
    m.finish()


def log(name):
    """umgestürzter Stamm mit Moos, Aststummel und Baumstumpf"""
    m = Model(name); p = m.part("base")
    p.tube([(-.5, -.06, .085), (0, 0, .095), (.46, .1, .08)], [.095, .085, .065], BARKM, seg=7); p.cyl(.082, .082, .02, (-.505, -.06, .087), WOOD_LIGHT, seg=7, r=rot(y=90))
    p.tube([(.1, .02, .1), (.17, -.12, .26)], [.03, .015], BARKM, seg=5); p.ball(.09, (-.18, -.02, .15), MOSS, seg=6, rings=4, squash=(2, .8, .45)); p.ball(.06, (.25, .06, .13), MOSS, seg=6, rings=4, squash=(1.6, .8, .45))
    p.cyl(.13, .10, .16, (.1, .42, .08), BARKM, seg=8); p.cyl(.098, .098, .012, (.1, .42, .166), WOOD_LIGHT, seg=8)
    m.finish()


def pebbles(name):
    m = Model(name); p = m.part("base"); rng = m.rng
    for i in range(6):
        a = rng.uniform(0, 6.28); r = .36 * math.sqrt(rng.random()); s = rng.uniform(.03, .08); p.rock(s, (r * math.cos(a), r * math.sin(a), s * .3), ROCKM.tint(rng.uniform(.85, 1.2)), squash=(1.2, 1, .6), rough=.4, sub=1)
    m.finish()


HEATHER = [Mat("Heather", "#a05a9a", PLAIN), Mat("HeatherLight", "#c07fb4", PLAIN)]; HEATH_G = Mat("HeathStem", "#5f6b3a", LEAF)


def heather(name):
    """Heidekraut: niedriges Polster mit rispigen Blüten"""
    m = Model(name); p = m.part("base"); rng = m.rng
    for i in range(16):
        a = rng.uniform(0, 6.28); r = .30 * math.sqrt(rng.random()); d = Vector((math.cos(a), math.sin(a), 0)); b = Vector((-d.y, d.x, 0)); o = d * r; h = rng.uniform(.15, .27) * (1.2 - r); tip = o + d * (.05 + r * .3) + Vector((0, 0, h)); mid = o.lerp(tip, .42)
        p.faces.append(([o - b * .03, o + b * .03, mid + b * .028, mid - b * .028], HEATH_G, rng.uniform(.8, 1.15), False)); f = rng.uniform(.85, 1.15); c = HEATHER[i % 2]
        for u in (b, b * .5 + d * .8): p.faces.append(([mid - u * .034, mid + u * .034, tip], c, f, False)); p.faces.append(([mid + u * .034, mid - u * .034, tip], c, f * .9, False))
    m.finish()


def marsh(name):
    """Seggenbüschel: hohe, überhängende Halme mit einigen Wollgrasköpfen"""
    m = Model(name); p = m.part("base"); rng = m.rng; wool = Mat("CottonGrass", "#ece7d6", PLAIN)
    for i in range(20):
        a = rng.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); b = Vector((-d.y, d.x, 0)); o = d * rng.uniform(0, .13); h = rng.uniform(.28, .52); mid = o + d * h * .22 + Vector((0, 0, h * .7)); tip = o + d * h * .62 + Vector((0, 0, h * (.72 + .3 * (i % 3 == 0)))); f = rng.uniform(.75, 1.2)
        for s in (1, -1): p.faces.append(([o - b * .014 * s, o + b * .014 * s, mid + b * .011 * s, mid - b * .011 * s], REED, f, False)); p.faces.append(([mid - b * .011 * s, mid + b * .011 * s, tip], REED, f * 1.15, False))
        if i % 7 == 0: p.ball(.028, tip, wool, seg=5, rings=3)
    m.finish()


def reed(name):
    m = Model(name); p = m.part("base")
    for x, y, h in [(-.06, 0, .9), (0, .03, 1.05), (.07, -.02, .95)]:
        p.tube([(x, y, 0), (x + .02, y, h)], [.018, .012], REED, seg=3)
    p.tube([(0, .03, .85), (0, .03, .98)], [.03, .025], CATTAIL, seg=3)
    m.finish()


# ---------------- Felsen ----------------
def _rocks(name, specs, ground=True):
    m = Model(name); p = m.part("base")
    for rad, pos, mat, sq, rough, sub in specs:
        p.rock(rad, pos, mat, squash=sq, rough=rough, sub=sub)
    m.finish(ground=ground)


def gold(name):
    m = Model(name); p = m.part("base")
    p.rock(.3, (0, 0, .2), ROCKM.tint(.95), squash=(1.05, .95, .75), rough=.45, sub=2)
    p.rock(.2, (-.26, .18, .12), ROCKM.tint(1.1), squash=(1, 1, .8), rough=.4, sub=2)
    p.rock(.17, (.27, -.2, .1), ROCKM.tint(.85), squash=(1, 1, .75), rough=.4, sub=2)
    # glänzende Goldadern und Brocken
    p.rock(.15, (-.06, -.2, .3), GOLD_ORE, squash=(1.2, 1, .6), rough=.3, sub=1)
    p.rock(.12, (.18, .12, .28), GOLD_ORE, squash=(1, 1, .7), rough=.3, sub=1)
    p.rock(.1, (-.24, -.1, .3), GOLD_ORE, squash=(1, 1, .7), rough=.3, sub=1)
    p.rock(.08, (.02, .24, .22), GOLD_ORE, squash=(1, 1, .7), rough=.3, sub=1)
    m.finish()


def stone(name):
    _rocks(name, [
        (.3, (0, 0, .2), STONE_N.tint(.95), (1.1, 1, .75), .4, 2),
        (.2, (-.25, .2, .14), STONE_N.tint(1.08), (1, 1, .8), .4, 2),
        (.18, (.26, -.18, .12), STONE_N.tint(.85), (1, 1, .75), .4, 2),
    ])


def rock_a(name):
    _rocks(name, [
        (.22, (0, 0, .16), ROCKM.tint(1.0), (1.1, 1, .8), .4, 2),
        (.13, (.25, .1, .08), ROCKM.tint(.9), (1, 1, .75), .4, 1),
    ])


def rock_b(name):
    _rocks(name, [
        (.2, (-.12, 0, .2), ROCKM.tint(.95), (1, .9, 1.2), .35, 2),
        (.16, (.2, .08, .13), ROCKM.tint(1.1), (1, 1, .8), .35, 1),
        (.1, (-.2, -.2, .07), ROCKM.tint(.85), (1, 1, .7), .35, 1),
    ])


def _mountain(name, steep):
    """Felszacke: Mantel aus Ringen mit Graten und Rinnen, in Gesteinsbänke gestuft. Oben hell verwittert, in den Rinnen dunkel"""
    m = Model(name); p = m.part("base"); rng = m.rng; H = 2.35 if steep else 1.65; R = .98 if steep else 1.18; seg = 18; ph = rng.uniform(0, 6.28); ridges = 5 if steep else 6
    levels = [0, .14, .20, .40, .47, .66, .73, .88, 1.0] ; width = [1.0, .90, .74, .64, .48, .40, .28, .19, .09]      # Wand, Absatz, Wand, Absatz …
    lean = Vector((rng.uniform(-.16, .16), rng.uniform(-.16, .16), 0)); rings = []
    for i, (z, w) in enumerate(zip(levels, width)):
        ring = []
        for k in range(seg):
            a = k / seg * 6.2832; g = abs(math.sin(a * ridges / 2 + ph + z * .7)); f = 1 + (.34 * (g - .55) + .20 * noise.noise(Vector((math.cos(a) * 1.6 + ph, math.sin(a) * 1.6, z * 2.2)))) * (1 - z * .4)
            ring.append(Vector((math.cos(a) * R * w * f, math.sin(a) * R * w * f, H * z * (1 + .10 * (g - .5) * (z > 0)) + (rng.uniform(-.05, .05) if 0 < z < 1 else 0))) + lean * z * H * .5)
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            q = [rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                n = (t[1] - t[0]).cross(t[2] - t[0]); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); z = (t[0].z + t[1].z + t[2].z) / 3 / H; flat = max(0, n.z)
                p.faces.append((list(t), ROCKM, (.66 + .22 * z + .15 * max(0, flat - .45) / .55) * rng.uniform(.93, 1.07), False))
    p.faces.append((list(rings[-1]), ROCKM, 1.1, False))
    for k in range(5):                                   # abgestürzte Blöcke am Fuß
        a = rng.uniform(0, 6.28); d = R * rng.uniform(.95, 1.15); r = rng.uniform(.10, .20); p.rock(r, (math.cos(a) * d, math.sin(a) * d, .30 + r * .2), ROCKM.tint(rng.uniform(.8, 1.0)), rough=.6, sub=1)
    m.finish()


def mountain_a(name): _mountain(name, False)
def mountain_b(name): _mountain(name, True)


def axe_thrown(name):
    """fliegende Wurfaxt, Drehpunkt im Schwerpunkt; dreht sich um X"""
    m = Model(name); p = m.part("base"); p.tube([(0, .02, -.17), (0, 0, .13)], .013, WOOD_LIGHT, seg=5)
    p.mesh([(-.008, -.02, .13), (-.008, -.02, .06), (-.004, -.13, .02), (-.004, -.13, .16), (.008, -.02, .13), (.008, -.02, .06), (.004, -.13, .02), (.004, -.13, .16)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], STEEL)
    m.finish(ground=False)


def boulder(name):
    m = Model(name); p = m.part("base")
    p.rock(.12, (0, 0, .1), ROCKM.tint(1.0), squash=(1, 1, .8), rough=.4, sub=1)
    m.finish()


# ---------------- Kleinzeug ----------------
def arrow(name):
    """Länge .5, Spitze zeigt nach -Y, Mitte im Ursprung"""
    m = Model(name); p = m.part("base")
    p.tube([(0, .25, 0), (0, -.17, 0)], .011, WOOD_LIGHT, seg=5)
    V = [(0, -.25, 0), (-.03, -.17, -.03), (.03, -.17, -.03), (.03, -.17, .03), (-.03, -.17, .03)]
    F = [(1, 2, 3, 4), (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)]
    p.mesh(V, F, STEEL)
    p.box((.1, .08, .01), (0, .2, 0), LINEN)     # Federn kreuzweise
    p.box((.01, .08, .1), (0, .2, 0), LINEN)
    m.finish(ground=False)


def scaffold(name):
    m = Model(name); p = m.part("base")
    for x in (-.44, .44):
        for y in (-.44, .44):
            p.box((.06, .06, 1.0), (x, y, 0), WOOD_LIGHT)
    for z in (-.4, 0, .4):
        p.box((.94, .05, .05), (0, -.44, z), WOOD_LIGHT)
        p.box((.94, .05, .05), (0, .44, z), WOOD_LIGHT)
    p.box((.94, .2, .05), (0, -.24, .47), WOOD)         # zwei Laufbohlen oben
    p.box((.94, .2, .05), (0, .24, .47), WOOD)
    for z in (-.4, 0, .4):
        p.box((.05, .94, .05), (-.44, 0, z), WOOD_LIGHT)   # Querriegel an den Seiten
        p.box((.05, .94, .05), (.44, 0, z), WOOD_LIGHT)
    p.tube([(-.44, -.44, -.44), (.44, -.44, .44)], .02, WOOD_DARK, seg=4)
    p.tube([(.44, -.44, -.44), (-.44, -.44, .44)], .02, WOOD_DARK, seg=4)
    m.finish()


def rubble(name):
    m = Model(name); p = m.part("base"); rng = m.rng
    for _ in range(7):
        x, y = rng.uniform(-.36, .36), rng.uniform(-.36, .36)
        s = rng.uniform(.14, .26)
        p.box((s, s * rng.uniform(.8, 1.2), s * .7), (x, y, s * .35), STONE_N.tint(rng.uniform(.8, 1.1)),
              bevel=.03, r=rot(z=rng.uniform(-30, 30)))
    p.cyl(.08, .07, .45, (.2, -.2, .225), STONE_N, seg=8)   # abgebrochene Säule
    m.finish()


def rally(name):
    m = Model(name); p = m.part("base")
    p.cyl(.14, .12, .12, (0, 0, .06), STONE, seg=8)
    p.cyl(.03, .025, 1.0, (0, 0, .62), WOOD_DARK, seg=8)
    flag = m.part("flag", (0, 0, 1.12))
    flag.poly([(0, 1.12), (.4, 1.03), (0, .94)], .03, (0, 0, 0), TEAM)
    m.finish()


# ---------------- Hirsch ----------------
def _deer(name, dead=False):
    """Hirsch, Vorderseite -Y. Entwurf in Einheiten, dann auf Höhe ~0.65 skaliert (S).
    dead: gleiche Geometrie, seitlich liegend, alles in einem Teil 'body'."""
    m = Model(name); S = .62
    legs = {"leg_fl": (.09, -.16), "leg_fr": (-.09, -.16), "leg_bl": (.09, .22), "leg_br": (-.09, .22)}

    def part(n):
        if dead or n == "body":
            return m.part("body")
        x, y = legs[n]
        return m.part(n, (x * S, y * S, .42 * S))          # Drehpunkt an der Hüfte

    def ctx(p):
        if dead:
            return p.at((-.475 * S, 0, .135 * S), rot(y=90), S)
        return p.at((0, 0, 0), None, S)

    with ctx(part("body")) as q:
        q.ball(.15, (0, .05, .5), FUR, seg=8, rings=6, squash=(.85, 1.65, .9), rough=.05)     # Rumpf
        q.ball(.12, (0, 0, .41), FUR_LT, seg=7, rings=5, squash=(.9, 1.45, .7))             # heller Bauch
        q.ball(.12, (0, -.17, .53), FUR, seg=8, rings=6, squash=(.85, .9, .95))             # Brust
        q.tube([(0, -.2, .6), (0, -.31, .7), (0, -.37, .76)], [.075, .06, .05], FUR, seg=6)  # Hals
        q.ball(.065, (0, -.43, .79), FUR, seg=7, rings=5, squash=(.75, 1.45, .85))          # Kopf
        q.ball(.035, (0, -.5, .77), FUR_LT, seg=6, rings=4, squash=(.9, 1, .9))             # Schnauze
        q.ball(.018, (0, -.53, .78), DEER_EYE, seg=5, rings=3)                              # Nase
        for s in (1, -1):
            q.ball(.012, (s * .04, -.45, .82), DEER_EYE, seg=5, rings=3)                    # Auge
            q.box((.03, .015, .07), (s * .056, -.4, .83), FUR, bevel=.006, r=rot(z=s * 25))  # Ohr
            q.tube([(s * .045, -.4, .87), (s * .09, -.38, .98), (s * .11, -.35, 1.07)],     # Geweih: Stange
                   [.014, .011, .008], ANTLER, seg=5)
            q.tube([(s * .09, -.38, .98), (s * .17, -.4, 1.02)], [.009, .006], ANTLER, seg=5)  # Sprosse
            q.tube([(s * .11, -.35, 1.07), (s * .18, -.33, 1.12)], [.008, .005], ANTLER, seg=5)
        q.ball(.03, (0, .33, .5), TAIL, seg=6, rings=4, squash=(.8, 1, 1))                # Wedel

    for n, (x, y) in legs.items():
        with ctx(part(n)) as q:
            q.cyl(.03, .04, .22, (x, y, .31), FUR, seg=6)        # Oberschenkel
            q.cyl(.02, .03, .17, (x, y, .115), FUR, seg=6)       # Unterschenkel
            q.cyl(.025, .028, .03, (x, y, .015), HOOF, seg=6)    # Huf
    m.finish()


def deer(name): _deer(name, False)
def deer_dead(name): _deer(name, True)


# ---------------- Verzeichnis ----------------
JOBS = {
    "tree_oak": tree_oak,
    "tree_pine": tree_pine,
    "tree_birch": tree_birch,
    "tree_cherry": tree_cherry,
    "berries": berries,
    "deer": deer,
    "deer_dead": deer_dead,
    "gold": gold,
    "stone": stone,
    "rock_a": rock_a,
    "rock_b": rock_b,
    "grass_a": grass_a,
    "grass_b": grass_b,
    "flower_a": flower_a,
    "reed": reed,
    "flower_b": flower_b,
    "bush": bush,
    "fern": fern,
    "heather": heather,
    "marsh": marsh,
    "log": log,
    "pebbles": pebbles,
    "mountain_a": mountain_a,
    "mountain_b": mountain_b,
    "arrow": arrow,
    "boulder": boulder,
    "axe_thrown": axe_thrown,
    "scaffold": scaffold,
    "rubble": rubble,
    "rally": rally,
}
