"""Einheiten der Mongolen: Deel (Wickelmantel) in Teamfarbe, Pelzmützen, Lamellenpanzer, stämmige Steppenpferde, Reflexbögen.

Wird am Ende von units.py geladen; Körperbau, Teile und Drehpunkte wie dort."""
import math
from kit import Mat, rot, hi, TEAM, TEAM_PLAIN, WOOD, WOOD_DARK, WOOD_LIGHT, STEEL, IRON, BRONZE, GOLD, LEATHER, LINEN, SKIN_A, DARK, PLAIN, CLOTH, METAL
import units as U
from units import V, HC, RIDE, Look, loft, joint, legs, arm, torso, head, spear, blade, axe, bow, quiver, round_shield, cape, mail_shirt, dome, disc, horse, tack, rider_legs, axle, beam, banner
import steppe as S

SKIN = Mat("SkinM", "#cf9c6e", SKIN_A.kind); BLACK = U.BLACK_HAIR; SASHM = Mat("SashM", "#d98a2b", CLOTH); PELT = Mat("Pelt", "#7a5836", U.FUR.kind); FOX = Mat("Fox", "#a8622c", U.FUR.kind); RED = Mat("HatRed", "#a8301f", CLOTH)
LAMEL = Mat("Lamellar", "#8f959b", METAL); LAMEL_D = Mat("LamellarDark", "#5d636b", METAL); PANTS = Mat("Pants", "#4c4136", CLOTH); WHITE_F = U.WHITE; SKY = Mat("SkyCloth", "#3f74a8", CLOTH)


def look(sleeve=None): return Look(SKIN, TEAM, PANTS, LEATHER, LEATHER, sleeve or TEAM, LEATHER, hand=SKIN, legstyle="plain", belt=SASHM)


def deel(b, o=V(0, 0, 0), hem=.21, trim=PELT):
    """Wickelmantel: überlappende Vorderseite, Pelzsaum, breite Schärpe"""
    if hem < .3: loft(b, [(V(0, 0, hem - .006) + o, .124, .094), (V(0, 0, hem + .026) + o, .121, .091)], trim, seg=9, cap0=False, cap1=False, smooth=False)
    b.tube([V(-.055, -.04, .585) + o, V(.02, -.078, .50) + o, V(.072, -.062, .425) + o], .013, trim, seg=5); b.tube([V(.05, -.036, .588) + o, V(.028, -.066, .53) + o], .012, trim, seg=5)
    loft(b, [(V(0, 0, .372) + o, .084, .062), (V(0, 0, .392) + o, .088, .066), (V(0, 0, .42) + o, .08, .06)], SASHM, seg=9)
    b.box((.026, .014, .09), V(-.066, -.052, .345) + o, SASHM, r=rot(y=8)); b.tube([V(.085, -.01, .39) + o, V(.115, .012, .27) + o], .012, LEATHER, seg=5)


def braids(b, o):
    for s in (1, -1): b.tube([HC + o + V(.07 * s, .02, -.03), HC + o + V(.082 * s, .0, -.09), HC + o + V(.074 * s, -.025, -.14)], [.017, .015, .006], BLACK, seg=5)


def furhat(b, o, top=RED, fur=PELT, tall=.085):
    c = HC + o; dome(b, c + V(0, .008, .045), .082, .086, tall, top); loft(b, [(c + V(0, .008, .026), .098, .102), (c + V(0, .008, .05), .105, .109), (c + V(0, .008, .072), .094, .098)], fur, seg=9, smooth=False)
    b.ball(.014, c + V(0, .008, .05 + tall), GOLD, seg=6, rings=4)
    for s in (1, -1): b.tube([c + V(.088 * s, .02, .03), c + V(.095 * s, .03, -.045)], [.026, .014], fur, seg=5, smooth=False)


