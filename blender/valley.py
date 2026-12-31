"""Gebäude der Azteken: Stufensockel mit Kalkputz, rote und türkise Friese, steile Palmstrohdächer, Federbanner, Schilf und Wasser.

Wird am Ende von buildings.py geladen. Gleicher Vertrag: Front = -Y, 1 Einheit = 1 Kachel, Mitte der Grundfläche im Ursprung."""
import math
from kit import (Model, Mat, rot, hi, TEAM, TEAM_PLAIN, STONE, WOOD, WOOD_DARK, WOOD_LIGHT, GOLD, LEATHER, LINEN, ROCKM, SOILM, FIRE, DARK, PLAIN, CLOTH, PLASTER, THATCH, STONEWORK)
import details as D
import buildings as B
from details import patch, clutter, torch

LIME = Mat("Lime", "#e6dcc6", PLASTER); LIME_D = Mat("LimeShade", "#c9bb9f", PLASTER); TUFF = Mat("Tuff", "#9a8b7c", STONEWORK); ROT = Mat("Cinnabar", "#ae3a26", PLAIN); TURQ = Mat("Turquoise", "#2b9a93", PLAIN); PALM = Mat("PalmThatch", "#b0945a", THATCH)
OBS = Mat("Obsidian", "#1b2126", PLAIN); JADE = Mat("Jade", "#3f8f5a", PLAIN); REED = Mat("Reed", "#7f9a4c", PLAIN); MAIZE = Mat("MaizeCob", "#e3b63a", PLAIN); PLUME = Mat("Quetzal", "#1f8f6a", PLAIN); CLAYP = Mat("ClayPot", "#b4683d", PLAIN); PETAL = Mat("Marigold", "#e8912a", PLAIN)


def ground(p, s, f=1.35, n=20): patch(p, s, s, SOILM.tint(f), .03); clutter(p, s, s, n)


def step(p, x, y, z, w, d, h, mat=LIME, frieze=True, lean=.9):
    """Eine Pyramidenstufe: geböschter Fuß (Talud), darüber die senkrechte Tafel mit Rahmen und Fries (Tablero)"""
    a = h * .5; tx, ty = 1 - (1 - lean) * min(1, .9 / w), 1 - (1 - lean) * min(1, .9 / d); p.box((w, d, a), (x, y, z + a / 2), mat.tint(.93), taper=(tx, ty)); u, v = w * tx, d * ty
    p.box((u * .985, v * .985, h - a), (x, y, z + a + (h - a) / 2), mat); p.box((u + .03, v + .03, .035), (x, y, z + h - .018), mat.tint(1.05), bevel=.008); p.box((u + .02, v + .02, .028), (x, y, z + a + .012), mat.tint(1.03))
    if frieze:
        zz, hh = z + a + (h - a) * .5, (h - a) * .42; p.box((u + .004, v + .004, hh), (x, y, zz), ROT)
        if hi():
            for s, L, side in ((-1, u, 0), (1, u, 0), (-1, v, 1), (1, v, 1)):
                n = max(3, round(L / .24))
                for i in range(n):
                    k = -L / 2 + L * (i + .5) / n; q = (x + k, y + s * (v / 2 + .006), zz) if not side else (x + s * (u / 2 + .006), y + k, zz); m = TURQ if i % 2 else LINEN; p.cyl(hh * .42, hh * .42, .016, q, m, seg=8, r=rot(x=90) if not side else rot(y=90))
    return z + h


def stairs(p, x, y, z0, w, h, run, n=None):
    """Freitreppe nach vorn, beidseits Wangen mit Kopfwürfeln. y = Vorderkante der Plattform."""
    n = n or max(3, round(h / .07))
    for i in range(n): t = (i + 1) / n; p.box((w, run * (1 - i / n), h / n + .002), (x, y - run * (1 - i / n) / 2, z0 + h * (t - .5 / n)), LIME_D.tint(1.0 + .06 * (i % 2)))
    for s in (-1, 1):
        k = w * .1 + .03; X = x + s * (w / 2 + k / 2); p.mesh([(X - k / 2, y, z0), (X + k / 2, y, z0), (X - k / 2, y - run - .04, z0), (X + k / 2, y - run - .04, z0), (X - k / 2, y, z0 + h + .03), (X + k / 2, y, z0 + h + .03), (X - k / 2, y - run - .04, z0 + .06), (X + k / 2, y - run - .04, z0 + .06)],
               [(0, 2, 3, 1), (4, 5, 7, 6), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4)], LIME); p.box((k * 1.15, k * 1.15, k * .9), (X, y - k * .4, z0 + h + k * .3), LIME.tint(1.04), bevel=.01)


