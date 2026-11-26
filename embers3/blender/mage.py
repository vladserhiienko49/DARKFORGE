"""Old mage by the campfire (Blender 5.3 / Cycles CPU).
usage: python3 mage.py --out PNG [--mouth 0..1] [--blink 0..1] [--yaw deg] [--layer base|fire] [--fire SEED]
                       [--scale 0.67] [--samples 32]
Per-pose stills are composited into a living, lip-synced shot by video/build_mage_video.py."""
import sys, math, argparse, os
import numpy as np
import bpy, bmesh, addon_utils
from mathutils import Vector, Euler, Matrix

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--mouth", type=float, default=0.0)
ap.add_argument("--blink", type=float, default=0.0); ap.add_argument("--yaw", type=float, default=0.0)
ap.add_argument("--layer", default="base"); ap.add_argument("--fire", type=int, default=1)
ap.add_argument("--scale", type=float, default=0.667); ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--save", default=""); ap.add_argument("--cam", default="wide"); ap.add_argument("--gaze", default="0,0")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
addon_utils.enable("cycles", default_set=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
HEAD_C = Vector((0, 0.0, 1.32))
PIV = Vector((0, 0.01, 1.285))          # jaw hinge
rng = np.random.default_rng(12)

# ------------------------------------------------------------------ helpers
def link(o): sc.collection.objects.link(o); return o
def mesh_from(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    return link(bpy.data.objects.new(name, me))
def sphere(name, loc, scale, seg=48, rings=24, subs=0):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.scale = scale
    for p in me.polygons: p.use_smooth = True
    return o
def cyl(name, p0, p1, r0, r1=None, seg=16):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1 if r1 is not None else r0, depth=L)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = (p0 + p1) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for p in me.polygons: p.use_smooth = True
    return o
def mat(name, color, rough=0.6, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        if k in b.inputs: b.inputs[k].default_value = v
    return m
def nodes(m): return m.node_tree.nodes, m.node_tree.links
def smoothstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def gauss(d2, s): return np.exp(-d2 / (2 * s * s))

# ------------------------------------------------------------------ materials
skin = mat("Skin", (0.62, 0.42, 0.33), 0.55)
b = skin.node_tree.nodes["Principled BSDF"]
for k, v in (("Subsurface Weight", 0.35), ("Subsurface Radius", (0.9, 0.35, 0.2)), ("Subsurface Scale", 0.012)):
    if k in b.inputs: b.inputs[k].default_value = v
n, l = nodes(skin)
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (22, 120, 22)     # horizontal wrinkle lines
l.new(tc.outputs["Object"], mp.inputs["Vector"])
nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.7
l.new(mp.outputs["Vector"], nz.inputs["Vector"])
mp2 = n.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (260, 260, 260); l.new(tc.outputs["Object"], mp2.inputs["Vector"])
vor = n.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 1.0; l.new(mp2.outputs["Vector"], vor.inputs["Vector"])
mixb = n.new("ShaderNodeMath"); mixb.operation = "ADD"; l.new(nz.outputs["Fac"], mixb.inputs[0]); l.new(vor.outputs["Distance"], mixb.inputs[1]); mixb.inputs[1].default_value = 0
bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.7; bump.inputs["Distance"].default_value = 0.006
l.new(nz.outputs["Fac"], bump.inputs["Height"]); l.new(bump.outputs["Normal"], b.inputs["Normal"])
ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.62, 0.45, 0.37, 1); ramp.color_ramp.elements[1].color = (0.80, 0.63, 0.53, 1)
l.new(nz.outputs["Fac"], ramp.inputs["Fac"])
ao = n.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.03; ao.samples = 8
l.new(ramp.outputs["Color"], ao.inputs["Color"]); l.new(ao.outputs["Color"], b.inputs["Base Color"])
cloak = mat("Cloak", (0.018, 0.016, 0.015), 0.95, **{"Sheen Weight": 0.08})
n, l = nodes(cloak); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90; nz.inputs["Detail"].default_value = 6
bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.003
l.new(nz.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], n["Principled BSDF"].inputs["Normal"])
robe = mat("Robe", (0.013, 0.017, 0.036), 0.8, **{"Sheen Weight": 0.08, "Sheen Roughness": 0.5})
n, l = nodes(robe); nzr = n.new("ShaderNodeTexNoise"); nzr.inputs["Scale"].default_value = 140; nzr.inputs["Detail"].default_value = 8
bpr = n.new("ShaderNodeBump"); bpr.inputs["Strength"].default_value = 0.35; bpr.inputs["Distance"].default_value = 0.002
l.new(nzr.outputs["Fac"], bpr.inputs["Height"]); l.new(bpr.outputs["Normal"], n["Principled BSDF"].inputs["Normal"])
mantle_m = mat("Mantle", (0.075, 0.012, 0.022), 0.85, **{"Sheen Weight": 0.5})
n, l = nodes(mantle_m); nzm = n.new("ShaderNodeTexNoise"); nzm.inputs["Scale"].default_value = 110; nzm.inputs["Detail"].default_value = 8
bpm = n.new("ShaderNodeBump"); bpm.inputs["Strength"].default_value = 0.4; bpm.inputs["Distance"].default_value = 0.002
l.new(nzm.outputs["Fac"], bpm.inputs["Height"]); l.new(bpm.outputs["Normal"], n["Principled BSDF"].inputs["Normal"])
gold = mat("Gold", (0.85, 0.62, 0.22), 0.32, Metallic=1.0)
wood = mat("Wood", (0.07, 0.04, 0.025), 0.75)
n, l = nodes(wood); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 10
mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 0.08); tc = n.new("ShaderNodeTexCoord")
l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], nz.inputs["Vector"])
bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.0; l.new(nz.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], n["Principled BSDF"].inputs["Normal"])
bark = mat("Bark", (0.02, 0.018, 0.016), 0.95)
eyew = mat("EyeW", (0.55, 0.5, 0.45), 0.3)
iris = mat("Iris", (0.10, 0.17, 0.26), 0.15)
mouth_m = mat("Mouth", (0.06, 0.012, 0.012), 0.5)
def hair_mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = nodes(m)
    for x in list(n): n.remove(x)
    h = n.new("ShaderNodeBsdfHairPrincipled"); h.parametrization = "COLOR"
    h.inputs["Color"].default_value = (*col, 1); h.inputs["Roughness"].default_value = 0.32; h.inputs["Radial Roughness"].default_value = 0.4
    h.inputs["Coat"].default_value = 0.1; h.inputs["IOR"].default_value = 1.45
    o = n.new("ShaderNodeOutputMaterial"); l.new(h.outputs[0], o.inputs["Surface"]); return m
