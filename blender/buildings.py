"""IMPERIA – Gebäude der Römer, Wikinger und Japaner, Mongolen in steppe.py, Azteken in valley.py (Vertrag: blender/MODELLE.md, Abschnitt „Gebäude“).

Römer:    heller Putz, Marmorsäulen, flache rote Ziegeldächer, Bögen
Wikinger: dunkle Bohlen, steile Stroh-/Grasdächer, gekreuzte Drachengiebel, Schilde
Japaner:  weißer Putz mit Fachwerk, geschwungene Schieferdächer mit Walm, rote Pfosten
Front = -Y, 1 Einheit = 1 Kachel, Mitte der Grundfläche im Ursprung."""
import math
from kit import (Model, Mat, rot, TEAM, TEAM_PLAIN, STONE, MARBLE, PLASTER_W, WOOD, WOOD_DARK, WOOD_LIGHT, ROOF_RED,
                 ROOF_SLATE, STRAW, TURF, STEEL, IRON, BRONZE, GOLD, LEATHER, LINEN, ROCKM, SOILM, LEAFM, FIRE, DARK,
                 PLAIN, PLANKS, PLASTER, STONEWORK, METAL, SOIL, hi)
import details as D
from details import patch, pave, clutter, masonry, merlon, corbels, torch, rack

FACTIONS = ("roman", "viking", "japan")
RED_LACQ = Mat("RedLacquer", "#a33226", PLAIN)
PLASTER_J = Mat("PlasterJ", "#ece7da", PLASTER)
OCHRE = Mat("Ochre", "#c98f4e", PLASTER)
STONE_D = Mat("StoneDark", "#77736c", STONEWORK)
STONE_J = Mat("StoneJ", "#8b8983", STONEWORK)
LOG = Mat("Log", "#6f4a2a", PLANKS)
LOG_END = Mat("LogEnd", "#c39a63", PLAIN)
HAY = Mat("Hay", "#d3b04c", STRAW.kind)
CROP = {"roman": Mat("Wheat", "#d8b545", PLAIN), "viking": Mat("Rye", "#b7a048", PLAIN), "japan": Mat("Rice", "#8fbf4a", PLAIN), "mongol": Mat("Millet", "#c9a24a", PLAIN), "aztec": Mat("Maize", "#a9b04a", PLAIN)}
WATER = Mat("Paddy", "#5f8f9a", PLAIN)
BUN = Mat("Target", "#e9ddc0", PLAIN)
ORE = Mat("Ore", "#e8b93a", METAL)

STYLE = {
    "roman": dict(wall=PLASTER_W, base=STONE, roof=ROOF_RED, trim=MARBLE, post=MARBLE, ridge=ROOF_RED.tint(.8), pitch=.36, curve=0, hip=0, dark=WOOD, rows=6),
    "viking": dict(wall=LOG, base=STONE_D, roof=STRAW, trim=WOOD_LIGHT, post=WOOD_DARK, ridge=WOOD_DARK, pitch=.86, curve=0, hip=0, dark=WOOD_DARK, rows=5),
    "japan": dict(wall=PLASTER_J, base=STONE_J, roof=ROOF_SLATE, trim=WOOD_DARK, post=RED_LACQ, ridge=ROOF_SLATE.tint(.65), pitch=.5, curve=.42, hip=.55, dark=WOOD_DARK, rows=6),
    "mongol": dict(wall=WOOD_LIGHT, base=STONE_D, roof=STRAW, trim=WOOD_LIGHT, post=WOOD_DARK, ridge=WOOD_DARK, pitch=.4, curve=0, hip=0, dark=WOOD_DARK, rows=5),   # nur für Steinbruch, Feld, Brücke und Palisade; Jurten stehen in steppe.py
    "aztec": dict(wall=PLASTER_W, base=STONE_D, roof=STRAW, trim=WOOD_LIGHT, post=WOOD_DARK, ridge=WOOD_DARK, pitch=.8, curve=0, hip=.5, dark=WOOD_DARK, rows=5),      # ebenso, alles andere in valley.py
}


def flag(m, x, y, z0, z1, w=.42, h=.26):
    """Mast mit wehender Fahne in Teamfarbe (eigenes Teil, Drehpunkt am Mast)"""
    b = m.part("base")
    b.cyl(.022, .016, z1 - z0, (x, y, (z0 + z1) / 2), WOOD_DARK, seg=6)
    b.ball(.035, (x, y, z1 + .02), GOLD, seg=6, rings=4)
    f = m.part("flag", pivot=(x, y, z1 - h / 2 - .03))
    f.poly([(0, -h / 2), (w * .55, -h / 2 + .02), (w, -h * .32), (w * .82, 0), (w, h * .4), (w * .5, h / 2 - .02), (0, h / 2)], .014, (x + .015, y, z1 - h / 2 - .03), TEAM)


def banner(p, x, y, z, w=.2, h=.5, side="y"):
    """hängendes Tuch in Teamfarbe an einer Wand (side: Blickrichtung y vorn/hinten, x seitlich)"""
    with p.sub():
        if hi(): return D.banner(p, x, y, z, w, h, side)
    r = rot(z=90) if side == "x" else None
    with p.at((x, y, z), r):
        p.cyl(.014, .014, w + .08, (0, 0, h / 2), WOOD_DARK, seg=5, r=rot(y=90))
        p.poly([(-w / 2, h / 2), (-w / 2, -h * .3), (0, -h / 2), (w / 2, -h * .3), (w / 2, h / 2)], .016, (0, 0, 0), TEAM)


def shield(p, x, y, z, r=.13, side="y"):
    with p.sub():
        if hi(): return D.shield(p, x, y, z, r, side)
    with p.at((x, y, z), rot(z=90) if side == "x" else None):
        p.cyl(r, r, .03, (0, 0, 0), TEAM_PLAIN, seg=10, r=rot(x=90)); p.cyl(r * 1.08, r * 1.08, .018, (0, 0, 0), IRON, seg=10, r=rot(x=90)); p.ball(r * .3, (0, 0, 0), STEEL, seg=6, rings=4, squash=(1, 1.1, 1))


def column(p, x, y, z0, h, r=.07, mat=MARBLE):
    with p.sub():
        if hi(): return D.column(p, x, y, z0, h, r)
    p.box((r * 2.8, r * 2.8, .05), (x, y, z0 + .025), mat); p.cyl(r * 1.05, r * .85, h - .1, (x, y, z0 + h / 2), mat, seg=9); p.box((r * 2.8, r * 2.8, .05), (x, y, z0 + h - .025), mat)


def door(p, f, x, y, z0, w=.32, h=.5):
    with p.sub():
        if hi(): return D.door(p, f, x, y, z0, w, h)
    S = STYLE[f]
    p.box((w + .1, .05, h + .06), (x, y, z0 + h / 2 + .03), S["trim"]); p.box((w, .06, h), (x, y - .004, z0 + h / 2), WOOD_DARK if f != "japan" else LINEN)
    if f == "japan":
        for i in (-1, 0, 1): p.box((.018, .07, h), (x + i * w / 3, y - .004, z0 + h / 2), WOOD_DARK)
        p.box((w, .07, .018), (x, y - .004, z0 + h * .5), WOOD_DARK)
    elif f == "roman": p.cyl(w / 2 + .05, w / 2 + .05, .05, (x, y, z0 + h + .03), S["trim"], seg=12, r=rot(x=90)); p.cyl(w / 2, w / 2, .056, (x, y - .003, z0 + h), DARK, seg=12, r=rot(x=90))
    else: p.box((.03, .075, h), (x, y - .004, z0 + h / 2), IRON)


def window(p, f, x, y, z, w=.16, h=.2, side="y"):
    with p.sub():
        if hi(): return D.window(p, f, x, y, z, w, h, side)
    S = STYLE[f]
    with p.at((x, y, z), rot(z=90) if side == "x" else None):
        p.box((w + .05, .045, h + .05), (0, 0, 0), S["trim"]); p.box((w, .055, h), (0, 0, 0), DARK if f != "japan" else LINEN)
        if f == "japan": p.box((.016, .065, h), (0, 0, 0), WOOD_DARK); p.box((w, .065, .016), (0, 0, 0), WOOD_DARK)


def finials(p, w, d, h, pos, axis, over):
    """gekreuzte Giebelbretter (Drachenköpfe) der Wikinger"""
    with p.sub():
        if hi(): return D.finials(p, w, d, h, pos, axis, over)
    L = (w if axis == 'x' else d) / 2 + over; W = (d if axis == 'x' else w) / 2 + over
    with p.at(pos, rot(z=0 if axis == 'x' else 90)):
        for e in (1, -1):
            for s in (1, -1):
                p.tube([(e * L, -s * W * 1.02, -.03), (e * L, 0, h + .03), (e * (L + .03), s * W * .22, h * 1.24), (e * (L + .1), s * W * .24, h * 1.36)], [.032, .034, .03, .018], WOOD_DARK, seg=5)


def hall_far(p, f, w, d, h, x, y, z, W, base):
    S = STYLE[f]; p.box((w + .1, d + .1, base), (x, y, z - base / 2), S["base"], bevel=.02)
    p.box((w, d, h), (x, y, z + h / 2), W, cuts=1)
    if f == "viking":
        for sx in (-1, 1):
            for sy in (-1, 1): p.cyl(.05, .05, h + .06, (x + sx * w / 2, y + sy * d / 2, z + h / 2), WOOD_DARK, seg=7)
        for k in (.3, .7): p.box((w + .05, d + .05, .035), (x, y, z + h * k), WOOD_DARK)
    if f == "japan":
        nx = max(2, round(w / .5)); ny = max(2, round(d / .5))
        for i in range(nx + 1):
            for sy in (-1, 1): p.box((.05, .05, h), (x - w / 2 + w * i / nx, y + sy * d / 2, z + h / 2), WOOD_DARK)
        for i in range(1, ny):
            for sx in (-1, 1): p.box((.05, .05, h), (x + sx * w / 2, y - d / 2 + d * i / ny, z + h / 2), WOOD_DARK)
        p.box((w + .06, d + .06, .05), (x, y, z + h - .03), WOOD_DARK); p.box((w + .05, d + .05, .12), (x, y, z + .06), WOOD)
    if f == "roman":
        p.box((w + .07, d + .07, .05), (x, y, z + h - .025), S["trim"]); p.box((w + .04, d + .04, .14), (x, y, z + .07), OCHRE.tint(.8))


def hall(p, f, w, d, h, pos=(0, 0, 0), axis='x', roof=None, rh=None, over=.13, wins=(2, 1), dr=True, dw=.32, dh=.48, base=.1, wall=None, roofmat=None, hip=None):
    """Baukörper im Stil des Volkes; pos = Bodenmitte, axis = Firstrichtung. Gibt die Firsthöhe zurück."""
    S = STYLE[f]; x, y, z = pos; W = wall or S["wall"]; span = d if axis == 'x' else w
    z += base
    with p.sub():
        if hi(): D.hallbody(p, f, w, d, h, x, y, z, W, base, axis, dw, log=.105 if h < .9 else .145)
        else: hall_far(p, f, w, d, h, x, y, z, W, base)
    n, k = wins; wz = z + h * .58
    for i in range(n):
        wx = x + w * ((i + .5) / n - .5) if n else x
        for sy in (-1, 1):
            if sy < 0 and dr and abs(wx - x) < dw * .8: continue
            window(p, f, wx, y + sy * (d / 2 + .005), wz, h=min(.2, h * .36))
    for i in range(k):
        for sx in (-1, 1): window(p, f, x + sx * (w / 2 + .005), y + d * ((i + .5) / k - .5), wz, h=min(.2, h * .36), side="x")
    if dr: door(p, f, x, y - d / 2 - .01, z, dw, min(dh, h * .8))
    rh = rh or span * S["pitch"]; top = z + h
    if roof == "none": return top
    p.roof(w, d, rh, (x, y, top), roofmat or S["roof"], over=over, thick=.1 if f == "viking" else .07, curve=S["curve"], axis=axis, hip=S["hip"] if hip is None else hip, rows=S["rows"], ridge=S["ridge"])
    if (S["hip"] if hip is None else hip) == 0:
        for e in (-1, 1):
            g = (d, (x + e * (w / 2 - .03), y, top)) if axis == 'x' else (w, (x, y + e * (d / 2 - .03), top))
            with p.sub():
                if hi(): D.gablewall(p, f, g[0], rh * .97, g[1], W, axis)
                else: p.gable(g[0], rh * .97, g[1], W, axis=axis)
    if f == "viking": finials(p, w, d, rh, (x, y, top), axis, over)
    if f == "japan":
        L = (w if axis == 'x' else d) / 2 + over - (S["hip"] if hip is None else hip) * (span / 2 + over)
        for e in (-1, 1):
            c = (x + e * L, y, top + rh + .09) if axis == 'x' else (x, y + e * L, top + rh + .09); p.box((.07, .07, .13), c, GOLD, bevel=.02)
    return top + rh


def crate(p, x, y, z=0, s=.2, mat=WOOD):
    with p.sub():
        if hi(): return D.crate(p, x, y, z, s)
    p.box((s, s, s), (x, y, z + s / 2), mat, bevel=.012); p.box((s * 1.04, s * 1.04, .025), (x, y, z + s * .5), WOOD_DARK)

def barrel(p, x, y, z=0, r=.09, h=.22):
    with p.sub():
        if hi(): return D.barrel(p, x, y, z, r, h)
    p.cyl(r * .85, r * .85, h, (x, y, z + h / 2), WOOD, seg=9); p.cyl(r, r, h * .5, (x, y, z + h / 2), WOOD, seg=9); p.cyl(r * 1.03, r * 1.03, .02, (x, y, z + h * .72), IRON, seg=9); p.cyl(r * 1.03, r * 1.03, .02, (x, y, z + h * .28), IRON, seg=9)

