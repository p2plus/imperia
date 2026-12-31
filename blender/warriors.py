"""Einheiten der Azteken: Lendenschurz und Umhang, gesteppte Baumwollpanzer, Jaguar- und Adlertracht, Obsidianschwerter, Federschilde, Speerschleudern.

Wird am Ende von units.py geladen; Körperbau, Teile und Drehpunkte wie dort."""
import math
from kit import Mat, rot, hi, TEAM, TEAM_PLAIN, WOOD, WOOD_DARK, WOOD_LIGHT, GOLD, LEATHER, LINEN, SKIN_A, DARK, PLAIN, CLOTH
import units as U
from units import V, HC, Look, loft, joint, legs, arm, torso, head, cape, dome, disc
import valley as A

SKIN = Mat("SkinT", "#b0713f", SKIN_A.kind); BLACK = U.BLACK_HAIR; COTTON = Mat("Cotton", "#e9e0c8", CLOTH); PELT = Mat("JaguarPelt", "#c08438", CLOTH); SPOT = Mat("JaguarSpot", "#2a1a10", PLAIN); PALE = Mat("JaguarPale", "#f0dfb8", CLOTH)
PLUM = Mat("EaglePlume", "#5b3b22", CLOTH); PLUM_L = Mat("EaglePlumeLight", "#e8e2d2", CLOTH); BEAK = Mat("Beak", "#e6a52c", PLAIN); QUETZAL = A.PLUME; TURQ = A.TURQ; OBS = A.OBS; RED = A.ROT; BONE = U.BONE; O = V(0, 0, 0)


def look(top=None, sleeve=None, leg=None): return Look(SKIN, top or SKIN, leg or SKIN, leg or SKIN, LEATHER, sleeve or SKIN, sleeve or SKIN, hand=SKIN, legstyle="bare", belt=TEAM)


def loincloth(b, mat=TEAM):
    """Maxtlatl: breite Hüftbinde mit langem Zipfel vorn und hinten"""
    loft(b, [(V(0, 0, .335), .094, .07), (V(0, 0, .40), .08, .058)], mat, seg=9); b.box((.075, .014, .15), (0, -.072, .285), mat, r=rot(x=-5)); b.box((.08, .014, .13), (0, .07, .295), mat, r=rot(x=5)); b.box((.077, .016, .018), (0, -.079, .218), COTTON, r=rot(x=-5))
    loft(b, [(V(0, 0, .318), .104, .08), (V(0, 0, .345), .098, .074)], COTTON, seg=9, cap0=False, cap1=False)


def quilt(b, mat=COTTON, hem=.30, bulk=1.0):
    """Ichcahuipilli: Steppweste aus Baumwolle"""
    loft(b, [(V(0, 0, hem), .118 * bulk, .09), (V(0, 0, .37), .098 * bulk, .076), (V(0, 0, .42), .094 * bulk, .072), (V(0, -.003, .49), .114 * bulk, .084), (V(0, -.001, .54), .126 * bulk, .08), (V(0, .002, .578), .09 * bulk, .058)], mat, seg=11, cap0=False)
    if hi():
        for z in (.35, .40, .45, .50): k = .101 + .02 * abs(z - .40) * 6 * (1 if z > .4 else .6); loft(b, [(V(0, 0, z), k * bulk + .006, .083), (V(0, 0, z + .007), k * bulk + .006, .083)], mat.tint(.78), seg=11, cap0=False, cap1=False)
    loft(b, [(V(0, 0, hem - .008), .124 * bulk, .096), (V(0, 0, hem + .022), .118 * bulk, .091)], TEAM, seg=11, cap0=False, cap1=False)