def helm(b, o, mat=STEEL, plume=TEAM, flap=LAMEL_D):
    """Spangenhelm mit Rosshaarbusch und Nackenschutz"""
    c = HC + o; dome(b, c + V(0, .006, .03), .094, .098, .085, mat); loft(b, [(c + V(0, .006, .022), .099, .103), (c + V(0, .006, .042), .097, .101)], GOLD, seg=10, cap0=False, cap1=False)
    loft(b, [(c + V(0, .028, -.07), .096, .088), (c + V(0, .02, .025), .092, .094)], flap, seg=9, cap0=False, cap1=False, smooth=False); b.tube([c + V(0, .006, .105), c + V(0, .006, .165)], [.014, .008], GOLD, seg=6)
    b.tube([c + V(0, .006, .165), c + V(0, .05, .185), c + V(0, .095, .12), c + V(0, .105, .05)], [.012, .026, .024, .004], plume, seg=6)


def lamellar(b, o, mat=LAMEL, hem=.335, rows=6):
    """Lamellenpanzer in Reihen, Schnürung in Teamfarbe"""
    for i in range(rows):
        z = .565 - i * (.565 - hem - .02) / (rows - 1); w = .118 - .032 * math.sin(i / (rows - 1) * math.pi) + (.012 if i == rows - 1 else 0); d = .078 - .014 * math.sin(i / (rows - 1) * math.pi)
        loft(b, [(V(0, 0, z - .042) + o, w + .008, d + .008), (V(0, 0, z) + o, w, d)], mat.tint(1 - .05 * (i % 2)), seg=11, cap0=False, cap1=i == 0, smooth=False)
        if hi():
            for k in range(11): a = 2 * math.pi * k / 11; b.box((.007, .006, .034), V(math.cos(a) * (w + .008), math.sin(a) * (d + .008), z - .021) + o, TEAM_PLAIN)
    loft(b, [(V(0, 0, .38) + o, .09, .068), (V(0, 0, .41) + o, .088, .066)], SASHM, seg=9); disc(b, V(0, -.085, .49) + o, .034, .012, GOLD, seg=10)


def pauldron(a, side, o, mat=LAMEL, sx=.145):
    s = 1 if side == "arm_l" else -1; c = V(sx * s, 0, .55) + o
    for i in range(3): a.box((.075 - .006 * i, .1 - .008 * i, .036), c + V((.022 + .012 * i) * s, .002, -.004 - .034 * i), mat.tint(1 - .06 * (i % 2)), bevel=.006, r=rot(y=24 * s))


def villager(name): return U.villager(name)


def villager_body(b, L):
    head(b, L, hair=BLACK); braids(b, V(0, 0, 0)); furhat(b, V(0, 0, 0), tall=.07); deel(b, hem=.272)


def foot(m, L, bulk=1.0):
    b = m.part("body", pivot=(0, 0, .36)); legs(m, L, bulk=bulk); torso(b, L, hem=.215, flare=1.08, belt=False, bulk=bulk); return b


def spearman(name):
    m = U.Model(name); L = look(); b = foot(m, L); O = V(0, 0, 0); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK); braids(b, O); deel(b); lamellar(b, O, LEATHER.tint(1.15), hem=.40, rows=4); helm(b, O, IRON, TEAM, LEATHER)
    c = hl + V(.042, -.056, .062); round_shield(al, c, .135, boss=BRONZE); spear(ar, hr.x - .012, hr.y - .012, top=1.06, head=.13, head_w=.034, tassel=S.HAIR); return m.finish()


def mount(m, armor=False):
    b, coat, mane = horse(m, "mongol"); tack(b, "mongol", U.HORSES["mongol"]["sc"])
    if armor:     # Rossharnisch: Lamellen an Brust, Hals und Kruppe
        for i in range(4): z = .50 - i * .052; loft(b, [((0, -.215 + .01 * i, z - .05), .128, .098), ((0, -.215 + .01 * i, z), .118, .09)], LAMEL_D.tint(1 + .08 * (i % 2)), seg=10, cap0=False, cap1=False, smooth=False)
        for i in range(3): y = .15 + i * .058; loft(b, [((0, y, .47), .138 - .006 * i, .118 - .01 * i), ((0, y + .056, .468), .132 - .010 * i, .112 - .012 * i)], LAMEL_D.tint(1 + .08 * (i % 2)), seg=10, cap0=False, cap1=False, smooth=False)
        b.tube([(0, -.30, .765), (0, -.375, .73), (0, -.45, .66)], [.03, .042, .026], LAMEL, seg=5); disc(b, (0, -.395, .745), .02, .012, GOLD, seg=7)
    return b