hair_white = mat("HairWhite", (0.72, 0.71, 0.68), 0.5, **{"Sheen Weight": 0.6, "Sheen Roughness": 0.4})

# ------------------------------------------------------------------ head (displaced sphere, face features)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1.0)
me = bpy.data.meshes.new("Head"); bm.to_mesh(me); bm.free()
head = link(bpy.data.objects.new("Head", me))
V = np.array([v.co[:] for v in me.vertices], np.float64)
R = np.array([0.092, 0.108, 0.128])
P = V * R + np.array(HEAD_C)            # absolute positions; face looks toward -Y
fx, fy, fz = P[:, 0], P[:, 1], P[:, 2]
front = smoothstep((-(fy - HEAD_C.y)) / 0.05)        # 0 back .. 1 front
def bump_(cx, cz, sx, sz, amp, cy=None):
    return amp * gauss(((fx - cx) / sx) ** 2 * sx * sx + ((fz - cz) / sz) ** 2 * sz * sz, 1.0) if False else amp * np.exp(-(((fx - cx) / sx) ** 2 + ((fz - cz) / sz) ** 2) / 2)
dy = np.zeros(len(P)); dx = np.zeros(len(P)); dz = np.zeros(len(P))
dy -= front * (bump_(0, 1.298, 0.016, 0.036, 0.046))                    # nose bridge/tip
dy -= front * bump_(0, 1.272, 0.024, 0.014, 0.022)                       # nose tip
for s in (-1, 1):
    dy += front * bump_(s * 0.036, 1.338, 0.016, 0.011, 0.020)           # eye sockets (depression)
    dy -= front * bump_(s * 0.045, 1.272, 0.022, 0.015, 0.010)           # cheek
    dy += front * bump_(s * 0.062, 1.285, 0.014, 0.022, 0.014)           # hollow temple/cheek
    dy -= front * bump_(s * 0.030, 1.358, 0.026, 0.008, 0.016)           # brow ridge
    dy -= front * bump_(s * 0.012, 1.366, 0.010, 0.010, 0.010)           # inner brow raised (worry)
    dy -= front * bump_(s * 0.036, 1.306, 0.020, 0.007, 0.007)           # under-eye bags
