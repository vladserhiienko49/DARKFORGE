"""Мінімальний BVH-парсер + FK. Повертає глобальні обертання/позиції суглобів."""
import numpy as np

def _rot(axis, a):
    c, s = np.cos(a), np.sin(a); R = np.zeros(a.shape + (3, 3)); R[..., 0, 0] = R[..., 1, 1] = R[..., 2, 2] = 1
    i, j = {'X': (1, 2), 'Y': (2, 0), 'Z': (0, 1)}[axis]
    R[..., i, i] = c; R[..., j, j] = c; R[..., i, j] = -s; R[..., j, i] = s
    return R

class BVH:
    def __init__(self, path, step=4):
        self.names, self.parent, self.off, ch = [], [], [], []
        stack = []; end = False; self.tail = {}
        lines = open(path).read().split('\n'); k = 0
        while not lines[k].startswith('MOTION'):
            t = lines[k].split(); k += 1
            if not t: continue
            if t[0] in ('ROOT', 'JOINT'):
                self.names.append(t[1]); self.parent.append(stack[-1] if stack else -1); cur = len(self.names) - 1
            elif t[0] == 'End': end = True
            elif t[0] == '{': stack.append(-2 if end else cur)
            elif t[0] == '}':
                if stack.pop() == -2: end = False
            elif t[0] == 'OFFSET':
                o = list(map(float, t[1:4]))
                if end: self.tail[cur] = o
                else: self.off.append(o)
            elif t[0] == 'CHANNELS': ch.append(t[2:])
        self.dt = float(lines[k + 2].split()[-1]) * step
        rows = [l for l in lines[k + 3:] if l.strip()]
        first = np.array(rows[0].split(), float)
        D = np.array([r.split() for r in rows[1::step]], float)
        self.n = len(D); self.off = np.array(self.off)
        self.R, self.P = self._fk(D, ch)
        self.R0, self.P0 = self._fk(first[None], ch)   # перший кадр — T-поза
        self.idx = {n: i for i, n in enumerate(self.names)}

    def _fk(self, D, ch):
        N = len(self.names); F = len(D)
        R = np.zeros((F, N, 3, 3)); P = np.zeros((F, N, 3)); c = 0
        for j in range(N):
            L = np.tile(np.eye(3), (F, 1, 1)); pos = np.tile(self.off[j], (F, 1)).astype(float)
            for name in ch[j]:
                v = D[:, c]; c += 1
                if 'position' in name: pos[:, 'XYZ'.index(name[0])] = v
                else: L = L @ _rot(name[0], np.radians(v))
            p = self.parent[j]
            if p < 0: R[:, j] = L; P[:, j] = pos
            else: R[:, j] = R[:, p] @ L; P[:, j] = P[:, p] + np.einsum('fij,fj->fi', R[:, p], pos)
        return R, P