def cella(p, x, y, z, w, d, h, rh=None, roof=PALM, band=ROT, dw=.3, a=0, over=.1, crest=False):
    """Haus aus Kalkputz mit steilem Palmdach oder gemaltem Dachkamm"""
    with p.at((x, y, z), rot(z=a)):
        p.box((w, d, h), (0, 0, h / 2), LIME); p.box((w + .012, d + .012, h * .22), (0, 0, h * .11), band); p.box((w + .03, d + .03, .05), (0, 0, h), WOOD_DARK if roof else LIME.tint(1.04)); dh = h * .78; p.box((dw + .1, .05, dh + .06), (0, -d / 2 - .012, dh / 2 + .02), LIME_D.tint(1.05), bevel=.01); p.box((dw, .06, dh), (0, -d / 2 - .018, dh / 2), DARK)
        p.poly([(-dw * .46, 0), (dw * .46, 0), (dw * .4, -dh * .3), (0, -dh * .42), (-dw * .4, -dh * .3)], .016, (0, -d / 2 - .056, dh), TEAM)
        if hi() and w > .8:
            for s in (-1, 1): p.cyl(.05, .05, .02, (s * w * .36, -d / 2 - .008, h * .62), TURQ, seg=8, r=rot(x=90)); p.cyl(.028, .028, .03, (s * w * .36, -d / 2 - .012, h * .62), ROT, seg=8, r=rot(x=90))
        if roof: rh = rh or h * 1.05; p.roof(w, d, rh, (0, 0, h + .02), roof, over=over, thick=.08, hip=.55 if w > d * 1.15 else .1, rows=4, axis='x' if w >= d else 'y', ridge=PALM.tint(.72))
        if crest: p.box((w * .8, d * .3, rh or .3), (0, d * .12, h + (rh or .3) / 2), LIME, taper=(.9, .8)); p.box((w * .74, d * .34, (rh or .3) * .5), (0, d * .12, h + (rh or .3) * .5), ROT, taper=(.92, .9)); merlons(p, 0, d * .12, h + (rh or .3), w * .76, 0)


def merlons(p, x, y, z, w, d, n=None, mat=LIME):
    """Schneckenförmige Zinnen, hier als gestufte Zacken; d = 0: nur eine Reihe"""
    n = n or max(3, round(w / .17))
    for s in ((-1, 1) if d else (0,)):
        for i in range(n): k = x - w / 2 + w * (i + .5) / n; yy = y + s * d / 2; p.box((w / n * .66, .06, .07), (k, yy, z + .035), mat); p.box((w / n * .34, .06, .06), (k, yy, z + .1), mat)


def plumes(p, x, y, z, r=.2, n=7, mat=PLUME, a0=-70, a1=70, tilt=0):
    """Federfächer"""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1)); u, v = math.sin(a), math.cos(a); m = (mat, TEAM_PLAIN, mat)[i % 3]
        p.poly([(-r * .07, 0), (r * .07, 0), (r * .13, r * .62), (0, r), (-r * .13, r * .62)], .012, (x + u * r * .12, y + tilt * i * .001, z + v * r * .12), m, r=rot(y=math.degrees(a)))


def pantli(p, x, y, z, h, w=.22):
    """Federstandarte: Stange, Scheibe, Fächer, hängendes Band in Teamfarbe"""
    p.cyl(.022, .017, h, (x, y, z + h / 2), WOOD_DARK, seg=6); p.cyl(w * .4, w * .4, .03, (x, y - .02, z + h), GOLD, seg=12, r=rot(x=90)); p.cyl(w * .2, w * .2, .045, (x, y - .025, z + h), TURQ, seg=10, r=rot(x=90)); plumes(p, x, y, z + h + w * .1, w * 1.15); p.poly([(-w * .3, 0), (w * .3, 0), (w * .26, -h * .3), (0, -h * .36), (-w * .26, -h * .3)], .012, (x, y - .025, z + h - w * .35), TEAM)


def brazier(p, x, y, z, s=1.0): p.cyl(.07 * s, .1 * s, .05 * s, (x, y, z + .025 * s), TUFF, seg=8); p.cyl(.05 * s, .11 * s, .13 * s, (x, y, z + .11 * s), TUFF, seg=9); p.cyl(.085 * s, .012, .2 * s, (x, y, z + .26 * s), FIRE, seg=6)


def pot(p, x, y, z=.03, r=.09, mat=CLAYP):
    p.ball(r, (x, y, z + r * .85), mat, seg=9, rings=6, squash=(1, 1, .95)); p.cyl(r * .5, r * .62, r * .4, (x, y, z + r * 1.8), mat.tint(.9), seg=9); p.cyl(r * 1.01, r * 1.01, r * .16, (x, y, z + r * .95), ROT, seg=9, caps=False)


def maize(p, x, y, z=.03, h=.5):
    p.cyl(.014, .009, h, (x, y, z + h / 2), REED, seg=5); g = p.model.rng
    for i in range(4 if hi() else 2): a = g.uniform(0, 6.28); u, v = math.cos(a), math.sin(a); b = z + h * (.25 + .17 * i); p.tube([(x, y, b), (x + u * .07, y + v * .07, b + .09), (x + u * .15, y + v * .15, b + .03)], [.012, .016, .002], REED.tint(g.uniform(.85, 1.15)), seg=4)
    p.cyl(.024, .012, .1, (x + .025, y - .015, z + h * .6), MAIZE, seg=6); p.cyl(.02, .002, .07, (x, y, z + h + .02), LINEN, seg=5)


