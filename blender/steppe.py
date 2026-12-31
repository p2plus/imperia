"""Gebäude der Mongolen: Filzjurten mit Dachkranz, Seilen und bemalten Türen, Zeltdächer, Wagen, Rossschweif-Standarten.

Wird am Ende von buildings.py geladen. Gleicher Vertrag: Front = -Y, 1 Einheit = 1 Kachel, Mitte der Grundfläche im Ursprung."""
import math
from kit import (Model, Mat, rot, hi, TEAM, TEAM_PLAIN, STONE, WOOD, WOOD_DARK, WOOD_LIGHT, STEEL, IRON, BRONZE, GOLD, LEATHER, LINEN, ROCKM,
                 SOILM, FIRE, DARK, PLAIN, CLOTH, GRAIN)
import details as D
import buildings as B
from details import patch, clutter, torch, rack

FELT = Mat("Felt", "#e6dfcf", CLOTH); FELT_G = Mat("FeltGrey", "#b9ae9a", CLOTH); FELT_D = Mat("FeltDark", "#8a7a66", CLOTH)
PAINT = Mat("DoorPaint", "#c4552a", GRAIN); BLUE = Mat("SkyBlue", "#3f74a8", PLAIN); ROPE = Mat("Rope", "#a98d5f", PLAIN); HAIR = Mat("HorseHair", "#1d1815", PLAIN)
BAY, GREY, DUN = Mat("HorseBay", "#7a4a2b", PLAIN), Mat("HorseGrey", "#b7b0a6", PLAIN), Mat("HorseDun", "#b28a55", PLAIN)


def ring(p, x, y, z, r, rad, mat, n=20, a0=0, a1=360):
    k = n if hi() else 10; p.tube([(x + math.cos(math.radians(a0 + (a1 - a0) * i / k)) * r, y + math.sin(math.radians(a0 + (a1 - a0) * i / k)) * r, z) for i in range(k + 1)], rad, mat, seg=5)


def yurt(p, x, y, z, r, h, rh, felt=FELT, a=0, door=True, trim=True, seg=16):
    """Jurte: Scherengitterwand, flach gewölbtes Dach, Dachkranz (Toono). a = Drehung der Tür, 0 = nach vorn. Gibt die Höhe des Kranzes zurück."""
    with p.at((x, y, z), rot(z=a)):
        p.cyl(r * 1.05, r * 1.03, .06, (0, 0, .03), WOOD_DARK, seg=seg); p.cyl(r, r * .985, h, (0, 0, h / 2), felt, seg=seg)
        e = r * 1.045; c = r * .2; mid = r * .62; zm = h + rh * .62
        p.cyl(e, e * .99, .035, (0, 0, h), felt.tint(.86), seg=seg); p.cyl(e, mid, rh * .62, (0, 0, h + rh * .31), felt.tint(1.04), seg=seg, caps=False); p.cyl(mid, c, rh * .38, (0, 0, zm + rh * .19), felt.tint(1.08), seg=seg, caps=False)
        top = h + rh; p.cyl(c, c, .02, (0, 0, top - .005), DARK, seg=12); ring(p, 0, 0, top + .012, c, .022, PAINT, 12)
        for q in (0, 90): p.tube([(-c * math.cos(math.radians(q)), -c * math.sin(math.radians(q)), top + .01), (0, 0, top + .06), (c * math.cos(math.radians(q)), c * math.sin(math.radians(q)), top + .01)], .013, PAINT, seg=5)
        ring(p, 0, 0, h * .3, r * 1.004, .009, ROPE); ring(p, 0, 0, h * .7, r * 1.0, .009, ROPE)
        if trim:       # Saum in Teamfarbe mit Zacken unter der Traufe
            p.cyl(r * 1.022, r * 1.018, h * .15, (0, 0, h * .9), TEAM, seg=seg, caps=False)
            if hi():
                n = max(12, round(r * 24))
                for i in range(n):
                    q = 360 * i / n
                    with p.at((0, 0, 0), rot(z=q)): p.poly([(-r * math.pi / n * .92, 0), (r * math.pi / n * .92, 0), (0, -h * .13)], .008, (0, -r * 1.022, h * .835), TEAM)
        if hi():
            for i in range(10):          # Dachseile vom Kranz zur Wand
                q = math.radians(i * 36 + 18); u, v = math.cos(q), math.sin(q); p.tube([(u * c * 1.05, v * c * 1.05, top + .01), (u * (mid + .006), v * (mid + .006), zm + .008), (u * (e + .008), v * (e + .008), h + .02), (u * r * 1.012, v * r * 1.012, h * .2)], .007, ROPE, seg=4)
            for i in range(4):           # Filzflicken
                q = p.model.rng.uniform(40, 320)
                with p.at((0, 0, 0), rot(z=q)): p.box((r * .26, .012, h * .26), (0, -r * .997, h * p.model.rng.uniform(.35, .5)), felt.tint(p.model.rng.uniform(.8, .92)), bevel=.004)
        if door:
            w, dh = min(.44, r * .5), h * .82
            p.box((w + .1, .09, dh + .07), (0, -r * .985, dh / 2 + .05), WOOD_DARK, bevel=.012); p.box((w, .1, dh), (0, -r * .99, dh / 2 + .05), PAINT)
            if hi():
                p.box((.016, .11, dh), (0, -r * .99, dh / 2 + .05), WOOD_DARK)
                for s in (-1, 1):
                    for k in (.3, .7): p.box((w * .24, .012, w * .24), (s * w * .25, -r * .99 - .053, .05 + dh * k), GOLD if k > .5 else BLUE, r=rot(y=45))
            p.box((w + .16, .16, .03), (0, -r * .99 - .02, dh + .1), WOOD, bevel=.008)
    return z + h + rh


