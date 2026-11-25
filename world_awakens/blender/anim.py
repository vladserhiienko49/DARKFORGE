"""Timeline, knight animation, camera, 3D titles, eye, final title stage."""
import math, os, json
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from common import *
import knight as K

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
GITHUB_URL = ""   # set to a real repository URL to show it on screen (left empty on purpose)

# ---------------------------------------------------------------- timeline (seconds)
WALK_SEGS = [(-1.0, 9.3), (11.2, 20.2)]      # walking intervals
VMAX = 1.0                                    # m/s
STRIDE = 1.45                                 # metres per full cycle
TURN = (20.4, 21.9)
EYE_GLOW = 31.2
EYE_OPEN = (37.7, 38.4)
T_STAGE = 40.3
TITLES = [  # text, lines, t_in, t_out, kind
    ("t1", ["EVERY WORLD BEGINS", "WITH A DREAM."], 0.9, 5.2, "sky"),
    ("t2", ["I BUILT THIS WORLD", "FROM NOTHING."], 6.9, 11.6, "field"),
    ("t3a", ["ITS LANDS."], 12.4, 17.6, "ruin"),
    ("t3b", ["ITS STORIES."], 13.7, 17.6, "ruin"),
    ("t3c", ["ITS BATTLES."], 15.0, 17.6, "ruin"),
    ("t4", ["I MADE THIS GAME", "FOR YOU."], 22.2, 25.0, "front"),
    ("t5", ["FOLLOW THE", "JOURNEY."], 25.2, 28.2, "front"),
    ("t6", ["FIND THE PROJECT", "ON GITHUB."], 28.4, 31.4, "front"),
]

def walk_factor(t):
    f = 0.0
    for a, b in WALK_SEGS:
        f = max(f, smooth(seg(t, a, a + 0.7)) * (1 - smooth(seg(t, b - 0.7, b))))
    return f

# integrate root motion once
_TS = np.arange(-2.0, DUR + 2.0, 1.0 / (FPS * 4))
_V = np.array([walk_factor(t) * VMAX for t in _TS])
_Y = np.cumsum(_V) / (FPS * 4)
_Y -= np.interp(0.0, _TS, _Y)
_PH = _Y / STRIDE * 2 * math.pi

def turn_yaw():
    """yaw (rad) the knight turns to face the camera at the end of TURN."""
    return math.radians(38.0)

def knight_state(t):
    y = float(np.interp(t, _TS, _Y))
    x = 0.35 * math.sin(y * 0.11)
    yaw = turn_yaw() * smoother(seg(t, *TURN))
    return Vector((x, y, 0.0)), yaw, float(np.interp(t, _TS, _PH)), walk_factor(t)

def ground_z(x, y):
    import world
    return world.height_at(x, y)

# ---------------------------------------------------------------- pose helper
def set_bone(arm, name, R):
    """R: rotation (Matrix 3x3 or Euler) expressed in armature rest axes, relative to parent."""
    pb = arm.pose.bones[name]
    B = pb.bone.matrix_local.to_3x3()
    if isinstance(R, Euler):
        R = R.to_matrix()
    Lm = B.inverted() @ R @ B
    pb.rotation_quaternion = Lm.to_quaternion()

def ex(a=0.0, b=0.0, c=0.0):
    return Euler((a, b, c), "XYZ")