def agave(p, x, y, z=.02, r=.16):
    for i in range(9 if hi() else 5): a = i * 6.283 / (9 if hi() else 5); u, v = math.cos(a), math.sin(a); p.tube([(x, y, z), (x + u * r * .5, y + v * r * .5, z + r * .7), (x + u * r, y + v * r, z + r * .95)], [.03, .03, .002], JADE.tint(.9 + .2 * (i % 2)), seg=4)


def mat_roof(p, x, y, w, d, h, a=0):
    """Schattendach aus Schilfmatten auf Pfosten"""
    with p.at((x, y, 0), rot(z=a)):
        for sx in (-1, 1):
            for sy in (-1, 1): p.cyl(.032, .028, h * (1.12 if sy < 0 else 1), (sx * w * .46, sy * d * .44, h * .53), WOOD_DARK, seg=6)
        n = 7
        for i in range(n): k = -w / 2 - .05 + (w + .1) * (i + .5) / n; p.box(((w + .1) / n * .97, d + .16, .035), (k, 0, h * 1.07), TEAM if i in (1, 5) else PALM.tint(.92 + .1 * (i % 2)), r=rot(x=-math.degrees(math.atan2(h * .12, d))))


def flowers(p, x, y, z, w, d, n=12):
    g = p.model.rng
    for _ in range(n if hi() else n // 3): a, b = g.uniform(-w / 2, w / 2), g.uniform(-d / 2, d / 2); p.ball(.03, (x + a, y + b, z + .06), PETAL.tint(g.uniform(.8, 1.15)), seg=6, rings=4, squash=(1, 1, .7)); p.cyl(.006, .006, .06, (x + a, y + b, z + .03), REED, seg=3)


def towncenter(name):
    m = Model(name); p = m.part("base"); ground(p, 3.96, 1.4, 30); z = step(p, 0, .35, 0, 3.0, 2.9, .34); z = step(p, 0, .5, z, 2.3, 2.1, .3); stairs(p, 0, -.55, 0, .8, .64, .95, 9)
    cella(p, 0, .65, z, 1.5, 1.05, .62, .95, dw=.38, over=.16)
    for s in (-1, 1): brazier(p, s * .78, -.35, z, 1.1); pantli(p, s * 1.0, -.95, .34, 1.15, .24); agave(p, s * 1.72, -1.65); cella(p, s * 1.62, -.95 if s < 0 else -.9, .03, .56, .62, .36, .42, a=s * -12, dw=.18, over=.07)
    pot(p, .72, -1.68); pot(p, .9, -1.55, .03, .07); B.sack(p, -.75, -1.7, .03); B.crate(p, -.95, -1.55, .03, .17); flowers(p, 0, -1.8, .03, 1.0, .16, 10); B.flag(m, 1.68, 1.62, 0, 2.1, .55, .34)
    a = m.part("age2"); merlons(a, 0, .5, .645, 2.0, 1.85, 11); brazier(a, -1.2, 1.5, .34); brazier(a, 1.2, 1.5, .34)
    for s in (-1, 1): a.box((.2, .3, .24), (s * .62, -1.62, .15), TUFF, bevel=.03); a.box((.17, .2, .14), (s * .62, -1.78, .2), TUFF, bevel=.03); a.ball(.025, (s * .57, -1.88, .24), FIRE, seg=5, rings=4); a.ball(.025, (s * .67, -1.88, .24), FIRE, seg=5, rings=4)      # Schlangenköpfe am Treppenfuß
    b = m.part("age3"); plumes(b, 0, .65, z + 1.55, .5, 11, a0=-80, a1=80); b.cyl(.15, .15, .06, (0, .6, z + 1.52), GOLD, seg=14, r=rot(x=90)); b.cyl(.075, .075, .08, (0, .6, z + 1.52), TURQ, seg=12, r=rot(x=90))
    for s in (-1, 1): b.box((.05, .02, .42), (s * .52, .1, z + .33), TEAM); b.cyl(.06, .06, .03, (s * .52, .09, z + .55), GOLD, seg=10, r=rot(x=90))
    return m.finish()


def house(name):
    m = Model(name); p = m.part("base"); ground(p, 1.96, 1.4, 14); step(p, .1, .25, 0, 1.4, 1.2, .16, frieze=False); cella(p, .1, .28, .16, 1.12, .82, .46, .66, dw=.24); stairs(p, .1, -.34, 0, .34, .15, .2, 3); pot(p, -.7, -.62); pot(p, -.55, -.76, .03, .065); agave(p, .78, -.72, .02, .14); maize(p, -.8, .1); maize(p, -.78, .4)
    a = m.part("age2"); mat_roof(a, -.68, -.12, .4, .5, .42); a.box((.3, .2, .05), (-.68, -.1, .07), TUFF)
    b = m.part("age3"); plumes(b, .1, .28, 1.24, .24, 7); b.cyl(.06, .06, .04, (.1, .25, 1.25), GOLD, seg=10, r=rot(x=90)); flowers(b, .2, -.85, .03, .6, .1, 8)
    return m.finish()


def mill(name):
    """Mahlplatz: Reibsteine, Maisspeicher auf Stelzen"""
    m = Model(name); p = m.part("base"); ground(p, 1.96, 1.45, 10)
    for sx in (-1, 1):
        for sy in (-1, 1): p.cyl(.04, .04, .4, (.38 + sx * .3, .42 + sy * .26, .2), WOOD_DARK, seg=6)
    p.cyl(.44, .5, .62, (.38, .42, .72), LIME, seg=12); p.cyl(.505, .505, .1, (.38, .42, .92), ROT, seg=12, caps=False); p.cyl(.62, .03, .55, (.38, .42, 1.3), PALM, seg=12, smooth=False); p.cyl(.64, .6, .06, (.38, .42, 1.04), PALM.tint(.8), seg=12); p.box((.2, .06, .24), (.38, -.06, .74), DARK); p.poly([(-.1, 0), (.1, 0), (0, -.16)], .012, (.38, -.1, .62), TEAM); p.tube([(.28, -.35, 0), (.32, -.06, .6)], .014, WOOD, seg=4); p.tube([(.48, -.35, 0), (.44, -.06, .6)], .014, WOOD, seg=4)
    for i in range(4): p.box((.18, .02, .02), (.38, -.29 + i * .07, .13 + i * .13), WOOD)
    mat_roof(p, -.5, -.3, .8, .9, .62)
    for y in (-.5, -.1): p.box((.34, .2, .05), (-.5, y, .16), TUFF, r=rot(y=10)); p.cyl(.03, .03, .24, (-.48, y, .21), STONE, seg=7, r=rot(x=90)); p.box((.05, .16, .13), (-.62, y, .08), TUFF); p.ball(.07, (-.3, y, .07), MAIZE, seg=7, rings=4, squash=(1, 1, .6))
    pot(p, -.82, .4, .03, .11); pot(p, -.6, .55, .03, .09); B.sack(p, .8, -.7, .03); B.sack(p, .66, -.82, .03); return m.finish()


def lumbercamp(name):
    m = Model(name); p = m.part("base"); ground(p, 1.95, 1.2, 10); mat_roof(p, -.2, .42, 1.15, .8, .66); B.logs(p, .1, -.5, 4, .9, .08); B.logs(p, .76, .3, 2, .7, .08, 'y'); B.logs(p, -.25, .42, 3, .8, .07); p.cyl(.13, .15, .2, (-.65, -.45, .13), B.LOG, seg=9)
    p.tube([(-.65, -.45, .22), (-.5, -.52, .5)], .016, WOOD_LIGHT, seg=5); p.poly([(-.02, 0), (.09, .04), (.09, -.06), (-.02, -.05)], .025, (-.64, -.46, .26), OBS); agave(p, .8, -.78, .02, .12); B.flag(m, -.84, -.82, 0, 1.15, .32, .2); return m.finish()


def mine(name):
    m = Model(name); p = m.part("base"); p.rock(.62, (.25, .5, .15), ROCKM, squash=(1.15, .7, 1.05), rough=.5); p.rock(.34, (.74, .1, .08), ROCKM, rough=.6); p.rock(.3, (-.4, .74, .1), ROCKM, rough=.6); p.box((.46, .3, .5), (.18, .08, .25), DARK)
    for x in (-.1, .46): p.box((.12, .14, .6), (x, -.08, .3), LIME); p.box((.125, .145, .1), (x, -.08, .12), ROT)
    p.box((.8, .16, .12), (.18, -.08, .66), LIME, bevel=.01); p.box((.7, .165, .05), (.18, -.08, .66), TURQ); mat_roof(p, -.55, -.35, .6, .7, .56); p.box((.4, .3, .1), (-.55, -.3, .08), TUFF); p.ball(.1, (-.55, -.3, .16), B.ORE, seg=8, rings=5, squash=(1.2, 1, .6))
    for x, y, r in ((.3, -.62, .15), (.55, -.7, .11), (.72, -.48, .12)): p.rock(r, (x, y, .06), B.ORE, rough=.7, sub=1)
    pot(p, -.1, -.75, .03, .08); B.flag(m, -.84, .3, 0, 1.2, .32, .2); return m.finish()


def farmstead(name):
    m = Model(name); p = m.part("base"); ground(p, 2.98, 1.45, 22); step(p, -.55, .7, 0, 1.6, 1.25, .16, frieze=False); cella(p, -.55, .72, .16, 1.3, .9, .5, .75, dw=.26); mat_roof(p, .9, .75, .9, 1.0, .66); pot(p, .7, .8, .03, .14); pot(p, 1.0, .95, .03, .12); pot(p, 1.05, .6, .03, .1); B.sack(p, .75, .45, .03)
    for i in range(3):
        for k in range(5): maize(p, -1.2 + k * .3, -.35 - i * .34, .03, .42 + .06 * ((i + k) % 3))
    p.box((1.6, 1.05, .05), (-.6, -.7, .03), SOILM); 
    for i in range(3): p.box((.95, .22, .07), (.88, -.35 - i * .32, .05), SOILM.tint(1.1), taper=(1, .5)); flowers(p, .88, -.35 - i * .32, .06, .85, .1, 9)
    turkey(p, .1, -1.3, 30); turkey(p, .45, -1.22, 160); B.flag(m, 1.35, 1.35, 0, 1.6, .38, .24); return m.finish()


def turkey(p, x, y, a):
    c = Mat("Turkey", "#3a2a22", PLAIN)
    with p.at((x, y, .03), rot(z=a)):
        p.ball(.08, (0, 0, .13), c, seg=8, rings=6, squash=(.9, 1.25, 1)); p.tube([(0, -.08, .16), (0, -.12, .25)], .018, ROT, seg=5); p.ball(.024, (0, -.13, .26), ROT, seg=6, rings=4)
        for i in range(5): p.poly([(-.02, 0), (.02, 0), (.03, .11), (-.03, .11)], .008, (0, .09, .15), c.tint(1.4 + .4 * (i % 2)), r=rot(y=-60 + i * 30))
        for s in (-1, 1): p.cyl(.007, .007, .08, (s * .03, 0, .04), PETAL, seg=4)


def trainyard(m, p): ground(p, 2.98, 1.4, 18); B.flag(m, 1.34, -1.34, 0, 1.75, .46, .3)


def dummy(p, x, y):
    p.cyl(.03, .03, .5, (x, y, .28), WOOD_DARK, seg=5); p.cyl(.09, .07, .26, (x, y, .41), PALM, seg=7); p.box((.4, .04, .04), (x, y, .48), WOOD); p.ball(.065, (x, y, .61), LINEN, seg=7, rings=5)


def macana(p, x, y, z, h, a=0):
    """Obsidianschwert, senkrecht"""
    with p.at((x, y, z), rot(y=a)):
        p.cyl(.014, .014, h * .3, (0, 0, h * .15), LEATHER, seg=5); p.box((.05, .022, h * .7), (0, 0, h * .64), WOOD_LIGHT, bevel=.006)
        for i in range(5):
            for s in (-1, 1): p.poly([(0, -.022), (s * .03, 0), (0, .022)], .01, (s * .025, 0, h * (.36 + .13 * i)), OBS)


def armoury(p, x, y, a=0, n=4):
    with p.at((x, y, .03), rot(z=a)):
        for s in (-1, 1): p.cyl(.022, .022, .5, (s * .36, 0, .25), WOOD_DARK, seg=5)
        p.box((.8, .03, .03), (0, 0, .42), WOOD)
        for i in range(n): macana(p, -.27 + i * .54 / (n - 1), -.03, .02, .55, -6 + 4 * i)
        for s in (-1, 1): p.cyl(.12, .12, .025, (s * .5, -.02, .18), TEAM_PLAIN, seg=12, r=rot(x=80)); p.cyl(.05, .05, .035, (s * .5, -.03, .18), GOLD, seg=10, r=rot(x=80))


def barracks(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); z = step(p, 0, .72, 0, 2.6, 1.35, .3); stairs(p, 0, .06, 0, .6, .3, .4, 4); cella(p, 0, .78, z, 1.2, .8, .55, .8, dw=.3)
    for s in (-1, 1): cella(p, s * .98, .8, z, .56, .7, .42, None, None, dw=.18); merlons(p, s * .98, .8, z + .44, .5, .62, 3); pantli(p, s * .52, .12, z, .85, .18); dummy(p, s * .5 - .1, -.75)
    armoury(p, -.95, -.6, 20); armoury(p, .95, -.35, -15, 3)
    p.cyl(.1, .13, .28, (-1.2, -1.2, .17), WOOD, seg=10); p.cyl(.135, .135, .03, (-1.2, -1.2, .32), LINEN, seg=12); p.cyl(.137, .137, .06, (-1.2, -1.2, .26), TEAM, seg=12, caps=False); return m.finish()


def archery(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); cella(p, -.85, .65, .03, .85, 1.2, .5, .75, dw=.26); mat_roof(p, -.85, -.65, .8, .7, .6)
    for x in (.1, .65, 1.2): B.target(p, x, 1.0, .36, .2)
    for i in range(6): p.tube([(-1.1 + i * .1, -.6, .06), (-1.12 + i * .1, -.5, .66)], .01, WOOD_LIGHT, seg=4); p.cyl(.018, .002, .08, (-1.127 + i * .1, -.49, .7), OBS, seg=4)
    p.box((.7, .05, .05), (-.85, -.54, .36), WOOD_DARK); p.box((1.5, .08, .1), (.6, -.9, .08), TUFF); pot(p, 1.2, -.6, .03, .1); agave(p, -1.25, -1.2); B.crate(p, .2, -1.2, .03, .2)
    for x in (.35, .95): p.tube([(x, -.95, .08), (x + .05, -.55, .1)], .009, WOOD_LIGHT, seg=4)
    return m.finish()


def siegeworks(name):
    m = Model(name); p = m.part("base"); trainyard(m, p); mat_roof(p, -.35, .5, 1.8, 1.4, 1.0); x0, y0 = -.35, .45
    for s in (-1, 1): p.box((.07, 1.2, .08), (x0 + s * .24, y0, .26), WOOD_LIGHT); p.tube([(x0 + s * .24, y0 - .4, .26), (x0, y0 - .4, .8)], .03, WOOD, seg=5); p.tube([(x0 + s * .24, y0 + .4, .26), (x0, y0 + .4, .8)], .03, WOOD, seg=5)
    p.cyl(.09, .09, 1.5, (x0, y0 - .05, .45), WOOD, seg=9, r=rot(x=90)); p.ball(.12, (x0, y0 - .82, .45), TUFF, seg=9, rings=6, squash=(1, 1.2, 1)); B.logs(p, 1.02, .75, 4, 1.1, .08, 'y')
    p.tube([(1.0, -.55, .1), (.62, -.6, .13), (.7, -.95, .13), (1.05, -.95, .15), (1.1, -.6, .17)], .035, D.LINEN, seg=6); cella(p, -1.0, -.95, .03, .6, .6, .4, .5, dw=.2, over=.07); p.cyl(.16, .16, .7, (.15, -1.0, .17), WOOD, seg=10, r=rot(y=90)); B.crate(p, .55, -1.2, .03, .2); return m.finish()


def smithy(name):
    """Steinschläger und Goldschmied: Esse, Obsidiankerne, Federschilde"""
    m = Model(name); p = m.part("base"); trainyard(m, p); step(p, -.55, .7, 0, 1.6, 1.25, .18, frieze=False); cella(p, -.55, .74, .18, 1.25, .85, .5, None, None, dw=.28); merlons(p, -.55, .74, .7, 1.15, .75, 6); mat_roof(p, .8, .35, 1.1, 1.2, .8)
    p.cyl(.22, .3, .42, (.85, .7, .24), LIME, seg=10); p.cyl(.2, .2, .03, (.85, .7, .45), FIRE, seg=10); p.box((.2, .1, .14), (.85, .42, .12), FIRE); p.cyl(.13, .14, .2, (.6, .05, .14), TUFF, seg=8); p.poly([(-.12, 0), (.1, -.03), (.06, .05), (-.06, .06)], .03, (.6, .05, .27), GOLD, r=rot(x=70))
    for x, y, r in ((-1.05, -.55, .16), (-.8, -.72, .12), (-1.2, -.8, .11)): p.rock(r, (x, y, r * .6), OBS, rough=.9, sub=1, squash=(.9, .9, 1.3))
    for i in range(5): p.poly([(0, -.09), (.03, 0), (0, .09), (-.03, 0)], .012, (-.55 + i * .1, -.75, .06), OBS, r=rot(x=80, z=i * 14))
    p.box((.8, .3, .04), (-.35, -.75, .035), PALM); armoury(p, .55, -1.0, 0); return m.finish()


def tower(name):
    m = Model(name); p = m.part("base"); q = m.part("cap", pivot=(0, 0, 1.78)); p.box((.98, .98, .3), (0, 0, .15), TUFF, taper=.94); p.box((.84, .84, 1.15), (0, 0, .87), LIME, taper=.88)
    for z, c in ((.4, ROT), (1.3, ROT)): p.box((.86 - z * .06, .86 - z * .06, .12), (0, 0, z), c, taper=.99)
    if hi():
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)):
                for i in (-1, 0, 1): p.cyl(.045, .045, .02, (i * .22, -.40, 1.3), TURQ if i else GOLD, seg=8, r=rot(x=90))
    p.box((.2, .05, .4), (0, -.41, .5), DARK); p.box((.28, .06, .06), (0, -.42, .73), LIME_D); p.box((.98, .98, .1), (0, 0, 1.5), LIME.tint(1.04), bevel=.012); p.box((.9, .9, .06), (0, 0, 1.58), TUFF); B.banner(p, 0, -.45, 1.05, .22, .42)
    for a in range(4):
        with p.at((0, 0, 0), rot(z=a * 90)): merlons(p, 0, -.45, 1.55, .92, 0, 4)
    for sx in (-1, 1):
        for sy in (-1, 1): q.cyl(.03, .03, .62, (sx * .34, sy * .34, 1.9), WOOD_DARK, seg=6)
    q.roof(.74, .74, .62, (0, 0, 2.2), PALM, over=.1, thick=.07, hip=.9, rows=3); plumes(q, 0, 0, 2.8, .22, 7); B.flag(m, 0, .04, 2.75, 3.4, .36, .22); return m.finish()


