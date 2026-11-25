"""Shared helpers for the DARKFORGE 'World Awakens' Blender build (Blender 5.x bpy)."""
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler

FPS = 30
DUR = 44.5
NF = int(round(DUR * FPS))

def T(sec):
    """seconds -> frame number (1-based)."""
    return int(round(sec * FPS)) + 1

def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)

def smoother(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)

def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))

def lerp(a, b, k):
    return a + (b - a) * k

# ---------------------------------------------------------------- objects
def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj

def new_collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c

def mesh_obj(name, verts, faces, coll=None, smooth_shade=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth_shade:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    return link(ob, coll)

def grid_mesh(name, xs, ys, zfun, coll=None):
    X, Y = np.meshgrid(xs, ys)
    Z = zfun(X, Y)
    nx, ny = len(xs), len(ys)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    faces = np.stack([a, b, c, d], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(len(faces) * 4)
    me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", (np.arange(len(faces)) * 4).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 4, np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    link(ob, coll)
    return ob, X, Y, Z

def set_point_attr(ob, name, values, kind="FLOAT"):
    me = ob.data
    if name in me.attributes:
        me.attributes.remove(me.attributes[name])
    at = me.attributes.new(name, kind, "POINT")
    at.data.foreach_set("value", np.asarray(values, np.float32).ravel())

def prim(kind, name, coll=None, **kw):
    fn = {"cube": bpy.ops.mesh.primitive_cube_add, "cyl": bpy.ops.mesh.primitive_cylinder_add,
          "cone": bpy.ops.mesh.primitive_cone_add, "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
          "ico": bpy.ops.mesh.primitive_ico_sphere_add, "torus": bpy.ops.mesh.primitive_torus_add,
          "plane": bpy.ops.mesh.primitive_plane_add}[kind]
    fn(**kw)
    ob = bpy.context.active_object
    ob.name = name
    if coll is not None:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return ob

def apply_tf(ob):
    mb = ob.matrix_basis.copy()
    ob.data.transform(mb)
    ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)

def add_bevel(ob, w=0.004, seg=2, subsurf=0):
    m = ob.modifiers.new("bevel", "BEVEL"); m.width = w; m.segments = seg; m.limit_method = "ANGLE"
    if subsurf:
        s = ob.modifiers.new("sub", "SUBSURF"); s.levels = subsurf; s.render_levels = subsurf
    return ob

def set_mat(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)

# ---------------------------------------------------------------- noise (numpy)
def value_noise(X, Y, scale, seed, octaves=5, pers=0.5):
    from scipy.ndimage import map_coordinates
    rng = np.random.default_rng(seed)
    out = np.zeros_like(X, dtype=np.float64)
    amp, tot, f = 1.0, 0.0, 1.0 / scale
    for o in range(octaves):
        g = rng.random((260, 260))
        u = (X * f) % 255; v = (Y * f) % 255
        out += amp * map_coordinates(g, [v, u], order=3, mode="wrap")
        tot += amp; amp *= pers; f *= 2.0
    return out / tot

# ---------------------------------------------------------------- materials
def new_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m

def principled(name, base=(0.5, 0.5, 0.5), metal=0.0, rough=0.5, emis=None, es=0.0, spec=0.5, alpha=None):
    m = new_mat(name)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if emis is not None:
        p.inputs["Emission Color"].default_value = (*emis, 1)
        p.inputs["Emission Strength"].default_value = es
    return m

def node(nt, kind, loc=(0, 0), **inputs):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in inputs.items():
        if k.startswith("_"):
            setattr(n, k[1:], v)
        else:
            n.inputs[k].default_value = v
    return n

def lnk(nt, a, b):
    nt.links.new(a, b)
