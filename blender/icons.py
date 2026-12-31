"""IMPERIA – Symbole und Völkerwappen (Vertrag: blender/MODELLE.md, Abschnitt „Symbole“).
Würfel ±0.5 um den Ursprung, Front -Y, ohne Boden. Jedes Symbol steht vor einer farbigen Plakette.
Zeichnung in 2D (x, z), extrudiert entlang Y. Ebenen (lay): -1 = hinter der Basis, 0 = Basis, 1 = davor.
Gleiche Ebene überlappender Flächen wird vermieden (Flimmern)."""
import math
from kit import Model, Mat, rot, PLAIN, ROCK, METAL, WOOD, STEEL, IRON, LEATHER, ROOF_RED

Y, D, STEP = -0.09, 0.08, 0.03     # Mitte, Stärke der Symbolschicht, Abstand der Ebenen


def _y(lay): return Y - STEP * lay


# ---- Farben ----
WHITE = Mat("IWhite", "#f6f3ea", PLAIN)
BLACK = Mat("IBlack", "#16130f", PLAIN)
RED = Mat("IRed", "#e0302a", PLAIN)
RED_D = Mat("IRedD", "#8e1d18", PLAIN)
BLUE = Mat("IBlue", "#2f6fd6", PLAIN)
BLUE_L = Mat("IBlueL", "#7cc4f0", PLAIN)
GREEN = Mat("IGreen", "#3fae3a", PLAIN)
GREEN_D = Mat("IGreenD", "#237a2b", PLAIN)
YELLOW = Mat("IYellow", "#ffd21f", PLAIN)
BREAD = Mat("IBread", "#e09a40", PLAIN)
CRUST = Mat("ICrust", "#9c5219", PLAIN)
GRAIN = Mat("IGrain", "#f2c94c", PLAIN)
SOIL = Mat("ISoil", "#6d4a2c", PLAIN)
STONE_I = Mat("IStone", "#a7a196", ROCK)
BRICK = Mat("IBrick", "#c0573a", PLAIN)
GOLD_I = Mat("IGold", "#f2b52a", METAL)
GOLD_L = Mat("IGoldL", "#ffe072", METAL)
STEEL_I = Mat("ISteel", "#c9d1d8", METAL)
IRON_I = Mat("IIron", "#5d6268", METAL)
BLADE = Mat("IBlade", "#d4dbe2", METAL)
WOOD_I = Mat("IWood", "#a0692e", PLAIN)
WOOD_ID = Mat("IWoodD", "#5e3b1d", PLAIN)
LEATHER_I = Mat("ILeather", "#7a4b28", PLAIN)
FOLIAGE = Mat("ILeaf", "#4f9a3a", PLAIN)
PETAL = Mat("IPetal", "#f6e7ea", PLAIN)
CREST = Mat("ICrest", "#c8102e", PLAIN)
INDIGO = Mat("IIndigo", "#1e2a4a", PLAIN)


# ---- Zeichenwerkzeuge (x, z) ----
def poly2(p, pts, mat, lay=0):
    p.poly(pts, D, (0, _y(lay), 0), mat)


def rect(p, x0, z0, x1, z1, mat, lay=0):
    poly2(p, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], mat, lay)


def disc(p, cx, cz, r, mat, lay=0, seg=16):
    p.cyl(r, r, D, (cx, _y(lay), cz), mat, seg=seg, r=rot(x=90), smooth=False)


def ell(p, cx, cz, rx, rz, mat, lay=0):
    """flache Ellipse"""
    p.ball(rx, (cx, _y(lay), cz), mat, seg=10, rings=6, squash=(1, (D / 2) / rx, rz / rx))


def stroke(p, pts, rad, mat, lay=1):
    p.tube([(x, _y(lay), z) for x, z in pts], rad, mat, seg=6)


def arc(cx, cz, r, a0, a1, n=12):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def arrow(p, a, b, shaft, head, hl=.2, hw=.13, rad=.035, lay=0):
    (ax, az), (bx, bz) = a, b
    dx, dz = bx - ax, bz - az; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L; nx, nz = -uz, ux
    hx, hz = bx - ux * hl, bz - uz * hl
    stroke(p, [(ax, az), (hx, hz)], rad, shaft, lay + 1)
    poly2(p, [(bx, bz), (hx + nx * hw, hz + nz * hw), (hx - nx * hw, hz - nz * hw)], head, lay)


