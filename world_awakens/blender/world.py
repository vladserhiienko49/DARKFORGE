"""Environment: sky, sun, terrain, grass, flowers, castle, ruins, river, forest, mountains, clouds, birds, dust."""
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler
from common import *

SUN_ELEV = math.radians(7.0)
SUN_AZ = math.radians(6.0)          # degrees right of +Y
SKY_ROT_SIGN = 1.0
SUN_DIR = Vector((math.sin(SUN_AZ) * math.cos(SUN_ELEV), math.cos(SUN_AZ) * math.cos(SUN_ELEV), math.sin(SUN_ELEV)))
CASTLE = Vector((-120.0, 600.0, 0.0))
RIVER = [(42, -260), (30, -120), (22, -40), (30, 40), (48, 110), (40, 190), (8, 270), (-40, 350), (-60, 430), (-30, 520), (20, 620), (60, 760)]

# ---------------------------------------------------------------- terrain height
def river_dist(X, Y):
    P = np.array(RIVER, float)
    d = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / L2, 0, 1)
        d = np.minimum(d, np.hypot(X - (x0 + t * vx), Y - (y0 + t * vy)))
    return d

def height(X, Y):
    small = (value_noise(X, Y, 18, 1, 4) - 0.5) * 0.9
    big = (value_noise(X, Y, 160, 2, 5) - 0.5) * 38
    mid = (value_noise(X, Y, 55, 3, 4) - 0.5) * 9
    dpath = np.hypot(np.maximum(np.abs(X) - 8, 0), np.maximum(np.maximum(Y - 40, -30 - Y), 0))
    w = np.clip((dpath - 10) / 90, 0, 1) ** 1.5
    h = small + w * (big + mid) + (1 - w) * mid * 0.12
    h += 46 * np.exp(-((X - CASTLE.x) ** 2 + (Y - CASTLE.y) ** 2) / (110 ** 2))
    rd = river_dist(X, Y)
    h -= 2.2 * np.exp(-(rd / 9.0) ** 2)
    return h

def height_at(x, y):
    X = np.array([[x]], float); Y = np.array([[y]], float)
    return float(height(X, Y)[0, 0])

# ---------------------------------------------------------------- sky + sun
def build_sky():
    w = bpy.data.worlds.new("SunriseWorld")
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    nt.nodes.clear()
    sky = node(nt, "ShaderNodeTexSky", (-400, 0))
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = SUN_ELEV
    sky.sun_rotation = SKY_ROT_SIGN * SUN_AZ
    sky.altitude = 120.0
    sky.air_density = 1.2
    sky.ozone_density = 1.0
    sky.sun_intensity = 0.4
    sky.sun_size = math.radians(2.2)
    bg = node(nt, "ShaderNodeBackground", (-100, 0))
    bg.inputs["Strength"].default_value = 0.42
    out = node(nt, "ShaderNodeOutputWorld", (150, 0))
    lnk(nt, sky.outputs["Color"], bg.inputs["Color"])
    lnk(nt, bg.outputs["Background"], out.inputs["Surface"])
    w.mist_settings.start = 15
    w.mist_settings.depth = 900
    w.mist_settings.falloff = "QUADRATIC"
    # sun lamp
    ld = bpy.data.lights.new("Sun", "SUN")
    ld.energy = 5.5
    ld.color = (1.0, 0.72, 0.48)
    ld.angle = math.radians(1.6)
    sun = bpy.data.objects.new("Sun", ld)
    link(sun)
    sun.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()
    sun.rotation_euler = (-SUN_DIR).to_track_quat("-Z", "Y").to_euler()
    return sky, sun

# ---------------------------------------------------------------- terrain
def terrain_material():
    m = new_mat("Terrain")
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.9
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    n1 = node(nt, "ShaderNodeTexNoise", (-900, 200), Scale=0.035, Detail=6.0)
    n2 = node(nt, "ShaderNodeTexNoise", (-900, -100), Scale=0.6, Detail=8.0)
    lnk(nt, tc.outputs["Object"], n1.inputs["Vector"]); lnk(nt, tc.outputs["Object"], n2.inputs["Vector"])
    cr = node(nt, "ShaderNodeValToRGB", (-650, 200))
    cr.color_ramp.elements[0].color = (0.035, 0.06, 0.012, 1)
    cr.color_ramp.elements[1].color = (0.30, 0.24, 0.07, 1)
    e = cr.color_ramp.elements.new(0.5); e.color = (0.10, 0.13, 0.03, 1)
    lnk(nt, n1.outputs["Fac"], cr.inputs["Fac"])
    mix = node(nt, "ShaderNodeMix", (-350, 100)); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.6
    lnk(nt, cr.outputs["Color"], mix.inputs[6])
    lnk(nt, n2.outputs["Color"], mix.inputs[7])
    lnk(nt, mix.outputs[2], p.inputs["Base Color"])
    bump = node(nt, "ShaderNodeBump", (-350, -200), Strength=0.3)
    lnk(nt, n2.outputs["Fac"], bump.inputs["Height"])
    lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    return m

