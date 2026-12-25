"""Рослинність і каміння зі сканів Poly Haven (CC0): рендер гілок у картки + легкі моделі. python make_nature.py <тека з gltf>"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); PH = os.path.abspath(sys.argv[1]); TX = H + '/../assets/textures/'; OUT = H + '/../assets/props/'; pi = math.pi
def load(a): bpy.ops.import_scene.gltf(filepath=f'{PH}/{a}/{a}.gltf'); return [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.get('u')]
def flat(ao=.5):
    """Альбедо + трохи затінення замість освітлення: картка не несе в собі сонця."""
    for m in bpy.data.materials:
        if not m.node_tree or m.get('f'): continue
        m['f'] = 1; t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None); out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
        if not b: continue
        N = t.nodes.new; L = t.links.new; e = N('ShaderNodeEmission'); a = N('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = .12; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = ao
        c = b.inputs['Base Color']; L(c.links[0].from_socket, mx.inputs[6]) if c.links else setattr(mx.inputs[6], 'default_value', c.default_value); L(a.outputs['AO'], mx.inputs[7]); L(mx.outputs[2], e.inputs[0]); tr = N('ShaderNodeBsdfTransparent'); s = N('ShaderNodeMixShader'); al = b.inputs['Alpha']
        if al.links: L(al.links[0].from_socket, s.inputs[0])
        else: s.inputs[0].default_value = 1
        L(tr.outputs[0], s.inputs[1]); L(e.outputs[0], s.inputs[2]); L(s.outputs[0], out.inputs['Surface'])
def shoot(f, c, w, h, px, sat=1., lum=None, key=False):
    S = bpy.context.scene; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h); o = bpy.data.objects.new('c', cam); S.collection.objects.link(o); o.location = (c[0], c[1] - 30, c[2]); o.rotation_euler = (pi / 2, 0, 0); S.camera = o; cam.clip_end = 90
    S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.device = 'CPU'; S.cycles.transparent_max_bounces = 400; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.resolution_x = px; S.render.resolution_y = int(px * h / w) if h != w else px; S.render.filepath = f; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(f)).astype(float); k = a[..., 3:] > 100; g = a[..., :3].mean(-1, keepdims=True); r = g + (a[..., :3] - g) * sat
    if key: a[..., 3:] *= (a[..., :3].max(-1, keepdims=True) > 22); k = a[..., 3:] > 100; r = r * np.array([1.12, .98, .72])
    if lum: r *= lum / r[k[..., 0]].mean()
    Image.fromarray(np.concatenate([r.clip(0, 255), a[..., 3:]], -1).astype('uint8')).save(f)
def cards():
    reset(); [bpy.data.objects.remove(o) for o in load('fir_sapling') if not o.name.startswith('fir_sapling_a')]; flat(.6); shoot(TX + 'leaf_fir.png', (0, 0, .65), .86, 1.32, 512, .75, 60)
    reset(); R = random.Random(2); src = load('shrub_03'); 
    for i in range(16): q = src[i % 4]; o = q.copy(); o['u'] = 1; o.location = (R.uniform(-.17, .17), R.uniform(-.1, .1), 0); o.rotation_euler = (R.uniform(-.35, .35), R.uniform(-.5, .5) + o.location.x * 1.6, R.random() * 6); o.rotation_mode = 'XYZ'; o.scale = [R.uniform(.8, 1.1)] * 3; bpy.context.scene.collection.objects.link(o)
    [bpy.data.objects.remove(o) for o in src]; flat(.5); shoot(TX + 'leaf_shrub.png', (0, 0, .22), .56, .46, 512, .7, 58)
    reset(); src = load('grass_bermuda_01'); src = [o for o in src if any(k in o.name for k in ('medium', 'single', 'seedling'))]
    for i in range(130): q = R.choice(src); o = q.copy(); o['u'] = 1; o.location = (R.uniform(-.2, .2), R.uniform(-.05, .05), 0); o.rotation_mode = 'XYZ'; o.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.3, .3), R.random() * 6); o.scale = [R.uniform(.9, 1.5)] * 3; bpy.context.scene.collection.objects.link(o)
    [bpy.data.objects.remove(o) for o in src]; flat(.4); shoot(TX + 'leaf_grass.png', (0, 0, .11), .44, .23, 512, .55, 74, True)
def quads(name, Q, m, extra=None):
    """Q: [(4 точки, 4 uv, нормаль-центр)] -> меш із «надутими» нормалями."""
    V, F, U = [], [], []
    for p, uv, _ in Q: k = len(V); V += p; F.append((k, k + 1, k + 2, k + 3)); U += uv
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); l = me.uv_layers.new(name='UVMap')
    for i, u in enumerate(U): l.data[i].uv = u
    me.materials.append(mat(m)); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.normals_split_custom_set([tuple((Vector(v) - Vector(q[2])).normalized()) for q in Q for v in q[0]]); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def fir(name, H_, W, seed, dens=1., bare=0.):
    reset(); R = random.Random(seed); b = Part('Trunk', 1., .7); b.lathe((0, 0, -.4), (0, 0, H_ * .96), [(0, H_ * .014 + .05), (.8, H_ * .012 + .01), (H_ * .5, H_ * .008), (H_ * .95, .02)], 'bark', 8, False); b.obj(); Q = []; z = H_ * (.10 + bare)
    while z < H_ * .95:
        t = (z / H_ - .1) / .85; L = W * (1 - max(0, t)) ** .8 * R.uniform(.85, 1.1) + .25; n = max(5, int(8 * dens)); a0 = R.random() * 6
        for i in range(n):
            if R.random() < .08: continue
            a = a0 + i * 2.4 + R.uniform(-.2, .2); zz = z + R.uniform(-.5, .5) * H_ * .045; l = L * R.uniform(.8, 1.15); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); up = .32 - .55 * (1 - t); w = l * .42; tw = R.uniform(-.25, .25)
            P = lambda u, v: Vector((0, 0, zz)) + d * l * u + Vector((0, 0, 1)) * (l * u * up * .8 - l * .16 * u * u - abs(v) * w * .35 + v * w * tw) + s * v * w
            for u0, u1 in ((0, .5), (.5, 1)):
                for v0, v1 in ((-1, 0), (0, 1)): Q.append(([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], [((v + 1) / 2, .02 + u * .97) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], (0, 0, z - l * .7)))
            f = l * .38; Q.append(([P(0, 0) - Vector((0, 0, f)), P(.95, 0) - Vector((0, 0, f)), P(.95, 0) + Vector((0, 0, f)), P(0, 0) + Vector((0, 0, f))], [(0, .02), (0, .97), (1, .97), (1, .02)], (0, 0, z - l * .7)))
        z += (.26 + .22 * (1 - t)) * H_ / 12 * 1.25 / dens
    T = W * .42; zt = H_ - T * 1.5
    for a in (0, pi / 2): s = Vector((math.cos(a), math.sin(a), 0)) * T * .55; c = Vector((0, 0, zt)); q = Vector((0, 0, T * 1.75)); Q.append(([c - s, c + s, c + s + q, c - s + q], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, zt - 1)))
    quads('Leaf', Q, 'leaf_fir'); export(OUT + name + '.glb'); return H_, W
def impostor(name, H_, W):   # знімок готової ялини -> дві перехресні картки для далечини
    lf = bpy.data.materials['leaf_fir']; lf.use_nodes = True; t = lf.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(TX + 'leaf_fir.png')); t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[1], b.inputs['Alpha']); k = bpy.data.materials['bark']; k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.03, .025, .02, 1); flat(.85); w = H_ * .56; shoot(TX + f'leaf_{name}_far.png', (0, 0, H_ / 2), w, H_, 256, 1.)
    reset(); Q = []
    for a in (0, pi / 2): s = Vector((math.cos(a), math.sin(a), 0)) * w / 2; Q.append(([-s, s, s + Vector((0, 0, H_)), -s + Vector((0, 0, H_))], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, -H_ * .3)))
    quads('Far', Q, f'leaf_{name}_far'); export(OUT + name + '_far.glb')
def tuft(name, tex, n, w, h, spread, seed):
    reset(); R = random.Random(seed); Q = []
    for i in range(n): a = pi * i / n + R.uniform(-.2, .2); s = Vector((math.cos(a), math.sin(a), 0)) * w / 2; c = Vector((R.uniform(-1, 1) * spread, R.uniform(-1, 1) * spread, -.02)); u = Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), h * R.uniform(.8, 1.1))); Q.append(([c - s, c + s, c + s + u, c - s + u], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, -h * 2)))
    quads('Leaf', Q, tex); export(OUT + name + '.glb')
def scan(a, name, tris, k=1., keep=None, yup=None, lum=None):
    reset(); obs = load(a); obs = [o for o in obs if not keep or keep in o.name]
    for o in obs: q = bmesh.new(); q.from_mesh(o.data); bmesh.ops.remove_doubles(q, verts=q.verts, dist=1e-5); q.to_mesh(o.data); q.free()
    n = sum(len(o.data.polygons) for o in obs)
    for i, o in enumerate(obs):
        bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / n); bpy.ops.object.modifier_apply(modifier='d')
        for v in o.data.vertices: v.co *= k
        if keep: o.location = (0, 0, 0)
        g = o.data.materials[0].name; mt = mat(f'ph_{g}'); o.data.materials.clear(); o.data.materials.append(mt)
        for s, q, sz in (('diff', '_a.jpg', 1024), ('nor_gl', '_n.png', 1024), ('rough', '_o.jpg', 512)):
            f = [x for x in os.listdir(f'{PH}/{a}/textures') if x.startswith(g) and (s in x or (s == 'rough' and 'arm' in x))]; f = [x for x in f if s in x] or f
            im = Image.open(f'{PH}/{a}/textures/{f[0]}').convert('RGB').resize((sz, sz))
            if s == 'rough' and 'arm' not in f[0]: r = im.split(); im = Image.merge('RGB', (Image.new('L', (sz, sz), 255), r[1] if 'metal' in f[0] else r[0], r[2] if 'metal' in f[0] else Image.new('L', (sz, sz), 0)))
            if s == 'diff' and lum: z = np.asarray(im).astype(float); im = Image.fromarray((z * lum / z.mean()).clip(0, 255).astype('uint8'))
            im.save(TX + f'ph_{g}{q}', quality=88)
    export(OUT + name + '.glb')
def go(): cards()
def go_(): d = fir('fir', 13., 2.9, 3); impostor('fir', *d); fir('fir_b', 8.5, 2.3, 5, .9); fir('fir_c', 16., 2.4, 9, .85, .22)
if __name__ == '__main__' and len(sys.argv) > 2: go()
elif __name__ == '__main__':
    cards(); d = fir('fir', 13., 2.9, 3); impostor('fir', *d); fir('fir_b', 8.5, 2.3, 5, .9); fir('fir_c', 16., 2.4, 9, .85, .22)
    tuft('shrub', 'leaf_shrub', 4, 1.9, 1.35, .25, 1); tuft('grass', 'leaf_grass', 5, 1.5, .62, .45, 2)
    scan('boulder_01', 'boulder', 700, 1.6, lum=92); scan('rock_face_01', 'cliff', 1400, 1.9, lum=92); scan('tree_stump_01', 'stump', 600); scan('dead_tree_trunk', 'log', 500, 1.7); scan('barrel_stove', 'stove', 2200); scan('outdoor_table_chair_set_01', 'table', 1000, 1.15, 'table')