def sack(p, x, y, z=0, r=.09):
    with p.sub():
        if hi(): return D.sack(p, x, y, z, r)
    p.ball(r, (x, y, z + r * .8), LINEN, seg=7, rings=5, squash=(1, .85, 1)); p.cyl(.025, .035, .05, (x, y, z + r * 1.75), LEATHER, seg=5)



def fence(p, x0, y0, x1, y1, h=.24, mat=WOOD):
    with p.sub():
        if hi(): return D.fence(p, x0, y0, x1, y1, h, mat)
    n = max(1, round(math.hypot(x1 - x0, y1 - y0) / .35))
    for i in range(n + 1): p.box((.045, .045, h), (x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, h / 2), mat)
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0)
    for z in (h * .45, h * .85): p.box((L, .025, .035), ((x0 + x1) / 2, (y0 + y1) / 2, z), mat, r=rot(z=a))


def logs(p, x, y, n=4, L=.8, r=.075, axis='x'):
    with p.sub():
        if hi(): return D.logs(p, x, y, n, L, r, axis)
    row = n; z = r
    with p.at((x, y, 0), rot(z=0 if axis == 'x' else 90)):
        while row > 0:
            for i in range(row):
                c = (0, (i - (row - 1) / 2) * r * 2, z); p.cyl(r, r, L, c, LOG, seg=8, r=rot(y=90)); p.cyl(r * .82, r * .82, L + .012, c, LOG_END, seg=8, r=rot(y=90))
            row -= 1; z += r * 1.74


def awning(p, x, y, z, w, d, tilt, col=TEAM):
    """durchhängendes Sonnensegel mit gezackter Borte"""
    if not hi(): p.box((w, d, .03), (x, y, z), col, r=rot(x=tilt)); return
    n = 8; tl = math.tan(math.radians(tilt)); at = lambda i, t: D.V(x - w / 2 + w * i / n, y - d / 2 + d * t, z + (t - .5) * d * tl - .035 * math.sin(math.pi * i / n) * math.sin(math.pi * t) + .006 * (i % 2))
    for i in range(n):
        for k in range(4): p.raw([(at(i, k / 4), at(i + 1, k / 4), at(i + 1, (k + 1) / 4), at(i, (k + 1) / 4))], col, 1.0 if i % 2 else .93, True, D.V(0, 0, 1))
        a, b = at(i, 0), at(i + 1, 0); c = (a + b) / 2 - D.V(0, .012, .085); p.raw([(a, b, b - D.V(0, .008, .04), c, a - D.V(0, .008, .04))], GOLD.as_(PLAIN) if i % 2 else col, .95, False, D.V(0, -1, 0))


def stripes(p, w, col):
    if not hi():
        for i in range(4): p.box((w / 4 + .005, .6, .025), (-w / 2 + w * (i + .5) / 4, 0, .65), col if i % 2 else LINEN, r=rot(x=16))
        return
    n = 8; tl = math.tan(math.radians(16)); at = lambda i, t: D.V(-w / 2 + w * i / n, -.31 + .62 * t, .655 + (t - .5) * .6 * tl - .03 * math.sin(math.pi * t))
    for i in range(n):
        M = col if i % 2 else LINEN
        for k in range(4): p.raw([(at(i, k / 4), at(i + 1, k / 4), at(i + 1, (k + 1) / 4), at(i, (k + 1) / 4))], M, 1, True, D.V(0, 0, 1))
        a, b = at(i, 0), at(i + 1, 0); p.raw([(a, b, b - D.V(0, .006, .045), (a + b) / 2 - D.V(0, .01, .075), a - D.V(0, .006, .045))], M, .92, False, D.V(0, -1, 0))


def planks(p, w, d, pos, mat, wall=False):
    """Bretterlage: Boden (w×d) oder Wand (w×Höhe d)"""
    if not hi(): p.box((w, .06, d) if wall else (w, d, .04), pos, WOOD); return
    n = max(3, round((w if wall else d) / .085)); rng = p.model.rng
    for i in range(n):
        if wall: p.box((w / n - .006, .05, d * rng.uniform(.95, 1.03)), (pos[0] - w / 2 + w * (i + .5) / n, pos[1], pos[2]), mat.tint(rng.uniform(.78, 1.1)))
        else: p.box((w * rng.uniform(.97, 1.01), d / n - .006, .04), (pos[0], pos[1] - d / 2 + d * (i + .5) / n, pos[2] + rng.uniform(-.004, .004)), mat.tint(rng.uniform(.78, 1.1)))


def shed(p, S, x, y, z, w, d, tilt):
    """Pultdach"""
    if not hi(): p.box((w, d, .05), (x, y, z), S["roof"], r=rot(x=tilt)); return
    import roofs
    from kit import THATCH, CLAY
    tl = math.tan(math.radians(tilt)); at = lambda u, t: D.V(x + u, y - d / 2 + d * t, z + (t - .5) * d * tl); rng = p.model.rng; p.box((w, d, .03), (x, y, z - .02), D.BEAM_D, r=rot(x=tilt)); up = D.V(0, -tl, 1).normalized()
    if S["roof"].kind == THATCH:
        n = 5; k = round(w / .1)
        for i in range(n):
            for c in range(k): a, b = -w / 2 + w * c / k, -w / 2 + w * (c + 1) / k; t0 = i / n - rng.uniform(.02, .07); q = [at(a, t0) + up * .05, at(b, t0) + up * .05, at(b, (i + 1) / n) + up * .012, at(a, (i + 1) / n) + up * .012]; f = rng.uniform(.82, 1.12); p.raw([q], S["roof"], f, False, up); p.raw([(q[0], q[1], q[1] - up * .05, q[0] - up * .05)], roofs.STRAW_D, f, False, D.V(0, -1, 0))
        return
    M = S["roof"].as_(CLAY); n = round(d / .15); k = round(w / .105)
    for i in range(n):
        q = [at(-w / 2, i / n) + up * .03, at(w / 2, i / n) + up * .03, at(w / 2, (i + 1) / n) + up * .006, at(-w / 2, (i + 1) / n) + up * .006]; p.raw([q, (q[0], q[1], q[1] - up * .04, q[0] - up * .04)], M.tint(.72), 1, False, up)
        for c in range(k + 1): u = -w / 2 + w * c / k; roofs.cover(p, at(u, i / n) + up * .032, at(u, (i + 1.2) / n) + up * .012, D.V(1, 0, 0), .031, .026, M, rng.uniform(.85, 1.12))
    for u in (-w / 2 + .1, 0, w / 2 - .1): p.tube([at(u, .01) - up * .06, at(u, .99) - up * .06], .025, D.BEAM_D, seg=5)


def roundstones(p, x, y, r, z, h, rows, out=.05):
    """umlaufende Quaderringe"""
    if not hi(): p.cyl(r + out * .6, r + out * .6, h, (x, y, z + h / 2), STONE, seg=12); return
    rng = p.model.rng; n = max(8, round(2 * math.pi * r / .19)); q = h / rows
    for j in range(rows):
        for i in range(n): a = 2 * math.pi * (i + .5 * (j % 2)) / n; p.box((.09, 2 * math.pi * r / n * .97, q * .93), (x + math.cos(a) * (r - .012 + out * .3), y + math.sin(a) * (r - .012 + out * .3), z + q * (j + .5)), D.LIME_S.tint(rng.uniform(.8, 1.1)), r=rot(z=math.degrees(a)), bevel=.010)


def conetiles(p, x, y, z, r, h):
    """Kegeldach aus Ziegeln"""
    if not hi(): p.cyl(r, .02, h, (x, y, z + h / 2), ROOF_RED, seg=14, smooth=False); return
    import roofs
    from kit import CLAY
    M = ROOF_RED.as_(CLAY); p.cyl(r * .98, .01, h, (x, y, z + h / 2), M.tint(.70), seg=16); n = 6; rng = p.model.rng
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; k = max(5, round(2 * math.pi * r * (1 - t0) / .112)) if i < n - 1 else 5
        for c in range(k):
            a = 2 * math.pi * c / k; q = lambda t: D.V(x + math.cos(a) * r * (1 - t), y + math.sin(a) * r * (1 - t), z + h * t); up = D.V(math.cos(a) * h, math.sin(a) * h, r).normalized(); roofs.cover(p, q(t0) + up * .022, q(t1) + up * .006, D.V(-math.sin(a), math.cos(a), 0), .036, .036 * max(.35, 1 - t1 + .15), M, rng.uniform(.84, 1.12))
    p.ball(.06, (x, y, z + h + .02), D.MARB, seg=8, rings=6); p.cyl(.02, .004, .12, (x, y, z + h + .11), GOLD, seg=6)


def parapet(p, w, h, z, x=0, y=0):
    """Brüstung aus Bohlen"""
    if not hi(): p.box((w, w, h), (x, y, z), LOG, cuts=1); return
    rng = p.model.rng; n = round(w / .105); p.box((w - .08, w - .08, h * .9), (x, y, z), WOOD_DARK)
    for a in range(4):
        with p.at((x, y, z), rot(z=a * 90)):
            for i in range(n): q = h * rng.uniform(.94, 1.12); p.box((w / n - .008, .045, q), (-w / 2 + w * (i + .5) / n, -w / 2 + .02, (q - h) / 2), D.LOGM.tint(rng.uniform(.8, 1.1)), bevel=.008)
            p.box((w + .03, .03, .04), (0, -w / 2 - .012, -h * .28), D.BEAM_D); p.box((w + .03, .03, .04), (0, -w / 2 - .012, h * .30), D.BEAM_D)


def logtower(p, x, y, w, z, h):
    if not hi(): p.box((w, w, h), (x, y, z + h / 2), LOG, cuts=1); return
    D.hallbody(p, "viking", w, w, h, x, y, z, LOG, .02, 'x', 0, log=.16)


def wallstones(p, mat, z0, h, course):
    """Mauerkachel: füllt die Kachel rundum, damit Reihen in beide Richtungen schließen"""
    if not hi(): p.box((1, 1, h), (0, 0, z0 + h / 2), mat, cuts=1); return
    rng = p.model.rng; A = mat.as_(D.ASHLAR); n = round(h / course); q = h / n; p.box((.97, .97, h), (0, 0, z0 + h / 2), A.tint(.62))
    for i in range(n):
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)):
                cuts = [-.5, -.14, .22, .5] if (i + a) % 2 else [-.5, -.24, .10, .5]
                for u, v in zip(cuts, cuts[1:]): p.box((v - u - .012, .10, q * .93), ((u + v) / 2, -.455 - rng.uniform(0, .014), z0 + q * (i + .5)), A.tint(rng.uniform(.82, 1.1)), bevel=.013)


def walltiles(p):
    if not hi(): p.box((1, 1, .16), (0, 0, .93), ROOF_SLATE, taper=.55); p.box((.5, .5, .06), (0, 0, 1.03), ROOF_SLATE.tint(.65), bevel=.02); return
    import roofs
    from kit import CLAY
    M = ROOF_SLATE.as_(CLAY); p.box((1, 1, .17), (0, 0, .925), M.tint(.7), taper=.42)
    for a in range(4):
        with p.at((0, 0, 0), rot(z=a * 90)):
            for i in range(10):
                u = -.45 + i * .1; t = min(1, (.5 - abs(u)) / .29)
                if t > .15: roofs.cover(p, D.V(u, -.505, .858), D.V(u, -.505 + .29 * t, .858 + .165 * t), D.V(1, 0, 0), .028, .024, M, p.model.rng.uniform(.85, 1.15))
    p.box((.44, .44, .07), (0, 0, 1.03), M.tint(.75), bevel=.02); p.box((.34, .34, .04), (0, 0, 1.075), M, bevel=.015)


def merlon_r(p, x, y, r, a, z):
    c = math.radians(a)
    with p.at((x + r * math.cos(c), y + r * math.sin(c), z), rot(z=a)): merlon(p, .14, .15, .2, (0, 0, 0), STONE)


def corbels_at(p, w, d, x, y, z, mat):
    with p.at((x, y, 0)): corbels(p, w, d, z, mat, .16, .07)


def frieze(p):
    """Triglyphen am Tempelgebälk"""
    if not hi(): return
    for i in range(13):
        for s in (-1, 1): p.box((.055, .025, .085), (-1.02 + i * .17, .05 + s * 1.155, 1.375), D.MARB.tint(.88)); p.box((.025, .055, .085), (s * 1.105, -1.02 + .05 + i * .17, 1.375), D.MARB.tint(.88))


