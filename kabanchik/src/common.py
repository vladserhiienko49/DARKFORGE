"""Спільні матеріали, меші та анімаційні функції для кліпу «Кабанчик» (bpy)."""
import math
import random

import bpy
import bmesh  # лише після bpy
from mathutils import Matrix, Vector, noise

BEAT = 0.4001
FPS = 30


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


# ---------- математика ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def ramp(t, a, b):
    """0 до a, 1 після b, плавно."""
    return smooth((t - a) / (b - a)) if b > a else float(t >= a)


def impulse(t, at, decay=9.0, freq=0.0):
    """Затухаючий поштовх, що починається в момент at."""
    d = t - at
    if d < 0:
        return 0.0
    return math.exp(-decay * d) * (math.cos(2 * math.pi * freq * d) if freq else 1.0)


def path(t, keys):
    """Монотонна крива по ключах [(час, (x, y, z)), ...]: плавно і без перельотів."""
    if t <= keys[0][0]:
        return Vector(keys[0][1])
    if t >= keys[-1][0]:
        return Vector(keys[-1][1])
    i = max(k for k in range(len(keys)) if keys[k][0] <= t)
    t0, t1 = keys[i][0], keys[i + 1][0]
    h = t1 - t0
    u = (t - t0) / h

    def slope(j, c):
        return (keys[j + 1][1][c] - keys[j][1][c]) / (keys[j + 1][0] - keys[j][0])

    def tangent(j, c):
        if j == 0 or j == len(keys) - 1:
            return 0.0
        a, b = slope(j - 1, c), slope(j, c)
        return 2 * a * b / (a + b) if a * b > 0 else 0.0

    u2, u3 = u * u, u * u * u
    return Vector([keys[i][1][c] * (2 * u3 - 3 * u2 + 1) + tangent(i, c) * h * (u3 - 2 * u2 + u)
                   + keys[i + 1][1][c] * (-2 * u3 + 3 * u2) + tangent(i + 1, c) * h * (u3 - u2)
                   for c in range(3)])


# ---------- матеріали ----------
def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, trans=0.0, ior=1.45, metal=0.0,
        emit=None, strength=0.0, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Scale"].default_value = 0.12
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def noise_mat(name, c1, c2, scale=4.0, rough=0.7, bump=0.0, stretch=(1, 1, 1), sss=0.0, coat=0.0,
              detail=6.0):
    """Двоколірний процедурний матеріал із шумом (дерево, хліб, шкіра...)."""
    m = mat(name, c1, rough, sss=sss, coat=coat)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.38, (*c1, 1)
    e[1].position, e[1].color = 0.62, (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.05
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def hair_mat(name, color, rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "COLOR"
    h.inputs["Color"].default_value = (*color, 1)
    h.inputs["Roughness"].default_value = rough
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(h.outputs[0], out.inputs["Surface"])
    return m


# ---------- меші ----------
def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    ob.location = loc
    return link(ob, parent)


def obj(name, me, m=None, loc=(0, 0, 0), parent=None, smooth_shade=True):
    if m:
        me.materials.append(m)
    if smooth_shade:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    return link(ob, parent)


def lathe(name, profile, m, n=48, loc=(0, 0, 0), parent=None, wobble=0.0, ribs=0, rib_depth=0.0):
    """Тіло обертання з профілю [(радіус, z), ...]."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r
            if ribs:
                rr *= 1 + rib_depth * abs(math.sin(a * ribs / 2))
            if wobble:
                rr *= 1 + wobble * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 2)))
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return obj(name, me, m, loc, parent)


def blob(name, radii, m, loc=(0, 0, 0), parent=None, lumps=0.0, lscale=1.5, sub=4):
    """Деформована еліпсоїда."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        p = v.co.copy()
        k = 1 + lumps * noise.noise(p * lscale)
        v.co = Vector((p.x * radii[0] * k, p.y * radii[1] * k, p.z * radii[2] * k))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return obj(name, me, m, loc, parent)


def box(name, size, m, loc=(0, 0, 0), parent=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = obj(name, me, m, loc, parent, smooth_shade=False)
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 3
        for p in me.polygons:
            p.use_smooth = True
    return ob


def tube(name, points, radii, m, n=10, parent=None, loc=(0, 0, 0)):
    """Трубка змінного радіуса вздовж точок."""
    me = bpy.data.meshes.new(name)
    update_tube(me, points, radii, n)
    return obj(name, me, m, loc, parent)


def update_tube(me, points, radii, n=10):
    pts = [Vector(p) for p in points]
    verts, faces = [], []
    up = Vector((0, 0, 1))
    side = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.orthogonal().normalized() if abs(d.dot(up)) > 0.9 else d.cross(up).normalized()
        side = (side - d * side.dot(d)).normalized()
        other = d.cross(side)
        for k in range(n):
            a = 2 * math.pi * k / n
            verts.append(p + (side * math.cos(a) + other * math.sin(a)) * radii[i])
    for i in range(len(pts) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range((len(pts) - 1) * n, len(pts) * n)))
    me.clear_geometry()
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    me.update()


def fur(name, me, count, length, radius, m, direction, parent=None, seed=1, jitter=0.35,
        mask=None, lift=0.45):
    """Щетина кривими по поверхні меша (координати об'єкта-батька)."""
    rnd = random.Random(seed)
    polys = [p for p in me.polygons if not mask or mask(p.center)]
    areas = [p.area for p in polys]
    chosen = rnd.choices(polys, weights=areas, k=count)
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([4] * count)
    co, rad = [], []
    d0 = Vector(direction).normalized()
    for p in chosen:
        vs = [me.vertices[i].co for i in p.vertices]
        w = [rnd.random() for _ in vs]
        s = sum(w)
        q = Vector((0, 0, 0))
        for v, a in zip(vs, w):
            q += v * (a / s)
        nrm = p.normal
        flow = d0 - nrm * d0.dot(nrm)
        d = (flow.normalized() + nrm * lift
             + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jitter).normalized()
        ln = length(q) if callable(length) else length
        ln *= rnd.uniform(0.65, 1.25)
        for k in range(4):
            u = k / 3
            c = q + d * ln * u + nrm * ln * 0.18 * u * (1 - u)
            co += (c.x, c.y, c.z)
            rad.append(radius * (1 - u) + radius * 0.12)
    cu.attributes["position"].data.foreach_set("vector", co)
    at = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    at.data.foreach_set("value", rad)
    cu.materials.append(m)
    return link(bpy.data.objects.new(name, cu), parent)


# ---------- світло, небо, камера ----------
def sky(sc, strength=1.0):
    w = bpy.data.worlds.new("dusk")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], cr.inputs[0])
    els = cr.color_ramp.elements
    els[0].position, els[0].color = 0.0, (1.0, 0.33, 0.06, 1)
    els[1].position, els[1].color = 0.07, (0.95, 0.30, 0.11, 1)
    for pos, col in ((0.17, (0.40, 0.16, 0.25, 1)), (0.34, (0.075, 0.11, 0.29, 1)),
                     (0.8, (0.012, 0.03, 0.12, 1))):
        els.new(pos).color = col
    # хмарки, підсвічені знизу
    nz = nt.nodes.new("ShaderNodeTexNoise")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 11.0)
    nz.inputs["Scale"].default_value = 1.3
    nz.inputs["Detail"].default_value = 7
    cl = nt.nodes.new("ShaderNodeValToRGB")
    ce = cl.color_ramp.elements
    ce[0].position, ce[1].position = 0.55, 0.72
    band = nt.nodes.new("ShaderNodeValToRGB")
    be = band.color_ramp.elements
    be[0].position, be[0].color = 0.04, (0, 0, 0, 1)
    be[1].position, be[1].color = 0.12, (1, 1, 1, 1)
    be.new(0.36).color = (0, 0, 0, 1)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (1.0, 0.45, 0.3, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cl.inputs[0])
    nt.links.new(sx.outputs["Z"], band.inputs[0])
    nt.links.new(cl.outputs[0], mul.inputs[0])
    nt.links.new(band.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs["Factor"])
    nt.links.new(cr.outputs[0], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bg.inputs[0])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    return bg