dy -= front * bump_(0, 1.30, 0.05, 0.05, 0.004)
dy -= front * bump_(0, 1.23, 0.03, 0.02, 0.012)                          # chin
P2 = P + np.stack([dx, dy, dz], 1)
# jaw hinge deformation
theta = math.radians(a.mouth * 11.0)
w = smoothstep((1.295 - P2[:, 2]) / 0.04) * smoothstep((-(P2[:, 1] - HEAD_C.y) + 0.02) / 0.05)
def jaw(Pn, wt):
    Q = Pn - np.array(PIV); c, s = math.cos(theta * 1), math.sin(theta * 1)
    th = theta * wt
    y2 = Q[:, 1] * np.cos(th) - Q[:, 2] * np.sin(th); z2 = Q[:, 1] * np.sin(th) + Q[:, 2] * np.cos(th)
    return np.stack([Q[:, 0], y2, z2], 1) + np.array(PIV)
P3 = jaw(P2, w)
for v, p in zip(me.vertices, P3): v.co = p
for p in me.polygons: p.use_smooth = True
head.data.materials.append(skin)
head_group = bpy.data.objects.new("HeadGroup", None); link(head_group); head_group.location = PIV
HEAD_PITCH = 6.0
head_group.rotation_euler = (math.radians(HEAD_PITCH), 0, math.radians(a.yaw))
def child(o, parent=head_group):
    o.parent = parent; o.matrix_parent_inverse = Matrix.Translation(-PIV)
child(head)
# mouth interior (dark) so the open jaw reads
mo = sphere("MouthIn", (0, -0.065, 1.262), (0.03, 0.02, 0.012 + 0.012 * a.mouth), 24, 12); mo.data.materials.append(mouth_m); child(mo)
# eyes
CAM_POS = Vector((0.03, -1.85, 1.05)) if a.cam == 'wide' else Vector((0.03, -1.35, 1.2))
GZ_YAW, GZ_PIT = [math.radians(float(v)) for v in a.gaze.split(',')]
def eye(side):
    x = side * 0.036; ec = Vector((x, -0.088, 1.335)); R_ = 0.0098
    gw = (CAM_POS - ec).normalized()
    gw = Matrix.Rotation(GZ_YAW, 3, "Z") @ Matrix.Rotation(GZ_PIT, 3, "X") @ gw
    gl = Matrix.Rotation(math.radians(-HEAD_PITCH), 3, "X") @ gw          # gaze direction in head space
    q = gl.to_track_quat("Y", "Z")
    e = sphere(f"Eye{side}", tuple(ec), (R_,) * 3, 24, 12); e.data.materials.append(eyew); child(e)
    ir = sphere(f"Iris{side}", tuple(ec + gl * R_ * 0.985), (0.0064, 0.0020, 0.0064), 20, 10); ir.rotation_euler = q.to_euler(); ir.data.materials.append(iris); child(ir)
    pu = sphere(f"Pupil{side}", tuple(ec + gl * R_ * 1.0), (0.0030, 0.0014, 0.0030), 12, 6); pu.rotation_euler = q.to_euler(); pu.data.materials.append(mouth_m); child(pu)
    for kind, base in (("up", 0.30), ("dn", 0.14)):
        cover = base + (0.62 - base) * a.blink if kind == "up" else base + 0.2 * a.blink
        li = sphere(f"Lid{kind}{side}", tuple(ec), (R_ * 1.1,) * 3, 24, 12)
        bmx = bmesh.new(); bmx.from_mesh(li.data)
        keep = [v for v in bmx.verts if (v.co.z > 1 - 2 * cover if kind == "up" else v.co.z < -1 + 2 * cover)]
        bmesh.ops.delete(bmx, geom=[v for v in bmx.verts if v not in keep], context="VERTS"); bmx.to_mesh(li.data); bmx.free()
        li.data.materials.append(skin); child(li)
eye(-1); eye(1)
for sd in (-1, 1):
    ear = sphere(f'Ear{sd}', (sd * 0.093, 0.004, 1.30), (0.007, 0.016, 0.028), 20, 10); ear.data.materials.append(skin); child(ear)
