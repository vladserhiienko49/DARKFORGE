"""Scene compositor: pinhole-parallax layers, fog sheets, particles, flames, flicker lights, lit characters."""
import numpy as np, cv2
from gfx import F, fbm, hexc, light_layer
import rig as R

W, H = 1080, 1920

class PL:
    """parallax layer. img: BGRA uint8, A px per metre, (x0, y_top) world metres of the top-left corner, Z depth (m)."""
    def __init__(s, img, A, x0, y_top, Z, lm=None, blur=0.0, name='', mode='over', dyn=1.0):
        s.img, s.A, s.x0, s.y_top, s.Z, s.lm, s.blur, s.name, s.mode, s.dyn = img, A, x0, y_top, Z, lm, blur, name, mode, dyn

def fbm_tile(h, w, seed, base=6, octs=5):
    return fbm(h, w, seed, base, octs)

class Fog:
    """horizontal fog sheet scrolling slowly. alpha float image."""
    def __init__(s, Z, y_top, y_bot, col, dens, seed, speed=0.15, wm=60.0, A=40.0, x0=-20.0):
        s.Z, s.col, s.speed, s.A, s.x0, s.y_top, s.y_bot = Z, np.asarray(col, F), speed, A, x0, y_top, y_bot
        w = int(wm * A); h = int((y_top - y_bot) * A)
        n = fbm(h, w, seed, 5, 5) ** 1.4
        n2 = fbm(h, w, seed + 1, 12, 4)
        yy = np.linspace(0, 1, h, dtype=F)[:, None]
        prof = np.clip(np.sin(np.pi * yy), 0, 1) ** 0.8
        s.a = np.clip((n * 0.7 + n2 * 0.5 - 0.25) * 1.6, 0, 1) * prof * dens
        s.w, s.h = w, h
    def get(s, t):
        sh = int(t * s.speed * s.A) % s.w
        return np.roll(s.a, -sh, axis=1)

class Scene:
    def __init__(s, Z0, layers, sky=None, fog=None, ground=None, ambient=(0.5, 0.5, 0.5), rim=(40, 30, 20), grade=None):
        s.Z0, s.layers, s.sky, s.fogs, s.ground = Z0, sorted(layers, key=lambda l: -l.Z), sky, fog or [], ground
        s.ambient, s.rim, s.grade = np.asarray(ambient, F), np.asarray(rim, F), grade
        s.lights = []      # dict(X,Y,Z,col,k,r,seed,on)
        s.flames = []      # dict(X,Y,Z,size,seed,on)
        s.parts = None
    def project(s, cam, X, Y, Z):
        sc = cam['ps'] * s.Z0 / Z
        return W / 2 + (X - cam['x']) * sc + cam.get('shx', 0), H / 2 - (Y - cam['y']) * sc + cam.get('shy', 0), sc

def warp_layer(l, cam, scn, bgra=True):
    sc = cam['ps'] * scn.Z0 / l.Z
    k = sc / l.A
    tx = W / 2 + (l.x0 - cam['x']) * sc + cam.get('shx', 0)
    ty = H / 2 - (l.y_top - cam['y']) * sc + cam.get('shy', 0)
    h, w = l.img.shape[:2]
    if l.name == 'fg_grass': ty = H - h * k + 40
    if tx > W or ty > H or tx + w * k < 0 or ty + h * k < 0: return None, None
    M = np.array([[k, 0, tx], [0, k, ty]], np.float64)
    interp = cv2.INTER_AREA if False else cv2.INTER_LINEAR
    img = l.img
    if k < 0.5:       # pre-shrink to avoid aliasing
        f = max(1, int(1 / k) // 1)
        nw, nh = max(1, int(w * 0.5)), max(1, int(h * 0.5))
        img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA); M = M.copy(); M[:, 0] *= w / nw; M[:, 1] *= h / nh
    out = cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    lm = None
    if l.lm is not None:
        lmi = l.lm
        if lmi.shape[:2] != img.shape[:2]: lmi = cv2.resize(lmi, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
        lm = cv2.warpAffine(lmi, M, (W, H), flags=interp, borderValue=0)
    return out, lm

def draw_layer(frame, l, cam, scn, flick):
    out, lm = warp_layer(l, cam, scn)
    if out is None: return frame
    rgb = out[..., :3].astype(F); a = (out[..., 3].astype(F) / 255.0)
    if l.blur > 0.2:
        kk = int(l.blur * 2) * 2 + 1
        rgb = cv2.GaussianBlur(rgb * a[..., None], (kk, kk), l.blur); a = cv2.GaussianBlur(a, (kk, kk), l.blur)
        rgb = rgb / np.maximum(a[..., None], 1e-3)
    if lm is not None:
        rgb = rgb * (1 + (flick - 1) * (lm.astype(F) / 255.0) * l.dyn)[..., None]
    if l.mode == 'add':
        return frame + rgb * a[..., None]
    return frame * (1 - a[..., None]) + rgb * a[..., None]

def draw_fog(frame, fg, cam, scn, t):
    a = fg.get(t)
    h, w = a.shape
    sc = cam['ps'] * scn.Z0 / fg.Z; k = sc / fg.A
    tx = W / 2 + (fg.x0 - cam['x']) * sc; ty = H / 2 - (fg.y_top - cam['y']) * sc
    M = np.array([[k, 0, tx], [0, k, ty]], np.float64)
    if k < 0.5:
        nw, nh = max(1, int(w * 0.5)), max(1, int(h * 0.5))
        a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_AREA); M[:, 0] *= w / nw; M[:, 1] *= h / nh
    o = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # replicate edges vertically only: fade out outside the sheet
    yy = np.arange(H, dtype=F)
    inside = ((yy >= ty) & (yy <= ty + h * k)).astype(F)[:, None]
    o = o * inside
    return frame * (1 - o[..., None]) + fg.col * o[..., None]

