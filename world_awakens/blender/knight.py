"""DARKFORGE knight: modeled armor (primitives + bevel/subsurf), PBR steel with scratches & edge wear,
armature rig, cloth cape, glowing eye inside the helmet."""
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from common import *

# bones: name -> (head, tail, parent)
BONES = {
    "hips": ((0, 0, 1.00), (0, 0, 1.12), None),
    "spine": ((0, 0, 1.12), (0, 0, 1.34), "hips"),
    "chest": ((0, 0, 1.34), (0, 0, 1.54), "spine"),
    "neck": ((0, 0, 1.54), (0, 0, 1.64), "chest"),
    "head": ((0, 0, 1.64), (0, 0, 1.92), "neck"),
}
for s, sx in (("R", 1), ("L", -1)):
    BONES.update({
        f"upper_arm.{s}": ((0.245 * sx, 0, 1.47), (0.275 * sx, 0, 1.19), "chest"),
        f"forearm.{s}": ((0.275 * sx, 0, 1.19), (0.285 * sx, 0.02, 0.95), f"upper_arm.{s}"),
        f"hand.{s}": ((0.285 * sx, 0.02, 0.95), (0.285 * sx, 0.03, 0.84), f"forearm.{s}"),
        f"thigh.{s}": ((0.10 * sx, 0, 0.98), (0.11 * sx, 0, 0.55), "hips"),
        f"shin.{s}": ((0.11 * sx, 0, 0.55), (0.11 * sx, -0.01, 0.10), f"thigh.{s}"),
        f"foot.{s}": ((0.11 * sx, -0.01, 0.10), (0.11 * sx, 0.14, 0.03), f"shin.{s}"),
    })

EYE_POS = Vector((0.036, 0.098, 1.803))

