"""Об'єкти великого світу: хати, АЗС, ЛЕП, техніка, табір, органи мутантів. python make_props2.py [назви]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_props as M
from make_props import *
def wallrow(b, a, c, h, m, ho, th=.22, ax=0, base=0.):
    """Стіна з прорізами. ho=[(центр, ширина, низ, верх)], a..c уздовж осі; поперек — координата th-центру c0."""
    pass
def W_(b, ax, c0, a0, a1, h, m, ho=(), th=.22, trim='frame', glass=.5, R=None):
    def B(u, z, du, dz, t, mm, d=0, bev=0): b.box((u, c0 + d, z) if ax == 0 else (c0 + d, u, z), (du, t, dz) if ax == 0 else (t, du, dz), mm, bev)
    at = a0
    for u, w, z0, z1 in sorted(ho):
        B((at + u - w / 2) / 2, h / 2, u - w / 2 - at, h, th, m); 
        if z0 > 0: B(u, z0 / 2, w, z0, th, m)
        B(u, (z1 + h) / 2, w, h - z1, th, m); at = u + w / 2
        for s in (-1, 1): B(u + s * (w / 2 + .03), (z0 + z1) / 2, .12, z1 - z0 + .2, th + .08, trim)
        B(u, z1 + .06, w + .24, .12, th + .1, trim)
        if z0 > 0:
            B(u, z0 - .04, w + .3, .08, th + .16, trim); B(u, (z0 + z1) / 2, .05, z1 - z0, .05, trim); B(u, z0 + (z1 - z0) * .62, w, .05, .05, trim)
            if R and R.random() < glass: [B(u, z0 + .18 + k * .3, w + .2, .17, .035, 'wood', (.13 if c0 > 0 else -.13)) for k in range(R.choice((2, 3, 4)))]
    B((at + a1) / 2, h / 2, a1 - at, h, th, m)
def gable(b, w, d, h, rise, m, over=.45, th=.09, wallm=None, hole=False):
    """Двосхилий дах, гребінь уздовж X."""
    import math; run = d / 2 + over; an = math.degrees(math.atan2(rise, d / 2)); L = run / C_(math.radians(an)); zr = h + rise
    for s in (-1, 1):
        b.box((0, s * run / 2, zr - rise * (run / 2) / (d / 2)), (w + over * 2, L, th), m, 0, (-s * an, 0, 0))
        for i in range(int(w // 1.6) + 1): b.box((-w / 2 + .3 + i * 1.6, s * run / 2, zr - rise * (run / 2) / (d / 2) - .1), (.1, L, .12), 'wood', 0, (-s * an, 0, 0))
    b.box((0, 0, zr + .05), (w + over * 2 + .1, .34, .06), 'metal_dark', 0)
    if wallm:
        for s in (-1, 1): bm = bmesh.new(); f = bm.faces.new([bm.verts.new(v) for v in ((s * w / 2, -d / 2, h), (s * w / 2, d / 2, h), (s * w / 2, 0, h + rise))]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(-s * .2, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); b._add(bm, wallm)
def house():
    b = N(uv=.42); R = random.Random(3); w, d, h = 9., 7.4, 2.75; b.box((0, 0, -.35), (w + .3, d + .3, .9), 'concrete', 0); b.box((0, 0, .11), (w - .3, d - .3, .03), 'wood', 0); z = .1
    q = lambda *a, **k: W_(b, *a, R=R, **k)
    q(0, d / 2 - .11, -w / 2, w / 2, h, 'plaster', [(-1.2, 1.15, 0, 2.2), (-3.2, 1.1, .95, 2.15), (2.4, 1.5, .95, 2.15)]); q(0, -d / 2 + .11, -w / 2, w / 2, h, 'plaster', [(-2.6, 1.1, .95, 2.15), (2.9, 1.1, 0, 2.2)]); q(1, -w / 2 + .11, -d / 2 + .22, d / 2 - .22, h, 'plaster', [(0, 1.1, .95, 2.15)]); q(1, w / 2 - .11, -d / 2 + .22, d / 2 - .22, h, 'plaster', [(1.2, 1.1, .95, 2.15)])
    q(1, .6, -d / 2 + .22, d / 2 - .22, h, 'plaster', [(-1.4, 1.1, 0, 2.15)], th=.16); b.box((0, 0, h + .02), (w, d, .08), 'wood', 0); gable(b, w, d, h, 2.3, 'corrug', wallm='wood')
    b.box((2.6, .9, h + 1.7), (.62, .62, 2.6), 'brick', 0); b.box((2.6, .9, h + 3.05), (.76, .76, .14), 'concrete', 0); b.box((-1.2, d / 2 + .7, .02), (2.2, 1.3, .16), 'concrete', 0); b.box((-1.2, d / 2 + .75, 2.5), (2.5, 1.7, .07), 'corrug', 0, (-9, 0, 0)); [b.box((-1.2 + s * 1.05, d / 2 + 1.35, 1.2), (.1, .1, 2.4), 'wood', 0) for s in (-1, 1)]
    b.box((-3.4, -1.6, .55), (.9, 1.9, .5), 'canvas', .06); b.box((-3.4, -2.35, .86), (.6, .4, .14), 'white', .04); b.box((3.5, 2.6, .5), (1.4, .8, .8), 'wood', .02); b.box((1.3, 2.9, 1.), (1., .45, 1.8), 'wood', .02); fin('house', b)
def cabin():
    b = N(uv=.5); w, d, h = 5.6, 4.6, 2.5; R = random.Random(5); b.box((0, 0, -.3), (w + .2, d + .2, .8), 'concrete', 0); b.box((0, 0, .11), (w - .3, d - .3, .03), 'wood', 0); q = lambda *a, **k: W_(b, *a, R=R, **k)
    q(0, d / 2 - .1, -w / 2, w / 2, h, 'wood', [(.9, 1.1, 0, 2.1), (-1.3, 1., .95, 2.)]); q(0, -d / 2 + .1, -w / 2, w / 2, h, 'wood', [(0, 1., .95, 2.)]); q(1, -w / 2 + .1, -d / 2 + .2, d / 2 - .2, h, 'wood', []); q(1, w / 2 - .1, -d / 2 + .2, d / 2 - .2, h, 'wood', [(0, 1., .95, 2.)]); gable(b, w, d, h, 1.7, 'corrug', wallm='wood'); b.box((-1.7, -1.2, .5), (.85, 1.9, .5), 'canvas', .06); b.cyl((1.9, -1.5, 0), (1.9, -1.5, 4.7), .09, 'rust', 10); fin('cabin', b)
def gasstation():
    b = N(uv=.5); b.box((0, 0, .06), (15, 9, .14), 'concrete', .02); [b.box((x * 4.6, 0, 2.5), (.36, .36, 5), 'white', .03) for x in (-1, 1)]; b.box((0, 0, 5.25), (15.5, 9.5, .85), 'white', .04); b.box((0, 0, 5.25), (15.56, 9.56, .32), 'med_red', 0); b.box((0, 0, 4.8), (15, 9, .06), 'paint', 0); [b.box((x, y, 4.76), (1.3, .4, .05), 'lamp_dim', 0) for x in (-4.5, 0, 4.5) for y in (-2.4, 2.4)]
    for x in (-3, 3):
        b.box((x, 0, .24), (4.2, 1.2, .24), 'concrete', .04)
        for y in (-1.1, 1.1): b.box((x + y, 0, 1.15), (.72, .5, 1.6), 'med_red' if y > 0 else 'white', .04); b.box((x + y, 0, 1.55), (.56, .53, .42), 'black_gloss', .01); b.box((x + y, 0, 2.02), (.8, .56, .16), 'white', .02); [b.path([(x + y + .4, s * .1, 1.5), (x + y + .56, s * .2, .7), (x + y + .5, s * .28, .5), (x + y + .43, s * .2, 1.2)], .02, 'rubber', 6) for s in (-1, 1)]
    fin('gasstation', b)
def pylon():
    b = N(uv=.6); H = 24; q = lambda z: 2.1 * (1 - z / 15) + .55 if z < 15 else .55; Z = [0, 4, 7.6, 10.8, 13.2, 15, 17, 19, 21, 23]
    for x in (-1, 1):
        for y in (-1, 1): [b.cyl((x * q(a), y * q(a), a), (x * q(c), y * q(c), c), .075, 'rust', 5, ch=.01) for a, c in zip(Z, Z[1:])]
    for a, c in zip(Z, Z[1:]):
        for s in (-1, 1): [b.cyl((-k * q(a), s * q(a), a), (k * q(c), s * q(c), c), .035, 'rust', 4, ch=.01) for k in (-1, 1)]; [b.cyl((s * q(a), -k * q(a), a), (s * q(c), k * q(c), c), .035, 'rust', 4, ch=.01) for k in (-1, 1)]
    for z, L in ((16, 5.2), (19.5, 4.2), (22.5, 3.2)):
        for s in (-1, 1):
            for y in (-1, 1): b.cyl((s * .55, y * .5, z), (s * L, 0, z + .2), .05, 'rust', 4, ch=.01); b.cyl((s * .55, y * .5, z + 1.3), (s * L, 0, z + .2), .04, 'rust', 4, ch=.01)
            b.lathe((s * L, 0, z + .15), (s * L, 0, z - 1.1), [(i * .12, .10 if i % 2 else .04) for i in range(11)], 'med_red', 7)
    fin('pylon', b)
def watertower():
    b = N(uv=.5); b.lathe((0, 0, 0), (0, 0, 20), [(0, 1.15), (12, 1.05), (12.8, 1.3), (14.6, 2.7), (18.2, 2.7), (19.7, .5), (20, .3)], 'rust', 22); [b.lathe((0, 0, z), (0, 0, z + .1), [(0, 1.1), (0, 1.22), (.1, 1.22), (.1, 1.1)], 'metal_dark', 22, False) for z in (3, 6, 9, 12)]; [b.box((0, 1.28, .4 + i * .4), (.5, .04, .04), 'rust', 0) for i in range(34)]; [b.cyl((x * .27, 1.28, 0), (x * .27, 1.28, 14), .025, 'rust', 5, ch=.01) for x in (-1, 1)]; [b.cyl((C_(a) * 6, S_(a) * 6, 0), (C_(a) * 1.3, S_(a) * 1.3, 13), .02, 'metal_dark', 4, ch=.01) for a in (.8, 2.9, 5.)]; fin('watertower', b)
def billboard():
    b = N(uv=.5); [b.cyl((x * 2.2, 0, 0), (x * 2.2, 0, 7), .14, 'rust', 10) for x in (-1, 1)]; b.box((0, .1, 5.6), (7, .2, 3.4), 'metal_dark', .02); [b.box((-2.75 + i * 1.1, .23, 5.6 + (-.4 if i == 4 else 0)), (1.08, .04, 3.1 if i != 4 else 2.3), ('white', 'paint', 'med_red')[i % 3], 0, (0, 0 if i != 4 else 7, 0)) for i in range(6)]; [b.box((x, .8, 7.45), (.5, .2, .12), 'lamp', .02) for x in (-2, 0, 2)]; [b.box((x, .5, 7.4), (.05, .7, .05), 'rust', 0) for x in (-2, 0, 2)]; b.box((0, -.5, 3.8), (7, .8, .06), 'rust', 0); fin('billboard', b)
def fencewall():
    b = N(uv=.5); b.box((0, 0, 1.2), (2.98, .12, 2.4), 'panel', .01); [b.box((x, 0, z), (.62, .19, .62), 'panel', .05, (0, 45, 0)) for x in (-1.05, -.35, .35, 1.05) for z in (.65, 1.35, 2.)]; b.box((-1.5, 0, 1.28), (.2, .26, 2.6), 'concrete', .02); b.box((0, 0, .1), (2.98, .3, .3), 'concrete', .02); [b.cyl((-1.5, 0, 2.55 + q), (1.5, 0, 2.55 + q), .008, 'rust', 4, ch=.01) for q in (0, .14)]; fin('fencewall', b)
def portal():
    """Завалений гірський тунель — природний кінець дороги."""
    b = N(uv=.35); R = random.Random(9); [b.box((s * 6.4, 0, 4.2), (4.2, 1.6, 8.4), 'concrete', .06) for s in (-1, 1)]; b.box((0, 0, 7.6), (9, 1.6, 2.6), 'concrete', .06); b.box((0, .1, 8.9), (17.5, 2., .5), 'concrete', .05)
    for i in range(13): a = pi * i / 12; b.box((C_(a) * 4.35, .82, 2.2 + S_(a) * 4.1), (.75, .25, 1.15), 'panel', .03, (0, -math.degrees(a) + 90 - 90, 0))
    b.box((0, -5, 3.2), (8.6, .3, 7), 'black', 0); [b.box((s * 4.3, -2.6, 3), (.3, 5, 6.4), 'concrete', 0) for s in (-1, 1)]; b.box((0, -2.6, 6.3), (8.6, 5, .3), 'concrete', 0)
    for i in range(46): x = R.uniform(-4, 4); y = R.uniform(-4, 1.8); z = max(0, 3.8 - abs(x) * .3 - max(0, y + 1) * 1.6) * R.random(); s = R.uniform(.5, 1.6); b.box((x, y, z + s * .2), (s * R.uniform(.8, 1.6), s, s * R.uniform(.5, 1)), R.choice(('concrete', 'rubble', 'concrete')), s * .08, (R.uniform(-40, 40), R.uniform(-40, 40), R.uniform(0, 360)))
    b.grid(lambda u, v: ((v - .5) * 8.4, -4.4 + u * 6.4, max(-.1, 3.9 * (1 - u) ** .8 * (1 - .25 * abs(v - .5)) + .35 * S_(v * 13 + u * 7) - .25)), 9, 12, 'rubble'); fin('portal', b)
def stall():
    b = N(uv=.7); R = random.Random(4); [b.cyl((x * 1.6, y, 0), (x * 1.6, y, 2.5 if y > 0 else 2.15), .05, 'wood', 7) for x in (-1, 1) for y in (-.9, .9)]
    b.grid(lambda u, v: ((u - .5) * 3.9, -1.25 + v * 2.6, 2.12 + v * .42 - .12 * S_(pi * v) * S_(pi * u) + .03 * S_(u * 22)), 14, 8, 'canvas'); b.box((0, .62, .92), (3.1, .75, .07), 'wood', .01); [b.box((x, .62, .45), (.7, .6, .88), 'wood', .02) for x in (-1.1, 0, 1.1)]
    [b.box((-1.3 + i * .37, .62 + R.uniform(-.15, .15), .96 + q / 2), (R.uniform(.14, .3), R.uniform(.14, .3), q), R.choice(('mil_paint', 'cardboard', 'med_red', 'paint_blue', 'white')), .01, (0, 0, R.uniform(-30, 30))) for i, q in ((i, R.uniform(.08, .24)) for i in range(8))]; b.box((0, -.85, 1.3), (3., .3, .05), 'wood', 0); [b.box((-1.2 + i * .42, -.85, 1.33 + q / 2), (.32, .24, q), R.choice(('mil_paint', 'cardboard', 'paint')), .01) for i, q in ((i, R.uniform(.15, .4)) for i in range(7))]; b.cyl((1.5, .8, 2.2), (1.5, .8, 1.95), .07, 'lamp_warm', 10); [b.box((R.uniform(-1.3, 1.3), -.7, .25), (.6, .5, .5), 'mil_paint', .02) for _ in range(3)]; fin('stall', b)
def campfire():
    b = N(uv=1.2); R = random.Random(6); [b.box((C_(a) * .55, S_(a) * .55, .08), (.26, .2, .2), 'concrete', .05, (R.uniform(-20, 20), 0, math.degrees(a))) for a in (i * 2 * pi / 11 for i in range(11))]; [b.cyl((C_(a) * .42, S_(a) * .42, .05), (-C_(a) * .06, -S_(a) * .06, .34), .05, 'bark', 7) for a in (i * 2 * pi / 6 for i in range(6))]; b.grid(lambda u, v: (u * .42 * C_(2 * pi * v), u * .42 * S_(2 * pi * v), .05), 3, 12, 'rubble', closed=True); fin('campfire', b)
def tank():
    b = N(uv=.5); P = 'mil_paint'; b.prof([(-3.1, .75), (-2.9, 1.35), (1.7, 1.35), (3.2, .95), (2.7, .45), (-2.7, .45)], 2.1, P, .04)
    for s in (-1, 1):
        x = s * 1.42; b.box((x, -.1, 1.42), (.75, 6., .07), P, .01, (0, 0, 0)); b.box((x + s * .33, -.1, 1.15), (.04, 5.6, .5), P, 0); [b.cyl((x - .24, -2.3 + i * .88, .43), (x + .24, -2.3 + i * .88, .43), .34, 'rubber', 18) for i in range(6)]; [b.cyl((x + s * .2, -2.3 + i * .88, .43), (x + s * .27, -2.3 + i * .88, .43), .2, P, 12) for i in range(6)]; b.cyl((x - .24, 2.85, .72), (x + .24, 2.85, .72), .26, P, 14); b.cyl((x - .24, -2.95, .72), (x + .24, -2.95, .72), .28, P, 14)
        L = [(-2.95, 1.02), (2.85, 1.02), (3.13, .72), (2.4, .06), (-2.55, .06), (-3.25, .72), (-2.95, 1.02)]
        for (y0, z0), (y1, z1) in zip(L, L[1:]):
            n = max(1, int(math.hypot(y1 - y0, z1 - z0) / .17)); [b.box((x, y0 + (y1 - y0) * (k + .5) / n, z0 + (z1 - z0) * (k + .5) / n), (.5, .15, .055), 'metal_dark', 0, (math.degrees(math.atan2(z1 - z0, y1 - y0)), 0, 0)) for k in range(n)]
    tr = Matrix.Translation((0, .2, 1.4)) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Rotation(-.05, 4, 'X')
    q = Part('t', 1., .5); q.lathe((0, 0, 0), (0, 0, .85), [(0, 1.32), (.18, 1.36), (.5, 1.1), (.74, .72), (.82, .3), (.85, .05)], P, 24); q.lathe((0, 1.1, .38), (0, 5.4, .5), [(0, .2), (.5, .17), (.55, .1), (2.2, .1), (2.2, .16), (2.9, .16), (2.9, .09), (4.2, .08), (4.3, .1), (4.32, .06), (3.9, .055)], P, 16, False); q.cyl((-.45, -.2, .7), (-.45, -.2, .98), .3, P, 16); q.box((-.45, -.45, 1.12), (.55, .06, .55), P, .02, (30, 0, 0)); q.cyl((.5, .2, .6), (.5, .2, .9), .16, 'metal_dark', 12); q.box((0, -1.35, .4), (1.7, .5, .4), P, .04)
    q.bm.transform(tr); o = q.obj(); o.name = 'Turret'; fin('tank', b)
def well(): b = N(uv=.7); b.tube((0, 0, 0), (0, 0, .85), .75, .6, 'brick', 16); [b.cyl((s * .8, 0, 0), (s * .8, 0, 2.1), .06, 'wood', 7) for s in (-1, 1)]; b.cyl((-.85, 0, 1.45), (.85, 0, 1.45), .09, 'bark', 9); [b.box((0, s * .45, 2.2), (2.1, 1.05, .05), 'wood', 0, (-s * 32, 0, 0)) for s in (-1, 1)]; b.cyl((.2, .2, .9), (.2, .2, 1.15), .13, 'corrug', 12); fin('well', b)
def guardrail(): b = N(uv=.6); [b.box((x, 0, .35), (.12, .14, .8), 'rust', 0) for x in (-1.5, 1.5)]; [b.box((0, .1, .5 + z), (4., .05, .13), 'corrug', .015) for z in (0, .19)]; fin('guardrail', b)
def grave(): b = N(uv=.9); blob(b, (0, 0, -.12), (.52, 1.15, .42), 'dirt', lambda n: 1 + .06 * S_(n.x * 9 + n.y * 7), 10, 16); b.box((0, 1.05, .7), (.09, .07, 1.5), 'wood', .008, (4, 3, 0)); b.box((0, 1.05, 1.05), (.7, .06, .09), 'wood', .008, (4, 3, 0)); fin('grave', b)
def signpost(): b = N(uv=.6); [b.cyl((x, 0, 0), (x, 0, 2.6), .045, 'rust', 8) for x in (-1.1, 1.1)]; b.box((0, .06, 2.05), (2.9, .05, 1.0), 'white', .01); b.box((0, .09, 2.05), (2.8, .01, .9), 'paint_blue', 0); fin('signpost', b)
def helipad(): b = N(uv=.5); b.lathe((0, 0, 0), (0, 0, .12), [(0, 6.6), (.12, 6.5)], 'concrete', 32); b.tube((0, 0, .1), (0, 0, .135), 5.4, 5., 'gen_yellow', 40); [b.box((x, 0, .125), (.5, 4., .03), 'white', 0) for x in (-1.2, 1.2)]; b.box((0, 0, .125), (2.4, .5, .03), 'white', 0); [b.cyl((C_(a) * 6.2, S_(a) * 6.2, .1), (C_(a) * 6.2, S_(a) * 6.2, .24), .09, 'lamp_red', 8) for a in (i * pi / 4 for i in range(8))]; fin('helipad', b)
def package(): b = N(uv=1.); b.box((0, 0, .16), (.55, .36, .3), 'mil_paint', .02); b.box((0, 0, .17), (.06, .37, .31), 'canvas', 0); b.box((0, 0, .315), (.18, .18, .01), 'white', 0); b.box((0, 0, .322), (.12, .035, .008), 'med_red', 0); b.box((0, 0, .322), (.035, .12, .008), 'med_red', 0); fin('package', b)
def antidote(): b = N(uv=2.); b.tube((0, 0, 0), (0, 0, .2), .05, .04, 'glass', 14); b.cyl((0, 0, .01), (0, 0, .15), .038, 'bio_glow', 12); b.cyl((0, 0, .2), (0, 0, .24), .052, 'metal_dark', 14); fin('antidote', b)
# ---------- органи: плоть із судинами, у природному масштабі × ~1.6 ----------
def blob(b, c, r, m, f=lambda n: 1., nu=22, nv=30):
    def P(u, v): n = Vector((S_(pi * u) * C_(2 * pi * v), S_(pi * u) * S_(2 * pi * v), C_(pi * u))); k = f(n); return (c[0] + n.x * r[0] * k, c[1] + n.y * r[1] * k, c[2] + n.z * r[2] * k)
    b.grid(P, nu, nv, m, closed=True)
def vein(b, pts, r, m='org_dark', seg=7): b.path(pts, r, m, seg)
def org_eye(): b = N(uv=5.); blob(b, (0, 0, .07), (.062,) * 3, 'org_white', lambda n: 1 + .05 * (n.y > .9)); b.cyl((0, .055, .07), (0, .0665, .07), .030, 'org_iris', 24, r2=.022); b.cyl((0, .0655, .07), (0, .0685, .07), .0125, 'black_gloss', 16); R = random.Random(1); [vein(b, [(0, -.055, .07), (C_(a) * .04, -.048, .07 + S_(a) * .04), (C_(a + .3) * .0615, -.012, .07 + S_(a + .3) * .0615), (C_(a + .2) * .056, .03, .07 + S_(a + .2) * .056)], .0022, 'org_red', 5) for a in (i * .62 for i in range(10))]; vein(b, [(0, -.055, .07), (.012, -.085, .062), (.0, -.115, .045), (.02, -.14, .018)], .013, 'org_red', 9); fin('org_eye', b)
def org_lungs():
    b = N(uv=4.)
    for s in (-1, 1): blob(b, (s * .075, 0, .13), (.062, .055, .125), 'org_pink', lambda n: (1 - .28 * max(0, n.z)) * (1 + .045 * S_(n.z * 9 + n.x * 5) + .03 * S_(n.y * 17 + n.z * 13)) * (1 - .25 * (n.x * s < -.4))); [blob(b, (s * (.08 + .035 * C_(i * 2.1)), .04 * S_(i * 1.7), .07 + .035 * i), (.016 + .004 * (i % 3),) * 3, 'pustule') for i in range(4)]; vein(b, [(0, 0, .24), (s * .035, 0, .205), (s * .06, 0, .17)], .012, 'org_white', 9)
    [b.lathe((0, 0, .235 + i * .014), (0, 0, .247 + i * .014), [(0, .015), (.006, .019), (.012, .015)], 'org_white', 12) for i in range(7)]; fin('org_lungs', b)
def org_heart(): b = N(uv=4.); blob(b, (0, 0, .11), (.085, .072, .105), 'org_red', lambda n: (1 - .36 * max(0, -n.z) ** 1.4) * (1 + .10 * S_(n.x * 4 + n.z * 3) + .03 * S_(n.x * 19 + n.y * 14))); vein(b, [(.0, .0, .19), (.01, 0, .245), (.045, .01, .275), (.085, .02, .25)], .021, 'org_pink', 12); vein(b, [(-.045, .01, .18), (-.055, .01, .25)], .017, 'org_dark', 10); vein(b, [(.05, -.02, .17), (.075, -.04, .225)], .013, 'org_dark', 10); [vein(b, [(x * .5, .06, .17), (x * .8, .068, .12), (x * .6 + .01, .06, .06)], .004, 'org_dark', 5) for x in (-.05, .0, .05)]; fin('org_heart', b)
def org_gland(): b = N(uv=5.); R = random.Random(3); [blob(b, (R.uniform(-.045, .045), R.uniform(-.03, .03), .05 + R.uniform(-.02, .05)), (q, q * .9, q * 1.1), 'org_gold', lambda n: 1 + .05 * S_(n.z * 14 + n.x * 9), 12, 16) for q in (R.uniform(.022, .042) for _ in range(9))]; vein(b, [(.03, 0, .08), (.07, .01, .11), (.10, 0, .09), (.12, .02, .05)], .007); vein(b, [(-.03, 0, .08), (-.075, 0, .09), (-.10, .01, .04)], .006); fin('org_gland', b)
def org_brain(): b = N(uv=5.); blob(b, (0, 0, .085), (.075, .1, .072), 'org_violet', lambda n: 1 - .10 * math.exp(-(n.x / .09) ** 2) * (n.z > -.3) + .055 * S_(n.x * 21 + 4 * S_(n.y * 9 + n.z * 5)) * C_(n.y * 17 + 3 * S_(n.x * 8)), 40, 56); vein(b, [(0, -.06, .05), (0, -.10, .03), (.01, -.13, -.0)], .016, 'org_white', 10); fin('org_brain', b)
def org_core(): b = N(uv=4.); R = random.Random(5); blob(b, (0, 0, .11), (.085,) * 3, 'org_ember', lambda n: 1 + .06 * S_(n.x * 9) * C_(n.z * 11)); [b.box((n.x * .095, n.y * .095, .11 + n.z * .095), (.075, .055, .03), 'org_dark', .008, (math.degrees(math.acos(max(-1, min(1, n.z)))) * 1, 0, math.degrees(math.atan2(n.x, -n.y)) * -1)) for n in (Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() for _ in range(20))]; fin('org_core', b)
def org_implant(): b = N(uv=4.); b.cyl((0, 0, .03), (0, 0, .19), .035, 'bio_blue', 16); [b.lathe((0, 0, z), (0, 0, z + .035), [(0, .04), (0, .05), (.035, .05), (.035, .04)], 'metal_dark', 16) for z in (0, .09, .185)]; [b.box((C_(a) * .047, S_(a) * .047, .11), (.012, .012, .2), 'metal_dark', .002) for a in (0, 1.57, 3.14, 4.71)]; [vein(b, [(C_(a) * .04, S_(a) * .04, .02), (C_(a) * .09, S_(a) * .09, .03), (C_(a) * .13, S_(a) * .13, .005)], .008, 'org_red', 6) for a in (.4, 1.9, 3.3, 5.)]; fin('org_implant', b)
MY = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == '__main__' and v.__code__.co_argcount == 0}
def go2(n):
    reset()
    try: MY[n]()
    except Exception: import traceback; print('FAIL', n, traceback.format_exc()[-700:], flush=True)
if __name__ == '__main__':
    with Pool(4) as p: p.map(go2, sys.argv[1:] or list(MY), 1)