def animate_knight(arm, scene):
    gz0 = ground_z(0, 0)
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        pos, yaw, ph, a = knight_state(t)
        gz = ground_z(pos.x, pos.y)
        # turning shuffle steps
        tk = seg(t, *TURN)
        shuffle = math.sin(tk * math.pi) * 0.55
        ph_s = ph + tk * 2 * math.pi * 1.0
        amp = max(a, shuffle)
        php = ph if a >= shuffle else ph_s
        bob = 0.022 * amp * math.cos(2 * php)
        breath = math.sin(t * 2 * math.pi / 4.2) * (1 - smooth(seg(t, 30.0, 31.5)))
        arm.location = (pos.x, pos.y, gz + bob - 0.01 * amp)
        arm.rotation_euler = (0, 0, yaw)
        arm.keyframe_insert("location", frame=f)
        arm.keyframe_insert("rotation_euler", frame=f)
        s = math.sin(php)
        # hips / spine
        set_bone(arm, "hips", ex(0.03 * amp, 0.035 * amp * s, 0.07 * amp * s))
        set_bone(arm, "spine", ex(0.04 * amp + 0.012 * breath, 0, -0.05 * amp * s))
        set_bone(arm, "chest", ex(0.015 * breath, -0.02 * amp * s, -0.03 * amp * s))
        # head: look targets
        look_yaw = 0.0; look_pitch = 0.0
        look_yaw += 0.16 * smooth(seg(t, 9.5, 10.3)) * (1 - smooth(seg(t, 11.0, 11.8)))     # castle (ahead-left)
        look_pitch += 0.06 * smooth(seg(t, 9.5, 10.3)) * (1 - smooth(seg(t, 11.0, 11.8)))
        look_yaw += 0.55 * smooth(seg(t, 12.6, 13.6)) * (1 - smooth(seg(t, 16.8, 17.8)))   # ruins (left)
        look_yaw += -0.35 * smooth(seg(t, 20.0, 20.6)) * (1 - smooth(seg(t, 20.9, 21.9)))  # head leads the turn
        # nods synced to narration
        for tn in (22.25, 25.1, 28.45):
            look_pitch -= 0.07 * math.sin(math.pi * seg(t, tn, tn + 0.7))
        micro = 0.012 * math.sin(t * 0.9) + 0.008 * math.sin(t * 2.3 + 1)
        micro *= 1 - smooth(seg(t, 30.0, 31.5))
        set_bone(arm, "neck", ex(look_pitch * 0.4, 0, look_yaw * 0.4))
        set_bone(arm, "head", ex(look_pitch * 0.6 + micro, 0, look_yaw * 0.6 + micro))
        # legs
        for side, sg, off in (("R", 1, 0.0), ("L", -1, math.pi)):
            p = php + off
            thigh = amp * (0.36 * math.sin(p) + 0.05)
            knee = -amp * (0.06 + 0.62 * max(0.0, math.cos(p + 0.35)) ** 1.6)
            foot = -(thigh + knee) * 0.75 + amp * 0.12 * max(0, -math.sin(p))
            set_bone(arm, f"thigh.{side}", ex(thigh, 0, 0))
            set_bone(arm, f"shin.{side}", ex(knee, 0, 0))
            set_bone(arm, f"foot.{side}", ex(foot, 0, 0))
        # arms
        for side, sg, off in (("R", 1, math.pi), ("L", -1, 0.0)):
            p = php + off
            swing = amp * 0.26 * math.sin(p)
            ua = ex(swing + 0.03, 0.10 * -sg, 0)
            fa = ex(0.22 + amp * 0.12 * max(0, math.sin(p)), 0, 0)
            hd = ex(0.05, 0, 0)
            if side == "R":
                # gesture: open hand toward viewer on "I made this game for you"
                g = smooth(seg(t, 22.1, 22.8)) * (1 - smooth(seg(t, 24.3, 25.1)))
                g2 = 0.5 * smooth(seg(t, 25.4, 26.0)) * (1 - smooth(seg(t, 27.2, 27.9)))
                gg = max(g, g2)
                ua = ex(swing + 0.03 + 0.55 * gg, -0.10 - 0.12 * gg, 0.15 * gg)
                fa = ex(0.22 + 1.05 * gg, 0, 0.25 * gg)
                hd = ex(0.05 - 0.3 * gg, 0, 0)
            else:
                # left hand rests near the sword hilt when standing
                st = 1 - amp
                ua = ex(swing + 0.03 + 0.12 * st, 0.10 + 0.05 * st, 0)
                fa = ex(0.22 + 0.35 * st, 0, -0.2 * st)
            set_bone(arm, f"upper_arm.{side}", ua)
            set_bone(arm, f"forearm.{side}", fa)
            set_bone(arm, f"hand.{side}", hd)
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f)

