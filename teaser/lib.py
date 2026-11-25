"""DARKFORGE teaser — rendering helpers, knight, world assets."""
import math
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ASSETS = os.environ.get("DF_ASSETS", os.path.join(os.path.dirname(__file__), "assets"))
F32 = np.float32

# ---------------------------------------------------------------- math
def clamp(x, a=0.0, b=1.0):
    return np.clip(x, a, b)

def seg(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))

def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

def eout(x, p=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** p

def ein(x, p=3):
    return np.clip(x, 0, 1) ** p

def lerp(a, b, k):
    return a + (b - a) * k

def col(*c):
    return np.array(c, F32)

# ---------------------------------------------------------------- noise
def fbm(h, w, seed, octaves=6, base=3, pers=0.55):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), F32)
    amp, tot = 1.0, 0.0
    m = max(h, w)
    for o in range(octaves):
        n = base * 2 ** o
        gh, gw = max(2, int(n * h / m) + 2), max(2, int(n * w / m) + 2)
        g = rng.random((gh, gw)).astype(F32)
        layer = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
        cell = w / gw
        out += amp * cv2.GaussianBlur(layer, (0, 0), max(0.6, cell * 0.45))
        tot += amp
        amp *= pers
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-6)

def fbm1d(n, seed, octaves=7, base=4, pers=0.55):
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, n)
    out = np.zeros(n)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        k = base * 2 ** o
        g = rng.random(k + 2)
        out += amp * np.interp(x * k, np.arange(k + 2), g)
        tot += amp
        amp *= pers
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-9)

def hnoise(t, seed, freq=1.0):
    """smooth 1D noise in [-1,1] for shakes."""
    r = np.random.default_rng(seed).random(8) * 6.283
    f = np.array([1.0, 2.13, 3.71, 5.3]) * freq
    return float(sum(math.sin(t * f[i] * 6.283 + r[i]) / (i + 1) for i in range(4)) / 2.08)

