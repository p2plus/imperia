"""Dächer der nahen Modellfassung: Hohl- und Flachziegel (Römer), Kawara mit gemauertem First (Japaner),
geschichtetes Stroh oder Grassoden mit Firstreitern (Wikinger). Form und Maße wie Part.roof_far."""
import math
from mathutils import Vector
from kit import Mat, rot, CLAY, GRAIN, PLAIN, THATCH, TILES, PLASTER, METAL, WOOD, WOOD_DARK, TURF, LEAFM

RAFTER = Mat("Rafter", "#5e4126", GRAIN)
RAFTER_J = Mat("RafterJ", "#4a3524", GRAIN)
LIME = Mat("Lime", "#d9d3c4", PLASTER)
GILT = Mat("Gilt", "#d9a93a", METAL)
STRAW_D = Mat("StrawDark", "#75603a", THATCH)


def V(*a): return Vector(a)


def build(p, w, d, h, pos, mat, over, thick, curve, axis, hip, rows, ridge):
    L, W = (w, d) if axis == 'x' else (d, w); wallL, wallW = L, W; L += 2 * over; W += 2 * over; n = max(2, rows); rng = p.model.rng

    def prof(t):
        z = h * (t - curve * math.sin(math.pi * t) * .55 * (1 - .15 * t)); return W / 2 * (1 - t), z, L / 2 - hip * (W / 2) * t

    def lift(u, t): return curve * h * .55 * min(1, abs(u)) ** 3 * (1 - t) ** 2

    def side(s, x, t):                 # Punkt auf der Längsseite
        y, z, l = prof(t); return V(x, -y * s, z + lift(x / max(l, 1e-6), t))

    def end(e, y, t):                  # Punkt auf der Walmseite
        yy, z, l = prof(t); return V(e * l, y, z + curve * h * .55 * (1 - t) ** 2 * (.35 + .65 * min(1, abs(y) / max(yy, 1e-6)) ** 2 if yy > 1e-6 else 1))
    with p.at(pos, rot(z=0 if axis == 'x' else 90)):
        (straw if mat.kind == THATCH else tiles)(p, rng, dict(L=L, W=W, wL=wallL, wW=wallW, h=h, n=n, prof=prof, side=side, end=end, hip=hip, curve=curve, thick=thick, over=over, mat=mat, ridge=ridge))
    return p


def cover(p, a, b, across, r0, r1, mat, f, cap=True):
    """Hohlziegel von a (Traufseite) nach b: halbrunder Buckel, unten breiter und offen sichtbar"""
    dn = (b - a).normalized(); up = across.cross(dn).normalized()
    if up.z < 0: up = -up
    A, B = [], []
    for u, v in ((-1, 0), (-.62, .8), (.62, .8), (1, 0)): A.append(a + across * (u * r0) + up * (v * r0 * .95)); B.append(b + across * (u * r1) + up * (v * r1 * .95))
    for i, o in enumerate((-1, 0, 1)): p.raw([(A[i], A[i + 1], B[i + 1], B[i])], mat, f, True, up * .6 + across * o)
    if cap: p.raw([tuple(A)], mat, f * .62, False, -dn)


def ridgecaps(p, a, b, r, mat, step=.115, box=None):
    """Firstziegel entlang einer Linie"""
    L = (b - a).length
    if L < .05: return
    dn = (b - a) / L; ac = dn.cross(V(0, 0, 1)).normalized(); k = max(1, round(L / step)); rng = p.model.rng
    for i in range(k): cover(p, a + dn * (L * i / k - .008), a + dn * (L * (i + 1) / k + .012), ac, r * 1.08, r * .92, mat, rng.uniform(.86, 1.1), i == 0)


