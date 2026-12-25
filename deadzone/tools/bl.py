"""Hard-surface помічники для Blender (bpy). Вісь: Y вперед, Z вгору, X вправо -> Godot -Z вперед."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
class Part:
    """Накопичує геометрію в один меш; k — масштаб одиниць (0.001 для мм)."""
    def __init__(s, name, k=1., uv=1.): s.name, s.k, s.uv = name, k, uv; s.bm = bmesh.new(); s.mats = []; s.col = s.bm.loops.layers.color.new('Col'); s.uvl = s.bm.loops.layers.uv.new('UVMap')
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _add(s, bm, m, M=None, bev=0, seg=2, smooth=True, ang=30):
        if bev:
            ed = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > math.radians(ang)]; r = bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True); w = set(r['faces'])
        else: w = set()
        if M is not None: bm.transform(M)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); vs = [s.bm.verts.new(v.co * s.k) for v in bm.verts]; i = s.mi(m)
        for f in bm.faces:
            try: g = s.bm.faces.new([vs[v.index] for v in f.verts])
            except ValueError: continue
            g.material_index = i; g.smooth = smooth; c = 1. if f in w else .0
            for l in g.loops: l[s.col] = (c, c, c, 1)
        bm.free()
    def prof(s, pts, w, m, bev=2., x=0, seg=2, M=None):
        """Профіль у площині (y,z), видавлений на ширину w по X."""
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x - w / 2, p[0], p[1])) for p in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(w, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); s._add(bm, m, M, bev, seg)
    def box(s, c, d, m, bev=2., rot=None, seg=1):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts); M = Matrix.Translation(c)
        if rot: M = M @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
        s._add(bm, m, M, bev, seg)
    def lathe(s, a, b, prof, m, seg=20, caps=True):
        """Тіло обертання вздовж a->b: prof=[(t,r)...] t у одиницях довжини від a."""
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); bm = bmesh.new(); R = []
        for t, r in prof: R.append([bm.verts.new(a + d * t + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * max(r, 1e-4)) for j in range(seg)])
        for p, q in zip(R, R[1:]):
            for j in range(seg): bm.faces.new([p[j], p[(j + 1) % seg], q[(j + 1) % seg], q[j]])
        if caps: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
        s._add(bm, m)
    def cyl(s, a, b, r, m, seg=20, r2=None, ch=.12):
        L = (Vector(b) - Vector(a)).length; r2 = r2 or r; c = min(r, r2) * ch; s.lathe(a, b, [(0, r - c), (c, r), (L - c, r2), (L, r2 - c)], m, seg)
    def tube(s, a, b, r, ri, m, seg=20): L = (Vector(b) - Vector(a)).length; s.lathe(a, b, [(L * .7, ri), (0, ri), (0, r), (L, r), (L, ri), (L * .69, ri)], m, seg, False)
    def path(s, pts, r, m, seg=8):
        for a, b in zip(pts, pts[1:]): s.cyl(a, b, r, m, seg, ch=.02)
    def grid(s, f, nu, nv, m, smooth=True, closed=False):
        """Параметрична поверхня f(u,v)->(x,y,z)."""
        bm = bmesh.new(); V = [[bm.verts.new(f(i / nu, j / nv)) for j in range(nv + (0 if closed else 1))] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv): bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][(j + 1) % len(V[0])], V[i][(j + 1) % len(V[0])]])
        s._add(bm, m, smooth=smooth)
    def obj(s, parent=None, sharp=35, flat=False):
        me = bpy.data.meshes.new(s.name); bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=1e-6)
        for f in s.bm.faces:   # box-UV у метрах
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops: c = l.vert.co; l[s.uvl].uv = ((c.y, c.z) if ax == 0 else (c.x, c.z) if ax == 1 else (c.x, c.y)) if True else 0; l[s.uvl].uv *= s.uv
        s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(mat(m))
        me.set_sharp_from_angle(angle=math.radians(sharp)); o = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(o)
        if parent: o.parent = parent
        return o
def empty(n, loc, parent=None, k=1.):
    o = bpy.data.objects.new(n, None); o.location = Vector(loc) * k; bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_animations=False, export_tangents=False)
    n = sum(len(p.vertices) - 2 for m in bpy.data.meshes for p in m.polygons); print(path.split('/')[-1], n, 'tris', flush=True)
