"""Двір, стіл і реквізит. Стільниця на z=0, камера дивиться в +Y, захід за столом.

1 одиниця ≈ 7 см. Земля на z=GROUND.
"""
import math
import random

import bpy
import bmesh  # лише після bpy
from mathutils import Vector

import common as C
import pig as P

GROUND = -7.5
GLASS_INNER = [(0.0, 0.16), (0.275, 0.175), (0.385, 0.98)]


def table():
    wood = C.noise_mat("wood", (0.20, 0.085, 0.03), (0.075, 0.03, 0.012), scale=2.2, rough=0.55,
                       bump=0.5, stretch=(0.25, 3.5, 3.5), coat=0.12, detail=9)
    y = -3.0
    for i, w in enumerate((1.15, 1.3, 1.05, 1.35, 1.15)):
        C.box("plank%d" % i, (13.0, w - 0.035, 0.34), wood, (0, y + w / 2, -0.171), bevel=0.05)
        y += w
    for x in (-5.6, 5.6):
        for yy in (-2.4, 2.4):
            C.box("leg", (0.6, 0.6, -GROUND - 0.3), wood, (x, yy, (GROUND - 0.3) / 2), bevel=0.06)


def glass():
    """Рюмка: повертає (pivot у центрі, меш горілки)."""
    g = C.mat("glass", (0.97, 0.99, 1.0), 0.015, trans=1.0, ior=1.47)
    root = C.empty("glass", (0, 0, 0.56))
    prof = [(0.001, 0.0), (0.29, 0.0), (0.325, 0.04), (0.345, 0.2), (0.44, 1.10), (0.432, 1.125),
            (0.412, 1.125), (0.40, 1.10), (0.295, 0.21), (0.25, 0.16), (0.001, 0.145)]
    C.lathe("glassbody", prof, g, n=16, loc=(0, 0, -0.56), parent=root)
    for p in root.children[0].data.polygons:
        p.use_smooth = False  # гранчаста рюмка: грані ловлять захід
    vm = C.mat("vodka", (0.98, 0.96, 0.86), 0.0, trans=1.0, ior=1.34)
    me = bpy.data.meshes.new("vodka")
    me.materials.append(vm)
    v = C.link(bpy.data.objects.new("vodka", me), root)
    v.location = (0, 0, -0.56)
    return root, me


def liquid(me, level, ripple=0.0, phase=0.0, n=48, rings=14):
    """level 0..1: наповнення; ripple: амплітуда кіл від копит."""
    me.clear_geometry()
    if level <= 0.01:
        return
    z0, top = 0.17, 0.17 + 0.76 * level
    r_top = C.lerp(0.268, 0.375, level * 0.95)
    verts, faces = [], []
    prof = [(0.001, z0 - 0.004), (0.265, z0)]
    prof += [(C.lerp(0.265, r_top, k / 4), C.lerp(z0, top, k / 4)) for k in range(1, 5)]
    for i in range(1, rings + 1):
        r = r_top * (1 - i / rings) + 0.001
        fade = math.sin(math.pi * min(i / rings, 1.0))
        prof.append((r, top + ripple * fade * math.sin(r * 48 - phase)))
    for r, z in prof:
        for k in range(n):
            a = 2 * math.pi * k / n
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for k in range(n):
            a, b = j * n + k, j * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    me.update()


def shtof():
    """Штоф самогону: pivot у точці хвату (z=1.1 від дна)."""
    g = C.mat("shtofglass", (0.55, 0.85, 0.62), 0.05, trans=1.0, ior=1.45)
    liq = C.mat("samohon", (0.93, 0.90, 0.72), 0.12, trans=1.0, ior=1.35)
    root = C.empty("shtof", (-1.75, 0.75, 1.1))
    prof = [(0.001, 0.02), (0.5, 0.0), (0.56, 0.08), (0.56, 1.9), (0.50, 2.15), (0.22, 2.45), (0.17, 2.55),
            (0.17, 3.0), (0.215, 3.03), (0.215, 3.14), (0.13, 3.16)]
    C.lathe("shtofbody", prof, g, loc=(0, 0, -1.1), parent=root)
    C.lathe("shtofliq", [(0.001, 0.09), (0.50, 0.09), (0.505, 1.55), (0.001, 1.55)], liq,
            loc=(0, 0, -1.1), parent=root)
    return root