# ------------------------------------------------------------------ hair systems
def make_strands(name, w, n, length, forward=0.15, out=0.0, converge=0.0, wave=0.01, rad=0.0006, seed=1, spread=0.0, down=1.0, lift=0.0, taper_len=0.5, push_x=0.0, comb=0.0, lenvar=0.0):
    rs = np.random.default_rng(seed); pr = np.maximum(w, 0) ** 1.0; pr = pr / pr.sum()
    idx = rs.choice(len(P3), n, p=pr)
    roots = P3[idx] + rs.normal(0, 0.0025, (n, 3))
    nrm = (P3[idx] - np.array(HEAD_C)) / R; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    ph = rs.uniform(0, 6.28, n); cph = np.sin(roots[:, 0] * 90 + roots[:, 2] * 70) * 3.0
    Li = length * (1 - taper_len * np.clip(np.abs(roots[:, 0]) / 0.09, 0, 1)) * rs.uniform(0.82, 1.18, n) * (1 + lenvar * (roots[:, 2] - 1.3) * 6)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 1; cu.resolution_u = 2
    K = 7
    for i in range(n):
        sp = cu.splines.new("POLY"); sp.points.add(K - 1)
        for k in range(K):
            t = k / (K - 1)
            x = roots[i, 0] * (1 - converge * t) * (1 + push_x * t) + wave * math.sin(5.0 * t + ph[i] * 0.3 + cph[i]) * t + spread * rs.normal() * t
            y = roots[i, 1] - forward * t ** 1.2 + nrm[i, 1] * out * math.sin(math.pi * t) + wave * 0.6 * math.cos(4.0 * t + cph[i]) * t + comb * t * max(0.0, -nrm[i, 1])
            z = roots[i, 2] - down * Li[i] * t + lift * math.sin(math.pi * t)
            sp.points[k].co = (x, y, z, 1.0); sp.points[k].radius = 1.0 - 0.75 * t
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(hair_white); child(o)
    return o
def vgroup(obj, name, weights):
    g = obj.vertex_groups.new(name=name)
    for i, wv in enumerate(weights):
        if wv > 0.01: g.add([i], float(wv), "REPLACE")
# beard emitter = shell around jaw/cheeks on the head mesh clone
Pw = P3
zz, yy_, xx_ = Pw[:, 2], Pw[:, 1], Pw[:, 0]
wb = smoothstep((1.30 - zz) / 0.035) * smoothstep((-(yy_ - HEAD_C.y) + 0.03) / 0.07) * (1 - 0.6 * smoothstep((np.abs(xx_) - 0.06) / 0.02) * (1 - smoothstep((1.28 - zz) / 0.02)))
wb *= 1.0 - 0.85 * gauss(((xx_ / 0.02) ** 2 + ((zz - 1.262) / 0.012) ** 2) * 0.0 + (xx_ / 0.026) ** 2 * 0 + ((zz - 1.262) / 0.011) ** 2, 1.0) * smoothstep((-(yy_ - HEAD_C.y) - 0.04) / 0.03) * (np.abs(xx_) < 0.03)  # keep the mouth slit free
make_strands("Beard", wb, 5500, 0.46, forward=0.17, out=0.03, converge=0.45, wave=0.012, rad=0.00075, seed=3, spread=0.002, taper_len=0.45)
# moustache
wm = smoothstep((zz - 1.272) / 0.006) * smoothstep((1.298 - zz) / 0.008) * smoothstep((-(yy_ - HEAD_C.y) - 0.045) / 0.03)
make_strands("Moust", wm, 500, 0.09, forward=0.03, out=0.02, converge=-0.4, wave=0.006, rad=0.0006, seed=5, down=0.55, taper_len=0.0, push_x=0.6)
# head hair (sides/back, falls over shoulders)
face_ = smoothstep((-(yy_ - HEAD_C.y) - 0.015) / 0.03) * smoothstep((1.392 - zz) / 0.02) * smoothstep((0.078 - np.abs(xx_)) / 0.014)
wh = smoothstep((np.abs(xx_) - 0.074) / 0.012) * smoothstep((zz - 1.20) / 0.05) * smoothstep((1.37 - zz) / 0.03) * smoothstep((yy_ - HEAD_C.y + 0.05) / 0.03)
wsc = smoothstep((yy_ - HEAD_C.y + 0.015) / 0.03) * smoothstep((zz - 1.33) / 0.03) + smoothstep((zz - 1.385) / 0.01) * smoothstep((yy_ - HEAD_C.y + 0.07) / 0.03)
make_strands("HairS", wh, 6500, 0.52, forward=0.0, out=0.03, wave=0.03, rad=0.0006, seed=9, taper_len=0.0, push_x=0.55, comb=0.0, lenvar=0.0, spread=0.006)
make_strands("Scalp", wsc, 9000, 0.13, forward=0.0, out=0.02, wave=0.006, rad=0.0005, seed=13, taper_len=0.0, down=0.55, comb=0.06, push_x=0.25)
make_strands("HairBack", wsc * smoothstep((yy_ - HEAD_C.y) / 0.04), 3000, 0.55, forward=0.0, out=0.05, wave=0.02, rad=0.0006, seed=17, taper_len=0.0, push_x=0.25)
# eyebrows
web = smoothstep((zz - 1.352) / 0.006) * smoothstep((1.375 - zz) / 0.008) * smoothstep((-(yy_ - HEAD_C.y) - 0.07) / 0.03) * smoothstep((np.abs(xx_) - 0.012) / 0.01) * smoothstep((0.062 - np.abs(xx_)) / 0.01)
make_strands("Brow", web, 220, 0.028, forward=0.0, out=0.015, wave=0.003, rad=0.0005, seed=11, down=-0.2, taper_len=0.0, push_x=0.5)

