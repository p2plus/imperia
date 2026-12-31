"""IMPERIA – Werkstätten: Fischerhütte, Försterei, Backhaus, Schmelzhütte. Der Baukörper kommt aus dem Stil des Volkes, die Arbeit davor ist überall dieselbe.
Front = -Y, 2×2 Kacheln, Mitte im Ursprung."""
import math
from kit import (Model, Mat, rot, TEAM, STONE, WOOD, WOOD_DARK, WOOD_LIGHT, STEEL, IRON, LINEN, LEATHER, LEAFM, FIRE, DARK, PLAIN, CLOTH, SOILM)
import buildings as B
import steppe as S
import valley as V
from details import patch, clutter

FISH = Mat("Fish", "#9fb2ba", PLAIN); FISH_D = Mat("FishBack", "#5d7480", PLAIN); NET = Mat("Net", "#8d8264", CLOTH); BREAD = Mat("Bread", "#c98d45", PLAIN); CLAYO = Mat("OvenClay", "#b98a62", B.PLASTER); COAL = Mat("Coal", "#24211f", PLAIN); SEEDL = Mat("Seedling", "#5f9440", PLAIN)
CONIFER = Mat("Conifer", "#3f6d3a", PLAIN)


def body(p, f, w=1.0, d=.8, h=.56, x=.3, y=.45):
    """Haus des Volkes: Halle, Jurte oder Putzbau mit Palmdach"""
    if f == "mongol": S.yurt(p, x, y, .03, min(w, d) * .56, .42, .3)
    elif f == "aztec": V.step(p, x, y, 0, w + .15, d + .15, .12, frieze=False); V.cella(p, x, y, .12, w, d, h * .9)
    else: B.hall(p, f, w, d, h, (x, y, .03), 'x', wins=(2, 1), rh={"roman": .3, "viking": .7, "japan": .42}[f], over=.12, dw=.26, dh=.4)


def start(name, shade=1.25):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); patch(p, 1.95, 1.95, SOILM.tint(shade)); clutter(p, 1.95, 1.95, 12); return f, m, p


def fish(p, x, y, z, r=0, s=1.0):
    with p.at((x, y, z), rot(z=r)):
        p.ball(.055 * s, (0, 0, 0), FISH, seg=8, rings=5, squash=(.42, .8, 2.0)); p.ball(.05 * s, (0, .012 * s, .01), FISH_D, seg=8, rings=4, squash=(.38, .7, 1.9)); p.poly([(-.045 * s, -.05 * s), (.045 * s, -.05 * s), (0, .03 * s)], .01, (0, 0, -.12 * s), FISH_D, r=rot(z=90))


def fishery(name):
    f, m, p = start(name, 1.4); body(p, f)
    # Trockengestell mit Fischen
    for x in (-.85, -.05): p.tube([(x, -.62, 0), (x + .03, -.52, .62)], .022, WOOD_DARK, seg=6); p.tube([(x, -.42, 0), (x + .03, -.52, .62)], .022, WOOD_DARK, seg=6)
    for z in (.6, .4): p.tube([(-.88, -.52, z), (-.0, -.52, z)], .014, WOOD_LIGHT, seg=5)
    for i in range(6): fish(p, -.76 + i * .125, -.53, .46, 0)
    for i in range(5): fish(p, -.7 + i * .125, -.53, .26, 0, .9)
    # Kahn, an Land gezogen, mit Netz und Riemen
    with p.at((.52, -.62, .06), rot(z=78)):
        n = 9
        for i in range(n):
            t = i / (n - 1) * 2 - 1; w = .17 * (1 - abs(t) ** 2.4) + .015; z = .10 + .07 * t * t
            for sx in (-1, 1): p.box((.03, .13, .15), (sx * w, t * .5, z), WOOD if i % 2 else WOOD.tint(.88), r=rot(y=sx * 18))
            p.box((w * 1.9, .13, .025), (0, t * .5, .03 + .05 * t * t), WOOD_DARK)
        for y in (-.2, .18): p.box((.32, .07, .02), (0, y, .15), WOOD_LIGHT)
        p.ball(.12, (0, .0, .13), NET, seg=8, rings=5, squash=(1.0, 1.3, .5)); p.tube([(.1, -.45, .2), (-.06, .5, .24)], .012, WOOD_LIGHT, seg=5)
    B.barrel(p, -.75, -.05); B.barrel(p, -.58, .02, 0, .08, .2); p.box((.26, .2, .12), (-.72, .28, .07), WOOD); [fish(p, -.78 + k * .06, .28, .16, 90 + k * 9, .8) for k in range(3)]
    B.flag(m, -.86, .84, 0, 1.15, .32, .2); return m.finish()