# ---------------------------------------------------------------- image ops
def blur(img, s):
    if s <= 0.3:
        return img
    if s > 10:
        f = max(2, int(s / 5))
        h, w = img.shape[:2]
        sm = cv2.resize(img, (max(1, w // f), max(1, h // f)), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), s / f)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(img, (0, 0), s)

def over(dst, rgb, a, x=0, y=0):
    """alpha composite rgb (h,w,3) with alpha a (h,w) onto dst at x,y (in place, clipped)."""
    h, w = a.shape
    H_, W_ = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0:
        return dst
    sa = a[y0 - y:y1 - y, x0 - x:x1 - x][..., None]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - sa) + rgb[y0 - y:y1 - y, x0 - x:x1 - x] * sa
    return dst

def add(dst, rgb, x=0, y=0, k=1.0):
    h, w = rgb.shape[:2]
    H_, W_ = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0:
        return dst
    dst[y0:y1, x0:x1] += rgb[y0 - y:y1 - y, x0 - x:x1 - x] * k
    return dst

def warp(img, z, cx, cy, ox=W / 2, oy=H / 2, rot=0.0, size=(W, H), border=0):
    """scale img by z about source point (cx,cy) and place it at output point (ox,oy)."""
    c, s = math.cos(rot) * z, math.sin(rot) * z
    M = np.array([[c, -s, ox - c * cx + s * cy], [s, c, oy - s * cx - c * cy]], F32)
    return cv2.warpAffine(img, M, size, flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT if border == 0 else cv2.BORDER_REPLICATE)

def raster(shapes, w, h, ss=3):
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    for s in shapes:
        k = s[0]
        fill = s[3] if len(s) > 3 else 255
        if k == "poly":
            d.polygon([(x * ss, y * ss) for x, y in s[1]], fill=fill)
        elif k == "ell":
            x0, y0, x1, y1 = s[1]
            d.ellipse([x0 * ss, y0 * ss, x1 * ss, y1 * ss], fill=fill)
        elif k == "line":
            d.line([(x * ss, y * ss) for x, y in s[1]], fill=fill, width=max(1, int(s[2] * ss)), joint="curve")
        elif k == "rect":
            x0, y0, x1, y1 = s[1]
            d.rectangle([x0 * ss, y0 * ss, x1 * ss, y1 * ss], fill=fill)
    return np.asarray(im.reduce(ss), F32) / 255.0

# ---------------------------------------------------------------- shading
def shade(parts, w, h, lights, amb=0.04, env=(0.30, 0.22, 0.50), envk=0.35):
    """parts: dicts with m(mask) col metal bulge z extra emis. Returns lit rgb, alpha, emissive."""
    hgt = np.zeros((h, w), F32)
    alb = np.zeros((h, w, 3), F32)
    met = np.zeros((h, w), F32)
    emi = np.zeros((h, w, 3), F32)
    a = np.zeros((h, w), F32)
    for p in parts:
        m = p["m"]
        m3 = m[..., None]
        if p.get("emis") is not None:
            emi = emi * (1 - m3) + m3 * np.asarray(p["emis"], F32)
            alb = alb * (1 - m3) + m3 * 0.01
            hgt = hgt * (1 - m) + m * p.get("z", 0)
            met = met * (1 - m)
            a = np.maximum(a, m)
            continue
        mb = (m > 0.5).astype(np.uint8)
        b = p.get("bulge", 20)
        d = cv2.distanceTransform(mb, cv2.DIST_L2, 5)
        dome = np.sqrt(np.clip(d / b, 0, 1)) * b * 0.6 + p.get("z", 0)
        if p.get("extra") is not None:
            dome = dome + p["extra"]
        hgt = hgt * (1 - m) + dome * m
        alb = alb * (1 - m3) + np.asarray(p["col"], F32) * m3
        met = met * (1 - m) + p.get("metal", 0.85) * m
        emi = emi * (1 - m3)
        a = np.maximum(a, m)
    hgt = cv2.GaussianBlur(hgt, (0, 0), 1.0)
    gy, gx = np.gradient(hgt)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    out = alb * amb
    m3 = met[..., None]
    for L, lc, pw in lights:
        L = np.asarray(L, F32)
        L /= np.linalg.norm(L)
        Hv = L + np.array([0, 0, 1], F32)
        Hv /= np.linalg.norm(Hv)
        ndl = np.clip(n @ L, 0, 1)[..., None]
        sp = (np.clip(n @ Hv, 0, 1) ** pw)[..., None]
        lc = np.asarray(lc, F32)
        out += alb * (1 - 0.75 * m3) * ndl * lc + sp * m3 * lc * 1.2 + ndl * m3 * alb * lc * 0.6
    e = np.clip(0.5 - 0.6 * n[..., 1:2], 0, 1) ** 2
    out += m3 * e * np.asarray(env, F32) * envk * (0.4 + alb * 3)
    return out.astype(F32), a, emi

# ---------------------------------------------------------------- knight
STEEL = (0.09, 0.09, 0.11)
STEEL2 = (0.12, 0.115, 0.14)
CLOTH = (0.10, 0.035, 0.13)
LEATHER = (0.05, 0.035, 0.03)
KW, KH = 1000, 1800

def _mir(pts):
    return [(1000 - x, y) for x, y in pts]

def knight_shapes(turn=0.0):
    """returns list of (shape, col, metal, bulge, z, emis_flag). Coordinates in 1000x1800 sprite space."""
    P = []
    def part(shape, c=STEEL, metal=0.9, bulge=22, z=0.0, emis=None, kind=None):
        P.append(dict(shape=shape, col=c, metal=metal, bulge=bulge, z=z, emis=emis, kind=kind))

    cape = [(300, 430), (700, 430), (790, 900), (860, 1500), (880, 1740), (820, 1700), (760, 1765), (690, 1712),
            (610, 1772), (540, 1722), (460, 1778), (390, 1716), (310, 1766), (240, 1706), (170, 1752), (120, 1740),
            (140, 1500), (210, 900)]
    part(("poly", cape), CLOTH, 0.0, 60, 0, kind="cape")
    # legs
    lg = [(405, 1180), (487, 1180), (482, 1600), (472, 1680), (415, 1680), (398, 1600)]
    for pts in (lg, _mir(lg)):
        part(("poly", pts), STEEL, 0.9, 26, 4)
    for e in ((400, 1290, 488, 1372), (512, 1290, 600, 1372)):
        part(("ell", e), STEEL2, 0.95, 18, 10)
    sab = [(392, 1668), (482, 1668), (500, 1722), (372, 1728)]
    for pts in (sab, _mir(sab)):
        part(("poly", pts), STEEL, 0.9, 14, 8)
    # tassets
    part(("poly", [(350, 1085), (650, 1085), (668, 1185), (332, 1185)]), STEEL, 0.9, 20, 8)
    part(("poly", [(368, 1000), (632, 1000), (652, 1092), (348, 1092)]), STEEL2, 0.9, 20, 12)
    # torso
    part(("poly", [(394, 935), (606, 935), (616, 1006), (384, 1006)]), STEEL, 0.9, 16, 12)
    part(("poly", [(388, 875), (612, 875), (606, 942), (394, 942)]), STEEL2, 0.9, 16, 14)
    part(("poly", [(382, 815), (618, 815), (612, 882), (388, 882)]), STEEL, 0.9, 16, 16)
    part(("poly", [(335, 455), (665, 455), (650, 700), (620, 822), (380, 822), (350, 700)]), STEEL2, 0.95, 70, 16)
    part(("poly", [(495, 470), (505, 470), (503, 812), (497, 812)]), STEEL2, 1.0, 5, 40)
    # sword
    part(("poly", [(472, 965), (528, 965), (524, 1650), (500, 1728), (476, 1650)]), (0.16, 0.16, 0.19), 1.0, 14, 30, kind="blade")
    part(("poly", [(497, 990), (503, 990), (502, 1560), (498, 1560)]), None, 0, 1, 31, emis=(0.35, 0.12, 0.9), kind="rune")
    part(("poly", [(370, 935), (630, 935), (645, 952), (622, 966), (378, 966), (355, 952)]), STEEL2, 1.0, 10, 34)
    part(("poly", [(487, 860), (513, 860), (513, 936), (487, 936)]), LEATHER, 0.1, 8, 32)
    part(("ell", (474, 818, 526, 870)), STEEL2, 1.0, 14, 34)
    # arms
    ua = [(270, 520), (345, 520), (337, 742), (276, 752)]
    fa = [(280, 772), (332, 766), (474, 878), (452, 926)]
    for pts in (ua, _mir(ua)):
        part(("poly", pts), STEEL, 0.9, 22, 20)
    for e in ((256, 722, 342, 800), (658, 722, 744, 800)):
        part(("ell", e), STEEL2, 0.95, 16, 26)
    for pts in (fa, _mir(fa)):
        part(("poly", pts), STEEL, 0.9, 20, 28)
    for e in ((432, 872, 506, 940), (494, 872, 568, 940)):
        part(("ell", e), STEEL2, 0.9, 16, 40)
    # pauldrons
    for (x0, y0, x1, y1), zz in (((240, 552, 366, 642), 30), ((226, 492, 376, 602), 34), ((212, 420, 396, 562), 38)):
        for e in ((x0, y0, x1, y1), (1000 - x1, y0, 1000 - x0, y1)):
            part(("ell", e), STEEL2 if zz == 38 else STEEL, 0.95, 16, zz)
    hp = [(330, 446), (382, 372), (402, 446)]
    for pts in (hp, _mir(hp)):
        part(("poly", pts), STEEL2, 1.0, 10, 44)
    # gorget
    part(("poly", [(418, 398), (582, 398), (602, 470), (398, 470)]), STEEL, 0.9, 20, 40)
    # helmet (turnable)
    cx = 500.0
    def T(pts, feat):
        sq = 1 - 0.16 * abs(turn)
        out = []
        for x, y in pts:
            if feat:
                xx = cx + (x - cx) * sq * (1 - 0.22 * abs(turn)) + turn * 62
            else:
                xx = cx + (x - cx) * sq + turn * 16
            out.append((xx, y))
        return out
    hr = [(500, 128), (548, 172), (586, 232), (604, 300), (606, 370), (594, 428), (566, 452)]
    helm = hr + [(1000 - x, y) for x, y in reversed(hr)][:-0]
    helm = hr + [(1000 - x, y) for x, y in reversed(hr[1:])]
    part(("poly", T(helm, 0)), STEEL, 0.95, 70, 46, kind="helm")
    part(("poly", T([(496, 132), (504, 132), (505, 282), (495, 282)], 1)), STEEL2, 1.0, 5, 80)
    visor = [(418, 284), (582, 284), (594, 352), (566, 432), (500, 458), (434, 432), (406, 352)]
    part(("poly", T(visor, 1)), STEEL2, 1.0, 46, 60, kind="visor")
    part(("poly", T([(426, 287), (574, 287), (570, 297), (430, 297)], 1)), None, 0, 1, 90, emis=(0.55, 0.22, 1.0), kind="slit")
    for i in range(4):
        x = 522 + i * 12
        part(("poly", T([(x, 352), (x + 5, 352), (x + 5, 400), (x, 400)], 1)), (0.01, 0.01, 0.01), 0.0, 2, 70)
    return P

KNIGHT_LIGHTS = [((-0.6, -0.8, 0.5), (0.42, 0.46, 0.62), 60),
                 ((0.95, -0.15, -0.35), (1.15, 0.48, 0.16), 30),
                 ((-0.95, -0.2, -0.3), (0.55, 0.28, 1.05), 30)]

def render_knight(scale=1.0, turn=0.0, crop=(0, 0, KW, KH), lights=KNIGHT_LIGHTS):
    x0, y0, x1, y1 = crop
    w, h = int((x1 - x0) * scale), int((y1 - y0) * scale)
    parts = []
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    for p in knight_shapes(turn):
        s = p["shape"]
        if s[0] == "poly":
            sh = ("poly", [((x - x0) * scale, (y - y0) * scale) for x, y in s[1]])
        else:
            a, b, c, d = s[1]
            sh = ("ell", ((a - x0) * scale, (b - y0) * scale, (c - x0) * scale, (d - y0) * scale))
        m = raster([sh], w, h)
        if m.max() < 0.01:
            continue
        extra = None
        if p["kind"] == "cape":
            extra = (np.sin(xx / (17 * scale) + np.sin(yy / (140 * scale)) * 2.0) * 7 * scale).astype(F32)
        parts.append(dict(m=m, col=p["col"], metal=p["metal"], bulge=p["bulge"] * scale,
                          z=p["z"] * scale, emis=p["emis"], extra=extra))
    return shade(parts, w, h, lights)

# ---------------------------------------------------------------- text
_font_cache = {}
def font(path, size):
    k = (path, size)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(os.path.join(ASSETS, path), size)
    return _font_cache[k]

def text_mask(txt, fpath, size, spacing=0, w=W, h=None, cy=None):
    """returns (mask HxW float) with centered text at cy."""
    h = h or H
    f = font(fpath, size)
    ss = 2
    fs = font(fpath, size * ss)
    widths = [fs.getlength(ch) for ch in txt]
    total = sum(widths) + spacing * ss * (len(txt) - 1)
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    asc, desc = fs.getmetrics()
    x = (w * ss - total) / 2
    y = (cy if cy is not None else h / 2) * ss - (asc + desc) / 2 + desc * 0.35
    for ch, cw in zip(txt, widths):
        d.text((x, y), ch, font=fs, fill=255)
        x += cw + spacing * ss
    return np.asarray(im.reduce(ss), F32) / 255.0

# ---------------------------------------------------------------- particles
def particles(n, seed, t, w, h, vx=(-10, 10), vy=(-80, -20), size=1.0, flick=3.0, wrap=True, sway=20):
    rng = np.random.default_rng(seed)
    p0 = rng.random((n, 2)) * [w, h]
    v = np.stack([rng.uniform(*vx, n), rng.uniform(*vy, n)], 1)
    ph = rng.random(n) * 6.283
    br = rng.uniform(0.3, 1.0, n) ** 2
    pos = p0 + v * t
    pos[:, 0] += np.sin(t * 1.3 + ph) * sway
    if wrap:
        pos[:, 0] %= w
        pos[:, 1] %= h
    inten = br * (0.55 + 0.45 * np.sin(t * flick + ph * 3))
    layer = np.zeros((h, w), F32)
    xi, yi = pos[:, 0].astype(int), pos[:, 1].astype(int)
    ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
    np.add.at(layer, (yi[ok], xi[ok]), inten[ok] * 6)
    return blur(layer, 1.1 * size) + blur(layer, 4 * size) * 0.5

# ---------------------------------------------------------------- lightning
def bolt_pts(p0, p1, seed, depth=7, disp=0.22):
    rng = np.random.default_rng(seed)
    pts = [np.array(p0, float), np.array(p1, float)]
    branches = []
    for d in range(depth):
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            m = (a + b) / 2
            dv = b - a
            nrm = np.array([-dv[1], dv[0]])
            m = m + nrm * rng.normal(0, disp) * (0.6 ** d) * 1.4
            new += [m, b]
            if d in (2, 3) and rng.random() < 0.25:
                ang = math.atan2(dv[1], dv[0]) + rng.uniform(-0.8, 0.8)
                ln = np.linalg.norm(dv) * rng.uniform(1.0, 2.0)
                branches.append((m, m + np.array([math.cos(ang), math.sin(ang)]) * ln, rng.integers(1 << 30)))
        pts = new
    return pts, branches

def draw_bolt(w, h, p0, p1, seed, width=4):
    pts, br = bolt_pts(p0, p1, seed)
    shapes = [("line", [tuple(p) for p in pts], width)]
    for a, b, s in br:
        bp, _ = bolt_pts(a, b, s, depth=5)
        shapes.append(("line", [tuple(p) for p in bp], max(1, width * 0.45)))
    m = raster(shapes, w, h, ss=2)
    return m, pts

# ---------------------------------------------------------------- dragon
def dragon_shapes(cx, cy, span, flap, heading=1.0, tilt=0.0):
    """silhouette of a dragon seen from below/side. flap in [-1,1]."""
    s = span / 2.0
    hd = heading
    def R(x, y):
        c, sn = math.cos(tilt), math.sin(tilt)
        return (cx + (x * c - y * sn) * hd, cy + (x * sn + y * c))
    body = [R(-0.55 * s, 0.02 * s), R(-0.2 * s, -0.07 * s), R(0.2 * s, -0.08 * s), R(0.42 * s, -0.1 * s),
            R(0.62 * s, -0.16 * s), R(0.72 * s, -0.13 * s), R(0.66 * s, -0.07 * s), R(0.45 * s, -0.02 * s),
            R(0.2 * s, 0.06 * s), R(-0.2 * s, 0.07 * s), R(-0.55 * s, 0.05 * s), R(-0.95 * s, 0.12 * s),
            R(-1.05 * s, 0.1 * s), R(-0.98 * s, 0.08 * s)]
    wy = -flap * 0.9 * s
    shapes = [("poly", body)]
    for side in (-1, 1):
        k = 1.0 if side == 1 else 0.82
        wing = [R(0.15 * s, -0.04 * s), R(0.05 * s, (wy - 0.25 * s) * k * 0.5),
                R(-0.05 * s, wy * k), R(-0.18 * s, wy * k * 0.82 + 0.06 * s), R(-0.25 * s, wy * k * 0.55 + 0.08 * s),
                R(-0.32 * s, wy * k * 0.62 + 0.12 * s), R(-0.38 * s, wy * k * 0.32 + 0.1 * s),
                R(-0.45 * s, wy * k * 0.3 + 0.12 * s), R(-0.22 * s, 0.04 * s)]
        if side == -1:
            wing = [(x, cy + (y - cy) * 0.6 + 0.05 * s) for x, y in wing]
        shapes.append(("poly", wing))
    horn = [R(0.68 * s, -0.15 * s), R(0.6 * s, -0.24 * s), R(0.64 * s, -0.14 * s)]
    shapes.append(("poly", horn))
    return shapes

# ---------------------------------------------------------------- eye
def render_eye(w, h, openness=1.0, pupil=1.0, seed=7, look=(0.0, 0.0), t=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    u = (xx - w / 2) / (w / 2)
    v = (yy - h / 2) / (w / 2)
    lid = openness * 0.42 * np.clip(1 - u ** 2, 0, 1) ** 0.85
    inside = np.clip((lid - np.abs(v)) * w * 0.15, 0, 1)
    iu, iv = u - look[0], v - look[1]
    r = np.sqrt(iu ** 2 + iv ** 2)
    ang = np.arctan2(iv, iu)
    rng = np.random.default_rng(seed)
    fib = np.zeros_like(r)
    for i in range(6):
        k = rng.integers(20, 90)
        fib += np.sin(ang * k + rng.random() * 6 + r * rng.uniform(5, 20)) / (i + 1)
    fib = fib * 0.5 + 0.5
    ir = 0.40
    iris = np.clip((ir - r) * w * 0.12, 0, 1)
    rr = r / ir
    c_in = col(1.4, 0.62, 0.12)
    c_mid = col(0.95, 0.22, 0.05)
    c_out = col(0.42, 0.08, 0.75)
    k1 = smooth(rr / 0.55)[..., None]
    k2 = smooth((rr - 0.55) / 0.45)[..., None]
    ic = c_in * (1 - k1) + c_mid * k1
    ic = ic * (1 - k2) + c_out * k2
    ic = ic * (0.55 + 0.75 * fib[..., None]) * (1 - 0.6 * smooth((rr - 0.85) / 0.15))[..., None]
    pw = 0.035 + 0.06 * pupil
    pm = np.clip((1 - (iu / pw) ** 2 - (iv / 0.33) ** 2) * 6, 0, 1)
    ic = ic * (1 - pm[..., None])
    vein = fbm(h, w, seed + 3, 6, 6)
    scl = col(0.10, 0.02, 0.03) * (0.6 + 0.8 * vein[..., None]) + col(0.25, 0.03, 0.02) * (np.abs(vein - 0.5) < 0.02)[..., None]
    scl = scl * (1 - 0.7 * smooth(np.abs(u)))[..., None]
    rgb = scl * (1 - iris[..., None]) + ic * iris[..., None]
    shadow = smooth(np.abs(v) / (lid + 1e-3))
    rgb = rgb * (1 - 0.65 * shadow[..., None] ** 2)
    hl = np.exp(-(((u + 0.12) / 0.05) ** 2 + ((v + 0.12) / 0.035) ** 2))
    rgb += hl[..., None] * col(0.9, 0.8, 1.0) * 0.8 * iris[..., None]
    return rgb.astype(F32), inside.astype(F32)

# ---------------------------------------------------------------- world assets
VW, VH = 1240, 2204   # vista canvas

def sky_layer(w, h, seed=1, horizon=1150):
    y = np.linspace(0, 1, h)[:, None, None]
    hy = horizon / h
    top = col(0.008, 0.004, 0.018)
    mid = col(0.07, 0.025, 0.12)
    hor = col(0.30, 0.10, 0.20)
    k = smooth(y / hy)
    g = top * (1 - k) + mid * k
    g = g + (hor - mid) * (smooth((y - hy * 0.7) / (hy * 0.3)) * (y < hy * 1.2))
    g = np.broadcast_to(g, (h, w, 3)).copy()
    c1 = fbm(h, w, seed, 7, 2)
    c2 = fbm(h, w, seed + 1, 7, 4)
    cl = smooth((c1 * 0.6 + c2 * 0.4 - 0.45) / 0.35)
    g = g * (1 - 0.5 * cl[..., None]) + cl[..., None] * col(0.10, 0.05, 0.16) * (0.4 + 1.2 * y)
    edge = np.clip(np.gradient(cl, axis=0) * -40, 0, 1)
    g += edge[..., None] * col(0.20, 0.10, 0.35) * 0.6
    return g.astype(F32), cl.astype(F32)

def ridge_mask(w, h, base, amp, seed, rough=0.55, octs=8, sharp=1.0):
    r = fbm1d(w, seed, octs, 3, rough)
    r = np.abs(r - 0.5) * 2 if sharp > 1 else r
    ys = base - r * amp
    yy = np.arange(h)[:, None]
    return np.clip(yy - ys[None, :] + 0.5, 0, 1).astype(F32), ys

def mountain_layer(seed=11):
    w, h = VW, VH
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    n = fbm1d(w, seed, 8, 6, 0.6)
    px = 930
    prof = 600 + np.abs(np.arange(w) - px) ** 1.15 * 1.05 + (n - 0.5) * 140
    prof = np.minimum(prof, 1300)
    m = np.clip(yy - prof[None, :], 0, 1)
    m *= (xx > 560)
    rock = fbm(h, w, seed + 2, 7, 6)
    ex = (rock * 60 + fbm(h, w, seed + 5, 5, 20) * 14).astype(F32)
    lit, a, _ = shade([dict(m=m.astype(F32), col=(0.08, 0.065, 0.11), metal=0.05, bulge=140, z=0, extra=ex)], w, h,
                      [((-0.7, -0.6, 0.4), (0.45, 0.32, 0.85), 4), ((0.9, -0.1, 0.2), (0.9, 0.35, 0.12), 6)], amb=0.25)
    fog = smooth((yy - 900) / 500)[..., None]
    lit = lit * (1 - 0.6 * fog) + col(0.16, 0.07, 0.17) * 0.6 * fog
    return lit, a

def far_ridges():
    w, h = VW, VH
    out = np.zeros((h, w, 3), F32)
    a = np.zeros((h, w), F32)
    specs = [(1060, 260, 21, col(0.17, 0.08, 0.20)), (1150, 220, 22, col(0.11, 0.05, 0.14)),
             (1240, 160, 23, col(0.07, 0.035, 0.09))]
    for base, amp, s, c in specs:
        m, ys = ridge_mask(w, h, base, amp, s, 0.6)
        rim = np.clip(m - np.roll(m, 4, axis=0), 0, 1)
        layer = np.broadcast_to(c, (h, w, 3)) + rim[..., None] * col(0.35, 0.15, 0.45) * 0.5
        out = out * (1 - m[..., None]) + layer * m[..., None]
        a = np.maximum(a, m)
    return out, a

def castle_shapes(ox, oy, sc=1.0):
    S = []
    def r(x0, y0, x1, y1):
        S.append(("poly", [(ox + x0 * sc, oy + y0 * sc), (ox + x1 * sc, oy + y0 * sc), (ox + x1 * sc, oy + y1 * sc), (ox + x0 * sc, oy + y1 * sc)]))
    def tri(x0, x1, yb, yt):
        S.append(("poly", [(ox + x0 * sc, oy + yb * sc), (ox + x1 * sc, oy + yb * sc), (ox + (x0 + x1) / 2 * sc, oy + yt * sc)]))
    # cliff
    S.append(("poly", [(ox + p[0] * sc, oy + p[1] * sc) for p in
                       [(-40, 560), (40, 545), (120, 552), (220, 540), (330, 548), (430, 538), (520, 552), (600, 560),
                        (650, 640), (610, 700), (640, 780), (560, 860), (470, 900), (330, 930), (200, 910), (90, 860),
                        (10, 790), (-30, 700), (-70, 640)]]))
    r(40, 470, 560, 560)          # curtain wall
    for x in range(40, 560, 26):
        r(x, 456, x + 14, 472)
    r(70, 300, 140, 560); tri(58, 152, 302, 150)          # left tower
    r(430, 280, 500, 560); tri(418, 512, 282, 120)        # right tower
    r(180, 190, 390, 560)                                 # keep
    tri(170, 400, 192, 40)
    r(272, 0, 288, 60); tri(262, 298, 10, -150)           # central spire
    tri(190, 230, 200, 60); tri(340, 380, 200, 70)
    r(145, 360, 180, 560); r(390, 360, 430, 560)
    tri(140, 185, 362, 260); tri(386, 434, 362, 250)
    r(520, 380, 580, 560); tri(512, 588, 382, 270)
    return S

def castle_windows(ox, oy, sc=1.0, seed=3):
    rng = np.random.default_rng(seed)
    S = []
    spots = [(85, 330, 120, 520), (445, 310, 480, 520), (200, 230, 360, 520), (530, 400, 565, 520)]
    for x0, y0, x1, y1 in spots:
        for _ in range(7):
            x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
            S.append(("poly", [(ox + x * sc, oy + y * sc), (ox + (x + 6) * sc, oy + y * sc), (ox + (x + 6) * sc, oy + (y + 16) * sc), (ox + x * sc, oy + (y + 16) * sc)]))
    S.append(("ell", (ox + 266 * sc, oy + 205 * sc, ox + 294 * sc, oy + 233 * sc)))
    return S

def castle_layer(sc=1.0):
    w, h = int(760 * sc), int(1150 * sc)
    ox, oy = 90 * sc, 190 * sc
    m = raster(castle_shapes(ox, oy, sc), w, h)
    win = raster(castle_windows(ox, oy, sc), w, h)
    rock = fbm(h, w, 33, 6, 8)
    ex = (rock * 22 * sc).astype(F32)
    lit, a, _ = shade([dict(m=m, col=(0.055, 0.045, 0.075), metal=0.15, bulge=8 * sc, z=0, extra=ex * m)], w, h,
                      [((-0.8, -0.5, 0.2), (0.5, 0.3, 0.95), 10), ((0.9, -0.2, 0.1), (1.0, 0.4, 0.12), 8)], amb=0.35)
    emis = win[..., None] * col(1.6, 0.62, 0.18)
    lit = lit * (1 - win[..., None]) + emis
    return lit, a, emis, (ox, oy)

def pine_row(w, h, base, size, seed, count):
    rng = np.random.default_rng(seed)
    S = []
    for i in range(count):
        x = rng.uniform(-20, w + 20)
        s = size * rng.uniform(0.7, 1.3)
        yb = base + rng.uniform(-0.15, 0.15) * size
        for k in range(4):
            yt = yb - s * (0.9 + k * 0.55)
            hw = s * (0.42 - k * 0.08)
            S.append(("poly", [(x - hw, yb - k * s * 0.5), (x + hw, yb - k * s * 0.5), (x, yt)]))
        S.append(("rect", (x - s * 0.04, yb - 4, x + s * 0.04, yb + s * 0.4)))
    S.append(("rect", (0, base + size * 0.2, w, h)))
    return raster(S, w, h, ss=2)

def forest_layer():
    w, h = VW, VH
    out = np.zeros((h, w, 3), F32)
    a = np.zeros((h, w), F32)
    for i, (base, size, cnt) in enumerate([(1200, 42, 110), (1270, 58, 90), (1350, 80, 70)]):
        m = pine_row(w, h, base, size, 50 + i, cnt)
        c = [col(0.10, 0.05, 0.13), col(0.06, 0.03, 0.08), col(0.035, 0.02, 0.05)][i]
        rim = np.clip(m - np.roll(m, 3, axis=1), 0, 1)
        lay = np.broadcast_to(c, (h, w, 3)) + rim[..., None] * col(0.6, 0.25, 0.1) * 0.08
        out = out * (1 - m[..., None]) + lay * m[..., None]
        a = np.maximum(a, m)
    return out, a

def army_layer(seed=9, w=VW, h=VH, y0=1470, y1=2250, rows=11, s0=16, s1=70, banners=True):
    rng = np.random.default_rng(seed)
    S, V, B = [], [], []
    for r_ in range(rows):
        k = r_ / (rows - 1)
        y = y0 + (y1 - y0) * k ** 1.25
        s = s0 + (s1 - s0) * k ** 1.4
        n = int(w / (s * 0.9)) + 2
        for i in range(n):
            x = (i + rng.uniform(-0.25, 0.25) + (r_ % 2) * 0.5) * s * 0.9 - s
            yy = y + rng.uniform(-0.08, 0.08) * s
            hw = s * 0.22
            S.append(("ell", (x - hw * 0.8, yy - s * 1.0, x + hw * 0.8, yy - s * 0.62)))
            S.append(("poly", [(x - hw * 1.3, yy - s * 0.66), (x + hw * 1.3, yy - s * 0.66), (x + hw, yy), (x - hw, yy)]))
            S.append(("rect", (x - hw * 0.9, yy, x + hw * 0.9, yy + s * 0.5)))
            S.append(("line", [(x + hw * 1.4, yy + s * 0.2), (x + hw * 1.6, yy - s * 1.9)], max(1, s * 0.035)))
            V.append(("rect", (x - hw * 0.5, yy - s * 0.86, x + hw * 0.5, yy - s * 0.80)))
            if banners and rng.random() < 0.04:
                bx, by = x + hw * 1.6, yy - s * 1.9
                B.append(("poly", [(bx, by), (bx + s * 0.6, by + s * 0.1), (bx + s * 0.45, by + s * 0.35), (bx + s * 0.62, by + s * 0.6), (bx, by + s * 0.55)]))
    m = raster(S + B, w, h, ss=2)
    v = raster(V, w, h, ss=2)
    yy = np.arange(h, dtype=F32)[:, None, None]
    c = col(0.02, 0.012, 0.03) + col(0.10, 0.05, 0.12) * (1 - smooth((yy - y0) / (y1 - y0)))
    rim = np.clip(m - np.roll(m, 2, axis=0), 0, 1)
    rgb = np.broadcast_to(c, (h, w, 3)) + rim[..., None] * col(0.5, 0.3, 0.8) * 0.35
    rgb = rgb * (1 - v[..., None]) + v[..., None] * col(0.9, 0.35, 1.6)
    return rgb.astype(F32), m, v