def market(name):
    m = Model(name); p = m.part("base"); ground(p, 2.98, 1.4, 14); red, grn, org = Mat("Chili", "#b8322a", PLAIN), Mat("Herb", "#5c8f35", PLAIN), Mat("Squash", "#d98a2b", PLAIN)
    step(p, 0, .1, 0, 2.7, 2.5, .1, frieze=False, lean=.97); step(p, 0, .2, .1, .62, .62, .3); p.cyl(.05, .05, .5, (0, .2, .6), TUFF, seg=8); p.cyl(.18, .18, .07, (0, .2, .9), TUFF, seg=14, r=rot(x=90)); p.cyl(.09, .09, .09, (0, .2, .9), GOLD, seg=12, r=rot(x=90))      # Marktstein
    for x, y, a, c, G in ((-.85, .85, 20, TEAM, (red, org, grn, MAIZE)), (.85, .85, -20, B.OCHRE, (MAIZE, TURQ, red, GOLD)), (-.95, -.4, 75, B.OCHRE, (grn, red, org, MAIZE)), (.95, -.4, -75, TEAM, (org, GOLD, grn, red))): B.stall(p, x, y, c, G, a=a)
    for i, c in enumerate((ROT, TURQ, PETAL)):       # Schilfmatten mit Waren
        with p.at((-.45 + i * .45, -.85, .12), rot(z=-8 + i * 8)): p.box((.36, .3, .014), (0, 0, 0), PALM); [p.ball(.045, (-.1 + .1 * k, .06 * ((k % 2) * 2 - 1), .03), c.tint(.9 + .1 * k), seg=7, rings=4) for k in range(3)]
    pot(p, -.3, -1.25, .03, .11); pot(p, -.08, -1.3, .03, .08); pot(p, 1.2, .2, .1, .1); turkey(p, .5, -1.28, 70); B.flag(m, 1.34, -1.34, 0, 1.6, .46, .3); return m.finish()