def rot2(pts, deg, c=(0, 0), s=1.0):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + s * (x * ca - z * sa), c[1] + s * (x * sa + z * ca)) for x, z in pts]


BLADE_PTS = [(-.07, 0), (-.07, .4), (0, .5), (.07, .4), (.07, 0)]
GUARD_PTS = [(-.22, -.07), (.22, -.07), (.22, -.02), (-.22, -.02)]
GRIP_PTS = [(-.04, -.36), (.04, -.36), (.04, -.07), (-.04, -.07)]


def sword(p, c, deg, grip=WOOD_I, blade=BLADE, guard=GOLD_I, s=1.0, lay=0):
    """Schwert, zeigt nach oben (+Z), um c gedreht, Länge ~0.9·s"""
    def T(pts): return rot2(pts, deg, c, s)
    poly2(p, T(BLADE_PTS), blade, lay)
    poly2(p, T(GUARD_PTS), guard, lay)
    poly2(p, T(GRIP_PTS), grip, lay)
    dx, dz = T([(0, -.4)])[0]
    disc(p, dx, dz, .07 * s, guard, lay + 1)


def plate(p, col):
    p.box((.94, .1, .94), (0, 0, 0), Mat("IPlate" + col[1:], col, PLAIN), bevel=.05)


def mk(name, col, draw):
    m = Model(name); p = m.part("base")
    plate(p, col)
    draw(p)
    m.finish(ground=False)


# ---- Zeichnungen ----
def d_food(p):
    ell(p, -.12, -.05, .34, .22, BREAD)                              # Laib
    for dx in (-.3, -.14, .02):
        stroke(p, [(dx - .04, .08), (dx + .06, -.12)], .018, CRUST)  # Einschnitte
    stroke(p, [(.34, -.42), (.34, .42)], .022, GRAIN)                # Halm
    for z in (-.02, .14, .3):                                        # Körner beidseits
        ell(p, .27, z, .07, .05, GRAIN, 1)
        ell(p, .41, z + .02, .07, .05, GRAIN, 1)


def d_wood(p):
    for x, z in [(-.2, -.25), (.2, -.25)]:
        p.cyl(.15, .15, .55, (x, Y, z), WOOD_I, seg=10, r=rot(y=90), smooth=False)
    p.cyl(.15, .15, .55, (0, Y, .1), WOOD_I, seg=10, r=rot(y=90), smooth=False)


def trap(p, cx, cz, w, h, mat, lay=0):
    poly2(p, [(cx - w / 2, cz - h / 2), (cx + w / 2, cz - h / 2), (cx + w * .4, cz + h / 2), (cx - w * .4, cz + h / 2)], mat, lay)


def d_gold(p):
    trap(p, -.2, -.25, .4, .2, GOLD_I)
    trap(p, .2, -.25, .4, .2, GOLD_I)
    trap(p, 0, .0, .4, .2, GOLD_L, 1)
    for x, z in [(-.2, -.25), (.2, -.25), (0, 0)]:
        rect(p, x - .12, z + .03, x + .02, z + .06, WHITE, 2)     # Glanzkante


def d_coinage(p):
    for x, z, l in [(-.17, -.2, 0), (.17, -.2, 0), (-.02, .1, 2)]:
        disc(p, x, z, .22, GOLD_I, l); disc(p, x, z, .15, GOLD_L, l + 1); rect(p, x - .03, z - .09, x + .03, z + .09, GOLD_I, l + 2)


def d_medicine(p):
    rect(p, -.1, -.34, .1, .34, WHITE); rect(p, -.34, -.1, .34, .1, WHITE)
    disc(p, 0, 0, .13, GREEN, 1); poly2(p, [(0, .02), (.2, .16), (.3, .34), (.1, .27)], GREEN_D, 1)


def d_stone(p):
    for x, z in [(-.2, -.2), (.2, -.2), (0, .12)]:
        p.box((.4, .16, .22), (x, Y, z), STONE_I, bevel=.04)


def d_pop(p):
    ell(p, 0, -.3, .3, .24, BLUE, 0)                 # erste Person: Körper
    disc(p, 0, .2, .18, GOLD_L, 1)                   #  Kopf
    ell(p, .3, -.3, .18, .16, RED, -1)              # zweite Person hinten
    disc(p, .3, .08, .1, GOLD_L, 1)


def d_age(p):
    rect(p, -.42, -.42, -.12, -.14, BLUE_L)
    rect(p, -.12, -.42, .18, .04, BLUE)
    rect(p, .18, -.42, .42, .28, GOLD_I)