# ---------------------------------------------------------------- materials
def armor_material(name="ArmorSteel", base=(0.085, 0.085, 0.095), wear=(0.5, 0.48, 0.46)):
    m = new_mat(name)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Metallic"].default_value = 1.0
    tc = node(nt, "ShaderNodeTexCoord", (-1800, 0))
    # scratches: two stretched wave/noise layers
    def scratch(loc, rot, scale, seed):
        mp = node(nt, "ShaderNodeMapping", (loc[0] - 400, loc[1]))
        mp.inputs["Rotation"].default_value = rot
        mp.inputs["Scale"].default_value = scale
        lnk(nt, tc.outputs["Object"], mp.inputs["Vector"])
        nz = node(nt, "ShaderNodeTexNoise", (loc[0] - 200, loc[1]), Scale=1.0, Detail=2.0, Distortion=0.0)
        nz.noise_dimensions = "4D"
        [i for i in nz.inputs if i.name == "W"][0].default_value = seed
        lnk(nt, mp.outputs["Vector"], nz.inputs["Vector"])
        mr = node(nt, "ShaderNodeMapRange", loc)
        mr.inputs["From Min"].default_value = 0.495; mr.inputs["From Max"].default_value = 0.5
        mr2 = node(nt, "ShaderNodeMapRange", (loc[0] + 150, loc[1]))
        mr2.inputs["From Min"].default_value = 0.5; mr2.inputs["From Max"].default_value = 0.505
        mr2.inputs["To Min"].default_value = 1; mr2.inputs["To Max"].default_value = 0
        lnk(nt, nz.outputs["Fac"], mr.inputs["Value"]); lnk(nt, nz.outputs["Fac"], mr2.inputs["Value"])
        mm = node(nt, "ShaderNodeMath", (loc[0] + 300, loc[1])); mm.operation = "MINIMUM"
        lnk(nt, mr.outputs["Result"], mm.inputs[0]); lnk(nt, mr2.outputs["Result"], mm.inputs[1])
        return mm.outputs["Value"]
    s1 = scratch((-1200, 400), (0.3, 0.2, 0.5), (900.0, 18.0, 18.0), 1.3)
    s2 = scratch((-1200, 150), (1.1, 0.4, -0.7), (700.0, 14.0, 14.0), 7.7)
    s3 = scratch((-1200, -100), (-0.5, 1.2, 0.2), (1300.0, 30.0, 30.0), 3.1)
    sm = node(nt, "ShaderNodeMath", (-700, 300)); sm.operation = "MAXIMUM"
    lnk(nt, s1, sm.inputs[0]); lnk(nt, s2, sm.inputs[1])
    sm2 = node(nt, "ShaderNodeMath", (-550, 300)); sm2.operation = "MAXIMUM"
    lnk(nt, sm.outputs["Value"], sm2.inputs[0]); lnk(nt, s3, sm2.inputs[1])
    # mask scratches by broad noise so they cluster
    cl = node(nt, "ShaderNodeTexNoise", (-900, -400), Scale=9.0, Detail=3.0)
    lnk(nt, tc.outputs["Object"], cl.inputs["Vector"])
    clm = node(nt, "ShaderNodeMapRange", (-700, -400))
    clm.inputs["From Min"].default_value = 0.42; clm.inputs["From Max"].default_value = 0.62
    lnk(nt, cl.outputs["Fac"], clm.inputs["Value"])
    scr = node(nt, "ShaderNodeMath", (-400, 300)); scr.operation = "MULTIPLY"
    lnk(nt, sm2.outputs["Value"], scr.inputs[0]); lnk(nt, clm.outputs["Result"], scr.inputs[1])
    # edge wear from pointiness
    geo = node(nt, "ShaderNodeNewGeometry", (-900, -650))
    ew = node(nt, "ShaderNodeMapRange", (-700, -650))
    ew.inputs["From Min"].default_value = 0.52; ew.inputs["From Max"].default_value = 0.6
    lnk(nt, geo.outputs["Pointiness"], ew.inputs["Value"])
    grime = node(nt, "ShaderNodeMapRange", (-700, -850))
    grime.inputs["From Min"].default_value = 0.49; grime.inputs["From Max"].default_value = 0.44
    lnk(nt, geo.outputs["Pointiness"], grime.inputs["Value"])
    wearf = node(nt, "ShaderNodeMath", (-250, 100)); wearf.operation = "MAXIMUM"
    lnk(nt, scr.outputs["Value"], wearf.inputs[0]); lnk(nt, ew.outputs["Result"], wearf.inputs[1])
    # base variation
    var = node(nt, "ShaderNodeTexNoise", (-900, 650), Scale=25.0, Detail=8.0)
    lnk(nt, tc.outputs["Object"], var.inputs["Vector"])
    vr = node(nt, "ShaderNodeValToRGB", (-650, 650))
    vr.color_ramp.elements[0].color = (base[0] * 0.6, base[1] * 0.6, base[2] * 0.62, 1)
    vr.color_ramp.elements[1].color = (base[0] * 1.3, base[1] * 1.25, base[2] * 1.2, 1)
    lnk(nt, var.outputs["Fac"], vr.inputs["Fac"])
    c1 = node(nt, "ShaderNodeMix", (-100, 500)); c1.data_type = "RGBA"
    lnk(nt, wearf.outputs["Value"], c1.inputs["Factor"])
    lnk(nt, vr.outputs["Color"], c1.inputs[6]); c1.inputs[7].default_value = (*wear, 1)
    c2 = node(nt, "ShaderNodeMix", (100, 500)); c2.data_type = "RGBA"
    lnk(nt, grime.outputs["Result"], c2.inputs["Factor"])
    lnk(nt, c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.05, 0.04, 0.03, 1)
    lnk(nt, c2.outputs[2], p.inputs["Base Color"])
    # roughness
    rr = node(nt, "ShaderNodeMapRange", (-100, 100))
    rr.inputs["To Min"].default_value = 0.36; rr.inputs["To Max"].default_value = 0.2
    lnk(nt, wearf.outputs["Value"], rr.inputs["Value"])
    rv = node(nt, "ShaderNodeMath", (100, 100)); rv.operation = "MULTIPLY_ADD"
    lnk(nt, var.outputs["Fac"], rv.inputs[0]); rv.inputs[1].default_value = 0.18; lnk(nt, rr.outputs["Result"], rv.inputs[2])
    lnk(nt, rv.outputs["Value"], p.inputs["Roughness"])
    # bump
    bh = node(nt, "ShaderNodeMath", (-100, -200)); bh.operation = "MULTIPLY_ADD"
    lnk(nt, scr.outputs["Value"], bh.inputs[0]); bh.inputs[1].default_value = -0.5
    lnk(nt, var.outputs["Fac"], bh.inputs[2])
    bump = node(nt, "ShaderNodeBump", (100, -200), Strength=0.25, Distance=0.002)
    lnk(nt, bh.outputs["Value"], bump.inputs["Height"])
    lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    return m

