"""Ретаргет CMU mocap + накладання бойових поз. Кліп = (G[f,b,3,3], hip[f,3], dt)."""
import numpy as np, os
from bvh import BVH
from human import *
from scipy.spatial.transform import Rotation as Ro, Slerp
CMU = os.environ.get('CMU', '/home/user/una-dinosauria/cmu-mocap/data')
SRC = dict(Hips='Hips', Spine='Spine', Chest='Spine1', Neck='Neck', Head='Head')
for s, S in (('L', 'Left'), ('R', 'Right')):
    SRC.update({'Shoulder' + s: S + 'Shoulder', 'UpperArm' + s: S + 'Arm', 'LowerArm' + s: S + 'ForeArm', 'Hand' + s: S + 'ForeArm', 'UpperLeg' + s: S + 'UpLeg', 'LowerLeg' + s: S + 'Leg', 'Foot' + s: S + 'Foot', 'Toe' + s: S + 'Foot'})
CHILD = {}
for s in SIDES: CHILD.update({'UpperArm' + s: 'LowerArm' + s, 'LowerArm' + s: 'Hand' + s, 'Hand' + s: 'Fingers' + s, 'UpperLeg' + s: 'LowerLeg' + s, 'LowerLeg' + s: 'Foot' + s})
SCH = dict(LeftArm='LeftForeArm', LeftForeArm='LeftHand', RightArm='RightForeArm', RightForeArm='RightHand', LeftUpLeg='LeftLeg', LeftLeg='LeftFoot', RightUpLeg='RightLeg', RightLeg='RightFoot')
_b = {}
def src(n):
    if n not in _b: _b[n] = BVH(f'{CMU}/{int(n.split("_")[0]):03d}/{n}.bvh')
    return _b[n]
FPS = 1 / 30.
def slerpR(A, B, t):
    d = Ro.from_matrix(np.swapaxes(A, -1, -2).reshape(-1, 3, 3) @ B.reshape(-1, 3, 3)).as_rotvec(); t = np.broadcast_to(np.asarray(t, float).reshape((-1,) + (1,) * (A.ndim - 3)), A.shape[:-2]).reshape(-1, 1)
    return (A.reshape(-1, 3, 3) @ Ro.from_rotvec(d * t).as_matrix()).reshape(A.shape)