def hand(parent):
    """Права рука господаря, що обхоплює штоф (у координатах штофа), і рукав вишиванки."""
    skin = C.noise_mat("manskin", (0.46, 0.21, 0.12), (0.36, 0.14, 0.08), scale=6, rough=0.55, bump=0.3, sss=0.3)
    root = C.empty("hand", (0, 0, 0), parent)
    parts = []

    def chain(pts, radii, step=0.05):
        for (a, b), (ra, rb) in zip(zip(pts, pts[1:]), zip(radii, radii[1:])):
            a, b = Vector(a), Vector(b)
            n = max(2, int((b - a).length / step))
            for i in range(n + 1):
                u = i / n
                r = C.lerp(ra, rb, u)
                parts.append((tuple(a.lerp(b, u)), (r, r, r)))

    def on(angle, z, r=0.70):
        a = math.radians(angle)
        return (r * math.cos(a), r * math.sin(a), z)

    for i, z in enumerate((0.42, 0.14, -0.14, -0.40)):  # вказівний..мізинець, спереду
        th = 0.135 - 0.008 * i
        end = 318 - 7 * i
        angs = [185, 215, 245, 275, end]
        chain([on(a, z - 0.02 * k, 0.56 + th * 0.95) for k, a in enumerate(angs)],
              [th * 1.08, th * 1.06, th * 0.98, th * 1.0, th * 0.82])
    chain([on(180, 0.2, 0.82), on(145, 0.42, 0.76), on(112, 0.55, 0.72), on(82, 0.6, 0.70)],
          [0.24, 0.17, 0.15, 0.115])  # великий палець позаду
    for z, r in ((0.36, 0.2), (0.1, 0.22), (-0.16, 0.21), (-0.36, 0.18)):
        chain([on(188, z, 0.76), (-1.15, -0.05, z * 0.55 - 0.02)], [r * 0.85, r])
    chain([(-1.1, -0.05, -0.02), (-1.75, 0.0, -0.1)], [0.36, 0.33])
    me = P._remesh("handmesh", parts, 0.035)
    C.obj("handmesh", me, skin, parent=root)

    linen = C.noise_mat("linen", (0.75, 0.70, 0.62), (0.62, 0.57, 0.50), scale=30, rough=0.85, bump=0.4)
    red = C.mat("red", (0.42, 0.012, 0.012), 0.8)
    black = C.mat("black", (0.008, 0.006, 0.006), 0.8)
    C.tube("sleeve", [(-1.62, 0, -0.1), (-2.3, 0.05, -0.2), (-3.4, 0.2, -0.45), (-5.0, 0.6, -0.9),
                      (-7.0, 1.0, -1.5)], [0.42, 0.52, 0.66, 0.74, 0.8], linen, n=24, parent=root)
    # вишивка: ромбики по манжеті
    for row, (x, r) in enumerate(((-1.72, 0.445), (-1.86, 0.462), (-2.0, 0.485))):
        for k in range(30):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / 30
            m = red if (row != 1 or k % 2) else black
            b = C.box("stitch", (0.085, 0.085, 0.022), m, (x, r * math.cos(a), r * math.sin(a) - 0.11),
                      parent=root)
            b.rotation_euler = (a - math.pi / 2, 0, math.radians(45))
    return root