def leather_material(name, col=(0.05, 0.03, 0.02)):
    m = principled(name, col, 0, 0.6)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = node(nt, "ShaderNodeTexCoord", (-800, -200))
    nz = node(nt, "ShaderNodeTexNoise", (-600, -200), Scale=180.0, Detail=6.0)
    lnk(nt, tc.outputs["Object"], nz.inputs["Vector"])
    bump = node(nt, "ShaderNodeBump", (-300, -200), Strength=0.25)
    lnk(nt, nz.outputs["Fac"], bump.inputs["Height"]); lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    return m

def cloth_material():
    m = principled("CapeWool", (0.032, 0.008, 0.011), 0, 0.85)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Sheen Weight"].default_value = 0.6
    p.inputs["Sheen Tint"].default_value = (0.9, 0.5, 0.45, 1)
    tc = node(nt, "ShaderNodeTexCoord", (-800, -200))
    wv = node(nt, "ShaderNodeTexWave", (-600, -200), Scale=260.0, Distortion=2.0)
    lnk(nt, tc.outputs["UV"], wv.inputs["Vector"])
    bump = node(nt, "ShaderNodeBump", (-300, -200), Strength=0.15)
    lnk(nt, wv.outputs["Fac"], bump.inputs["Height"]); lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    return m

def mail_material():
    m = principled("Chainmail", (0.12, 0.12, 0.12), 1.0, 0.45)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = node(nt, "ShaderNodeTexCoord", (-800, -200))
    vo = node(nt, "ShaderNodeTexVoronoi", (-600, -200), Scale=420.0)
    lnk(nt, tc.outputs["Object"], vo.inputs["Vector"])
    bump = node(nt, "ShaderNodeBump", (-300, -200), Strength=0.8)
    lnk(nt, vo.outputs["Distance"], bump.inputs["Height"]); lnk(nt, bump.outputs["Normal"], p.inputs["Normal"])
    return m