def fan(b, c, r, n=7, a0=-70, a1=70, mats=None, back=0.0, w=.13):
    """Federfächer hinter dem Kopf oder auf dem Rücken"""
    mats = mats or (QUETZAL, TEAM_PLAIN)
    for i in range(n if hi() else max(3, n // 2)):
        k = n if hi() else max(3, n // 2); a = a0 + (a1 - a0) * i / (k - 1); L = r * (1 - .18 * abs(2 * i / (k - 1) - 1)); q = L * w * (1 if hi() else 1.8)
        b.poly([(-q * .4, 0), (q * .4, 0), (q, L * .7), (0, L), (-q, L * .7)], .01, c + V(0, .002 * (i % 2), 0), mats[i % len(mats)], r=rot(x=-back, y=a))


def fshield(p, c, r=.13, face=TEAM_PLAIN, mark=GOLD):
    """Chimalli: runder Federschild mit Fransen"""
    disc(p, c, r, .022, WOOD_DARK, seg=14); disc(p, c + V(0, -.012, 0), r * .95, .01, QUETZAL, seg=14); disc(p, c + V(0, -.017, 0), r * .78, .01, face, seg=14); disc(p, c + V(0, -.023, 0), r * .34, .012, mark, seg=10)
    if hi():
        for i in range(4): a = math.pi / 4 + i * math.pi / 2; disc(p, c + V(math.cos(a) * r * .55, -.023, math.sin(a) * r * .55), r * .13, .01, COTTON, seg=8)
    for i in range(7 if hi() else 3): k = 7 if hi() else 3; u = -1 + 2 * i / (k - 1); q = r * (.12 if hi() else .25); z = -math.sqrt(max(0, 1 - (u * .85) ** 2)) * r; p.poly([(-q, 0), (q, 0), (q * .8, -r * .5), (0, -r * .66), (-q * .8, -r * .5)], .009, c + V(u * r * .85, .001 * (i % 2), z), (TEAM_PLAIN, QUETZAL)[i % 2])


def macana(p, hand, d=(-1, -.35), L=.31, w=.06, both=True):
    """Macuahuitl: Holzblatt, beidseits mit Obsidianklingen besetzt"""
    d = V(0, d[0], d[1]).normalized(); n = V(0, -d.z, d.y); n = n if n.z > 0 else -n; f = n.cross(d).normalized(); n = (n * .62 + f * .78).normalized(); f = n.cross(d).normalized(); h = V(*hand); p.tube([h - d * .06, h + d * .05], .013, LEATHER, seg=6); p.ball(.018, h - d * .065, TURQ, seg=6, rings=4); a, e = h + d * .04, h + d * (.06 + L); x = f * .01
    q = [a - n * w * .35, a + n * w * .35, a + d * .05 + n * w * .55, e + n * w * .6, e + d * .02, e - n * w * .6, a + d * .05 - n * w * .55]; k = len(q); p.mesh([v + x for v in q] + [v - x for v in q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], WOOD_LIGHT)
    m = 5 if hi() else 2
    for s in ((1, -1) if both else (1,)):
        for i in range(m):
            t0, t1 = .06 + L * .12 + L * .85 * i / m, .06 + L * .12 + L * .85 * (i + .88) / m; u, v, o_ = h + d * t0 + n * s * w * .5, h + d * t1 + n * s * w * .5, h + d * ((t0 + t1) / 2) + n * s * (w * .5 + .036); y = f * .008; p.mesh([u + y, v + y, o_, u - y, v - y], [(0, 1, 2), (4, 3, 2), (1, 4, 2), (3, 0, 2)], OBS)


def javelin(p, a, d, L=.55, tip=OBS):
    d = d.normalized(); p.tube([a, a + d * L], .0085, WOOD_LIGHT, seg=5); p.tube([a + d * L, a + d * (L + .025), a + d * (L + .085)], [.01, .019, .001], tip, seg=4, smooth=False); p.tube([a - d * .01, a + d * .06], [.018, .006], TEAM_PLAIN, seg=4, smooth=False)


def sandals(m):
    for side, s in (("leg_l", 1), ("leg_r", -1)): p = m.part(side); x = .065 * s; p.cyl(.036, .04, .035, (x, .01, .135), COTTON, seg=7, caps=False); p.cyl(.030, .032, .016, (x, .008, .085), LEATHER, seg=6, caps=False)


def armband(p, h, mat=GOLD): p.cyl(.034, .034, .026, h + V(0, .02, .055), mat, seg=8)


def foot(m, L, bulk=1.0):
    b = m.part("body", pivot=(0, 0, .36)); legs(m, L, bulk=bulk); torso(b, L, skirt=False, belt=False, bulk=bulk); sandals(m); return b


def spots(p, secs, n, r=.017, a0=0, a1=360, seed=0.0):
    """Rosetten, die auf der Haut eines Körpers aus Querschnitten (Mitte, rx, ry) liegen"""
    n = n if hi() else n // 3; z0, z1 = secs[0][0].z, secs[-1][0].z
    for i in range(n):
        z = z0 + (z1 - z0) * ((i + .5) / n); a = math.radians(a0 + (a1 - a0) * ((i * .618 + seed) % 1)); k = next(j for j in range(len(secs) - 1) if min(secs[j][0].z, secs[j + 1][0].z) - 1e-6 <= z <= max(secs[j][0].z, secs[j + 1][0].z) + 1e-6); (c0, u0, v0), (c1, u1, v1) = secs[k], secs[k + 1]; t = (z - c0.z) / ((c1.z - c0.z) or 1)
        c = c0.lerp(c1, t); q = c + V(math.cos(a) * (u0 + (u1 - u0) * t) * .97, math.sin(a) * (v0 + (v1 - v0) * t) * .97, 0); w = r * (.8 + .4 * (i * 3 % 5) / 5); p.ball(w, q, SPOT, seg=7, rings=4, squash=(1, .35, .85), r=rot(z=math.degrees(a) - 90))


def villager_body(b, L):
    head(b, L, hair=BLACK, hairstyle="long"); loft(b, [(HC + V(0, .008, .030), .087, .091), (HC + V(0, .008, .052), .084, .088)], TEAM_PLAIN, seg=9, cap0=False, cap1=False); loincloth(b)
    b.tube([V(.085, -.05, .575), V(.02, -.09, .50), V(-.075, -.066, .42)], [.02, .024, .018], COTTON, seg=5); cape(b, O, COTTON, z0=.27, z1=.578, w=.105, y=.085); b.ball(.026, V(.085, -.052, .575), COTTON, seg=7, rings=5)


def spearman(name):
    m = U.Model(name); L = look(); b = foot(m, L); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK, hairstyle="long"); loincloth(b); quilt(b)
    c = HC; loft(b, [(c + V(0, .008, .028), .09, .094), (c + V(0, .008, .062), .086, .09)], RED, seg=9, cap0=False, cap1=False); fan(b, c + V(0, .05, .05), .16, 5, -38, 38, (TEAM_PLAIN, COTTON), back=12)
    fshield(al, hl + V(.042, -.056, .055), .13); x, y = hr.x - .012, hr.y - .012; ar.tube([(x, y, .03), (x, y, .96)], .0125, WOOD_LIGHT, seg=6); ar.box((.05, .014, .19), (x, y, 1.0), WOOD, bevel=.005)      # Tepoztopilli: breites Blatt mit Klingenrand
    for i in range(4 if hi() else 2):
        for s in (1, -1): ar.poly([(0, -.024), (s * .028, 0), (0, .024)], .01, (x + s * .024, y, .93 + i * (.05 if hi() else .1)), OBS)
    ar.poly([(-.03, 0), (.03, 0), (0, .07)], .012, (x, y, 1.09), OBS); ar.cyl(.034, .014, .06, (x, y, .87), TEAM_PLAIN, seg=7); armband(ar, hr); return m.finish()


def jaguar(name):
    """Jaguarkrieger: Fell als Ganzkörperanzug, Gesicht im offenen Rachen"""
    m = U.Model(name); L = look(PELT, PELT, PELT); L.hand = SKIN; b = foot(m, L, 1.06); al, hl = arm(m, "arm_l", L, sx=.142, bulk=1.12); ar, hr = arm(m, "arm_r", L, sx=.142, bulk=1.12); head(b, L, hair=BLACK, hairstyle="none"); c = HC
    fur = [(V(0, 0, .325), .106, .08), (V(0, 0, .39), .086, .064), (V(0, 0, .42), .083, .062), (V(0, -.003, .49), .108, .078), (V(0, 0, .54), .126, .076), (V(0, .002, .582), .088, .056)]; loft(b, fur, PELT, seg=10); loft(b, [(V(0, -.05, .40), .042, .03), (V(0, -.056, .5), .055, .034), (V(0, -.045, .56), .045, .03)], PALE, seg=8); loincloth(b); spots(b, fur[2:], 22, .019, -48, 228)
    # Raubkatzenkopf als Kapuze: Oberkiefer nach oben gezogen, darunter das Gesicht, Unterkiefer am Kinn
    hood = [(c + V(0, .05, -.10), .078, .05), (c + V(0, .045, -.05), .098, .078), (c + V(0, .038, .02), .104, .092), (c + V(0, .022, .075), .098, .098), (c + V(0, .008, .118), .074, .078), (c + V(0, .004, .14), .034, .036)]; loft(b, hood, PELT, seg=12); spots(b, hood[1:5], 16, .017, 10, 170)
    loft(b, [(c + V(0, -.03, .098), .070, .042), (c + V(0, -.085, .118), .056, .034), (c + V(0, -.13, .132), .042, .027), (c + V(0, -.15, .134), .026, .018)], PELT, seg=9); loft(b, [(c + V(0, -.05, .082), .060, .012), (c + V(0, -.13, .108), .036, .009)], RED, seg=8); b.ball(.02, c + V(0, -.152, .142), SPOT, seg=7, rings=5, squash=(1.3, .7, .8))
    for s in (1, -1):
        b.tube([c + V(.030 * s, -.132, .112), c + V(.031 * s, -.138, .058)], [.012, .001], BONE, seg=6); b.tube([c + V(.050 * s, -.088, .092), c + V(.052 * s, -.090, .058)], [.009, .001], BONE, seg=5)
        b.tube([c + V(.066 * s, .035, .12), c + V(.084 * s, .034, .165)], [.034, .012], PELT, seg=6); b.tube([c + V(.066 * s, .022, .125), c + V(.082 * s, .022, .155)], [.02, .006], PALE, seg=5); b.ball(.014, c + V(.041 * s, -.066, .146), BEAK, seg=7, rings=5); b.ball(.008, c + V(.043 * s, -.079, .149), DARK, seg=5, rings=3)
        b.tube([c + V(.088 * s, .0, -.055), c + V(.062 * s, -.055, -.085), c + V(0, -.08, -.095)], [.024, .021, .02], PELT, seg=6); b.tube([c + V(.026 * s, -.078, -.085), c + V(.026 * s, -.084, -.052)], [.009, .001], BONE, seg=5)
    b.tube([V(0, .07, .37), V(.02, .15, .30), V(.03, .19, .20), V(.05, .22, .19)], [.024, .021, .019, .012], PELT, seg=7); [b.tube([V(.02 * q, .07 + .11 * q, .37 - .13 * q), V(.02 * q + .003, .07 + .11 * q + .012, .37 - .13 * q - .014)], .026, SPOT, seg=7) for q in (.35, .75, 1.15)]      # Schweif
    for p, s in ((al, 1), (ar, -1)): spots(p, [(V(.142 * s, 0, .555), .046, .046), (V(.168 * s, .006, .435), .034, .034), (V(.172 * s, -.03, .345), .027, .027)], 11, .014)
    for side, s in (("leg_l", 1), ("leg_r", -1)): spots(m.part(side), [(V(.058 * s, 0, .33), .05, .05), (V(.063 * s, -.012, .2), .034, .034), (V(.064 * s, .012, .14), .039, .039), (V(.065 * s, .006, .08), .027, .027)], 10, .014)
    fshield(al, hl + V(.048, -.056, .055), .135, face=TEAM_PLAIN); macana(ar, hr); return m.finish()


def eagle(name):
    """Adlerkrieger: Schnabelhelm, Federkleid, Schwingen an den Armen"""
    m = U.Model(name); L = look(PLUM, PLUM, COTTON); b = foot(m, L); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK, hairstyle="none"); c = HC
    for i in range(5):       # Lagen aus Deckfedern
        z = .555 - .05 * i; w = (.126, .116, .104, .1, .112)[i]; dp = (.08, .082, .074, .072, .084)[i]; loft(b, [(V(0, 0, z - .052), w + .012, dp + .012), (V(0, 0, z), w, dp)], (PLUM if i % 2 else PLUM.tint(1.35)), seg=12, cap0=False, cap1=i == 0, smooth=False)
    loincloth(b); b.ball(.108, c + V(0, .028, .032), PLUM_L, seg=11, rings=8, squash=(1, 1.03, 1)); b.tube([c + V(0, -.065, .075), c + V(0, -.13, .072), c + V(0, -.175, .04), c + V(0, -.182, .008)], [.045, .036, .021, .003], BEAK, seg=8); b.tube([c + V(0, -.07, -.075), c + V(0, -.12, -.07)], [.03, .006], BEAK.tint(.85), seg=7)
    for s in (1, -1): b.ball(.017, c + V(.057 * s, -.07, .075), BEAK, seg=6, rings=5); b.ball(.009, c + V(.061 * s, -.084, .076), DARK, seg=5, rings=3); b.tube([c + V(.03 * s, -.10, .105), c + V(.075 * s, -.05, .104)], [.012, .016], PLUM, seg=5); b.tube([c + V(.08 * s, .0, -.055), c + V(.05 * s, -.06, -.08)], [.022, .016], PLUM_L, seg=6)
    fan(b, c + V(0, .075, .06), .19, 7, -62, 62, (PLUM, PLUM_L, TEAM_PLAIN), back=22)
    for i in range(5 if hi() else 3): k = 5 if hi() else 3; b.poly([(-.022, 0), (.022, 0), (.028, -.17), (0, -.21), (-.028, -.17)], .009, V(-.07 + .14 * i / (k - 1), .082 + .004 * (i % 2), .37), (PLUM, PLUM_L)[i % 2], r=rot(x=16, y=(i - (k - 1) / 2) * -7))      # Stoß
    for p, h, s in ((al, hl, 1), (ar, hr, -1)):
        for i in range(6 if hi() else 3): k = 6 if hi() else 3; t = i / (k - 1); q = V(.135 * s + .026 * s * min(1, t * 2), .02, .54 - .19 * t); p.poly([(-.02, 0), (.02, 0), (.024, -.1), (0, -.14 - .03 * t), (-.024, -.1)], .008, q + V(0, .02, 0), (PLUM, PLUM.tint(1.4), PLUM_L)[i % 3], r=rot(x=26, z=90 if s > 0 else -90))
    fshield(al, hl + V(.042, -.056, .055), .12, face=TEAM_PLAIN, mark=BEAK); macana(ar, hr, d=(-1, -.1), L=.27); return m.finish()


def atlatl(name):
    """Speerschleuderer: Wurfbrett mit eingelegtem Speer, Ersatzspeere in der Linken"""
    m = U.Model(name); L = look(); b = foot(m, L); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK, hairstyle="topknot"); loincloth(b); quilt(b, TEAM, hem=.33); c = HC
    loft(b, [(c + V(0, .008, .03), .088, .092), (c + V(0, .008, .054), .085, .089)], TURQ, seg=9, cap0=False, cap1=False); fan(b, c + V(.05, .06, .05), .17, 3, 5, 45, (COTTON, RED), back=14); b.box((.115, .008, .02), c + V(0, -.082, -.018), RED)
    d = V(0, -1, .12).normalized(); ar.box((.026, .30, .016), hr - d * .10 + V(0, 0, .018), WOOD_DARK, r=rot(x=-7), bevel=.004); ar.tube([hr - d * .25 + V(0, 0, .02), hr - d * .25 + V(0, 0, .052)], [.01, .006], BONE, seg=5); ar.tube([hr - d * .02 + V(-.02, 0, .02), hr - d * .02 + V(.02, 0, .02)], .009, BONE, seg=5); javelin(ar, hr - d * .235 + V(0, 0, .045), d, .62)
    for i in range(3): javelin(al, hl + V(-.012 + .014 * i, .02 * i - .02, -.24), V(.03 * (i - 1), -.06 + .05 * i, 1), .56)
    b.tube([V(-.06, .10, .36), V(.07, .115, .58)], [.032, .036], LEATHER, seg=7)
    for i in range(3): javelin(b, V(.07 + .012 * i, .115 + .012 * (i % 2), .58), V(-.5, -.05, -.95) * -1, .16, COTTON)
    armband(al, hl); armband(ar, hr); return m.finish()