def tiles(p, rng, D):
    mat, n, prof, side, end, hip, h, L, W, thick = (D[k] for k in ("mat", "n", "prof", "side", "end", "hip", "h", "L", "W", "thick"))
    jp = D["curve"] > 0; base = mat.as_(CLAY); low = base.tint(.72); pitch = .094 if jp else .108; r = pitch * (.25 if jp else .30); n = max(n, round(math.hypot(W / 2, h) / .145)); raf = RAFTER_J if jp else RAFTER
    cols = 8 if jp else 4; st = .020
    for s in (1, -1):                  # Rinnziegel als gestufte Unterlage, darauf die Deckziegel
        dirup = V(0, h * s, W / 2).normalized() * 1; nrm = V(0, -h * s, W / 2).normalized()
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; l0, l1 = prof(t0)[2], prof(t1)[2]; f = rng.uniform(.92, 1.06); up = []
            for c in range(cols + 1):
                u = -1 + 2 * c / cols; up.append((side(s, u * l0, t0) + nrm * st, side(s, u * l1, t1) + nrm * .003, side(s, u * l0, t0) - nrm * (thick * .5 if i == 0 else 0)))
            p.raw([(up[c][0], up[c + 1][0], up[c + 1][1], up[c][1]) for c in range(cols)], low, f, False, nrm); p.raw([(up[c][0], up[c + 1][0], up[c + 1][2], up[c][2]) for c in range(cols)], low, f * .8, False, V(0, -s, 0))
            k = max(1, int(l0 / pitch)); 
            for c in range(-k, k + 1):
                x = c * pitch
                if abs(x) > l0 - r * .6: continue
                tt = t1 + .25 / n if i < n - 1 else 1
                if abs(x) > prof(min(1, t1))[2] - r * .4:          # am Grat enden
                    if hip <= 0: continue
                    tt = min(tt, (L / 2 - abs(x)) / max(1e-6, hip * W / 2)); 
                    if tt < t0 + .15 / n: continue
                cover(p, side(s, x, t0) + nrm * (st + .004) - V(0, h * s, 0).normalized() * 0, side(s, x, min(tt, 1)) + nrm * .006, V(1, 0, 0), r * 1.06, r * .88, base, rng.uniform(.84, 1.13), True)
        for i in range(4):             # Unterseite folgt dem Schwung
            a, b = i / 4, (i + 1) / 4; und = [(side(s, u * prof(a)[2], a) - nrm * thick * .5, side(s, u * prof(b)[2], b) - nrm * thick * .5) for u in (-1, -.5, 0, .5, 1)]
            p.raw([(und[c][0], und[c + 1][0], und[c + 1][1], und[c][1]) for c in range(4)], raf.tint(.8), 1, False, -nrm)
        # Sparrenköpfe unter der Traufe
        k = max(2, round(D["wL"] / .15)); tw = min(.6, (D["over"] + .03) / (W / 2))
        for c in range(k + 1):
            x = -D["wL"] / 2 + D["wL"] * c / k; a = side(s, x, .012) - nrm * (thick * .5 + .018); b = side(s, x, tw) - nrm * (thick * .5 + .018); p.tube([a, b], .017, raf, seg=4, smooth=False)
        if jp:                         # runde Abschlussscheiben an der Traufe
            for c in range(-int(prof(0)[2] / pitch), int(prof(0)[2] / pitch) + 1):
                q = side(s, c * pitch, 0) + nrm * (st + r * .55) + V(0, -s * .004, 0); m = [q + V(math.cos(a) * r * 1.12, 0, math.sin(a) * r * 1.12) for a in (i * math.pi / 3 for i in range(6))]; p.raw([m], base, 1.25, False, V(0, -s, 0))
    if hip > 0:
        for e in (1, -1):
            nr = V(e * h, 0, hip * W / 2).normalized()
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n; y0, y1 = prof(t0)[0], prof(t1)[0]; f = rng.uniform(.92, 1.06); q = [(end(e, u * y0, t0) + nr * st, end(e, u * y1, t1) + nr * .003, end(e, u * y0, t0) - nr * (thick * .5 if i == 0 else 0)) for u in (-1, -.5, 0, .5, 1)]
                p.raw([(q[c][0], q[c + 1][0], q[c + 1][1], q[c][1]) for c in range(4)], low, f, False, nr); p.raw([(q[c][0], q[c + 1][0], q[c + 1][2], q[c][2]) for c in range(4)], low, f * .8, False, V(e, 0, 0))
                for c in range(-int(y0 / pitch), int(y0 / pitch) + 1):
                    y = c * pitch; tt = min(t1 + .25 / n, 1 - abs(y) / (W / 2), 1)
                    if abs(y) > y0 - r * .6 or tt < t0 + .15 / n: continue
                    cover(p, end(e, y, t0) + nr * (st + .004), end(e, y, tt) + nr * .006, V(0, 1, 0), r * 1.06, r * .88, base, rng.uniform(.84, 1.13))
            if D["hip"] < .93:         # offenes Giebeldreieck über dem Walm ist geschlossen durch die Walmfläche bis zum First
                pass
            for s in (1, -1):          # Gratziegel
                pts = [side(s, e * prof(t)[2], t) + V(0, 0, .03) for t in (0, .2, .45, .7, 1)]
                for a, b in zip(pts, pts[1:]): ridgecaps(p, a, b, r * 1.35, base.tint(.86))
                if jp: q = pts[0]; p.box((.05, .05, .055), q + V(-e * .02, s * .02, .035), base.tint(.7), bevel=.012); 
    else:
        for e in (1, -1):
            for s in (1, -1):          # Ortgang: Ziegelreihe und Windbrett
                pts = [side(s, e * (L / 2 - .012), t) + V(0, 0, .022) for t in ((0, .25, .5, .75, 1) if jp else (0, .5, 1))]
                for a, b in zip(pts, pts[1:]): ridgecaps(p, a, b, r * 1.25, base.tint(.92)); lo = [a + V(e * .012, 0, -.03), b + V(e * .012, 0, -.03), b + V(e * .012, 0, -.10), a + V(e * .012, 0, -.10)]; p.raw([lo], raf, 1, False, V(e, 0, 0)); p.raw([[q - V(e * .03, 0, 0) for q in lo]], raf, .8, False, V(-e, 0, 0)); p.raw([(lo[3], lo[2], lo[2] - V(e * .03, 0, 0), lo[3] - V(e * .03, 0, 0))], raf, .7, False, V(0, 0, -1))
    # First
    l = prof(1)[2]; z = prof(1)[1]
    if l > .03:
        if jp:
            p.box((2 * l + .06, .066, .05), (0, 0, z + .030), LIME, bevel=.006); p.box((2 * l + .09, .082, .022), (0, 0, z + .064), base.tint(.8)); ridgecaps(p, V(-l - .06, 0, z + .073), V(l + .06, 0, z + .073), .036, base.tint(.82))
            for e in (1, -1): p.poly([(-.055, -.05), (.055, -.05), (.066, .03), (.03, .085), (0, .115), (-.03, .085), (-.066, .03)], .03, (e * (l + .062), 0, z + .06), base.tint(.66), r=rot(z=90), bevel=.006); p.cyl(.022, .022, .012, (e * (l + .082), 0, z + .075), GILT, seg=8, r=rot(y=90))
        else:
            p.box((2 * l + .02, .07, .03), (0, 0, z + .018), LIME); ridgecaps(p, V(-l - .02, 0, z + .03), V(l + .02, 0, z + .03), .046, base.tint(.9), .125)
            for e in (1, -1):
                if hip <= 0: p.poly([(-.05, 0), (.05, 0), (.062, .05), (.028, .075), (0, .12), (-.028, .075), (-.062, .05)], .028, (e * (l + .012), 0, z + .012), base.tint(1.06), r=rot(z=90))   # Palmette
    else: p.ball(.045, (0, 0, z + .04), base.tint(.9), seg=8, rings=5); p.cyl(.012, .004, .09, (0, 0, z + .1), GILT if jp else base, seg=6)


