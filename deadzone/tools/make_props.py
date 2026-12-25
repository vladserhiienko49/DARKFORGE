import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from multiprocessing import Pool
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/props/'); pi = math.pi
def N(n='Mesh', uv=.4): return Part(n, 1., uv)
def fin(n, *p): [q.obj() for q in p]; export(OUT + n + '.glb')
S_, C_ = math.sin, math.cos
# ---------- будівлі ----------
def building(name, w, d, fl, wall, trim, seed, fh=3.4, shop=False, balc=False, ruin=0):
    R = random.Random(seed); b = N(uv=.33); H = fl * fh + .6
    for sx, sy, L, ax in ((0, -d / 2, w, 0), (0, d / 2, w, 0), (-w / 2, 0, d, 1), (w / 2, 0, d, 1)):
        n = max(2, int(L / 2.6)); st = L / n; o = -1 if (sy < 0 or sx < 0) else 1
        def P(u, z, dep): return (u, sy + o * dep, z) if ax == 0 else (sx + o * dep, u, z)
        def B(u, z, du, dz, dep, t, m, bev=.02): c = P(u, z, dep); b.box(c, (du, t, dz) if ax == 0 else (t, du, dz), m, bev)
        for f in range(fl):
            z0 = f * fh + (.6 if f else 0); ww, wh, sill = (1.25, 1.75, .95)
            if f == 0 and shop: ww, wh, sill = st * .78, 2.3, .45
            cols = [-L / 2 + st * (i + .5) for i in range(n)]; B(0, z0 + sill / 2 - (.3 if f else 0), L, sill + (.6 if f else 0), -.15, .3, wall, 0); B(0, z0 + (sill + wh + fh + (0 if f else .0)) / 2, L, fh - sill - wh, -.15, .3, wall, 0)
            for i in range(n + 1): e = st - ww; B(-L / 2 + st * i + (e / 4 if i == 0 else -e / 4 if i == n else 0), z0 + sill + wh / 2, e / 2 if i in (0, n) else e, wh, -.15, .3, wall, 0)
            for u in cols:
                r = R.random(); zc = z0 + sill + wh / 2; B(u, z0 + sill - .04, ww + .25, .09, .06, .26, trim)
                if f: B(u, z0 + sill + wh + .1, ww + .3, .2, .03, .12, trim)
                door = f == 0 and not shop and u == cols[n // 2]
                if door: B(u, z0 + 1.1, 1.2, 2.2, .0, .12, 'metal_door'); B(u, z0 + 2.45, 1.8, .12, .5, 1.1, trim); continue
                for q in (-1, 1): B(u + q * (ww / 2 - .04), zc, .08, wh, -.12, .1, 'frame', 0); B(u, zc + q * (wh / 2 - .04), ww, .08, -.12, .1, 'frame', 0)
                B(u, zc, .06, wh, -.12, .08, 'frame', 0); B(u, zc + wh * .2, ww, .05, -.12, .08, 'frame', 0); B(u, zc, ww, wh, -.24 if r > .4 else -.17, .02, 'window' if r > .06 else 'window_lit', 0)
                if r < .2 or (shop and f == 0 and r < .6): [B(u, z0 + sill + .25 + k * wh / 4, ww + .3, .2, .03 + .01 * k, .035, 'wood', .01) for k in range(R.choice((3, 4)))]
                elif .4 < r < .5: B(u + ww * .1, z0 + sill - .3, .7, .45, .25, .4, 'paint', .03)
            if f: B(0, z0 - .55, L + .1, .16, .05, .14, trim)
            if balc and f and ax == 0:
                for u in cols[1::3]:
                    B(u, z0 + .02, 2., .14, .6, 1.2, trim); [B(u + q * .97, z0 + .55, .05, 1., .62, 1.1, 'rust', 0) for q in (-1, 1)]; B(u, z0 + .55, 1.95, .9, 1.16, .04, 'corrug', 0)
        B(0, H + .25, L + .5, .3, .1, .5, trim, .05); B(0, H + .6, L, .6, -.12, .25, wall, 0)
        if ax: b.cyl(P(-L / 2 + .3, 0, .08), P(-L / 2 + .3, H, .08), .06, 'rust', 8)
    b.box((0, 0, H + .1), (w - .3, d - .3, .2), 'concrete', 0); b.box((w * .2, d * .1, H + 1.2), (3, 2.6, 2.2), wall, .03)
    for i in range(3): b.box((-w * .25 + i * 1.6, -d * .15, H + .65), (1.1, .9, .9), 'corrug', .04)
    b.cyl((w * .3, -d * .2, H), (w * .3, -d * .2, H + 5), .04, 'rust', 6); [b.cyl((w * .3 - .8 + i * .1, -d * .2, H + 3 + i * .5), (w * .3 + .8 - i * .1, -d * .2, H + 3 + i * .5), .02, 'rust', 5) for i in range(4)]
    fin(name, b)
def bld_brick(): building('bld_brick', 16, 12, 5, 'brick', 'concrete', 1, balc=True)
def bld_plaster(): building('bld_plaster', 20, 12, 4, 'plaster', 'concrete', 2)
def bld_panel(): building('bld_panel', 22, 12, 9, 'panel', 'concrete', 3, fh=2.9, balc=True)
def bld_shop(): building('bld_shop', 16, 12, 3, 'plaster', 'wood', 4, shop=True)
def bld_office(): building('bld_office', 18, 14, 7, 'concrete', 'metal_dark', 5, shop=True)
def ruin():
    b = N(uv=.33); R = random.Random(6)
    for sx, sy, L, ax in ((0, -5, 14, 0), (0, 5, 14, 0), (-7, 0, 10, 1), (7, 0, 10, 1)):
        n = int(L / 1.); 
        for i in range(n):
            u = -L / 2 + (i + .5) * L / n; h = max(.6, 3.2 + 2.6 * S_(i * .7 + sx) + R.uniform(-1.2, 1.2)); 
            if (ax == 0 and abs(u) < 1.6 and sy < 0): continue
            win = i % 3 == 1 and h > 3
            for z0, z1 in (((0, 1), (2.6, h)) if win else ((0, h),)): b.box((u, sy, (z0 + z1) / 2) if ax == 0 else (sx, u, (z0 + z1) / 2), (L / n + .01, .35, z1 - z0) if ax == 0 else (.35, L / n + .01, z1 - z0), 'brick', .0)
            if R.random() < .4: b.path([(u, sy, h), (u + .1, sy + .2, h + .5), (u + .4, sy + .3, h + .8)] if ax == 0 else [(sx, u, h), (sx + .2, u, h + .6)], .015, 'rust', 5)
    b.box((2, 1, 3.3), (8, 7, .25), 'concrete', .05, (12, -14, 4)); fin('ruin', b)
def debris(n, R, r, k, h=.5, m=('concrete', 'brick', 'plaster')):
    b = N(uv=.6) if n is None else n
    b.grid(lambda u, v: ((r * u) * C_(v * 2 * pi) * (1 + .15 * S_(v * 17)), (r * u) * S_(v * 2 * pi) * (1 + .15 * C_(v * 13)), max(-.05, h * (1 - u) ** 1.2 * (1 + .25 * S_(v * 21 + u * 9)) - .04)), 7, 22, 'rubble', closed=True)
    for _ in range(k): a = R.uniform(0, 2 * pi); q = r * R.random() ** .6; s = R.uniform(.12, .5) * (1.2 - q / r * .5); b.box((q * C_(a), q * S_(a), h * (1 - q / r) + s * .1), (s * R.uniform(.6, 1.9), s, s * R.uniform(.3, .8)), R.choice(m), s * .06, (R.uniform(-40, 40), R.uniform(-40, 40), R.uniform(0, 360)))
    for _ in range(k // 6): a = R.uniform(0, 2 * pi); q = r * R.random() * .7; p = Vector((q * C_(a), q * S_(a), h * .7)); b.path([p, p + Vector((R.uniform(-.5, .5), R.uniform(-.5, .5), .6)), p + Vector((R.uniform(-1, 1), R.uniform(-1, 1), .9))], .014, 'rust', 5)
    return b
def rubble_a(): fin('rubble_a', debris(None, random.Random(1), 2.4, 42, .9))
def rubble_b(): fin('rubble_b', debris(None, random.Random(2), 1.2, 22, .35))
# ---------- техніка ----------
def wheel(p, x, y, r=.33, w=.22, flat=0):
    s = 1 if x > 0 else -1; p.lathe((x - s * w / 2, y, r - flat), (x + s * w / 2, y, r - flat), [(0, r * .6), (.0, r * .93), (.03, r), (w - .03, r), (w, r * .93), (w, r * .64), (w - .03, r * .6)], 'rubber', 22); p.lathe((x, y, r - flat), (x + s * w * .42, y, r - flat), [(0, r * .62), (w * .34, r * .6), (w * .36, r * .2), (w * .42, r * .16)], 'wpn_steel', 16)
    for i in range(6): a = i * pi / 3; p.box((x + s * w * .38, y + r * .4 * C_(a), r - flat + r * .4 * S_(a)), (.02, .07, .16), 'metal_dark', .005, (math.degrees(a) - 90, 0, 0))
def carbody(name, L, prof, roof, W, wb, burnt=False, roofz=1.42):
    b = N(uv=.5); PT = 'rust' if burnt else 'carpaint'; R = .38; pts = []
    for y, z in prof:
        if z == 'arch':
            for k in range(9): a = pi - k * pi / 8 if False else pi * k / 8; pts.append((y + R * C_(a), .30 + R * S_(a) * 1.0))
        else: pts.append((y, z))
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((-W / 2, *p)) for p in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(W, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    for v in bm.verts: t = abs(v.co.y) / (L / 2); v.co.x *= 1 - .10 * max(0, t - .72) / .28 - .05 * max(0, v.co.z - .62)
    b._add(bm, PT, None, .055, 3, ang=25)
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((-W / 2 * .93, *p)) for p in roof]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(W * .93, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); zl = min(p[1] for p in roof)
    for v in bm.verts: v.co.x *= 1 - .26 * (v.co.z - zl) / (roofz - zl) * .8
    b._add(bm, PT, None, .05, 3, ang=25); G = 'window'; ry = [p[0] for p in roof]; y0, y3 = roof[0][0], roof[-1][0]; y1, y2 = roof[1][0], roof[-2][0]
    def side(s):   # бокові вікна трапецією
        k = lambda z: W / 2 * .93 * (1 - .26 * (z - zl) / (roofz - zl) * .8) + .012
        lo, hi = zl + .06, roofz - .13; mid = (y1 + y2) / 2
        for a0, a1, b0, b1 in (((y0 + .16), (y1 + .08), mid - .05, mid - .05), (mid + .05, mid + .05, y3 - .16, y2 - .08)):
            bm = bmesh.new(); q = [bm.verts.new((s * k(z), y, z)) for y, z in ((a0, lo), (a1, hi), (b1, hi), (b0, lo))]; bm.faces.new(q if s < 0 else q[::-1]); r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, vec=(-s * .02, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); b._add(bm, G)
    side(1); side(-1)
    for (ya, za), (yb, zb) in ((roof[0], roof[1]), (roof[-1], roof[-2])):
        n = Vector((0, zb - za, -(yb - ya))).normalized() * (.012 if yb < ya else -.012); q0, q1 = .10, .88; bm = bmesh.new(); P0 = Vector((0, ya, za)).lerp(Vector((0, yb, zb)), q0) + n * 1.; P1 = Vector((0, ya, za)).lerp(Vector((0, yb, zb)), q1) + n; w0, w1 = W / 2 * .93 * .93, W / 2 * .93 * .76; vs = [bm.verts.new(v) for v in (P0 + Vector((-w0, 0, 0)), P0 + Vector((w0, 0, 0)), P1 + Vector((w1, 0, 0)), P1 + Vector((-w1, 0, 0)))]; bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, vec=-n * 3, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); b._add(bm, G)
    for x in (-1, 1):
        for y in wb: wheel(b, x * (W / 2 - .13), y, .33, .22, .09 if (burnt or (x > 0 and y > 0)) else 0)
        b.box((x * (W / 2 - .27), L / 2 - .05, .64), (.36, .1, .15), 'lamp', .03); b.box((x * (W / 2 - .22), -L / 2 + .04, .72), (.30, .08, .16), 'lamp_red', .03); b.box((x * (W / 2 + .05), wb[0] - .55 if wb[0] > 0 else .7, .98), (.18, .10, .13), PT, .03)
        for y in ((wb[0] + wb[1]) / 2 - .02, wb[0] - .5): b.box((x * (W / 2 - .008), y, .62), (.025, .012, .58), 'black', 0)
        for y in (-.25, .75): b.box((x * (W / 2 + .002), y - .15, .80), (.03, .16, .03), 'metal_dark', .008)
        b.box((x * (W / 2 - .03), (wb[0] + wb[1]) / 2, .24), (.06, abs(wb[0] - wb[1]) - .8, .07), 'black', .02)
    for s in (-1, 1): b.box((0, s * (L / 2 + .0), .44), (W * .92, .14, .20), 'black' if not burnt else 'rust', .04); b.box((0, s * (L / 2 + .065), .52), (.5, .03, .11), 'paint', .005)
    b.box((0, L / 2 - .02, .62), (W * .42, .08, .12), 'black', .02); b.box((0, 0, .27), (W * .8, L * .8, .1), 'black', 0); fin(name, b)
SED = [(-2.2, .30), (-1.25 - .4, .30), (-1.25, 'arch'), (.9, .26), (1.32, 'arch'), (2.1, .30)]
def sprof(o): # нижній контур йде зліва направо, верхній назад
    return o
def sedan(burnt=False, n='sedan'):
    lower = [(2.22, .34), (1.35 + .39, .30), (1.35, 'arch'), (-1.0, .24), (-1.35, 'arch'), (-2.18, .34), (-2.25, .60), (-2.20, .92), (-1.45, .97), (.85, .95), (1.75, .84), (2.18, .72), (2.26, .55)]
    carbody(n, 4.5, lower, [(.98, .92), (.18, 1.42), (-.95, 1.42), (-1.72, .95)], 1.78, (1.35, -1.35), burnt)
def sedan_burnt(): sedan(True, 'sedan_burnt')
def van():
    lower = [(2.45, .34), (1.60 + .39, .30), (1.60, 'arch'), (-1.0, .24), (-1.5, 'arch'), (-2.4, .34), (-2.46, .60), (-2.44, 1.02), (1.65, 1.0), (2.35, .86), (2.5, .6)]
    carbody('van', 5., lower, [(1.95, .95), (1.10, 1.98), (-2.36, 1.98), (-2.44, 1.0)], 1.95, (1.6, -1.5), roofz=1.98)
def truck():
    b = N(uv=.5); G = 'mil_paint'; b.box((0, 0, .85), (.9, 7.4, .25), 'black', .02); b.prof([(2.0, .95), (2.0, 2.5), (3.0, 2.5), (3.35, 1.75), (4.25, 1.6), (4.35, .8), (3.9, .8), (2.4, .8)], 2.3, G, .06, seg=3); b.box((0, 3.2, 2.1), (2.0, .05, .5), 'window', .01, (-28, 0, 0)); [b.box((x * 1.15, 2.5, 2.05), (.03, .75, .55), 'window', .01) for x in (-1, 1)]
    b.box((0, 4.35, 1.15), (1.5, .08, .5), 'black', .02); [b.box((0, 4.4, 1. + i * .09), (1.45, .04, .03), G, .005) for i in range(5)]; b.box((0, 4.5, .75), (2.4, .18, .28), 'metal_dark', .03)
    for x in (-1, 1): b.cyl((x * .92, 4.3, 1.2), (x * .92, 4.42, 1.2), .13, 'lamp', 16); [wheel(b, x * 1.0, y, .52, .34) for y in (3.3, -1.6, -2.8)]; b.box((x * 1.05, 1.5, .8), (.4, .9, .5), 'metal_dark', .04); b.box((x * 1.15, 3.3, 1.18), (.35, 1.4, .06), G, .02)
    b.box((0, -1.1, 1.12), (2.4, 5.8, .16), 'wood', .01); [b.box((x * 1.18, -1.1, 1.5), (.06, 5.8, .65), G, .02) for x in (-1, 1)]; b.box((0, 1.78, 1.5), (2.4, .06, .65), G, .02)
    b.grid(lambda u, v: (1.2 * C_(pi * v) * (1 if S_(pi * v) > .05 else 1), -4 + 5.8 * u, 1.75 + 1.35 * S_(pi * v) ** .6 - .05 * abs(S_(u * 5 * pi))), 20, 14, 'canvas'); fin('truck', b)
def bus():
    b = N(uv=.4); b.prof([(-5.6, .4), (-5.65, 2.9), (-5.45, 3.1), (5.3, 3.1), (5.6, 2.7), (5.7, 1.2), (5.65, .4)], 2.5, 'carpaint', .08, seg=3)
    for x in (-1, 1): [b.box((x * 1.245, -4.7 + i * 1.32, 2.05), (.04, 1.16, .95), 'window' if (i * 7 + x) % 5 else 'black', .01) for i in range(8)]; [wheel(b, x * 1.1, y, .48, .3) for y in (3.6, -3.4)]; [b.box((x * 1.2, y, .52), (.14, 1.25, .75), 'black', .05) for y in (3.6, -3.4)]; b.box((x * 1.26, 0, 1.25), (.02, 11, .12), 'paint', 0); b.box((x * .95, 5.7, .85), (.35, .06, .22), 'lamp', .02); b.box((x * 1.0, -5.65, 1.1), (.22, .06, .4), 'lamp_red', .02)
    b.box((0, 5.62, 2.0), (2.2, .1, 1.3), 'window', .02, (4, 0, 0)); b.box((0, 5.65, .55), (2.5, .15, .35), 'black', .03); b.box((0, -5.66, 2.2), (1.9, .05, .8), 'window', .01); fin('bus', b)
def container():
    b = N(uv=.5)
    for x in (-1, 1):
        for y in (-1, 1): b.box((x * 1.16, y * 2.95, 1.3), (.14, .14, 2.6), 'carpaint', .01); [b.box((x * 1.14, y * 2.93, z), (.2, .2, .14), 'metal_dark', .02) for z in (.07, 2.53)]
        b.box((x * 1.17, 0, 2.52), (.1, 5.9, .12), 'carpaint', .01); b.box((x * 1.17, 0, .1), (.1, 5.9, .16), 'carpaint', .01); b.prof([p for i in range(28) for p in ((-2.86 + i * .204, .0), (-2.86 + i * .204 + .06, .045), (-2.86 + i * .204 + .13, .045), (-2.86 + i * .204 + .18, 0))] + [(2.86, -.03), (-2.86, -.03)], 2.34, 'carpaint', 0, M=Matrix.Translation((x * 1.14, 0, 1.3)) @ (Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Rotation(0, 4, 'Z')) if x < 0 else Matrix.Translation((x * 1.14, 0, 1.3)) @ Matrix.Rotation(-pi / 2, 4, 'Y') @ Matrix.Diagonal((1, 1, -1, 1)) @ Matrix.Diagonal((1, 1, -1, 1)))
    b.box((0, 0, 2.55), (2.3, 5.8, .05), 'carpaint', .01); b.box((0, 0, .15), (2.3, 5.8, .06), 'wood', 0); b.box((0, -2.93, 1.3), (2.2, .06, 2.4), 'carpaint', .01)
    for x in (-1, 1): b.box((x * .56, 2.93, 1.3), (1.06, .06, 2.36), 'carpaint', .02); [b.cyl((x * q, 2.99, .1), (x * q, 2.99, 2.5), .02, 'metal_dark', 8) for q in (.25, .85)]; b.box((x * .5, 3.0, 1.15), (.45, .03, .05), 'metal_dark', .005)
    fin('container', b)
# ---------- реквізит ----------
def barrel(): b = N(uv=.8); b.lathe((0, 0, 0), (0, 0, .88), [(0, .27), (0, .29), (.02, .285), (.28, .28), (.29, .295), (.31, .295), (.32, .28), (.56, .28), (.57, .295), (.59, .295), (.60, .28), (.86, .285), (.88, .29), (.88, .27), (.865, .265)], 'carpaint', 24); b.cyl((.15, .08, .86), (.15, .08, .885), .035, 'metal_dark', 10); fin('barrel', b)
def dumpster():
    b = N(uv=.6); b.prof([(-.55, .2), (.5, .2), (.65, 1.15), (.65, 1.35), (-.65, 1.35), (-.65, .9)], 1.9, 'carpaint', .03); b.box((0, 0, 1.38), (1.95, 1.35, .06), 'black', .03, (4, 0, 0)); [b.box((x * .98, 0, .95), (.08, 1.1, .12), 'metal_dark', .02) for x in (-1, 1)]; [b.box((i * .4 - .6, .64, .75), (.06, .08, .9), 'carpaint', .01, (-9, 0, 0)) for i in range(4)]; [b.cyl((x * .8 - .04, y * .4, .1), (x * .8 + .04, y * .4, .1), .1, 'rubber', 12) for x in (-1, 1) for y in (-1, 1)]; fin('dumpster', b)
def barrier(): b = N(uv=.6); b.prof([(-.3, 0), (.3, 0), (.3, .12), (.14, .42), (.08, .95), (-.08, .95), (-.14, .42), (-.3, .12)], 2.4, 'concrete', .025); [b.path([(x, 0, .93), (x, .0, 1.05), (x + .2, 0, 1.05), (x + .2, 0, .93)], .014, 'rust', 6) for x in (-.7, .5)]; [b.box((i * .4 - 1., .115, .72), (.18, .03, .2), 'stripe', 0, (8, 0, 0)) for i in range(6)]; fin('barrier', b)
def sack(b, x, y, z, r, R, m='sandbag', s=1): b.grid(lambda u, v: ((.0 + x + C_(r) * (u - .5) * .62 * s - S_(r) * .17 * s * C_(2 * pi * v) * (S_(pi * min(max(u, .02), .98)) ** .35)), y + S_(r) * (u - .5) * .62 * s + C_(r) * .17 * s * C_(2 * pi * v) * (S_(pi * min(max(u, .02), .98)) ** .35), z + .09 * s + .10 * s * S_(2 * pi * v) * (S_(pi * min(max(u, .02), .98)) ** .4) - .02 * S_(u * 9 + r * 7)), 8, 10, m, closed=True)
def sandbags():
    b = N(uv=1.); R = random.Random(3); [sack(b, -1.35 + i * .56 + (j % 2) * .28, (k - .5) * .3 * (j < 3), j * .165, R.uniform(-.12, .12), R) for j in range(6) for i in range(5) for k in range(2 if j < 3 else 1)]; fin('sandbags', b)
def crate():
    b = N(uv=.9); s = .5; b.box((0, 0, s), (.92, .92, .92), 'wood', 0)
    for a in (-1, 1):
        for c in (-1, 1): b.box((a * .47, c * .47, s), (.1, .1, 1.), 'wood', .008); b.box((a * .47, 0, s + c * .45), (.07, .86, .1), 'wood', .008); b.box((0, a * .47, s + c * .45), (.86, .07, .1), 'wood', .008)
        b.box((a * .475, 0, s), (.04, 1.12, .09), 'wood', .006, (45, 0, 0)); b.box((0, a * .475, s), (1.12, .04, .09), 'wood', .006, (0, 45, 0))
    fin('crate', b)
def milcase(n, w, d, h, m, sym=None):
    b = N(uv=1.); b.box((0, 0, h * .36), (w, d, h * .7), m, .025, seg=2); lid = N('Lid', 1.); lid.box((0, 0, h * .86), (w * 1.02, d * 1.02, h * .28), m, .025, seg=2)
    for x in (-.3, .3): b.box((x * w, d / 2 + .015, h * .68), (.07, .03, .13), 'metal_dark', .006); lid.box((x * w, -d / 2, h * .72), (.09, .04, .05), 'metal_dark', .005)
    for x in (-1, 1): b.box((x * (w / 2 + .02), 0, h * .45), (.03, .22, .04), 'black', .01); [b.box((x * w * .49, y * d * .49, h * .37), (.05, .05, h * .66), 'metal_dark', .008) for y in (-1, 1)]
    if sym: lid.box((0, 0, h + .005), (.30, .09, .012), 'med_red', 0); lid.box((0, 0, h + .005), (.09, .30, .012), 'med_red', 0); b.box((0, d / 2 + .004, h * .36), (.18, .012, .06), 'med_red', 0); b.box((0, d / 2 + .004, h * .36), (.06, .012, .18), 'med_red', 0)
    else: b.box((0, d / 2 + .004, h * .36), (w * .4, .01, .07), 'stripe', 0)
    fin(n, b, lid)
def supply(): milcase('supply', 1.1, .65, .55, 'mil_paint')
def medcase(): milcase('medcase', .55, .4, .3, 'white', 1)
def ammobox(): milcase('ammobox', .42, .22, .28, 'mil_paint')
def streetlight(): b = N(uv=.8); b.lathe((0, 0, 0), (0, 0, 7), [(0, .16), (.6, .15), (.65, .09), (7, .055)], 'paint_dark', 14); b.path([(0, 0, 7), (0, .5, 7.35), (0, 1.5, 7.45)], .045, 'paint_dark', 10); b.box((0, 1.85, 7.42), (.32, .8, .14), 'paint_dark', .04); b.box((0, 1.88, 7.34), (.24, .6, .04), 'lamp_warm', .01); fin('streetlight', b)
def trafficlight():
    b = N(uv=.8); b.cyl((0, 0, 0), (0, 0, 3.4), .07, 'paint_dark', 12); b.box((0, .12, 3.), (.34, .26, 1.), 'black', .04)
    for i, m in enumerate(('lamp_green', 'lamp_warm', 'lamp_red')): b.cyl((0, .24, 2.7 + i * .3), (0, .27, 2.7 + i * .3), .10, m, 16); b.tube((0, .40, 2.7 + i * .3), (0, .25, 2.7 + i * .3), .13, .11, 'black', 16)
    fin('trafficlight', b)
def generator():
    b = N(uv=.7); b.box((0, 0, .15), (1.2, 2.4, .2), 'metal_dark', .03); b.box((0, -.25, .85), (1.05, 1.7, 1.2), 'gen_yellow', .05, seg=2); [b.box((x * .53, -.55 + i * .14, .95), (.03, .08, .7), 'black', .005) for x in (-1, 1) for i in range(6)]; b.cyl((0, .55, .75), (0, 1.1, .75), .33, 'metal_dark', 22); [b.box((0, .62 + i * .1, .75), (.74, .035, .74), 'metal_dark', .15) for i in range(5)]; b.cyl((.25, -.6, 1.4), (.25, -.6, 1.95), .06, 'rust', 12); b.box((0, .62, 1.3), (.6, .12, .42), 'metal_dark', .02); b.box((-.12, .69, 1.36), (.22, .02, .14), 'screen', 0); [b.cyl((.08 + i * .1, .68, 1.36), (.08 + i * .1, .71, 1.36), .028, m, 10) for i, m in enumerate(('lamp_red', 'lamp_green'))]; b.path([(.3, 1.1, .5), (.5, 1.3, .1), (.9, 1.6, .03), (1.6, 1.7, .03)], .03, 'black', 8); fin('generator', b)
def pallet(): b = N(uv=.9); [b.box((0, -.52 + i * .173, .13), (1.2, .12, .022), 'wood', .003) for i in range(7)]; [b.box((x, 0, .06), (.1, 1.1, .1), 'wood', .004) for x in (-.55, 0, .55)]; fin('pallet', b)
def fence(): b = N(uv=1.); [b.cyl((x, 0, 0), (x, 0, 2.5), .035, 'rust', 8) for x in (-1.5, 1.5)]; [b.cyl((-1.5, 0, z), (1.5, 0, z), .025, 'rust', 8) for z in (.15, 2.35)]; b.box((0, 0, 1.25), (3, .004, 2.2), 'chainlink', 0); [b.path([(-1.5, 0, 2.5 + q), (-.7, .08, 2.6 + q), (.1, -.06, 2.52 + q), (.8, .06, 2.62 + q), (1.5, 0, 2.5 + q)], .008, 'rust', 4) for q in (0, .12)]; fin('fence', b)
def watchtower():
    b = N(uv=.6); [b.cyl((x * 1.5, y * 1.5, 0), (x * 1.1, y * 1.1, 5), .1, 'rust', 8) for x in (-1, 1) for y in (-1, 1)]
    for z in (0, 1.6, 3.2):
        a, c = 1.5 - .08 * z, 1.5 - .08 * (z + 1.6)
        for s in (-1, 1): b.cyl((-a, s * a, z), (c, s * c, z + 1.6), .04, 'rust', 6); b.cyl((s * a, -a, z), (s * c, c, z + 1.6), .04, 'rust', 6)
    b.box((0, 0, 5.05), (3, 3, .14), 'wood', .01); [b.box((x * 1.45, y * 1.45, 6.2), (.12, .12, 2.3), 'wood', .01) for x in (-1, 1) for y in (-1, 1)]; [b.box((s * 1.45, 0, 5.6), (.06, 2.9, 1.), 'corrug', 0) for s in (-1, 1)]; [b.box((0, s * 1.45, 5.6), (2.9, .06, 1.), 'corrug', 0) for s in (-1, 1)]; b.box((0, 0, 7.45), (3.6, 3.6, .08), 'corrug', 0, (6, 0, 0)); b.cyl((1.2, 1.3, 6.6), (1.2, 1.7, 6.5), .16, 'lamp', 16, .2); [b.box((-.0, -1.62 - .1 * (5 - i * .4) * .3, i * .4), (.5, .04, .04), 'rust', 0) for i in range(13)]; fin('watchtower', b)
def radiotower():
    b = N(uv=.6); H = 22; q = lambda z: 1.6 * (1 - z / H) + .15
    for i in range(3): a = i * 2 * pi / 3; b.cyl((q(0) * C_(a), q(0) * S_(a), 0), (q(H) * C_(a), q(H) * S_(a), H), .06, 'rust', 6)
    for k in range(14):
        z, z1 = k * H / 14, (k + 1) * H / 14
        for i in range(3): a, c = i * 2 * pi / 3, (i + 1) * 2 * pi / 3; b.cyl((q(z) * C_(a), q(z) * S_(a), z), (q(z1) * C_(c), q(z1) * S_(c), z1), .028, 'rust', 5); b.cyl((q(z) * C_(a), q(z) * S_(a), z), (q(z) * C_(c), q(z) * S_(c), z), .028, 'rust', 5)
    b.lathe((.3, .2, 15), (.8, .9, 15.2), [(0, .1), (.05, .5), (.3, .9), (.34, .92), (.1, .4), (.08, .05)], 'white', 20); b.cyl((0, 0, H), (0, 0, H + 3), .04, 'rust', 6); b.cyl((0, 0, H + 2.9), (0, 0, H + 3.1), .12, 'lamp_red', 10); b.box((2.2, 0, .9), (.9, 1.4, 1.8), 'paint', .03); b.box((1.73, 0, 1.2), (.03, .5, .35), 'screen', 0); fin('radiotower', b)
def tree():
    b = N(uv=.8); R = random.Random(11)
    def br(p, d, L, r, k):
        for _ in range(3): q = p + d * L / 3; b.cyl(p, q, r, 'bark', 7 if k > 2 else 4, r * .82, ch=.01); p = q; r *= .82; d = (d + Vector((R.uniform(-.22, .22), R.uniform(-.22, .22), R.uniform(-.1, .15)))).normalized()
        if k: 
            for _ in range(R.choice((2, 3))): br(p, (d + Vector((R.uniform(-.9, .9), R.uniform(-.9, .9), R.uniform(-.1, .6)))).normalized(), L * R.uniform(.6, .8), r * .8, k - 1)
    br(Vector((0, 0, -.1)), Vector((0, 0, 1)), 2.6, .2, 4); fin('tree', b)
def trash():
    b = N(uv=1.); R = random.Random(8)
    for i in range(6): a = R.uniform(0, 6.28); d = R.uniform(.1, .75); s = R.uniform(.24, .38); cx, cy, ph = d * C_(a), d * S_(a), R.uniform(0, 9); b.grid(lambda u, v: (cx + s * S_(pi * u) * C_(2 * pi * v) * (1 + .12 * S_(v * 25 + ph)), cy + s * S_(pi * u) * S_(2 * pi * v) * (1 + .12 * S_(v * 19 + ph)), max(0, s * .7 - s * .85 * C_(pi * u) * (1 if u > .5 else .9))), 9, 14, 'black_gloss', closed=True); b.cyl((cx, cy, s * 1.4), (cx, cy, s * 1.85), .03, 'black_gloss', 7, .06)
    [b.box((R.uniform(-1, 1), R.uniform(-1, 1), .03 + i * .004), (R.uniform(.2, .6), R.uniform(.2, .5), .03), 'cardboard', 0, (R.uniform(-6, 6), R.uniform(-6, 6), R.uniform(0, 360))) for i in range(7)]; fin('trash', b)
def shelf():
    b = N(uv=.9); R = random.Random(4); [b.box((x * .9, y * .22, 1.), (.04, .04, 2.), 'metal_dark', .004) for x in (-1, 1) for y in (-1, 1)]
    for z in (.15, .7, 1.25, 1.8):
        b.box((0, 0, z), (1.84, .48, .03), 'paint', .004); x = -.8
        while x < .75:
            w = R.uniform(.12, .3); h = R.uniform(.12, .34)
            if R.random() < .7: (b.box((x + w / 2, R.uniform(-.06, .06), z + h / 2 + .016), (w * .9, .3, h), R.choice(('cardboard', 'paint', 'mil_paint', 'cardboard')), .008, (0, 0, R.uniform(-9, 9))) if R.random() < .6 else b.cyl((x + .06, 0, z + .016), (x + .06, 0, z + .16), .05, R.choice(('carpaint', 'metal_dark')), 12))
            x += w + .04
    fin('shelf', b)
def desk(): b = N(uv=.8); b.box((0, 0, .74), (1.6, .75, .04), 'wood', .006); [b.box((x * .55, 0, .37), (.42, .68, .70), 'paint', .01) for x in (-1, 1)]; [b.box((x * .55, .345, .18 + i * .22), (.38, .02, .19), 'paint', .006) for x in (-1, 1) for i in range(3)]; b.box((.1, -.1, .79), (.26, .2, .02), 'black', .004); b.box((.1, -.12, .9), (.03, .03, .2), 'black', 0); b.box((.1, -.1, 1.08), (.56, .035, .34), 'black', .008, (0, 0, 12)); b.box((.095, -.08, 1.08), (.52, .035, .30), 'screen', 0, (0, 0, 12)); b.box((.1, .16, .77), (.44, .15, .02), 'black', .004); [b.box((-.5 + i * .07, .1, .765 + i * .004), (.21, .29, .006), 'white', 0, (0, 0, i * 23)) for i in range(4)]; fin('desk', b)
def locker(): b = N(uv=.9); [(b.box((i * .4 - .4, 0, 1.), (.39, .5, 1.95), 'paint_blue', .01), b.box((i * .4 - .4, .255, 1.), (.35, .015, 1.88), 'paint_blue', .005), [b.box((i * .4 - .4, .265, 1.65 + k * .045), (.2, .01, .015), 'black', 0) for k in range(4)], b.box((i * .4 - .27, .27, 1.05), (.03, .03, .12), 'metal_dark', .004)) for i in range(3)]; fin('locker', b)
def bed(): b = N(uv=.8); b.box((0, 0, .62), (.85, 1.95, .14), 'white', .04, seg=2); b.box((0, .78, .73), (.6, .34, .1), 'white', .04, seg=2); [b.path([(x * .4, y * .95, 0), (x * .4, y * .95, 1.0 if y > 0 else .8), (0, y * .95, 1.05 if y > 0 else .85)], .018, 'metal_dark', 8) for x in (-1, 1) for y in (-1, 1)]; [b.cyl((x * .42, -.8, .5), (x * .42, .8, .5), .018, 'metal_dark', 8) for x in (-1, 1)]; b.path([(.6, .8, 0), (.6, .8, 1.9), (.5, .8, 1.95)], .012, 'metal_dark', 6); b.box((.5, .8, 1.75), (.12, .04, .22), 'med_red', .015); fin('bed', b)
def labtank():
    b = N(uv=.7); b.lathe((0, 0, 0), (0, 0, .5), [(0, .85), (.1, .85), (.14, .75), (.42, .75), (.5, .68)], 'metal_dark', 28); b.lathe((0, 0, 2.7), (0, 0, 3.3), [(0, .68), (.08, .75), (.4, .75), (.5, .5), (.6, .3)], 'metal_dark', 28); [b.cyl((.68 * C_(a), .68 * S_(a), .45), (.68 * C_(a), .68 * S_(a), 2.75), .035, 'metal_dark', 8) for a in (0, pi / 2, pi, 3 * pi / 2)]; b.path([(.4, 0, 3.2), (.9, .2, 3.5), (1.4, .2, 3.6)], .07, 'black', 10); b.box((0, .78, .3), (.5, .1, .22), 'screen', .01)
    g = N('Glass', 1.); g.lathe((0, 0, .48), (0, 0, 2.72), [(0, .62), (2.24, .62)], 'tank_glass', 28); fin('labtank', b, g)
def serverrack(): b = N(uv=.8); b.box((0, 0, 1.05), (.7, .9, 2.1), 'black', .02); [(b.box((0, .455, .2 + i * .17), (.6, .02, .14), 'metal_dark', .004), [b.box((-.24 + k * .04, .47, .22 + i * .17), (.014, .01, .014), ('lamp_green', 'lamp_blue', 'lamp_red')[(i * 3 + k) % 7 % 3], 0) for k in range(5)], b.box((.12, .468, .2 + i * .17), (.28, .01, .06), 'black', 0)) for i in range(11)]; fin('serverrack', b)
def metrocar():
    b = N(uv=.4); L = 16
    for x in (-1, 1):
        b.box((x * 1.35, 0, .75), (.1, L, .8), 'train', .02); b.box((x * 1.35, 0, 2.62), (.1, L, .5), 'train', .02); ys = [-6, -2, 2, 6]
        e = -L / 2
        for y in ys + [L / 2 + .7]:
            y0, y1 = e, y - .7; w = y1 - y0
            if w > .1: b.box((x * 1.35, (y0 + y1) / 2, 1.76), (.1, .25, 1.3), 'train', .01) if w < 1 else [b.box((x * 1.35, q, 1.76), (.1, .22, 1.3), 'train', .01) for q in (y0 + .11, (y0 + y1) / 2, y1 - .11)]; b.box((x * 1.35, (y0 + y1) / 2, 1.76), (.03, w, 1.24), 'glass', 0)
            e = y + .7
        for y in (-6, 6): b.box((x * 1.37, y - .33, 1.55), (.05, .64, 1.95), 'train', .02); b.box((x * 1.40, y - .33, 1.9), (.02, .42, .8), 'window', .01)
        for y in range(-7, 8, 1): b.cyl((x * .75, y, 2.45), (x * .75, y + 1, 2.45), .015, 'metal_dark', 6)
        for y in (-4, 0, 4): b.box((x * 1.05, y, .95), (.5, 2.2, .1), 'med_red', .03); b.box((x * 1.25, y, 1.25), (.08, 2.2, .5), 'med_red', .03)
    b.box((0, 0, .42), (2.7, L, .14), 'metal_dark', .02); b.grid(lambda u, v: (1.4 * C_(pi * v), -L / 2 + L * u, 2.85 + .35 * S_(pi * v)), 1, 12, 'train'); b.box((0, 0, 2.84), (2.6, L, .04), 'white', 0); b.box((0, 0, 2.8), (.3, L * .9, .04), 'lamp_dim', 0)
    for s in (-1, 1): [b.box((x * .95, s * L / 2, 1.75), (.8, .1, 2.6), 'train', .03) for x in (-1, 1)]; b.box((0, s * L / 2, 2.8), (2.7, .1, .45), 'train', .02); [b.cyl((x * .9, s * (L / 2 + .06), .85), (x * .9, s * (L / 2 + .1), .85), .12, 'lamp', 14) for x in (-1, 1)]; [wheel(b, x * .75, s * 5 + q, .4, .14) for x in (-1, 1) for q in (-1, 1)]; b.box((0, s * 5, .3), (1.6, 3, .3), 'black', .03)
    fin('metrocar', b)
def column(): b = N(uv=.5); b.box((0, 0, 2.2), (.8, .8, 4.4), 'tiles', .03); b.box((0, 0, .15), (1., 1., .3), 'concrete', .03); b.box((0, 0, 4.2), (1.1, 1.1, .4), 'concrete', .05); fin('column', b)
def bench(): b = N(uv=1.); [b.box((0, -.18 + i * .12, .45), (1.8, .1, .04), 'wood', .008) for i in range(4)]; [b.box((0, -.26 - i * .03, .62 + i * .13), (1.8, .04, .1), 'wood', .008) for i in range(3)]; [b.box((x * .7, -.02, .21), (.06, .45, .42), 'metal_dark', .01) for x in (-1, 1)]; [b.box((x * .7, -.27, .65), (.05, .05, .55), 'metal_dark', .01) for x in (-1, 1)]; fin('bench', b)
def turnstile(): b = N(uv=1.); b.box((0, 0, .5), (.3, 1.3, 1.), 'metal_dark', .05, seg=2); b.box((0, .3, 1.02), (.2, .3, .04), 'lamp_red', .01); [b.cyl((.15, -.1, .85), (.62 * C_(a) + .15, -.1, .85 + .62 * S_(a) * .7), .018, 'wpn_steel', 8) for a in (0, 2.0, 4.1)]; fin('turnstile', b)
def silo(): 
    b = N(uv=.3); b.lathe((0, 0, 0), (0, 0, 9), [(0, 2.6), (.3, 2.6), (.3, 2.5), (2.5, 2.5), (2.55, 2.58), (2.65, 2.58), (2.7, 2.5), (5, 2.5), (5.05, 2.58), (5.15, 2.58), (5.2, 2.5), (7.6, 2.5), (8.4, 1.6), (9, .5)], 'paint', 32); [b.box((0, -2.75, .4 + i * .35), (.5, .03, .03), 'rust', 0) for i in range(21)]; [b.cyl((x * .25, -2.75, 0), (x * .25, -2.75, 7.7), .025, 'rust', 6) for x in (-1, 1)]; b.path([(0, 0, 8.9), (0, 0, 9.6), (3, 0, 9.6), (3.4, 0, 9.2), (3.4, 0, 0)], .16, 'rust', 12); [b.tube((3.4, 0, z), (3.4, 0, z + .12), .24, .15, 'metal_dark', 14) for z in (2, 5, 8)]; fin('silo', b)
def pipes(): 
    b = N(uv=.5); [(b.path([(-4, y, z), (4, y, z)], r, m, 14), [b.tube((x, y, z), (x + .1, y, z), r * 1.35, r, 'metal_dark', 14) for x in (-3.9, -1.5, 1.4, 3.8)]) for y, z, r, m in ((0, 2.9, .22, 'rust'), (.55, 2.8, .14, 'paint'), (-.5, 2.85, .16, 'gen_yellow'))]; [(b.box((x, 0, 1.3), (.14, .14, 2.6), 'rust', .01), b.box((x, 0, 2.6), (.14, 1.6, .12), 'rust', .01)) for x in (-3, 3)]; b.lathe((0, 0, 3.1), (0, 0, 3.6), [(0, .05), (.35, .05), (.36, .22), (.42, .22), (.43, .05)], 'med_red', 16); fin('pipes', b)
def conveyor(): b = N(uv=.7); b.box((0, 0, .85), (1.1, 5.6, .06), 'rubber', .02); [b.box((x * .6, 0, .85), (.1, 6, .22), 'gen_yellow', .02) for x in (-1, 1)]; [b.cyl((-.55, -2.8 + i * .56, .78), (.55, -2.8 + i * .56, .78), .06, 'metal_dark', 10) for i in range(11)]; [b.box((x * .55, y, .4), (.08, .08, .8), 'metal_dark', .01) for x in (-1, 1) for y in (-2.6, 0, 2.6)]; b.box((.8, 1.8, .7), (.4, .6, .6), 'mil_paint', .03); fin('conveyor', b)
def bomb(): b = N(uv=1.); b.box((0, 0, .16), (.5, .34, .26), 'mil_paint', .02); [b.cyl((-.2 + i * .1, -.05, .30), (-.2 + i * .1, .12, .30), .045, 'med_red', 10) for i in range(5)]; b.box((0, .16, .24), (.2, .05, .12), 'black', .01); b.box((0, .19, .25), (.15, .01, .06), 'screen_red', 0); b.path([(.1, .15, .3), (.2, .1, .42), (.22, -.05, .33)], .008, 'gen_yellow', 5); fin('bomb', b)
def terminal(): b = N(uv=1.); b.prof([(-.3, 0), (.25, 0), (.25, .9), (.32, 1.0), (.05, 1.15), (-.05, 1.65), (-.3, 1.65)], .7, 'metal_dark', .02); b.box((0, .06, 1.42), (.56, .02, .38), 'screen', .0, (14, 0, 0)); b.box((0, .2, 1.10), (.5, .2, .02), 'black', .004, (-29, 0, 0)); [b.cyl((.2, .26, .5 + i * .1), (.2, .28, .5 + i * .1), .02, 'lamp_green', 8) for i in range(3)]; fin('terminal', b)
def sample(): b = N(uv=2.); b.cyl((0, 0, 0), (0, 0, .05), .08, 'metal_dark', 16); b.cyl((0, 0, .25), (0, 0, .31), .08, 'metal_dark', 16); b.cyl((0, 0, .05), (0, 0, .25), .06, 'bio_glow', 16); fin('sample', b)
def growth():
    b = N(uv=.6); R = random.Random(5); b.grid(lambda u, v: (1.5 * u * C_(2 * pi * v) * (1 + .3 * S_(v * 31)), 1.5 * u * S_(2 * pi * v) * (1 + .3 * C_(v * 25)), .5 * (1 - u) ** .8 * (1 + .35 * S_(v * 19 + u * 14)) - .03), 9, 30, 'flesh', closed=True)
    for i in range(9):
        a = R.uniform(0, 6.28); p = Vector((.5 * C_(a), .5 * S_(a), .2)); r = R.uniform(.10, .18); d = Vector((C_(a) * .5, S_(a) * .5, 1))
        for k in range(9): q = p + d * .28; b.cyl(p, q, r, 'flesh', 8, r * .84, ch=.02); p = q; r *= .84; d = (d + Vector((R.uniform(-.6, .6), R.uniform(-.6, .6), R.uniform(-.55, .2)))).normalized()
    for i in range(8): a, d, s = R.uniform(0, 6.28), R.uniform(.3, 1.2), R.uniform(.12, .32); cx, cy = d * C_(a), d * S_(a); b.grid(lambda u, v: (cx + s * S_(pi * u) * C_(2 * pi * v), cy + s * S_(pi * u) * S_(2 * pi * v), .2 + s * 1.1 * (1 - C_(pi * u)) * .6), 7, 12, 'pustule', closed=True)
    fin('growth', b)
def turret(): b = N(uv=1.); [b.cyl((0, 0, .7), (.6 * C_(a), .6 * S_(a), 0), .035, 'metal_dark', 8) for a in (.5, 2.6, 4.7)]; b.cyl((0, 0, .65), (0, 0, .85), .14, 'metal_dark', 18); h = N('Head', 1.); h.box((0, 0, 1.02), (.34, .5, .3), 'mil_paint', .04, seg=2); [h.cyl((x * .07, .2, 1.02), (x * .07, .95, 1.02), .025, 'wpn_metal', 12) for x in (-1, 1)]; h.box((.26, -.05, .98), (.2, .3, .24), 'mil_paint', .02); h.cyl((0, .25, 1.13), (0, .28, 1.13), .04, 'lamp_red', 12); fin('turret', b, h)
def tent(): b = N(uv=.5); b.grid(lambda u, v: ((2.4 - 4.8 * v), -3 + 6 * u, max(0, 2.6 * (1 - abs(2 * v - 1) ** 1.25)) - .05 * S_(u * 4 * pi) ** 2), 12, 12, 'canvas'); [b.cyl((0, y, 0), (0, y, 2.62), .04, 'wood', 8) for y in (-2.9, 2.9)]; [b.path([(0, s * 3, 2.6), (0, s * 4.4, 0)], .01, 'black', 4) for s in (-1, 1)]; fin('tent', b)
def heli():
    b = N(uv=.4); G = 'mil_paint'; b.grid(lambda u, v: ((lambda w, h, z: (w * C_(2 * pi * v) * (1 if abs(C_(2 * pi * v)) < .7 else .97), -6.2 + 9.4 * u, z + h * S_(2 * pi * v)))(*(lambda t: (max(.02, 1.15 * min(1, ((1 - t) / .22)) ** .5 if t > .45 else .22 + .93 * max(0, (t - .18) / .27) ** 1.3 if t > .18 else .22), max(.02, 1.1 * min(1, ((1 - t) / .22)) ** .55 if t > .45 else .26 + .84 * max(0, (t - .18) / .27) ** 1.2 if t > .18 else .26), 1.75 if t > .45 else 2.05 - .3 * t / .45))(u))), 40, 24, G, closed=True); b.box((0, 0, 2.95), (1., 2.6, .6), G, .15, seg=3); b.cyl((0, 0, 3.1), (0, 0, 3.7), .12, 'metal_dark', 14); b.prof([(-6.4, 1.9), (-5.6, 1.9), (-6.2, 3.7), (-6.9, 3.7)], .14, G, .03); b.box((0, -5.7, 2.05), (2.6, .55, .07), G, .02); [b.box((x * 1.10, .3, 1.75), (.1, 1.6, 1.4), 'black', .04) for x in (-1, 1)]; [b.path([(x * 1.2, -1.2, .1), (x * 1.2, 2.3, .1), (x * 1.2, 2.6, .3)], .05, 'black', 8) for x in (-1, 1)]; [b.path([(x * .7, y, .9), (x * 1.2, y, .1)], .04, 'black', 8) for x in (-1, 1) for y in (-.7, 1.6)]; b.box((0, 2.72, 1.98), (1.5, .75, .7), 'window', .28, seg=4)
    r = N('Rotor', 1.); [r.box((0, 0, 3.7), (11.5, .32, .035), 'black', .01, (0, 0, a)) for a in (0, 90)]; r.cyl((0, 0, 3.62), (0, 0, 3.82), .2, 'metal_dark', 16); fin('heli', b, r)
def bunker(): b = N(uv=.35); b.prof([(-4, 0), (4, 0), (4, 2.6), (3.2, 3.4), (-3.2, 3.4), (-4, 2.6)], 10, 'panel', .08); b.box((0, 4.02, 1.25), (2.4, .1, 2.5), 'metal_door', .03); [b.box((x * 1.4, 4.15, 1.4), (.35, .4, 2.8), 'concrete', .04) for x in (-1, 1)]; b.box((0, 4.2, 2.85), (3.2, .5, .35), 'concrete', .04); [b.box((x * 3.4, 4.02, 1.9), (1.2, .08, .35), 'black', .01) for x in (-1, 1)]; b.box((0, 4.45, 2.62), (.4, .1, .12), 'lamp_warm', .02); b.cyl((3, 0, 3.3), (3, 0, 4.4), .25, 'corrug', 14); fin('bunker', b)
def warehouse():
    b = N(uv=.3); [b.box((x * 9, 0, 3), (.2, 24, 6), 'corrug', 0) for x in (-1, 1)]; [b.box((x * 6, s * 12, 3), (6.2, .2, 6), 'corrug', 0) for x in (-1, 1) for s in (-1, 1)]; [b.box((0, s * 12, 5.2), (6, .2, 1.6), 'corrug', 0) for s in (-1, 1)]; [b.box((x * 4.6, 0, 6.9), (9.5, 25, .12), 'corrug', 0, (0, x * 11, 0)) for x in (-1, 1)]; [b.prof([(-9, 6), (9, 6), (0, 7.8)], .2, 'corrug', 0, M=Matrix.Translation((0, s * 12, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z')) for s in (-1, 1)]
    for y in range(-10, 11, 5): [b.box((x * 8.7, y, 3), (.25, .25, 6), 'rust', .01) for x in (-1, 1)]; [b.box((x * 4.4, y, 6.5), (8.9, .2, .25), 'rust', .01, (0, x * 11, 0)) for x in (-1, 1)]; b.box((0, y, 5.9), (17.4, .12, .12), 'rust', 0)
    [b.box((x * 9.12, y, 4.6), (.05, 3, 1.), 'window', 0) for x in (-1, 1) for y in (-7, 0, 7)]; fin('warehouse', b)
def shopbuild():
    b = N(uv=.4); w, d, h = 10, 8, 3.6; b.box((0, -d / 2, h / 2), (w, .25, h), 'plaster', 0); [b.box((x * w / 2, 0, h / 2), (.25, d, h), 'plaster', 0) for x in (-1, 1)]; b.box((0, 0, h + .12), (w + .4, d + .4, .25), 'concrete', .03); b.box((0, 0, .02), (w, d, .05), 'labfloor', 0); [b.box((x * (w / 2 - .6), d / 2, h / 2), (1.2, .25, h), 'plaster', 0) for x in (-1, 1)]; b.box((0, d / 2, h - .35), (w, .25, .7), 'plaster', 0); b.box((-2.6, d / 2, .35), (2.4, .25, .7), 'plaster', 0); b.box((2.6, d / 2, .35), (2.4, .25, .7), 'plaster', 0); [b.box((x, d / 2, 1.8), (.08, .12, 2.3), 'frame', .01) for x in (-3.75, -1.4, 1.4, 3.75)]; b.box((0, d / 2 + .5, h - .75), (w * .9, 1.2, .06), 'med_red', .01, (-14, 0, 0)); b.box((0, d / 2 + .2, h + .5), (5, .15, .9), 'metal_dark', .03); fin('shopbuild', b)
ALL = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == '__main__' and v.__code__.co_argcount == 0 or k == 'sedan'}
def go(n): 
    reset()
    try: ALL[n]()
    except Exception as e: import traceback; print('FAIL', n, traceback.format_exc()[-600:], flush=True)
if __name__ == '__main__':
    with Pool(4) as p: p.map(go, sys.argv[1:] or list(ALL), 1)