def runner(name):
    """Läufer im Adlerschmuck: kaum Kleidung, Fächer und Wanderstab"""
    m = U.Model(name); L = look(); b = foot(m, L, .95); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK, hairstyle="topknot"); loincloth(b); c = HC; b.tube([V(.085, -.05, .57), V(.0, -.085, .5), V(-.08, -.06, .42)], .013, LEATHER, seg=5); cape(b, O, TEAM, z0=.36, z1=.575, w=.09, y=.08)
    loft(b, [(c + V(0, .008, .03), .088, .092), (c + V(0, .008, .052), .085, .089)], RED, seg=9, cap0=False, cap1=False); fan(b, c + V(0, .06, .05), .15, 5, -40, 40, (PLUM_L, PLUM), back=20); b.ball(.05, V(-.1, .04, .42), LEATHER, seg=8, rings=5, squash=(.6, 1, 1))
    x, y = hr.x, hr.y; ar.tube([(x, y, .05), (x, y, .98)], .012, WOOD_LIGHT, seg=6); fan(ar, V(x, y, .96), .16, 5, -60, 60, (QUETZAL, TEAM_PLAIN)); ar.ball(.022, V(x, y, .96), GOLD, seg=7, rings=5)
    al.tube([hl + V(0, .02, .0), hl + V(0, -.03, .02), hl + V(.0, -.09, .05)], [.012, .02, .036], Mat("Conch", "#efc9a8", PLAIN), seg=8); armband(al, hl, TURQ); return m.finish()