def sapling(p, x, y, h, conifer=False):
    p.tube([(x, y, 0), (x, y, h * .5)], .013, WOOD_DARK, seg=5)
    if conifer:
        for k in range(3): p.cyl(.13 * h / .4 * (1 - k * .26), .005, h * .42, (x, y, h * (.38 + k * .24)), CONIFER.tint(.9 + k * .1), seg=7)
    else: p.ball(h * .26, (x, y, h * .72), SEEDL, seg=7, rings=5); p.ball(h * .18, (x + h * .14, y - .02, h * .6), SEEDL.tint(.85), seg=6, rings=4)


def forester(name):
    f, m, p = start(name, 1.1); body(p, f, .95, .76)
    # Pflanzbeet mit Setzlingen
    p.box((1.02, .74, .05), (-.36, -.52, .03), B.SOILM.tint(.72)); [p.box((1.06, .04, .09), (-.36, -.52 + s * .38, .045), WOOD) for s in (-1, 1)]; [p.box((.04, .78, .09), (-.36 + s * .53, -.52, .045), WOOD) for s in (-1, 1)]
    for i in range(5):
        for j in range(3): sapling(p, -.76 + i * .2, -.76 + j * .24, .2 + .06 * ((i * 2 + j) % 3), (i + j) % 2 == 0)
    B.logs(p, .62, -.4, 3, .6, .06, 'y'); p.box((.24, .16, .1), (.6, -.82, .06), WOOD); [sapling(p, .53 + k * .07, -.82, .22, k == 1) for k in range(3)]
    # Spaten, Gießkübel
    p.tube([(.2, -.1, 0), (.24, -.02, .52)], .013, WOOD_LIGHT, seg=5); p.box((.1, .02, .13), (.2, -.11, .06), STEEL); B.barrel(p, -.86, .02, 0, .1, .2); sapling(p, -.72, .55, .55, True); sapling(p, -.82, .82, .42)
    B.flag(m, .88, .86, 0, 1.2, .32, .2); return m.finish()


def loaf(p, x, y, z, a=0): p.ball(.05, (x, y, z), BREAD, r=rot(z=a), seg=8, rings=5, squash=(1.5, .9, .7))