_flame_cache = {}
def flame_patch(size, seed, t):
    """returns BGR additive patch (float) of a flame, size px tall."""
    n = int(size * 1.6) | 1
    p = np.zeros((n, n, 3), F)
    r = np.random.default_rng(seed)
    ph = r.random(4) * 6.28
    fl = 1 + 0.18 * np.sin(t * 11 + ph[0]) + 0.12 * np.sin(t * 23 + ph[1]) + 0.08 * np.sin(t * 37 + ph[2])
    sway = 0.14 * size * np.sin(t * 7.3 + ph[3])
    cx, cy = n // 2, int(n * 0.72)
    for (hh, ww, col, k) in ((1.0, 0.50, (30, 90, 255), 0.9), (0.78, 0.34, (40, 170, 255), 1.0), (0.52, 0.2, (150, 235, 255), 1.1)):
        top = int(cy - size * 0.95 * hh * fl)
        pts = np.array([[cx - size * 0.28 * ww * 2, cy], [cx - size * 0.2 * ww * 2, cy - (cy - top) * 0.5], [cx + sway * (1.0), top],
                        [cx + size * 0.2 * ww * 2, cy - (cy - top) * 0.5], [cx + size * 0.28 * ww * 2, cy]], np.float32)
        tmp = np.zeros((n, n), F)
        cv2.fillPoly(tmp, [pts.astype(np.int32)], 1.0)
        cv2.ellipse(tmp, (cx, cy), (int(size * 0.28 * ww * 2), int(size * 0.14)), 0, 0, 360, 1.0, -1)
        tmp = cv2.GaussianBlur(tmp, (0, 0), max(1.0, size * 0.06))
        p += tmp[..., None] * np.array(col, F) * k
    return p, fl

def add_patch(frame, patch, cx, cy):
    n = patch.shape[0]; x0, y0 = int(cx - n // 2), int(cy - int(n * 0.72))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
    if xb <= xa or yb <= ya: return
    frame[ya:yb, xa:xb] += patch[ya - y0:yb - y0, xa - x0:xb - x0]

def glow(frame, cx, cy, r, col, k):
    if r < 2 or cx < -3 * r or cx > W + 3 * r or cy < -3 * r or cy > H + 3 * r: return
    R_ = int(min(r * 3, 1500)); x0, y0 = int(cx - R_), int(cy - R_)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + 2 * R_), min(H, y0 + 2 * R_)
    if xb <= xa or yb <= ya: return
    yy, xx = np.mgrid[ya:yb, xa:xb].astype(F)
    g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))
    frame[ya:yb, xa:xb] += g[..., None] * np.asarray(col, F) * k

