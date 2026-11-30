"""2.5D painting engine: layers with albedo + normal + specular + emission, shape primitives, dynamic lighting."""
import numpy as np, cv2

F = np.float32

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], F)  # BGR

_NC = {}
def fbm(h, w, seed=0, base=6, octs=5, gain=0.5):
    key = (h, w, seed, base, octs, gain)
    if key in _NC: return _NC[key]
    r = np.random.default_rng(seed); out = np.zeros((h, w), F); amp = 1.0; tot = 0
    for o in range(octs):
        gh, gw = max(2, int(base * 2 ** o * h / max(h, w))), max(2, int(base * 2 ** o * w / max(h, w)))
        g = r.random((gh + 1, gw + 1)).astype(F)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= gain
    out /= tot; out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    if len(_NC) < 40: _NC[key] = out
    return out

MATS = {  # base colour, spec, tex amplitude, tex kind
    'steel': ('#3a4a66', 0.55, 0.30, 'brush'), 'dark': ('#1c2438', 0.40, 0.25, 'brush'),
    'trim': ('#8a6a34', 0.85, 0.30, 'brush'), 'leather': ('#3b2a1c', 0.12, 0.35, 'mottle'),
    'cloth': ('#4a1414', 0.02, 0.35, 'cloth'), 'chain': ('#3c4656', 0.50, 0.45, 'mail'),
    'fur': ('#2a2420', 0.0, 0.55, 'mottle'), 'horn': ('#1c1a1a', 0.30, 0.2, 'mottle'),
    'visor': ('#050405', 0.0, 0.0, 'mottle'),
}