def d_attack(p):
    arrow(p, (-.36, -.36), (.36, .36), RED_D, RED, hl=.22, hw=.17, rad=.06)


def d_stop(p):
    poly2(p, [(math.cos(math.radians(22.5 + 45 * k)) * .44, math.sin(math.radians(22.5 + 45 * k)) * .44) for k in range(8)], RED)
    rect(p, -.3, -.06, .3, .06, WHITE, 1)


def d_rally(p):
    rect(p, -.26, -.45, -.18, .45, WOOD_ID)
    poly2(p, [(-.18, .45), (.4, .3), (-.18, .12)], YELLOW, 1)


def d_repair(p):
    rect(p, -.3, .24, .3, .4, IRON_I)                   # Hammerkopf
    rect(p, -.05, -.42, .05, .3, WOOD_I, 1)             # Stiel davor
    rect(p, -.3, .2, -.22, .24, WOOD_I, 1)


def d_delete(p):
    stroke(p, [(-.3, -.3), (.3, .3)], .07, RED)
    stroke(p, [(-.3, .3), (.3, -.3)], .07, RED)


def d_ungarrison(p):
    stroke(p, [(-.4, -.4), (-.4, .05)], .04, WOOD_I)
    stroke(p, [(.4, -.4), (.4, .05)], .04, WOOD_I)
    stroke(p, [(-.4, -.4), (.4, -.4)], .04, WOOD_I)
    arrow(p, (0, -.3), (0, .44), GREEN, GREEN, hl=.2, hw=.14, rad=.045, lay=0)


def d_hold(p):
    stroke(p, arc(0, .22, .14, 0, 360, 14), .04, STEEL_I)          # Ring
    stroke(p, [(0, .36), (0, -.36)], .04, STEEL_I)                 # Schaft
    stroke(p, [(-.2, .02), (.2, .02)], .045, STEEL_I)              # Querbalken
    stroke(p, arc(0, -.1, .3, 180, 270, 8), .04, STEEL_I)          # Bogenarme
    stroke(p, arc(0, -.1, .3, 270, 360, 8), .04, STEEL_I)


def d_loom(p):
    rect(p, -.4, -.42, .4, .42, WOOD_ID, 0)
    rect(p, -.36, -.38, .36, .38, INDIGO, 0)
    rect(p, -.36, .2, .36, .36, RED, 1)
    rect(p, -.36, -.06, .36, .14, YELLOW, 1)
    rect(p, -.36, -.3, .36, -.12, BLUE, 1)


def d_wheelbarrow(p):
    poly2(p, [(-.3, .2), (.3, .2), (.18, -.1), (-.18, -.1)], WOOD_I)
    disc(p, 0, -.3, .17, BLACK, 0)
    disc(p, 0, -.3, .09, STEEL_I, 1)
    stroke(p, [(-.4, .36), (-.18, .14)], .035, WOOD_ID)
    stroke(p, [(-.12, -.1), (-.08, -.2)], .03, WOOD_ID)


def d_plow(p):
    stroke(p, [(-.38, .36), (.02, -.02)], .04, WOOD_I)
    poly2(p, [(.02, -.04), (.4, -.36), (.02, -.36)], STEEL_I)
    stroke(p, [(-.2, .14), (0, .02)], .03, WOOD_ID)


def d_crops(p):
    rect(p, -.44, -.42, .44, -.2, SOIL)
    for x in (-.22, 0, .22):
        stroke(p, [(x, -.2), (x, .2)], .03, GREEN_D)
        ell(p, x - .1, .12, .12, .05, FOLIAGE, 0)
        ell(p, x + .1, .24, .12, .05, FOLIAGE, 1)


def d_axe(p):
    stroke(p, [(0, -.42), (.05, .2)], .04, WOOD_I)
    poly2(p, [(.05, .1), (.42, .32), (.38, .45), (-.02, .3)], STEEL_I, 0)
    poly2(p, [(.05, .1), (-.32, .32), (-.28, .45), (-.02, .3)], STEEL_I, 1)


def d_saw(p):
    rect(p, -.3, -.1, .45, .12, STEEL_I)
    for k in range(8):
        x = -.3 + k * .094
        poly2(p, [(x, -.1), (x + .094, -.1), (x + .047, -.22)], STEEL_I, 1)
    rect(p, -.46, .12, -.3, .4, WOOD_I)