def tent(p, x, y, z, w, d, h, a=0, mat=FELT, wall=.16):
    """Firstzelt mit kurzer Seitenwand, Öffnung nach vorn; Bahnen abwechselnd in Teamfarbe"""
    with p.at((x, y, z), rot(z=a)):
        n = 6
        for s in (-1, 1):
            for i in range(n):
                y0, y1 = -d / 2 + d * i / n, -d / 2 + d * (i + 1) / n; m = TEAM if i in (0, n - 1) else mat.tint(1 - .05 * (i % 2)); sag = .02
                p.mesh([(0, y0, h), (0, y1, h), (s * w * .27, y1, wall + (h - wall) * .44 - sag), (s * w * .27, y0, wall + (h - wall) * .44 - sag), (s * w / 2, y1, wall), (s * w / 2, y0, wall), (s * (w / 2 + .03), y1, 0), (s * (w / 2 + .03), y0, 0),
                        (0, y0, h - .025), (0, y1, h - .025), (s * (w / 2 - .02), y1, 0), (s * (w / 2 - .02), y0, 0)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7), (9, 8, 11, 10), (6, 10, 11, 7), (1, 9, 10, 6, 4, 2), (0, 3, 5, 7, 11, 8)], m)
        p.poly([(-w / 2, 0), (w / 2, 0), (w / 2 - .02, wall), (0, h - .03), (-w / 2 + .02, wall)], .02, (0, d / 2 - .03, 0), mat.tint(.9)); p.poly([(-w * .3, 0), (w * .3, 0), (0, h * .8)], .02, (0, -d / 2 + .12, 0), DARK)
        for yy in (-d / 2 - .02, d / 2 + .02): p.cyl(.02, .016, h + .16, (0, yy, h / 2 + .06), WOOD_DARK, seg=6); p.ball(.028, (0, yy, h + .15), GOLD, seg=6, rings=4)
        if hi():
            for s in (-1, 1):
                for yy in (-d / 2, 0, d / 2): p.tube([(s * w * .5, yy, wall), (s * (w * .5 + .2), yy, .01)], .006, ROPE, seg=4)


def tug(p, x, y, z, h, col=HAIR):
    """Rossschweif-Standarte: Stange, Dreizack, Ring mit hängendem Haar"""
    p.cyl(.026, .018, h, (x, y, z + h / 2), PAINT, seg=7); top = z + h; p.cyl(.075, .075, .025, (x, y, top - .08), GOLD, seg=12); p.cyl(.07, .105, .32, (x, y, top - .25), col, seg=9, smooth=False)
    if hi():
        for i in range(11): q = i * 360 / 11; u, v = math.cos(math.radians(q)), math.sin(math.radians(q)); p.tube([(x + u * .07, y + v * .07, top - .09), (x + u * .115, y + v * .115, top - .26), (x + u * .10, y + v * .10, top - .46)], [.016, .02, .003], col.tint(1 + .3 * (i % 2)), seg=4)
    for s in (-1, 0, 1): p.tube([(x, y, top - .06), (x + s * .06, y, top + .02), (x + s * .05, y, top + (.16 if s == 0 else .12))], [.016, .014, .003], GOLD, seg=5)


def cart(p, x, y, z=0, a=0, load=True, s=1.0):
    """zweirädriger Ochsenkarren mit Speichenrädern"""
    with p.at((x, y, z), rot(z=a), s):
        p.box((.42, .74, .05), (0, 0, .27), WOOD, bevel=.01)
        for k in (-1, 1):
            p.tube([(k * .19, .37, .27), (k * .19, -.4, .27), (k * .13, -.86, .1)], .022, WOOD_DARK, seg=5); p.box((.03, .7, .1), (k * .2, 0, .33), WOOD_DARK); ring_y(p, k * .27, 0, .23, .21)
        p.cyl(.025, .025, .58, (0, 0, .23), WOOD_DARK, seg=6, r=rot(y=90))
        if load: p.ball(.2, (0, .08, .4), FELT_G, seg=9, rings=5, squash=(.95, 1.5, .75)); p.tube([(-.2, .08, .32), (0, .08, .56), (.2, .08, .32)], .012, ROPE, seg=4); p.cyl(.09, .09, .36, (0, -.22, .38), TEAM, seg=8, r=rot(y=90))


def ring_y(p, x, y, z, r):
    n = 14 if hi() else 9; p.tube([(x, y + math.cos(2 * math.pi * i / n) * r, z + math.sin(2 * math.pi * i / n) * r) for i in range(n + 1)], .024, WOOD_DARK, seg=5); p.cyl(.045, .045, .06, (x, y, z), IRON, seg=7, r=rot(y=90))
    for i in range(4 if hi() else 2): q = math.pi * i / (4 if hi() else 2); c, s = math.cos(q) * r, math.sin(q) * r; p.tube([(x, y - c, z - s), (x, y + c, z + s)], .011, WOOD, seg=4)


