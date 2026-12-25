"""Ядро персонажів: MakeHuman CC0 mesh -> морфи, 28 кісток, UV-растеризація, запис GLB."""
import json, struct, numpy as np, os
from scipy import ndimage
MH = os.environ.get('MH_DATA', '/home/user/makehumancommunity/makehuman/makehuman/data')
SIDES = ('L', 'R')
BONES = ['Hips', 'Spine', 'Chest', 'Neck', 'Head', 'Jaw']; PARENT = [-1, 0, 1, 2, 3, 4]
for s in SIDES:
    b = len(BONES)
    BONES += [n + s for n in ('Shoulder', 'UpperArm', 'LowerArm', 'Hand', 'Fingers', 'FingerTips', 'Thumb', 'UpperLeg', 'LowerLeg', 'Foot', 'Toe')]
    PARENT += [2, b, b + 1, b + 2, b + 3, b + 4, b + 3, 0, b + 7, b + 8, b + 9]
BI = {n: i for i, n in enumerate(BONES)}
HEADJ = {'Hips': 'root____head', 'Spine': 'spine04____head', 'Chest': 'spine02____head', 'Neck': 'neck01____head', 'Head': 'head____head', 'Jaw': 'jaw____head'}
for s in SIDES:
    HEADJ.update({'Shoulder' + s: f'clavicle.{s}____head', 'UpperArm' + s: f'upperarm01.{s}____head', 'LowerArm' + s: f'lowerarm01.{s}____head',
                  'Hand' + s: f'wrist.{s}____head', 'Fingers' + s: f'finger3-1.{s}____head', 'FingerTips' + s: f'finger3-2.{s}____head', 'Thumb' + s: f'finger1-1.{s}____head',
                  'UpperLeg' + s: f'upperleg01.{s}____head', 'LowerLeg' + s: f'lowerleg01.{s}____head', 'Foot' + s: f'foot.{s}____head', 'Toe' + s: f'toe3-1.{s}____head'})

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def rot_between(a, b):
    a, b = norm(np.asarray(a, float)), norm(np.asarray(b, float)); v = np.cross(a, b); c = float(a @ b)
    if c < -0.9999: return np.diag([1, -1, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def euler(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def quat(R):
    from scipy.spatial.transform import Rotation as Ro
    s = R.shape[:-2]; q = Ro.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(s + (4,)); return q

class Noise:
    def __init__(s, seed=0): s.g = np.random.default_rng(seed).random((48, 48, 48)).astype(np.float32)
    def n(s, p, f): return ndimage.map_coordinates(s.g, (np.asarray(p, np.float32) * f).T + 7.3, order=1, mode='grid-wrap')
    def fbm(s, p, f, o=4):
        r = 0; a = .5; t = 0
        for i in range(o): r = r + a * s.n(p + i * 1.7, f * 2 ** i); t += a; a *= .5
        return r / t
    def ridge(s, p, f, o=3):
        r = 0; a = .5; t = 0
        for i in range(o): r = r + a * (1 - np.abs(2 * s.fbm(p + i * 3.1, f * 2 ** i, 2) - 1)); t += a; a *= .5
        return r / t

class Base:
    """Базова топологія, спільна для всіх персонажів."""
    def __init__(s):
        V, T, G, F, FT = [], [], None, {}, {}
        for l in open(MH + '/3dobjs/base.obj'):
            if l[:2] == 'v ': V.append(l.split()[1:4])
            elif l[:3] == 'vt ': T.append(l.split()[1:3])
            elif l[:2] == 'g ': G = l.split()[1]
            elif l[:2] == 'f ':
                p = [q.split('/') for q in l.split()[1:]]
                for k in range(1, len(p) - 1):
                    F.setdefault(G, []).append([int(p[0][0]) - 1, int(p[k][0]) - 1, int(p[k + 1][0]) - 1])
                    if len(p[0]) > 1 and p[0][1]: FT.setdefault(G, []).append([int(p[0][1]) - 1, int(p[k][1]) - 1, int(p[k + 1][1]) - 1])
        s.V = np.array(V, float); s.T = np.array(T, float); s.F = {k: np.array(v) for k, v in F.items()}; s.FT = {k: np.array(v) for k, v in FT.items()}
        sk = json.load(open(MH + '/rigs/default.mhskel')); s.joints = sk['joints']; par = {k: v['parent'] for k, v in sk['bones'].items()}
        def m(b):
            side = b[-1] if b[-2:] in ('.L', '.R') else ''; r = b[:-2] if side else b
            if r in ('root', 'pelvis'): return 'Hips'
            if r in ('spine05', 'spine04', 'spine03'): return 'Spine'
            if r in ('spine01', 'spine02', 'breast'): return 'Chest'
            if r.startswith('neck'): return 'Neck'
            for a, c in (('clavicle', 'Shoulder'), ('shoulder', 'Shoulder'), ('upperarm', 'UpperArm'), ('lowerarm', 'LowerArm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('finger1', 'Thumb'), ('upperleg', 'UpperLeg'), ('lowerleg', 'LowerLeg'), ('foot', 'Foot'), ('toe', 'Toe')):
                if r.startswith(a): return c + side
            if r.startswith('finger'): return ('Fingers' if r.endswith('-1') else 'FingerTips') + side
            q = b
            while q:
                if q == 'jaw': return 'Jaw'
                q = par[q]
            return 'Head'
        s.W = np.zeros((len(s.V), len(BONES)), np.float32)
        for b, l in json.load(open(MH + '/rigs/default_weights.mhw'))['weights'].items():
            a = np.array(l); np.add.at(s.W, (a[:, 0].astype(int), BI[m(b)]), a[:, 1])
        s.W /= np.maximum(s.W.sum(1, keepdims=True), 1e-6); s._c = {}
    def target(s, name):
        if name not in s._c:
            d = np.zeros_like(s.V)
            for l in open(f'{MH}/targets/{name}.target'):
                if l[0] != '#' and l.strip():
                    q = l.split(); d[int(q[0])] = [float(x) for x in q[1:4]]
            s._c[name] = d
        return s._c[name]
    def build(s, macros, targets):
        V = s.V.copy()
        for n, w in macros.items(): V += w * s.target('macrodetails/' + n)
        for n, w in targets.items():
            for nn in ([n.replace('*', 'l'), n.replace('*', 'r')] if '*' in n else [n]): V += w * s.target(nn)
        J = np.array([V[s.joints[HEADJ[b]]].mean(0) for b in BONES]); lo = V[s.F['body']].min((0, 1))[1]
        V[:, 1] -= lo; J[:, 1] -= lo
        return V * .1, J * .1

def raster(uv, tris, size):
    """Карта: індекс трикутника + барицентричні координати на кожен тексель (з розширенням країв)."""
    idx = np.full((size, size), -1, np.int32); bc = np.zeros((size, size, 3), np.float32)
    P = np.stack([uv[..., 0] * size - .5, (1 - uv[..., 1]) * size - .5], -1)
    for t in range(len(P)):
        a, b, c = P[t]; x0, y0 = np.floor(P[t].min(0)).astype(int); x1, y1 = np.ceil(P[t].max(0)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, size), min(y1, size)
        if x1 <= x0 or y1 <= y0: continue
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12: continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; l2 = 1 - l0 - l1
        m = (l0 > -.02) & (l1 > -.02) & (l2 > -.02)
        idx[Y[m], X[m]] = t; bc[Y[m], X[m]] = np.stack([l0[m], l1[m], l2[m]], -1)
    _, (iy, ix) = ndimage.distance_transform_edt(idx < 0, return_indices=True)
    return idx[iy, ix], bc[iy, ix]
def interp(attr, tris, idx, bc):
    a = attr[tris[idx.ravel()]]; b = bc.reshape(-1, 3)
    return np.einsum('ij,ij...->i...', b, a).astype(np.float32)
def vnormals(V, tris):
    n = np.cross(V[tris[:, 1]] - V[tris[:, 0]], V[tris[:, 2]] - V[tris[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, tris[:, k], n)
    return norm(N)
def height_to_normal(h, strength):
    gx = ndimage.sobel(h, 1) / 8; gy = ndimage.sobel(h, 0) / 8
    n = np.stack([-gx * strength, gy * strength, np.ones_like(h)], -1); return ((norm(n) * .5 + .5) * 255).astype(np.uint8)

class GLB:
    def __init__(s): s.bin = bytearray(); s.j = dict(asset=dict(version='2.0', generator='deadzone'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[{}], skins=[], animations=[])
    def acc(s, a, typ, ct, target=None, mm=False):
        a = np.ascontiguousarray(a); 
        while len(s.bin) % 4: s.bin.append(0)
        bv = dict(buffer=0, byteOffset=len(s.bin), byteLength=a.nbytes)
        if target: bv['target'] = target
        s.bin += a.tobytes(); s.j['bufferViews'].append(bv)
        d = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
        if mm: d['min'] = np.atleast_1d(a.min(0)).tolist(); d['max'] = np.atleast_1d(a.max(0)).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors']) - 1
    def tex(s, uri): s.j['images'].append(dict(uri=uri)); s.j['textures'].append(dict(source=len(s.j['images']) - 1, sampler=0)); return dict(index=len(s.j['textures']) - 1)
    def mat(s, name, alb=None, nrm=None, orm=None, col=(1, 1, 1, 1), rough=.8, metal=0., cutoff=None, double=False, emis=None, emtex=None):
        p = dict(baseColorFactor=list(col), roughnessFactor=rough, metallicFactor=metal)
        if alb: p['baseColorTexture'] = s.tex(alb)
        if orm: p['metallicRoughnessTexture'] = s.tex(orm); p['roughnessFactor'] = 1.
        m = dict(name=name, pbrMetallicRoughness=p, doubleSided=double)
        if nrm: m['normalTexture'] = s.tex(nrm)
        if cutoff: m['alphaMode'] = 'MASK'; m['alphaCutoff'] = cutoff
        if emis: m['emissiveFactor'] = list(emis)
        if emtex: m['emissiveTexture'] = s.tex(emtex)
        s.j['materials'].append(m); return len(s.j['materials']) - 1
    def prim(s, V, N, UV, F, mat, W=None, col=None):
        at = dict(POSITION=s.acc(V.astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=s.acc(N.astype(np.float32), 'VEC3', 5126, 34962), TEXCOORD_0=s.acc(UV.astype(np.float32), 'VEC2', 5126, 34962))
        if W is not None:
            o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w = w / w.sum(1, keepdims=True); o = np.where(w > 0, o, 0)
            at['JOINTS_0'] = s.acc(o.astype(np.uint8), 'VEC4', 5121, 34962); at['WEIGHTS_0'] = s.acc(w.astype(np.float32), 'VEC4', 5126, 34962)
        if col is not None: at['COLOR_0'] = s.acc(col.astype(np.float32), 'VEC4', 5126, 34962)
        return dict(attributes=at, indices=s.acc(F.astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), material=mat)
    def skeleton(s, J, bones=BONES, parent=PARENT):
        base = len(s.j['nodes'])
        for i, n in enumerate(bones):
            p = parent[i]; s.j['nodes'].append(dict(name=n, translation=(J[i] - (J[p] if p >= 0 else 0)).tolist(), rotation=[0, 0, 0, 1], scale=[1, 1, 1]))
            if p >= 0: s.j['nodes'][base + p].setdefault('children', []).append(base + i)
        ib = np.tile(np.eye(4, dtype=np.float32), (len(bones), 1, 1)); ib[:, 3, :3] = -J
        s.j['skins'].append(dict(joints=list(range(base, base + len(bones))), inverseBindMatrices=s.acc(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=base))
        s.j['scenes'][0]['nodes'].append(base); return base
    def anim(s, name, dt, base, L, hip, J, parent=PARENT):
        t = s.acc((np.arange(len(L)) * dt).astype(np.float32), 'SCALAR', 5126, mm=True); a = dict(name=name, samplers=[], channels=[])
        q = quat(L)
        for f in range(1, len(q)):
            m = (q[f] * q[f - 1]).sum(-1) < 0; q[f][m] *= -1
        for b in range(L.shape[1]):
            a['samplers'].append(dict(input=t, output=s.acc(q[:, b].astype(np.float32), 'VEC4', 5126), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=base + b, path='rotation')))
        if hip is not None:
            a['samplers'].append(dict(input=t, output=s.acc(hip.astype(np.float32), 'VEC3', 5126), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=base, path='translation')))
        s.j['animations'].append(a)
    def save(s, path):
        while len(s.bin) % 4: s.bin.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.bin))]; j = {k: v for k, v in s.j.items() if v != []}
        js = json.dumps(j).encode(); js += b' ' * (-len(js) % 4)
        open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(js) + 8 + len(s.bin)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(s.bin), 0x004E4942) + bytes(s.bin))