def bread():
    crust = C.noise_mat("crust", (0.34, 0.13, 0.025), (0.16, 0.055, 0.012), scale=2.5, rough=0.62, bump=0.6)
    crumb = C.noise_mat("crumbm", (0.72, 0.55, 0.3), (0.55, 0.39, 0.2), scale=14, rough=0.9, bump=0.9)
    root = C.empty("bread")
    b = C.blob("loaf", (1.05, 0.9, 0.62), crust, (0, 0, 0.45), root, lumps=0.05, sub=5)
    for v in b.data.vertices:
        if v.co.z < -0.45:
            v.co.z = -0.45
    for x in (-0.4, 0.05, 0.5):  # надрізи
        c = C.blob("cut", (0.07, 0.5, 0.05), crumb, (x, 0, 1.03 - 0.12 * abs(x)), root, sub=3)
        c.rotation_euler = (0, math.radians(x * 30), math.radians(18))
    return root


def salo():
    fat = C.mat("fat", (0.85, 0.72, 0.58), 0.35, sss=0.6)
    meat = C.mat("meat", (0.45, 0.09, 0.07), 0.45, sss=0.3)
    rind = C.noise_mat("rind", (0.45, 0.2, 0.06), (0.3, 0.12, 0.03), scale=12, rough=0.45, bump=0.3)
    root = C.empty("salo")
    z = 0.0
    for h, m in ((0.07, rind), (0.17, fat), (0.055, meat), (0.11, fat), (0.04, meat), (0.08, fat)):
        C.box("layer", (1.25, 0.72, h), m, (0, 0, z + h / 2), root, bevel=0.018)
        z += h
    return root


def garlic():
    m = C.noise_mat("garlicm", (0.75, 0.66, 0.55), (0.50, 0.32, 0.36), scale=2.5, rough=0.55, stretch=(3, 3, 0.4))
    root = C.empty("garlic")
    C.lathe("g", [(0.001, 0), (0.18, 0.01), (0.33, 0.12), (0.34, 0.25), (0.25, 0.4), (0.11, 0.5), (0.05, 0.58),
                  (0.035, 0.75), (0.001, 0.76)], m, parent=root, ribs=7, rib_depth=0.1)
    return root


def onion():
    m = C.noise_mat("onionm", (0.5, 0.17, 0.035), (0.33, 0.09, 0.02), scale=2.0, rough=0.3, stretch=(3.5, 3.5, 0.3))
    root = C.empty("onion")
    C.lathe("o", [(0.001, 0), (0.22, 0.02), (0.44, 0.22), (0.46, 0.42), (0.34, 0.66), (0.1, 0.78), (0.045, 0.9),
                  (0.02, 1.04), (0.001, 1.05)], m, parent=root, wobble=0.03)
    return root


def cucumbers():
    m = C.noise_mat("cuc", (0.09, 0.17, 0.022), (0.17, 0.25, 0.04), scale=6, rough=0.28, bump=0.7, coat=0.4)
    root = C.empty("cucumbers")
    for i, (x, y, a, z) in enumerate(((0, 0, 0.2, 0.2), (0.15, -0.38, -0.25, 0.2), (0.05, -0.17, 0.05, 0.5))):
        pts = [(x + math.cos(a) * u, y + math.sin(a) * u, z + 0.07 * (u * u)) for u in
               [-0.65, -0.57, -0.35, -0.1, 0.15, 0.4, 0.57, 0.65]]
        C.tube("c%d" % i, pts, [0.05, 0.13, 0.19, 0.2, 0.2, 0.18, 0.12, 0.04], m, n=18, parent=root)
    return root


def knife():
    steel = C.mat("steel", (0.6, 0.6, 0.62), 0.18, metal=1.0)
    handle = C.noise_mat("khandle", (0.12, 0.045, 0.015), (0.05, 0.018, 0.008), scale=5, rough=0.4)
    root = C.empty("knife")  # (0,0,0) = де лезо входить у стіл
    me = bpy.data.meshes.new("blade")
    outline = [(-0.02, -0.28), (0.13, 0.05), (0.19, 0.45), (0.19, 1.05), (-0.15, 1.05), (-0.15, 0.4)]
    verts = [(x, -0.018, z) for x, z in outline] + [(x, 0.018, z) for x, z in outline]
    n = len(outline)
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me.from_pydata(verts, [], faces)
    C.obj("blade", me, steel, parent=root, smooth_shade=False)
    C.box("grip", (0.34, 0.17, 0.95), handle, (0.02, 0, 1.52), root, bevel=0.07)
    return root