def bakery(name):
    f, m, p = start(name, 1.45); body(p, f, 1.05, .8, .56, .32, .46)
    # Kuppelofen mit Glut und Schlot
    p.cyl(.36, .38, .24, (-.5, -.28, .12), STONE, seg=14); p.ball(.33, (-.5, -.28, .24), CLAYO, seg=14, rings=8, squash=(1, 1, .95)); p.cyl(.11, .11, .05, (-.5, -.6, .33), COAL, seg=12, r=rot(x=90)); p.cyl(.075, .075, .06, (-.5, -.605, .31), FIRE, seg=10, r=rot(x=90)); p.box((.34, .16, .04), (-.5, -.66, .22), STONE)
    p.cyl(.085, .07, .42, (-.5, -.16, .68), CLAYO.tint(.85), seg=9); p.cyl(.05, .05, .02, (-.5, -.16, .89), COAL, seg=8)
    # Tisch mit Broten, Schieber, Mehlsäcke, Brennholz
    p.box((.62, .28, .04), (.45, -.5, .3), WOOD_LIGHT); [p.box((.04, .04, .3), (.45 + sx * .27, -.5 + sy * .1, .15), WOOD_DARK) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(8): loaf(p, .22 + (i % 4) * .155, -.56 + (i // 4) * .12, .35, i * 23)
    p.tube([(-.14, -.72, .02), (-.2, -.2, .62)], .012, WOOD_LIGHT, seg=5); p.box((.12, .16, .015), (-.21, -.14, .68), WOOD_LIGHT, r=rot(x=-50))
    B.sack(p, .82, -.1); B.sack(p, .66, -.06, 0, .08); B.sack(p, .75, -.1, .15, .075); B.logs(p, -.72, .4, 3, .42, .045); B.flag(m, -.88, .86, 0, 1.15, .32, .2); return m.finish()


def smelter(name):
    f, m, p = start(name, .95); body(p, f, .86, .72, .52, .42, .52)
    # Rennofen: Lehmschacht mit Eisenbändern, Glutloch, Gussrinne
    p.cyl(.36, .4, .16, (-.45, .1, .08), B.STONE_D, seg=12); p.cyl(.31, .19, 1.0, (-.45, .1, .64), CLAYO.tint(.8), seg=14); [p.cyl(r, r, .04, (-.45, .1, z), IRON, seg=14) for r, z in ((.295, .32), (.262, .62), (.222, .95))]; p.cyl(.15, .15, .03, (-.45, .1, 1.145), COAL, seg=12); p.cyl(.11, .11, .03, (-.45, .1, 1.155), FIRE, seg=10)
    p.box((.2, .1, .18), (-.45, -.2, .24), COAL); p.box((.14, .06, .12), (-.45, -.235, .22), FIRE); p.box((.1, .46, .04), (-.45, -.48, .09), B.STONE_D); p.box((.05, .44, .015), (-.45, -.48, .115), B.ORE)
    [p.box((.13, .075, .05), (-.52 + (k % 2) * .15, -.82 + (k // 2) * .0, .05 + (k // 2) * .055), B.ORE, bevel=.01) for k in range(4)]
    # Blasebalg, Kohlenmeiler, Erzhaufen
    p.ball(.12, (-.02, .0, .2), LEATHER, seg=8, rings=5, squash=(1.5, .8, .8)); p.tube([(-.14, .02, .2), (-.28, .06, .22)], .022, IRON, seg=6); p.tube([(.1, .0, .22), (.3, -.06, .34)], .014, WOOD_LIGHT, seg=5)
    p.cyl(.27, .06, .3, (.55, -.42, .15), COAL.tint(1.6), seg=11); p.cyl(.05, .04, .03, (.55, -.42, .31), FIRE, seg=7); [p.tube([(.55 + math.cos(a) * .29, -.42 + math.sin(a) * .29, 0), (.55 + math.cos(a) * .07, -.42 + math.sin(a) * .07, .31)], .018, WOOD_DARK, seg=5) for a in (k * .7 for k in range(9))]
    for x, y, r in ((.1, -.72, .12), (.24, -.8, .09), (.0, -.84, .08)): p.rock(r, (x, y, r * .5), B.ORE if r != .09 else STONE, rough=.7, sub=1)
    B.flag(m, .9, -.86, 0, 1.15, .32, .2); return m.finish()


def wonder(name):
    """Weltwunder für Mods: Rundtempel mit goldener Kuppel auf drei Stufen, vier Obelisken an den Ecken. Gilt für jedes Volk"""
    m = Model(name); p = m.part("base"); M = B.MARBLE
    for w, z in ((3.86, .09), (3.4, .27)): p.box((w, w, .18), (0, 0, z), B.STONE_D if z < .2 else STONE, bevel=.02)
    p.cyl(1.5, 1.44, .18, (0, 0, .45), M, seg=32); p.cyl(1.36, 1.32, .12, (0, 0, .6), M, seg=32)
    for i in range(7): p.box((1.1, .16, .09 * (7 - i)), (0, -1.42 - i * .075, .045 * (7 - i)), M.tint(.96))
    for i in range(16):
        a = math.radians(i * 22.5 + 11.25); x, y = math.cos(a) * 1.16, math.sin(a) * 1.16
        p.cyl(.115, .115, .06, (x, y, .69), M, seg=10); p.cyl(.088, .07, 1.25, (x, y, 1.34), M, seg=10); p.cyl(.07, .12, .1, (x, y, 2.01), B.GOLD, seg=10)
    p.cyl(.86, .86, 1.4, (0, 0, 1.36), STONE.tint(1.1), seg=28); p.box((.46, .1, .85), (0, -.84, 1.08), DARK); p.box((.58, .06, .08), (0, -.88, 1.54), B.GOLD)
    p.cyl(1.32, 1.32, .16, (0, 0, 2.14), M, seg=32); p.cyl(1.38, 1.38, .06, (0, 0, 2.25), B.GOLD, seg=32); p.cyl(1.04, 1.0, .42, (0, 0, 2.46), M, seg=28)
    for i in range(12): a = math.radians(i * 30); p.box((.16, .06, .24), (math.cos(a) * 1.01, math.sin(a) * 1.01, 2.46), DARK, r=rot(z=i * 30 + 90))
    p.ball(1.0, (0, 0, 2.66), B.GOLD, seg=28, rings=14, squash=(1, 1, .82)); p.cyl(.2, .17, .24, (0, 0, 3.56), M, seg=12); p.ball(.19, (0, 0, 3.7), B.GOLD, seg=12, rings=7); p.cyl(.03, .005, .36, (0, 0, 4.0), B.GOLD, seg=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.6, sy * 1.6; p.box((.4, .4, .2), (x, y, .46), M, bevel=.015); p.box((.24, .24, 1.7), (x, y, 1.4), STONE.tint(1.15), taper=.66); p.cyl(.115, .0, .2, (x, y, 2.35), B.GOLD, seg=4, r=rot(z=45)); p.cyl(.1, .13, .08, (x, y * .72, .42), B.BRONZE, seg=9); p.ball(.075, (x, y * .72, .5), FIRE, seg=7, rings=5)
    B.flag(m, 1.2, -1.75, .36, 1.4, .4, .26); return m.finish()


JOBS = {f"{f}_{fn.__name__}": fn for f in ("roman", "viking", "japan", "mongol", "aztec") for fn in (fishery, forester, bakery, smelter)}
JOBS["roman_wonder"] = wonder