def hearth(p, x, y, z=0, pot=True):
    for i in range(8): q = i * math.pi / 4; p.rock(.05, (x + math.cos(q) * .15, y + math.sin(q) * .15, z + .03), STONE, rough=.5, sub=1)
    p.cyl(.09, .015, .2, (x, y, z + .12), FIRE, seg=6)
    if pot:
        for i in range(3): q = i * 2.1; p.tube([(x + math.cos(q) * .2, y + math.sin(q) * .2, z), (x, y, z + .46)], .012, WOOD_DARK, seg=4)
        p.ball(.085, (x, y, z + .26), IRON, seg=8, rings=5, squash=(1, 1, .8))


def drying(p, x, y, z=0, w=.7, a=0, what=LEATHER):
    """Trockengestell mit Häuten"""
    with p.at((x, y, z), rot(z=a)):
        for s in (-1, 1): p.tube([(s * w / 2, -.09, 0), (s * w / 2, .01, .5)], .016, WOOD_DARK, seg=5); p.tube([(s * w / 2, .11, 0), (s * w / 2, -.01, .5)], .016, WOOD_DARK, seg=5)
        p.tube([(-w / 2 - .05, 0, .47), (w / 2 + .05, 0, .47)], .014, WOOD, seg=5)
        for i in range(3): k = -w * .3 + i * w * .3; p.poly([(-w * .12, 0), (w * .12, 0), (w * .1, -.2), (w * .14, -.3), (0, -.26), (-w * .13, -.31), (-w * .1, -.2)], .012, (k, 0, .47), what.tint(.85 + .15 * i))


def hitch(p, x0, y0, x1, y1, z=0):
    """Anbindeseil zwischen zwei Pfosten"""
    for x, y in ((x0, y0), (x1, y1)): p.cyl(.03, .025, .62, (x, y, z + .31), WOOD_DARK, seg=6); p.ball(.035, (x, y, z + .63), PAINT, seg=6, rings=4)
    p.tube([(x0, y0, z + .56), ((x0 + x1) / 2, (y0 + y1) / 2, z + .5), (x1, y1, z + .56)], .01, ROPE, seg=4)


def ground(p, s, f=1.25, n=20): patch(p, s, s, SOILM.tint(f), .03); clutter(p, s, s, n)


def sheep(p, x, y, a, c=LINEN):
    with p.at((x, y, .03), rot(z=a)):
        p.ball(.12, (0, 0, .17), c, seg=9, rings=6, squash=(.85, 1.25, .85), rough=.25); p.ball(.055, (0, -.17, .22), HAIR.tint(1.6), seg=7, rings=5, squash=(.8, 1.2, 1))
        for sx in (-1, 1):
            for sy in (-1, 1): p.cyl(.014, .014, .12, (sx * .055, sy * .085, .06), HAIR.tint(1.6), seg=5)


def towncenter(name):
    m = Model(name); p = m.part("base"); ground(p, 3.96, 1.2, 34)
    p.cyl(1.36, 1.3, .16, (0, .42, .08), WOOD, seg=20); ring(p, 0, .42, .16, 1.31, .03, WOOD_DARK, 26); top = yurt(p, 0, .42, .16, 1.12, .82, .72, seg=20)
    for i in range(3): p.box((.8, .16, .06 * (3 - i)), (0, -.86 - i * .13, .03 * (3 - i)), WOOD_LIGHT.tint(1 - .06 * i), bevel=.01)
    for s in (-1, 1): tug(p, s * .72, -1.02, 0, 1.75); torch(p, s * .46, -1.1, .5) if hi() else None
    yurt(p, -1.4, -.75, .03, .5, .44, .3, FELT_G, 25); drying(p, 1.45, 1.35, .03, .7, 20); cart(p, 1.42, -.55, .03, 160); hearth(p, .1, -1.6, .03); B.sack(p, -.75, -1.62, .03); B.barrel(p, -.95, -1.5, .03); B.crate(p, -.6, -1.45, .03, .18)
    B.flag(m, 1.62, -1.6, .03, 2.1, .55, .34)
    a = m.part("age2"); yurt(a, 1.32, .72 + .55, .03, .56, .5, .34, FELT.tint(.95), -35); ring(a, 0, .42, 1.0, 1.165, .024, GOLD, 26); hitch(a, -1.75, .1, -1.75, 1.3, .03)
    b = m.part("age3"); b.cyl(.1, .13, .1, (0, .42, top + .06), GOLD, seg=10); b.cyl(.02, .012, .5, (0, .42, top + .34), GOLD, seg=6); b.ball(.075, (0, .42, top + .62), GOLD, seg=9, rings=6); ring(b, 0, .42, .16 + .82 + .45, .7, .02, GOLD, 22)
    for i in range(6): q = math.radians(30 + i * 60); b.tube([(math.cos(q) * .72, .42 + math.sin(q) * .72, 1.43), (math.cos(q) * .24, .42 + math.sin(q) * .24, 1.71)], .02, GOLD, seg=5)
    return m.finish()


