"""Build the full DARKFORGE 'World Awakens' scene and save darkforge_world.blend.
usage: python3 build.py [--test]"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(__file__))
import bpy, addon_utils
from mathutils import Vector
from common import *
import world

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("cycles", default_set=True)

def render_settings(scene, res=(1080, 1920), samples=16):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.cycles.use_light_tree = False
    scene.cycles.use_camera_cull = True
    scene.cycles.camera_cull_margin = 0.15
    scene.cycles.sample_clamp_indirect = 6.0
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.blur_glossy = 1.0
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = NF
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None" if "None" in [i.identifier for i in scene.view_settings.bl_rna.properties["look"].enum_items] else scene.view_settings.look
    scene.view_layers[0].use_pass_mist = True
    try:
        scene.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
    except Exception as e:
        print("media_type", e)
    scene.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    scene.render.image_settings.color_depth = "16"
    scene.render.image_settings.exr_codec = "DWAA"

def setup_compositor(scene):
    """Mist pass is written by a File Output node (multilayer write_still only stores Combined in 5.x)."""
    ng = bpy.data.node_groups.new("DF_Comp", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    go = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], go.inputs[0])
    fo = ng.nodes.new("CompositorNodeOutputFile"); fo.name = "MistOut"
    fo.file_output_items.new("FLOAT", "mist")
    fo.format.media_type = "IMAGE"; fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "16"
    ng.links.new(rl.outputs["Mist"], fo.inputs["mist"])

def build_env():
    env = new_collection("Environment")
    hidden = new_collection("_instances")
    hidden.hide_render = True
    world.build_sky()
    near, far = world.build_terrain(env)
    world.build_vegetation(near, env, hidden)
    world.build_castle(new_collection("Castle", env))
    world.build_ruins(new_collection("Ruins", env))
    world.build_river(env)
    world.build_forest(far, env, hidden)
    world.build_mountains(env)
    world.build_clouds(new_collection("Clouds", env))
    world.build_dust(env)
    return env

def build_knight_all(scene):
    import knight as KN, anim as AN
    kc = new_collection("Knight")
    arm = KN.build_rig(kc)
    parts, steel, eye, lids, eyelight = KN.build_knight(kc)
    bpy.context.view_layer.update()
    for name, (ob, bone) in parts.items():
        KN.parent_to_bone(ob, arm, bone)
    cape = KN.build_cape(kc)
    KN.parent_to_bone(cape, arm, "chest")
    prox = KN.collision_proxies(kc, arm)
    # wind for the cape
    bpy.ops.object.effector_add(type="WIND", location=(0, 30, 2))
    wind = bpy.context.active_object; wind.name = "Wind"
    wind.rotation_euler = Vector((-0.35, -1.0, 0.05)).to_track_quat("Z", "Y").to_euler()
    wind.field.strength = 2.2; wind.field.noise = 1.2; wind.field.flow = 0.0
    bpy.ops.object.effector_add(type="TURBULENCE", location=(0, 15, 1.5))
    tb = bpy.context.active_object; tb.name = "Turbulence"
    tb.field.strength = 1.6; tb.field.size = 0.9; tb.field.noise = 0.0
    for o in (wind, tb):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        kc.objects.link(o)
    cl = cape.modifiers.new("Cloth", "CLOTH")
    st = cl.settings
    st.quality = 7; st.mass = 0.35; st.air_damping = 1.4
    st.tension_stiffness = 18; st.compression_stiffness = 18; st.shear_stiffness = 6; st.bending_stiffness = 0.6
    st.vertex_group_mass = "pin"; st.pin_stiffness = 2.0
    cl.collision_settings.distance_min = 0.012
    cl.collision_settings.use_self_collision = False
    cl.point_cache.frame_start = 1; cl.point_cache.frame_end = NF
    sol = cape.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.005
    sub = cape.modifiers.new("smooth", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    AN.animate_knight(arm, scene)
    AN.animate_eye(eye, lids, eyelight)
    sun = bpy.data.objects["Sun"]
    AN.light_link_eye(sun, [eye] + list(lids) + [bpy.data.objects["helm_inner"]])
    AN.world_dimming(sun, bpy.context.scene.world.node_tree.nodes["Background"])
    return arm, cape, cl

def build_camera_titles(scene):
    import anim as AN, knight as KN
    cam_d = bpy.data.cameras.new("Cam"); cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 24
    cam = bpy.data.objects.new("Camera", cam_d); link(cam); scene.camera = cam
    AN.animate_camera(cam, scene)
    tc = new_collection("Titles3D")
    AN.build_titles(tc)
    stc = new_collection("TitleStage")
    steel = bpy.data.materials.get("ArmorSteel")
    O = AN.build_stage(stc, steel)
    AN.animate_stage_camera(cam, O)
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return cam

def bake_cloth(cape, cl):
    cl.point_cache.use_disk_cache = True
    with bpy.context.temp_override(scene=bpy.context.scene, active_object=cape, object=cape, point_cache=cl.point_cache):
        bpy.ops.ptcache.bake(bake=True)

if __name__ == "__main__":
    reset()
    sc = bpy.context.scene
    test = "--test" in sys.argv
    build_env()
    render_settings(sc, (540, 960) if test else (1080, 1920), 16)
    setup_compositor(sc)
    arm, cape, cl = build_knight_all(sc)
    cam = build_camera_titles(sc)
    for ob in bpy.data.objects:
        if ob.name in ("TerrainNear", "TerrainFar", "Dust"):
            ob.cycles.use_camera_cull = True
    world.build_birds(new_collection("Birds"), [(0.3, 6.5, (-160, 300, 42), (140, 330, 66), 9),
                                                (14.0, 22.0, (-90, -70, 34), (80, -40, 48), 7),
                                                (5.5, 11.5, (-60, 160, 30), (-200, 260, 55), 5)])
    for m in bpy.data.materials:
        if m.name.startswith(("Cloud", "Dust", "t1", "t2", "t3", "t4", "t5", "t6", "SubIvory")):
            m.cycles.emission_sampling = "NONE"
    out_blend = os.path.join(ROOT, "blender", "darkforge_world.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    if "--bake" in sys.argv:
        bake_cloth(cape, cl)
        bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    import anim as AN
    AN.export_camera(cam, sc, os.path.join(ROOT, "blender", "camera.json"))
    print("BUILD DONE", flush=True)
    if False:
        import time
        sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"
        for f, (loc, rot) in enumerate([((0.6, -4.0, 0.75), (86, 0, -4)), ((3, 12, 1.7), (84, 0, 140)), ((0, -4, 3), (88, 0, -12))]):
            cam.location = loc; cam.rotation_euler = [math.radians(a) for a in rot]
            sc.render.filepath = os.path.join(sys.argv[-1], f"test_{f}.png")
            t0 = time.time(); bpy.ops.render.render(write_still=True); print("render", f, time.time() - t0, flush=True)

