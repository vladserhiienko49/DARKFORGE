"""Кабанчик: єдиний дизайн для всіх сцен.

Система координат голови: морда дивиться в -Y, верх +Z. Прикмети: темна пляма
навколо лівого ока (на +X), надріз на правому вусі (на -X), хвіст-пружинка.
"""
import math

import bpy
import bmesh  # лише після bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import common as C

SKIN = (0.55, 0.22, 0.15)
SKIN_DARK = (0.09, 0.038, 0.022)
FUR = (0.62, 0.27, 0.09)


def _skin_mat():
    """Шкіра з темною плямою навколо лівого ока."""
    m = C.noise_mat("pig_skin", SKIN, (0.47, 0.17, 0.11), scale=3.0, rough=0.55, bump=0.25, sss=0.35)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    base = b.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeTexCoord")
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (0.55, -0.68, 0.36)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.5
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.5
    add.inputs[2].default_value = -0.25
    tot = nt.nodes.new("ShaderNodeMath")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.42
    mr.inputs["From Max"].default_value = 0.52
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (*SKIN_DARK, 1)
    nt.links.new(geo.outputs["Object"], dist.inputs[0])
    nt.links.new(geo.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], add.inputs[0])
    nt.links.new(dist.outputs["Value"], tot.inputs[0])
    nt.links.new(add.outputs[0], tot.inputs[1])
    nt.links.new(tot.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], mix.inputs["Factor"])
    nt.links.new(base, mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def _remesh(name, parts, voxel, iterations=8):
    """Злиття еліпсоїдів (центр, радіуси) в одну гладку поверхню."""
    bm = bmesh.new()
    for c, r in parts:
        res = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        for v in res["verts"]:
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    tmp = C.link(bpy.data.objects.new(name + "_tmp", me))
    md = tmp.modifiers.new("r", "REMESH")
    md.mode = "VOXEL"
    md.voxel_size = voxel
    sm = tmp.modifiers.new("s", "SMOOTH")
    sm.iterations = iterations
    sm.factor = 0.7
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    out.materials.clear()
    return out


def _cap(name, m, parent, cut):
    """Повіка: частина оболонки навколо ока вище (cut>0) або нижче (cut<0) зрізу."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    drop = [v for v in bm.verts if (v.co.z < cut if cut > 0 else v.co.z > cut)]
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.172, v.co.y * 0.152, v.co.z * 0.172))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = C.obj(name, me, m, parent=parent)
    sol = ob.modifiers.new("t", "SOLIDIFY")
    sol.thickness = 0.022
    sol.offset = 1
    return ob


def _ear(name, side, skin, hair, parent):
    """Вухо-трикутник, трохи загнуте вперед; праве (-X) з надрізом."""
    nu, nv = 14, 12
    verts, faces = [], []
    for i in range(nu + 1):
        u = i / nu  # основа -> кінчик
        w = 0.55 * (1 - u) ** 0.65 * (1 + 0.45 * math.sin(math.pi * u))
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            ww = w
            if side < 0 and v > 0.3 and 0.45 < u < 0.68:
                ww *= 0.5 + 2.2 * abs(u - 0.565)  # надріз
            x = v * ww
            y = -0.42 * u * u + 0.2 * v * v * (1 - u)
            z = 1.15 * u - 0.12 * u * u
            verts.append((x, y, z))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + 1, a + nv + 2, a + nv + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(skin)
    for p in me.polygons:
        p.use_smooth = True
    inner = C.noise_mat(name + "_in", (0.38, 0.13, 0.11), (0.22, 0.075, 0.055), scale=4, rough=0.6, sss=0.25)
    me.materials.append(inner)
    for p in me.polygons:
        cj = p.index % nv
        if 1 <= cj < nv - 1 and p.index < (nu - 1) * nv:
            p.material_index = 1
    ob = C.link(bpy.data.objects.new(name, me), parent)
    sol = ob.modifiers.new("t", "SOLIDIFY")
    sol.thickness = 0.07
    sol.offset = 0
    sub = ob.modifiers.new("s", "SUBSURF")
    sub.levels = sub.render_levels = 1
    C.fur(name + "_fur", me, 2600, 0.11, 0.0035, hair, (0, 0, 1), parent=ob, seed=5 if side > 0 else 6)
    return ob


class PigHead:
    def __init__(self, name="pig", fur_count=26000):
        skin = _skin_mat()
        hair = C.hair_mat("pig_hair", FUR, 0.3)
        nose = C.noise_mat("pig_nose", (0.72, 0.27, 0.24), (0.6, 0.19, 0.18), scale=9, rough=0.38,
                           bump=0.45, sss=0.5, coat=0.25)
        dark = C.mat("nostril", (0.05, 0.008, 0.008), 0.6)
        eye = C.mat("eye", (0.012, 0.006, 0.003), 0.04, coat=1.0)
        glint = C.mat("glint", (1, 1, 1), 0.2, emit=(1.0, 0.85, 0.6), strength=4)
        lid = C.noise_mat("lid", (0.33, 0.12, 0.08), (0.26, 0.09, 0.06), scale=8, rough=0.6, sss=0.2)

        self.root = C.empty(name)
        me = _remesh(name + "_head", [
            ((0, 0.10, 0.12), (0.95, 0.90, 0.92)),        # череп
            ((0, -0.62, -0.20), (0.58, 0.62, 0.50)),      # морда
            ((0, -1.02, -0.22), (0.45, 0.35, 0.39)),      # перенісся
            ((0.44, -0.30, -0.30), (0.50, 0.55, 0.44)),   # щоки
            ((-0.44, -0.30, -0.30), (0.50, 0.55, 0.44)),
            ((0, -0.45, -0.55), (0.46, 0.60, 0.30)),      # щелепа
            ((0, 0.75, -0.15), (0.90, 0.85, 0.92)),       # шия
        ], 0.045)
        me.materials.append(skin)
        for p in me.polygons:
            p.use_smooth = True
        self.head = C.link(bpy.data.objects.new(name + "_headob", me), self.root)

        def flen(p):
            near_nose = C.clamp((p.y + 1.25) / 0.9)
            mane = 1.9 if (p.z > 0.7 and abs(p.x) < 0.3) else 1.0
            return (0.035 + 0.11 * near_nose) * mane

        C.fur(name + "_fur", me, fur_count, flen, 0.0038, hair, (0, 1, -0.35), parent=self.root,
              mask=lambda p: p.y > -1.22 and (Vector((abs(p.x), p.y, p.z)) - Vector((0.5, -0.66, 0.3))).length > 0.2)

        # п'ятак
        self.snout = C.empty(name + "_snout", (0, -1.33, -0.22), self.root)
        prof = [(0.001, -0.02), (0.34, -0.02), (0.43, 0.02), (0.47, 0.09), (0.45, 0.17), (0.40, 0.34), (0.30, 0.5)]
        disc = C.lathe(name + "_disc", prof, nose, n=48, parent=self.snout)
        disc.rotation_euler = (math.radians(-90), 0, 0)
        disc.scale = (1.08, 0.92, 1)
        for s in (-1, 1):
            n = C.blob(name + "_nostril", (0.085, 0.045, 0.135), dark, (s * 0.165, -0.005, 0.0), self.snout, sub=3)
            n.rotation_euler = (0, math.radians(s * 18), 0)
            C.tube(name + "_rim", [(s * 0.165 + 0.1 * math.cos(a) * s, -0.02, 0.15 * math.sin(a))
                                   for a in [i * math.pi / 8 for i in range(17)]],
                   [0.022] * 17, nose, n=8, parent=self.snout)

        # очі та повіки (повіки: сферичні шапки, що ковзають по оку)
        self.eyes, self.lids = [], []
        for s in (-1, 1):
            e = C.empty(name + "_eye", (s * 0.50, -0.68, 0.30), self.root)
            e.rotation_euler = (0, 0, math.radians(s * 24))
            C.blob(name + "_ball", (0.15, 0.13, 0.15), eye, (0, 0, 0), e, sub=4)
            C.blob(name + "_glint", (0.028, 0.014, 0.028), glint, (-0.045, -0.128, 0.055), e, sub=2)
            C.blob(name + "_glint2", (0.012, 0.008, 0.012), glint, (0.045, -0.127, -0.035), e, sub=2)
            up = _cap(name + "_lidu", lid, e, 0.72)
            lo = _cap(name + "_lidl", lid, e, -0.76)
            up.rotation_euler = (math.radians(3), math.radians(-s * 10), 0)
            self.eyes.append(e)
            self.lids.append(up)

        # рот: лежить на поверхні морди, кутики вгору (усмішка)
        bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons])
        for s in (-1, 1):
            guide = [(0.02, -1.20, -0.62), (0.20, -1.14, -0.67), (0.38, -0.98, -0.66), (0.52, -0.82, -0.58),
                     (0.62, -0.70, -0.44)]
            pts = []
            for p, _ in zip(*_spline([Vector((s * x, y, z)) for x, y, z in guide], [1] * 5, 5)):
                co, nrm, _i, _d = bvh.find_nearest(p)
                pts.append(co + nrm * 0.006)
            rad = [0.012 + 0.012 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(len(pts))]
            C.tube(name + "_mouth", pts, rad, lid, n=8, parent=self.root)

        self.ears = []
        for s in (-1, 1):
            pivot = C.empty(name + "_earp", (s * 0.58, 0.08, 0.78), self.root)
            _ear(name + "_ear%d" % (s > 0), s, skin, hair, pivot)
            self.ears.append(pivot)
        self.set_ears(0.0, 0.0)

    def set_ears(self, left_flap, right_flap):
        for s, pivot, f in zip((-1, 1), self.ears, (right_flap, left_flap)):
            pivot.rotation_euler = (math.radians(-6) + f * 0.6, math.radians(s * 38) + s * f * 0.25,
                                    math.radians(s * 12))

    def set_snout(self, sniff=0.0):
        """sniff -1..1: п'ятак ворушиться."""
        self.snout.location = (0, -1.33 - 0.05 * max(sniff, 0), -0.22 + 0.04 * sniff)
        self.snout.scale = (1 + 0.07 * sniff, 1, 1 + 0.09 * sniff)

    def blink(self, k):
        for lid in self.lids:
            lid.rotation_euler.x = math.radians(3 + 75 * k)


class Tail:
    """Хвіст-пружинка з китичкою."""

    def __init__(self, name="tail", hump=True):
        self.skin = C.noise_mat(name + "_m", (0.62, 0.24, 0.17), (0.48, 0.17, 0.11), scale=5, rough=0.5, sss=0.4)
        self.hair = C.hair_mat(name + "_h", FUR, 0.3)
        self.root = C.empty(name)
        self.pts, self.rad = self._shape(0.0)
        self.ob = C.tube(name + "_t", self.pts, self.rad, self.skin, n=12, parent=self.root)
        tip = bpy.data.meshes.new(name + "_tip")
        C.update_tube(tip, [(0, 0, 0), (0, 0, 0.08), (0, 0, 0.14)], [0.07, 0.08, 0.03], 8)
        self.tip = C.link(bpy.data.objects.new(name + "_tipob", tip), self.root)
        tip.materials.append(self.skin)
        C.fur(name + "_tuft", tip, 380, 0.42, 0.006, self.hair, (0, 0, 1), parent=self.tip, jitter=0.45, lift=0.15)
        self.tip.location = self.pts[-1]
        C.fur(name + "_fur", self.ob.data, 2200, 0.09, 0.004, self.hair, (0, 0, 1), parent=self.root, seed=9)
        if hump:  # у вступі: лише натяк на спину над травою
            back = C.blob(name + "_back", (0.42, 0.75, 0.36), self.skin, (0, -0.25, -0.42), self.root, sub=5)
            C.fur(name + "_backfur", back.data, 4200, 0.13, 0.0045, self.hair, (0, -1, 0), parent=back, seed=11)

    @staticmethod
    def _shape(phase):
        pts, rad = [], []
        n = 60
        for i in range(n):
            u = i / (n - 1)
            a = u * 2 * math.pi * 2.3 + phase
            r = 0.40 * math.sin(math.pi * min(u * 1.15, 1.0)) ** 0.6 * (1 - 0.35 * u)
            pts.append((r * math.sin(a), 0.22 * u, u * 1.2 + r * math.cos(a) - 0.4 * C.clamp(u * 8)))
            rad.append(0.17 * (1 - u) + 0.045)
        return pts, rad


class Pig:
    """Цілий кабанчик. Голова та сама, що у вступі; лапи з суглобами для ходи й бігу.

    Земля під копитами: z = FLOOR відносно root.
    """
    FLOOR = -2.42
    # (ім'я, x, стегно/плече, коліно, скакальний суглоб) у координатах (y, z)
    LEGS = (("fl", 0.66, (1.25, -0.85), (1.12, -1.62), (1.18, -2.15)),
            ("fr", -0.66, (1.25, -0.85), (1.12, -1.62), (1.18, -2.15)),
            ("bl", 0.72, (3.05, -0.75), (2.82, -1.52), (3.22, -1.98)),
            ("br", -0.72, (3.05, -0.75), (2.82, -1.52), (3.22, -1.98)))

    def __init__(self, name="pig"):
        self.root = C.empty(name + "_root")
        self.head = PigHead(name)
        self.head.root.parent = self.root
        skin = C.noise_mat(name + "_bodyskin", SKIN, (0.47, 0.17, 0.11), scale=2.0, rough=0.55, bump=0.25, sss=0.35)
        hair = C.hair_mat(name + "_bodyhair", FUR, 0.3)
        mane = C.hair_mat(name + "_mane", (0.11, 0.045, 0.02), 0.35)
        hoof = C.noise_mat(name + "_hoof", (0.07, 0.035, 0.022), (0.03, 0.016, 0.01), scale=9, rough=0.3, coat=0.4)

        me = _remesh(name + "_body", [
            ((0, 0.85, -0.22), (0.86, 0.80, 0.86)),   # шия
            ((0, 1.45, -0.35), (1.08, 0.95, 1.08)),   # плечі
            ((0, 1.85, -0.45), (1.11, 0.95, 1.07)),
            ((0, 2.60, -0.43), (1.10, 0.95, 1.04)),
            ((0, 2.20, -0.50), (1.14, 1.20, 1.04)),   # тулуб і черевце
            ((0, 2.98, -0.34), (1.07, 0.95, 1.02)),   # зад
        ], 0.06, iterations=40)
        me.materials.append(skin)
        for p in me.polygons:
            p.use_smooth = True
        self.body = C.link(bpy.data.objects.new(name + "_bodyob", me), self.root)

        def stripe(p):
            return abs(p.x) < 0.24 and p.z > 0.3

        C.fur(name + "_bodyfur", me, 30000, 0.15, 0.0042, hair, (0, 1, -0.45), parent=self.root, seed=21,
              mask=lambda p: not stripe(p))
        C.fur(name + "_stripe", me, 3200, 0.27, 0.0055, mane, (0, 1, -0.1), parent=self.root, seed=22,
              mask=stripe, lift=0.6)
        C.fur(name + "_headstripe", self.head.head.data, 900, 0.26, 0.0055, mane, (0, 1, -0.1),
              parent=self.head.root, seed=23, mask=lambda p: abs(p.x) < 0.2 and p.z > 0.72, lift=0.6)

        self.legs = {}
        self._leg_mats = (skin, hair, hoof)
        self._name = name
        for key, x, hip, knee, hock in self.LEGS:
            hind = key[0] == "b"
            ankle = (x, hock[0] - (0.10 if hind else 0.02), self.FLOOR + 0.22)
            self.pose_leg(key, [(x * 0.45, hip[0], hip[1] + 0.05), (x * 0.98, hip[0], hip[1] - 0.2),
                                (x, knee[0], knee[1]), (x, hock[0], hock[1]), ankle])

        self.tail = Tail(name + "_tail", hump=False)
        self.tail.root.parent = self.root
        self.tail.root.location = (0, 3.90, -0.05)
        self.tail.root.scale = (0.62, 0.62, 0.62)

    def pose_leg(self, key, joints):
        """Лапа одним суцільним мешем по суглобах [верх, стегно, коліно, скакальний, копито].

        Виклик щокадру з новими точками дає крок і біг; шерсть іде за поверхнею.
        """
        skin, hair, hoof = self._leg_mats
        name = self._name + "_" + key
        hind = key[0] == "b"
        radii = [0.28, 0.45, 0.27, 0.19, 0.155] if hind else [0.24, 0.38, 0.26, 0.19, 0.155]
        pts, rad = _spline([Vector(p) for p in joints], radii, 7)
        if key not in self.legs:
            tube = C.tube(name + "_leg", pts, rad, skin, n=22, parent=self.root)
            foot = C.empty(name + "_foot", parent=self.root)
            for s in (-1, 1):  # роздвоєне копито
                h = C.lathe(name + "_h", [(0.001, -0.22), (0.115, -0.22), (0.125, -0.16), (0.095, 0.0),
                                          (0.06, 0.07), (0.001, 0.08)], hoof, n=20, parent=foot)
                h.location = (s * 0.082, -0.04, 0)
                h.scale = (0.85, 1.3, 1.0)
            self.legs[key] = {"tube": tube, "foot": foot, "fur": None}
        leg = self.legs[key]
        C.update_tube(leg["tube"].data, pts, rad, 22)
        leg["foot"].location = joints[-1]
        if leg["fur"]:
            curves = leg["fur"].data
            bpy.data.objects.remove(leg["fur"])
            bpy.data.hair_curves.remove(curves)
        leg["fur"] = C.fur(name + "_fur", leg["tube"].data, 3400, 0.10, 0.0036, hair, (0, 0, -1),
                           parent=self.root, seed=31, lift=0.3, mask=lambda p: p.z > self.FLOOR + 0.3)


def _spline(points, radii, steps):
    """Catmull-Rom через суглоби: (точки, радіуси)."""
    out, rad = [], []
    n = len(points)
    for i in range(n - 1):
        p0, p1 = points[max(i - 1, 0)], points[i]
        p2, p3 = points[i + 1], points[min(i + 2, n - 1)]
        for k in range(steps):
            u = k / steps
            out.append(0.5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                              + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
            rad.append(C.lerp(radii[i], radii[i + 1], u))
    out.append(points[-1])
    rad.append(radii[-1])
    return out, rad