def house(name):
    m = Model(name); p = m.part("base"); ground(p, 1.96, 1.25, 14); top = yurt(p, .05, .2, .03, .66, .48, .38); hearth(p, -.62, -.66, .03); B.sack(p, .7, -.62, .03); B.sack(p, .82, -.48, .03, .08)
    p.box((.3, .2, .16), (.42, -.72, .1), PAINT, bevel=.012); p.box((.32, .22, .02), (.42, -.72, .18), GOLD)
    a = m.part("age2"); drying(a, -.72, .55, .03, .5, 80, FELT_D); ring(a, .05, .2, .53, .695, .016, GOLD, 22)
    b = m.part("age3"); b.ball(.05, (.05, .2, top + .09), GOLD, seg=8, rings=5); b.cyl(.01, .01, .3, (.05, .2, top + .2), GOLD, seg=5); b.poly([(0, .08), (.24, .05), (.18, 0), (.24, -.05), (0, -.06)], .01, (.06, .2, top + .28), TEAM); cart(b, .78, .42, .03, 175, True, .62)
    return m.finish()


def mill(name):
    """Göpelmühle: ein Pferd geht im Kreis um den Mahlstein"""
    m = Model(name); p = m.part("base"); ground(p, 1.96, 1.35, 12); yurt(p, .42, .45, .03, .46, .4, .28, FELT_G)
    c = (-.3, -.3, .3); p.cyl(.42, .45, .14, (-.3, -.3, .1), STONE, seg=16); p.cyl(.34, .34, .03, (-.3, -.3, .18), B.HAY, seg=16); p.cyl(.035, .03, .62, (-.3, -.3, .4), WOOD_DARK, seg=7)
    s = m.part("spin", pivot=c)      # dreht sich um Y wie die Flügel: hier ein stehendes Windrad mit Filzsegeln
    p.tube([(-.3, -.3, .7), (-.3, -.3, 1.5)], .04, WOOD_DARK, seg=6); s.pivot = B.D.V(-.3, -.42, 1.42); q = (-.3, -.42, 1.42); p.cyl(.03, .03, .24, (-.3, -.36, 1.42), WOOD_DARK, seg=6, r=rot(x=90))
    for k in range(6):
        with s.at(q, rot(y=k * 60 + 10)): s.box((.026, .026, .5), (0, 0, .26), WOOD_DARK); s.poly([(0, .1), (.17, .2), (.13, .48), (0, .5)], .012, (0, 0, 0), TEAM if k % 2 else FELT)
    s.cyl(.05, .05, .09, q, IRON, seg=8, r=rot(x=90))
    for x, y, z in ((.72, -.6, 0), (.86, -.48, 0), (.78, -.58, .15), (.6, -.75, 0)): B.sack(p, x, y, z + .03)
    return m.finish()


def shelter(p, x, y, w, d, h, a=0):
    """Werkdach: Filzbahn über vier Stangen, vorn hochgezogen"""
    with p.at((x, y, 0), rot(z=a)):
        for sx in (-1, 1): p.cyl(.03, .026, h, (sx * w / 2, d / 2, h / 2), WOOD_DARK, seg=6); p.cyl(.03, .026, h * 1.25, (sx * w / 2, -d / 2, h * .625), WOOD_DARK, seg=6)
        n = 5
        for i in range(n):
            x0, x1 = -w / 2 - .08 + (w + .16) * i / n, -w / 2 - .08 + (w + .16) * (i + 1) / n; mat = TEAM if i % 2 else FELT; zf, zb = h * 1.25 + .02, h + .02; zm = (zf + zb) / 2 - .05
            p.mesh([(x0, -d / 2 - .1, zf), (x1, -d / 2 - .1, zf), (x1, 0, zm), (x0, 0, zm), (x1, d / 2 + .1, zb), (x0, d / 2 + .1, zb), (x0, -d / 2 - .1, zf - .02), (x1, -d / 2 - .1, zf - .02), (x1, 0, zm - .02), (x0, 0, zm - .02), (x1, d / 2 + .1, zb - .02), (x0, d / 2 + .1, zb - .02)],
                   [(0, 1, 2, 3), (3, 2, 4, 5), (7, 6, 9, 8), (8, 9, 11, 10), (1, 0, 6, 7), (4, 10, 11, 5), (0, 3, 5, 11, 9, 6), (1, 7, 8, 10, 4, 2)], mat)


def lumbercamp(name):
    m = Model(name); p = m.part("base"); ground(p, 1.95, 1.15, 12); shelter(p, -.2, .42, 1.1, .8, .6); B.logs(p, .1, -.5, 4, .9, .08); B.logs(p, .74, .3, 2, .7, .08, 'y'); p.cyl(.13, .15, .2, (-.65, -.45, .13), B.LOG, seg=9)
    p.tube([(-.65, -.45, .22), (-.52, -.5, .52)], .016, WOOD_LIGHT, seg=5); p.poly([(-.02, 0), (.1, .05), (.1, -.07), (-.02, -.05)], .025, (-.64, -.46, .26), STEEL); cart(p, -.25, .4, .03, 90, False, .8); B.logs(p, -.25, .4, 2, .6, .06, 'x')
    B.flag(m, -.84, -.82, 0, 1.15, .32, .2); return m.finish()


def mine(name):
    m = Model(name); p = m.part("base"); p.rock(.62, (.25, .5, .15), ROCKM, squash=(1.15, .7, 1.05), rough=.5); p.rock(.34, (.72, .1, .08), ROCKM, rough=.6); p.rock(.3, (-.4, .72, .1), ROCKM, rough=.6); p.box((.46, .3, .5), (.18, .08, .25), DARK)
    for x in (-.08, .44): p.box((.08, .1, .58), (x, -.08, .29), WOOD_DARK)
    p.box((.68, .12, .09), (.18, -.08, .6), PAINT); shelter(p, .2, -.36, .7, .5, .56); cart(p, .3, -.68, 0, 200, False, .7); p.rock(.15, (.3, -.66, .3), B.ORE, rough=.7, sub=1)
    yurt(p, -.58, -.3, .02, .34, .3, .22, FELT_G); p.rock(.13, (.78, -.6, .06), B.ORE, rough=.7, sub=1); p.rock(.11, (.84, -.38, .05), STONE.tint(1.05), rough=.7, sub=1); B.flag(m, -.8, .3, 0, 1.2, .32, .2); return m.finish()