def ram(name): return U.ram_unit(name)


def h_citlalmina(m):
    """Bannerträgerin: hoher Quetzalfächer auf dem Rücken, Umhang"""
    b = m.part("body"); c = HC; cape(b, O, TEAM, z0=.14, z1=.578, w=.14, y=.10); b.tube([V(0, .115, .34), V(0, .13, 1.1)], .012, WOOD_DARK, seg=6); fan(b, V(0, .125, .86), .46, 11, -80, 80, (QUETZAL, QUETZAL.tint(1.3), TEAM_PLAIN), w=.1); disc(b, V(0, .115, .88), .085, .02, GOLD, seg=14); disc(b, V(0, .105, .88), .045, .02, TURQ, seg=12)
    b.box((.20, .010, .24), V(0, .118, .70), TEAM); U.crown(b, O, r=.1, z=.05); loft(b, [(V(0, -.002, .545), .135, .088), (V(0, 0, .575), .1, .066)], GOLD, seg=12, cap0=False)


def h_tlacael(m):
    b = m.part("body"); c = HC; night = Mat("BlackPelt", "#2b2622", CLOTH); cape(b, O, night, z0=.12, z1=.582, w=.16, y=.115); loft(b, [(V(0, -.002, .54), .142, .096), (V(0, 0, .572), .11, .076)], GOLD, seg=12, cap0=False)
    for i in range(7): a = math.radians(-60 + 20 * i); disc(b, V(math.sin(a) * .118, -math.cos(a) * .09, .535), .016, .012, TURQ, seg=8)
    fan(b, c + V(0, .085, .07), .32, 9, -65, 65, (QUETZAL, RED, TEAM_PLAIN), back=20); macana(m.part("arm_l"), V(.17, -.045, .33), d=(-1, -.25), L=.3)