def sausage():
    """Кільце домашньої ковбаси (6 кусків)."""
    m = C.noise_mat("saus", (0.30, 0.055, 0.02), (0.17, 0.028, 0.012), scale=7, rough=0.26, bump=0.45, coat=0.5,
                    sss=0.2)
    string = C.mat("string", (0.55, 0.45, 0.3), 0.8)
    root = C.empty("sausage")
    n = 6
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + 0.06, 2 * math.pi * (i + 1) / n - 0.06
        pts, rad = [], []
        for k in range(11):
            u = k / 10
            a = C.lerp(a0, a1, u)
            pts.append((0.78 * math.cos(a), 0.62 * math.sin(a), 0.19 + 0.02 * math.sin(i * 2)))
            rad.append(0.06 + 0.13 * min(1.0, math.sin(math.pi * u) * 2.6) ** 0.6)
        C.tube("link%d" % i, pts, rad, m, n=14, parent=root)
        a = 2 * math.pi * i / n
        C.blob("knot", (0.07, 0.07, 0.07), string, (0.78 * math.cos(a), 0.62 * math.sin(a), 0.19), root, sub=2)
    return root


def kerosene():
    brass = C.mat("brass", (0.55, 0.35, 0.09), 0.25, metal=1.0)
    chim = C.mat("chim", (1, 0.97, 0.9), 0.02, trans=1.0, ior=1.1)
    root = C.empty("kerosene")
    C.lathe("base", [(0.001, 0), (0.55, 0), (0.55, 0.1), (0.2, 0.28), (0.42, 0.55), (0.44, 0.75), (0.2, 0.92),
                     (0.24, 1.05), (0.001, 1.06)], brass, parent=root)
    C.lathe("chimney", [(0.22, 1.05), (0.36, 1.35), (0.34, 1.6), (0.17, 2.0), (0.18, 2.5)], chim, parent=root)
    flame = C.mat("flame", (1, 0.4, 0.05), 0.5, emit=(1.0, 0.42, 0.08), strength=0.0)
    C.blob("flame", (0.085, 0.085, 0.25), flame, (0, 0, 1.38), root, sub=3)
    return root, flame