def farmstead(name):
    m = Model(name); p = m.part("base"); ground(p, 2.98, 1.35, 26); yurt(p, -.6, .7, .03, .66, .48, .38); shelter(p, .85, .7, 1.0, 1.0, .7); p.ball(.3, (.65, .75, .2), B.HAY, seg=10, rings=6, squash=(1, 1.2, .8)); p.ball(.22, (1.08, .9, .16), B.HAY, seg=8, rings=5)
    for a, b in (((-1.35, -1.35), (.25, -1.35)), ((-1.35, -1.35), (-1.35, -.15)), ((.25, -1.35), (.25, -.75)), ((-1.35, -.15), (-.45, -.15))): B.fence(p, *a, *b, .26)
    for x, y, a, c in ((-.95, -.8, 20, LINEN), (-.35, -.95, 200, LINEN.tint(.8)), (-.6, -.5, 100, FELT), (-1.05, -.45, 290, HAIR.tint(2.2)), (-.1, -.6, 60, LINEN)): sheep(p, x, y, a, c)
    p.box((.42, .18, .1), (.85, -.35, .09), WOOD); p.box((.36, .12, .04), (.85, -.35, .14), B.WATER); cart(p, .95, -.95, .03, 210); drying(p, -1.2, .25, .03, .4, 70); B.barrel(p, .1, .15, .03); B.flag(m, 1.35, 1.35, 0, 1.6, .38, .24); return m.finish()


def trainyard(m, p): ground(p, 2.98, 1.3, 22); tug(p, -1.3, -1.28, .03, 1.3); B.flag(m, 1.32, -1.32, 0, 1.75, .46, .3)


def barracks(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); yurt(p, 0, .72, .03, .74, .55, .44); tent(p, -1.02, .35, .03, .68, 1.05, .62, 12); tent(p, 1.02, .35, .03, .68, 1.05, .62, -12)
    for x in (-.35, .3): p.cyl(.03, .03, .5, (x, -.62, .28), WOOD_DARK, seg=5); p.cyl(.09, .07, .26, (x, -.62, .41), B.HAY, seg=7); p.box((.4, .04, .04), (x, -.62, .48), WOOD); p.ball(.065, (x, -.62, .61), LINEN, seg=7, rings=5)
    with p.sub(): rack(p, 0, -1.05, .03, .62); rack(p, .75, -1.05, .03, .4, 0, "sword")
    hearth(p, -.8, -.85, .03, False); return m.finish()


def archery(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); tent(p, -.9, .55, .03, .8, 1.4, .72); yurt(p, -.85, -.62, .03, .36, .32, .24, FELT_G, 60)
    for x in (.1, .65, 1.2): B.target(p, x, 1.0, .36, .2)
    for x in (.0, 1.3): p.box((.06, .06, .5), (x, -1.0, .28), WOOD_DARK)
    p.box((1.36, .05, .05), (.65, -1.0, .35), PAINT)
    for i in range(4): p.tube([(.2 + i * .3, -1.04, .13), (.14 + i * .3, -1.07, .22), (.21 + i * .3, -1.05, .34), (.14 + i * .3, -1.07, .46), (.2 + i * .3, -1.04, .55)], .013, WOOD_LIGHT, seg=4)
    B.horse(p, .65, -.1, DUN); B.barrel(p, 1.3, -.65, .03, .08, .24); return m.finish()


def stable(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); yurt(p, -.85, .85, .03, .52, .44, .32, FELT_G); shelter(p, .55, .95, 1.5, .75, .72)
    for i, c in enumerate((BAY, GREY, DUN)): B.horse(p, .05 + i * .5, .85, c)
    hitch(p, -.55, -.35, 1.25, -.35, .03)
    for i, c in enumerate((HAIR.tint(2), BAY.tint(1.2), GREY)): B.horse(p, -.3 + i * .6, -.02, c)
    p.box((.7, .22, .14), (-.65, -.85, .11), WOOD); p.box((.62, .15, .02), (-.65, -.85, .18), B.WATER); p.ball(.24, (.7, -.95, .15), B.HAY, seg=9, rings=5, squash=(1.2, 1, .7))
    for i in range(3): p.ball(.09, (.05 + i * .2, -1.15, .3), LEATHER.tint(.8 + .2 * i), seg=8, rings=5, squash=(.9, 1.3, .55))
    p.tube([(-.08, -1.15, .24), (.55, -1.15, .24)], .02, WOOD, seg=5); p.cyl(.02, .02, .24, (-.05, -1.15, .12), WOOD_DARK, seg=5); p.cyl(.02, .02, .24, (.52, -1.15, .12), WOOD_DARK, seg=5); return m.finish()