class Particles:
    def __init__(s, n, box, seed, kind='dust', col=(190, 215, 240), speed=(0.05, 0.03), Zr=(1.5, 14)):
        r = np.random.default_rng(seed); s.n = n; s.kind = kind; s.col = np.asarray(col, F)
        x0, x1, y0, y1 = box
        s.X0 = r.uniform(x0, x1, n); s.Y0 = r.uniform(y0, y1, n); s.Z = r.uniform(Zr[0], Zr[1], n)
        s.ph = r.random(n) * 6.28; s.sp = r.uniform(0.5, 1.5, n); s.vx, s.vy = speed; s.box = box
    def draw(s, frame, cam, scn, t, k=1.0):
        x0, x1, y0, y1 = s.box
        X = x0 + (s.X0 - x0 + s.vx * t * s.sp * 6 + 0.25 * np.sin(t * 0.7 * s.sp + s.ph)) % (x1 - x0)
        Y = y0 + (s.Y0 - y0 + s.vy * t * s.sp * 6 + 0.1 * np.sin(t * 0.9 * s.sp + s.ph * 2)) % (y1 - y0)
        sc = cam['ps'] * scn.Z0 / s.Z
        sx = W / 2 + (X - cam['x']) * sc; sy = H / 2 - (Y - cam['y']) * sc
        acc = np.zeros((H, W), F)
        for i in range(s.n):
            if sx[i] < -20 or sx[i] > W + 20 or sy[i] < -20 or sy[i] > H + 20: continue
            r = max(0.8, (0.012 if s.kind == 'dust' else 0.02) * sc[i])
            tw = 0.55 + 0.45 * np.sin(t * 2.2 * s.sp[i] + s.ph[i])
            dof = 1.0 if abs(s.Z[i] - scn.Z0) < 3 else 0.6
            cv2.circle(acc, (int(sx[i]), int(sy[i])), int(max(1, round(r))), float(tw * dof), -1, cv2.LINE_AA)
        acc = cv2.GaussianBlur(acc, (0, 0), 1.3)
        return frame + acc[..., None] * s.col * k

def grade(frame, t, tint=(1.0, 1.0, 1.0), vig=0.55, grain=3.2, contrast=1.06, seed=0, lift=0.0, aberr=1):
    f = frame
    f = (f - 128) * contrast + 128 + lift
    f = f * np.asarray(tint, F)
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    v = 1 - vig * np.clip(((xx / W - .5) ** 2 * 1.9 + (yy / H - .5) ** 2 * 1.2) * 2.0, 0, 1) ** 1.1
    f = f * v[..., None]
    if aberr:
        f[..., 2] = np.roll(f[..., 2], aberr, axis=1); f[..., 0] = np.roll(f[..., 0], -aberr, axis=1)
    g = np.random.default_rng(int(t * 30) + seed).normal(0, grain, (H // 2, W // 2)).astype(F)
    f += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(f, 0, 255)

class _C: pass

def render_char(rigobj, pose, root_xy, cam, scn, base_xy, flip=False, hide=(), lights=None, ambient=None, rim=None, shadow=True):
    """draw char at world x on ground; returns (lit crop, alpha crop, (x0,y0), (ox,oy)) or None."""
    ps = cam['ps']
    ox, oy, _ = scn.project(cam, base_xy[0], base_xy[1], scn.Z0)
    buf = R.Buf(W, H)
    rigobj.render(pose, root_xy, ps, (ox, oy), buf, flip=flip, hide=hide)
    L = R.finish(buf)
    ys, xs = np.where(L.a > 0.01)
    if len(ys) == 0: return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    C = _C(); C.a = L.a[y0:y1, x0:x1]; C.alb = L.alb[y0:y1, x0:x1]; C.nrm = L.nrm[y0:y1, x0:x1]; C.spec = L.spec[y0:y1, x0:x1]; C.emi = L.emi[y0:y1, x0:x1]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ls = sorted(lights, key=lambda l: (l['x'] - cx) ** 2 + (l['y'] - cy) ** 2 + (l['r'] * 0.3) ** 2)[:4]
    lit = light_layer(C, ls, ambient if ambient is not None else scn.ambient, rim=rim if rim is not None else scn.rim, ox=x0, oy=y0)
    return lit, C.a, (x0, y0), (ox, oy)

def scene_lights(scn, cam, t, flick_fn):
    out = []
    for l in scn.lights:
        if not l.get('on', True): continue
        sx, sy, sc = scn.project(cam, l['X'], l['Y'], l['Z'])
        f = flick_fn(l.get('seed', 0), t) if l.get('flicker', True) else 1.0
        out.append(dict(x=sx, y=sy, z=l.get('z', 0.7) * cam['ps'] * 1.0 + 80, col=np.asarray(l['col'], F) / 255.0 * 1.4, k=l['k'] * f, r=l['r'] * cam['ps'] * scn.Z0 / l['Z']))
    return out

def flick(seed, t):
    r = np.random.default_rng(seed); ph = r.random(3) * 6.28
    return 1 + 0.16 * np.sin(t * 9 + ph[0]) + 0.10 * np.sin(t * 17 + ph[1]) + 0.07 * np.sin(t * 29 + ph[2])