def straw(p, rng, D):
    mat, n, prof, side, end, hip, h, L, W, thick = (D[k] for k in ("mat", "n", "prof", "side", "end", "hip", "h", "L", "W", "thick")); turf = mat.name == "Turf"; n = max(n, round(math.hypot(W / 2, h) / .19)); step = .034 if not turf else .016; T = thick * .75

    def layer(pt, half, nrm, down, cells):
        for i in range(n):
            t0, t1 = max(0, i / n - .012), (i + 1) / n; k = max(3, round(2 * half(t0) / cells)); g = []
            for c in range(k + 1):
                u = -1 + 2 * c / k; j = rng.uniform(-.30, .30) / n * (.55 if turf else .8) if 0 < c < k else 0; ta = max(0 if i else -.035, t0 + j); a = pt(u * half(max(0, ta)), max(0, ta)) + (down * (.02 + .02 * rng.random()) if i == 0 else V(0, 0, 0)); mid = (t0 + t1) / 2
                g.append((a + nrm * (step + rng.uniform(0, .014)), pt(u * half(mid), mid) + nrm * (step * .7 + rng.uniform(-.004, .010)), pt(u * half(t1), t1) + nrm * .004, a - nrm * (T if i == 0 else .012)))
            for c in range(k):
                a, b = g[c], g[c + 1]; f = rng.uniform(.82, 1.14)
                p.raw([(a[0], b[0], b[1], a[1]), (a[1], b[1], b[2], a[2])], mat, f, False, nrm); p.raw([(a[0], b[0], b[3], a[3])], mat if turf else STRAW_D, f * (.75 if turf else 1.05), False, down)
                if i == 0 or rng.random() < .35:           # abstehende Halme
                    q = (a[0] + b[0]) / 2; q2 = q + down * rng.uniform(.03, .06) - nrm * .01; side_ = (b[0] - a[0]) * .16; p.raw([(q - side_, q + side_, q2)], mat, f * 1.12, False, nrm)
        a, b = pt(-half(0), 0) - nrm * T, pt(half(0), 0) - nrm * T; p.raw([(a, b, pt(half(1), 1) - nrm * T, pt(-half(1), 1) - nrm * T)], STRAW_D, .8, False, -nrm)
    for s in (1, -1): layer(lambda x, t, s=s: side(s, x, t), lambda t: prof(t)[2], V(0, -h * s, W / 2).normalized(), V(0, -W / 2 * s, -h).normalized(), .085)
    if hip > 0:
        for e in (1, -1): layer(lambda y, t, e=e: end(e, y, t), lambda t: prof(t)[0], V(e * h, 0, hip * W / 2).normalized(), V(e * hip * W / 2, 0, -h).normalized(), .085)
    else:
        for e in (1, -1):              # Windbretter mit Schnitzkante
            for s in (1, -1):
                a, b = side(s, e * (L / 2 + .012), 0), side(s, e * (L / 2 + .012), 1); d = (b - a).normalized(); nr = V(0, -h * s, W / 2).normalized(); a -= d * .05; o = V(e * .034, 0, 0)
                q = [a + nr * .05, b + nr * .05, b - nr * .075, a - nr * .075]; p.raw([q], RAFTER, 1, False, V(e, 0, 0)); p.raw([[x + o for x in q]], RAFTER, 1.1, False, V(e, 0, 0)); p.raw([(q[0], q[1], q[1] + o, q[0] + o)], RAFTER, 1.15, False, nr); p.raw([(q[3], q[2], q[2] + o, q[3] + o)], RAFTER, .7, False, -nr); p.raw([(q[0], q[3], q[3] + o, q[0] + o)], RAFTER, .9, False, -d)
                k = max(2, round((b - a).length / .13))
                for i in range(k): c = a + (b - a) * ((i + .5) / k) + o * 1.06 - nr * .012; m = [c + d * (.032 * math.cos(v)) + nr * (.032 * math.sin(v)) for v in (j * math.pi / 2 for j in range(4))]; p.raw([m], WOOD_DARK.as_(GRAIN), .7, False, V(e, 0, 0))
    l = prof(1)[2]; z = prof(1)[1]
    if l > .05:                        # Firstwulst mit gekreuzten Reitern
        with p.at((0, 0, z + .01), rot(y=90)): p.cyl(.062, .062, 2 * l + .02, (0, 0, 0), mat if not turf else mat.tint(.9), seg=8)
        k = max(2, round(2 * l / .30))
        for i in range(k):
            x = -l + 2 * l * (i + .5) / k
            for s in (1, -1): p.tube([side(s, x, .87) + V(0, -.02 * s, .055), V(x + .012 * s, .05 * s, z + .15)], .015, RAFTER, seg=5)
        for s in (1, -1): p.tube([side(s, -l, .87) + V(0, -.02 * s, .075), side(s, l, .87) + V(0, -.02 * s, .075)], .011, RAFTER, seg=5)
    if turf:
        for _ in range(int(L * W * 22)):
            s = rng.choice((1, -1)); t = rng.random() * .9; x = rng.uniform(-.95, .95) * prof(t)[2]; q = side(s, x, t) + V(0, 0, .02); a = rng.random() * 6.28; o = V(math.cos(a), math.sin(a), 0) * .014; p.raw([(q - o, q + o, q + V(rng.uniform(-.02, .02), rng.uniform(-.02, .02), rng.uniform(.05, .10)))], mat, rng.uniform(1.0, 1.5), False, V(0, -s, .4))