def _nugget_gold(p, pos):
    ell(p, pos[0], pos[1], .14, .11, GOLD_I, 0)
    ell(p, pos[0] - .03, pos[1] + .03, .05, .03, GOLD_L, 1)


def _nugget_stone(p, pos):
    rect(p, pos[0] - .14, pos[1] - .1, pos[0] + .14, pos[1] + .1, STONE_I, 0)


def pickaxe(p, nugget, nugget_pos):
    stroke(p, [(0, -.42), (0, .3)], .04, WOOD_I)
    stroke(p, arc(0, 0, .36, 20, 160, 10), .045, STEEL_I)
    nugget(p, nugget_pos)


def d_goldmining(p):
    pickaxe(p, _nugget_gold, (.3, -.3))


def d_stonemining(p):
    pickaxe(p, _nugget_stone, (.3, -.3))


def d_sword1(p):
    sword(p, (0, 0), 0, s=.95)


def d_sword2(p):
    sword(p, (0, 0), -40, grip=GOLD_I, s=.8, lay=0)
    sword(p, (0, 0), 40, grip=GOLD_I, s=.8, lay=1)


def d_armor1(p):
    poly2(p, [(-.36, .38), (-.14, .48), (.14, .48), (.36, .38), (.3, -.1), (0, -.44), (-.3, -.1)], STEEL_I, 0)
    stroke(p, [(0, .42), (0, -.4)], .02, IRON_I)
    rect(p, -.3, .1, .3, .16, LEATHER_I, 1)


def d_armor2(p):
    p.ball(.34, (0, Y, .02), STEEL_I, seg=10, rings=6, squash=(1, .8, .9))
    rect(p, -.36, -.3, .36, -.18, IRON_I, 0)
    rect(p, -.03, -.2, .03, .1, IRON_I, 1)
    rect(p, -.2, -.15, .2, -.05, BLACK, 8)              # Sehschlitz auf der Kuppel
    ell(p, 0, .36, .08, .12, CREST, 1)


def d_arrow1(p):
    arrow(p, (-.38, -.38), (.38, .38), WOOD_I, STEEL_I, hl=.2, hw=.14)


def d_arrow2(p):
    for x in (-.25, 0, .25):
        arrow(p, (x, -.4), (x, .4), WOOD_I, STEEL_I, hl=.2, hw=.12, rad=.03)


def _shield_pts(cx, scale=1.0):
    return [(cx + x * scale, z * scale) for x, z in [(-.36, .36), (.36, .36), (.36, -.05), (0, -.45), (-.36, -.05)]]


def d_shield1(p):
    poly2(p, _shield_pts(0, 1.12), GOLD_I, -1)               # Goldrand
    poly2(p, _shield_pts(0), BLUE, 0)
    rect(p, -.04, -.36, .04, .32, GOLD_L, 1)
    rect(p, -.3, .06, .3, .14, GOLD_L, 1)


def d_shield2(p):
    disc(p, 0, 0, .42, WHITE, -1)
    disc(p, 0, 0, .36, RED, 0)
    rect(p, -.36, -.03, .36, .03, WHITE, 1)
    disc(p, 0, 0, .1, GOLD_L, 1)


def d_horseshoe(p):
    stroke(p, arc(0, .1, .32, 180, 360, 14), .07, STEEL_I)
    for a in (200, 240, 280, 320):
        ell(p, .32 * math.cos(math.radians(a)), .1 + .32 * math.sin(math.radians(a)), .03, .03, IRON_I, 2)


def d_masonry(p):
    for x in (-.33, 0, .33):
        p.box((.3, .16, .18), (x, Y, -.24), BRICK, bevel=.02)
    for x in (-.16, .16):
        p.box((.3, .16, .18), (x, Y, -.02), BRICK, bevel=.02)
    for x in (-.33, 0, .33):
        p.box((.3, .16, .18), (x, Y, .2), BRICK, bevel=.02)


def d_ballistics(p):
    rect(p, -.42, -.44, .42, -.36, WOOD_ID)
    disc(p, -.3, -.44, .1, WOOD_I, 1)
    disc(p, .3, -.44, .1, WOOD_I, 1)
    stroke(p, [(-.2, -.38), (.2, .3)], .045, WOOD_I)
    disc(p, .2, .3, .08, IRON_I, 1)
    p.ball(.08, (.22, Y, .46), STONE_I, seg=7, rings=4)