def h_mazatl(m):
    b = m.part("body"); c = HC; cape(b, O, TEAM, z0=.18, z1=.575, w=.13, y=.10); fan(b, c + V(0, .075, .06), .30, 9, -75, 75, (QUETZAL, COTTON, TEAM_PLAIN), back=18); U.crown(b, O, r=.1, z=.045)
    for s in (1, -1): b.tube([c + V(.06 * s, .0, .09), c + V(.11 * s, .01, .17), c + V(.10 * s, .0, .26)], [.013, .011, .003], BONE, seg=5); b.tube([c + V(.105 * s, .01, .165), c + V(.165 * s, .0, .2)], [.009, .002], BONE, seg=5)      # Hirschgeweih
    loft(b, [(V(0, -.002, .545), .132, .086), (V(0, 0, .575), .1, .064)], GOLD, seg=12, cap0=False)


def priestess(name):
    """Tempelpriesterin: langes Gewand, Türkisschmuck, Räuchergefäß, Federstab"""
    m = U.Model(name); L = Look(SKIN, COTTON, COTTON, SKIN, LEATHER, COTTON, SKIN, hand=SKIN, legstyle="plain", belt=TEAM); b = m.part("body", pivot=(0, 0, .36)); legs(m, L); torso(b, L, hem=.16, flare=1.12); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK, hairstyle="long"); c = HC
    loft(b, [(V(0, 0, .15), .132, .1), (V(0, 0, .19), .127, .096)], TEAM, seg=11, cap0=False, cap1=False); loft(b, [(V(0, 0, .22), .122, .092), (V(0, 0, .235), .12, .09)], RED, seg=11, cap0=False, cap1=False); b.poly([(-.13, .06), (.13, .06), (0, -.14)], .02, V(0, -.075, .50), TEAM, r=rot(x=4)); loft(b, [(V(0, -.002, .54), .13, .084), (V(0, 0, .575), .092, .06)], TURQ, seg=12, cap0=False)
    loft(b, [(c + V(0, .008, .035), .09, .094), (c + V(0, .008, .075), .092, .096)], GOLD, seg=11, cap0=False, cap1=False); fan(b, c + V(0, .055, .07), .30, 11, -85, 85, (QUETZAL, A.PETAL, TEAM_PLAIN), back=12, w=.11); cape(b, O, COTTON, z0=.10, z1=.575, w=.13, y=.10)
    x, y = hr.x, hr.y; ar.tube([(x, y, .04), (x, y, 1.0)], .013, WOOD_DARK, seg=6); disc(ar, V(x, y, 1.04), .065, .02, GOLD, seg=14); disc(ar, V(x, y - .008, 1.04), .035, .02, TURQ, seg=10); fan(ar, V(x, y, 1.08), .16, 5, -60, 60)
    q = hl + V(.01, -.05, .03); al.cyl(.028, .055, .06, q, A.CLAYP, seg=9); al.cyl(.045, .008, .11, q + V(0, 0, .075), A.FIRE, seg=6); return m.finish()


JOBS = {"aztec_villager": U.villager, "aztec_militia": U.villager, "aztec_spearman": spearman, "aztec_jaguar": jaguar, "aztec_eagle": eagle, "aztec_atlatl": atlatl, "aztec_eaglescout": runner, "aztec_ram": ram,
        "aztec_hero_1": U.dressed(spearman, h_citlalmina), "aztec_hero_2": U.dressed(jaguar, h_tlacael), "aztec_hero_3": priestess, "aztec_hero_4": U.dressed(atlatl, h_mazatl)}