def seat(m, L, armor=False):
    b = mount(m, armor); o = RIDE; rider_legs(b, "mongol", o); torso(b, L, o=o, skirt=False, belt=False, core=True); al, hl = arm(m, "arm_l", L, o=o, sx=.145); ar, hr = arm(m, "arm_r", L, o=o, sx=.145); head(b, L, o=o, hair=BLACK); braids(b, o)
    for s in (1, -1): b.tube([V(.06 * s, -.01, .385) + o, V(.12 * s, -.05, .33) + o, V(.145 * s, -.05, .24) + o], [.052, .056, .036], L.tunic, seg=7)      # Mantelschöße über den Schenkeln
    return b, o, al, hl, ar, hr


def case(b, o, mat=LEATHER):
    """Bogentasche links, Köcher rechts am Gürtel"""
    b.poly([(-.05, .0), (.05, .02), (.075, .2), (.0, .23), (-.045, .16)], .03, V(.15, .09, .27) + o, mat, r=rot(x=-18, z=82)); quiver(b, V(-.15, .05, .27) + o, V(-.13, .16, .46) + o, mat=mat, fletch=LINEN)


def recurve(al, hl, big=1.0): bow(al, hl, upper=.27 * big, lower=.24 * big, depth=.13 * big, mat=WOOD_DARK, wrap=S.BONE if hasattr(S, "BONE") else LEATHER, recurve=.075 * big, rad=.02)


def nock(ar, hr): d = V(0, -1, -.35).normalized(); ar.tube([hr - d * .06, hr + d * .2], .0065, WOOD_LIGHT, seg=4); ar.tube([hr + d * .2, hr + d * .24], [.014, .002], STEEL, seg=4)


def cavalry(name):
    m = U.Model(name); b, o, al, hl, ar, hr = seat(m, look()); deel(b, o, .35); lamellar(b, o, LEATHER.tint(1.2), hem=.40, rows=4); helm(b, o, IRON, S.HAIR, LEATHER)
    c = hl + V(.05, -.035, .06); round_shield(al, c, .12, boss=BRONZE); d = V(0, -1, -.35).normalized(); blade(ar, hr, (-1, -.35), .3, .036, guard=BRONZE, curve=.07); case(b, o); return m.finish()


def scout(name):
    m = U.Model(name); b, o, al, hl, ar, hr = seat(m, look(LINEN)); deel(b, o, .35); furhat(b, o, SKY, FOX); case(b, o); x, y = hr.x, hr.y
    ar.tube([(x, y, .42), (x, y, 1.42)], .012, WOOD_LIGHT, seg=5); ar.mesh([V(x - .005, y + .01, 1.41), V(x - .005, y + .32, 1.33), V(x - .005, y + .01, 1.23), V(x + .005, y + .01, 1.41), V(x + .005, y + .32, 1.33), V(x + .005, y + .01, 1.23)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], TEAM_PLAIN)
    b.tube([V(.13, -.04, .43) + o, V(.15, .03, .39) + o, V(.14, .10, .42) + o], [.012, .02, .032], U.BONE, seg=7); return m.finish()


def horsearcher(name):
    m = U.Model(name); b, o, al, hl, ar, hr = seat(m, look()); deel(b, o, .35); furhat(b, o, RED, PELT); recurve(al, hl); nock(ar, hr); case(b, o); return m.finish()


def keshig(name):
    m = U.Model(name); b, o, al, hl, ar, hr = seat(m, look(LAMEL_D), True); lamellar(b, o); helm(b, o, STEEL, TEAM); cape(b, o, TEAM, z0=.32, z1=.565, w=.12, y=.11)
    for side, a in (("arm_l", al), ("arm_r", ar)): pauldron(a, side, o)
    c = hl + V(.05, -.035, .06); round_shield(al, c, .115, boss=GOLD); d = V(0, -1, -.3).normalized(); ar.tube([hr - d * .28, hr + d * .5], .013, U.LACQUER_RED, seg=6); ar.tube([hr + d * .5, hr + d * .56, hr + d * .68], [.016, .026, .002], STEEL, seg=4, smooth=False); ar.tube([hr + d * .44, hr + d * .47 + V(0, 0, -.09)], [.03, .006], S.HAIR, seg=6); case(b, o); return m.finish()