def d_conscription(p):
    disc(p, 0, 0, .36, RED_D, -1)
    disc(p, 0, 0, .28, WHITE, 0)
    stroke(p, [(-.3, .25), (-.15, .12), (0, .25), (.15, .12), (.3, .25)], .02, GOLD_I)
    stroke(p, [(-.3, -.25), (-.15, -.12), (0, -.25), (.15, -.12), (.3, -.25)], .02, GOLD_I)
    stroke(p, [(-.44, .44), (-.2, .2)], .03, WOOD_I)


def d_testudo(p):
    for i, x in enumerate((-.3, 0, .3)):
        lay = 1 if i == 1 else 0
        poly2(p, _shield_pts(x, 1.08), IRON_I, lay - 1)
        poly2(p, _shield_pts(x, 1.0), RED if i != 1 else RED_D, lay)
        stroke(p, [(x, .32), (x, -.3)], .018, GOLD_I, lay + 1)


def d_shieldwall(p):      # überlappende Rundschilde
    for i, x in enumerate((-.3, .3, 0)):
        lay = 0 if i < 2 else 2
        disc(p, x, -.02, .25, IRON_I, lay)
        disc(p, x, -.02, .215, RED if i == 2 else BLUE, lay + 1)
        disc(p, x, -.02, .07, GOLD_I, lay + 2)
    for x in (-.3, 0, .3):
        stroke(p, [(x, .2), (x, .42)], .02, LEATHER_I, 0)


def d_cranewing(p):       # Flügel nach vorn, Mitte zurück
    for s in (-1, 1):
        for k in range(1, 4):
            disc(p, .115 * k * s, -.26 + .055 * k * k, .06, GOLD_I, 2)
        stroke(p, [(0, -.28), (.16 * s, -.18), (.30 * s, .06), (.38 * s, .34)], .02, RED, 0)
    disc(p, 0, -.26, .075, GOLD_L, 2)


def d_patrol(p):          # Hin und her
    arrow(p, (-.36, .16), (.36, .16), GOLD_I, GOLD_L, hl=.2, hw=.15, rad=.05); arrow(p, (.36, -.16), (-.36, -.16), GOLD_I, GOLD_L, hl=.2, hw=.15, rad=.05)


def d_move(p):
    arrow(p, (-.36, -.36), (.36, .36), GOLD_I, GOLD_L, hl=.22, hw=.17, rad=.06)


def d_aggressive(p):      # Auge mit roter Iris: greift an, was es sieht
    stroke(p, arc(0, -.28, .46, 35, 145, 12), .045, STEEL_I); stroke(p, arc(0, .28, .46, 215, 325, 12), .045, STEEL_I); disc(p, 0, 0, .16, RED, 2); disc(p, 0, 0, .07, IRON_I, 4)


def d_defend(p):          # Schild
    poly2(p, [(-.3, .32), (.3, .32), (.3, 0), (.18, -.24), (0, -.38), (-.18, -.24), (-.3, 0)], STEEL_I); poly2(p, [(-.22, .24), (.22, .24), (.22, 0), (.13, -.18), (0, -.28), (-.13, -.18), (-.22, 0)], RED, 2)


def d_passive(p):         # Weiße Fahne
    stroke(p, [(-.24, .4), (-.24, -.4)], .035, LEATHER_I); poly2(p, [(-.22, .38), (.34, .3), (.24, .14), (.34, -.04), (-.22, .02)], WHITE, 2)


def d_explore(p):         # Kompass
    disc(p, 0, 0, .37, GOLD_I, 0, seg=24)
    disc(p, 0, 0, .31, LEATHER_I, 1, seg=24)
    poly2(p, [(0, .28), (.075, 0), (-.075, 0)], RED, 3)
    poly2(p, [(0, -.28), (-.075, 0), (.075, 0)], GOLD_L, 3)
    disc(p, 0, 0, .035, IRON_I, 4)


def d_plunder(p):
    ell(p, 0, -.14, .34, .3, LEATHER_I, 0)
    rect(p, -.1, .14, .1, .24, LEATHER_I, 1)
    stroke(p, [(-.12, .24), (.12, .24)], .02, GOLD_I)
    disc(p, -.22, .3, .09, GOLD_I, 1)
    disc(p, .04, .36, .09, GOLD_L, 1)
    disc(p, .24, .24, .09, GOLD_I, 1)


