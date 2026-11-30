"""Generic 2D skeletal rig: sprites with albedo/normal/spec/emission, FK, mip selection, lit rendering."""
import numpy as np, cv2, os, pickle
from gfx import Layer, F, m_poly, m_ell, m_capsule, m_rect, light_layer, hexc

def catmull(pts, closed=True, n=10):
    P = np.asarray(pts, np.float64); k = len(P)
    out = []
    rng = range(k) if closed else range(k - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % k], P[i], P[(i + 1) % k], P[(i + 2) % k]
        if not closed:
            p0 = P[max(i - 1, 0)]; p3 = P[min(i + 2, k - 1)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)

class Cv(Layer):
    """canvas in local metres: x in [x0,x1], y in [y0,y1] (y up), S px per metre (build scale)."""
    def __init__(s, x0, x1, y0, y1, S):
        s.x0, s.x1, s.y0, s.y1, s.S = x0, x1, y0, y1, S
        super().__init__(int(round((x1 - x0) * S)), int(round((y1 - y0) * S)))
    def X(s, x): return (x - s.x0) * s.S
    def Y(s, y): return (s.y1 - y) * s.S
    def pts(s, p): return [(s.X(x), s.Y(y)) for x, y in p]
    def poly(s, p, bev=0.02, smooth=True, **kw):
        q = catmull(p, True, 8) if smooth else np.asarray(p)
        s.shape(m_poly(s.h, s.w, s.pts(q)), bevel=bev * s.S, **kw)
    def ell(s, cx, cy, rx, ry, rot=0.0, bev=None, **kw):
        s.shape(m_ell(s.h, s.w, s.X(cx), s.Y(cy), rx * s.S, ry * s.S, -rot), bevel=(bev if bev is not None else min(rx, ry)) * s.S, **kw)
    def cap(s, p0, p1, r0, r1, bev=None, **kw):
        (a, b), (c, d) = p0, p1
        s.shape(m_capsule(s.h, s.w, (s.X(a), s.Y(b)), (s.X(c), s.Y(d)), r0 * s.S, r1 * s.S), bevel=(bev if bev is not None else min(r0, r1)) * s.S, **kw)
    def rect(s, cx, cy, w, h, rot=0.0, bev=0.012, **kw):
        s.shape(m_rect(s.h, s.w, s.X(cx), s.Y(cy), w * s.S, h * s.S, -rot), bevel=bev * s.S, **kw)
    def glow_spot(s, cx, cy, r, col, k=1.0):
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype(F)
        g = np.exp(-((xx - s.X(cx)) ** 2 + (yy - s.Y(cy)) ** 2) / (2 * (r * s.S) ** 2))
        s.emi += g[..., None] * np.asarray(col, F) * k
        s.a = np.maximum(s.a, 0)  # emission only where sprite exists is handled by compositor

class Sprite:
    def __init__(s, cv: Cv, native_S):
        k = int(round(cv.S / native_S)); base = cv.down(k) if k > 1 else cv
        s.S = native_S; s.pivot = ((0 - cv.x0) * native_S, (cv.y1 - 0) * native_S)
        s.mips = []
        cur = base; pv = s.pivot; scale = 1.0
        for lvl in range(4):
            pm1 = np.dstack([cur.alb * cur.a[..., None], cur.a])
            pm2 = np.dstack([cur.nrm * cur.a[..., None], cur.spec * cur.a])
            pm3 = np.dstack([cur.emi * cur.a[..., None], cur.a * 0])
            s.mips.append((pm1.astype(F), pm2.astype(F), pm3.astype(F), (pv[0] * scale, pv[1] * scale), scale))
            if min(cur.w, cur.h) < 64: break
            cur = cur.down(2); scale *= 0.5
    def pick(s, scale):
        best = s.mips[0]
        for m in s.mips:
            if m[4] >= scale * 0.99: best = m
        return best

class Buf:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.p1 = np.zeros((h, w, 4), F); s.p2 = np.zeros((h, w, 4), F); s.p3 = np.zeros((h, w, 3), F)

def affine_mat(tx, ty, rot_deg, sx=1.0, sy=1.0):
    c, s_ = np.cos(np.radians(rot_deg)), np.sin(np.radians(rot_deg))
    return np.array([[c * sx, -s_ * sy, tx], [s_ * sx, c * sy, ty], [0, 0, 1]], np.float64)