def garland():
    """Гірлянда над двором: список матеріалів лампочок (по черзі вмикаються)."""
    wire = C.mat("wire", (0.01, 0.01, 0.01), 0.8)
    bulbs = []
    for row, (y, z, x0, x1, sag) in enumerate(((9.0, 4.6, -11, 11, 1.5), (13.0, 6.6, -14, 12, 1.9))):
        pts = []
        for i in range(33):
            u = i / 32
            x = C.lerp(x0, x1, u)
            pts.append((x, y, z - sag * math.sin(math.pi * ((u * 2) % 1.0))))
        C.tube("wire%d" % row, pts, [0.015] * 33, wire, n=5)
        for i in range(1, 32, 2):
            col = ((1.0, 0.55, 0.18), (1.0, 0.33, 0.08), (1.0, 0.7, 0.3))[(i // 2 + row) % 3]
            m = C.mat("bulb%d_%d" % (row, i), col, 0.3, emit=col, strength=0.0)
            p = pts[i]
            C.blob("bulb", (0.09, 0.09, 0.12), m, (p[0], p[1], p[2] - 0.14), sub=2)
            bulbs.append(m)
    return bulbs


def _clump(name, m, blades, height, spread, seed):
    rnd = random.Random(seed)
    verts, faces = [], []
    for _ in range(blades):
        x, y = rnd.uniform(-spread, spread), rnd.uniform(-spread, spread)
        a = rnd.uniform(0, 6.28)
        h = height * rnd.uniform(0.55, 1.1)
        w = 0.05 * rnd.uniform(0.7, 1.4)
        lean = rnd.uniform(0.1, 0.45) * h
        side = Vector((-math.sin(a), math.cos(a), 0)) * w
        fwd = Vector((math.cos(a), math.sin(a), 0))
        base = len(verts)
        for k in range(5):
            u = k / 4
            p = Vector((x, y, h * (u - 0.18 * u * u * u))) + fwd * lean * u * u
            s = side * (1 - u ** 2 * 0.95)
            verts += [p - s, p + s]
        faces += [(base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2) for k in range(4)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return me


def grass(name, count, xr, yr, height, seed, z=GROUND, blades=26, spread=0.5):
    """Інстанси кущиків трави в прямокутнику."""
    rnd = random.Random(seed)
    cols = ((0.085, 0.16, 0.022), (0.16, 0.21, 0.035), (0.28, 0.24, 0.05))
    meshes = [_clump(name + str(i), C.mat(name + "m%d" % i, c, 0.6), blades, height, spread, seed + i)
              for i, c in enumerate(cols)]
    for _ in range(count):
        o = bpy.data.objects.new(name, rnd.choice(meshes))
        o.location = (rnd.uniform(*xr), rnd.uniform(*yr), z)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        s = rnd.uniform(0.75, 1.2)
        o.scale = (s, s, s)
        C.link(o)


def backdrop():
    """Хата, дерева, тин, соняхи, далеке поле."""
    soil = C.noise_mat("soil", (0.05, 0.035, 0.012), (0.03, 0.05, 0.012), scale=0.25, rough=0.95, bump=0.6)
    C.box("ground", (500, 500, 1), soil, (0, 0, GROUND - 0.5))
    white = C.noise_mat("whitewash", (0.62, 0.55, 0.45), (0.5, 0.44, 0.36), scale=2, rough=0.9, bump=0.2)
    thatch = C.noise_mat("thatch", (0.17, 0.1, 0.03), (0.07, 0.04, 0.012), scale=3, rough=0.95, bump=1.0,
                         stretch=(6, 1, 1))
    frame = C.mat("frame", (0.015, 0.09, 0.2), 0.6)
    window = C.mat("window", (1, 0.6, 0.2), 0.4, emit=(1.0, 0.55, 0.16), strength=5)
    hx, hy = 13.0, 30.0
    C.box("hata", (13, 7, 7.5), white, (hx, hy, GROUND + 3.75), bevel=0.2)
    me = bpy.data.meshes.new("roof")
    v = [(-7.8, -4.6, 0), (7.8, -4.6, 0), (7.8, 4.6, 0), (-7.8, 4.6, 0), (-4.6, 0, 5.2), (4.6, 0, 5.2)]
    me.from_pydata(v, [], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    C.obj("roof", me, thatch, (hx, hy, GROUND + 7.3), smooth_shade=False)
    for x in (-3.6, 3.4):
        C.box("wframe", (1.9, 0.2, 2.1), frame, (hx + x, hy - 3.55, GROUND + 4.3))
        C.box("wglass", (1.5, 0.2, 1.7), window, (hx + x, hy - 3.6, GROUND + 4.3))
        C.box("wbar", (0.14, 0.2, 1.7), frame, (hx + x, hy - 3.65, GROUND + 4.3))
        C.box("wbar2", (1.5, 0.2, 0.14), frame, (hx + x, hy - 3.65, GROUND + 4.3))

    leaves = [C.noise_mat("leaf%d" % i, c, (c[0] * 0.4, c[1] * 0.4, c[2] * 0.4), scale=6, rough=0.9, bump=1.0)
              for i, c in enumerate(((0.025, 0.065, 0.015), (0.05, 0.08, 0.012)))]
    for m in leaves:  # вечірній серпанок на далеких кронах
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (0.5, 0.2, 0.22, 1)
        b.inputs["Emission Strength"].default_value = 0.045
    trunk = C.mat("trunk", (0.04, 0.025, 0.012), 0.9)
    rnd = random.Random(4)
    for x, y, h in ((-16, 40, 13), (-27, 52, 16), (4, 70, 9), (-6, 46, 8), (20, 60, 11), (31, 45, 15), (-7, 85, 11), (45, 70, 18),
                    (-45, 65, 15), (-42, 24, 12), (-55, -2, 14), (-60, 34, 17), (24, 90, 14)):
        C.tube("trunk", [(x, y, GROUND), (x + 0.3, y, GROUND + h * 0.55)], [0.8, 0.4], trunk)
        for _ in range(34):
            r = h * rnd.uniform(0.06, 0.16)
            C.blob("crown", (r, r, r * 0.85), rnd.choice(leaves),
                   (x + rnd.uniform(-0.36, 0.36) * h, y + rnd.uniform(-2, 2),
                    GROUND + h * rnd.uniform(0.48, 0.92)), lumps=0.45, lscale=3.5, sub=4)

    # тин
    stick = C.noise_mat("stick", (0.13, 0.08, 0.035), (0.06, 0.035, 0.015), scale=5, rough=0.9)
    y = 17.0
    posts = [-13 + i * 1.3 for i in range(21)]
    for x in posts:
        C.tube("post", [(x, y, GROUND), (x, y, GROUND + 4.4 + rnd.uniform(-0.3, 0.3))], [0.15, 0.12], stick, n=7)
    for k in range(10):
        z = GROUND + 0.5 + k * 0.36
        pts = [(x, y + (0.18 if (i + k) % 2 else -0.18), z + rnd.uniform(-0.04, 0.04))
               for i, x in enumerate(posts)]
        C.tube("weave", pts, [0.09] * len(pts), stick, n=6)
    clay = C.noise_mat("clay", (0.3, 0.09, 0.03), (0.2, 0.055, 0.02), scale=4, rough=0.45)
    for i in (3, 9, 16):
        C.lathe("pot", [(0.001, 0), (0.35, 0), (0.62, 0.45), (0.55, 0.85), (0.28, 1.0), (0.36, 1.15)], clay,
                loc=(posts[i], y, GROUND + 4.2))

    # соняхи
    petal = C.mat("petal", (0.9, 0.45, 0.0), 0.55, sss=0.2)
    core = C.noise_mat("core", (0.07, 0.03, 0.006), (0.02, 0.01, 0.003), scale=25, rough=0.9, bump=1.0)
    stem = C.mat("stem", (0.06, 0.13, 0.02), 0.8)
    for x, h in ((-6.0, 7.2), (-4.7, 6.2), (-7.6, 6.6), (6.2, 6.8), (8.0, 6.0)):
        top = Vector((x, 15.6, GROUND + h))
        C.tube("sstem", [(x, 16, GROUND), (x + 0.15, 15.9, GROUND + h * 0.6), top], [0.13, 0.11, 0.09], stem, n=7)
        head = C.empty("sun_head", top)
        head.rotation_euler = (math.radians(78), 0, rnd.uniform(-0.3, 0.3))
        C.blob("score", (0.55, 0.55, 0.16), core, (0, 0, 0.05), head, sub=3)
        for k in range(18):
            a = 2 * math.pi * k / 18
            pt = C.blob("petal", (0.42, 0.14, 0.035), petal, (0.82 * math.cos(a), 0.82 * math.sin(a), 0), head, sub=2)
            pt.rotation_euler = (0, 0, a)
    grass("yardgrass", 420, (-12, 12), (4.5, 16.5), 1.5, 11)
    grass("meadow", 500, (-40, 40), (18, 75), 1.8, 21, blades=18, spread=0.9)
