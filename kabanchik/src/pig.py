"""Кабанчик: єдиний дизайн для всіх сцен.

Система координат голови: морда дивиться в -Y, верх +Z. Прикмети: темна пляма
навколо лівого ока (на +X), надріз на правому вусі (на -X), хвіст-пружинка.
"""
import math

import bpy
import bmesh  # лише після bpy
from mathutils import Vector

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


def _remesh(name, parts, voxel):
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
    sm.iterations = 8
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
    inner = C.noise_mat(name + "_in", (0.45, 0.13, 0.11), (0.28, 0.08, 0.06), scale=4, rough=0.55, sss=0.5)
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
            up = _cap(name + "_lidu", lid, e, 0.55)
            lo = _cap(name + "_lidl", lid, e, -0.68)
            up.rotation_euler = (math.radians(12), math.radians(-s * 8), 0)
            self.eyes.append(e)
            self.lids.append(up)

        # рот
        for s in (-1, 1):
            C.tube(name + "_mouth", [(s * x, y, z) for x, y, z in
                                     ((0.02, -1.20, -0.66), (0.25, -1.08, -0.70), (0.46, -0.86, -0.64),
                                      (0.60, -0.68, -0.52))],
                   [0.006, 0.014, 0.012, 0.004], lid, n=8, parent=self.root)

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
            lid.rotation_euler.x = math.radians(12 + 62 * k)


class Tail:
    """Хвіст-пружинка з китичкою."""

    def __init__(self, name="tail"):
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
        hump = C.blob(name + "_back", (0.42, 0.75, 0.36), self.skin, (0, -0.25, -0.42), self.root, sub=5)
        C.fur(name + "_backfur", hump.data, 4200, 0.13, 0.0045, self.hair, (0, -1, 0), parent=hump, seed=11)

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
