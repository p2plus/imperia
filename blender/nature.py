"""IMPERIA – Naturobjekte (Vertrag: blender/MODELLE.md, Abschnitt „Natur“).
Jede Funktion bekommt den Modellnamen, baut das Modell und ruft m.finish() auf.
Zufall nur über m.rng (reproduzierbar)."""
import math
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


def _foliage(p, base, balls):
    """balls: (x, y, z, radius, Farbfaktor, Stauchung) – überlappende Laubballen mit Farbvariation"""
    for x, y, z, rad, f, sq in balls:
        p.ball(rad, (x, y, z), base.tint(f), seg=7, rings=5, squash=sq, rough=.14)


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
    m = Model(name); p = m.part("base")
    p.cyl(.05, .035, 1.2, (0, 0, .6), BARKM, seg=6)
    tiers = [(.78, .62, .62), (1.02, .55, .50), (1.27, .46, .42), (1.5, .40, .34), (1.72, .34, .27)]
    for i, (z, h, r) in enumerate(tiers):   # gestufte Nadelkegel, von unten nach oben kleiner
        p.cyl(r, .03, h, (0, 0, z + h / 2), PINE.tint(.82 + .09 * (i % 3)), seg=9, smooth=False)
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


def _blades(name, blades, mats):
    m = Model(name); p = m.part("base")
    for mat, sel in mats:
        V, F = [], []
        for x, y, h, lean, w in [b for i, b in enumerate(blades) if i in sel]:
            i = len(V); V += [(x - w, y, 0), (x + w, y, 0), (x + lean, y, h)]; F.append((i, i + 1, i + 2))
        p.mesh(V, F, mat)
    m.finish()


def grass_a(name):
    _blades(name, [(-.2, 0, .34, .03, .035), (-.1, .04, .42, -.03, .035), (0, -.02, .38, .04, .035),
                   (.1, .03, .44, -.02, .035), (.22, -.03, .32, .03, .035)],
            [(HALM.tint(1.05), {0, 1, 2, 3, 4})])


def grass_b(name):
    _blades(name, [(-.24, 0, .3, .04, .035), (-.15, .03, .44, -.05, .035), (-.05, -.04, .36, .02, .035),
                   (.05, .02, .46, -.05, .035), (.15, -.02, .34, .05, .035), (.25, .04, .4, -.03, .035),
                   (0, .08, .28, .03, .035)],
            [(HALM.tint(.95), {0, 2, 4, 6}), (HALM.tint(1.15), {1, 3, 5})])


def flower_a(name):
    m = Model(name); p = m.part("base")
    p.tube([(0, 0, 0), (0, 0, .34)], .012, HALM, seg=4)
    p.ball(.07, (0, 0, .38), FLOWER, seg=5, rings=3)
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


def _mountain(name, tall):
    m = Model(name); p = m.part("base")
    p.rock(.8, (0, 0, .64), ROCKM.tint(.85), squash=(1, .9, .8), rough=.3, sub=2)
    p.rock(.55, (-.45, .15, .45), ROCKM.tint(.98), squash=(.95, .9, .8), rough=.3, sub=2)
    p.rock(.5, (.5, -.2, .4), ROCKM.tint(1.08), squash=(.95, .9, .8), rough=.3, sub=2)
    h, r = (1.8, .6) if tall else (1.3, .5)   # hellere Spitze
    p.rock(r, (.05, 0, h), SNOW, squash=(.9, .85, .9), rough=.25, sub=2)
    m.finish()


def mountain_a(name): _mountain(name, False)
def mountain_b(name): _mountain(name, True)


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
    "mountain_a": mountain_a,
    "mountain_b": mountain_b,
    "arrow": arrow,
    "boulder": boulder,
    "scaffold": scaffold,
    "rubble": rubble,
    "rally": rally,
}