# ---------------------------------------------------------------- camera
def cam_path(t):
    """returns (cam location, target, lens, fstop, focus_dist)."""
    pos, yaw, ph, a = knight_state(t)
    gz = ground_z(pos.x, pos.y)
    K0 = Vector((pos.x, pos.y, gz))
    fwd = Vector((-math.sin(yaw), math.cos(yaw), 0))
    right = Vector((math.cos(yaw), math.sin(yaw), 0))
    head = K0 + Vector((0, 0, 1.78))
    def orbit(theta, r, h):
        # theta: 0 = behind, 90 = his right side, 180 = in front
        th = math.radians(theta)
        d = -fwd * math.cos(th) + right * math.sin(th)
        return K0 + d * r + Vector((0, 0, h))
    lens, fstop = 30.0, 2.8
    if t < 5.0:
        k = smooth(seg(t, 0, 5))
        loc = orbit(lerp(8, 18, k), lerp(3.6, 3.2, k), lerp(0.72, 1.05, k))
        tgt = K0 + fwd * 7 + Vector((0, 0, lerp(2.0, 2.0, k)))
        lens = 26
    elif t < 12.0:
        k = smoother(seg(t, 5, 11.5))
        loc = orbit(lerp(18, 40, k), lerp(3.2, 3.4, k), lerp(1.05, 1.45, k))
        castle_dir = (Vector((-120, 600, 60)) - K0).normalized()
        tgt = K0 + Vector((0, 0, 1.45)) + (fwd * 2.5).lerp(castle_dir * 2.2, smooth(seg(t, 7.5, 10.0)))
        lens = lerp(26, 30, k)
    elif t < 22.0:
        k = smoother(seg(t, 12, 21.6))
        loc = orbit(lerp(40, 158, k), lerp(3.4, 2.7, k), lerp(1.45, 1.66, k))
        tgt = K0 + Vector((0, 0, lerp(1.45, 1.6, k)))
        lens = lerp(30, 38, k)
    elif t < 30.5:
        k = smooth(seg(t, 22, 30.5))
        th = 180.0 - 4.0 * (1 - smooth(seg(t, 22, 23.5)))
        loc = orbit(th, lerp(2.7, 1.95, k), 1.72)
        tgt = K0 + Vector((0, 0, lerp(1.56, 1.66, k)))
        lens = 38
    else:
        eye = arm_eye_world(t)
        k1 = smoother(seg(t, 30.5, 35.5))
        k2 = smoother(seg(t, 35.5, 38.0))
        k3 = smoother(seg(t, 38.0, 40.3))
        front = orbit(180, 1.95, 1.72)
        d1 = lerp(1.0, 0.36, k1)
        d2 = lerp(d1, 0.11, k2)
        d3 = lerp(d2, 0.026, k3 ** 0.8)
        aim = eye
        loc_axis = eye + fwd * d3 + Vector((0, 0, 0.002))
        loc = front.lerp(loc_axis, smoother(seg(t, 30.5, 34.0))) if t < 34.0 else loc_axis
        tgt = (K0 + Vector((0, 0, 1.66))).lerp(aim, smoother(seg(t, 30.5, 34.0)))
        lens = lerp(38, 50, k1)
        lens = lerp(lens, 60, k2)
        fstop = lerp(lerp(2.8, 5.6, k2), 11.0, k3)
    return loc, tgt, lens, fstop

_EYE_CACHE = {}
def arm_eye_world(t):
    """approximate world position of the eye from root transform (head motion is tiny after 31 s)."""
    pos, yaw, ph, a = knight_state(t)
    gz = ground_z(pos.x, pos.y)
    R = Matrix.Rotation(yaw, 3, "Z")
    return Vector((pos.x, pos.y, gz)) + R @ K.EYE_POS

def animate_camera(cam, scene):
    cd = cam.data
    cd.dof.use_dof = True
    cd.clip_start = 0.002
    cd.clip_end = 12000
    for f in range(1, int(T_STAGE * FPS) + 2):
        t = (f - 1) / FPS
        loc, tgt, lens, fstop = cam_path(t)
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cd.lens = lens
        cd.dof.aperture_fstop = fstop
        focus = (cam_focus(t) - loc).length
        cd.dof.focus_distance = focus
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cd.keyframe_insert("lens", frame=f)
        cd.dof.keyframe_insert("aperture_fstop", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)