def siegeworks(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); shelter(p, -.4, .5, 1.7, 1.4, 1.0); x0, y0 = -.4, .5
    for s in (-1, 1): p.box((.08, 1.0, .1), (x0 + s * .25, y0 - .1, .3), WOOD_LIGHT); p.box((.07, .07, .5), (x0 + s * .25, y0 - .2, .55), WOOD_LIGHT); ring_y(p, x0 + s * .34, y0 + .25, .21, .19); ring_y(p, x0 + s * .34, y0 - .45, .21, .19)
    p.box((.6, .08, .08), (x0, y0 - .2, .78), WOOD_LIGHT); p.tube([(x0, y0 + .2, .35), (x0, y0 - .55, .95)], .035, WOOD, seg=6); p.ball(.09, (x0, y0 - .58, .98), IRON, seg=7, rings=4, squash=(1, 1, .5))
    B.logs(p, 1.02, .75, 3, 1.0, .08, 'y'); cart(p, .95, -.6, .03, 185, False)
    for x, y, z in ((.86, -.6, .4), (1.04, -.65, .4), (.95, -.45, .4), (.6, -.95, .13)): p.ball(.11, (x, y, z), ROCKM, seg=8, rings=6)
    p.box((.6, .34, .05), (-.7, -.95, .4), WOOD); p.box((.2, .05, .02), (-.7, -.95, .44), STEEL)
    for sx in (-1, 1): p.box((.05, .3, .38), (-.7 + sx * .24, -.95, .2), WOOD_DARK)
    B.crate(p, -.1, -1.05, .03, .24); return m.finish()


def smithy(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); yurt(p, -.62, .7, .03, .62, .48, .36); shelter(p, .68, .1, 1.3, 1.1, .85)
    B.masonry(p, (.5, .5, .9), (.72, .72, .48), B.STONE_D, taper=.8, course=.12); p.cyl(.16, .1, .7, (.72, .72, 1.25), B.STONE_D, seg=9); p.cyl(.08, .08, .03, (.72, .72, 1.61), FIRE, seg=8); p.box((.3, .1, .24), (.72, .46, .26), DARK); p.box((.24, .08, .12), (.72, .44, .2), FIRE)
    p.cyl(.13, .14, .2, (.68, -.05, .14), B.LOG, seg=8); p.box((.3, .12, .1), (.68, -.05, .3), IRON); p.cyl(.05, .004, .16, (.45, -.05, .31), IRON, seg=6, r=rot(y=-90)); p.tube([(.7, -.06, .38), (.88, -.12, .44)], .012, WOOD_LIGHT, seg=4)
    p.ball(.13, (1.08, .45, .2), LEATHER, seg=8, rings=5, squash=(.8, 1.4, .8)); B.barrel(p, 1.2, -.3, .03, .12, .28)
    with p.sub(): rack(p, -.5, -.75, .03, .6); rack(p, .3, -1.05, .03, .5, 0, "sword")
    B.crate(p, -.95, -1.0, .03, .22); p.rock(.12, (-.95, -1.0, .27), IRON, rough=.6, sub=1); return m.finish()


def tower(name):
    m = Model(name); p = m.part("base"); q = m.part("cap", pivot=(0, 0, 1.84))
    for sx in (-1, 1):
        for sy in (-1, 1): p.tube([(sx * .42, sy * .42, 0), (sx * .33, sy * .33, 1.9)], .055, WOOD_DARK, seg=6); q.box((.06, .06, .5), (sx * .38, sy * .38, 2.3), PAINT)
    for z in (.55, 1.15):
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)): p.tube([(-.4 + z * .05, -.4 + z * .05, z - .45), (.4 - z * .05, -.4 + z * .05, z + .1)], .024, WOOD, seg=5); p.box((.78, .05, .06), (0, -.38 + z * .05, z), WOOD_DARK)
    for a in range(4):       # Filzbahnen gegen Pfeile, unten Teamfarbe
        with p.at((0, 0, 0), rot(z=a * 90)): p.box((.98, .035, .4), (0, -.48, 2.0), FELT.tint(1 - .04 * a), bevel=.012); p.poly([(-.49, 0), (-.33, -.16), (-.16, -.02), (0, -.17), (.16, -.02), (.33, -.16), (.49, 0)], .02, (0, -.505, 1.82), TEAM); p.tube([(-.49, -.5, 2.2), (.49, -.5, 2.2)], .018, WOOD_DARK, seg=5)
    B.planks(p, .96, .96, (0, 0, 1.77), D.BEAM); p.box((.94, .94, .06), (0, 0, 1.73), WOOD_DARK); q.cyl(.68, .4, .26, (0, 0, 2.64), FELT, seg=4, r=rot(z=45), smooth=False); q.cyl(.4, .05, .3, (0, 0, 2.92), FELT.tint(1.06), seg=4, r=rot(z=45), smooth=False); q.box((.98, .98, .05), (0, 0, 2.5), TEAM); q.ball(.05, (0, 0, 3.08), GOLD, seg=7, rings=5)
    for s in (-1, 1): p.tube([(s * .1, -.5, 0), (s * .07, -.42, 1.75)], .016, WOOD_LIGHT, seg=4)
    for i in range(8): p.box((.18, .025, .02), (0, -.495 + i * .01, .2 + i * .2), WOOD_LIGHT)
    B.flag(m, 0, 0, 3.05, 3.65, .36, .22); return m.finish()