# ------------------------------------------------------------------ cloak, hood, arms, staff
prof = [(0.0, 0.58), (0.12, 0.60), (0.35, 0.50), (0.6, 0.38), (0.82, 0.30), (0.98, 0.265), (1.08, 0.2), (1.15, 0.14), (1.19, 0.125)]
bm = bmesh.new(); rings = []
for z, r in prof:
    ring = [bm.verts.new((math.cos(t) * r * 1.05, math.sin(t) * r * 0.9 + 0.03, z)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
    rings.append(ring)
for i in range(len(rings) - 1):
    for j in range(72):
        bm.faces.new((rings[i][j], rings[i][(j + 1) % 72], rings[i + 1][(j + 1) % 72], rings[i + 1][j]))
me = bpy.data.meshes.new("Body"); bm.to_mesh(me); bm.free()
body = link(bpy.data.objects.new("Body", me)); body.data.materials.append(robe)
sub = body.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 3
tx = bpy.data.textures.new("fold", "CLOUDS"); tx.noise_scale = 0.35
dm = body.modifiers.new("fold", "DISPLACE"); dm.texture = tx; dm.strength = 0.07; dm.mid_level = 0.5
for p in me.polygons: p.use_smooth = True
# layered mantle over the shoulders with gold trim, collar, belt
def lathe(name, prof, mt, seg=72, xs=1.0, ys=0.9, y0=0.03):
    bm = bmesh.new(); rings = []
    for z, r in prof:
        rings.append([bm.verts.new((math.cos(t) * r * xs, math.sin(t) * r * ys + y0, z)) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
    for i in range(len(rings) - 1):
        for j in range(seg):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]))
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = link(bpy.data.objects.new(name, me_)); o.data.materials.append(mt)
    m1 = o.modifiers.new("sub", "SUBSURF"); m1.levels = 2; m1.render_levels = 2
    d = o.modifiers.new("fold", "DISPLACE"); d.texture = tx; d.strength = 0.012
    for p_ in me_.polygons: p_.use_smooth = True
    return o
tx = bpy.data.textures.new("fold2", "CLOUDS"); tx.noise_scale = 0.3

def ring(name, z, r, minor, mt, xs=1.0, ys=0.9, y0=0.03):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=72, radius=r)
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = link(bpy.data.objects.new(name, me_)); o.location = (0, y0, z); o.scale = (xs, ys, 1)
    sk = o.modifiers.new("skin", "SKIN") if False else None
    # tube via curve instead
    return o
def tube_ring(name, z, r, minor, mt, xs=1.0, ys=0.9, y0=0.03):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp_ = cu.splines.new("POLY"); K = 72; sp_.points.add(K - 1)
    for k, t in enumerate(np.linspace(0, 2 * math.pi, K, endpoint=False)):
        sp_.points[k].co = (math.cos(t) * r * xs, math.sin(t) * r * ys + y0, z, 1)
    sp_.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(mt); return o

tube_ring("Collar", 1.165, 0.128, 0.014, gold, xs=1.0, ys=0.9)
for sd in (-1, 1):
    sh = sphere(f"Shoulder{sd}", (sd * 0.215, 0.015, 1.04), (0.14, 0.115, 0.07), 32, 16); sh.rotation_euler = (0, math.radians(sd * 22), 0); sh.data.materials.append(mantle_m)
    tube_ring(f"ShTrim{sd}", 1.0, 0.1, 0.0, gold).hide_render = True