def pyramid(p, y0, w, d, hs, shrink, x=0):
    z = 0
    for i, h in enumerate(hs): z = step(p, x, y0 + i * shrink * .12, z, w - i * shrink, d - i * shrink, h)
    return z


def temple(name):
    """Stufentempel: vier Absätze, steile Treppe, oben Heiligtum und Feuerschale"""
    m = Model(name); p = m.part("base"); ground(p, 2.96, 1.4, 16); hs = (.36, .33, .3, .27); z = pyramid(p, .28, 2.3, 2.3, hs, .42)
    stairs(p, 0, -.32, 0, .56, z, 1.02, 16); cella(p, 0, .52, z, .8, .5, .42, .34, None, TURQ, dw=.22, crest=True); brazier(p, -.36, .02, z, .9); brazier(p, .36, .02, z, .9)
    p.box((.2, .16, .12), (0, .02, z + .06), TUFF, taper=.85)
    for s in (-1, 1): pantli(p, s * .98, -1.05, .03, 1.15, .24); p.box((.18, .3, .2), (s * .42, -1.3, .1), TUFF, bevel=.03); p.box((.15, .16, .13), (s * .42, -1.42, .15), TURQ, bevel=.03); brazier(p, s * 1.28, .3, .03, 1.2)
    flowers(p, 0, -1.4, .03, .5, .1, 10); B.flag(m, 1.32, 1.32, .02, 1.8, .46, .3); return m.finish()