def market(name):
    m = Model(name); p = m.part("base"); ground(p, 2.98, 1.3, 22); red, grn, org, blu = Mat("Fruit", "#b8322a", PLAIN), Mat("Herb", "#5c8f35", PLAIN), Mat("Orange", "#d98a2b", PLAIN), Mat("Dye", "#3d5f9a", PLAIN)
    yurt(p, -.62, .82, .03, .62, .46, .36, FELT); B.stall(p, .55, .75, B.OCHRE, (blu, B.HAY, red, grn), a=-15); B.stall(p, -.9, -.55, TEAM, (red, grn, org, red), a=15); B.stall(p, .95, -.25, TEAM, (org, GOLD, grn, B.HAY), a=60)
    for i, c in enumerate((red, blu, B.OCHRE)):       # Teppiche
        with p.at((-.1 + i * .1, -.95 + i * .32, .04 + i * .004), rot(z=-20 + i * 25)): p.box((.55, .36, .016), (0, 0, 0), c.as_(CLOTH)); p.box((.4, .22, .02), (0, 0, 0), GOLD.as_(CLOTH).tint(.8)); p.box((.3, .14, .024), (0, 0, 0), c.as_(CLOTH).tint(.7))
    camel(p, .35, -1.0, .03, 80); B.sack(p, 1.2, -.95, .03); B.sack(p, 1.08, -1.1, .03); B.crate(p, -1.25, -1.15, .03, .22); B.barrel(p, 1.25, .95, .03); B.flag(m, 1.34, -1.34, 0, 1.6, .46, .3); tug(p, -1.32, .1, .03, 1.2, BAY); return m.finish()


def camel(p, x, y, z, a, c=Mat("Camel", "#b98d57", PLAIN)):
    """zweihöckriges Trampeltier, liegend"""
    H = c.tint(.6)
    with p.at((x, y, z), rot(z=a)):
        p.ball(.17, (0, 0, .17), c, seg=10, rings=6, squash=(.85, 1.6, .9)); p.ball(.09, (0, -.1, .34), c, seg=8, rings=6, squash=(.8, .8, 1.2)); p.ball(.09, (0, .12, .34), c, seg=8, rings=6, squash=(.8, .8, 1.2)); p.ball(.05, (0, -.1, .43), H, seg=6, rings=4); p.ball(.05, (0, .12, .43), H, seg=6, rings=4)
        p.tube([(0, -.22, .2), (0, -.36, .2), (0, -.4, .36), (0, -.42, .48)], [.09, .07, .05, .045], c, seg=8); p.tube([(0, -.4, .5), (0, -.5, .48), (0, -.56, .45)], [.05, .045, .03], c, seg=7); p.tube([(0, -.33, .15), (0, -.42, .3)], .03, H, seg=5)
        for s in (-1, 1): p.tube([(s * .12, -.2, .1), (s * .15, -.32, .03), (s * .13, -.12, .03)], .03, c.tint(.9), seg=6); p.tube([(s * .12, .22, .1), (s * .16, .1, .03), (s * .13, .28, .03)], .03, c.tint(.9), seg=6)
        p.box((.32, .2, .03), (0, .01, .33), TEAM, bevel=.01)


def temple(name):
    """Schamanenplatz: Steinhügel (Ovoo) mit Himmelsbändern, dahinter die weiße Jurte"""
    m = Model(name); p = m.part("base"); ground(p, 2.96, 1.2, 26); yurt(p, 0, .72, .03, .76, .55, .5, FELT.tint(1.08)); g = p.model.rng
    with p.sub() as g:
        for k, (r, n, z) in enumerate(((.42, 13, .06), (.31, 10, .19), (.2, 7, .32), (.08, 3, .44))):
            for i in range(n): q = 2 * math.pi * i / n + k; p.rock(g.uniform(.1, .13), (math.cos(q) * r, -.72 + math.sin(q) * r, z), STONE.tint(g.uniform(.8, 1.1)), rough=.5, sub=1)
    p.cyl(.025, .018, 1.3, (0, -.72, .95), WOOD_DARK, seg=6); tops = (BLUE, TEAM, LINEN, BLUE, B.OCHRE, TEAM, BLUE, LINEN)
    for i, c in enumerate(tops):
        q = 2 * math.pi * i / len(tops); e = (math.cos(q) * .78, -.72 + math.sin(q) * .62, .1); a = (0, -.72, 1.5); p.tube([a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2, .7), e], .007, ROPE, seg=4)
        for t in (.2, .4, .6, .8): z = 1.5 - 1.4 * t - .1 * math.sin(t * math.pi); p.poly([(-.05, 0), (.05, 0), (.04, -.16), (0, -.12), (-.045, -.17)], .008, (e[0] * t, -.72 + (e[1] + .72) * t, z), c, r=rot(z=math.degrees(q) + 90))
    for s in (-1, 1): p.poly([(-.12, 0), (.12, 0), (.14, .6), (.05, .78), (-.1, .72)], .12, (s * 1.15, -.55, .02), B.STONE_D, bevel=.02); tug(p, s * 1.15, .55, .03, 1.45, LINEN); p.cyl(.09, .12, .22, (s * .8, -1.25, .13), BRONZE, seg=9); p.cyl(.08, .015, .18, (s * .8, -1.25, .33), FIRE, seg=6)
    p.ball(.2, (-1.12, .0, .3), PAINT, seg=12, rings=6, squash=(1, .35, 1)); p.cyl(.17, .17, .15, (-1.12, 0, .3), LINEN, seg=14, r=rot(x=90)); B.flag(m, 1.32, 1.3, .05, 1.8, .46, .3); return m.finish()