def campwagon(name):
    """Ochsenwagen mit aufgeladener Jurte"""
    m = U.Model(name); b = m.part("body"); r = .17
    for s in (1, -1): b.box((.05, .84, .06), (.17 * s, .2, .26), WOOD_DARK, bevel=.01); b.tube([(.1 * s, -.2, .26), (.1 * s, -.72, .33)], .017, WOOD, seg=5)
    b.box((.44, .8, .04), (0, .2, .30), WOOD, bevel=.01); S.yurt(b, 0, .2, .32, .27, .2, .17, seg=12); b.cyl(.05, .05, .42, (0, .64, .36), S.FELT_G, seg=8, r=rot(y=90)); b.cyl(.04, .04, .42, (0, -.17, .36), TEAM, seg=8, r=rot(y=90)); banner(b, .2, .6, .32, .98, w=.12, h=.16)
    for n, y in (("wheel_f", -.02), ("wheel_b", .46)):
        p = m.part(n, pivot=(0, y, r)); p.tube([(-.3, y, r), (.3, y, r)], .022, WOOD_DARK, seg=6)
        for s in (1, -1): S.ring_y(p, .265 * s, y, r, r - .02)
    ox, dk = Mat("Ox", "#6b4a33", PLAIN), Mat("OxDark", "#3d2a1f", PLAIN)
    loft(b, [((0, -.36, .34), .06, .07), ((0, -.42, .345), .105, .11), ((0, -.55, .35), .11, .12), ((0, -.68, .365), .115, .125), ((0, -.75, .36), .06, .08)], ox, seg=10); loft(b, [((0, -.72, .39), .07, .08), ((0, -.8, .41), .06, .068), ((0, -.87, .37), .05, .056), ((0, -.93, .31), .038, .036)], dk, seg=8)
    for s in (1, -1): b.tube([(.045 * s, -.82, .45), (.11 * s, -.83, .47), (.13 * s, -.85, .54)], [.016, .013, .003], U.BONE, seg=5)
    b.tube([(-.15, -.7, .47), (0, -.7, .5), (.15, -.7, .47)], .022, WOOD_DARK, seg=6); b.tube([(0, -.35, .4), (0, -.31, .3), (0, -.31, .2)], [.014, .01, .018], dk, seg=5)
    for n, s, y in (("leg_fl", 1, -.68), ("leg_fr", -1, -.68), ("leg_bl", 1, -.43), ("leg_br", -1, -.43)): p = m.part(n, pivot=(.065 * s, y, .3)); p.tube([(.065 * s, y, .32), (.065 * s, y, .16), (.065 * s, y, .03)], [.042, .026, .024], ox, seg=6); p.cyl(.03, .027, .035, (.065 * s, y, .018), DARK, seg=6)
    return m.finish()


def h_sarnai(m):
    b = m.part("body"); o = RIDE; cape(b, o, WHITE_F, z0=.24, z1=.575, w=.15, y=.115); c = HC + o      # hoher Kopfputz (Boqta)
    b.tube([c + V(0, .008, .12), c + V(0, .008, .27)], [.034, .05], RED, seg=8); b.box((.13, .1, .03), c + V(0, .008, .285), GOLD, bevel=.01); b.tube([c + V(0, .008, .3), c + V(0, .03, .42)], [.012, .004], TEAM, seg=5); b.tube([V(-.06, .13, .3) + o, V(-.06, .13, 1.12) + o], .013, WOOD_DARK, seg=6); S.tug(b, -.06, .13 + o.y, 1.0, .5, S.HAIR)