# ------------------------------------------------------------------ Dorfzentrum 4×4
def towncenter(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]
    with p.sub(): pave(p, 3.96, 3.96, {"roman": D.LIME_S, "viking": D.GREY_S, "japan": D.GREY_S.tint(1.12)}[f], z=.055, size=.26); clutter(p, 3.96, 3.96, 26)
    if f == "roman":
        hall(p, f, 2.5, 1.5, 1.0, (0, .75, .08), 'x', wins=(4, 2), rh=.62)
        for x in (-1.1, -.66, -.22, .22, .66, 1.1): column(p, x, -.35, .18, .86, .075)
        p.box((2.6, .9, .1), (0, -.3, .13), MARBLE); p.box((2.6, 1.0, .1), (0, -.28, 1.09), MARBLE)
        p.roof(2.5, .95, .34, (0, -.28, 1.14), ROOF_RED, axis='x', rows=4, over=.08)
        p.poly([(-.6, 0), (.6, 0), (0, .36)], .08, (0, -.86, 1.12), MARBLE); p.cyl(.11, .11, .03, (0, -.91, 1.25), BRONZE, seg=12, r=rot(x=90))
        for i in range(3): p.box((1.3 - i * .18, .14, .05 * (3 - i)), (0, -.8 - i * .13, .08 + .025 * (3 - i)), MARBLE)
        for x in (-1.45, 1.45): hall(p, f, .8, 2.4, .62, (x, .35, .08), 'y', wins=(0, 3), dr=False, rh=.3)
        for x in (-.9, .9): banner(p, x, -.8, .68, .22, .52)
        p.cyl(.36, .36, .12, (0, -1.5, .12), MARBLE, seg=14); p.cyl(.3, .3, .02, (0, -1.5, .18), WATER, seg=14); p.cyl(.05, .08, .3, (0, -1.5, .3), MARBLE, seg=8)
        flag(m, 1.62, -1.55, .08, 2.0, .55, .34)
        a = m.part("age2"); a.box((.62, .62, 1.7), (-1.5, -1.3, .93), PLASTER_W, cuts=1); a.box((.74, .74, .1), (-1.5, -1.3, 1.8), MARBLE); a.roof(.62, .62, .32, (-1.5, -1.3, 1.85), ROOF_RED, hip=.98, rows=4, over=.12); window(a, f, -1.5, -1.62, 1.35); window(a, f, -1.18, -1.3, 1.35, side="x"); banner(a, -1.5, -1.64, .85, .26, .6)
        b = m.part("age3"); b.box((.16, .16, .5), (1.62, -.95, .33), MARBLE); b.box((.26, .26, .1), (1.62, -.95, .13), MARBLE); b.ball(.11, (1.62, -.95, .75), GOLD, seg=8, rings=6); b.cyl(.09, .05, .24, (1.62, -.95, .6), GOLD, seg=8)
        for x in (-1.0, 0, 1.0): b.cyl(.05, .02, .22, (x, .75, 1.92), GOLD, seg=6); b.ball(.06, (x, .75, 2.05), GOLD, seg=6, rings=4)
    elif f == "viking":
        z = hall(p, f, 1.7, 3.1, .85, (0, .2, .08), 'y', wins=(0, 4), dw=.5, dh=.7, over=.2, rh=1.35)
        for s in (-1, 1):
            hall(p, f, .7, 1.9, .5, (s * 1.35, .45, .08), 'y', wins=(0, 2), dr=False, rh=.55, over=.1, roofmat=TURF)
            for i in range(5): shield(p, s * .88, -1.0 + i * .55, .78, .13, "x")
            p.tube([(s * .55, -1.6, .1), (s * .55, -1.6, 1.0), (s * .5, -1.75, 1.35), (s * .5, -1.95, 1.4)], [.08, .07, .06, .035], WOOD_DARK, seg=7)
        banner(p, -.52, -1.38, .62, .2, .6); banner(p, .52, -1.38, .62, .2, .6)
        p.cyl(.24, .26, .1, (1.35, -1.35, .12), STONE_D, seg=10); p.cyl(.12, .02, .28, (1.35, -1.35, .28), FIRE, seg=6)
        for a_ in range(4): p.cyl(.03, .03, .36, (1.35, -1.35, .18), LOG, seg=5, r=rot(x=72, z=a_ * 45))
        barrel(p, -1.6, -1.1, .08); barrel(p, -1.38, -1.2, .08); crate(p, -1.55, -1.45, .08)
        flag(m, -1.6, -1.65, .08, 2.1, .55, .34)
        a = m.part("age2")
        for s in (-1, 1): a.poly([(0, 0), (.24, .1), (.2, .3), (.38, .42), (.3, .5), (.08, .42), (0, .2)], .06, (0, -1.6 if s < 0 else 2.0, 2.4), WOOD_LIGHT, r=rot(z=-90 if s < 0 else 90))
        a.box((.7, .7, 1.3), (1.4, 1.5, .73), LOG, cuts=1); a.roof(.7, .7, .6, (1.4, 1.5, 1.38), STRAW, hip=.98, rows=4, over=.1); shield(a, 1.4, 1.13, 1.05, .15)
        b = m.part("age3"); b.poly([(-.16, 0), (.16, 0), (.2, .7), (0, .95), (-.2, .7)], .13, (-.98, -1.62, .08), STONE_D, bevel=.02); b.poly([(-.05, .2), (.05, .2), (.05, .7), (-.05, .7)], .15, (-.98, -1.62, .08), GOLD)
        for i in range(5): b.box((.1, .1, .1), (0, -1.0 + i * .6, z + .06), GOLD, bevel=.03)
    else:
        p.box((3.1, 2.7, .3), (0, .4, .2), STONE_J, taper=.95, bevel=.03)
        hall(p, f, 2.6, 2.1, .75, (0, .4, .34), 'x', wins=(5, 3), dw=.5, dh=.6, over=.32, rh=.62, hip=.6)
        hall(p, f, 1.6, 1.2, .5, (0, .4, 1.62), 'x', wins=(3, 2), dr=False, over=.28, rh=.56, base=.05)
        for x in (-.9, .9): p.cyl(.05, .05, .8, (x, -.98, .74), RED_LACQ, seg=8)
        for i in range(4): p.box((.8, .13, .08 * (4 - i)), (0, -1.02 - i * .12, .08 + .04 * (4 - i)), STONE_J)
        for x in (-1, 1): p.box((.18, .18, .08), (x * .75, -1.6, .12), STONE_J); p.box((.07, .07, .28), (x * .75, -1.6, .28), STONE_J); p.box((.17, .17, .14), (x * .75, -1.6, .48), FIRE); p.roof(.16, .16, .1, (x * .75, -1.6, .55), STONE_D, hip=.95, rows=2, over=.05, thick=.03)
        banner(p, -1.05, -.68, .8, .22, .56); banner(p, 1.05, -.68, .8, .22, .56)
        flag(m, 1.7, -1.7, .08, 2.1, .38, .6)
        a = m.part("age2"); hall(a, f, .8, .8, .55, (-1.45, -1.0, .08), 'x', wins=(1, 1), dr=False, over=.18, rh=.36); hall(a, f, .55, .55, .4, (-1.45, -1.0, .98), 'x', wins=(1, 1), dr=False, over=.16, rh=.32, base=.04)
        b = m.part("age3"); hall(b, f, .95, .75, .36, (0, .4, 2.58), 'x', wins=(2, 1), dr=False, over=.24, rh=.44, base=.05)
        for s in (-1, 1): b.poly([(0, 0), (.12, .05), (.1, .2), (.2, .32), (.06, .26), (0, .12)], .04, (s * .35, .4, 3.4), GOLD, r=rot(z=0 if s > 0 else 180))
    return m.finish()