def cam_focus(t):
    pos, yaw, ph, a = knight_state(t)
    gz = ground_z(pos.x, pos.y)
    if t >= 30.5:
        loc = cam_path(t)[0]
        e = arm_eye_world(t)
        return e + (loc - e).normalized() * 0.0105 * smooth(seg(t, 34.0, 38.0))
    return Vector((pos.x, pos.y, gz + 1.5))

# ---------------------------------------------------------------- 3D titles
def title_material(name, dark=False):
    m = new_mat(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (900, 0))
    geo = node(nt, "ShaderNodeNewGeometry", (-900, 0))
    vt = node(nt, "ShaderNodeVectorTransform", (-700, 0)); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"
    lnk(nt, geo.outputs["Normal"], vt.inputs["Vector"])
    sep = node(nt, "ShaderNodeSeparateXYZ", (-500, 0)); lnk(nt, vt.outputs["Vector"], sep.inputs[0])
    face = node(nt, "ShaderNodeMapRange", (-300, 0)); face.inputs["From Min"].default_value = 0.6; face.inputs["From Max"].default_value = 0.9
    lnk(nt, sep.outputs["Z"], face.inputs["Value"])
    gold = node(nt, "ShaderNodeBsdfPrincipled", (-100, 250))
    gold.inputs["Base Color"].default_value = (1.0, 0.66, 0.28, 1); gold.inputs["Metallic"].default_value = 1.0
    gold.inputs["Roughness"].default_value = 0.2
    gold.inputs["Emission Color"].default_value = (1.0, 0.62, 0.22, 1); gold.inputs["Emission Strength"].default_value = 2.2
    ivory = node(nt, "ShaderNodeBsdfPrincipled", (-100, -150))
    ivory.inputs["Base Color"].default_value = (0.95, 0.92, 0.86, 1); ivory.inputs["Roughness"].default_value = 0.3
    ivory.inputs["Metallic"].default_value = 0.0
    ivory.inputs["Emission Color"].default_value = (1.0, 0.95, 0.88, 1); ivory.inputs["Emission Strength"].default_value = 3.2
    if dark:
        ivory.inputs["Base Color"].default_value = (0.035, 0.028, 0.024, 1); ivory.inputs["Metallic"].default_value = 0.7
        ivory.inputs["Roughness"].default_value = 0.32; ivory.inputs["Emission Strength"].default_value = 0.0
        gold.inputs["Emission Strength"].default_value = 4.5
    mx = node(nt, "ShaderNodeMixShader", (300, 0))
    lnk(nt, face.outputs["Result"], mx.inputs["Fac"])
    lnk(nt, gold.outputs["BSDF"], mx.inputs[1]); lnk(nt, ivory.outputs["BSDF"], mx.inputs[2])
    tr = node(nt, "ShaderNodeBsdfTransparent", (300, -250))
    al = node(nt, "ShaderNodeValue", (300, 250)); al.name = "Alpha"; al.outputs[0].default_value = 0.0
    mx2 = node(nt, "ShaderNodeMixShader", (600, 0))
    lnk(nt, al.outputs[0], mx2.inputs["Fac"])
    lnk(nt, tr.outputs["BSDF"], mx2.inputs[1]); lnk(nt, mx.outputs["Shader"], mx2.inputs[2])
    lnk(nt, mx2.outputs["Shader"], out.inputs["Surface"])
    return m

def make_text(name, lines, size, coll, font, extrude=0.1, bevel=0.02, spacing=1.05):
    objs = []
    for i, ln in enumerate(lines):
        cu = bpy.data.curves.new(f"{name}_{i}", "FONT")
        cu.body = ln
        cu.font = font
        cu.size = size
        cu.extrude = extrude
        cu.bevel_depth = bevel
        cu.bevel_resolution = 3
        cu.align_x = "CENTER"; cu.align_y = "CENTER"
        cu.space_character = 1.06
        cu.resolution_u = 6
        ob = bpy.data.objects.new(f"{name}_{i}", cu)
        link(ob, coll)
        ob.location = (0, -i * size * spacing, 0)
        objs.append(ob)
    root = bpy.data.objects.new(name, None)
    link(root, coll)
    for o in objs:
        o.parent = root
    mat = title_material(name + "_mat", dark=name in ("t1", "t2"))
    for o in objs:
        o.data.materials.append(mat)
    return root, objs, mat