def castle(name):
    """Großer Tempelbezirk: Doppelpyramide mit zwei Treppen und zwei Heiligtümern, ringsum die Schlangenmauer"""
    m = Model(name); p = m.part("base"); ground(p, 3.96, 1.4, 20)
    for a in range(4):
        with p.at((0, 0, 0), rot(z=a * 90)):
            for s in ((-1, 1) if a == 0 else (0,)):
                w = 1.42 if a == 0 else 3.6; x = s * 1.17; p.box((w, .2, .5), (x, -1.83, .25), LIME); p.box((w + .01, .21, .1), (x, -1.83, .3), ROT); p.box((w + .03, .24, .05), (x, -1.83, .52), LIME.tint(1.05)); merlons(p, x, -1.83, .54, w, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): p.box((.46, .46, .95), (sx * 1.72, sy * 1.72, .48), LIME, taper=.92); p.box((.45, .45, .12), (sx * 1.72, sy * 1.72, .72), TURQ); p.box((.5, .5, .06), (sx * 1.72, sy * 1.72, .97), LIME.tint(1.05)); brazier(p, sx * 1.72, sy * 1.72, 1.0, 1.4)
    z = pyramid(p, .38, 2.9, 2.35, (.44, .4, .36, .32), .4)
    for s, band in ((-1, TURQ), (1, ROT)):
        stairs(p, s * .48, -.2, 0, .56, z, 1.12, 18); cella(p, s * .42, .55, z, .68, .5, .46, .62, None, band, dw=.22, crest=True); brazier(p, s * .42, .12, z, .9); p.cyl(.09, .09, .04, (s * .42, .52, z + .9), GOLD if s > 0 else LINEN, seg=12, r=rot(x=90)); pantli(p, s * .98, -1.35, .03, 1.5, .28)
    for s in (-1, 0, 1): p.box((.17, .3, .2), (s * .92 if s else 0, -1.36, .1), TUFF, bevel=.03); p.box((.14, .14, .12), (s * .92 if s else 0, -1.5, .16), JADE, bevel=.03)
    plumes(p, -.42, .6, z + 1.08, .3, 9); plumes(p, .42, .6, z + 1.08, .3, 9); B.flag(m, 0, .72, z, z + 1.75, .55, .36); return m.finish()