# ------------------------------------------------------------------ Haus 2×2
def house(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        hall(p, f, 1.5, .85, .62, (0, .35, 0), 'x', wins=(3, 1)); hall(p, f, .62, .8, .5, (-.44, -.38, 0), 'y', wins=(1, 1), dr=False, rh=.22)
        pave(p, .95, .8, D.LIME_S, .38, -.42, z=.035, size=.15); p.cyl(.03, .03, .5, (.72, -.68, .28), WOOD, seg=5); p.cyl(.03, .03, .5, (.05, -.68, .28), WOOD, seg=5); awning(p, .38, -.42, .54, .84, .54, 6); barrel(p, .68, -.25, .05, .07, .17)
        a = m.part("age2"); a.box((.5, .5, .38), (.5, .4, 1.0), PLASTER_W); a.roof(.5, .5, .2, (.5, .4, 1.18), ROOF_RED, hip=.95, rows=3, over=.08); window(a, f, .5, .14, 1.02, .12, .14)
        b = m.part("age3"); column(b, .05, -.72, .04, .5, .05); column(b, .72, -.72, .04, .5, .05); b.cyl(.09, .06, .16, (-.8, -.86, .08), BRONZE, seg=8); b.ball(.12, (-.8, -.86, .24), LEAFM, seg=6, rings=4)
    elif f == "viking":
        z = hall(p, f, 1.05, 1.55, .48, (0, .1, 0), 'y', wins=(0, 2), rh=.95, over=.16); shield(p, .36, -.71, .42, .12); shield(p, -.36, -.71, .42, .12)
        barrel(p, .78, -.6); logs(p, -.78, .1, 2, .6, .06, 'y'); p.tube([(.72, .45, 0), (.72, .45, .5)], .03, WOOD_DARK, seg=5); p.tube([(.72, -.1, 0), (.72, -.1, .5)], .03, WOOD_DARK, seg=5); p.box((.03, .52, .26), (.72, .175, .36), TEAM)
        a = m.part("age2"); a.box((.24, .24, .5), (.18, .5, z - .18), STONE_D); a.box((.3, .3, .05), (.18, .5, z + .08), STONE_D)
        b = m.part("age3"); b.poly([(0, 0), (.13, .05), (.1, .17), (.2, .25), (.05, .24)], .04, (0, -.92, z + .02), GOLD, r=rot(z=-90)); crate(b, .75, -.3, 0, .18)
    else:
        hall(p, f, 1.4, 1.05, .52, (0, .2, .1), 'x', wins=(3, 2), over=.22, rh=.5); planks(p, 1.56, .36, (0, -.52, .15), D.BEAM); p.box((1.5, .30, .08), (0, -.52, .09), WOOD_DARK)
        for x in (-.7, .7): p.box((.05, .05, .14), (x, -.64, .06), WOOD_DARK)
        for x in (-.2, 0, .2): p.box((.17, .015, .2), (x, -.4, .6), TEAM)
        p.cyl(.02, .02, .4, (.78, -.75, .2), WOOD_DARK, seg=5); p.ball(.075, (.78, -.75, .42), RED_LACQ, seg=8, rings=6)
        a = m.part("age2"); hall(a, f, .75, .6, .3, (0, .2, 1.06), 'x', wins=(2, 1), dr=False, over=.15, rh=.32, base=.04)
        b = m.part("age3"); b.ball(.14, (-.8, -.75, .22), LEAFM, seg=7, rings=5); b.box((.2, .2, .1), (-.8, -.75, .05), STONE_J); b.box((.06, .06, .1), (0, .2, 1.84), GOLD, bevel=.02)
    return m.finish()


# ------------------------------------------------------------------ Mühle, Holzfäller, Bergwerk 2×2
def mill(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        p.cyl(.62, .5, 1.15, (.1, .2, .575), PLASTER_W, seg=14); roundstones(p, .1, .2, .62, 0, .16, 2); roundstones(p, .1, .2, .50, 1.06, .07, 1); conetiles(p, .1, .2, 1.15, .70, .56); door(p, f, .1, -.38, .08, .28, .42)
        c = (.1, -.5, 1.05); s = m.part("spin", pivot=c); p.cyl(.05, .05, .3, (.1, -.38, 1.05), WOOD_DARK, seg=6, r=rot(x=90))
    elif f == "viking":
        z = hall(p, f, 1.0, 1.0, .62, (.2, .25, 0), 'y', wins=(0, 1), rh=.8); c = (-.52, .2, .62); s = m.part("spin", pivot=c); p.box((.9, .16, .06), (-.5, .5, .03), WATER); p.cyl(.05, .05, .5, (-.4, .2, .62), WOOD_DARK, seg=6, r=rot(y=90))
    else:
        hall(p, f, 1.05, .9, .6, (.15, .3, .05), 'x', wins=(2, 1), over=.2, rh=.45); c = (.15, -.42, .72); s = m.part("spin", pivot=c); p.cyl(.05, .05, .4, (.15, -.25, .72), WOOD_DARK, seg=6, r=rot(x=90))
        for x in (-.12, .42): p.box((.05, .05, .75), (x, -.5, .37), WOOD_DARK)
    if f == "viking":
        for k in range(8):
            a = k * 45; d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            s.box((.05, .05, .5), (c[0] + d[0] * .25, c[1], c[2] + d[1] * .25), WOOD, r=rot(y=90 - a)); s.box((.16, .2, .03), (c[0] + d[0] * .5, c[1], c[2] + d[1] * .5), WOOD_LIGHT, r=rot(y=-a))
        s.cyl(.09, .09, .16, c, IRON, seg=8, r=rot(x=90))
    else:
        for k in range(4):
            a = k * 90 + 20
            with s.at(c, rot(y=a)): s.box((.045, .04, .72), (0, 0, .38), WOOD_DARK); s.box((.22, .015, .52), (.1, 0, .46), LINEN if k % 2 else TEAM)
        s.cyl(.07, .07, .12, c, IRON, seg=8, r=rot(x=90))
    sack(p, .72, -.62); sack(p, .86, -.5, 0, .08); sack(p, .78, -.6, .15, .07); p.box((.4, .3, .1), (-.55, -.68, .05), WOOD); p.box((.36, .26, .05), (-.55, -.68, .11), HAY)
    if f != "roman": banner(p, .62 if f == "viking" else .5, -.27 if f == "viking" else -.17, .5, .16, .36)
    else: banner(p, -.42, -.12, .62, .18, .4, "x")
    return m.finish()


def lumbercamp(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]
    patch(p, 1.95, 1.95, SOILM.tint(1.15)); clutter(p, 1.95, 1.95, 12)
    if f == "viking": hall(p, f, 1.1, .75, .5, (-.2, .45, 0), 'x', wins=(2, 0), rh=.6, dr=False)
    else:
        for x in (-.75, .35):
            for y in (.1, .8): p.box((.08, .08, .62), (x, y, .31), (D.LACQ if f == "japan" else D.BEAM), bevel=.012)
        planks(p, 1.1, .5, (-.2, .8, .28), D.BEAM, wall=True); p.roof(1.15, .75, .34 if f == "roman" else .4, (-.2, .45, .62), S["roof"], axis='x', curve=S["curve"], hip=S["hip"], rows=5, ridge=S["ridge"], over=.1 if f == "roman" else .16)
    logs(p, .1, -.5, 4, .9, .08); logs(p, .72, .35, 2, .7, .08, 'y'); p.cyl(.13, .15, .2, (-.65, -.45, .1), LOG, seg=9); p.cyl(.12, .12, .01, (-.65, -.45, .205), LOG_END, seg=9)
    p.tube([(-.65, -.45, .2), (-.52, -.5, .5)], .016, WOOD_LIGHT, seg=5); p.poly([(-.02, 0), (.1, .05), (.1, -.07), (-.02, -.05)], .025, (-.64, -.46, .24), STEEL)
    for x in (-.5, -.05): p.box((.3, .18, .28), (x, .5, .16), LOG_END if x < -.2 else WOOD)
    flag(m, -.84, -.82, 0, 1.15, .32, .2); return m.finish()


def mine(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]
    p.rock(.62, (.25, .5, .15), ROCKM, squash=(1.15, .7, 1.05), rough=.5); p.rock(.34, (.72, .1, .08), ROCKM, rough=.6); p.rock(.3, (-.4, .72, .1), ROCKM, rough=.6)
    p.box((.46, .3, .5), (.18, .08, .25), DARK); 
    for x in (-.08, .44): p.box((.08, .1, .58), (x, -.08, .29), WOOD_DARK)
    p.box((.68, .12, .09), (.18, -.08, .6), WOOD_DARK)
    for s in (-1, 1): p.box((.02, .9, .03), (.18 + s * .09, -.45, .02), IRON)
    p.box((.26, .34, .17), (.18, -.55, .17), WOOD, taper=1.2); p.rock(.12, (.18, -.55, .27), ORE, rough=.7, sub=1)
    for x in (.09, .27): 
        for y in (-.65, -.45): p.cyl(.05, .05, .03, (x, y, .06), IRON, seg=8, r=rot(y=90))
    # Förderkran
    p.tube([(-.7, -.35, 0), (-.7, -.35, .95)], .045, WOOD_DARK, seg=6); p.tube([(-.7, -.35, .9), (-.25, -.5, 1.05)], .035, WOOD, seg=5); p.tube([(-.7, -.35, .5), (-.45, -.43, .97)], .025, WOOD, seg=5); p.tube([(-.27, -.5, 1.03), (-.27, -.5, .4)], .008, LINEN, seg=4); p.box((.16, .16, .13), (-.27, -.5, .35), WOOD)
    p.rock(.13, (.68, -.55, .06), ORE, rough=.7, sub=1); p.rock(.11, (.82, -.38, .05), STONE.tint(1.05), rough=.7, sub=1)
    if f == "japan": p.roof(.7, .35, .2, (.18, -.05, .64), S["roof"], axis='x', curve=.4, hip=.4, rows=4, ridge=S["ridge"], over=.08)
    elif f == "roman": p.poly([(-.42, 0), (.42, 0), (0, .24)], .16, (.18, -.08, .64), MARBLE); p.roof(.8, .2, .02, (.18, -.08, .64), ROOF_RED, axis='y', rows=2, over=.02)
    else: finials(p, .7, .12, .34, (.18, -.08, .6), 'y', .03)
    flag(m, -.8, .3, 0, 1.2, .32, .2); return m.finish()


# ------------------------------------------------------------------ Bauernhof 3×3, Steinbruch 3×3
def farmstead(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]
    patch(p, 2.98, 2.98, SOILM.tint(1.35)); clutter(p, 2.98, 2.98, 26)
    hall(p, f, 1.35, .95, .6, (-.55, .75, .04), 'x', wins=(3, 1), rh=.8 if f == "viking" else .45)            # Wohnhaus
    hall(p, f, .95, 1.5, .78, (.85, .45, .04), 'y', wins=(0, 1), rh=.95 if f == "viking" else .55, dw=.5, dh=.6)     # Scheune
    p.ball(.3, (.85, -.72, .17), HAY, seg=10, rings=6, squash=(1.3, .8, .8)); p.ball(.2, (1.15, -.95, .13), HAY, seg=8, rings=5, squash=(1.2, 1, .8))
    fence(p, -1.35, -1.35, .25, -1.35, .26); fence(p, -1.35, -1.35, -1.35, -.15, .26); fence(p, .25, -1.35, .25, -.75, .26); fence(p, -1.35, -.15, -.45, -.15, .26)
    for x, y, c, a in ((-.95, -.8, LINEN, 20), (-.35, -.95, LINEN.tint(.75), 200), (-.6, -.5, Mat("Pig", "#d99a86", PLAIN), 100)):   # Vieh im Pferch
        with p.at((x, y, .04), rot(z=a)):
            p.ball(.13, (0, 0, .17), c, seg=9, rings=6, squash=(.8, 1.25, .8)); p.ball(.065, (0, -.17, .22), c.tint(.8), seg=7, rings=5)
            for sx in (-1, 1):
                for sy in (-1, 1): p.cyl(.018, .018, .12, (sx * .06, sy * .09, .06), WOOD_DARK, seg=5)
    p.box((.42, .18, .1), (-.1, -.5, .09), WOOD); p.box((.36, .12, .04), (-.1, -.5, .14), WATER)                        # Tränke
    sack(p, .5, -.4); sack(p, .36, -.32, 0, .08); barrel(p, .3, .2); crate(p, 1.2, -.45, 0, .18)
    for i in range(5): p.ball(.05, (1.2 + (i % 3 - 1) * .05, -.45 + (i // 3 - .5) * .06, .24), CROP[f], seg=6, rings=4)
    banner(p, -.55, .25, .5, .18, .36); flag(m, 1.35, 1.35, 0, 1.6, .38, .24); return m.finish()


def quarry(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; CUT = STONE.tint(1.12)
    patch(p, 2.98, 2.98, SOILM.tint(1.5)); clutter(p, 2.98, 2.98, 26, False)
    for i, (x, y, w, d, h) in enumerate(((-.2, 1.05, 2.3, .6, 1.15), (.95, .55, .75, .9, .85), (-1.0, .55, .7, .7, .75), (-.1, .62, 1.3, .4, .5))):   # abgestufte Bruchwand
        p.box((w, d, h), (x, y, h / 2), ROCKM.tint(1 + .06 * i), cuts=1, bevel=.03)
    for x, y, r in ((-1.15, 1.2, .3), (1.2, 1.15, .34), (.3, 1.2, .3)): p.rock(r, (x, y, .95), ROCKM, rough=.5)
    for x, y, z, a in ((.35, -.2, 0, 5), (.68, -.15, 0, -4), (.5, -.18, .22, 8), (1.05, -.3, 0, 12), (-.55, .1, 0, -8)): p.box((.3, .22, .2), (x, y, z + .14), CUT, r=rot(z=a), bevel=.012)   # behauene Quader
    # Kran mit Quader am Seil
    p.tube([(-.9, -.35, 0), (-.62, -.2, 1.5)], .045, WOOD_DARK, seg=6); p.tube([(-.35, -.35, 0), (-.62, -.2, 1.5)], .045, WOOD_DARK, seg=6); p.tube([(-.62, .3, 0), (-.62, -.2, 1.5)], .04, WOOD_DARK, seg=6)
    p.tube([(-.62, .1, 1.35), (-.62, -.85, 1.62)], .04, WOOD, seg=6); p.tube([(-.62, -.8, 1.6), (-.62, -.8, .72)], .01, LINEN, seg=4); p.box((.26, .2, .2), (-.62, -.8, .6), CUT, bevel=.012); p.cyl(.1, .1, .3, (-.62, -.2, .55), WOOD, seg=9, r=rot(y=90))
    # Arbeitsplatz des Steinmetzen unter einem Schutzdach
    for x in (.3, 1.2):
        for y in (-1.2, -.65): p.cyl(.035, .035, .8, (x, y, .4), S["post"], seg=7)
    p.roof(1.05, .7, .28 if f != "viking" else .45, (.75, -.92, .8), S["roof"], axis='x', curve=S["curve"], hip=S["hip"], rows=4, ridge=S["ridge"], over=.1)
    p.box((.46, .3, .22), (.75, -.92, .15), WOOD); p.box((.26, .2, .18), (.75, -.92, .35), MARBLE, bevel=.015); p.tube([(.9, -1.02, .3), (1.0, -1.05, .42)], .012, WOOD_LIGHT, seg=5)
    p.cyl(.2, .2, .06, (-.95, -1.1, .22), CUT, seg=14, r=rot(x=80)); p.cyl(.1, .1, .5, (-.25, -1.15, .14), MARBLE, seg=10, r=rot(y=90))      # Mühlstein, Säulentrommel
    for x, y in ((.1, -.6), (-.1, -.45), (1.25, .02), (-1.2, -.2)): p.rock(.08, (x, y, .05), STONE, rough=.7, sub=1)
    banner(p, .75, -1.24, .62, .2, .3); flag(m, -1.3, -1.3, 0, 1.4, .36, .22); return m.finish()


# ------------------------------------------------------------------ Brückenteil 2×2: Fahrbahn auf z=0, läuft entlang X, Pfeiler reichen unter Wasser
def bridge(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        p.box((2, 1.9, .16), (0, 0, -.08), STONE, cuts=1); p.box((2, 1.5, .02), (0, 0, .008), STONE_D)
        for s in (-1, 1): p.box((2, .16, .22), (0, s * .87, .1), STONE); p.box((2, .22, .05), (0, s * .87, .23), MARBLE)
        for s in (-1, 1): p.box((.5, 1.7, 1.2), (s * .75, 0, -.72), STONE_D, cuts=1)
        p.cyl(.5, .5, 1.72, (0, 0, -.62), DARK, seg=16, r=rot(x=90))
    else:
        W = LOG if f == "viking" else WOOD; R = WOOD_DARK if f == "viking" else RED_LACQ
        for i in range(8): p.box((.235, 1.8, .08), (-.875 + i * .25, 0, -.04), W.tint(.9 + .06 * (i % 3)))
        for s in (-1, 1): p.box((2, .12, .14), (0, s * .72, -.14), WOOD_DARK)
        for x in (-.75, .75):
            for s in (-1, 1): p.cyl(.09, .09, 1.7, (x, s * .82, -.45), R, seg=8); p.ball(.09, (x, s * .82, .42), BRONZE if f == "japan" else WOOD_LIGHT, seg=8, rings=5, squash=(1, 1, 1.2))
        for s in (-1, 1): p.box((2, .06, .06), (0, s * .82, .3), R); p.box((2, .04, .04), (0, s * .82, .16), R)
    for s, n in ((1, "rampa"), (-1, "rampb")):   # Auffahrt am Ufer, nur am Ende der Brücke gezeichnet
        q = m.part(n)
        with q.at((s * 1.0, 0, 0), rot(y=s * 17)):
            if f == "roman":
                q.box((1.3, 1.62, .2), (s * .6, 0, -.1), STONE, cuts=1)
                for e in (-1, 1): q.box((1.2, .2, .3), (s * .56, e * .87, .0), STONE)
            else:
                for i in range(5): q.box((.235, 1.8, .09), (s * (.12 + i * .25), 0, -.045), W.tint(.9 + .06 * (i % 3)))
                for e in (-1, 1): q.box((1.25, .13, .16), (s * .6, e * .8, -.02), WOOD_DARK)
        for e in (-1, 1): q.box((.22, .22, .62), (s * 1.02, e * .9, .16), STONE if f == "roman" else R, bevel=.03)
    for s in (-1, 1): p.box((.3, .02, .14), (0, s * (.96 if f == "roman" else .86), .1 if f == "roman" else .22), TEAM)
    return m.finish(ground=False)


# ------------------------------------------------------------------ Spähturm 1×1 (Norden): Ausguck auf vier Stämmen
def watchtower(name):
    m = Model(name); p = m.part("base"); H = 3.0; leg = lambda z: .43 - .17 * z / H
    for sx in (-1, 1):
        for sy in (-1, 1): p.tube([(sx * leg(0), sy * leg(0), 0), (sx * leg(H), sy * leg(H), H)], .055, LOG, seg=7); p.box((.18, .18, .1), (sx * .43, sy * .43, .05), STONE_D, bevel=.02)
    for k, z in enumerate((.25, 1.1, 1.95)):
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)): u, v = leg(z), leg(z + .8); p.tube([(-u, -u, z), (v, -v, z + .8)], .024, WOOD, seg=5); p.tube([(u, -u, z), (-v, -v, z + .8)], .024, WOOD, seg=5); p.tube([(-u - .05, -u, z), (u + .05, -u, z)], .03, WOOD_DARK, seg=5)
    planks(p, .86, .86, (0, 0, H - .02), D.BEAM); p.box((.8, .8, .06), (0, 0, H - .07), WOOD_DARK)
    for a in range(4):
        with p.at((0, 0, 0), rot(z=a * 90)): p.tube([(-.42, -.4, H + .36), (.42, -.4, H + .36)], .026, LOG, seg=5); p.box((.8, .03, .14), (0, -.4, H + .17), WOOD); p.box((.8, .025, .1), (0, -.395, H + .05), WOOD_LIGHT)
    for sx in (-1, 1):
        for sy in (-1, 1): p.tube([(sx * .37, sy * .37, H), (sx * .34, sy * .34, H + .95)], .032, WOOD_DARK, seg=5)
    p.roof(.8, .8, .5, (0, 0, H + .92), STRAW, axis='x', rows=4, over=.1, ridge=WOOD_DARK, thick=.08); finials(p, .8, .8, .5, (0, 0, H + .92), 'x', .06)
    for s in (-1, 1): shield(p, s * .2, -.43, H + .2, .12)
    for s in (-1, 1): p.tube([(s * .1, -.62, 0), (s * .08, -.4, H)], .018, WOOD_LIGHT, seg=4)
    for i in range(13): z = .16 + i * .22; p.box((.2, .025, .022), (0, -.62 + .22 * z / H, z), WOOD_LIGHT)
    p.tube([(.2, .1, H + .44), (.31, -.12, H + .47), (.4, -.34, H + .58), (.42, -.5, H + .76)], .045, D.MARB, seg=7)
    flag(m, 0, 0, H + 1.4, H + 1.95, .36, .22); return m.finish()


# ------------------------------------------------------------------ Leuchtfeuer 1×1 (Japan): Feuerkorb auf Steinsockel und Gerüst
def beacon(name):
    m = Model(name); p = m.part("base"); masonry(p, (.98, .98, .7), (0, 0, .35), STONE_J, taper=.8); p.box((.84, .84, .06), (0, 0, .72), D.BEAM_D, bevel=.01)
    for sx in (-1, 1):
        for sy in (-1, 1): p.tube([(sx * .34, sy * .34, .7), (sx * .26, sy * .26, 1.85)], .045, RED_LACQ, seg=6)
    for a in range(4):
        with p.at((0, 0, 0), rot(z=a * 90)): p.tube([(-.36, -.32, .98), (.36, -.32, .98)], .025, WOOD_DARK, seg=5); p.tube([(-.31, -.31, 1.0), (.27, -.27, 1.72)], .02, WOOD_DARK, seg=5); p.tube([(.31, -.31, 1.0), (-.27, -.27, 1.72)], .02, WOOD_DARK, seg=5)
    p.box((.8, .8, .06), (0, 0, 1.87), D.BEAM_D, bevel=.01); p.roof(.74, .74, .1, (0, 0, 1.6), ROOF_SLATE, axis='x', curve=.4, hip=.9, rows=2, over=.12)
    for k in range(8):
        a = k * math.pi / 4; p.tube([(.16 * math.cos(a), .16 * math.sin(a), 1.9), (.3 * math.cos(a), .3 * math.sin(a), 2.3)], .018, IRON, seg=4)
    for r, z in ((.2, 2.0), (.3, 2.29)): p.tube([(r * math.cos(k * math.pi / 6), r * math.sin(k * math.pi / 6), z) for k in range(13)], .02, IRON, seg=4)
    for k in range(7): a = k * .9; p.tube([(.2 * math.cos(a), .2 * math.sin(a), 1.95), (-.12 * math.cos(a), -.12 * math.sin(a), 2.42)], .045, LOG, seg=6)
    for i in range(6): p.tube([(.42, -.3 + (i % 3) * .1, .8 + (i // 3) * .09), (.42, -.3 + (i % 3) * .1, .8 + (i // 3) * .09), (.1, -.3 + (i % 3) * .1, .8 + (i // 3) * .09)], .04, LOG, seg=6)
    for i in range(6): p.box((.2, .03, .025), (0, -.5 + i * .02, .1 + i * .12), WOOD_LIGHT)
    banner(p, 0, -.35, 1.55, .2, .55); return m.finish()


# ------------------------------------------------------------------ Brückenkastell 2×2 (Rom): Torturm über der Fahrbahn, Durchfahrt entlang X
def bridgefort(name):
    m = Model(name); p = m.part("base")
    p.box((2, 1.9, .16), (0, 0, -.08), STONE, cuts=1); p.box((2, 1.3, .02), (0, 0, .008), STONE_D)
    for s in (-1, 1): p.box((.5, 1.9, 1.2), (s * .75, 0, -.72), STONE_D, cuts=1)
    for s in (-1, 1):
        masonry(p, (1.36, .42, 1.62), (0, s * .84, .81), STONE); masonry(p, (1.5, .5, .2), (0, s * .84, .1), STONE_D); p.box((1.44, .48, .06), (0, s * .84, 1.0), D.MARB, bevel=.01)
        for x in (-.45, .45): window(p, "roman", x, s * 1.05, 1.28, .11, .22)
        p.box((2, .16, .2), (0, s * .87, .1), STONE)
    masonry(p, (1.36, 1.3, .42), (0, 0, 1.45), STONE, course=.17)
    for s in (-1, 1): p.tube([(s * .69, .62 * math.cos(t * math.pi / 8), .93 + .36 * math.sin(t * math.pi / 8)) for t in range(9)], .06, MARBLE, seg=5)
    corbels(p, 1.36, 2.1, 1.66, STONE, .16, .06); p.box((1.56, 2.26, .09), (0, 0, 1.75), MARBLE, bevel=.014); p.box((1.46, 2.16, .06), (0, 0, 1.82), STONE_D)
    for x in (-.68, -.23, .23, .68):
        for s in (-1, 1): merlon(p, .2, .2, .25, (x, s * 1.02, 1.97), STONE)
    for y in (-.6, -.2, .2, .6):
        for s in (-1, 1): merlon(p, .2, .2, .25, (s * .68, y, 1.97), STONE)
    for s in (-1, 1):
        with p.at((0, 0, 0), rot(z=90)): banner(p, s * .84, -.76, 1.25, .22, .6); banner(p, s * .84, .76, 1.25, .22, .6)
    m.part("cap", pivot=(0, 0, 1.86)).box((.5, .5, .05), (0, 0, 1.87), WOOD_DARK)
    d = m.part("door", pivot=(0, 0, 0))
    for i in range(6): d.box((.07, .07, 1.2), (.35, -.55 + i * .22, .6), IRON)
    for z in (.2, .55, .9): d.box((.06, 1.24, .06), (.35, 0, z), IRON)
    flag(m, 0, 0, 1.85, 2.75, .46, .3); return m.finish(ground=False)


# ------------------------------------------------------------------ Feld 3×3 (begehbar)
KALE = Mat("Kale", "#4f8a63", PLAIN); SPROUT = Mat("Sprout", "#7fc04a", PLAIN); LEEK = Mat("Leek", "#8fb87a", PLAIN); ROOT = Mat("Root", "#b4567e", PLAIN); STUBBLE = Mat("Stubble", "#b89a55", PLAIN)
# Höhe, Farbe und Dichte je Volk: Wein und Oliven sind niedriger als Mais, Reis steht im Wasser
RIPE = {"roman": 1.0, "viking": 1.05, "japan": .9, "mongol": .85, "aztec": 1.5}


def tufts(p, f, rows, mat, height, ear=None, per=15, x0=-1.22, x1=1.22):
    """Reihen aus Halmbüscheln, mit Ähren, wenn ear gesetzt ist"""
    for y in rows:
        for k in range(per):
            x = x0 + (x1 - x0) * k / max(1, per - 1) + p.model.rng.uniform(-.04, .04); h = height * p.model.rng.uniform(.8, 1.25); y1 = y + p.model.rng.uniform(-.02, .02)
            if not hi(): p.cyl(.045, .012, h, (x, y1, .06 + h / 2), mat.tint(p.model.rng.uniform(.88, 1.12)), seg=3, caps=False, smooth=False); continue
            with p.sub() as g:
                for q in range(5):
                    a = g.uniform(0, 6.28); o = D.V(math.cos(a), math.sin(a), 0); b0 = D.V(x, y1, .045) + o * .022; e = b0 + o * g.uniform(.012, .04) + D.V(0, 0, h * g.uniform(.8, 1.25)); w_ = D.V(-o.y, o.x, 0) * .009
                    p.raw([(b0 - w_, b0 + w_, e)], mat.tint(.9), g.uniform(.85, 1.15), False, o + D.V(0, 0, .4))
                    if ear: d_ = (e - b0).normalized(); p.raw([(e - w_ * 1.5 - d_ * .02, e - d_ * .045, e + w_ * 1.5 - d_ * .02, e + d_ * .035)], ear, g.uniform(.95, 1.25), False, o + D.V(0, 0, .5))


def sheaf(p, x, y, mat):
    """Garbe: in der Mitte gebunden, oben aufgefächert"""
    p.cyl(.115, .042, .25, (x, y, .17), mat.tint(.86), seg=9, caps=False, smooth=False); p.cyl(.05, .05, .025, (x, y, .27), WOOD, seg=8)
    for k in range(7 if hi() else 3): a = k * 6.283 / 7; p.cyl(.016, .004, .11, (x + math.cos(a) * .035, y + math.sin(a) * .035, .335), mat.tint(.9 + .06 * (k % 4)), seg=4, r=rot(x=-math.sin(a) * 24, y=math.cos(a) * 24))


def cabbage(p, x, y, mat, r=.085):
    p.ball(r * .62, (x, y, .10), mat.tint(1.25), seg=7, rings=4, squash=(1, 1, .9))
    n = 6 if hi() else 4
    for k in range(n): a = 6.283 * k / n; p.ball(r * .55, (x + math.cos(a) * r * .62, y + math.sin(a) * r * .62, .085), mat.tint(.8 + .1 * (k % 3)), seg=5, rings=3, squash=(1, 1, .5))


def farm(name):
    """Feld mit vier Pflanzenständen: Saat, voller Wuchs, Ernte mit Garben, Wintergemüse"""
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); C = CROP[f]; wetland = f == "japan"
    p.box((2.86, 2.86, .04), (0, 0, .02), SOILM)
    n = 9; rows = [-1.22 + 2.44 * i / (n - 1) for i in range(n)]
    if not wetland:
        for y in rows: p.box((2.6, .15, .05), (0, y, .055), SOILM.tint(1.15), taper=(1, .4))
    a = m.part("spring")
    if wetland: a.box((2.66, 2.66, .02), (0, 0, .045), WATER)
    tufts(a, f, rows, SPROUT, .07, per=12)
    a = m.part("summer")
    if wetland: a.box((2.66, 2.66, .02), (0, 0, .045), WATER)
    green = {"roman": "#a9b548", "viking": "#93a848", "japan": "#8fbf4a", "mongol": "#a8ad4a", "aztec": "#6f9f40"}[f]
    tufts(a, f, rows, Mat("Green" + f, green, PLAIN), .155 * RIPE[f], ear=C if not wetland else D.Mat("RiceEar", "#c9c35a", PLAIN))
    a = m.part("autumn"); gold = {"japan": Mat("RiceGold", "#cdb04a", PLAIN), "aztec": Mat("MaizeDry", "#c79a45", PLAIN)}.get(f, C)
    tufts(a, f, rows[:5], gold, .165 * RIPE[f], ear=gold.tint(1.15)); tufts(a, f, rows[5:], STUBBLE, .045, per=13)
    for k in range(5): sheaf(a, -1.0 + k * .5, rows[6] + (k % 2) * .32, gold)
    a = m.part("winter")
    for i, y in enumerate(rows):
        if f == "japan" or i % 3 == 2:       # Lauch, Rettich und junges Wintergetreide in schmalen Reihen
            tufts(a, f, [y], LEEK if i % 2 else SPROUT.tint(.85), .10 if i % 2 else .06, per=11)
            if f in ("japan", "viking") and i % 2: [a.ball(.032, (-1.1 + k * .37, y, .07), LINEN if f == "japan" else ROOT, seg=6, rings=4) for k in range(7)]
        else: [cabbage(a, -1.15 + k * .33 + (i % 2) * .1, y, KALE.tint(m.rng.uniform(.85, 1.15))) for k in range(8 if hi() else 6)]
    for x, y in ((-1.15, 1.18), (1.05, 1.12)): a.box((.5, .22, .05), (x * .9, y, .085), STRAW, bevel=.01)     # Strohmulch gegen den Frost
    mat = {"roman": STONE, "viking": WOOD, "japan": SOILM.tint(1.25), "mongol": SOILM.tint(1.3), "aztec": STONE}[f]
    if f == "viking":
        for q, b in (((-1.42, -1.42), (-.4, -1.42)), ((.4, -1.42), (1.42, -1.42)), ((-1.42, 1.42), (1.42, 1.42)), ((-1.42, -1.42), (-1.42, 1.42)), ((1.42, -1.42), (1.42, 1.42))): fence(p, *q, *b, .2)
    else:
        for s in (-1, 1): p.box((2.95, .1, .1), (0, s * 1.42, .05), mat); p.box((.1, 2.75, .1), (s * 1.42, 0, .05), mat)
    p.box((.04, .04, .2), (1.3, -1.3, .1), WOOD_DARK); p.box((.18, .02, .12), (1.3, -1.3, .17), TEAM); return m.finish()


# ------------------------------------------------------------------ Militärgebäude 3×3
def yard(p, f):
    with p.sub():
        patch(p, 2.98, 2.98, SOILM.tint(1.3), .03)
        if f == "japan": pave(p, 2.5, 1.5, D.GREY_S.tint(1.15), 0, -.55, z=.042, size=.24)
        elif f == "roman": pave(p, 1.3, 2.0, D.LIME_S, 0, -.35, z=.042, size=.22)
        elif hi():
            for i in range(14): p.box((.34, .12, .02), (p.model.rng.uniform(-.05, .05), -1.4 + i * .13, .04), D.BEAM.tint(p.model.rng.uniform(.75, 1.05)), r=rot(z=p.model.rng.uniform(-6, 6)), bevel=.006)
        clutter(p, 2.98, 2.98, 22)


def barracks(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; yard(p, f)
    if f == "roman":
        hall(p, f, 2.5, .9, .72, (0, .85, .03), 'x', wins=(5, 1)); hall(p, f, .75, 1.6, .55, (-.95, -.45, .03), 'y', wins=(0, 3), dr=False, rh=.26); hall(p, f, .75, 1.6, .55, (.95, -.45, .03), 'y', wins=(0, 3), dr=False, rh=.26)
        for x in (-.4, .4): column(p, x, .25, .03, .7, .06)
        p.box((1.0, .2, .08), (0, .25, .76), MARBLE)
    elif f == "viking":
        hall(p, f, 2.4, 1.15, .62, (0, .65, .03), 'x', wins=(4, 1), rh=1.0, over=.16)
        for i in range(6): 
            if i not in (2, 3): shield(p, -1.0 + i * .4, .04, .42, .13)
        for x in (-1.25, -1.05, 1.05, 1.25): p.cyl(.05, .015, .7, (x, -1.25, .35), LOG, seg=6)
    else:
        hall(p, f, 2.3, 1.15, .62, (0, .65, .1), 'x', wins=(5, 2), over=.24, rh=.56); p.box((2.7, .06, .32), (0, -1.32, .2), PLASTER_J); p.roof(2.6, .1, .09, (0, -1.32, .36), ROOF_SLATE, axis='x', rows=2, over=.05, thick=.03); p.box((.7, .1, .5), (0, -1.32, .28), RED_LACQ)
    banner(p, -.55, .24 if f == "roman" else .03, .5, .2, .46); banner(p, .55, .24 if f == "roman" else .03, .5, .2, .46)
    # Übungsplatz: Puppe und Waffenständer
    for x in (-.35, .3): p.cyl(.03, .03, .5, (x, -.6, .27), WOOD_DARK, seg=5); p.cyl(.09, .07, .26, (x, -.6, .4), HAY, seg=7); p.box((.4, .04, .04), (x, -.6, .47), WOOD); p.ball(.065, (x, -.6, .6), LINEN, seg=7, rings=5)
    with p.sub(): rack(p, 0, -.98, .03, .62); rack(p, -.72 if f == "viking" else .62, -1.05, .03, .4, 0, "sword")
    flag(m, 1.32, -1.3 if f != "japan" else -1.1, 0, 1.75, .46, .3); return m.finish()


def target(p, x, y, z=.32, r=.2):
    if hi():
        for i in range(4): p.cyl(r * 1.04, r * 1.04, .016, (x, y + .055 - .016 * i, z), HAY.tint(.85 + .1 * (i % 2)), seg=14, r=rot(x=90))
        for q in ((.06, .05), (-.05, .02), (.01, -.08)): p.tube([(x + q[0], y - .03, z + q[1]), (x + q[0] * 1.3, y - .20, z + q[1] * 1.2 + .03)], .006, D.BEAM_L, seg=4); p.cyl(.016, .004, .04, (x + q[0] * 1.3, y - .19, z + q[1] * 1.2 + .028), TEAM, seg=4, r=rot(x=90))
    for i, (k, c) in enumerate(((1, BUN), (.72, RED_LACQ), (.44, BUN), (.2, RED_LACQ))): p.cyl(r * k, r * k, .04, (x, y - .008 * i, z), c, seg=12, r=rot(x=90))
    for s in (-1, 1): p.tube([(x + s * .04, y + .03, z + .22), (x + s * .15, y + .1, .03)], .015, WOOD_DARK, seg=4)
    p.tube([(x, y + .03, z + .22), (x, y + .28, .03)], .015, WOOD_DARK, seg=4)


def archery(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; yard(p, f)
    hall(p, f, 1.05, 2.2, .6, (-.85, .2, .03), 'y', wins=(0, 4), rh={"roman": .34, "viking": .8, "japan": .5}[f], over=.14)
    for i, x in enumerate((.15, .65, 1.15)): target(p, x, .95, .34, .19); p.box((.02, 1.7, .012), (x + .25, .0, .045), LINEN)
    p.box((1.4, .06, .5), (.65, 1.3, .28), S["wall"]); p.roof(1.4, .12, .1, (.65, 1.3, .53), S["roof"], axis='x', rows=2, over=.05, thick=.04)
    for x in (.0, 1.3): p.box((.06, .06, .5), (x, -1.0, .27), WOOD_DARK)
    p.box((1.36, .05, .05), (.65, -1.0, .34), WOOD); 
    for i in range(4): p.tube([(.2 + i * .3, -1.04, .12), (.13 + i * .3, -1.06, .32), (.2 + i * .3, -1.04, .55)], .014, WOOD_LIGHT, seg=4)
    if f == "japan": p.box((.7, .5, .02), (.65, -.72, .06), LINEN)
    barrel(p, 1.3, -.7, .03, .08, .24)
    for i in range(5): p.cyl(.007, .007, .3, (1.27 + .015 * i, -.72 + .02 * (i % 3), .34), LINEN, seg=3)
    banner(p, -.85, -.94, .72 if f != "japan" else .78, .3, .26); flag(m, 1.32, -1.32, 0, 1.7, .46, .3); return m.finish()


def horse(p, x, y, mat, z=.03):
    """stehendes Pferd mit Brust, Kruppe, Mähne und Schweif"""
    H = mat.tint(.55); p.ball(.13, (x, y + .11, z + .37), mat, seg=9, rings=6, squash=(.82, 1.1, .95)); p.ball(.125, (x, y - .12, z + .37), mat, seg=9, rings=6, squash=(.80, 1.05, 1.0)); p.tube([(x, y - .14, z + .36), (x, y + .13, z + .36)], .108, mat, seg=9)
    p.tube([(x, y - .17, z + .42), (x, y - .26, z + .56), (x, y - .31, z + .65)], [.082, .062, .050], mat, seg=8); p.tube([(x, y - .28, z + .67), (x, y - .37, z + .61), (x, y - .45, z + .55)], [.050, .044, .030], mat, seg=8); p.ball(.030, (x, y - .455, z + .545), H, seg=6, rings=4)
    for s_ in (-1, 1): p.cyl(.014, .002, .05, (x + s_ * .024, y - .285, z + .735), mat, seg=4)
    p.tube([(x, y - .265, z + .72), (x, y - .20, z + .62), (x, y - .10, z + .49)], [.018, .028, .014], H, seg=5); p.tube([(x, y + .23, z + .43), (x, y + .30, z + .34), (x, y + .31, z + .16)], [.018, .032, .010], H, seg=6)
    for sx in (-1, 1):
        for sy in (-1, 1): p.tube([(x + sx * .062, y + sy * .15, z + .30), (x + sx * .064, y + sy * .165, z + .16), (x + sx * .064, y + sy * .15, z + .03)], [.038, .021, .018], mat.tint(.88), seg=6); p.cyl(.026, .020, .035, (x + sx * .064, y + sy * .148, z + .018), DARK, seg=6)


def stable(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; yard(p, f); w, d = 2.4, .95
    y = .8; h = .68; p.box((w, .07, h), (0, y + d / 2, .04 + h / 2), S["wall"])
    for i in range(5): p.box((.07, d, h * .75 if 0 < i < 4 else h), (-w / 2 + w * i / 4, y, .04 + h * (.375 if 0 < i < 4 else .5)), S["wall"] if i in (0, 4) else WOOD); p.box((.09, .09, h), (-w / 2 + w * i / 4, y - d / 2, .04 + h / 2), S["post"])
    p.box((w + .1, .08, .08), (0, y - d / 2, h), S["trim"])
    p.roof(w, d, {"roman": .36, "viking": .72, "japan": .46}[f], (0, y, h + .04), S["roof"], axis='x', curve=S["curve"], hip=S["hip"], rows=S["rows"], ridge=S["ridge"], over=.18)
    if not S["hip"]:
        for e in (-1, 1): p.gable(d, {"roman": .35, "viking": .7}[f], (e * (w / 2 - .02), y, h + .04), S["wall"], axis='x')
    if f == "viking": finials(p, w, d, .72, (0, y, h + .04), 'x', .18)
    for i, c in ((0, LEATHER), (1, Mat("HorseDark", "#3c2a20", PLAIN)), (3, Mat("HorseGrey", "#b7b0a6", PLAIN))): horse(p, -w / 2 + w * (i + .5) / 4, y - .25, c)
    for x, yy, z in ((.3, .85, .1), (.3, .85, .28)): p.box((.42, .3, .18), (x, yy, .04 + z), HAY, bevel=.02)
    for a, b in (((-1.35, -1.35), (-.35, -1.35)), ((.35, -1.35), (1.35, -1.35)), ((-1.35, -1.35), (-1.35, .2)), ((1.35, -1.35), (1.35, .2))): fence(p, *a, *b, .3, WOOD if f != "japan" else RED_LACQ)
    p.box((.7, .22, .14), (-.75, -.75, .11), WOOD); p.box((.62, .15, .02), (-.75, -.75, .18), WATER); p.cyl(.22, .16, .16, (.75, -.75, .12), HAY, seg=8)
    banner(p, -.6, y - d / 2 - .06, .52, .26, .24); banner(p, .6, y - d / 2 - .06, .52, .26, .24); flag(m, 0, -1.36, 0, 1.6, .46, .3); return m.finish()


def siegeworks(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; yard(p, f); w, d, h = 1.7, 1.5, .95; x0, y0 = -.4, .5
    for sx in (-1, 0, 1):
        for sy in (-1, 1): p.box((.12, .12, h), (x0 + sx * w / 2, y0 + sy * d / 2, .04 + h / 2), S["post"] if f != "roman" else WOOD_DARK)
    p.box((w, .07, h * .8), (x0, y0 + d / 2, .04 + h * .4), S["wall"]); p.box((.07, d, h * .8), (x0 - w / 2, y0, .04 + h * .4), S["wall"])
    for sy in (-1, 1): p.box((w + .2, .1, .1), (x0, y0 + sy * d / 2, h), S["dark"])
    p.roof(w, d, {"roman": .45, "viking": .95, "japan": .62}[f], (x0, y0, h + .05), S["roof"], axis='x', curve=S["curve"], hip=S["hip"], rows=S["rows"], ridge=S["ridge"], over=.16)
    if f == "viking": finials(p, w, d, .95, (x0, y0, h + .05), 'x', .16)
    if f == "roman":
        for e in (-1, 1): p.gable(d, .44, (x0 + e * (w / 2 - .02), y0, h + .05), PLASTER_W, axis='x')
    # halbfertiges Katapult
    for s in (-1, 1): p.box((.08, 1.0, .1), (x0 + s * .25, y0 - .1, .3), WOOD_LIGHT); p.box((.07, .07, .5), (x0 + s * .25, y0 - .2, .55), WOOD_LIGHT)
    p.box((.6, .08, .08), (x0, y0 - .2, .78), WOOD_LIGHT); p.tube([(x0, y0 + .2, .35), (x0, y0 - .55, .95)], .035, WOOD, seg=6); p.ball(.09, (x0, y0 - .58, .98), IRON, seg=7, rings=4, squash=(1, 1, .5))
    for sx in (-1, 1): 
        for yy in (.25, -.45): p.cyl(.17, .17, .05, (x0 + sx * .34, y0 + yy, .2), WOOD, seg=12, r=rot(y=90)); p.cyl(.05, .05, .07, (x0 + sx * .34, y0 + yy, .2), IRON, seg=8, r=rot(y=90))
    logs(p, 1.02, .75, 3, 1.0, .08, 'y')
    for i, (x, y, z) in enumerate(((.8, -.55, .12), (1.02, -.6, .12), (.9, -.42, .12), (.91, -.53, .29))): p.ball(.115, (x, y, z), ROCKM, seg=8, rings=6)
    p.cyl(.26, .26, .05, (1.0, -1.15, .3), WOOD, seg=12, r=rot(x=78)); p.box((.6, .34, .05), (-.7, -.95, .4), WOOD)
    for sx in (-1, 1): p.box((.05, .3, .38), (-.7 + sx * .24, -.95, .2), WOOD_DARK)
    p.box((.2, .05, .02), (-.7, -.95, .44), STEEL); crate(p, -1.2, -1.0, .03, .26)
    banner(p, x0 - .45, y0 - d / 2 - .07, .78, .24, .32); banner(p, x0 + .45, y0 - d / 2 - .07, .78, .24, .32); flag(m, 1.32, -1.35 + .1, 0, 1.7, .46, .3); return m.finish()


def smithy(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; yard(p, f)
    top = hall(p, f, 1.5, 1.3, .66, (-.5, .6, .03), 'x', wins=(2, 1), rh={"roman": .4, "viking": .85, "japan": .55}[f])
    masonry(p, (.52, .52, 1.75), (.72, .8, .9), STONE_D if f != "roman" else STONE, taper=.7, course=.12); p.box((.44, .44, .08), (.72, .8, 1.78), STONE_D, bevel=.012); p.cyl(.1, .1, .04, (.72, .8, 1.83), FIRE, seg=8)
    p.box((.36, .1, .3), (.72, .51, .28), DARK); p.box((.28, .08, .14), (.72, .49, .2), FIRE)
    for x in (.05, 1.3): p.box((.09, .09, .78), (x, -.75, .42), S["post"])
    p.box((1.4, .08, .08), (.68, -.75, .82), S["dark"]); shed(p, S, .68, -.28, .93, 1.45, 1.02, 12); torch(p, .05, -.80, .55); torch(p, 1.3, -.80, .55)
    # Amboss, Wasserfass, Waffen
    p.cyl(.13, .14, .2, (.68, -.35, .14), LOG, seg=8); p.box((.3, .12, .1), (.68, -.35, .3), IRON); p.cyl(.05, .004, .16, (.45, -.35, .31), IRON, seg=6, r=rot(y=-90)); p.box((.13, .06, .06), (.7, -.36, .4), STEEL); p.tube([(.7, -.36, .4), (.88, -.42, .44)], .012, WOOD_LIGHT, seg=4)
    barrel(p, 1.2, -.3, .03, .12, .28); p.box((.8, .04, .04), (-.7, -.72, .42), D.BEAM, bevel=.008)
    for x in (-1.05, -.35): p.box((.05, .05, .45), (x, -.72, .25), D.BEAM_D, bevel=.008)
    for i in range(3): shield(p, -.95 + i * .25, -.77, .28, .11)
    with p.sub(): rack(p, -.82, -1.12, .03, .5, 0, "sword")
    crate(p, -.35, -1.1, .03, .22); p.rock(.12, (-.35, -1.1, .27), IRON, rough=.6, sub=1); flag(m, 1.32, -1.32, 0, 1.55, .42, .28); return m.finish()


# ------------------------------------------------------------------ Turm, Mauer, Tor
def tower(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        masonry(p, (.96, .96, .3), (0, 0, .15), STONE_D, taper=.93); masonry(p, (.82, .82, 1.95), (0, 0, 1.25), STONE); corbels(p, .82, .82, 2.17, STONE, .14, .07); p.box((.98, .98, .10), (0, 0, 2.27), MARBLE, bevel=.014); p.box((.92, .92, .1), (0, 0, 2.36), STONE); p.box((.88, .88, .03), (0, 0, 1.52), D.MARB, bevel=.01)
        for x in (-.36, 0, .36):
            for y in (-.36, 0, .36):
                if x or y: merlon(p, .19, .19, .24, (x, y, 2.5), STONE)
        q = m.part("cap", pivot=(0, 0, 2.41)); q.cyl(.03, .03, .4, (0, 0, 2.6), WOOD_DARK, seg=5); door(p, f, 0, -.42, .3, .24, .38)
        for z in (1.2, 1.75): window(p, f, 0, -.42, z, .1, .2); window(p, f, .42, 0, z, .1, .2, "x"); window(p, f, -.42, 0, z, .1, .2, "x")
        banner(p, -.26, -.43, 1.45, .17, .6); banner(p, .26, -.43, 1.45, .17, .6)
        top = 2.4
    elif f == "viking":
        for sx in (-1, 1):
            for sy in (-1, 1): p.tube([(sx * .42, sy * .42, 0), (sx * .32, sy * .32, 1.95)], .06, LOG, seg=6)
        for z in (.55, 1.15):
            for a in range(4):
                with p.at((0, 0, 0), rot(z=a * 90)): p.tube([(-.4 + z * .05, -.4 + z * .05, z - .45), (.4 - z * .05, -.4 + z * .05, z + .1)], .025, WOOD, seg=5); p.box((.78, .05, .06), (0, -.38 + z * .05, z), WOOD_DARK)
        planks(p, .96, .96, (0, 0, 1.77), D.BEAM); p.box((.94, .94, .06), (0, 0, 1.73), WOOD_DARK); parapet(p, .90, .40, 1.97); q = m.part("cap", pivot=(0, 0, 1.84)); q.box((.78, .78, .2), (0, 0, 2.16), DARK)
        for sx in (-1, 1):
            for sy in (-1, 1): q.box((.07, .07, .5), (sx * .39, sy * .39, 2.3), WOOD_DARK)
        q.roof(.86, .86, .62, (0, 0, 2.5), STRAW, axis='x', rows=4, over=.09, ridge=WOOD_DARK, thick=.09); finials(q, .86, .86, .62, (0, 0, 2.5), 'x', .06)
        for s in (-1, 1): shield(p, -.22 * s, -.47, 1.97, .13); shield(p, s * .47, 0, 1.97, .13, "x")
        p.tube([(-.1, -.44, 0), (-.06, -.36, 1.75)], .016, WOOD_LIGHT, seg=4); p.tube([(.1, -.44, 0), (.06, -.36, 1.75)], .016, WOOD_LIGHT, seg=4)
        for i in range(8): p.box((.18, .025, .02), (0, -.435 + i * .009, .2 + i * .2), WOOD_LIGHT)
        top = 3.1
    else:
        masonry(p, (.96, .96, .75), (0, 0, .375), STONE_J, taper=.8); p.box((.7, .7, .7), (0, 0, 1.1), PLASTER_J, cuts=1); p.box((.76, .76, .05), (0, 0, .80), D.BEAM_D, bevel=.01); p.box((.74, .74, .035), (0, 0, 1.24), D.BEAM_D)
        for sx in (-1, 1):
            for sy in (-1, 1): p.box((.07, .07, .72), (sx * .35, sy * .35, 1.1), WOOD_DARK)
        p.roof(.72, .72, .26, (0, 0, 1.44), ROOF_SLATE, axis='x', curve=.4, hip=.9, rows=4, over=.14); q = m.part("cap", pivot=(0, 0, 1.79)); q.box((.58, .58, .55), (0, 0, 1.88), PLASTER_J, cuts=1); p.box((.86, .86, .06), (0, 0, 1.75), RED_LACQ); p.box((.62, .62, .22), (0, 0, 1.62), WOOD_DARK)
        for sx in (-1, 1):
            for sy in (-1, 1): q.box((.05, .05, .56), (sx * .29, sy * .29, 1.88), WOOD_DARK)
        for z, d, p2 in ((1.15, .355, p), (1.95, .295, q)): window(p2, f, 0, -d, z, .2, .16); window(p2, f, d, 0, z, .2, .16, "x"); window(p2, f, -d, 0, z, .2, .16, "x")
        q.roof(.6, .6, .42, (0, 0, 2.15), ROOF_SLATE, axis='x', curve=.42, hip=.5, rows=5, over=.18, ridge=ROOF_SLATE.tint(.65)); banner(p, -.24, -.37, 1.08, .14, .5); banner(p, .24, -.37, 1.08, .14, .5); top = 2.6
    flag(m, 0, 0, top, top + .62, .36, .22); return m.finish()


def wall(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        wallstones(p, STONE, 0, .90, .15); p.box((1, 1, .06), (0, 0, .93), MARBLE, cuts=1)
        for sx in (-1, 1):
            for sy in (-1, 1): merlon(p, .27, .27, .2, (sx * .34, sy * .34, 1.05), STONE)
    elif f == "viking":
        wallstones(p, STONE_D, 0, .30, .15)
        for i in range(4):
            for j in range(4):
                if i in (0, 3) or j in (0, 3): h = m.rng.uniform(.98, 1.12); x, y = -.375 + i * .25, -.375 + j * .25; p.cyl(.12, .12, h - .1, (x, y, h / 2 - .05), LOG, seg=7); p.cyl(.12, .01, .16, (x, y, h - .02), LOG_END, seg=7)
        p.box((.96, .96, .05), (0, 0, .72), WOOD); p.box((1, 1, .06), (0, 0, .5), WOOD_DARK)
    else:
        wallstones(p, STONE_J, 0, .45, .15); p.box((.86, .86, .42), (0, 0, .64), PLASTER_J); p.box((1, 1, .04), (0, 0, .83), WOOD_DARK)
        walltiles(p)
    return m.finish()


def palisade(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); W = {"roman": WOOD_LIGHT, "viking": LOG, "japan": WOOD, "mongol": WOOD_LIGHT.tint(.85), "aztec": WOOD_LIGHT}[f]
    p.box((1, 1, .1), (0, 0, .05), SOILM.tint(1.1), taper=.9)
    for i in range(4):
        for k in range(2):      # Kreuz aus Pfählen: schließt in beide Richtungen
            a = -.375 + i * .25; h = m.rng.uniform(.82, .98); x, y = (a, m.rng.uniform(-.03, .03)) if k == 0 else (m.rng.uniform(-.03, .03), a)
            p.cyl(.105, .1, h - .12, (x, y, (h - .12) / 2), W.as_(D.GRAIN).tint(m.rng.uniform(.82, 1.1)), seg=7); p.cyl(.1, .01, .18, (x, y, h - .04), LOG_END, seg=7)
    for z in (.3, .62):
        p.box((1, .1, .05), (0, .09, z), D.BEAM_D, bevel=.012); p.box((.1, 1, .05), (.09, 0, z), D.BEAM_D, bevel=.012)
        if hi():
            for i in range(4): p.tube([(-.375 + i * .25 - .05, -.115, z - .035), (-.375 + i * .25 + .05, -.115, z + .035)], .012, D.LINEN.tint(.75), seg=4)
    if f == "roman":        # Wehrgang, nur zu sehen, wenn ein Schütze oben steht
        q = m.part("post"); q.box((.92, .92, .05), (0, 0, .775), WOOD); q.box((.96, .06, .05), (0, .45, .74), WOOD_DARK); q.box((.96, .06, .05), (0, -.45, .74), WOOD_DARK)
        for sx in (-1, 1):
            for sy in (-1, 1): q.cyl(.035, .035, .76, (sx * .42, sy * .42, .38), WOOD_DARK, seg=6)
    return m.finish()


def palisadegate(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); W = {"roman": WOOD_LIGHT, "viking": LOG, "japan": WOOD, "mongol": WOOD_LIGHT.tint(.85), "aztec": WOOD_LIGHT}[f]
    for s in (-1, 1):
        for i in range(3): h = 1.0 + .06 * (i % 2); p.cyl(.11, .1, h, (s * (.95 + i * .22), 0, h / 2), W.as_(D.GRAIN).tint(.88 + .1 * (i % 2)), seg=7); p.cyl(.1, .01, .18, (s * (.95 + i * .22), 0, h + .08), LOG_END, seg=7)
        p.cyl(.11, .1, 1.7, (s * .8, 0, .85), WOOD_DARK, seg=8); p.box((.7, .1, .06), (s * 1.15, .1, .4), WOOD_DARK); p.tube([(s * .85, .1, 1.0), (s * 1.2, .42, 0)], .04, WOOD_DARK, seg=6)
    p.box((1.9, .16, .14), (0, 0, 1.55), WOOD_DARK); banner(p, 0, -.1, 1.32, .36, .3)
    if f == "japan": p.box((2.1, .3, .06), (0, 0, 1.66), ROOF_SLATE, taper=.8)
    if f == "viking": shield(p, -.8, -.12, 1.25, .13); shield(p, .8, -.12, 1.25, .13)
    d = m.part("door", pivot=(0, 0, 0))
    for i in range(7): d.box((.2, .08, 1.05), (-.64 + i * .213, 0, .55), WOOD if i % 2 else W)
    for z in (.3, .8): d.box((1.46, .12, .07), (0, 0, z), WOOD_DARK)
    return m.finish()


def gate(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); S = STYLE[f]; W = {"roman": STONE, "viking": LOG, "japan": STONE_J}[f]
    for s in (-1, 1):
        if f == "viking" and hi():
            p.box((.62, .84, 1.3), (s * 1.13, 0, .65), WOOD_DARK)
            for i in range(5):
                for y in (-.42, .42): h = p.model.rng.uniform(1.30, 1.42); p.cyl(.078, .074, h, (s * 1.13 - .29 + i * .145, y, h / 2), D.LOGM.tint(p.model.rng.uniform(.82, 1.1)), seg=7); p.cyl(.074, .008, .13, (s * 1.13 - .29 + i * .145, y, h + .06), D.ENDM, seg=7)
            for y in (-.46, .46): p.box((.70, .035, .06), (s * 1.13, y, .45), D.BEAM_D, bevel=.008); p.box((.70, .035, .06), (s * 1.13, y, 1.10), D.BEAM_D, bevel=.008)
        else: masonry(p, (.72, .96, 1.35 if f != "japan" else .8), (s * 1.13, 0, .675 if f != "japan" else .4), W, taper=1 if f == "roman" else .96); torch(p, s * .86, -.49, .80 if f == "roman" else .5)
        if f == "roman":
            p.box((.8, 1.0, .08), (s * 1.12, 0, 1.38), MARBLE)
            for y in (-.36, 0, .36):
                for x in (-.25, .25): merlon(p, .19, .19, .2, (s * 1.12 + x, y, 1.5), STONE)
            banner(p, s * 1.13, -.5, .85, .24, .6)
        elif f == "viking":
            p.cyl(.1, .09, 1.95, (s * .82, -.42, .97), WOOD_DARK, seg=8); p.cyl(.1, .09, 1.95, (s * .82, .42, .97), WOOD_DARK, seg=8); shield(p, s * 1.15, -.5, .95, .17)
            for x in (-.24, 0, .24):
                for y in (-.36, .36): p.cyl(.11, .01, .22, (s * 1.13 + x, y, 1.42), LOG_END, seg=7)
        else:
            p.box((.66, .84, .5), (s * 1.13, 0, 1.03), PLASTER_J); p.cyl(.075, .075, 1.6, (s * .8, -.36, .8), RED_LACQ, seg=9); p.cyl(.075, .075, 1.6, (s * .8, .36, .8), RED_LACQ, seg=9); banner(p, s * 1.13, -.46, 1.0, .22, .46)
    if f == "roman":
        masonry(p, (1.6, .8, .34), (0, 0, 1.5), STONE, course=.17); p.box((1.7, .9, .07), (0, 0, 1.7), MARBLE, bevel=.012); corbels(p, 1.6, .8, 1.67, STONE, .16, .05); p.poly([(-.5, 0), (.5, 0), (0, .3)], .5, (0, 0, 1.73), MARBLE); p.cyl(.11, .11, .56, (0, 0, 1.84), TEAM_PLAIN, seg=12, r=rot(x=90))
    elif f == "viking":
        p.box((2.0, .95, .1), (0, 0, 1.72), WOOD); p.roof(1.9, .8, .7, (0, 0, 1.95), STRAW, axis='x', rows=4, over=.1, ridge=WOOD_DARK, thick=.09); finials(p, 1.9, .8, .7, (0, 0, 1.95), 'x', .1); p.box((1.4, .02, .22), (0, -.48, 1.6), TEAM)
    else:
        p.box((1.9, .1, .12), (0, -.36, 1.5), RED_LACQ); p.box((1.9, .1, .12), (0, .36, 1.5), RED_LACQ); p.roof(2.4, .85, .5, (0, 0, 1.58), ROOF_SLATE, axis='x', curve=.42, hip=.4, rows=5, over=.18, ridge=ROOF_SLATE.tint(.65)); p.box((.5, .05, .24), (0, -.42, 1.36), TEAM)
    d = m.part("door", pivot=(0, 0, 0))
    for i in range(7): d.box((.205, .09, 1.18), (-.64 + i * .213, 0, .6), D.BEAM if i % 2 else D.BEAM_D, bevel=.012)
    if hi():
        for i in range(7):
            for z in (.3, .9):
                for sy in (-1, 1): d.ball(.018, (-.64 + i * .213, sy * .07, z), IRON if f != "japan" else GOLD, seg=5, rings=3)
    for z in (.3, .9): d.box((1.46, .13, .07), (0, 0, z), IRON if f != "japan" else BRONZE)
    return m.finish()


# ------------------------------------------------------------------ Markt, Tempel 3×3, Festung 4×4
def stall(p, x, y, col, goods, w=.72, a=0):
    with p.at((x, y, .04), rot(z=a)):
        for sx in (-1, 1):
            for sy, h in ((-1, .56), (1, .7)): p.box((.045, .045, h), (sx * w / 2, sy * .22, h / 2), WOOD_DARK)
        stripes(p, w, col)
        p.box((w, .34, .06), (0, -.04, .28), WOOD); p.box((w * .94, .3, .22), (0, -.04, .14), WOOD_DARK)
        for i, g in enumerate(goods): p.ball(.06, (-w * .36 + i * w * .24, -.08, .34), g, seg=6, rings=4); p.ball(.055, (-w * .3 + i * w * .24, .04, .34), g, seg=6, rings=4)


def market(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base"); yard(p, f)
    red, grn, org, blu = Mat("Fruit", "#b8322a", PLAIN), Mat("Herb", "#5c8f35", PLAIN), Mat("Orange", "#d98a2b", PLAIN), Mat("Dye", "#3d5f9a", PLAIN)
    hall(p, f, 1.5, .8, .55, (-.5, .95, .03), 'x', wins=(3, 1), rh={"roman": .3, "viking": .6, "japan": .42}[f], over=.14)
    stall(p, -.85, -.35, TEAM, (red, grn, org, red)); stall(p, .15, -.35, OCHRE, (blu, HAY, red, grn)); stall(p, .95, .45, TEAM, (org, org, grn, HAY), a=90 if f != "viking" else 70); stall(p, -.4, -1.1, TEAM, (GOLD, BRONZE, GOLD, STEEL))
    for x, y in ((1.2, -.35), (1.05, -.5), (1.28, -.55)): sack(p, x, y, .03)
    crate(p, .55, -1.15, .03, .22); crate(p, .8, -1.1, .03, .2); crate(p, .67, -1.12, .25, .18); barrel(p, 1.1, -1.05, .03); barrel(p, .5, 1.1, .03, .1, .26)
    # Waage
    p.cyl(.02, .03, .5, (.72, .98, .28), BRONZE, seg=6); p.box((.42, .02, .02), (.72, .98, .52), BRONZE)
    for s in (-1, 1): p.cyl(.004, .004, .16, (.72 + s * .2, .98, .44), BRONZE, seg=3); p.cyl(.08, .05, .03, (.72 + s * .2, .98, .35), GOLD, seg=8)
    flag(m, 1.34, -1.34, 0, 1.6, .46, .3); return m.finish()


def temple(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        for i in range(3): p.box((2.86 - i * .22, 2.86 - i * .22, .1), (0, 0, .05 + i * .1), D.MARB.tint(1 - .04 * (i % 2)), bevel=.016)
        p.box((1.35, 1.6, 1.0), (0, .25, .8), PLASTER_W, cuts=1); door(p, f, 0, -.56, .3, .4, .62)
        for x in (-.95, -.32, .32, .95): column(p, x, -.95, .3, 1.02, .085); column(p, x, 1.05, .3, 1.02, .085)
        for y in (-.28, .38):
            for x in (-.95, .95): column(p, x, y, .3, 1.02, .085)
        p.box((2.2, 2.3, .13), (0, .05, 1.38), MARBLE, bevel=.012); frieze(p); p.roof(2.1, 2.2, .5, (0, .05, 1.44), ROOF_RED, axis='y', rows=6, over=.06); p.gable(2.1, .48, (0, -1.02, 1.44), MARBLE, axis='y'); p.gable(2.1, .48, (0, 1.12, 1.44), MARBLE, axis='y')
        p.cyl(.15, .15, .05, (0, -1.08, 1.62), GOLD, seg=14, r=rot(x=90)); p.ball(.09, (0, -1.02, 2.02), GOLD, seg=8, rings=6)
        for x in (-.63, .63): banner(p, x, -.58, .95, .24, .56)
        p.cyl(.16, .2, .3, (0, -1.27, .4), MARBLE, seg=10); p.cyl(.09, .015, .2, (0, -1.27, .64), FIRE, seg=6)
    elif f == "viking":
        pave(p, 2.9, 2.9, D.GREY_S, z=.05, size=.24); clutter(p, 2.9, 2.9, 24); hall(p, f, 1.5, 1.9, .62, (0, .2, .08), 'y', wins=(0, 3), rh=.78, over=.24, dw=.42, dh=.55)
        hall(p, f, 1.0, 1.25, .42, (0, .2, 1.32), 'y', wins=(0, 2), dr=False, rh=.72, over=.17, base=.03); hall(p, f, .5, .6, .3, (0, .2, 2.22), 'y', wins=(0, 0), dr=False, rh=.55, over=.1, base=.03)
        for s in (-1, 1): p.poly([(-.17, 0), (.17, 0), (.2, .62), (0, .85), (-.2, .62)], .13, (s * 1.1, -1.12, .08), STONE_D, bevel=.02); p.tube([(s * 1.1 - .08, -1.2, .3), (s * 1.1 + .08, -1.2, .45), (s * 1.1 - .07, -1.2, .62), (s * 1.1, -1.2, .76)], .018, GOLD, seg=4); shield(p, s * .55, -.79, .5, .14); shield(p, s * .78, .2, .5, .14, "x")
        p.cyl(.26, .3, .1, (0, -1.15, .12), STONE_D, seg=10); p.cyl(.13, .02, .3, (0, -1.15, .3), FIRE, seg=6)
    else:
        pave(p, 2.9, 2.9, D.GREY_S.tint(1.15), z=.07, size=.24); clutter(p, 2.9, 2.9, 24); masonry(p, (1.95, 1.75, .36), (0, .3, .22), STONE_J, taper=.95, course=.18, accent=.4)
        z = .4
        for i, (w, h) in enumerate(((1.35, .55), (1.05, .42), (.78, .36))):
            hall(p, f, w, w * .92, h, (0, .3, z), 'x', wins=(3 if i == 0 else 2, 1), dr=i == 0, over=.3 - i * .04, rh=.34 if i < 2 else .46, base=.04, hip=.85 if i < 2 else .7); z += h + .34
        p.cyl(.03, .015, .6, (0, .3, z + .5), GOLD, seg=6)
        for k in range(3): p.cyl(.08 - k * .015, .08 - k * .015, .025, (0, .3, z + .42 + k * .12), GOLD, seg=8)
        for x in (-.62, .62): p.cyl(.065, .055, 1.1, (x, -1.12, .6), RED_LACQ, seg=8)   # Torbogen
        p.box((1.75, .13, .1), (0, -1.12, 1.18), RED_LACQ); p.box((1.4, .09, .08), (0, -1.12, .95), RED_LACQ); p.box((1.85, .17, .05), (0, -1.12, 1.25), WOOD_DARK); p.box((.2, .11, .2), (0, -1.12, 1.07), TEAM)
        for i in range(3): p.box((.7, .12, .1 * (3 - i)), (0, -.62 - i * .11, .1 + .05 * (3 - i)), STONE_J)
        for x in (-1, 1): p.cyl(.07, .07, .3, (x, -.75, .25), STONE_J, seg=8); p.ball(.12, (x * 1.05, 1.0, .25), LEAFM, seg=7, rings=5)
    flag(m, 1.32, 1.3, .05, 1.8, .46, .3); return m.finish()


def castle(name):
    f = name.split("_")[0]; m = Model(name); p = m.part("base")
    if f == "roman":
        p.box((3.86, 3.86, .16), (0, 0, .08), STONE_D, bevel=.02); D.ringblocks(p, 0, 0, 3.84, 3.84, 0, .17, .09, D.GREY_S, .3) if hi() else None
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)):
                masonry(p, (2.6, .5, 1.25), (0, -1.55, .75), STONE, corner=False, course=.21, accent=.12); corbels(p, 2.2, .5, 1.36, STONE, .17, .05); p.box((2.6, .58, .08), (0, -1.55, 1.4), MARBLE, bevel=.012)
                for i in range(6): merlon(p, .22, .13, .2, (-1.05 + i * .42, -1.76, 1.53), STONE)
                for x in (-1.0, 1.0): p.box((.05, .03, .26), (x, -1.80, .95), DARK); p.box((.12, .025, .32), (x, -1.795, .95), D.MARB, bevel=.006)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * 1.5, sy * 1.5; p.cyl(.46, .4, 1.95, (x, y, 1.05), STONE, seg=12); roundstones(p, x, y, .47, .08, .26, 2); roundstones(p, x, y, .42, 1.30, .10, 1); roundstones(p, x, y, .43, 1.90, .10, 1, .08); p.cyl(.49, .49, .10, (x, y, 2.05), MARBLE, seg=14)
                for k in range(8): a = k * 45; merlon_r(p, x, y, .40, a, 2.2)
        masonry(p, (1.55, 1.55, 2.3), (0, .15, 1.25), STONE.tint(1.06), course=.2, accent=.12); corbels_at(p, 1.55, 1.55, 0, .15, 2.36, STONE); p.box((1.72, 1.72, .1), (0, .15, 2.42), MARBLE, bevel=.014); p.box((1.62, 1.62, .04), (0, .15, 1.62), D.MARB, bevel=.01); p.roof(1.5, 1.5, .5, (0, .15, 2.47), ROOF_RED, axis='x', hip=.95, rows=5, over=.08)
        for x in (-.45, 0, .45): window(p, f, x, -.64, 1.95, .16, .3)
        masonry(p, (.96, .3, 1.35), (0, -1.75, .8), STONE_D); door(p, f, 0, -1.9, .16, .6, .75); torch(p, -.42, -1.92, .75); torch(p, .42, -1.92, .75)
        for x in (-.75, .75): banner(p, x, -1.83, .95, .3, .75)
        p.cyl(.16, .16, .05, (0, -1.92, 1.32), BRONZE, seg=14, r=rot(x=90)); top = 2.95
    elif f == "viking":
        p.box((3.86, 3.86, .3), (0, 0, .15), STONE_D, taper=.96); D.ringstones(p, 0, 0, 3.82, 3.82, 0, .29, D.GREY_S) if hi() else None
        for a in range(4):
            with p.at((0, 0, 0), rot(z=a * 90)):
                for i in range(13):
                    x = -1.56 + i * .26
                    if a == 0 and abs(x) < .4: continue
                    h = m.rng.uniform(.98, 1.12); p.cyl(.125, .125, h, (x, -1.72, .28 + h / 2), LOG, seg=7); p.cyl(.125, .01, .2, (x, -1.72, .38 + h), LOG_END, seg=7)
                p.box((3.4, .1, .07), (0, -1.58, 1.0), WOOD_DARK) if a else None
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * 1.52, sy * 1.52; logtower(p, x, y, .66, .25, 1.72); p.box((.8, .8, .05), (x, y, 1.86), D.BEAM_D, bevel=.01); parapet(p, .80, .30, 2.02, x, y); p.roof(.7, .7, .6, (x, y, 2.16), STRAW, hip=.98, rows=4, over=.12, thick=.08); shield(p, x, y - .42 if sy < 0 else y + .42, 2.0, .15)
        hall(p, f, 1.5, 2.1, 1.15, (0, .2, .3), 'y', wins=(0, 3), rh=1.3, over=.2, dw=.45, dh=.65)
        for x in (-.42, .42): p.cyl(.09, .08, 1.75, (x, -1.75, 1.1), WOOD_DARK, seg=8)
        p.box((1.15, .16, .16), (0, -1.75, 1.95), WOOD_DARK); p.box((.7, .08, 1.1), (0, -1.72, .85), WOOD); banner(p, -.52, -.9, 1.1, .24, .6); banner(p, .52, -.9, 1.1, .24, .6); shield(p, 0, -1.87, 1.95, .2); top = 2.9
    else:
        masonry(p, (3.9, 3.9, 1.0), (0, 0, .5), STONE_J, taper=.84, course=.25, accent=.3); z = 1.0
        for i, (w, h) in enumerate(((2.5, .62), (1.95, .52), (1.4, .48))):
            hall(p if i == 0 else m.part('upper'), f, w, w * .88, h, (0, .15, z), 'x', wins=(4 - i, 3 - min(i, 1)), dr=False, over=.32 - i * .04, rh=.4 if i < 2 else .55, base=.04, hip=.8 if i < 2 else .55); z += h + .36
        for s in (-1, 1): p.poly([(0, 0), (.14, .05), (.12, .22), (.24, .36), (.07, .3), (0, .14)], .05, (s * .5, .15, z + .24), GOLD, r=rot(z=0 if s > 0 else 180))
        for sx in (-1, 1): hall(p, f, .62, .62, .42, (sx * 1.25, -1.25, 1.0), 'x', wins=(1, 1), dr=False, over=.16, rh=.34, base=.04)
        for i in range(6): p.box((.8, .2, 1.0 - i * .16), (0, -1.42 - i * .1, .5 - i * .08), STONE_J.tint(1.1))
        for x in (-.55, .55): p.cyl(.06, .06, .85, (x, -1.35, 1.4), RED_LACQ, seg=8); 
        p.box((1.4, .11, .1), (0, -1.35, 1.8), RED_LACQ); p.roof(1.3, .2, .16, (0, -1.35, 1.86), ROOF_SLATE, axis='x', rows=3, over=.08, thick=.04, curve=.4); banner(p, -.75, -1.0, 1.42, .22, .5); banner(p, .75, -1.0, 1.42, .22, .5); top = 1.0
    flag(m, 0 if f == "roman" else 1.6, .15 if f == "roman" else (1.55 if f == "japan" else 1.0), top if f != "viking" else .3, (top if f != "viking" else 2.1) + (.8 if f == "roman" else 1.3 if f == "japan" else .9), .55, .36); return m.finish()


JOBS = {f"{f}_{k}": fn for f in FACTIONS for k, fn in dict(towncenter=towncenter, house=house, mill=mill, lumbercamp=lumbercamp, mine=mine, farm=farm, barracks=barracks, archery=archery,
        stable=stable, siegeworks=siegeworks, smithy=smithy, tower=tower, wall=wall, gate=gate, market=market, temple=temple, castle=castle, farmstead=farmstead, quarry=quarry, bridge=bridge, palisade=palisade, palisadegate=palisadegate).items()}
JOBS.update(roman_bridgefort=bridgefort, viking_watchtower=watchtower, japan_beacon=beacon)
JOBS.update({f"mongol_{k}": fn for k, fn in dict(farm=farm, quarry=quarry, bridge=bridge, palisade=palisade, palisadegate=palisadegate).items()})
JOBS.update({f"aztec_{k}": fn for k, fn in dict(farm=farm, quarry=quarry, bridge=bridge, palisade=palisade, palisadegate=palisadegate).items()})
import steppe
import valley
JOBS.update(steppe.JOBS)
JOBS.update(valley.JOBS)
import workshops
JOBS.update(workshops.JOBS)