def facing_rot(pos, cam_loc):
    d = (cam_loc - pos)
    d.z = 0
    yaw = math.atan2(-d.x, d.y)
    return Euler((math.pi / 2, 0, yaw + math.pi), "XYZ")

RUIN_W = 1.0
def build_titles(coll):
    global RUIN_W
    font = bpy.data.fonts.load(os.path.join(FONT_DIR, "Cinzel-Black.ttf"))
    made = []
    titles = list(TITLES)
    if GITHUB_URL:
        titles.append(("t7", [GITHUB_URL.replace("https://", "")], 29.2, 31.4, "front_small"))
    for name, lines, t_in, t_out, kind in titles:
        tm = (t_in + t_out) / 2
        cam_loc, tgt, _, _ = cam_path(t_in + 0.6)
        pos, yaw, ph, a = knight_state(t_in)
        gz = ground_z(pos.x, pos.y)
        fwd = Vector((-math.sin(yaw), math.cos(yaw), 0))
        cl_, tg_, lens_, _ = cam_path(tm)
        vdir = (tg_ - cl_).normalized()
        upc = (Vector((0, 0, 1)) - vdir * vdir.z).normalized()
        tanv = 12.0 / lens_
        spec = {"sky": (46.0, 0.52, 0.22, 0.045), "field": (24.0, 0.50, 0.22, 0.045),
                "front": (1.05, 0.60, 0.18, 0.04), "front_small": (1.05, 0.40, 0.1, 0.02)}
        if kind == "ruin":
            idx = "abc".index(name[-1])
            D, sy, ext, bev = 6.0, 0.70 - idx * 0.16, 0.2, 0.04
        else:
            D, sy, ext, bev = spec[kind]
        dirp = (vdir + upc * tanv * sy).normalized()
        P = cl_ + dirp * D
        size = 1.0
        root, objs, mat = make_text(name, lines, size, coll, font, ext, bev)
        for o in objs:
            o.data.extrude = ext; o.data.bevel_depth = bev
        look_from, _tg, lens_m, _fs = cam_path(tm)
        bpy.context.view_layer.update()
        wmax = max(o.dimensions.x for o in objs)
        D = (look_from - P).length
        D = (cl_ - P).length
        frame_w = D * 13.5 / lens_
        frac = {"sky": 0.9, "field": 0.84, "ruin": 0.6, "front": 0.84, "front_small": 0.8}[kind]
        fit = frac * frame_w / wmax
        if kind == "ruin":
            fit = 0.6 * frame_w / (wmax * len("ITS BATTLES.") / len(lines[0]))
        size *= fit
        rot = facing_rot(P, look_from)
        # face camera fully (including pitch)
        d = (look_from - P).normalized()
        q = d.to_track_quat("Z", "Y")
        root.rotation_euler = q.to_euler()
        n_lines = len(lines)
        center_off = Vector((0, size * 1.05 * (n_lines - 1) / 2, 0))
        al = mat.node_tree.nodes["Alpha"]
        # animation: rise out of the ground / approach, then fly toward the camera on exit
        for f in range(T(t_in) - 2, T(t_out) + 14):
            t = (f - 1) / FPS
            k_in = smoother(seg(t, t_in, t_in + 1.1))
            k_out = smooth(seg(t, t_out - 0.25, t_out + 0.35))
            cl = cam_path(t)[0]
            to_cam = (cl - P)
            if kind == "field":
                off = Vector((0, 0, -2.6 * (1 - k_in)))
            elif kind == "sky":
                off = Vector((0, 0, -1.2 * (1 - k_in))) - to_cam.normalized() * 6 * (1 - k_in)
            else:
                off = -to_cam.normalized() * 0.5 * (1 - k_in)
            off += to_cam * (0.92 * k_out ** 1.5)
            root.location = P + off + (root.rotation_euler.to_matrix() @ center_off)
            sc_ = lerp(0.82, 1.0, k_in) * fit
            root.scale = (sc_, sc_, sc_)
            tilt = (1 - k_in) * (-0.9 if kind == "field" else 0.25)
            q2 = d.to_track_quat("Z", "Y") @ Quaternion((1, 0, 0), tilt)
            root.rotation_euler = q2.to_euler()
            root.keyframe_insert("location", frame=f); root.keyframe_insert("scale", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            al.outputs[0].default_value = k_in * (1 - smooth(seg(t, t_out - 0.1, t_out + 0.3)))
            al.outputs[0].keyframe_insert("default_value", frame=f)
        for o in objs:
            o.visible_shadow = True
        # hide outside its window
        for o in [root] + objs:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
            o.hide_render = False; o.keyframe_insert("hide_render", frame=max(1, T(t_in) - 2))
            o.hide_render = True; o.keyframe_insert("hide_render", frame=T(t_out + 0.3))  # alpha is 0 here; avoids transparent-bounce black when text passes the lens
        made.append(root)
    return made

# ---------------------------------------------------------------- eye animation
def animate_eye(eye, lids, eyelight):
    mat = eye.data.materials[0]
    glow = mat.node_tree.nodes["Glow"].outputs[0]
    pw = mat.node_tree.nodes["PupilWidth"].outputs[0]
    up, dn = lids
    keys_glow = [(0, 0), (EYE_GLOW, 0), (33.0, 0.5), (35.5, 1.3), (37.6, 2.0), (38.4, 4.0), (39.6, 6.0), (40.3, 7.0)]
    keys_light = [(0, 0), (EYE_GLOW, 0), (33.0, 0.004), (35.5, 0.012), (37.6, 0.02), (38.4, 0.05), (40.3, 0.08)]
    keys_pupil = [(0, 0.24), (38.6, 0.24), (39.4, 0.09), (40.3, 0.075)]
    def interp(keys, t):
        for (a, va), (b, vb) in zip(keys[:-1], keys[1:]):
            if a <= t <= b:
                return lerp(va, vb, smooth((t - a) / (b - a)))
        return keys[-1][1] if t > keys[-1][0] else keys[0][1]
    for f in range(T(30.0), T(T_STAGE) + 2):
        t = (f - 1) / FPS
        glow.default_value = interp(keys_glow, t); glow.keyframe_insert("default_value", frame=f)
        pw.default_value = interp(keys_pupil, t); pw.keyframe_insert("default_value", frame=f)
        eyelight.data.energy = interp(keys_light, t); eyelight.data.keyframe_insert("energy", frame=f)
        crack = smooth(seg(t, 33.0, 35.0)) * 0.10
        op = smoother(seg(t, *EYE_OPEN))
        a_up = lerp(-0.70 + crack, 0.75, op)
        a_dn = math.pi + lerp(0.70 - crack, -0.75, op)
        up.rotation_euler = (a_up, 0, 0); dn.rotation_euler = (a_dn, 0, 0)
        up.keyframe_insert("rotation_euler", frame=f); dn.keyframe_insert("rotation_euler", frame=f)
    # before eye scene: lids closed
    for o, v in ((up, -0.7), (dn, math.pi + 0.7)):
        o.rotation_euler = (v, 0, 0); o.keyframe_insert("rotation_euler", frame=1)

# ---------------------------------------------------------------- final title stage
def build_stage(coll, steel):
    font = bpy.data.fonts.load(os.path.join(FONT_DIR, "Cinzel-Black.ttf"))
    font2 = bpy.data.fonts.load(os.path.join(FONT_DIR, "Cinzel-Bold.ttf"))
    O = Vector((0, -900, -400))
    box = prim("cube", "stage_box", coll, size=60, location=O)
    set_mat(box, principled("StageBlack", (0.0, 0.0, 0.0), 0, 1.0))
    # title
    cu = bpy.data.curves.new("DARKFORGE", "FONT"); cu.body = "DARKFORGE"; cu.font = font
    cu.size = 0.158; cu.extrude = 0.026; cu.bevel_depth = 0.004; cu.bevel_resolution = 4
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = 1.05
    ti = bpy.data.objects.new("Title_DARKFORGE", cu); link(ti, coll)
    ti.location = O + Vector((0, 0, 0.07)); ti.rotation_euler = (math.pi / 2, 0, 0)
    cu.materials.append(K.armor_material("TitleSteel", (0.2, 0.2, 0.22), (0.85, 0.8, 0.75)))
    cu2 = bpy.data.curves.new("SUB", "FONT"); cu2.body = "THE WORLD IS ONLY BEGINNING."; cu2.font = font2
    cu2.size = 0.05; cu2.extrude = 0.004; cu2.bevel_depth = 0.0007
    cu2.align_x = "CENTER"; cu2.align_y = "CENTER"; cu2.space_character = 1.12
    sub = bpy.data.objects.new("Title_Sub", cu2); link(sub, coll)
    sub.location = O + Vector((0, 0, -0.085)); sub.rotation_euler = (math.pi / 2, 0, 0)
    sm = principled("SubIvory", (0.9, 0.85, 0.78), 0, 0.4, emis=(1.0, 0.82, 0.62), es=0.0)
    cu2.materials.append(sm)
    # lights
    lights = []
    for nm, loc, rot, col_, en, size in (("rimL", (-1.2, 0.6, 0.7), None, (1.0, 0.45, 0.12), 0.0, 0.4),
                                           ("rimR", (1.2, 0.5, 0.6), None, (1.0, 0.5, 0.15), 0.0, 0.4),
                                           ("key", (0.4, -2.0, 1.2), None, (0.75, 0.8, 1.0), 0.0, 1.0),
                                           ("under", (0, -0.8, -0.7), None, (1.0, 0.35, 0.08), 0.0, 0.6)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.size = size; ld.color = col_; ld.energy = en
        lo = bpy.data.objects.new(nm, ld); link(lo, coll)
        lo.location = O + Vector(loc)
        lo.rotation_euler = (O + Vector((0, 0, 0.03)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        lights.append(lo)
    # animate light up + subtitle
    targets = {"rimL": 60, "rimR": 60, "key": 40, "under": 12}
    for f in range(T(T_STAGE) - 1, NF + 1):
        t = (f - 1) / FPS
        k = smooth(seg(t, T_STAGE + 0.15, T_STAGE + 1.6))
        flick = 1 + 0.04 * math.sin(t * 17) * math.sin(t * 7.3)
        for lo in lights:
            lo.data.energy = targets[lo.name] * k * flick
            lo.data.keyframe_insert("energy", frame=f)
        e = sm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        e.default_value = 1.3 * smooth(seg(t, T_STAGE + 1.4, T_STAGE + 2.4))
        e.keyframe_insert("default_value", frame=f)
        a = sm.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
        a.default_value = smooth(seg(t, T_STAGE + 1.4, T_STAGE + 2.2))
        a.keyframe_insert("default_value", frame=f)
        ti.location = O + Vector((0, 0.06 * (1 - smoother(seg(t, T_STAGE, T_STAGE + 3.0))), 0.07))
        ti.keyframe_insert("location", frame=f)
    return O

def animate_stage_camera(cam, O):
    cd = cam.data
    for f in range(T(T_STAGE), NF + 1):
        t = (f - 1) / FPS
        k = smoother(seg(t, T_STAGE, DUR))
        cam.location = O + Vector((0, -lerp(3.3, 3.05, k), 0.03))
        cam.rotation_euler = (O + Vector((0, 0, 0.03)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cd.lens = 42; cd.dof.aperture_fstop = 5.6; cd.dof.focus_distance = (cam.location - O).length
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
        cd.keyframe_insert("lens", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)

def world_dimming(sun, world_bg):
    for f in range(T(28.0), T(T_STAGE) + 1, 3):
        t = (f - 1) / FPS
        k = smooth(seg(t, 29.5, 34.0))
        sun.data.energy = lerp(5.5, 1.1, k); sun.data.keyframe_insert("energy", frame=f)
        world_bg.inputs["Strength"].default_value = lerp(0.42, 0.16, k)
        world_bg.inputs["Strength"].keyframe_insert("default_value", frame=f)

def light_link_eye(sun, objs):
    c = bpy.data.collections.new("SunExcluded")
    for o in objs:
        c.objects.link(o)
    sun.light_linking.receiver_collection = c
    for item in c.collection_objects:
        item.light_linking.link_state = "EXCLUDE"

def export_camera(cam, scene, path):
    data = []
    for f in range(1, NF + 1):
        scene.frame_set(f)
        mw = cam.matrix_world
        data.append(dict(f=f, m=[list(r) for r in mw], lens=cam.data.lens, sh=cam.data.sensor_height))
    json.dump(data, open(path, "w"))