def sun(energy, color, elev_deg, azim_deg, angle=2.0):
    """azim 0 = світло з боку +Y (із заходу за столом)."""
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.color, l.angle = energy, color, math.radians(angle)
    ob = bpy.data.objects.new("sun", l)
    ob.rotation_euler = (math.radians(-(90 - elev_deg)), 0, math.radians(azim_deg))
    return link(ob)


def lamp(kind, energy, color, loc, size=0.3):
    l = bpy.data.lights.new(kind, kind)
    l.energy, l.color = energy, color
    if kind == "POINT":
        l.shadow_soft_size = size
    else:
        l.size = size
    ob = bpy.data.objects.new(kind, l)
    ob.location = loc
    return link(ob)


def aim(ob, target, roll=0.0):
    d = Vector(target) - Vector(ob.location)
    q = d.to_track_quat("-Z", "Y")
    ob.rotation_euler = (q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")).to_euler()


def camera(sc):
    cam = bpy.data.cameras.new("cam")
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    cam.dof.use_dof = True
    ob = link(bpy.data.objects.new("cam", cam))
    sc.camera = ob
    return ob


def set_camera(cam_ob, pos, target, lens, fstop, focus=None, roll=0.0):
    cam_ob.location = pos
    aim(cam_ob, target, roll)
    cam_ob.data.lens = lens
    cam_ob.data.dof.aperture_fstop = fstop
    cam_ob.data.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(pos)).length


def use_gpu(sc):
    """Вмикає відеокарту для Cycles, якщо вона є. Повертає тип (OPTIX, CUDA...) або None."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            sc.cycles.denoising_use_gpu = True
            return kind
    return None


def render_settings(sc, width=720, samples=20):
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.1
    cy.use_denoising = True
    cy.max_bounces = 6
    cy.transparent_max_bounces = 16
    cy.transmission_bounces = 6
    cy.glossy_bounces = 3
    cy.diffuse_bounces = 1
    cy.sample_clamp_indirect = 8
    cy.caustics_reflective = False
    sc.render.resolution_x = width
    sc.render.resolution_y = width * 16 // 9
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.fps = FPS
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.25
