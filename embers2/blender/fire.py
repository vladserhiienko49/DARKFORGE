"""Small campfire log pile with stones and glowing embers, transparent background (Blender 5.3 / Cycles).
usage: python3 fire.py --out PNG [--samples 48]. Flames/sparks/smoke are animated in the compositor."""
import sys, math, argparse
import numpy as np
import bpy, bmesh, addon_utils
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--samples", type=int, default=48)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
addon_utils.enable("cycles", default_set=True); bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; rng = np.random.default_rng(5)
def link(o): sc.collection.objects.link(o); return o
def cyl(name, p0, p1, r0, r1, seg=18):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=d.length)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = (p0 + p1) / 2; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for p in me.polygons: p.use_smooth = True
    sub = o.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    tx = bpy.data.textures.new(name, "CLOUDS"); tx.noise_scale = 0.12
    dm = o.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = 0.012
    return o
bark = bpy.data.materials.new("Bark"); bark.use_nodes = True; n = bark.node_tree.nodes; l = bark.node_tree.links
b = n["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.03, 0.022, 0.016, 1); b.inputs["Roughness"].default_value = 0.9
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (30, 30, 3); l.new(tc.outputs["Object"], mp.inputs["Vector"])
nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4; nz.inputs["Detail"].default_value = 10; l.new(mp.outputs["Vector"], nz.inputs["Vector"])
bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.2; l.new(nz.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.62; cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].position = 0.8; cr.color_ramp.elements[1].color = (1.0, 0.32, 0.05, 1)
l.new(nz.outputs["Fac"], cr.inputs["Fac"]); l.new(cr.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 3.0
stone = bpy.data.materials.new("Stone"); stone.use_nodes = True; sb = stone.node_tree.nodes["Principled BSDF"]; sb.inputs["Base Color"].default_value = (0.05, 0.045, 0.042, 1); sb.inputs["Roughness"].default_value = 0.85
# stones
for i in range(11):
    t = 2 * math.pi * i / 11 + rng.uniform(-0.1, 0.1); r = 0.40 + rng.uniform(-0.03, 0.03)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
    for v in bm.verts: v.co *= 1 + rng.uniform(-0.12, 0.12)
    me = bpy.data.meshes.new("st"); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new("Stone", me)); o.location = (math.cos(t) * r, math.sin(t) * r, 0.045); o.scale = (0.09 * rng.uniform(0.85, 1.25), 0.075, 0.06); o.rotation_euler = (0, 0, t)
    o.data.materials.append(stone)
    for p in me.polygons: p.use_smooth = True
# logs: three lying (star) + leaning
for i in range(3):
    ang = math.radians(20 + 120 * i); d = Vector((math.cos(ang), math.sin(ang), 0))
    lg = cyl(f"Lie{i}", -d * 0.30 + Vector((0, 0, 0.05)), d * 0.30 + Vector((0, 0, 0.07 + 0.04 * i)), 0.048, 0.044); lg.data.materials.append(bark)
for i in range(4):
    ang = math.radians(50 + 90 * i); d = Vector((math.cos(ang), math.sin(ang), 0))
    lg = cyl(f"Lean{i}", d * 0.27 + Vector((0, 0, 0.05)), d * 0.03 + Vector((0, 0, 0.34 - 0.02 * i)), 0.042, 0.036); lg.data.materials.append(bark)
# lights: glow from the heart of the fire
def light(kind, loc, color, power, size):
    ld = bpy.data.lights.new(kind, kind); ld.color = color; ld.energy = power; ld.shadow_soft_size = size
    o = link(bpy.data.objects.new(kind, ld)); o.location = loc
light("POINT", (0, 0, 0.2), (1.0, 0.45, 0.12), 60, 0.06)
light("POINT", (0.0, -0.9, 0.8), (0.45, 0.55, 0.9), 6, 0.4)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.05
cam = bpy.data.cameras.new("C"); cam.lens = 48; co = link(bpy.data.objects.new("C", cam))
co.location = (0, -1.55, 0.55); co.rotation_euler = (math.radians(75), 0, 0); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1200, 600; sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"
sc.view_settings.view_transform = "AgX"; sc.render.filepath = a.out
bpy.ops.render.render(write_still=True); print("FIRE DONE")