def d_bushido(p):
    disc(p, 0, -.02, .36, RED, -1)
    sword(p, (0, 0), 45, grip=BLACK, blade=BLADE, guard=BLACK, s=.9, lay=0)



def _leaf(p, phi):
    r = .3
    x, z = r * math.cos(math.radians(phi)), r * math.sin(math.radians(phi))
    p.ball(.05, (x, Y, z), FOLIAGE, seg=6, rings=4, squash=(.5, .35, 1.4), r=rot(y=-phi))


def _laurel(p):
    for k in range(-60, 61, 20):       # rechter Bogen
        _leaf(p, k)
    for k in range(120, 241, 20):      # linker Bogen
        _leaf(p, k)


def emblem_roman(name):
    m = Model(name); p = m.part("base")
    plate(p, "#7a1e1e")
    _laurel(p)
    p.ball(.15, (0, Y, 0), GOLD_I, seg=10, rings=6, squash=(1, .7, 1))   # Helm
    poly2(p, [(-.06, .12), (.06, .12), (.1, .3), (-.1, .3)], CREST, 1)  # Helmbusch
    m.finish(ground=False)


def _axe(p, deg, lay):
    stroke(p, rot2([(0, -.42), (0, .36)], deg), .035, WOOD_I, lay + 1)
    poly2(p, rot2([(0, .12), (.24, .3), (.2, .4), (0, .3)], deg), STEEL_I, lay)
    poly2(p, rot2([(0, .12), (-.24, .3), (-.2, .4), (0, .3)], deg), STEEL_I, lay)


def emblem_viking(name):
    m = Model(name); p = m.part("base")
    plate(p, "#1d3557")
    _axe(p, 40, 0)
    _axe(p, -40, 1)
    disc(p, 0, 0, .06, GOLD_L, 2)
    m.finish(ground=False)


def emblem_japan(name):
    m = Model(name); p = m.part("base")
    disc(p, 0, 0, .46, GOLD_I, -1)
    disc(p, 0, 0, .4, INDIGO, 0)
    for k in range(5):
        a = math.radians(72 * k)
        p.ball(.15, (math.sin(a) * .19, Y, math.cos(a) * .19), PETAL, seg=8, rings=4,
               squash=(.5, .4, .9), r=rot(y=72 * k))
    disc(p, 0, 0, .08, CREST, 2)
    m.finish(ground=False)


def emblem_mongol(name):
    """Rossschweif-Standarte vor Himmelsblau"""
    m = Model(name); p = m.part("base"); disc(p, 0, 0, .46, GOLD_I, -1); disc(p, 0, 0, .4, Mat("Sky", "#2c5d94", PLAIN), 0)
    p.box((.035, .05, .62), (0, Y - .02, .02), WOOD_I); hair = Mat("Tail", "#17130f", PLAIN)
    for k in range(7): x = (k - 3) * .05; poly2(p, [(x * .8 - .03, .12), (x * .8 + .03, .12), (x * 1.5 + .022, -.12), (x * 1.35, -.26 + abs(x) * .5), (x * 1.5 - .022, -.12)], hair, 2)
    p.box((.3, .07, .05), (0, Y - .03, .13), GOLD_L)
    for x, h in ((-.1, .12), (0, .17), (.1, .12)): poly2(p, [(x - .025, .16), (x + .025, .16), (x, .16 + h)], GOLD_L, 3)
    m.finish(ground=False)


def emblem_aztec(name):
    """Sonnenscheibe mit Federkranz und gestufter Pyramide"""
    m = Model(name); p = m.part("base"); disc(p, 0, 0, .46, GOLD_I, -1); disc(p, 0, 0, .4, Mat("Jadeite", "#145e55", PLAIN), 0); lime, red = Mat("LimeI", "#efe6d0", PLAIN), Mat("CinnabarI", "#c23d27", PLAIN)
    for k in range(9): a = math.radians(-80 + 20 * k); p.poly([(-.03, .1), (.03, .1), (.045, .29), (0, .36), (-.045, .29)], .03, (0, Y - .05, -.02), GOLD_L if k % 2 else red, r=rot(y=-80 + 20 * k))
    for i, w in enumerate((.56, .42, .28)): p.box((w, .06, .1), (0, Y - .08, -.24 + i * .1), lime); p.box((w - .02, .065, .025), (0, Y - .08, -.215 + i * .1), red)
    p.box((.1, .075, .3), (0, Y - .085, -.14), GOLD_L); p.box((.16, .07, .12), (0, Y - .08, .07), lime); m.finish(ground=False)