class Layer:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.alb = np.zeros((h, w, 3), F); s.nrm = np.zeros((h, w, 3), F); s.nrm[..., 2] = 1
        s.spec = np.zeros((h, w), F); s.emi = np.zeros((h, w, 3), F); s.a = np.zeros((h, w), F)

    # ---- generic shape --------------------------------------------------------------------
    def shape(s, mask, col=None, bevel=6, spec=0.0, mat=None, ao=0.35, edge=0.30, emi=None, round_=1.0, seed=1):
        m8 = (mask > 0).astype(np.uint8)
        ys, xs = np.where(m8)
        if len(ys) == 0: return
        pad = int(bevel * 2) + 8
        y0, y1 = max(0, ys.min() - pad), min(s.h, ys.max() + pad + 1)
        x0, x1 = max(0, xs.min() - pad), min(s.w, xs.max() + pad + 1)
        m = m8[y0:y1, x0:x1]; mf = m.astype(F)
        sub_a = s.a[y0:y1, x0:x1]
        # ambient occlusion on what is already drawn, around the new shape
        if ao > 0 and sub_a.max() > 0:
            occ = cv2.GaussianBlur(mf, (0, 0), max(2.0, bevel * 0.7)) * (1 - mf)
            s.alb[y0:y1, x0:x1] *= (1 - ao * occ * (sub_a > 0.5))[..., None]
        d = cv2.distanceTransform(m, cv2.DIST_L2, 3).astype(F)
        R = max(2.0, float(bevel))
        t = np.clip(d / R, 0, 1)
        hgt = R * np.sqrt(1 - (1 - t) ** 2) * round_
        hgt = cv2.GaussianBlur(hgt, (0, 0), 1.2)
        gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
        nz = 1.0 / np.sqrt(1 + gx * gx + gy * gy)
        nx, ny = -gx * nz, gy * nz        # image y down -> world up
        # albedo
        if mat is not None:
            base, sp, amp, kind = MATS[mat]; col = hexc(base) if isinstance(base, str) else base
            if spec == 0: spec = sp
            tex = s.texture(kind, y0, y1, x0, x1, seed)
            c = col[None, None, :] * (1 + amp * (tex - 0.5) * 2)[..., None]
        else:
            c = np.ones((y1 - y0, x1 - x0, 3), F) * np.asarray(col, F)
        # painted edge darkening / rim
        e = 1 - edge * np.clip(1 - d / max(2.0, bevel * 0.45), 0, 1)
        c = c * e[..., None]
        k = mf > 0
        sub = s.alb[y0:y1, x0:x1]
        sub[k] = c[k]
        n_ = s.nrm[y0:y1, x0:x1]; n_[k, 0] = nx[k]; n_[k, 1] = ny[k]; n_[k, 2] = nz[k]
        s.spec[y0:y1, x0:x1][k] = spec
        s.a[y0:y1, x0:x1][k] = 1
        if emi is not None:
            se = s.emi[y0:y1, x0:x1]; se[k] = np.asarray(emi, F)
        else:
            s.emi[y0:y1, x0:x1][k] = 0

    def texture(s, kind, y0, y1, x0, x1, seed):
        h, w = s.h, s.w
        key = ('tex', kind, h, w, seed)
        if key not in _NC:
            if kind == 'brush':
                n = cv2.blur(fbm(h, w, seed, 90, 4), (max(3, w // 60), 1))
                n = (n - n.min()) / (n.max() - n.min() + 1e-6); t = 0.5 * n + 0.5 * fbm(h, w, seed + 3, 10, 4)
            elif kind == 'cloth':
                n = cv2.blur(fbm(h, w, seed, 30, 4), (1, max(3, h // 40))); t = 0.6 * n + 0.4 * fbm(h, w, seed + 5, 14, 3)
            elif kind == 'mail':
                yy, xx = np.mgrid[0:h, 0:w].astype(F); p = max(4.0, w / 120)
                t = 0.5 + 0.5 * np.sin(xx / p * 2.0) * np.sin(yy / p * 2.0); t = 0.6 * t + 0.4 * fbm(h, w, seed, 20, 3)
            else:
                t = fbm(h, w, seed, 28, 5)
            t = (t - t.min()) / (t.max() - t.min() + 1e-6)
            _NC[key] = t.astype(F)
        return _NC[key][y0:y1, x0:x1]

    def down(s, k=2):
        out = Layer(s.w // k, s.h // k)
        sz = (out.w, out.h)
        a = cv2.resize(s.a, sz, interpolation=cv2.INTER_AREA)
        w3 = (s.a[..., None])
        def pm(x): return cv2.resize(x * w3, sz, interpolation=cv2.INTER_AREA) / np.maximum(a[..., None], 1e-4)
        out.alb = pm(s.alb); out.emi = pm(s.emi)
        out.spec = cv2.resize(s.spec * s.a, sz, interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-4)
        n = pm(s.nrm); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-4)
        out.nrm = n; out.a = a
        return out

# ---- mask helpers ---------------------------------------------------------------------------
def m_poly(h, w, pts):
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(np.asarray(pts, np.float32)).astype(np.int32)], 1); return m

def m_ell(h, w, cx, cy, rx, ry, rot=0.0, a0=0, a1=360):
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (max(1, int(round(rx))), max(1, int(round(ry)))), rot, a0, a1, 1, -1); return m

def m_capsule(h, w, p0, p1, r0, r1):
    m = np.zeros((h, w), np.uint8)
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0; L = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / L, dx / L
    pts = [(x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1), (x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0)]
    cv2.fillPoly(m, [np.round(np.asarray(pts, np.float32)).astype(np.int32)], 1)
    cv2.circle(m, (int(round(x0)), int(round(y0))), int(round(r0)), 1, -1)
    cv2.circle(m, (int(round(x1)), int(round(y1))), int(round(r1)), 1, -1)
    return m

def m_rect(h, w, cx, cy, ww, hh, rot=0.0):
    c, s_ = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    pts = [(cx + c * x - s_ * y, cy + s_ * x + c * y) for x, y in ((-ww / 2, -hh / 2), (ww / 2, -hh / 2), (ww / 2, hh / 2), (-ww / 2, hh / 2))]
    return m_poly(h, w, pts)

# ---- lighting -------------------------------------------------------------------------------
def light_layer(L, lights, ambient, rim=None, rim_pow=2.2, ox=0, oy=0):
    """L: Layer (or dict of arrays). lights: list of dict(x,y,z,col(BGR),k,r). returns lit BGR float image (no alpha)."""
    h, w = L.a.shape
    ys, xs = np.mgrid[0:h, 0:w].astype(F)
    xs += ox; ys += oy
    n = L.nrm
    acc = np.ones((h, w, 3), F) * np.asarray(ambient, F)
    spec = np.zeros((h, w), F); specc = np.zeros((h, w, 3), F)
    for lt in lights:
        dx = lt['x'] - xs; dy = -(lt['y'] - ys); dz = np.full_like(xs, lt.get('z', 220.0))
        d = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-3
        ldx, ldy, ldz = dx / d, dy / d, dz / d
        diff = np.clip(n[..., 0] * ldx + n[..., 1] * ldy + n[..., 2] * ldz, 0, 1)
        att = 1.0 / (1.0 + (d / lt['r']) ** 2) * lt['k']
        col = np.asarray(lt['col'], F)
        acc += (diff * att)[..., None] * col
        hx, hy, hz = ldx, ldy, ldz + 1.0
        hn = np.sqrt(hx * hx + hy * hy + hz * hz); hx /= hn; hy /= hn; hz /= hn
        sp = np.clip(n[..., 0] * hx + n[..., 1] * hy + n[..., 2] * hz, 0, 1) ** 24
        specc += (sp * att * L.spec)[..., None] * col * 1.4
    out = L.alb * acc + specc * 255 / 255.0
    if rim is not None:
        rimf = np.clip(1 - n[..., 2], 0, 1) ** rim_pow
        out += rimf[..., None] * np.asarray(rim, F)
    out += L.emi
    return out

def over(dst, src_rgb, a):
    return dst * (1 - a[..., None]) + src_rgb * a[..., None]

def affine_place(L_img, a_img, M, out_w, out_h, extra=()):
    """warp helper: returns warped arrays using 2x3 matrix M (src px -> dst px)."""
    flags = cv2.INTER_LINEAR
    res = [cv2.warpAffine(L_img, M, (out_w, out_h), flags=flags, borderValue=0)]
    res.append(cv2.warpAffine(a_img, M, (out_w, out_h), flags=flags, borderValue=0))
    for e in extra: res.append(cv2.warpAffine(e, M, (out_w, out_h), flags=flags, borderValue=0))
    return res