def eye_material():
    m = new_mat("DemonEye")
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.08
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.02
    tc = node(nt, "ShaderNodeTexCoord", (-1600, 0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (-1400, 0))
    lnk(nt, tc.outputs["Object"], sep.inputs[0])
    # radial distance from forward (local Y) axis, normalised by radius
    r2 = node(nt, "ShaderNodeVectorMath", (-1200, 100)); r2.operation = "LENGTH"
    cmb = node(nt, "ShaderNodeCombineXYZ", (-1300, 100))
    lnk(nt, sep.outputs["X"], cmb.inputs["X"]); lnk(nt, sep.outputs["Z"], cmb.inputs["Y"])
    lnk(nt, cmb.outputs["Vector"], r2.inputs[0])
    rn = node(nt, "ShaderNodeMath", (-1050, 100)); rn.operation = "DIVIDE"; rn.inputs[1].default_value = 0.012
    lnk(nt, r2.outputs["Value"], rn.inputs[0])
    front = node(nt, "ShaderNodeMath", (-1050, -100)); front.operation = "GREATER_THAN"; front.inputs[1].default_value = 0.0
    lnk(nt, sep.outputs["Y"], front.inputs[0])
    # angle for fibres
    ang = node(nt, "ShaderNodeMath", (-1050, 300)); ang.operation = "ARCTAN2"
    lnk(nt, sep.outputs["Z"], ang.inputs[0]); lnk(nt, sep.outputs["X"], ang.inputs[1])
    fv = node(nt, "ShaderNodeCombineXYZ", (-900, 300))
    am = node(nt, "ShaderNodeMath", (-950, 450)); am.operation = "MULTIPLY"; am.inputs[1].default_value = 6.0
    lnk(nt, ang.outputs["Value"], am.inputs[0]); lnk(nt, am.outputs["Value"], fv.inputs["X"])
    rm = node(nt, "ShaderNodeMath", (-950, 250)); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = 3.0
    lnk(nt, rn.outputs["Value"], rm.inputs[0]); lnk(nt, rm.outputs["Value"], fv.inputs["Y"])
    fib = node(nt, "ShaderNodeTexNoise", (-750, 300), Scale=4.0, Detail=10.0, Roughness=0.7)
    lnk(nt, fv.outputs["Vector"], fib.inputs["Vector"])
    # iris ramp by radius
    ir = node(nt, "ShaderNodeValToRGB", (-750, 50))
    e = ir.color_ramp.elements
    e[0].position = 0.0; e[0].color = (1.0, 0.62, 0.12, 1)
    e[1].position = 0.62; e[1].color = (0.25, 0.04, 0.0, 1)
    x = e.new(0.30); x.color = (0.95, 0.30, 0.02, 1)
    x = e.new(0.52); x.color = (0.55, 0.06, 0.005, 1)
    x = e.new(0.66); x.color = (0.04, 0.008, 0.004, 1)
    lnk(nt, rn.outputs["Value"], ir.inputs["Fac"])
    fm = node(nt, "ShaderNodeMix", (-500, 100)); fm.data_type = "RGBA"; fm.blend_type = "MULTIPLY"
    fm.inputs["Factor"].default_value = 0.75
    lnk(nt, ir.outputs["Color"], fm.inputs[6])
    fr = node(nt, "ShaderNodeValToRGB", (-550, 350))
    fr.color_ramp.elements[0].color = (0.12, 0.08, 0.08, 1); fr.color_ramp.elements[1].color = (1.5, 1.3, 1.0, 1)
    lnk(nt, fib.outputs["Fac"], fr.inputs["Fac"]); lnk(nt, fr.outputs["Color"], fm.inputs[7])
    # pupil: vertical slit, width animated
    pw = node(nt, "ShaderNodeValue", (-1300, -400)); pw.name = "PupilWidth"; pw.outputs[0].default_value = 0.16
    ax = node(nt, "ShaderNodeMath", (-1150, -300)); ax.operation = "ABSOLUTE"
    lnk(nt, sep.outputs["X"], ax.inputs[0])
    axn = node(nt, "ShaderNodeMath", (-1000, -300)); axn.operation = "DIVIDE"; axn.inputs[1].default_value = 0.012
    lnk(nt, ax.outputs["Value"], axn.inputs[0])
    az = node(nt, "ShaderNodeMath", (-1150, -500)); az.operation = "ABSOLUTE"
    lnk(nt, sep.outputs["Z"], az.inputs[0])
    azn = node(nt, "ShaderNodeMath", (-1000, -500)); azn.operation = "DIVIDE"; azn.inputs[1].default_value = 0.012 * 0.5
    lnk(nt, az.outputs["Value"], azn.inputs[0])
    ex = node(nt, "ShaderNodeMath", (-850, -300)); ex.operation = "DIVIDE"
    lnk(nt, axn.outputs["Value"], ex.inputs[0]); lnk(nt, pw.outputs[0], ex.inputs[1])
    ex2 = node(nt, "ShaderNodeMath", (-700, -300)); ex2.operation = "POWER"; ex2.inputs[1].default_value = 2.0
    lnk(nt, ex.outputs["Value"], ex2.inputs[0])
    ez2 = node(nt, "ShaderNodeMath", (-700, -500)); ez2.operation = "POWER"; ez2.inputs[1].default_value = 2.0
    lnk(nt, azn.outputs["Value"], ez2.inputs[0])
    es = node(nt, "ShaderNodeMath", (-550, -400)); es.operation = "ADD"
    lnk(nt, ex2.outputs["Value"], es.inputs[0]); lnk(nt, ez2.outputs["Value"], es.inputs[1])
    pupil = node(nt, "ShaderNodeMapRange", (-400, -400))
    pupil.inputs["From Min"].default_value = 0.8; pupil.inputs["From Max"].default_value = 1.2
    pupil.inputs["To Min"].default_value = 0.0; pupil.inputs["To Max"].default_value = 1.0
    lnk(nt, es.outputs["Value"], pupil.inputs["Value"])
    pm = node(nt, "ShaderNodeMath", (-250, -300)); pm.operation = "MULTIPLY"
    lnk(nt, pupil.outputs["Result"], pm.inputs[0]); lnk(nt, front.outputs["Value"], pm.inputs[1])
    inv_front = node(nt, "ShaderNodeMath", (-250, -500)); inv_front.operation = "SUBTRACT"; inv_front.inputs[0].default_value = 1.0
    lnk(nt, front.outputs["Value"], inv_front.inputs[1])
    vis = node(nt, "ShaderNodeMath", (-100, -400)); vis.operation = "MAXIMUM"
    lnk(nt, pm.outputs["Value"], vis.inputs[0]); lnk(nt, inv_front.outputs["Value"], vis.inputs[1])
    col = node(nt, "ShaderNodeMix", (0, 100)); col.data_type = "RGBA"
    lnk(nt, vis.outputs["Value"], col.inputs["Factor"])
    lnk(nt, fm.outputs[2], col.inputs[7]); col.inputs[6].default_value = (0.0, 0.0, 0.0, 1)
    sw = node(nt, "ShaderNodeMix", (150, 100)); sw.data_type = "RGBA"
    lnk(nt, col.outputs[2], sw.inputs[6]); sw.inputs[7].default_value = (0.0, 0.0, 0.0, 1)
    lnk(nt, col.outputs[2], p.inputs["Base Color"])
    lnk(nt, col.outputs[2], p.inputs["Emission Color"])
    gl = node(nt, "ShaderNodeValue", (-100, -700)); gl.name = "Glow"; gl.outputs[0].default_value = 0.0
    lnk(nt, gl.outputs[0], p.inputs["Emission Strength"])
    return m

# ---------------------------------------------------------------- modeling
def _p(kind, name, coll, mat, loc, scale=(1, 1, 1), rot=(0, 0, 0), bevel=0.004, sub=1, **kw):
    ob = prim(kind, name, coll, location=loc, rotation=rot, **kw)
    ob.scale = scale
    apply_tf(ob)
    if bevel:
        add_bevel(ob, bevel, 2, sub)
    elif sub:
        s = ob.modifiers.new("sub", "SUBSURF"); s.levels = sub; s.render_levels = sub
    ob.data.shade_smooth()
    set_mat(ob, mat)
    return ob

def build_knight(coll):
    steel = armor_material()
    dsteel = armor_material("ArmorDark", (0.05, 0.05, 0.055), (0.42, 0.4, 0.38))
    brass = principled("Brass", (0.75, 0.5, 0.22), 1.0, 0.3)
    leather = leather_material("Leather")
    mail = mail_material()
    interior = principled("HelmInterior", (0.004, 0.004, 0.004), 0.0, 0.9)
    parts = {}  # name -> (obj, bone)
    def add(ob, bone):
        parts[ob.name] = (ob, bone)
        return ob
    # ---------------- helmet (head)
    skull = _p("sphere", "helm_skull", coll, steel, (0, 0.0, 1.80), (0.128, 0.145, 0.165), segments=48, ring_count=24, bevel=0, sub=1)
    low = _p("cyl", "helm_low", coll, steel, (0, 0.0, 1.70), (0.122, 0.138, 0.085), vertices=48, bevel=0.01, sub=1)
    visor = _p("sphere", "helm_visor", coll, steel, (0, 0.06, 1.745), (0.118, 0.098, 0.125), segments=48, ring_count=24, bevel=0, sub=1)
    # cut eye slit through skull + visor
    cutter = prim("cube", "slit_cutter", coll, size=1, location=(0, 0.13, 1.803))
    cutter.scale = (0.165, 0.16, 0.019)
    set_mat(cutter, interior)
    for ob in (skull, visor, low):
        b = ob.modifiers.new("slit", "BOOLEAN"); b.object = cutter; b.operation = "DIFFERENCE"
        try:
            b.material_mode = "TRANSFER"
        except Exception:
            pass
        ob.modifiers.move(len(ob.modifiers) - 1, 0)
    cutter.hide_render = True; cutter.display_type = 'WIRE'
    # eye socket cavity + inner dark shell
    shell = _p("sphere", "helm_inner", coll, interior, (0, 0.0, 1.79), (0.118, 0.135, 0.155), segments=32, ring_count=16, bevel=0, sub=0)
    for n_ in shell.data.polygons:
        pass
    shell.modifiers.new("flip", "SOLIDIFY").thickness = 0.002
    bs = shell.modifiers.new("slit", "BOOLEAN"); bs.object = cutter; bs.operation = "DIFFERENCE"
    ridge = _p("sphere", "helm_ridge", coll, principled("RidgeSteel", (0.1, 0.1, 0.11), 1.0, 0.3), (0, 0.0, 1.80), (0.006, 0.151, 0.172), segments=48, ring_count=24, bevel=0, sub=0)
    trim = prim("cube", "ridge_trim_dummy", coll, size=0.01, location=(0, 0, 1.8)); trim.hide_render = True; trim.display_type = "WIRE"
    # breathing holes (right cheek)
    holes = []
    for i in range(3):
        for j in range(4):
            h = prim("cyl", f"hole{i}{j}", coll, radius=0.0045, depth=0.08, vertices=10,
                     location=(0.035 + j * 0.016, 0.14, 1.735 - i * 0.016), rotation=(math.pi / 2, 0, 0))
            set_mat(h, interior); h.hide_render = True
            holes.append(h)
    hj = holes[0]
    bpy.ops.object.select_all(action="DESELECT")
    for h in holes:
        h.select_set(True)
    bpy.context.view_layer.objects.active = hj
    bpy.ops.object.join()
    hj.hide_render = True; hj.display_type = 'WIRE'
    bh = visor.modifiers.new("holes", "BOOLEAN"); bh.object = hj; bh.operation = "DIFFERENCE"
    try:
        bh.material_mode = "TRANSFER"
    except Exception:
        pass
    visor.modifiers.move(len(visor.modifiers) - 1, 1)
    # brass trim band
    band = _p("torus", "helm_band", coll, brass, (0, 0.0, 1.655), (1, 1.13, 1), major_radius=0.123, minor_radius=0.007, bevel=0, sub=0)
    for o in (skull, low, visor, shell, ridge, band, cutter, trim, hj):
        add(o, "head")
    # eye
    eyem = eye_material()
    eye = prim("sphere", "demon_eye", coll, radius=0.012, segments=64, ring_count=32, location=tuple(EYE_POS))
    eye.data.shade_smooth(); set_mat(eye, eyem)
    add(eye, "head")
    lidm = principled("EyeLid", (0.008, 0.005, 0.004), 0.3, 0.38)
    lids = []
    for nm, rx in (("lid_up", 0.0), ("lid_dn", math.pi)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0128, segments=40, ring_count=20, location=(0, 0, 0))
        ob = bpy.context.active_object; ob.name = nm
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
        me = ob.data
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.0005], context="VERTS")
        bm.to_mesh(me); bm.free()
        ob.modifiers.new("sol", "SOLIDIFY").thickness = 0.0008
        me.shade_smooth()
        set_mat(ob, lidm)
        ob.rotation_euler = (rx, 0, 0)
        ob.location = EYE_POS
        lids.append(ob)
        add(ob, "head")
    eyelight_d = bpy.data.lights.new("EyeLight", "POINT")
    eyelight_d.color = (1.0, 0.45, 0.1); eyelight_d.energy = 0.0; eyelight_d.shadow_soft_size = 0.004
    eyelight = bpy.data.objects.new("EyeLight", eyelight_d); link(eyelight, coll)
    eyelight.location = EYE_POS + Vector((0.0, 0.006, 0.016))
    add(eyelight, "head")
    # ---------------- neck / torso
    gorget = _p("cone", "gorget", coll, steel, (0, 0, 1.59), (1, 1.1, 1), radius1=0.17, radius2=0.105, depth=0.12, vertices=48, bevel=0.006, sub=1)
    add(gorget, "chest")
    breast = _p("sphere", "breastplate", coll, steel, (0, 0.012, 1.40), (0.192, 0.148, 0.222), segments=48, ring_count=24, bevel=0, sub=1)
    add(breast, "chest")
    keel = _p("cube", "breast_ridge", coll, steel, (0, 0.158, 1.37), (0.008, 0.012, 0.22), bevel=0.004, sub=1)
    add(keel, "chest")
    plack = _p("sphere", "plackart", coll, dsteel, (0, 0.03, 1.22), (0.19, 0.14, 0.12), segments=40, ring_count=20, bevel=0, sub=1)
    add(plack, "spine")
    for i in range(3):
        f = _p("cyl", f"fauld{i}", coll, steel if i % 2 == 0 else dsteel, (0, 0.0, 1.10 - i * 0.045),
               (0.195 + i * 0.012, 0.15 + i * 0.01, 0.026), vertices=48, bevel=0.006, sub=1)
        add(f, "hips")
    belt = _p("torus", "belt", coll, leather, (0, 0, 1.0), (1, 0.78, 1), major_radius=0.2, minor_radius=0.014, bevel=0, sub=0)
    add(belt, "hips")
    buckle = _p("cube", "buckle", coll, brass, (0, 0.165, 1.0), (0.045, 0.012, 0.04), bevel=0.004, sub=0)
    add(buckle, "hips")
    skirt = _p("cone", "mail_skirt", coll, mail, (0, 0, 0.88), (1, 0.8, 1), radius1=0.23, radius2=0.19, depth=0.2, vertices=48, bevel=0, sub=1)
    add(skirt, "hips")
    for sx in (1, -1):
        t = _p("cube", f"tasset{sx}", coll, steel, (0.1 * sx, 0.115, 0.88), (0.15, 0.018, 0.15), rot=(0.18, 0.12 * sx, -0.3 * sx), bevel=0.006, sub=1)
        add(t, "hips")
    # ---------------- arms
    for s, sx in (("R", 1), ("L", -1)):
        for i, (sc_, zz, yy) in enumerate(((1.0, 1.515, 0.0), (0.92, 1.46, -0.005), (0.85, 1.415, -0.01))):
            pa = _p("sphere", f"pauldron{i}.{s}", coll, steel if i == 0 else dsteel, (0.255 * sx, yy, zz),
                    (0.118 * sc_, 0.125 * sc_, 0.068 * sc_), segments=40, ring_count=20, bevel=0, sub=1)
            add(pa, "chest")
        ua = _p("cyl", f"rerebrace.{s}", coll, steel, (0.262 * sx, 0, 1.33), (0.064, 0.064, 0.13), vertices=32, bevel=0.005, sub=1)
        add(ua, f"upper_arm.{s}")
        cou = _p("sphere", f"couter.{s}", coll, steel, (0.275 * sx, 0, 1.19), (0.068, 0.07, 0.06), segments=32, ring_count=16, bevel=0, sub=1)
        add(cou, f"forearm.{s}")
        wing = _p("cyl", f"couterwing.{s}", coll, dsteel, (0.32 * sx, -0.01, 1.19), (0.004, 0.06, 0.06), vertices=24, rot=(0, math.pi / 2, 0), bevel=0.002, sub=0)
        add(wing, f"forearm.{s}")
        va = _p("cone", f"vambrace.{s}", coll, steel, (0.28 * sx, 0.01, 1.07), (1, 1, 1), radius1=0.047, radius2=0.058, depth=0.22, vertices=32, bevel=0.004, sub=1)
        va.rotation_euler = (-0.08, 0, 0);
        add(va, f"forearm.{s}")
        cuff = _p("cone", f"cuff.{s}", coll, dsteel, (0.285 * sx, 0.02, 0.945), (1, 1, 1), radius1=0.06, radius2=0.045, depth=0.06, vertices=32, bevel=0.004, sub=1)
        add(cuff, f"hand.{s}")
        palm = _p("cube", f"gauntlet.{s}", coll, steel, (0.285 * sx, 0.03, 0.89), (0.045, 0.075, 0.085), bevel=0.012, sub=1)
        add(palm, f"hand.{s}")
        for k in range(4):
            fz = 0.84
            fg = _p("cube", f"finger{k}.{s}", coll, dsteel, (0.285 * sx - 0.004 * sx, 0.0 + k * 0.021, fz), (0.036, 0.018, 0.06), rot=(0.25, 0, 0), bevel=0.006, sub=1)
            add(fg, f"hand.{s}")
        th = _p("cube", f"thumb.{s}", coll, dsteel, (0.265 * sx, 0.075, 0.885), (0.02, 0.02, 0.055), rot=(0.4, 0, 0.3 * sx), bevel=0.006, sub=1)
        add(th, f"hand.{s}")
        # legs
        cu = _p("cyl", f"cuisse.{s}", coll, steel, (0.105 * sx, 0.01, 0.76), (0.083, 0.088, 0.2), vertices=32, bevel=0.006, sub=1)
        add(cu, f"thigh.{s}")
        po = _p("sphere", f"poleyn.{s}", coll, steel, (0.11 * sx, 0.04, 0.55), (0.068, 0.06, 0.065), segments=32, ring_count=16, bevel=0, sub=1)
        add(po, f"shin.{s}")
        pw = _p("cyl", f"poleynwing.{s}", coll, dsteel, (0.165 * sx, 0.02, 0.55), (0.004, 0.065, 0.06), rot=(0, math.pi / 2, 0), vertices=24, bevel=0.002, sub=0)
        add(pw, f"shin.{s}")
        gr = _p("cone", f"greave.{s}", coll, steel, (0.11 * sx, 0.0, 0.31), (1, 1.12, 1), radius1=0.048, radius2=0.064, depth=0.42, vertices=32, bevel=0.004, sub=1)
        add(gr, f"shin.{s}")
        for k in range(4):
            sb = _p("cube", f"sabaton{k}.{s}", coll, steel if k % 2 == 0 else dsteel, (0.11 * sx, 0.0 + k * 0.042, 0.045 - k * 0.007),
                    (0.088 - k * 0.006, 0.055, 0.055 - k * 0.009), bevel=0.008, sub=1)
            add(sb, f"foot.{s}")
        toe = _p("sphere", f"toe.{s}", coll, steel, (0.11 * sx, 0.18, 0.03), (0.045, 0.06, 0.028), segments=24, ring_count=12, bevel=0, sub=1)
        add(toe, f"foot.{s}")
    # ---------------- sword in scabbard (left hip, -X)
    scab = _p("cube", "scabbard", coll, leather, (-0.24, -0.05, 0.62), (0.028, 0.05, 0.78), rot=(0.42, 0.12, 0), bevel=0.01, sub=1)
    add(scab, "hips")
    chape = _p("cube", "chape", coll, brass, (-0.256, -0.2, 0.28), (0.032, 0.054, 0.08), rot=(0.42, 0.12, 0), bevel=0.006, sub=1)
    add(chape, "hips")
    guard = _p("cube", "crossguard", coll, steel, (-0.222, 0.09, 1.02), (0.022, 0.24, 0.022), rot=(0.42, 0.12, 0), bevel=0.006, sub=1)
    add(guard, "hips")
    grip = _p("cyl", "grip", coll, leather, (-0.212, 0.135, 1.11), (0.016, 0.016, 0.09), rot=(0.42, 0.12, 0), vertices=16, bevel=0, sub=1)
    add(grip, "hips")
    pommel = _p("sphere", "pommel", coll, steel, (-0.203, 0.165, 1.175), (0.026, 0.026, 0.026), segments=24, ring_count=12, bevel=0, sub=1)
    add(pommel, "hips")
    return parts, steel, eye, lids, eyelight