def d_sun(p):         # Sonnenscheibe mit Strahlen
    for k in range(8): a = math.radians(45 * k); poly2(p, [(math.sin(a + .28) * .2, math.cos(a + .28) * .2), (math.sin(a - .28) * .2, math.cos(a - .28) * .2), (math.sin(a) * .36, math.cos(a) * .36)], GOLD_L, 0)
    disc(p, 0, 0, .2, GOLD_L, 1); disc(p, 0, 0, .12, Mat("SunRed", "#c9402a", PLAIN), 2); disc(p, 0, 0, .05, GOLD_L, 3)


def d_rain(p):        # Wolke und Tropfen
    w, b = Mat("CloudI", "#dfe7ea", PLAIN), Mat("DropI", "#58b4d8", PLAIN)
    for x, z, r in ((-.17, .13, .12), (0, .19, .15), (.18, .12, .12)): disc(p, x, z, r, w, 1)
    p.box((.4, .1, .1), (0, Y - .01, .07), w)
    for x, z in ((-.2, -.12), (0, -.2), (.2, -.12), (-.1, -.32), (.1, -.32)): poly2(p, [(x, z + .11), (x + .045, z), (x, z - .045), (x - .045, z)], b, 2)


def d_serpent(p):     # Federschlange
    g, r = Mat("SerpentI", "#35a56f", PLAIN), Mat("TongueI", "#d2432e", PLAIN); stroke(p, [(-.3, -.26), (-.08, -.32), (.1, -.2), (0, -.06), (-.18, .04), (-.12, .2), (.08, .2)], .055, g, 1); [disc(p, x, z, .055, g, 1) for x, z in ((-.3, -.26), (-.08, -.32), (.1, -.2), (0, -.06), (-.18, .04), (-.12, .2))]; disc(p, .13, .2, .1, g, 2); disc(p, .15, .24, .025, GOLD_L, 4); stroke(p, [(.2, .16), (.33, .12)], .015, r, 2)
    for k in range(5): a = math.radians(-70 + 26 * k); poly2(p, [(.08 + math.sin(a - .16) * .1, .24 + math.cos(a - .16) * .08), (.08 + math.sin(a + .16) * .1, .24 + math.cos(a + .16) * .08), (.08 + math.sin(a) * .22, .24 + math.cos(a) * .16)], GOLD_L if k % 2 else r, 1)


def d_favor(p):       # Räucherschale mit Flamme
    poly2(p, [(-.26, -.02), (.26, -.02), (.15, -.2), (-.15, -.2)], GOLD_L, 1); p.box((.36, .1, .06), (0, Y, -.24), GOLD_L); poly2(p, [(-.15, .0), (.15, .0), (.17, .12), (.05, .22), (0, .37), (-.09, .2), (-.17, .12)], Mat("FlameI", "#f07a28", PLAIN), 2); poly2(p, [(-.07, .0), (.07, .0), (.07, .08), (0, .2), (-.07, .08)], Mat("FlameCoreI", "#ffd65a", PLAIN), 3)


def d_fortify(p):     # Mauer mit Zinnen und Palisadenpfahl
    for x in (-.24, 0, .24): p.box((.16, .16, .16), (x, Y, .12), STONE_I)
    p.box((.66, .16, .3), (0, Y, -.1), STONE_I); p.box((.18, .18, .2), (0, Y, -.16), IRON_I)


def d_arm(p):         # Beil und Schild
    disc(p, -.08, -.04, .24, WOOD_I, 0); disc(p, -.08, -.04, .07, STEEL_I, 2); _axe(p, -35, 3)


def d_work(p):        # Hacke und Ähre
    stroke(p, [(-.26, -.3), (.18, .26)], .035, WOOD_I, 1); poly2(p, [(.02, .3), (.3, .08), (.34, .16), (.1, .38)], STEEL_I, 2)
    for k in range(4): disc(p, .24 - k * .045, -.3 + k * .09, .05, GOLD_L, 1)


def d_shelter(p):     # Glocke
    poly2(p, [(-.24, -.16), (-.15, -.02), (-.13, .18), (0, .28), (.13, .18), (.15, -.02), (.24, -.16)], GOLD_L, 1); p.box((.54, .12, .06), (0, Y, -.18), GOLD_L); disc(p, 0, -.27, .07, IRON_I, 1); disc(p, 0, .31, .05, IRON_I, 0)