class Rig:
    def __init__(s, J): s.J = J; s.D = {b: norm(J[BI[c]] - J[BI[b]]) for b, c in CHILD.items()}
    def mocap(s, name, t0=0, t1=99, loop=False, inplace=True, cyc=(.5, 2.2), speed=1.):
        b = src(name); f0 = int(t0 / b.dt); f1 = min(int(t1 / b.dt), b.n - 1); R = b.R[f0:f1 + 1]; P = b.P[f0:f1 + 1]; i = b.idx; F = len(R)
        G = np.tile(np.eye(3), (F, len(BONES), 1, 1))
        for n, sn in SRC.items():
            k = i[sn]; D = R[:, k] @ b.R0[0, k].T; A = np.eye(3)
            if n in s.D and sn in SCH: A = rot_between(s.D[n], b.P0[0, i[SCH[sn]]] - b.P0[0, k])
            G[:, BI[n]] = D @ A
        for c in ('Jaw',): G[:, BI[c]] = G[:, BI['Head']]
        for S in SIDES:
            for c in ('Fingers', 'FingerTips', 'Thumb'): G[:, BI[c + S]] = G[:, BI['Hand' + S]]
        h = P[:, i['Hips']]; k = s.J[0, 1] / b.P0[0, i['Hips'], 1]
        fwd = G[:max(3, F // 2), 0, :, 2].mean(0) if inplace and np.linalg.norm(h[-1, [0, 2]] - h[0, [0, 2]]) * k < 1 else (h[-1] - h[0] if inplace else G[0, 0, :, 2])
        Y = euler(y=-np.degrees(np.arctan2(fwd[0], fwd[2]))); G = Y @ G; h = (h - h[0] * [1, 0, 1]) @ Y.T * k
        if inplace: 
            u = np.linspace(0, 1, F)[:, None]; h = h - (h[-1] * u) * [1, 0, 1]
        dt = b.dt
        if loop:
            a, z = int(cyc[0] / dt), int(cyc[1] / dt); best = (1e9, 0, F - 1); step = 1 if F < 120 else 3
            for p in range(0, F - a, step):
                for q in range(p + a, min(p + z, F), step):
                    e = np.abs(G[p] - G[q])[[0, 1, 2, 7, 8, 13, 14, 18, 19, 24, 25]].sum() 
                    if q + 1 < F and p + 1 < F: e += 4 * np.abs((G[p + 1] - G[p]) - (G[q + 1] - G[q]))[[13, 14, 24, 25]].sum()
                    if e < best[0]: best = (e, p, q)
            _, p, q = best; G = G[p:q + 1]; h = h[p:q + 1].copy(); F = len(G); u = np.linspace(0, 1, F)
            h -= np.outer(u, h[-1] - h[0]); h[:, [0, 2]] -= h[:, [0, 2]].mean(0)
            w = np.where(u > .75, (u - .75) / .25, 0); G = slerpR(G, slerpR(G, np.einsum('bij,bjk,fbkl->fbil', G[0], np.swapaxes(G[-1], -1, -2), G), np.ones(F)), w)
            G[-1] = G[0]
        return s.resample((G, h, dt / speed))
    def resample(s, c, dt=1 / 20.):
        G, h, d = c; T = (len(G) - 1) * d; n = max(2, int(round(T / dt)) + 1); x = np.linspace(0, len(G) - 1, n); a = np.floor(x).astype(int).clip(0, len(G) - 2); t = x - a
        return slerpR(G[a], G[a + 1], t), h[a] * (1 - t[:, None]) + h[a + 1] * t[:, None], T / (n - 1)
    def rest(s, n=2, dur=1.):
        return np.tile(np.eye(3), (n, len(BONES), 1, 1)), np.tile(s.J[0], (n, 1)), dur / (n - 1)
    def hold(s, c, f, dur, dt=1 / 20.):
        n = int(dur / dt) + 1; return np.repeat(c[0][f:f + 1], n, 0), np.repeat(c[1][f:f + 1], n, 0), dur / (n - 1)
    def overlay(s, c, keys):
        """keys: [(t, {bone: (x,y,z) | ('dir',x,y,z) | 'hip': (dx,dy,dz)})]; кут — локальний додаток, dir — напрям кістки у фреймі грудей/тазу. Плавно між ключами."""
        G, h, dt = c; F = len(G); L = s.local(G); h = h.copy(); T = np.arange(F) * dt; ts = [k[0] for k in keys]
        bones = sorted({b for _, k in keys for b in k if b != 'hip'}, key=lambda b: BI[b]); W = {}
        for b in bones:
            for f in range(F):
                j = max(0, np.searchsorted(ts, T[f], 'right') - 1); k = min(j + 1, len(keys) - 1); u = 0 if j == k else float(smooth(ts[j], ts[k], T[f]))
                def ev(q):
                    v = keys[q][1].get(b)
                    if v is None: return L[f, BI[b]]
                    if v[0] == 'dir':
                        G2 = rot_between(s.D[b], v[1:4]); 
                        if len(v) > 4: G2 = Ro.from_rotvec(norm(np.array(v[1:4], float)) * np.radians(v[4])).as_matrix() @ G2
                        return ('g', G2)
                    return L[f, BI[b]] @ euler(*v)
                A, B = ev(j), ev(k); W[(f, b)] = (A, B, u)
        out = L.copy(); Gn = np.zeros_like(G)
        for i, b in enumerate(BONES):
            p = PARENT[i]
            for f in range(F):
                PG = Gn[f, p] if p >= 0 else np.eye(3)
                if (f, b) in W:
                    A, B, u = W[(f, b)]; ref = Gn[f, BI['Chest']] if 'Arm' in b or 'Hand' in b else Gn[f, BI['Hips']]
                    A = PG.T @ ref @ A[1] if isinstance(A, tuple) else A; B = PG.T @ ref @ B[1] if isinstance(B, tuple) else B
                    out[f, i] = slerpR(A[None], B[None], u)[0]
                Gn[f, i] = PG @ out[f, i]
        hk = np.array([k[1].get('hip', (0, 0, 0)) for k in keys], float)
        for f in range(F):
            j = max(0, np.searchsorted(ts, T[f], 'right') - 1); k = min(j + 1, len(keys) - 1); u = 0 if j == k else smooth(ts[j], ts[k], T[f]); h[f] += hk[j] * (1 - u) + hk[k] * u
        return Gn, h, dt
    def local(s, G):
        L = G.copy()
        for i, p in enumerate(PARENT):
            if p >= 0: L[:, i] = np.swapaxes(G[:, p], -1, -2) @ G[:, i]
        return L
    def fk(s, c):
        G, h, _ = c; P = np.zeros(G.shape[:2] + (3,))
        for i, p in enumerate(PARENT): P[:, i] = h if p < 0 else P[:, p] + G[:, p] @ (s.J[i] - s.J[p])
        return P
    def ground(s, c, mode='min'):
        G, h, dt = c; P = s.fk(c); f = [BI[b] for b in ('ToeL', 'ToeR', 'FootL', 'FootR')]; r = s.J[f, 1]; m = (P[:, f, 1] - r).min(1)
        h = h.copy(); h[:, 1] -= m if mode == 'all' else np.percentile(m, 20); return G, h, dt