def chinampa(name):
    """Schwimmendes Feld: Beet aus Schlamm hinter Flechtzaun, ringsum ein Wassergraben mit Schilf"""
    m = Model(name); p = m.part("base"); g = p.model.rng; p.box((2.94, 2.94, .03), (0, 0, .015), Mat("Canal", "#2f6672", PLAIN))
    for x0, w in ((-.72, 1.18), (.72, 1.18)):
        p.box((w, 2.5, .13), (x0, 0, .065), SOILM.tint(.9), bevel=.02)
        for s in (-1, 1):
            p.tube([(x0 + s * w / 2, -1.25, .12), (x0 + s * w / 2, 1.25, .12)], .022, WOOD, seg=5)
            for i in range(9 if hi() else 4): p.cyl(.02, .018, .2, (x0 + s * w / 2, -1.2 + i * 2.4 / (8 if hi() else 3), .1), WOOD_DARK, seg=5)
        for i in range(6):
            y = -1.04 + i * .415; p.box((w * .86, .16, .04), (x0, y, .14), SOILM.tint(1.15), taper=(1, .5))
            if i in (0, 3): flowers(p, x0, y, .14, w * .8, .1, 9)
            else:
                for k in range(5 if i % 2 else 4):
                    x = x0 - w * .36 + k * w * .72 / (4 if i % 2 else 3)
                    if i % 2: maize(p, x, y, .15, .26)
                    else: p.ball(.06, (x, y, .19), REED.tint(g.uniform(.8, 1.2)), seg=7, rings=4, squash=(1.2, 1.2, .8))
    for i in range(16 if hi() else 6): a = g.choice((-1.4, 1.4, 0)); y = g.uniform(-1.35, 1.35); p.cyl(.008, .003, g.uniform(.12, .24), (a + g.uniform(-.04, .04), y, .1), REED, seg=4)
    p.cyl(.02, .02, .26, (1.36, -1.36, .13), WOOD_DARK, seg=5); p.box((.18, .02, .12), (1.36, -1.36, .2), TEAM); return m.finish()