def _dots(l):
    return lambda p: [disc(p, x, z, .062, GOLD_L, 1) for x, z in l]


FORM = [[(x * .17, z * .17) for x in (-1, 0, 1) for z in (-1, 0, 1)], [(x * .155, z * .16) for x in (-2, -1, 0, 1, 2) for z in (-.5, .5)], [(x * .16, z * .15) for x in (-.5, .5) for z in (-2, -1, 0, 1, 2)],
        [(0, .28), (-.13, .1), (.13, .1), (-.26, -.08), (0, -.08), (.26, -.08)], [(-.28, .24), (.05, .28), (.3, .1), (-.08, .02), (-.3, -.16), (.16, -.2)]]


# ---- Liste ----
def _plated(col, draw):
    return lambda name: mk(name, col, draw)


ECO = "#5b3d22"
MIL = "#3a1b1b"
NEU = "#2b2b33"
GRN = "#1f4d2a"
BLU = "#1b2c4c"

JOBS = {
    "icon_fortify": _plated(NEU, d_fortify), "icon_arm": _plated(MIL, d_arm), "icon_shelter": _plated(ECO, d_shelter), "icon_work": _plated(ECO, d_work),
    **{f"icon_form{i}": _plated(BLU, _dots(l)) for i, l in enumerate(FORM)},
    "icon_shieldwall": _plated(MIL, d_shieldwall), "icon_cranewing": _plated(MIL, d_cranewing), "icon_explore": _plated(BLU, d_explore),
    "icon_food": _plated(ECO, d_food),
    "icon_wood": _plated(GRN, d_wood),
    "icon_gold": _plated(ECO, d_gold),
    "icon_coinage": _plated(ECO, d_coinage),
    "icon_medicine": _plated(GRN, d_medicine),
    "icon_stone": _plated(NEU, d_stone),
    "icon_pop": _plated(BLU, d_pop),
    "icon_age": _plated(BLU, d_age),
    "icon_attack": _plated(NEU, d_attack),
    "icon_stop": _plated(NEU, d_stop),
    "icon_rally": _plated(BLU, d_rally),
    "icon_repair": _plated(NEU, d_repair),
    "icon_delete": _plated(NEU, d_delete),
    "icon_ungarrison": _plated(BLU, d_ungarrison),
    "icon_hold": _plated(BLU, d_hold),
    "icon_patrol": _plated(BLU, d_patrol), "icon_move": _plated(NEU, d_move), "icon_aggressive": _plated(NEU, d_aggressive), "icon_defend": _plated(BLU, d_defend), "icon_passive": _plated(NEU, d_passive),
    "icon_loom": _plated(ECO, d_loom),
    "icon_wheelbarrow": _plated(ECO, d_wheelbarrow),
    "icon_plow": _plated(ECO, d_plow),
    "icon_crops": _plated(GRN, d_crops),
    "icon_axe": _plated(GRN, d_axe),
    "icon_saw": _plated(GRN, d_saw),
    "icon_goldmining": _plated(ECO, d_goldmining),
    "icon_stonemining": _plated(ECO, d_stonemining),
    "icon_sword1": _plated(MIL, d_sword1),
    "icon_sword2": _plated(MIL, d_sword2),
    "icon_armor1": _plated(MIL, d_armor1),
    "icon_armor2": _plated(MIL, d_armor2),
    "icon_arrow1": _plated(MIL, d_arrow1),
    "icon_arrow2": _plated(MIL, d_arrow2),
    "icon_shield1": _plated(MIL, d_shield1),
    "icon_shield2": _plated(MIL, d_shield2),
    "icon_horseshoe": _plated(ECO, d_horseshoe),
    "icon_masonry": _plated(NEU, d_masonry),
    "icon_ballistics": _plated(MIL, d_ballistics),
    "icon_conscription": _plated(MIL, d_conscription),
    "icon_testudo": _plated(MIL, d_testudo),
    "icon_plunder": _plated(NEU, d_plunder),
    "icon_bushido": _plated("#2a1717", d_bushido),
    "emblem_roman": emblem_roman,
    "emblem_viking": emblem_viking,
    "emblem_japan": emblem_japan,
    "emblem_mongol": emblem_mongol, "emblem_aztec": emblem_aztec, "icon_favor": _plated(MIL, d_favor), "icon_sun": _plated(BLU, d_sun), "icon_rain": _plated(BLU, d_rain), "icon_serpent": _plated(MIL, d_serpent),
}