# shoulders / arms (sleeves toward the staff and the knee)
def sleeve(name, p0, p1, r):
    o = cyl(name, p0, p1, r * 1.25, r * 0.9, 20); o.data.materials.append(robe)
    m = o.modifiers.new("sub", "SUBSURF"); m.levels = 1; m.render_levels = 2
    d = o.modifiers.new("fold", "DISPLACE"); d.texture = tx; d.strength = 0.015
    return o
sleeve("SleeveR", (0.2, 0.0, 1.0), (0.33, -0.33, 0.92), 0.075)
sleeve("SleeveL", (-0.2, 0.0, 1.0), (-0.3, -0.34, 0.62), 0.075)
def hand(name, c, rot, sc_=1.0):
    g = sphere(name, c, (0.045 * sc_, 0.032 * sc_, 0.028 * sc_), 24, 12); g.data.materials.append(skin); g.rotation_euler = rot
    for k in range(4):
        f = cyl(f"{name}_f{k}", (c[0] - 0.02 + k * 0.014, c[1] - 0.02, c[2] - 0.005), (c[0] - 0.02 + k * 0.014, c[1] - 0.075, c[2] - 0.02), 0.0085, 0.0065, 10)
        f.data.materials.append(skin)
hand("HandR", (0.335, -0.36, 0.92), (0, 0, 0)); hand("HandL", (-0.30, -0.37, 0.61), (0.3, 0, 0))
# staff
st = cyl("Staff", (0.365, -0.31, -0.1), (0.40, -0.26, 2.05), 0.021, 0.026, 14); st.data.materials.append(wood)
for z in (0.9, 1.25, 1.6, 1.95):
    kn = sphere("knot", (0.37 + 0.035 * (z / 2), -0.30 + 0.05 * (z / 2), z), (0.034, 0.032, 0.05), 16, 8); kn.data.materials.append(wood)
# ------------------------------------------------------------------ campfire
FY = -0.62
logs = []
for i, (ang, off) in enumerate(((20, 0.0), (80, 0.02), (140, 0.0), (-40, 0.03), (-100, 0.0))):
    ar = math.radians(ang); c = Vector((0.0, FY, 0.07)); d = Vector((math.cos(ar), math.sin(ar), 0.35))
    lg = cyl(f"Log{i}", c - d * 0.34, c + d * 0.34, 0.045, 0.04, 12); lg.data.materials.append(bark); logs.append(lg)
sp = np.random.default_rng(a.fire)
flames = []
fm = bpy.data.materials.new("Flame"); fm.use_nodes = True; n, l = nodes(fm)
for x in list(n): n.remove(x)
tcn = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tcn.outputs["Generated"], sep.inputs[0])
rampf = n.new("ShaderNodeValToRGB"); rampf.color_ramp.elements[0].position = 0.0; rampf.color_ramp.elements[0].color = (1.0, 0.95, 0.6, 1)
e2 = rampf.color_ramp.elements.new(0.45); e2.color = (1.0, 0.42, 0.06, 1); rampf.color_ramp.elements[-1].color = (0.8, 0.12, 0.02, 1)
l.new(sep.outputs["Z"], rampf.inputs["Fac"])
em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 9.0; l.new(rampf.outputs["Color"], em.inputs["Color"])
tr = n.new("ShaderNodeBsdfTransparent"); mixn = n.new("ShaderNodeMixShader")
fade = n.new("ShaderNodeMath"); fade.operation = "SUBTRACT"; fade.inputs[0].default_value = 1.0; l.new(sep.outputs["Z"], fade.inputs[1])
nzf = n.new("ShaderNodeTexNoise"); nzf.inputs["Scale"].default_value = 6.0; nzf.inputs["Detail"].default_value = 3
l.new(tcn.outputs["Object"], nzf.inputs["Vector"])
mulf = n.new("ShaderNodeMath"); mulf.operation = "MULTIPLY"; l.new(fade.outputs[0], mulf.inputs[0]); l.new(nzf.outputs["Fac"], mulf.inputs[1])
mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 2.4; l.new(mulf.outputs[0], mm.inputs[0])
l.new(mm.outputs[0], mixn.inputs[0]); l.new(tr.outputs[0], mixn.inputs[1]); l.new(em.outputs[0], mixn.inputs[2])
oo = n.new("ShaderNodeOutputMaterial"); l.new(mixn.outputs[0], oo.inputs["Surface"])
for k in range(0):
    ang = sp.uniform(0, 2 * math.pi); r = sp.uniform(0, 0.09); h = sp.uniform(0.28, 0.6) * (1.2 - r * 4) * 1.55
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=14, radius1=sp.uniform(0.05, 0.085), radius2=0.004, depth=h)
    for v in bm.verts:
        t = (v.co.z + h / 2) / h; v.co.x += math.sin(t * 5 + k + a.fire * 1.7) * 0.03 * t; v.co.y += math.cos(t * 4 + k * 1.3 + a.fire) * 0.03 * t
        v.co.z += h / 2
    me = bpy.data.meshes.new("fl"); bm.to_mesh(me); bm.free()
    fo = link(bpy.data.objects.new("Flame", me)); fo.location = (math.cos(ang) * r, FY + math.sin(ang) * r, 0.1); fo.data.materials.append(fm)
    flames.append(fo)