def build_cape(coll):
    nx, ny = 15, 30
    verts, faces = [], []
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * (0.52 + 0.28 * v)
            z = 1.53 - v * 1.18
            y = -0.15 - 0.07 * (1 - (2 * u - 1) ** 2) * (1 - v * 0.5) - v * 0.06
            verts.append((x, y, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    cape = mesh_obj("Cape", verts, faces, coll)
    me = cape.data
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = ((vi % (nx + 1)) / nx, 1 - (vi // (nx + 1)) / ny)
    vg = cape.vertex_groups.new(name="pin")
    vg.add(list(range(nx + 1)), 1.0, "REPLACE")
    vg.add(list(range(nx + 1, 2 * (nx + 1))), 0.7, "REPLACE")
    set_mat(cape, cloth_material())
    return cape

def build_rig(coll):
    arm_d = bpy.data.armatures.new("KnightRig")
    arm = bpy.data.objects.new("KnightRig", arm_d)
    link(arm, coll)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, par) in BONES.items():
        b = arm_d.edit_bones.new(name)
        b.head = h; b.tail = t
        b.align_roll(Vector((0, 1, 0)) if abs(Vector(t)[2] - Vector(h)[2]) > 0.05 else Vector((0, 0, 1)))
    for name, (h, t, par) in BONES.items():
        if par:
            arm_d.edit_bones[name].parent = arm_d.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm

def parent_to_bone(ob, arm, bone):
    b = arm.data.bones[bone]
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    pm = arm.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
    ob.matrix_parent_inverse = pm.inverted()
    ob.matrix_world = mw

def collision_proxies(coll, arm):
    prox = []
    for nm, bone, loc, r, d in (("col_torso", "chest", (0, 0, 1.36), 0.2, 0.42), ("col_hips", "hips", (0, 0, 1.02), 0.22, 0.25),
                                ("col_thigh.R", "thigh.R", (0.11, 0, 0.76), 0.1, 0.44), ("col_thigh.L", "thigh.L", (-0.11, 0, 0.76), 0.1, 0.44),
                                ("col_shin.R", "shin.R", (0.11, 0, 0.32), 0.075, 0.45), ("col_shin.L", "shin.L", (-0.11, 0, 0.32), 0.075, 0.45)):
        c = prim("cyl", nm, coll, radius=r, depth=d, vertices=16, location=loc)
        c.scale = (1, 0.85, 1)
        apply_tf(c)
        c.modifiers.new("collision", "COLLISION")
        c.collision.thickness_outer = 0.015
        c.hide_render = True
        c.display_type = "WIRE"
        parent_to_bone(c, arm, bone)
        prox.append(c)
    return prox