def wall(name):
    m = Model(name); p = m.part("base"); p.box((1, 1, .34), (0, 0, .17), TUFF); p.box((.96, .96, .56), (0, 0, .6), LIME); p.box((1, 1, .12), (0, 0, .66), ROT); p.box((1, 1, .06), (0, 0, .9), LIME.tint(1.05))
    if hi():
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)):
                for i in (-1, 0, 1): p.cyl(.045, .045, .02, (i * .32, -.505, .66), TURQ if i else LINEN, seg=8, r=rot(x=90))
    for sx in (-1, 1):
        for sy in (-1, 1): p.box((.26, .26, .1), (sx * .34, sy * .34, .98), LIME); p.box((.14, .14, .09), (sx * .34, sy * .34, 1.07), LIME)
    return m.finish()


def gate(name):
    m = Model(name); p = m.part("base")
    for s in (-1, 1): p.box((.74, .98, .4), (s * 1.12, 0, .2), TUFF); p.box((.7, .92, 1.0), (s * 1.12, 0, .88), LIME, taper=.96); p.box((.72, .94, .13), (s * 1.12, 0, .95), ROT); p.box((.78, 1.0, .07), (s * 1.12, 0, 1.4), LIME.tint(1.05)); merlons(p, s * 1.12, 0, 1.43, .72, .86, 4); torch(p, s * .86, -.5, .62); B.banner(p, s * 1.13, -.5, .85, .24, .56)
    p.box((1.7, .8, .3), (0, 0, 1.55), LIME); p.box((1.6, .82, .13), (0, 0, 1.55), TURQ); p.box((1.8, .9, .06), (0, 0, 1.72), LIME.tint(1.05)); merlons(p, 0, 0, 1.75, 1.6, .74, 8); p.cyl(.15, .15, .05, (0, -.43, 1.55), GOLD, seg=14, r=rot(x=90)); plumes(p, 0, -.42, 1.62, .34, 9, a0=-85, a1=85)
    d = m.part("door", pivot=(0, 0, 0))
    for i in range(7): d.box((.205, .09, 1.18), (-.64 + i * .213, 0, .6), WOOD if i % 2 else WOOD_DARK, bevel=.012)
    for z in (.3, .9): d.box((1.46, .13, .08), (0, 0, z), ROT)
    return m.finish()


JOBS = {f"aztec_{fn.__name__}": fn for fn in (towncenter, house, mill, lumbercamp, mine, farmstead, barracks, archery, siegeworks, smithy, tower, market, temple, castle, chinampa, wall, gate)}