class Rig:
    """parts: dict name -> dict(parent, joint(x,y m), sprite, z, [offset]) ; pose: dict name -> angle deg (+ccw)."""
    def __init__(s, parts, root='root'):
        s.parts = parts; s.root = root
        s.order = sorted(parts.keys(), key=lambda n: parts[n]['z'])
    def fk(s, pose, root_xy):
        W = {}
        def get(n):
            if n in W: return W[n]
            p = s.parts[n]; par = p.get('parent')
            M = np.eye(3) if par is None else get(par)
            j = p['joint']
            T = np.array([[1, 0, j[0]], [0, 1, j[1]], [0, 0, 1]], np.float64)
            if par is None: T = np.array([[1, 0, root_xy[0] + j[0]], [0, 1, root_xy[1] + j[1]], [0, 0, 1]], np.float64)
            a = np.radians(pose.get(n, 0.0)); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
            W[n] = M @ T @ R
            return W[n]
        for n in s.parts: get(n)
        return W
    def render(s, pose, root_xy, ps, origin, buf, flip=False, hide=()):
        """ps px/m; origin=(ox,oy) screen px of world (0,0). returns world matrices."""
        Wm = s.fk(pose, root_xy)
        # camera: world metres (y up) -> screen px
        sgn = -1.0 if flip else 1.0
        Cam = np.array([[sgn * ps, 0, origin[0]], [0, -ps, origin[1]], [0, 0, 1]], np.float64)
        for n in s.order:
            p = s.parts[n]
            if n in hide or p.get('sprite') is None: continue
            spr = p['sprite']
            scale = ps / spr.S
            m1, m2, m3, pv, msc = spr.pick(scale)
            # mip px -> local metres:  x=(px-pvx)/(S*msc), y=-(py-pvy)/(S*msc)
            k = 1.0 / (spr.S * msc)
            L = np.array([[k, 0, -pv[0] * k], [0, -k, pv[1] * k], [0, 0, 1]])
            sc = p.get('scale', 1.0)
            M = Cam @ Wm[n] @ np.diag([sc, sc, 1.0]) @ L
            h, w = m1.shape[:2]
            corners = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64) @ M.T
            x0, y0 = np.floor(corners[:, :2].min(0)).astype(int) - 1; x1, y1 = np.ceil(corners[:, :2].max(0)).astype(int) + 1
            x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, buf.w), min(y1, buf.h)
            if x1c <= x0c or y1c <= y0c: continue
            M2 = M.copy(); M2[0, 2] -= x0c; M2[1, 2] -= y0c
            A = M2[:2]
            sz = (x1c - x0c, y1c - y0c)
            w1 = cv2.warpAffine(m1, A, sz, flags=cv2.INTER_LINEAR, borderValue=0)
            w2 = cv2.warpAffine(m2, A, sz, flags=cv2.INTER_LINEAR, borderValue=0)
            w3 = cv2.warpAffine(m3, A, sz, flags=cv2.INTER_LINEAR, borderValue=0)[..., :3]
            a = w1[..., 3:4]
            # rotate normals into world orientation (part rotation + flip)
            ang = np.arctan2(Wm[n][1, 0], Wm[n][0, 0]); c, sn = np.cos(ang), np.sin(ang)
            nx, ny = w2[..., 0].copy(), w2[..., 1].copy()
            w2[..., 0] = c * nx - sn * ny; w2[..., 1] = sn * nx + c * ny
            if flip: w2[..., 0] *= -1
            sl = (slice(y0c, y1c), slice(x0c, x1c))
            inv = 1 - a
            buf.p1[sl] = w1 + buf.p1[sl] * inv
            buf.p2[sl] = w2 + buf.p2[sl] * inv
            buf.p3[sl] = w3 + buf.p3[sl] * inv
        return Wm

def finish(buf):
    """-> Layer-like object with straight alpha arrays."""
    L = Layer.__new__(Layer)
    a = buf.p1[..., 3]; inv = 1.0 / np.maximum(a, 1e-4)[..., None]
    L.w, L.h = buf.w, buf.h
    L.a = np.clip(a, 0, 1)
    L.alb = buf.p1[..., :3] * inv
    n = buf.p2[..., :3] * inv
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-4)
    L.nrm = n; L.spec = buf.p2[..., 3] * inv[..., 0]; L.emi = buf.p3 * 1.0
    return L