def build_terrain(coll):
    near, X, Y, Z = grid_mesh("TerrainNear", np.linspace(-130, 130, 261), np.linspace(-90, 190, 281), height, coll)
    far, X2, Y2, Z2 = grid_mesh("TerrainFar", np.linspace(-2600, 2600, 261), np.linspace(-2600, 2600, 261),
                                lambda x, y: height(x, y) - 0.6 * ((np.abs(x) < 125) & (y > -85) & (y < 185)), coll)
    tm = terrain_material()
    set_mat(near, tm); set_mat(far, tm)
    # grass density attribute: dense near the walking path / camera corridor
    d = np.hypot(np.maximum(np.abs(X) - 7, 0), np.maximum(np.maximum(Y - 34, -14 - Y), 0))
    dens = np.clip(np.exp(-d / 7.0), 0, 1)
    dens = np.where(d > 32, 0, dens)
    rd = river_dist(X, Y)
    dens *= np.clip((rd - 6) / 4, 0, 1)
    ruin = np.exp(-(((X + 6.5) / 3.2) ** 2 + ((Y - 18) / 4.0) ** 2))
    dens *= 1 - 0.75 * ruin
    set_point_attr(near, "dens", dens)
    return near, far

# ---------------------------------------------------------------- vegetation assets
def blade_clump(name, coll, seed, n=6, hmin=0.45, hmax=0.95, golden=True, spread=0.03):
    rng = np.random.default_rng(seed)
    verts, faces, uvs = [], [], []
    for b in range(n):
        h = rng.uniform(hmin, hmax); w = rng.uniform(0.008, 0.016)
        ang = rng.uniform(0, 2 * math.pi); lean = rng.uniform(0.05, 0.35)
        ox, oy = rng.normal(0, spread, 2)
        segs = 5
        base = len(verts)
        for s in range(segs + 1):
            k = s / segs
            ww = w * (1 - k) ** 0.7 + 0.0006
            bend = lean * k * k * h
            cx = ox + math.cos(ang) * bend; cy = oy + math.sin(ang) * bend; cz = h * k
            px, py = -math.sin(ang) * ww, math.cos(ang) * ww
            verts += [(cx - px, cy - py, cz), (cx + px, cy + py, cz)]
            uvs += [(0, k), (1, k)]
        for s in range(segs):
            i = base + s * 2
            faces.append((i, i + 1, i + 3, i + 2))
    ob = mesh_obj(name, verts, faces, coll)
    me = ob.data
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = uvs[vi]
    return ob

