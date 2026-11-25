"""Render frames from darkforge_world.blend.
python3 render.py --out DIR [--frames 1,30,90 | --range 1 1335] [--preview] [--scale 0.5] [--samples N]"""
import os, sys, time, argparse
import bpy, addon_utils

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default="")
ap.add_argument("--range", nargs=2, type=int)
ap.add_argument("--preview", action="store_true")
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=0)
ap.add_argument("--blend", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkforge_world.blend"))
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

bpy.ops.wm.open_mainfile(filepath=a.blend)
addon_utils.enable("cycles", default_set=True)
sc = bpy.context.scene
sc.render.resolution_percentage = int(round(a.scale * 100))
if a.samples:
    sc.cycles.samples = a.samples
sc.cycles.device = "CPU"
os.makedirs(a.out, exist_ok=True)
if a.preview:
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
frames = [int(x) for x in a.frames.split(",") if x] if a.frames else list(range(a.range[0], a.range[1] + 1))
ext = ".png" if a.preview else ".exr"
t0 = time.time()
for i, f in enumerate(frames):
    path = os.path.join(a.out, f"f{f:05d}{ext}")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    if sc.compositing_node_group and "MistOut" in sc.compositing_node_group.nodes:
        mo = sc.compositing_node_group.nodes["MistOut"]
        mo.directory = a.out; mo.file_name = f"m{f:05d}_"
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {f} {time.time() - t1:.1f}s total {time.time() - t0:.0f}s", flush=True)
print("RENDER DONE", flush=True)