def castle(name):
    """Palast des Khans: die große Jurte auf dem Räderwagen, ringsum eine Wagenburg"""
    m = Model(name); p = m.part("base"); ground(p, 3.96, 1.15, 34)
    for a in range(4):
        with p.at((0, 0, 0), rot(z=a * 90)):
            for i in range(14):
                x = -1.62 + i * .25
                if a == 0 and abs(x) < .45: continue
                h = m.rng.uniform(.72, .9); p.cyl(.1, .1, h, (x, -1.78, h / 2), WOOD, seg=7); p.cyl(.1, .01, .18, (x, -1.78, h + .08), B.LOG_END, seg=7)
            if a: p.box((3.5, .08, .07), (0, -1.66, .6), WOOD_DARK); cart(p, -.75, -1.42, .02, 90, True, .8); cart(p, .8, -1.42, .02, 90, True, .8)
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx * 1.6, sy * 1.6; p.cyl(.3, .27, 1.35, (x, y, .68), WOOD, seg=10); p.cyl(.36, .36, .07, (x, y, 1.37), WOOD_DARK, seg=10); p.cyl(.345, .345, .24, (x, y, 1.52), FELT, seg=10, caps=False); p.cyl(.35, .35, .07, (x, y, 1.62), TEAM, seg=10, caps=False); p.cyl(.4, .06, .4, (x, y, 1.98), FELT, seg=10); p.cyl(.02, .02, .36, (x, y, 1.72), WOOD_DARK, seg=5); p.ball(.05, (x, y, 2.2), GOLD, seg=6, rings=4)
    p.box((2.3, 2.2, .16), (0, .2, .62), WOOD, bevel=.02); p.box((2.36, .06, .22), (0, -.91, .62), PAINT); p.box((2.36, .06, .22), (0, 1.31, .62), PAINT)
    for s in (-1, 1):
        for y in (-.5, .2, .9):       # sechs mannshohe Räder
            n = 16 if hi() else 10; p.tube([(s * 1.24, y + math.cos(2 * math.pi * i / n) * .36, .38 + math.sin(2 * math.pi * i / n) * .36) for i in range(n + 1)], .045, WOOD_DARK, seg=6); p.cyl(.09, .09, .14, (s * 1.24, y, .38), IRON, seg=9, r=rot(y=90))
            for i in range(4): q = math.pi * i / 4; p.tube([(s * 1.24, y - math.cos(q) * .36, .38 - math.sin(q) * .36), (s * 1.24, y + math.cos(q) * .36, .38 + math.sin(q) * .36)], .02, WOOD, seg=5)
    top = yurt(p, 0, .2, .7, 1.0, .85, .72, FELT.tint(1.05), seg=20); ring(p, 0, .2, 1.55, 1.05, .03, GOLD, 28); p.ball(.09, (0, .2, top + .12), GOLD, seg=9, rings=6); p.cyl(.02, .012, .4, (0, .2, top + .3), GOLD, seg=6)
    for i in range(6): p.box((.7, .16, .7 - i * .11), (0, -1.0 - i * .11, .35 - i * .055), WOOD_LIGHT.tint(1 - .05 * (i % 2)), bevel=.008)
    for s in (-1, 1): p.cyl(.07, .06, 1.7, (s * .5, -1.78, .85), PAINT, seg=8); tug(p, s * .95, -1.05, .7, 1.5); torch(p, s * .5, -1.88, .8)
    p.box((1.25, .14, .14), (0, -1.78, 1.66), PAINT, bevel=.02); p.poly([(-.5, 0), (.5, 0), (.4, -.24), (.2, -.16), (0, -.28), (-.2, -.16), (-.4, -.24)], .02, (0, -1.79, 1.6), TEAM); p.ball(.13, (0, -1.8, 1.84), GOLD, seg=9, rings=6, squash=(1, .5, 1))
    B.flag(m, 0, .2, top + .4, top + 1.15, .55, .36); return m.finish()


def relaystation(name):
    m = Model(name); p = m.part("base"); ground(p, 1.96, 1.3, 14); yurt(p, -.38, .4, .03, .48, .42, .3); hitch(p, .2, -.35, .9, -.35, .03); B.horse(p, .35, -.02, BAY); B.horse(p, .75, -.02, GREY); hearth(p, -.45, -.55, .03)
    p.box((.4, .14, .1), (.55, -.62, .08), WOOD); p.box((.34, .09, .02), (.55, -.62, .135), B.WATER); p.ball(.15, (.78, .65, .12), B.HAY, seg=8, rings=5, squash=(1.2, 1, .8))
    p.tube([(-.85, -.8, 0), (-.85, -.8, 1.7)], .035, WOOD_DARK, seg=6); p.box((.3, .04, .04), (-.85, -.8, 1.55), WOOD_DARK); p.ball(.09, (-.98, -.8, 1.42), BRONZE, seg=8, rings=5, squash=(1, 1, 1.2)); p.cyl(.05, .1, .08, (-.98, -.8, 1.34), BRONZE, seg=9)
    B.flag(m, -.85, -.8, 1.6, 2.3, .5, .26); return m.finish()


JOBS = {f"mongol_{fn.__name__}": fn for fn in (towncenter, house, mill, lumbercamp, mine, farmstead, barracks, archery, stable, siegeworks, smithy, tower, market, temple, castle, relaystation)}