def grass_material():
    m = new_mat("Grass")
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.55
    uv = node(nt, "ShaderNodeUVMap", (-1100, 0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (-900, 0))
    lnk(nt, uv.outputs["UV"], sep.inputs[0])
    cr = node(nt, "ShaderNodeValToRGB", (-700, 100))
    els = cr.color_ramp.elements
    els[0].position = 0.0; els[0].color = (0.025, 0.05, 0.01, 1)
    els[1].position = 1.0; els[1].color = (0.78, 0.58, 0.22, 1)
    e = els.new(0.45); e.color = (0.16, 0.22, 0.04, 1)
    lnk(nt, sep.outputs["Y"], cr.inputs["Fac"])
    oi = node(nt, "ShaderNodeObjectInfo", (-900, -250))
    hue = node(nt, "ShaderNodeHueSaturation", (-400, 100))
    mr = node(nt, "ShaderNodeMapRange", (-650, -250))
    mr.inputs["To Min"].default_value = 0.46; mr.inputs["To Max"].default_value = 0.54
    lnk(nt, oi.outputs["Random"], mr.inputs["Value"])
    lnk(nt, mr.outputs["Result"], hue.inputs["Hue"])
    lnk(nt, cr.outputs["Color"], hue.inputs["Color"])
    lnk(nt, hue.outputs["Color"], p.inputs["Base Color"])
    # translucency for back light
    tr = node(nt, "ShaderNodeBsdfTranslucent", (-200, -300))
    lnk(nt, hue.outputs["Color"], tr.inputs["Color"])
    mx = node(nt, "ShaderNodeMixShader", (200, 0))
    mx.inputs["Fac"].default_value = 0.0
    out = nt.nodes.get("Material Output")
    lnk(nt, p.outputs["BSDF"], out.inputs["Surface"])
    nt.nodes.remove(mx); nt.nodes.remove(tr)
    return m

def flower(name, coll, seed, petal_col):
    rng = np.random.default_rng(seed)
    h = rng.uniform(0.35, 0.7)
    stem = prim("cyl", name + "_stem", coll, radius=0.0035, depth=h, vertices=6, location=(0, 0, h / 2))
    head = prim("ico", name + "_head", coll, radius=0.009, subdivisions=2, location=(0, 0, h))
    head.scale = (1, 1, 0.45)
    petals = []
    for i in range(6):
        a = i / 6 * 2 * math.pi
        pt = prim("sphere", name + f"_p{i}", coll, radius=0.013, segments=8, ring_count=6,
                  location=(math.cos(a) * 0.016, math.sin(a) * 0.016, h + 0.002))
        pt.scale = (1.0, 0.45, 0.08); pt.rotation_euler = (0, -0.25, a)
        petals.append(pt)
    gm = principled(name + "_stemM", (0.05, 0.12, 0.02), 0, 0.6)
    pm = principled(name + "_petM", petal_col, 0, 0.45)
    cm = principled(name + "_cenM", (0.9, 0.6, 0.08), 0, 0.5)
    set_mat(stem, gm); set_mat(head, cm)
    for p in petals:
        set_mat(p, pm)
    for o in [stem, head] + petals:
        apply_tf(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [stem, head] + petals:
        o.select_set(True)
    bpy.context.view_layer.objects.active = stem
    bpy.ops.object.join()
    stem.name = name
    return stem

def gn_scatter(name, target, coll_inst, density, seed, scale=(0.8, 1.25), dens_attr="dens", wind=0.0, zlimit=None):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nt = ng
    gi = node(nt, "NodeGroupInput", (-1400, 0)); go = node(nt, "NodeGroupOutput", (900, 0))
    dist = node(nt, "GeometryNodeDistributePointsOnFaces", (-1000, 0))
    dist.distribute_method = "RANDOM"
    [i for i in dist.inputs if i.name == "Density" and i.enabled][0].default_value = density
    dist.inputs["Seed"].default_value = seed
    if dens_attr:
        na = node(nt, "GeometryNodeInputNamedAttribute", (-1250, -200)); na.data_type = "FLOAT"
        na.inputs["Name"].default_value = dens_attr
        dm = node(nt, "ShaderNodeMath", (-1150, -100)); dm.operation = "MULTIPLY"; dm.inputs[1].default_value = density
        lnk(nt, na.outputs["Attribute"], dm.inputs[0])
        dens_in = [i for i in dist.inputs if i.name == "Density" and i.enabled][0]
        lnk(nt, dm.outputs["Value"], dens_in)
    lnk(nt, gi.outputs[0], dist.inputs["Mesh"])
    ci = node(nt, "GeometryNodeCollectionInfo", (-1000, -350))
    ci.inputs["Collection"].default_value = coll_inst
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = node(nt, "GeometryNodeInstanceOnPoints", (-600, 0))
    iop.inputs["Pick Instance"].default_value = True
    lnk(nt, dist.outputs["Points"], iop.inputs["Points"])
    lnk(nt, ci.outputs[0], iop.inputs["Instance"])
    rv_idx = node(nt, "FunctionNodeRandomValue", (-850, -550)); rv_idx.data_type = "INT"
    rv_idx.inputs["Min"].default_value = 0; rv_idx.inputs["Max"].default_value = 100
    rv_idx.inputs["Seed"].default_value = seed + 1
    lnk(nt, rv_idx.outputs["Value"], iop.inputs["Instance Index"])
    rv_rot = node(nt, "FunctionNodeRandomValue", (-850, -750)); rv_rot.data_type = "FLOAT_VECTOR"
    rv_rot.inputs["Min"].default_value = (-0.12, -0.12, 0); rv_rot.inputs["Max"].default_value = (0.12, 0.12, 6.283)
    rv_rot.inputs["Seed"].default_value = seed + 2
    lnk(nt, rv_rot.outputs["Value"], iop.inputs["Rotation"])
    rv_sc = node(nt, "FunctionNodeRandomValue", (-850, -950)); rv_sc.data_type = "FLOAT"
    rv_sc.inputs["Min"].default_value = scale[0]; rv_sc.inputs["Max"].default_value = scale[1]
    rv_sc.inputs["Seed"].default_value = seed + 3
    lnk(nt, rv_sc.outputs["Value"], iop.inputs["Scale"])
    last = iop
    if wind > 0:
        pos = node(nt, "GeometryNodeInputPosition", (-500, -400))
        st = node(nt, "GeometryNodeInputSceneTime", (-500, -550))
        vm = node(nt, "ShaderNodeVectorMath", (-300, -450)); vm.operation = "SCALE"
        wv = node(nt, "ShaderNodeVectorMath", (-300, -600)); wv.operation = "SCALE"
        wv.inputs[0].default_value = (-1.6, -0.9, 0.0)
        lnk(nt, st.outputs["Seconds"], wv.inputs["Scale"])
        add = node(nt, "ShaderNodeVectorMath", (-150, -500)); add.operation = "ADD"
        lnk(nt, pos.outputs["Position"], add.inputs[0]); lnk(nt, wv.outputs["Vector"], add.inputs[1])
        nz = node(nt, "ShaderNodeTexNoise", (0, -500), Scale=0.22, Detail=2.0)
        lnk(nt, add.outputs["Vector"], nz.inputs["Vector"])
        sub = node(nt, "ShaderNodeVectorMath", (180, -500)); sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = (0.5, 0.5, 0.5)
        lnk(nt, nz.outputs["Color"], sub.inputs[0])
        mul = node(nt, "ShaderNodeVectorMath", (340, -500)); mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = (wind, wind, 0.0)
        lnk(nt, sub.outputs["Vector"], mul.inputs[0])
        bias = node(nt, "ShaderNodeVectorMath", (480, -500)); bias.operation = "ADD"
        bias.inputs[1].default_value = (wind * 0.25, -wind * 0.12, 0.0)
        lnk(nt, mul.outputs["Vector"], bias.inputs[0])
        ri = node(nt, "GeometryNodeRotateInstances", (600, 0))
        ri.inputs["Local Space"].default_value = False
        lnk(nt, iop.outputs["Instances"], ri.inputs["Instances"])
        lnk(nt, bias.outputs["Vector"], ri.inputs["Rotation"])
        # pivot = instance position
        lnk(nt, pos.outputs["Position"], ri.inputs["Pivot Point"])
        last = ri
    join = node(nt, "GeometryNodeJoinGeometry", (780, 0))
    lnk(nt, gi.outputs[0], join.inputs[0])
    lnk(nt, last.outputs[0], join.inputs[0])
    lnk(nt, join.outputs[0], go.inputs[0])
    mod = target.modifiers.new(name, "NODES")
    mod.node_group = ng
    return mod

def build_vegetation(near, coll, hidden):
    gm = grass_material()
    gcoll = new_collection("GrassInst", hidden)
    for i in range(6):
        b = blade_clump(f"clump{i}", gcoll, 10 + i, n=26 + 4 * (i % 3), hmin=0.32 + 0.05 * (i % 3), hmax=0.8 + 0.08 * (i % 3), spread=0.14)
        set_mat(b, gm)
    fcoll = new_collection("FlowerInst", hidden)
    for i, c in enumerate([(0.95, 0.92, 0.85), (0.95, 0.72, 0.12), (0.42, 0.22, 0.78), (0.92, 0.36, 0.48)]):
        f = flower(f"flower{i}", fcoll, 30 + i, c)
    gn_scatter("GrassGN", near, gcoll, 17.0, 7, (0.55, 0.95), "dens", wind=0.28)
    gn_scatter("FlowerGN", near, fcoll, 2.6, 17, (0.55, 0.9), "dens", wind=0.22)
    return gcoll

# ---------------------------------------------------------------- stone material
def stone_material(name="Stone", base=(0.42, 0.38, 0.33), moss=True):
    m = new_mat(name)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.85
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    vo = node(nt, "ShaderNodeTexVoronoi", (-900, 200), Scale=3.0)
    nz = node(nt, "ShaderNodeTexNoise", (-900, -100), Scale=6.0, Detail=10.0)
    lnk(nt, tc.outputs["Object"], vo.inputs["Vector"]); lnk(nt, tc.outputs["Object"], nz.inputs["Vector"])
    cr = node(nt, "ShaderNodeValToRGB", (-650, 100))
    cr.color_ramp.elements[0].color = (base[0] * 0.5, base[1] * 0.5, base[2] * 0.5, 1)
    cr.color_ramp.elements[1].color = (*base, 1)
    lnk(nt, nz.outputs["Fac"], cr.inputs["Fac"])
    col = cr.outputs["Color"]
    if moss:
        geo = node(nt, "ShaderNodeNewGeometry", (-900, -400))
        sep = node(nt, "ShaderNodeSeparateXYZ", (-700, -400))
        lnk(nt, geo.outputs["Normal"], sep.inputs[0])
        mr = node(nt, "ShaderNodeMapRange", (-500, -400))
        mr.inputs["From Min"].default_value = 0.55; mr.inputs["From Max"].default_value = 0.9
        lnk(nt, sep.outputs["Z"], mr.inputs["Value"])
        mm = node(nt, "ShaderNodeMath", (-350, -400)); mm.operation = "MULTIPLY"
        lnk(nt, mr.outputs["Result"], mm.inputs[0]); lnk(nt, nz.outputs["Fac"], mm.inputs[1])
        mx = node(nt, "ShaderNodeMix", (-300, 100)); mx.data_type = "RGBA"
        mx.inputs[7].default_value = (0.07, 0.13, 0.02, 1)
        lnk(nt, mm.outputs["Value"], mx.inputs["Factor"])
        lnk(nt, col, mx.inputs[6])
        col = mx.outputs[2]
    lnk(nt, col, p.inputs["Base Color"])
    bump = node(nt, "ShaderNodeBump", (-300, -250), Strength=0.6)
    vm = node(nt, "ShaderNodeMath", (-600, -200)); vm.operation = "ADD"
    lnk(nt, vo.outputs["Distance"], vm.inputs[0]); lnk(nt, nz.outputs["Fac"], vm.inputs[1])
    lnk(nt, vm.outputs["Value"], bump.inputs["Height"])
    lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    return m

# ---------------------------------------------------------------- castle
def build_castle(coll):
    sm = stone_material("CastleStone", (0.55, 0.50, 0.44), moss=False)
    rm = principled("Roof", (0.06, 0.07, 0.10), 0.3, 0.45)
    gold = principled("Gold", (1.0, 0.7, 0.3), 1.0, 0.25)
    base = CASTLE.copy(); base.z = height_at(base.x, base.y) - 4
    parts = []
    def tower(x, y, r, h, roof=1.6):
        t = prim("cyl", "tower", coll, radius=r, depth=h, vertices=24, location=(base.x + x, base.y + y, base.z + h / 2))
        set_mat(t, sm); parts.append(t)
        rf = prim("cone", "roof", coll, radius1=r * 1.25, radius2=0, depth=r * 2.6 * roof, vertices=24,
                  location=(base.x + x, base.y + y, base.z + h + r * 1.3 * roof))
        set_mat(rf, rm); parts.append(rf)
        sp = prim("cyl", "spire", coll, radius=r * 0.06, depth=r * 1.5, vertices=8,
                  location=(base.x + x, base.y + y, base.z + h + r * 2.6 * roof + r * 0.6))
        set_mat(sp, gold); parts.append(sp)
        # crenellations ring
        for i in range(12):
            a = i / 12 * 2 * math.pi
            c = prim("cube", "cren", coll, size=1, location=(base.x + x + math.cos(a) * r * 1.02, base.y + y + math.sin(a) * r * 1.02, base.z + h + 0.9))
            c.scale = (r * 0.28, r * 0.28, 1.8); set_mat(c, sm); parts.append(c)
    def wall(x0, y0, x1, y1, h, th=4.0):
        L = math.hypot(x1 - x0, y1 - y0)
        w = prim("cube", "wall", coll, size=1, location=(base.x + (x0 + x1) / 2, base.y + (y0 + y1) / 2, base.z + h / 2))
        w.scale = (L, th, h); w.rotation_euler = (0, 0, math.atan2(y1 - y0, x1 - x0))
        set_mat(w, sm); parts.append(w)
    ring = [(-70, -40), (70, -40), (85, 40), (0, 90), (-85, 40)]
    for i in range(len(ring)):
        x0, y0 = ring[i]; x1, y1 = ring[(i + 1) % len(ring)]
        wall(x0, y0, x1, y1, 24)
        tower(x0, y0, 9, 40)
    keep = prim("cube", "keep", coll, size=1, location=(base.x, base.y + 15, base.z + 40))
    keep.scale = (60, 40, 80); set_mat(keep, sm); parts.append(keep)
    roofk = prim("cube", "keeproof", coll, size=1, location=(base.x, base.y + 15, base.z + 88))
    roofk.scale = (58, 38, 16); set_mat(roofk, rm); parts.append(roofk)
    tower(-26, 0, 8, 105, 2.0); tower(26, 0, 8, 100, 2.0); tower(0, 30, 11, 135, 2.3); tower(-20, 38, 6, 90, 1.8); tower(24, 36, 6, 85, 1.8)
    # gate
    g = prim("cube", "gate", coll, size=1, location=(base.x, base.y - 42, base.z + 10)); g.scale = (16, 6, 20); set_mat(g, sm); parts.append(g)
    return parts

# ---------------------------------------------------------------- ruins
def build_ruins(coll):
    sm = stone_material("RuinStone", (0.46, 0.43, 0.38), moss=True)
    rng = np.random.default_rng(5)
    parts = []
    cx, cy = -6.5, 18.0
    gz = height_at(cx, cy)
    # broken colonnade
    for i in range(6):
        x = cx - 1.5 + (i % 2) * 3.4; y = cy - 5 + (i // 2) * 4.2
        hgt = [4.6, 2.1, 3.4, 1.3, 4.0, 2.6][i]
        c = prim("cyl", f"column{i}", coll, radius=0.38, depth=hgt, vertices=20, location=(x, y, gz + hgt / 2 - 0.2))
        c.rotation_euler = (rng.normal(0, 0.02), rng.normal(0, 0.02), 0)
        add_bevel(c, 0.03, 2); set_mat(c, sm); parts.append(c)
        cap = prim("cube", f"cap{i}", coll, size=1, location=(x, y, gz + hgt - 0.05))
        cap.scale = (0.95, 0.95, 0.25); cap.rotation_euler = (0, 0, rng.uniform(0, 0.4))
        add_bevel(cap, 0.02); set_mat(cap, sm); parts.append(cap)
        b = prim("cube", f"base{i}", coll, size=1, location=(x, y, gz + 0.05)); b.scale = (1.0, 1.0, 0.35)
        add_bevel(b, 0.02); set_mat(b, sm); parts.append(b)
    # arch
    for sx in (-1, 1):
        p = prim("cube", "archpier", coll, size=1, location=(cx - 4.5 + sx * 1.8, cy + 3, gz + 2.6)); p.scale = (0.9, 1.1, 5.4)
        add_bevel(p, 0.03); set_mat(p, sm); parts.append(p)
    a = prim("torus", "arch", coll, major_radius=1.8, minor_radius=0.45, major_segments=40, minor_segments=10,
             location=(cx - 4.5, cy + 3, gz + 5.3), rotation=(math.pi / 2, 0, 0))
    a.scale = (1, 1, 1.25)
    bisect = a.modifiers.new("cut", "BOOLEAN")
    cutter = prim("cube", "archcut", coll, size=1, location=(cx - 4.5, cy + 3, gz + 5.3 - 2.0)); cutter.scale = (6, 6, 4)
    bisect.object = cutter; bisect.operation = "DIFFERENCE"
    cutter.hide_render = True; cutter.display_type = 'WIRE'
    set_mat(a, sm); parts.append(a)
    # fallen column + scattered blocks
    f = prim("cyl", "fallen", coll, radius=0.38, depth=3.6, vertices=20, location=(cx + 1.8, cy + 6.5, gz + 0.3), rotation=(0, math.pi / 2, 0.5))
    add_bevel(f, 0.03); set_mat(f, sm); parts.append(f)
    for i in range(14):
        bl = prim("cube", f"block{i}", coll, size=1, location=(cx + rng.uniform(-5, 4), cy + rng.uniform(-7, 9), gz + 0.15))
        bl.scale = (rng.uniform(0.4, 1.1), rng.uniform(0.4, 0.9), rng.uniform(0.3, 0.6))
        bl.rotation_euler = (rng.normal(0, 0.15), rng.normal(0, 0.15), rng.uniform(0, 3))
        add_bevel(bl, 0.03); set_mat(bl, sm); parts.append(bl)
    # low wall remains
    for i in range(5):
        w = prim("cube", f"lowwall{i}", coll, size=1, location=(cx - 7.5, cy - 6 + i * 2.6, gz + 0.5 + (i % 2) * 0.4))
        w.scale = (0.7, 2.5, 1.0 + (i % 3) * 0.6)
        add_bevel(w, 0.03); set_mat(w, sm); parts.append(w)
    return parts

# ---------------------------------------------------------------- river
def build_river(coll):
    P = np.array(RIVER, float)
    # densify
    pts = []
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        n = int(math.hypot(x1 - x0, y1 - y0) / 4) + 1
        for k in range(n):
            pts.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    pts.append(tuple(P[-1]))
    pts = np.array(pts)
    from scipy.ndimage import gaussian_filter1d
    pts = np.stack([gaussian_filter1d(pts[:, 0], 3), gaussian_filter1d(pts[:, 1], 3)], 1)
    verts, faces = [], []
    for i, (x, y) in enumerate(pts):
        j = min(i + 1, len(pts) - 1); k = max(i - 1, 0)
        dx, dy = pts[j] - pts[k]
        L = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / L, dx / L
        wdt = 6.5 + 3 * math.sin(i * 0.15)
        z = height_at(x, y) + 1.75
        verts += [(x - nx * wdt, y - ny * wdt, z), (x + nx * wdt, y + ny * wdt, z)]
        if i:
            a = (i - 1) * 2
            faces.append((a, a + 1, a + 3, a + 2))
    ob = mesh_obj("River", verts, faces, coll)
    m = new_mat("Water")
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.02, 0.035, 0.05, 1)
    p.inputs["Roughness"].default_value = 0.03
    p.inputs["IOR"].default_value = 1.33
    p.inputs["Specular IOR Level"].default_value = 0.9
    tc = node(nt, "ShaderNodeTexCoord", (-900, -200))
    nz = node(nt, "ShaderNodeTexNoise", (-700, -200), Scale=0.9, Detail=4.0)
    lnk(nt, tc.outputs["Object"], nz.inputs["Vector"])
    bump = node(nt, "ShaderNodeBump", (-400, -200), Strength=0.08)
    lnk(nt, nz.outputs["Fac"], bump.inputs["Height"]); lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    set_mat(ob, m)
    return ob

# ---------------------------------------------------------------- forest
def build_forest(far, coll, hidden):
    tcoll = new_collection("TreeInst", hidden)
    bark = principled("Bark", (0.06, 0.04, 0.03), 0, 0.9)
    leaf = principled("Pine", (0.018, 0.03, 0.02), 0, 0.85)
    for i in range(3):
        h = 14 + i * 4
        tr = prim("cyl", f"trunk{i}", tcoll, radius=0.35, depth=h * 0.4, vertices=6, location=(0, 0, h * 0.2))
        set_mat(tr, bark)
        parts = [tr]
        for k in range(4):
            c = prim("cone", f"crown{i}_{k}", tcoll, radius1=h * (0.22 - k * 0.04), radius2=0, depth=h * 0.45, vertices=8,
                     location=(0, 0, h * (0.3 + k * 0.17)))
            set_mat(c, leaf); parts.append(c)
        for o in parts:
            apply_tf(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in parts:
            o.select_set(True)
        bpy.context.view_layer.objects.active = tr
        bpy.ops.object.join()
        tr.name = f"tree{i}"
    # forest density on far terrain
    me = far.data
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    X, Y = co[:, 0], co[:, 1]
    band = value_noise(X.reshape(-1, 1), Y.reshape(-1, 1), 220, 9, 3).ravel()
    d = np.hypot(X, Y - 60)
    dens = (band > 0.52) * (d > 170) * (d < 1300) * 1.0
    dens *= (np.hypot(X - CASTLE.x, Y - CASTLE.y) > 180)
    rd = river_dist(X.reshape(-1, 1), Y.reshape(-1, 1)).ravel()
    dens *= (rd > 25)
    set_point_attr(far, "forest", dens)
    gn_scatter("ForestGN", far, tcoll, 0.0028, 3, (0.9, 1.6), "forest", wind=0.0)
    return tcoll

# ---------------------------------------------------------------- mountains
def build_mountains(coll):
    m = new_mat("Mountain")
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.9
    geo = node(nt, "ShaderNodeNewGeometry", (-900, 0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (-700, 0))
    lnk(nt, geo.outputs["Position"], sep.inputs[0])
    nrm = node(nt, "ShaderNodeSeparateXYZ", (-700, -200))
    lnk(nt, geo.outputs["Normal"], nrm.inputs[0])
    mr = node(nt, "ShaderNodeMapRange", (-500, 0))
    mr.inputs["From Min"].default_value = 520; mr.inputs["From Max"].default_value = 700
    lnk(nt, sep.outputs["Z"], mr.inputs["Value"])
    mr2 = node(nt, "ShaderNodeMapRange", (-500, -200))
    mr2.inputs["From Min"].default_value = 0.45; mr2.inputs["From Max"].default_value = 0.75
    lnk(nt, nrm.outputs["Z"], mr2.inputs["Value"])
    mul = node(nt, "ShaderNodeMath", (-300, -100)); mul.operation = "MULTIPLY"
    lnk(nt, mr.outputs["Result"], mul.inputs[0]); lnk(nt, mr2.outputs["Result"], mul.inputs[1])
    mx = node(nt, "ShaderNodeMix", (-100, 0)); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0.11, 0.11, 0.13, 1); mx.inputs[7].default_value = (0.85, 0.85, 0.9, 1)
    lnk(nt, mul.outputs["Value"], mx.inputs["Factor"])
    lnk(nt, mx.outputs[2], p.inputs["Base Color"])
    def mfun(X, Y):
        r = np.hypot(X, Y); a = np.arctan2(Y, X)
        ridge = 1 - np.abs(value_noise(X, Y, 700, 41, 6) * 2 - 1)
        hh = ridge ** 2.2 * 1100 * np.clip((r - 1900) / 700, 0, 1) * np.clip((5200 - r) / 900, 0, 1)
        hh += (value_noise(X, Y, 1800, 42, 3)) * 250 * np.clip((r - 1900) / 700, 0, 1)
        az = np.arctan2(X, Y)
        dsun = np.abs(np.angle(np.exp(1j * (az - SUN_AZ))))
        dcas = np.abs(np.angle(np.exp(1j * (az - math.atan2(CASTLE.x, CASTLE.y)))))
        hh *= 1 - 0.82 * np.exp(-(dsun / 0.5) ** 2) - 0.5 * np.exp(-(dcas / 0.25) ** 2)
        return hh - 40
    ob, X, Y, Z = grid_mesh("Mountains", np.linspace(-5200, 5200, 330), np.linspace(-5200, 5200, 330), mfun, coll)
    set_mat(ob, m)
    ob.visible_shadow = False
    return ob

# ---------------------------------------------------------------- clouds
def build_clouds(coll):
    m = new_mat("Cloud")
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (600, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-1000, 0))
    nz = node(nt, "ShaderNodeTexNoise", (-800, 0), Scale=2.2, Detail=8.0, Roughness=0.6)
    lnk(nt, tc.outputs["Generated"], nz.inputs["Vector"])
    gr = node(nt, "ShaderNodeTexGradient", (-800, -250)); gr.gradient_type = "SPHERICAL"
    mp = node(nt, "ShaderNodeMapping", (-1000, -250))
    mp.inputs["Location"].default_value = (-0.5, -0.5, 0)
    lnk(nt, tc.outputs["Generated"], mp.inputs["Vector"]); lnk(nt, mp.outputs["Vector"], gr.inputs["Vector"])
    mul = node(nt, "ShaderNodeMath", (-550, 0)); mul.operation = "MULTIPLY"
    lnk(nt, nz.outputs["Fac"], mul.inputs[0]); lnk(nt, gr.outputs["Fac"], mul.inputs[1])
    cr = node(nt, "ShaderNodeMapRange", (-350, 0))
    cr.inputs["From Min"].default_value = 0.22; cr.inputs["From Max"].default_value = 0.42
    lnk(nt, mul.outputs["Value"], cr.inputs["Value"])
    em = node(nt, "ShaderNodeEmission", (-100, 150))
    em.inputs["Color"].default_value = (1.0, 0.55, 0.45, 1)
    em.inputs["Strength"].default_value = 0.9
    tr = node(nt, "ShaderNodeBsdfTransparent", (-100, -100))
    mx = node(nt, "ShaderNodeMixShader", (300, 0))
    lnk(nt, cr.outputs["Result"], mx.inputs["Fac"])
    lnk(nt, tr.outputs["BSDF"], mx.inputs[1]); lnk(nt, em.outputs["Emission"], mx.inputs[2])
    lnk(nt, mx.outputs["Shader"], out.inputs["Surface"])
    rng = np.random.default_rng(3)
    clouds = []
    for i in range(16):
        az = math.radians(rng.uniform(-80, 80)) + (0 if i < 11 else math.pi)
        dist = rng.uniform(2500, 4200)
        x, y = math.sin(az) * dist, math.cos(az) * dist
        z = rng.uniform(380, 900)
        pl = prim("plane", f"cloud{i}", coll, size=1, location=(x, y, z))
        pl.scale = (rng.uniform(1400, 2600), rng.uniform(500, 900), 1)
        pl.rotation_euler = (math.radians(rng.uniform(70, 85)), 0, -az)
        pl.visible_shadow = False
        set_mat(pl, m)
        clouds.append(pl)
    return clouds

# ---------------------------------------------------------------- birds
def build_birds(coll, flights):
    """flights: list of (t0, t1, p0, p1, n)."""
    m = principled("Bird", (0.02, 0.02, 0.025), 0, 0.7)
    birds = []
    rng = np.random.default_rng(11)
    for fi, (t0, t1, p0, p1, n) in enumerate(flights):
        p0 = Vector(p0); p1 = Vector(p1)
        d = (p1 - p0).normalized()
        for b in range(n):
            verts = [(0, 0.25, 0), (0, -0.2, 0), (0.9, -0.05, 0.05), (-0.9, -0.05, 0.05), (0.05, 0.0, 0), (-0.05, 0.0, 0)]
            faces = [(0, 4, 2), (0, 2, 1), (0, 5, 3), (0, 1, 3)]
            ob = mesh_obj(f"bird{fi}_{b}", verts, faces, coll, smooth_shade=False)
            sk_b = ob.shape_key_add(name="Basis")
            up = ob.shape_key_add(name="Up")
            up.data[2].co.z = 0.55; up.data[3].co.z = 0.55; up.data[2].co.x = 0.75; up.data[3].co.x = -0.75
            dn = ob.shape_key_add(name="Down")
            dn.data[2].co.z = -0.45; dn.data[3].co.z = -0.45; dn.data[2].co.x = 0.8; dn.data[3].co.x = -0.8
            set_mat(ob, m)
            off = Vector((rng.normal(0, 4), rng.normal(0, 4), rng.normal(0, 2.5)))
            s = rng.uniform(0.9, 1.3); ob.scale = (s, s, s)
            ph = rng.uniform(0, 6.28); fr = rng.uniform(2.2, 3.0)
            yaw = math.atan2(d.y, d.x) - math.pi / 2
            for f in range(T(t0) - 2, T(t1) + 3, 2):
                t = (f - 1) / FPS
                k = (t - t0) / (t1 - t0)
                ob.location = p0.lerp(p1, k) + off + Vector((0, 0, math.sin(t * 1.3 + ph) * 0.6))
                ob.rotation_euler = (0, math.sin(t * 2 + ph) * 0.15, yaw)
                ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
                fl = math.sin(t * fr * 2 * math.pi + ph)
                up.value = max(0, fl); dn.value = max(0, -fl)
                up.keyframe_insert("value", frame=f); dn.keyframe_insert("value", frame=f)
            ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
            ob.hide_render = False; ob.keyframe_insert("hide_render", frame=T(t0) - 2)
            ob.hide_render = True; ob.keyframe_insert("hide_render", frame=T(t1) + 3)
            birds.append(ob)
    return birds

# ---------------------------------------------------------------- dust motes
def build_dust(coll):
    pts = []
    rng = np.random.default_rng(21)
    m = principled("Dust", (1, 0.8, 0.5), 0, 0.5, emis=(1.0, 0.78, 0.5), es=6.0)
    me = bpy.data.meshes.new("dustpts")
    P = np.stack([rng.uniform(-9, 9, 900), rng.uniform(-10, 34, 900), rng.uniform(0.3, 3.2, 900)], 1)
    me.from_pydata([tuple(p) for p in P], [], [])
    ob = bpy.data.objects.new("Dust", me); link(ob, coll)
    sph = prim("ico", "dustmote", coll, radius=0.0035, subdivisions=1)
    set_mat(sph, m)
    sph.hide_render = True
    ng = bpy.data.node_groups.new("DustGN", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = node(ng, "NodeGroupInput", (-800, 0)); go = node(ng, "NodeGroupOutput", (600, 0))
    pos = node(ng, "GeometryNodeInputPosition", (-800, -300))
    st = node(ng, "GeometryNodeInputSceneTime", (-800, -450))
    nzv = node(ng, "ShaderNodeTexNoise", (-500, -350), Scale=0.35, Detail=1.0)
    nzv.noise_dimensions = "4D"
    W_in = [i for i in nzv.inputs if i.name == "W"][0]
    lnk(ng, pos.outputs["Position"], nzv.inputs["Vector"])
    ws = node(ng, "ShaderNodeMath", (-650, -450)); ws.operation = "MULTIPLY"; ws.inputs[1].default_value = 0.05
    lnk(ng, st.outputs["Seconds"], ws.inputs[0]); lnk(ng, ws.outputs["Value"], W_in)
    sub = node(ng, "ShaderNodeVectorMath", (-300, -350)); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    lnk(ng, nzv.outputs["Color"], sub.inputs[0])
    sc = node(ng, "ShaderNodeVectorMath", (-150, -350)); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 1.6
    lnk(ng, sub.outputs["Vector"], sc.inputs[0])
    sp = node(ng, "GeometryNodeSetPosition", (0, 0))
    lnk(ng, gi.outputs[0], sp.inputs["Geometry"]); lnk(ng, sc.outputs["Vector"], sp.inputs["Offset"])
    oi = node(ng, "GeometryNodeObjectInfo", (0, -250)); oi.inputs["Object"].default_value = sph
    iop = node(ng, "GeometryNodeInstanceOnPoints", (300, 0))
    lnk(ng, sp.outputs[0], iop.inputs["Points"]); lnk(ng, oi.outputs["Geometry"], iop.inputs["Instance"])
    rv = node(ng, "FunctionNodeRandomValue", (100, -400)); rv.inputs["Min"].default_value = 0.4; rv.inputs["Max"].default_value = 1.6
    lnk(ng, rv.outputs["Value"], iop.inputs["Scale"])
    lnk(ng, iop.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("dust", "NODES"); mod.node_group = ng
    return ob