def h_chuluun(m):
    b = m.part("body"); ar = m.part("arm_r"); o = RIDE; cape(b, o, PELT, z0=.24, z1=.59, w=.17, y=.115); c = HC + o; U.crown(b, o, r=.108, z=.03)
    for s in (1, -1): b.ball(.062, V(.135 * s, .01, .575) + o, FOX, seg=8, rings=6, squash=(1, 1, .8)); b.tube([c + V(.07 * s, .0, .09), c + V(.14 * s, -.01, .13), c + V(.15 * s, -.02, .22)], [.02, .016, .003], U.BONE, seg=6)
    h = V(-.17, -.05, .33) + o; d = V(0, -1, -.3).normalized(); e = h + d * .3; ar.ball(.062, e, GOLD, seg=8, rings=6)
    for i in range(6): a = i * math.pi / 3; ar.tube([e, e + V(math.cos(a) * .1, 0, math.sin(a) * .1)], [.022, .003], STEEL, seg=4)


def shaman(name):
    m = U.Model(name); L = look(SKY); b = foot(m, L); O = V(0, 0, 0); al, hl = arm(m, "arm_l", L); ar, hr = arm(m, "arm_r", L); head(b, L, hair=BLACK, hairstyle="long"); braids(b, O); deel(b, trim=FOX); cape(b, O, SKY, z0=.12, z1=.575, w=.15, y=.095); c = HC
    dome(b, c + V(0, .008, .03), .094, .098, .07, FOX)
    for s in (1, -1): b.tube([c + V(.05 * s, .01, .08), c + V(.11 * s, .02, .17), c + V(.09 * s, .03, .28)], [.015, .011, .003], U.BONE, seg=5); b.tube([c + V(.1 * s, .02, .155), c + V(.165 * s, .02, .2)], [.009, .002], U.BONE, seg=5)
    for i in range(9): x = -.075 + i * .019; b.tube([c + V(x, -.088 + abs(x) * .4, .035), c + V(x, -.094 + abs(x) * .4, -.045)], [.006, .003], (SKY, TEAM, LINEN)[i % 3], seg=3)       # Fransen vor dem Gesicht
    for i in range(10): a = math.pi * 2 * i / 10; b.box((.026, .006, .15), V(math.cos(a) * .125, math.sin(a) * .095, .26), (SKY, TEAM, LINEN, SASHM)[i % 4], r=rot(z=math.degrees(a) + 90))
    c2 = hl + V(.05, -.06, .05); al.cyl(.15, .15, .045, c2, U.LACQUER_RED, seg=14, r=rot(x=90)); al.cyl(.138, .138, .055, c2, LINEN, seg=14, r=rot(x=90)); al.box((.012, .062, .2), c2, SKY); al.box((.2, .062, .012), c2, SKY)      # Trommel
    d = V(0, -1, -.4).normalized(); ar.tube([hr - d * .05, hr + d * .2], .012, WOOD, seg=5); ar.ball(.034, hr + d * .22, FOX, seg=7, rings=5); return m.finish()


def h_naran(m):
    b = m.part("body"); al = m.part("arm_l"); o = RIDE; cape(b, o, TEAM, z0=.24, z1=.575, w=.14, y=.115); c = HC + o; U.crown(b, o, r=.112, z=.02, n=9)
    for s in (1, -1): b.tube([c + V(.09 * s, .04, .07), c + V(.14 * s, .09, .17), c + V(.12 * s, .13, .27)], [.018, .02, .003], WHITE_F, seg=5)       # Adlerfedern
    bow(al, V(.17, -.045, .33) + o, upper=.36, lower=.31, depth=.16, mat=GOLD, wrap=RED, recurve=.09, rad=.018)


JOBS = {"mongol_villager": U.villager, "mongol_militia": U.villager, "mongol_spearman": spearman, "mongol_cavalry": cavalry, "mongol_scout": scout, "mongol_catapult": U.catapult, "mongol_ram": U.ram_unit, "mongol_horsearcher": horsearcher, "mongol_keshig": keshig, "mongol_campwagon": campwagon,
        "mongol_hero_1": U.dressed(cavalry, h_sarnai), "mongol_hero_2": U.dressed(keshig, h_chuluun), "mongol_hero_3": shaman, "mongol_hero_4": U.dressed(horsearcher, h_naran)}