# ------------------------------------------------------------------ forest + lights + camera
tree_m = bark
for i in range(34):
    x = sp.uniform(-9, 9) if i else 1.4; y = sp.uniform(2.0, 13.0); r = sp.uniform(0.18, 0.5)
    tr_ = cyl(f"Tree{i}", (x, y, 0), (x + sp.uniform(-0.2, 0.2), y, 9), r, r * 0.7, 10); tr_.data.materials.append(tree_m)
ground = mesh_from("Ground", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)]); ground.data.materials.append(mat("Ground", (0.012, 0.014, 0.01), 0.95))
def light(kind, loc, color, power, size=0.2, rot=None):
    ld = bpy.data.lights.new(kind, kind); ld.color = color; ld.energy = power
    if kind == "POINT": ld.shadow_soft_size = size
    if kind == "AREA": ld.size = size
    o = link(bpy.data.objects.new(kind, ld)); o.location = loc
    if rot: o.rotation_euler = rot
    return o
fire_l = light("POINT", (0.0, -0.5, 0.45), (1.0, 0.43, 0.12), 24 + 3 * math.sin(a.fire * 1.9), 0.12)
light("AREA", (-0.55, -1.25, 1.05), (1.0, 0.55, 0.25), 55, 0.7, (math.radians(84), 0, math.radians(-22)))
light("POINT", (0.4, -1.1, 1.5), (1.0, 0.6, 0.3), 7, 0.2)
light("AREA", (-3.0, 3.5, 4.0), (0.45, 0.6, 1.0), 900, 4.0, (math.radians(-55), 0, math.radians(-150)))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; wn, wl = nodes_ = w.node_tree.nodes, w.node_tree.links
bgn = wn["Background"]; bgn.inputs["Color"].default_value = (0.012, 0.018, 0.04, 1); bgn.inputs["Strength"].default_value = 0.9
vs = wn.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.0012; vs.inputs["Anisotropy"].default_value = 0.35
wl.new(vs.outputs[0], wn["World Output"].inputs["Volume"])
cam = bpy.data.cameras.new("Cam"); cam.lens = 44; cam.sensor_fit = "VERTICAL"; cam.sensor_width = 36; cam.sensor_height = 36
cam.dof.use_dof = True; cam.dof.focus_distance = (1.88 if a.cam == 'wide' else 1.33); cam.dof.aperture_fstop = 2.4
co = link(bpy.data.objects.new("Cam", cam)); co.location = tuple(CAM_POS); co.rotation_euler = (math.radians(90), 0, 0); sc.camera = co
# ------------------------------------------------------------------ layer handling + render
if a.layer == "fire":
    for o in sc.objects:
        if o.type == "MESH" and not o.name.startswith("Flame"): o.is_holdout = True
elif a.layer == "base":
    for o in flames: o.hide_render = True
for o in sc.objects:
    if o.name.startswith("Flame"): o.visible_shadow = False
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.volume_bounces = 1; sc.cycles.transparent_max_bounces = 8
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
sc.render.resolution_percentage = int(round(a.scale * 100))
sc.render.film_transparent = (a.layer == "fire")
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except Exception: pass
sc.render.filepath = a.out
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
bpy.ops.render.render(write_still=True)
print("MAGE RENDER DONE", a.out)
