"""DARKFORGE — THE DEVELOPER. Scene timeline. frame(t) -> uint8 RGB (H,W,3)."""
import math
from functools import lru_cache
import numpy as np
import cv2
from lib import *

DUR = 30.0
# ------------------------------------------------------------------ timeline (seconds)
T_HIT = (0.10, 0.60, 1.10)
T_ZOOM = 2.20          # fly into helmet
T_VISTA = 2.75
T_FREEZE = 5.40
T_CUR_IN = 5.85
T_TOUCH = (6.55, 7.75, 9.05)
T_BUST = 10.0
T_TURN = (10.25, 11.35)
T_EYE = 13.1
T_MONT = 15.0
SHOT = 0.75
T_RUINS = 21.0
T_PULL = 24.65
T_BLACK = 25.75
T_LOGO = 26.05
T_SUB1 = 27.1
T_SUB2 = 28.15
T_FINAL = 29.1
BOLTS = ((3.35, (330, 0), (470, 1080), 101), (4.55, (980, 60), (1060, 820), 202), (5.30, (700, 0), (610, 1140), 303))

G = {}

def setup():
    """precompute static assets (called once before forking)."""
    sky, cl = sky_layer(VW, VH)
    fr, fa = far_ridges()
    back = sky * (1 - fa[..., None]) + fr * fa[..., None]
    G["sky"] = sky
    G["back"] = back.astype(F32)
    G["mt"], G["mta"] = mountain_layer()
    cs, ca, ce, (ox, oy) = castle_layer(1.0)
    G["castle"] = (cs, ca, ce)
    G["castle_xy"] = (185, 350)
    fo, foa = forest_layer()
    ar, am, av = army_layer()
    front = fo * foa[..., None]
    fa2 = foa.copy()
    front = front * (1 - am[..., None]) + ar * am[..., None]
    fa2 = np.maximum(fa2, am)
    # depth fog between army rows
    yy = np.arange(VH, dtype=F32)[:, None]
    fogk = np.clip(1 - (yy - 1150) / 1000, 0, 1) * 0.45
    front = front * (1 - fogk[..., None] * 0.6) + col(0.12, 0.05, 0.14) * fogk[..., None] * 0.6
    G["front"], G["fronta"] = front.astype(F32), fa2
    G["fog"] = fbm(900, VW * 2, 77, 6, 3)
    G["fog2"] = fbm(1400, 1400, 78, 6, 3)
    G["blocks"] = cv2.resize(np.random.default_rng(5).random((110, 62)).astype(F32), (VW, VH), interpolation=cv2.INTER_NEAREST)
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.58)) ** 2)
    G["vig"] = (1 - 0.72 * smooth((r - 0.45) / 0.75))[..., None].astype(F32)
    # knight full sprite
    kl, ka, ke = render_knight(0.78)
    G["knight"] = (kl, ka, ke)
    # ruins background
    G["ruin"] = ruins_bg()
    # island
    G["island"] = island_layer()
    # shards for hook
    G["shards"] = make_shards()
    # sword sprite (horizontal, tip to the right)
    G["sword"] = sword_sprite()
    # city for wave shot
    G["city"] = city_layer()
    # logo
    G["logo"] = logo_assets()
    G["txt_hook"] = text_mask("THIS WORLD ISN'T REAL.", "font3.ttf", 72, spacing=4, cy=270)
    # eye big (montage) and eye sky
    print("setup done", flush=True)

# ------------------------------------------------------------------ helpers
def bbox_raster(shapes, pad=4, ss=3):
    xs, ys = [], []
    for s in shapes:
        if s[0] in ("poly", "line"):
            for x, y in s[1]:
                xs.append(x); ys.append(y)
        else:
            x0, y0, x1, y1 = s[1]
            xs += [x0, x1]; ys += [y0, y1]
    x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
    x1, y1 = int(max(xs)) + pad, int(max(ys)) + pad
    loc = []
    for s in shapes:
        if s[0] in ("poly", "line"):
            loc.append((s[0], [(x - x0, y - y0) for x, y in s[1]]) + tuple(s[2:]))
        else:
            a, b, c, d = s[1]
            loc.append((s[0], (a - x0, b - y0, c - x0, d - y0)) + tuple(s[2:]))
    return raster(loc, x1 - x0, y1 - y0, ss), x0, y0

def paint_mask(dst, m, x, y, c, k=1.0):
    over(dst, np.broadcast_to(np.asarray(c, F32), m.shape + (3,)), m * k, x, y)

def glow_add(dst, m, x, y, c, s1=2, s2=10, k=1.0):
    g = (m + blur(m, s1) * 0.8 + blur(m, s2) * 0.6)[..., None] * np.asarray(c, F32) * k
    add(dst, g, x, y)

def shake(t, amp, seed=1, f=9.0):
    return hnoise(t, seed, f) * amp, hnoise(t, seed + 7, f) * amp

def put_knight(img, cx, feet_y, z=1.0, glow=1.0, light=1.0):
    kl, ka, ke = G["knight"]
    if abs(z - 1) > 1e-3:
        kl = cv2.resize(kl, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
        ka = cv2.resize(ka, None, fx=z, fy=z)
        ke = cv2.resize(ke, None, fx=z, fy=z)
    h, w = ka.shape
    x, y = int(cx - w / 2), int(feet_y - h)
    over(img, kl * light, ka, x, y)
    g = ke * glow
    add(img, g + blur(g, 6) * 1.2 + blur(g, 25) * 0.8, x, y)
    return x, y, z

def glitch(img, t, amt, seed):
    if amt <= 0:
        return img
    rng = np.random.default_rng(seed)
    out = img.copy()
    for _ in range(int(4 + 10 * amt)):
        y0 = rng.integers(0, H - 20); hh = rng.integers(6, 80)
        dx = int(rng.normal(0, 60 * amt))
        out[y0:y0 + hh] = np.roll(img[y0:y0 + hh], dx, axis=1)
    s = int(8 * amt) + 1
    out[..., 0] = np.roll(out[..., 0], s, axis=1)
    out[..., 2] = np.roll(out[..., 2], -s, axis=1)
    return out

# ------------------------------------------------------------------ static builders
def make_shards():
    rng = np.random.default_rng(42)
    pts = np.concatenate([rng.uniform([0, 0], [W, H], (70, 2)), rng.normal([W / 2, 900], [180, 260], (40, 2))])
    sub = cv2.Subdiv2D((-400, -400, W + 800, H + 800))
    for p in pts:
        sub.insert((float(np.clip(p[0], 1, W - 1)), float(np.clip(p[1], 1, H - 1))))
    facets, centers = sub.getVoronoiFacetList([])
    sh = []
    for f, c in zip(facets, centers):
        sh.append(dict(poly=np.array(f, F32), c=np.array(c, F32), rot=rng.normal(0, 2.2),
                       sp=rng.uniform(0.6, 1.6), dz=rng.uniform(1.5, 5.0), crack=rng.random() < 0.3))
    return sh

def sword_sprite():
    L, Wd = 1500, 200
    s = 1.0
    cy = Wd / 2
    shapes_blade = [("poly", [(260, cy - 26), (1360, cy - 22), (1490, cy), (1360, cy + 22), (260, cy + 26)])]
    guard = [("poly", [(220, cy - 95), (250, cy - 95), (262, cy - 80), (262, cy + 80), (250, cy + 95), (220, cy + 95), (232, cy)])]
    grip = [("rect", (90, cy - 13, 222, cy + 13))]
    pommel = [("ell", (50, cy - 26, 102, cy + 26))]
    parts = []
    for shp, c, met, b, z in ((shapes_blade, (0.2, 0.2, 0.24), 1.0, 14, 10), (guard, STEEL2, 1.0, 10, 20),
                              (grip, LEATHER, 0.1, 8, 15), (pommel, STEEL2, 1.0, 14, 20)):
        parts.append(dict(m=raster(shp, L, Wd), col=c, metal=met, bulge=b, z=z))
    rune = raster([("rect", (300, cy - 3, 1300, cy + 3))], L, Wd)
    parts.append(dict(m=rune, emis=(0.4, 0.15, 1.0), z=12))
    lit, a, e = shade(parts, L, Wd, KNIGHT_LIGHTS)
    return lit, a, e

def ruins_bg():
    w, h = W, H
    img = np.zeros((h, w, 3), F32)
    y = np.linspace(0, 1, h)[:, None, None]
    img[:] = col(0.05, 0.04, 0.06) * (1 - y) + col(0.13, 0.08, 0.10) * smooth((y - 0.3) / 0.5)
    smoke = fbm(h, w, 91, 7, 3)
    img += smooth((smoke - 0.4) / 0.5)[..., None] * col(0.10, 0.08, 0.11)
    rng = np.random.default_rng(12)
    S = []
    for i in range(16):
        x = rng.uniform(-50, w + 50); bw = rng.uniform(60, 180); top = rng.uniform(880, 1280)
        pts = [(x - bw / 2, 1500), (x - bw / 2, top + rng.uniform(0, 80))]
        for k in range(5):
            pts.append((x - bw / 2 + bw * (k + 1) / 6, top + rng.uniform(-40, 120)))
        pts += [(x + bw / 2, top + rng.uniform(0, 140)), (x + bw / 2, 1500)]
        S.append(("poly", pts))
    S.append(("poly", [(0, 1480), (w, 1440), (w, h), (0, h)]))
    m = raster(S, w, h)
    rim = np.clip(m - np.roll(m, 3, axis=0), 0, 1)
    fire = fbm(h, w, 92, 5, 8)
    lay = col(0.025, 0.02, 0.03) + rim[..., None] * col(0.5, 0.2, 0.08) * 0.6
    img = img * (1 - m[..., None]) + lay * m[..., None]
    glow = np.exp(-((y - 0.77) / 0.06) ** 2) * (fire[..., None] > 0.55) * col(0.5, 0.15, 0.04)
    img += blur(glow.astype(F32), 20)
    return img.astype(F32)

def island_layer():
    w, h = 1400, 1800
    rng = np.random.default_rng(3)
    top = 420
    pts = [(80, top)]
    for i in range(1, 12):
        x = 80 + 1240 * i / 12
        pts.append((x, top + rng.uniform(-10, 25)))
    pts.append((1320, top))
    bottom = []
    for i in range(16):
        k = i / 15
        x = 1320 - 1240 * k
        depth = top + 80 + 1250 * math.sin(math.pi * k) ** 1.6 * (0.7 + 0.3 * rng.random())
        bottom.append((x, depth))
    m = raster([("poly", pts + bottom)], w, h)
    ex = (fbm(h, w, 4, 7, 6) * 90).astype(F32)
    lit, a, _ = shade([dict(m=m, col=(0.09, 0.07, 0.11), metal=0.05, bulge=180, z=0, extra=ex)], w, h,
                      [((-0.8, -0.3, 0.4), (0.5, 0.35, 0.95), 4), ((0.8, -0.4, 0.2), (0.9, 0.38, 0.14), 4)], amb=0.25)
    return lit, a, top

def city_layer():
    w, h = W, H
    rng = np.random.default_rng(21)
    S, Wn = [], []
    for i in range(26):
        x = rng.uniform(-60, w + 60); bw = rng.uniform(70, 170); top = rng.uniform(950, 1450)
        S.append(("rect", (x - bw / 2, top, x + bw / 2, h)))
        S.append(("poly", [(x - bw / 2 - 6, top), (x + bw / 2 + 6, top), (x, top - bw * rng.uniform(0.8, 2.2))]))
        for _ in range(int(bw / 14)):
            wx = rng.uniform(x - bw / 2 + 8, x + bw / 2 - 14); wy = rng.uniform(top + 20, h - 100)
            Wn.append(("rect", (wx, wy, wx + 7, wy + 15)))
    m = raster(S, w, h, 2)
    wn = raster(Wn, w, h, 2) * m
    return m, wn

def logo_assets():
    txt = "DARKFORGE"
    size = 150
    while True:
        f = font("font3.ttf", size)
        if sum(f.getlength(c) for c in txt) + 14 * 8 < 960:
            break
        size -= 4
    m = text_mask(txt, "font3.ttf", size, spacing=14, cy=900)
    ys, xs = np.nonzero(m > 0.5)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    v = np.clip((yy - y0) / (y1 - y0 + 1), 0, 1)
    brushed = cv2.GaussianBlur(np.random.default_rng(1).random((H, W)).astype(F32), (0, 0), sigmaX=24, sigmaY=0.6)
    brushed = (brushed - brushed.mean()) / (brushed.std() + 1e-6)
    metal = 0.22 + 0.55 * np.exp(-((v - 0.32) / 0.16) ** 2) + 0.12 * (1 - v) + 0.05 * brushed
    metal = metal[..., None] * col(0.78, 0.80, 0.92)
    edge = np.clip(m - cv2.erode(m, np.ones((5, 5), np.uint8)), 0, 1)
    metal = metal * (1 - edge[..., None] * 0.6) + edge[..., None] * col(0.6, 0.45, 0.9) * 0.4
    s1 = text_mask("I DON'T JUST MAKE GAMES.", "font2.ttf", 44, spacing=6, cy=1040)
    s2 = text_mask("I BUILD WORLDS.", "font3.ttf", 62, spacing=10, cy=1130)
    return dict(m=m, metal=metal.astype(F32), x0=x0, x1=x1, y0=y0, y1=y1, s1=s1, s2=s2)

# ------------------------------------------------------------------ vista
def cam_vista(t):
    """returns z, cx, cy for vista canvas -> frame."""
    if t < T_FREEZE:
        p = seg(t, T_VISTA, T_FREEZE)
        z = 1.0 + 0.12 * smooth(p)
        z *= 1 + 0.55 * (1 - eout(seg(t, T_VISTA - 0.05, T_VISTA + 0.6), 3))
        cx, cy = 620, 1130 - 70 * smooth(p)
    else:
        p = seg(t, T_FREEZE, T_BUST)
        z = 1.12 + 0.04 * p
        cx, cy = 620, 1060
    return z, cx, cy

def to_frame(t, x, y):
    z, cx, cy = cam_vista(t)
    return (x - cx) * z + W / 2, (y - cy) * z + H / 2

def castle_offset(t):
    p = smooth(seg(t, T_TOUCH[0] + 0.1, T_TOUCH[0] + 0.75))
    lift = math.sin(p * math.pi) * 40
    return -265 * p, -lift

def castle_center():
    x, y = G["castle_xy"]
    return x + 375, y + 560

def vista_canvas(t):
    ta = min(t, T_FREEZE)   # animation time (frozen)
    img = G["back"].copy()
    # clouds drift
    if ta > 0:
        img = np.roll(img, int(ta * 6), axis=1)
    # lightning flashes
    flash = 0.0
    for tb, p0, p1, sd in BOLTS:
        if t >= tb and (t - tb < 0.25 or (tb == BOLTS[-1][0])):
            dt = ta - tb
            if dt >= 0:
                flash += math.exp(-dt * 14) * (1.0 if t < T_FREEZE else 0.0)
    if flash > 0:
        img = img + G["sky"] * flash * 2.5 + col(0.10, 0.07, 0.20) * flash * 0.4
    # mountain with dissolve
    ma = G["mta"]
    pdis = seg(t, T_TOUCH[1] + 0.05, T_TOUCH[1] + 0.95)
    if pdis > 0:
        thr = pdis * 1.15
        nb = G["blocks"]
        keep = (nb > thr).astype(F32)
        edge = ((nb > thr) & (nb < thr + 0.08)).astype(F32) * ma
        ma = ma * keep
        img = img * (1 - ma[..., None]) + G["mt"] * ma[..., None]
        img += edge[..., None] * col(0.7, 0.5, 1.6)
        img += blur(edge, 6)[..., None] * col(0.4, 0.2, 1.0)
    else:
        img = img * (1 - ma[..., None]) + G["mt"] * ma[..., None]
    # castle
    cs, ca, ce = G["castle"]
    dx, dy = castle_offset(t)
    x, y = G["castle_xy"]
    flick = 0.85 + 0.15 * math.sin(ta * 13) * math.sin(ta * 7.1)
    over(img, cs * np.where(ce.sum(2, keepdims=True) > 0, flick, 1.0), ca, int(x + dx), int(y + dy))
    add(img, blur(ce, 8) * 1.5 * flick, int(x + dx), int(y + dy))
    # fog band
    off = int(ta * 25) % VW
    fog = G["fog"][:, off:off + VW]
    fy = 1000
    fk = smooth((fog - 0.35) / 0.5) * 0.55
    band = np.exp(-((np.arange(900, dtype=F32)[:, None] - 380) / 260) ** 2)
    fa = (fk * band)[..., None]
    img[fy:fy + 900] = img[fy:fy + 900] * (1 - fa) + col(0.20, 0.09, 0.22) * fa
    # front
    fa2 = G["fronta"][..., None]
    img = img * (1 - fa2) + G["front"]
    # dragons
    for i, (y0, span, spd, dirn, ph) in enumerate(((520, 150, 140, 1, 0.0), (360, 90, 90, -1, 1.3), (700, 70, 60, 1, 2.1))):
        xdr = (-200 + spd * (ta - 2.0) + i * 450) if dirn > 0 else (VW + 200 - spd * (ta - 2.0) - 300)
        flap = math.sin(ta * 5.5 + ph)
        sh = dragon_shapes(xdr, y0 + math.sin(ta + ph) * 10, span, flap, heading=dirn)
        m, mx, my = bbox_raster(sh)
        paint_mask(img, m, mx, my, (0.015, 0.01, 0.02))
        rim = np.clip(m - np.roll(m, 2, axis=0), 0, 1)
        add(img, rim[..., None] * col(0.5, 0.25, 0.8) * 0.5, mx, my)
    # bolts
    for tb, p0, p1, sd in BOLTS:
        live = (ta >= tb) and ((t - tb < 0.2) or (tb == BOLTS[-1][0] and t >= tb))
        if live:
            m, _ = draw_bolt(VW, VH, p0, p1, sd, 5)
            k = 0.55 if t >= T_FREEZE else (0.6 + 0.4 * math.sin((t - tb) * 90))
            img += (m[..., None] * col(1.2, 1.1, 1.6) + blur(m, 6)[..., None] * col(0.5, 0.35, 1.0) * 1.5
                    + blur(m, 30)[..., None] * col(0.3, 0.2, 0.7) * 1.2) * k
    # embers
    e = particles(260, 5, ta, VW, VH, (-15, 15), (-90, -30), 1.0)
    img += e[..., None] * col(1.0, 0.42, 0.12) * 0.6
    return img

def sky_cracks(t, img):
    """cracks in frame space, from sky touch point."""
    p = seg(t, T_TOUCH[2], T_TOUCH[2] + 0.55)
    if p <= 0:
        return img
    cx, cy = 560, 330
    rng = np.random.default_rng(77)
    shapes = []
    for i in range(11):
        ang = i / 11 * 6.283 + rng.normal(0, 0.2)
        ln = rng.uniform(250, 700) * eout(p, 2)
        pts, br = bolt_pts((cx, cy), (cx + math.cos(ang) * ln, cy + math.sin(ang) * ln * 0.8), rng.integers(1 << 30), 6, 0.12)
        shapes.append(("line", [tuple(q) for q in pts], 3))
        for a, b, s in br[:2]:
            bp, _ = bolt_pts(a, a + (b - a) * 0.5, s, 4, 0.15)
            shapes.append(("line", [tuple(q) for q in bp], 2))
    m, x0, y0 = bbox_raster(shapes, pad=40, ss=2)
    hole = np.zeros_like(m)
    hh, ww = m.shape
    yy, xx = np.mgrid[0:hh, 0:ww].astype(F32)
    r = np.sqrt((xx + x0 - cx) ** 2 + (yy + y0 - cy) ** 2)
    hole = np.clip(1 - r / (60 + 40 * p), 0, 1)
    seg_ = img[max(0, y0):y0 + hh, max(0, x0):x0 + ww]
    sl = (slice(max(0, -y0), max(0, -y0) + seg_.shape[0]), slice(max(0, -x0), max(0, -x0) + seg_.shape[1]))
    hl = hole[sl][..., None]
    grid = (((xx[sl] + x0) % 18 < 1.2) | ((yy[sl] + y0) % 18 < 1.2)).astype(F32)[..., None]
    seg_[:] = seg_ * (1 - hl) + hl * (grid * col(0.25, 0.3, 0.6) * 0.7)
    flare = math.exp(-(t - T_TOUCH[2]) * 5)
    glow_add(img, m, x0, y0, (0.85, 0.8, 1.3), 3, 14, 1.0 + 2 * flare)
    return img

def cursor_layer(t, img):
    """creator cursor: glowing point, touches, selection box."""
    if t < T_CUR_IN or t > 10.95:
        return img
    ccx, ccy = castle_center()
    def tf(x, y):
        return to_frame(t, x, y)
    cdx, cdy = castle_offset(t)
    key = [(T_CUR_IN, (860, 230)), (T_TOUCH[0] - 0.05, tf(ccx, ccy - 200)), (T_TOUCH[0] + 0.1, tf(ccx, ccy - 200)),
           (T_TOUCH[0] + 0.75, tf(ccx - 265, ccy - 200)), (T_TOUCH[1] - 0.1, tf(930, 700)), (T_TOUCH[1] + 0.9, tf(930, 700)),
           (T_TOUCH[2] - 0.05, (560, 330)), (10.0, (560, 330)), (10.9, (610, 260))]
    for (ta, pa), (tb, pb) in zip(key[:-1], key[1:]):
        if ta <= t <= tb:
            k = smooth((t - ta) / (tb - ta + 1e-6))
            x, y = pa[0] + (pb[0] - pa[0]) * k, pa[1] + (pb[1] - pa[1]) * k
            break
    else:
        x, y = key[-1][1]
    a = smooth(seg(t, T_CUR_IN, T_CUR_IN + 0.35))
    if t > 10.55:
        a *= (0.5 + 0.5 * math.sin(t * 90)) * (1 - seg(t, 10.55, 10.95))
    # glow point
    r = 46
    yy, xx = np.mgrid[-r * 4:r * 4, -r * 4:r * 4].astype(F32)
    d = np.sqrt(xx ** 2 + yy ** 2)
    pulse = 1 + 0.15 * math.sin(t * 8)
    core = np.exp(-(d / (5 * pulse)) ** 2) * 3 + np.exp(-(d / 22) ** 2) * 0.8 + np.exp(-(d / 80) ** 2) * 0.25
    ring = np.exp(-((d - 18 * pulse) / 1.5) ** 2) * 0.6
    lay = core[..., None] * col(0.9, 0.85, 1.25) + ring[..., None] * col(0.7, 0.8, 1.2)
    add(img, lay * a, int(x - r * 4), int(y - r * 4))
    # touch ripples
    for tt in T_TOUCH:
        q = t - tt
        if 0 <= q < 0.6:
            rad = 20 + 420 * eout(q / 0.6, 2)
            rr = np.exp(-((d * 4.0 / 4 - 0) ** 0) * 0)  # placeholder unused
            R = int(rad + 20)
            yy2, xx2 = np.mgrid[-R:R, -R:R].astype(F32)
            d2 = np.sqrt(xx2 ** 2 + yy2 ** 2)
            ring2 = np.exp(-((d2 - rad) / 3.0) ** 2) * (1 - q / 0.6) * 1.4
            add(img, ring2[..., None] * col(0.75, 0.8, 1.3), int(x - R), int(y - R))
    # selection boxes
    def sel_box(x0, y0, x1, y1, k):
        if k <= 0:
            return
        S = []
        L = 18
        for xa in range(int(x0), int(x1), L * 2):
            S.append(("line", [(xa, y0), (min(xa + L, x1), y0)], 2)); S.append(("line", [(xa, y1), (min(xa + L, x1), y1)], 2))
        for ya in range(int(y0), int(y1), L * 2):
            S.append(("line", [(x0, ya), (x0, min(ya + L, y1))], 2)); S.append(("line", [(x1, ya), (x1, min(ya + L, y1))], 2))
        for cx_, cy_ in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            S.append(("rect", (cx_ - 7, cy_ - 7, cx_ + 7, cy_ + 7)))
        m, mx, my = bbox_raster(S, pad=10, ss=2)
        glow_add(img, m, mx, my, (0.7, 0.8, 1.2), 2, 8, k)
    kb = smooth(seg(t, T_TOUCH[0], T_TOUCH[0] + 0.12)) * (1 - seg(t, T_TOUCH[0] + 0.85, T_TOUCH[0] + 1.0))
    if kb > 0:
        cx0, cy0 = G["castle_xy"]
        a0 = tf(cx0 + cdx + 30, cy0 + cdy + 190)
        a1 = tf(cx0 + cdx + 730, cy0 + cdy + 760)
        sel_box(a0[0], a0[1], a1[0], a1[1], kb)
    kb = smooth(seg(t, T_TOUCH[1], T_TOUCH[1] + 0.12)) * (1 - seg(t, T_TOUCH[1] + 0.45, T_TOUCH[1] + 0.6))
    if kb > 0:
        a0 = tf(600, 560); a1 = tf(1235, 1180)
        sel_box(a0[0], a0[1], a1[0], a1[1], kb)
    return img

def vista_frame(t):
    z, cx, cy = cam_vista(t)
    img = vista_canvas(t)
    sx, sy = (0, 0)
    for tb, _, _, _ in BOLTS[:2]:
        if 0 <= t - tb < 0.4:
            a, b = shake(t, 10 * (1 - (t - tb) / 0.4), int(tb * 10))
            sx += a; sy += b
    fr = warp(img, z, cx, cy, W / 2 + sx, H / 2 + sy)
    # vertical space below canvas guard
    if t >= T_FREEZE:
        g = fr.mean(2, keepdims=True)
        k = smooth(seg(t, T_FREEZE, T_FREEZE + 0.15)) * 0.55
        fr = fr * (1 - k) + (g * col(0.85, 0.9, 1.15)) * k
        fr = sky_cracks(t, fr)
        fr = cursor_layer(t, fr)
    # entry flash from helmet
    fl = 1 - seg(t, T_VISTA, T_VISTA + 0.35)
    if fl > 0:
        fr = fr + col(0.6, 0.35, 1.0) * ein(fl, 2) * 2.5
    return fr

# ------------------------------------------------------------------ hook 0..2.75
def hook_scene(t):
    img = np.zeros((H, W, 3), F32)
    t3 = T_HIT[2]
    yy = np.linspace(0, 1, H)[:, None, None]
    bg = col(0.02, 0.012, 0.03) + col(0.25, 0.08, 0.04) * np.exp(-((yy - 1.0) / 0.25) ** 2) + \
        col(0.06, 0.02, 0.10) * np.exp(-((yy - 0.35) / 0.3) ** 2)
    bg = np.broadcast_to(bg, (H, W, 3)).copy()
    fog = G["fog2"]
    off = int(t * 40)
    fgs = cv2.resize(fog, (W, H))
    fgs = np.roll(fgs, off, axis=1)
    bg += smooth((fgs - 0.4) / 0.5)[..., None] * col(0.10, 0.05, 0.14) * 0.8
    scene = bg
    zk = 1.0 + 0.04 * seg(t, t3, T_ZOOM)
    put_knight(scene, W / 2, 1800, 1.0, glow=1.0 + 2.5 * math.exp(-max(0, t - t3) * 3))
    e = particles(220, 3, t, W, H, (-20, 20), (-160, -50), 1.2)
    scene += e[..., None] * col(1.0, 0.45, 0.12) * 0.9
    if zk != 1.0:
        scene = warp(scene, zk, W / 2, 1100, W / 2, 1100)
    if t < t3:
        # black screen; hits reveal the knight briefly
        lvl = 0.0
        for i, th in enumerate(T_HIT[:2]):
            if t >= th:
                lvl += (0.10 + 0.12 * i) * math.exp(-(t - th) * 7)
        img = scene * lvl
        # sparks per hit
        for i, th in enumerate(T_HIT):
            q = t - th
            if 0 <= q < 0.5:
                rng = np.random.default_rng(i + 10)
                n = 90
                ang = rng.uniform(-math.pi, 0, n)
                sp = rng.uniform(300, 1300, n)
                px = W / 2 + np.cos(ang) * sp * q
                py = 1500 + np.sin(ang) * sp * q + 1400 * q * q
                lay = np.zeros((H, W), F32)
                ok = (px > 0) & (px < W) & (py > 0) & (py < H)
                np.add.at(lay, (py[ok].astype(int), px[ok].astype(int)), 8 * (1 - q / 0.5))
                img += (blur(lay, 1.2) + blur(lay, 5) * 0.6)[..., None] * col(1.5, 0.7, 0.2)
        # cracks after hit 2
        if t >= T_HIT[1]:
            k = 0.4 + 0.6 * math.exp(-(t - T_HIT[1]) * 4)
            S = []
            for s in G["shards"]:
                if s["crack"]:
                    p = s["poly"]
                    S.append(("line", [tuple(q) for q in p] + [tuple(p[0])], 2))
            if "crackm" not in G:
                G["crackm"] = raster(S, W, H, 1)
            m = G["crackm"]
            img += (m * 1.0 + blur(m, 4) * 0.8)[..., None] * col(1.2, 0.45, 0.1) * k * 0.5
        return img
    # after third hit: shatter reveals scene
    q = seg(t, t3, t3 + 0.55)
    img = scene
    if q < 1:
        S, E = [], []
        for s in G["shards"]:
            c = s["c"]
            k = eout(q, 2)
            z = 1 + s["dz"] * k * k * 2
            ang = s["rot"] * k
            ca, sa = math.cos(ang), math.sin(ang)
            pts = []
            for x, y in s["poly"]:
                lx, ly = x - c[0], y - c[1]
                rx, ry = lx * ca - ly * sa, lx * sa + ly * ca
                gx = W / 2 + (c[0] - W / 2) * z + rx * z * (1 - 0.3 * k)
                gy = 960 + (c[1] - 960) * z + ry * z * (1 - 0.3 * k) + 400 * k * k * s["sp"]
                pts.append((gx, gy))
            S.append(("poly", pts))
            E.append(("line", pts + [pts[0]], 3))
        m = raster(S, W, H, 1)
        ed = raster(E, W, H, 1)
        a = m * (1 - smooth((q - 0.6) / 0.4))
        img = img * (1 - a[..., None]) + col(0.012, 0.01, 0.02) * a[..., None]
        img += (ed * a)[..., None] * col(1.4, 0.6, 0.2) * 0.9
    fl = math.exp(-(t - t3) * 10)
    img = img + col(1.0, 0.8, 1.2) * fl * 0.9
    return img

def hook_frame(t):
    if t < T_ZOOM:
        return hook_scene(t)
    # fly into the visor
    p = seg(t, T_ZOOM, T_VISTA)
    base = hook_scene(T_ZOOM)
    vx, vy = W / 2, 1800 - 1404 + 292 * 0.78
    z = math.exp(math.log(36) * ein(p, 2.2))
    out = np.zeros_like(base)
    for i in range(3):
        zi = z * (1 - 0.06 * i * p)
        out += warp(base, zi, vx, vy, W / 2, H / 2 - 60 * (1 - p))
    out /= 3
    out += col(0.6, 0.35, 1.0) * ein(p, 3) * 3
    return out

# ------------------------------------------------------------------ bust 10..15
@lru_cache(maxsize=64)
def bust(turnq):
    return render_knight(1.55, turn=turnq / 100.0, crop=(150, 80, 850, 1000))

def bust_frame(t):
    bgv = vista_frame(min(t, 10.0))
    bgv = blur(bgv, 7) * 0.55
    # eye opening in the sky
    pe = seg(t, T_EYE, T_EYE + 1.3)
    if pe > 0:
        ew, eh = 1040, 600
        op = eout(pe, 3)
        er, em = render_eye(ew, eh, op, 1.2 - 0.6 * pe, 11, (0.0, 0.08 * pe))
        ex, ey = (W - ew) // 2, 70
        over(bgv, er, em, ex, ey)
        add(bgv, blur(er * em[..., None], 30) * 0.8, ex, ey)
        bgv += col(0.35, 0.10, 0.05) * op * 0.18
    turn = -0.85 * (1 - smooth(seg(t, *T_TURN)))
    tq = int(round(turn * 40)) * 2.5
    kl, ka, ke = bust(tq)
    img = bgv
    h, w = ka.shape
    x, y = (W - w) // 2, H - h + 40
    over(img, kl, ka, x, y)
    ign = smooth(seg(t, T_TURN[1] - 0.1, T_TURN[1] + 0.1))
    g = ke * (0.5 + 2.2 * ign + 2.5 * math.exp(-max(0, t - T_TURN[1]) * 4) * ign)
    add(img, g + blur(g, 8) * 1.5 + blur(g, 40) * 1.2, x, y)
    # camera push
    z = 1.0 + 0.07 * seg(t, T_BUST, T_MONT)
    if pe > 0:
        sx, sy = shake(t, 4 * pe, 5)
    else:
        sx = sy = 0
    img = warp(img, z, W / 2, 700, W / 2 + sx, 700 + sy)
    e = particles(120, 8, t, W, H, (-10, 10), (-40, -15), 1.5)
    img += e[..., None] * col(1.0, 0.45, 0.15) * 0.4
    return img

# ------------------------------------------------------------------ montage 15..21
def m_slash(u, t):
    img = np.zeros((H, W, 3), F32) + col(0.03, 0.015, 0.04)
    yy = np.linspace(0, 1, H)[:, None, None]
    img += col(0.35, 0.10, 0.03) * np.exp(-((yy - 0.9) / 0.3) ** 2)
    sl, sa, se = G["sword"]
    pv = (W / 2, 1950)
    sc = 1.05
    a0, a1 = -2.35, -0.75
    def M_(ak):
        c, s_ = math.cos(ak) * sc, math.sin(ak) * sc
        return np.array([[c, -s_, pv[0] - c * 60 + s_ * 100], [s_, c, pv[1] - s_ * 60 - c * 100]], F32)
    ang = a0 + (a1 - a0) * eout(u / 0.5, 3)
    trail = np.zeros((H, W), F32)
    for k in range(1, 17):
        ak = a0 + (a1 - a0) * eout(max(0, u - k * 0.008) / 0.5, 3)
        trail += cv2.warpAffine(sa, M_(ak), (W, H)) * (1 - k / 17) * 0.5
    M = M_(ang)
    lit = cv2.warpAffine(sl, M, (W, H)); al = cv2.warpAffine(sa, M, (W, H)); em = cv2.warpAffine(se, M, (W, H))
    img += blur(trail, 4)[..., None] * col(0.6, 0.4, 1.2) * 0.35
    img = img * (1 - al[..., None]) + lit * al[..., None]
    img += em * 2 + blur(em, 10) * 2
    if u < 0.8:
        S = []
        aa = a0 + (a1 - a0) * eout(u / 0.5, 3)
        for k in range(25):
            ak = aa - k * 0.03
            if ak < a0:
                break
            S.append((pv[0] + math.cos(ak) * 1350, pv[1] + math.sin(ak) * 1350))
        if len(S) > 1:
            m = raster([("line", S, 9)], W, H, 1)
            img += (m + blur(m, 12) * 1.5)[..., None] * col(1.0, 0.85, 1.4) * (1 - u)
    e = particles(300, 31, t * 3, W, H, (-300, 300), (-400, -100), 1.0)
    img += e[..., None] * col(1.2, 0.5, 0.15) * 0.6
    return img

def m_castle_boom(u, t):
    img = np.zeros((H, W, 3), F32)
    y = np.linspace(0, 1, H)[:, None, None]
    img[:] = col(0.02, 0.01, 0.04) + col(0.12, 0.04, 0.15) * y
    cs, ca, ce = G["castle"]
    z = 1.45 + 0.1 * u
    lay = np.zeros((H, W, 3), F32); la = np.zeros((H, W), F32)
    lw = warp(cs, z, 375, 600, W / 2, 1150)
    law = warp(ca, z, 375, 600, W / 2, 1150)
    ex = seg(u, 0.25, 1.0)
    if ex > 0:
        nb = cv2.resize(np.random.default_rng(9).random((60, 34)).astype(F32), (W, H), interpolation=cv2.INTER_NEAREST)
        yy, xx = np.mgrid[0:H, 0:W].astype(F32)
        d = np.sqrt((xx - W / 2) ** 2 + (yy - 900) ** 2)
        gone = (d < ex * 1000 * (0.6 + 0.6 * nb)).astype(F32)
        law = law * (1 - gone)
        # debris chunks
        rng = np.random.default_rng(4)
        S = []
        for i in range(70):
            a = rng.uniform(0, 6.283); v = rng.uniform(400, 1700)
            px = W / 2 + math.cos(a) * v * ex; py = 900 + math.sin(a) * v * ex + 900 * ex * ex
            r = rng.uniform(6, 28)
            S.append(("poly", [(px + r * math.cos(a + k * 2.1 + ex * 5), py + r * math.sin(a + k * 2.1 + ex * 5)) for k in range(3)]))
        dm = raster(S, W, H, 1)
    img = img * (1 - law[..., None]) + lw * law[..., None]
    if ex > 0:
        img = img * (1 - dm[..., None]) + col(0.03, 0.02, 0.03) * dm[..., None]
        fire = G["fog2"]
        fr = cv2.resize(fire, (W, H))
        R = 700 * eout(ex, 2)
        core = np.exp(-(d / (R * 0.55 + 1)) ** 2) * (0.6 + 0.8 * fr)
        heat = core * (1 - 0.6 * ex)
        img += heat[..., None] * col(2.4, 0.9, 0.22) + (heat ** 3)[..., None] * col(1.5, 1.4, 1.0)
        ring = np.exp(-((d - R * 1.2) / 25) ** 2) * (1 - ex)
        img += ring[..., None] * col(1.0, 0.7, 1.3)
        img += (dm * 0)[..., None]
    img += col(1, 0.8, 0.6) * math.exp(-max(0, u - 0.25) * 18) * (u > 0.25) * 1.2
    return img

def m_dragon(u, t):
    img = np.zeros((H, W, 3), F32)
    sky = cv2.resize(G["sky"][:1400], (W, H))
    img[:] = sky * 1.6 + col(0.05, 0.02, 0.06)
    cl = cv2.resize(G["fog2"], (W, H))
    img = np.roll(img, int(u * 300), axis=0)
    img += smooth((cl - 0.45) / 0.4)[..., None] * col(0.15, 0.07, 0.2)
    span = 1300 + 1300 * u
    cx = -350 + 1700 * u
    cy = 1500 - 1700 * u
    flap = math.sin(u * 6.283 * 1.3)
    sh = dragon_shapes(cx, cy, span, flap * 0.8, heading=1.0, tilt=-0.45)
    m = raster(sh, W, H, 1)
    m = blur(m, 1.5)
    rim = np.clip(m - np.roll(np.roll(m, 5, axis=1), 5, axis=0), 0, 1)
    img = img * (1 - m[..., None]) + col(0.03, 0.015, 0.02) * m[..., None]
    img += rim[..., None] * col(1.2, 0.5, 0.15) * 1.2
    return img

def m_army(u, t):
    img = np.zeros((H, W, 3), F32) + col(0.015, 0.01, 0.02)
    if "army2" not in G:
        G["army2"] = army_layer(seed=33, w=W, h=H, y0=900, y1=1900, rows=6, s0=60, s1=300, banners=True)
    ar, am, av = G["army2"]
    z = 1.0 + 0.35 * u
    arw = warp(ar, z, W / 2, 1300, W / 2, 1300)
    amw = warp(am, z, W / 2, 1300, W / 2, 1300)
    avw = warp(av, z, W / 2, 1300, W / 2, 1300)
    img = img * (1 - amw[..., None]) + arw * 0.6 * amw[..., None]
    img += (avw[..., None] * col(1.0, 0.4, 1.8) + blur(avw, 8)[..., None] * col(0.6, 0.2, 1.2)) * (0.4 + u)
    fog = cv2.resize(G["fog2"], (W, H))
    fog = np.roll(fog, int(u * 200), axis=1)
    k = np.clip(smooth((fog - 0.25) / 0.6) * (1.05 - 0.75 * u), 0, 1)[..., None]
    img = img * (1 - k) + col(0.005, 0.003, 0.008) * k
    return img

def m_lightning(u, t):
    img = np.zeros((H, W, 3), F32)
    sky = cv2.resize(G["sky"][:1500], (W, H))
    img[:] = sky * 1.3
    sl, sa, se = G["sword"]
    # vertical sword, tip up, gauntlet low
    M = cv2.getRotationMatrix2D((0, 100), 90, 1.0)
    M[:, 2] += (W / 2 - 100 * 0 + 0, 0)
    c, s = 0.0, -1.0
    Mx = np.array([[0, 1, W / 2 - 100], [-1, 0, 1980]], F32)
    lit = cv2.warpAffine(sl, Mx, (W, H)); al = cv2.warpAffine(sa, Mx, (W, H)); em = cv2.warpAffine(se, Mx, (W, H))
    hit = u >= 0.28
    img = img * (1 - al[..., None]) + lit * al[..., None]
    if hit:
        q = u - 0.28
        m, _ = draw_bolt(W, H, (W / 2 + 120, -50), (W / 2, 1980 - 1490), 66 + int(q * 12) % 3, 7)
        k = 1.0 + 0.5 * math.sin(q * 80)
        img += (m[..., None] * col(1.5, 1.4, 2.0) + blur(m, 8)[..., None] * col(0.6, 0.4, 1.4) * 2 + blur(m, 40)[..., None] * col(0.4, 0.3, 1.0) * 2) * k
        S = []
        rng = np.random.default_rng(int(q * 30))
        for i in range(8):
            y0 = rng.uniform(500, 1700)
            pts, _ = bolt_pts((W / 2 + rng.normal(0, 8), y0), (W / 2 + rng.normal(0, 60), y0 + rng.uniform(60, 220)), rng.integers(1 << 20), 4, 0.35)
            S.append(("line", [tuple(p) for p in pts], 2))
        mm = raster(S, W, H, 1)
        img += (mm + blur(mm, 6))[..., None] * col(1.0, 0.9, 1.8)
        img += (al * 0.5)[..., None] * col(0.6, 0.5, 1.4) * math.exp(-q * 3)
        img += col(0.8, 0.7, 1.2) * math.exp(-q * 20)
        em = em * 4
    img += em * 2 + blur(em, 12) * 2
    return img

def m_wave(u, t):
    img = np.zeros((H, W, 3), F32)
    y = np.linspace(0, 1, H)[:, None, None]
    img[:] = col(0.03, 0.015, 0.05) + col(0.25, 0.08, 0.10) * smooth((y - 0.3) / 0.4)
    cm, cw = G["city"]
    img = img * (1 - cm[..., None]) + col(0.02, 0.012, 0.025) * cm[..., None]
    xs = np.arange(W, dtype=F32)
    hgt = -100 + 1500 * eout(u, 1.5) + (1 - xs / W) * 500 * eout(u, 1.5) + np.sin(xs / 60 + u * 12) * 35
    yy = np.arange(H, dtype=F32)[:, None]
    top = H - hgt[None, :]
    wavem = np.clip((yy - top) / 6, 0, 1)
    lit_w = cw * (1 - wavem)
    img += lit_w[..., None] * col(1.6, 0.65, 0.2) * 1.3 + blur(lit_w, 8)[..., None] * col(0.7, 0.25, 0.06)
    tex = cv2.resize(G["fog2"], (W, H))
    body = wavem * smooth((tex - 0.3) / 0.6) * np.exp(-np.clip(yy - top, 0, None) / 500)
    img = img * (1 - wavem[..., None]) + col(0.006, 0.003, 0.012) * wavem[..., None] + body[..., None] * col(0.18, 0.07, 0.30)
    foam = np.exp(-((yy - top) / 14) ** 2) * (0.4 + 0.8 * tex)
    img += foam[..., None] * col(0.55, 0.3, 1.0) + blur(foam, 20)[..., None] * col(0.3, 0.1, 0.6)
    sp = particles(400, 55, u * 2, W, H, (-80, 80), (-600, -200), 1.0)
    img += (sp * np.clip((top + 200 - yy) / 200, 0, 1) * (yy < top + 50))[..., None] * col(0.5, 0.35, 1.0) * 0.6
    return img

def m_rise(u, t):
    img = G["ruin"].copy()
    lift = eout(u * 1.3, 3)
    feet = 2250 - 450 * lift
    ang = (1 - lift) * 0.12
    tmp = np.zeros((H + 600, W, 3), F32)
    tmp[:H] = img
    k = np.zeros_like(img)
    put_knight(img, W / 2, feet, 1.05, glow=0.4 + 3.0 * seg(u, 0.55, 0.8))
    if ang:
        img = warp(img, 1.0, W / 2, 1700, W / 2, 1700, rot=ang * 0.15)
    d = particles(300, 61, u * 2, W, H, (-200, 200), (-300, -60), 2.0)
    img += d[..., None] * col(0.4, 0.3, 0.3) * 0.5 * (1 - u)
    return img

def m_eye(u, t):
    er, em = render_eye(W + 400, int((W + 400) * 0.62), 1.0, 1.0 - 0.75 * eout(u * 1.4, 3), 23, (0, 0))
    img = np.zeros((H, W, 3), F32)
    z = 1.35 + 0.25 * u
    rw = warp(er * em[..., None], z, (W + 400) / 2, (W + 400) * 0.31, W / 2, H / 2)
    img += rw
    img += blur(rw, 40) * 0.5
    return img

MONT = [m_slash, m_castle_boom, m_dragon, m_army, m_lightning, m_wave, m_rise, m_eye]

def montage_frame(t):
    i = min(7, int((t - T_MONT) / SHOT))
    u = (t - T_MONT - i * SHOT) / SHOT
    img = MONT[i](u, t)
    # impact on cut
    k = math.exp(-u * 14)
    sx, sy = shake(t, 22 * (0.4 + k), 100 + i, 13)
    z = 1.0 + 0.06 * k + 0.03 * u
    img = warp(img, z, W / 2, H / 2, W / 2 + sx, H / 2 + sy)
    img += col(0.9, 0.8, 1.0) * k * (0.5 if i not in (0,) else 0.8)
    if u < 0.12:
        img = glitch(img, t, 0.5, int(t * 100))
    return img

# ------------------------------------------------------------------ ruins + pull back
def ruins_frame(t):
    img = G["ruin"].copy()
    z = 1.0 + 0.06 * seg(t, T_RUINS, T_PULL)
    put_knight(img, W / 2, 1620, 0.72, glow=1.4, light=0.9)
    ash = particles(500, 71, t, W, H, (-15, 25), (30, 70), 1.0, flick=0.5)
    img += ash[..., None] * col(0.35, 0.33, 0.38) * 0.5
    em = particles(80, 72, t, W, H, (-10, 10), (-40, -20), 1.0)
    img += em[..., None] * col(1.0, 0.4, 0.1) * 0.5
    img = warp(img, z, W / 2, 1100, W / 2, 1100)
    g = img.mean(2, keepdims=True)
    return img * 0.6 + g * 0.4

def void_bg(t):
    if "void" not in G:
        img = np.zeros((H, W, 3), F32)
        n = fbm(H, W, 501, 7, 2)
        img += smooth((n - 0.5) / 0.5)[..., None] * col(0.12, 0.03, 0.18)
        rng = np.random.default_rng(8)
        st = np.zeros((H, W), F32)
        st[rng.integers(0, H, 1500), rng.integers(0, W, 1500)] = rng.random(1500) ** 3 * 3
        img += (blur(st, 0.8) * 3)[..., None] * col(0.8, 0.8, 1.0)
        G["void"] = img
    return G["void"]

def pull_frame(t):
    p = seg(t, T_PULL, T_BLACK - 0.1)
    s = math.exp(math.log(0.075) * eout(p, 2.4))
    scene = ruins_frame(T_PULL)
    out = void_bg(t).copy()
    il, ia, itop = G["island"]
    cx, cy = W / 2, 980
    # scene placed at scale s; island top aligned with scene ground (y=1480 of scene)
    gy = cy + (1480 - 960) * s
    iscale = (W * s * 1.15) / 1240
    if iscale > 0.01:
        ilw = warp(il, iscale, 700, itop, cx, gy, size=(W, H))
        iaw = warp(ia, iscale, 700, itop, cx, gy, size=(W, H))
        out = out * (1 - iaw[..., None]) + ilw * iaw[..., None]
    sw = warp(scene, s, W / 2, 960, cx, cy, size=(W, H))
    ones = np.ones((H, W), F32)
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    u = (xx - W / 2) / W
    v = (yy - 960) / H
    capm = np.clip((v - (0.05 + 1.0 * u * u * 1.2)) * 30, 0, 1) * np.clip((0.5 - np.abs(u)) * 30, 0, 1) * (v < 0.5)
    sky_k = smooth((1 - s) / 0.6)
    mask = ones * (1 - sky_k) + capm * sky_k
    mw = warp(mask, s, W / 2, 960, cx, cy, size=(W, H))
    out = out * (1 - mw[..., None]) + sw * mw[..., None]
    # tiny glow of the world
    gl = np.exp(-(((xx - cx) / (W * s * 0.6 + 2)) ** 2 + ((yy - gy) / (W * s * 0.2 + 2)) ** 2))
    out += gl[..., None] * col(0.5, 0.18, 0.08) * 0.3 * sky_k
    out *= 1 - seg(t, T_BLACK - 0.25, T_BLACK)
    return out

# ------------------------------------------------------------------ logo
def logo_frame(t):
    L = G["logo"]
    img = np.zeros((H, W, 3), F32)
    if t < T_LOGO:
        return img
    m = L["m"]
    x0, x1 = L["x0"], L["x1"]
    p = seg(t, T_LOGO + 0.05, T_LOGO + 1.0)
    front = x0 - 60 + (x1 - x0 + 160) * eout(p, 2)
    xx = np.arange(W, dtype=F32)[None, :]
    reveal = np.clip((front - xx) / 40, 0, 1)
    heat = np.exp(-((front - xx) / 70) ** 2) + 0.6 * np.exp(-np.clip(front - xx, 0, None) / 350) * (front > xx)
    heat = heat * (1 - seg(t, T_LOGO + 1.0, T_LOGO + 2.0) * 0.85)
    fh = math.exp(-max(0, t - T_FINAL) * 3.5) * (t >= T_FINAL)
    heat = heat + fh * 0.9
    ma = m * reveal
    met = L["metal"] * (1 - heat[..., None] * 0.6) + heat[..., None] * col(2.2, 0.8, 0.2)
    img = met * ma[..., None]
    img += blur(ma * heat, 10)[..., None] * col(1.2, 0.4, 0.1) * 0.9
    img += blur(ma, 30)[..., None] * col(0.18, 0.06, 0.30) * 0.6
    # sparks at front
    if p < 1:
        rng = np.random.default_rng(int(t * 30))
        lay = np.zeros((H, W), F32)
        n = 50
        px = front + rng.normal(0, 10, n); py = 900 + rng.normal(0, 60, n)
        ok = (px > 0) & (px < W)
        np.add.at(lay, (py[ok].astype(int), px[ok].astype(int)), 10)
        img += (blur(lay, 1) + blur(lay, 5))[..., None] * col(1.5, 0.7, 0.2)
    # subtitles
    k1 = smooth(seg(t, T_SUB1, T_SUB1 + 0.5))
    if k1 > 0:
        img += L["s1"][..., None] * col(0.75, 0.75, 0.82) * k1
    k2 = smooth(seg(t, T_SUB2, T_SUB2 + 0.35))
    if k2 > 0:
        s2 = L["s2"]
        img += s2[..., None] * col(1.0, 0.92, 0.85) * k2 + blur(s2, 10)[..., None] * col(0.8, 0.25, 0.9) * k2 * 0.8
    # final hit
    if t >= T_FINAL:
        q = t - T_FINAL
        yy, xxg = np.mgrid[0:H, 0:W].astype(F32)
        d = np.sqrt((xxg - W / 2) ** 2 + (yy - 900) ** 2)
        R = 1400 * eout(min(1, q / 0.7), 2)
        img += (np.exp(-((d - R) / 20) ** 2) * math.exp(-q * 3))[..., None] * col(1.0, 0.55, 0.25)
        img += col(1.0, 0.85, 0.8) * math.exp(-q * 14) * 0.9
        z = 1 + 0.05 * math.exp(-q * 8)
        sx, sy = shake(t, 18 * math.exp(-q * 6), 999, 15)
        img = warp(img, z, W / 2, 900, W / 2 + sx, 900 + sy)
        rng = np.random.default_rng(77)
        n = 160
        ang = rng.uniform(0, 6.283, n); sp = rng.uniform(300, 1500, n)
        px = W / 2 + np.cos(ang) * sp * q * rng.uniform(0.3, 1, n)
        py = 900 + np.sin(ang) * sp * q * 0.5 + 900 * q * q
        lay = np.zeros((H, W), F32)
        ok = (px > 0) & (px < W) & (py > 0) & (py < H)
        np.add.at(lay, (py[ok].astype(int), px[ok].astype(int)), 8 * math.exp(-q * 2))
        img += (blur(lay, 1) + blur(lay, 5) * 0.7)[..., None] * col(1.6, 0.7, 0.2)
    e = particles(70, 91, t, W, H, (-10, 10), (-50, -20), 1.0)
    img += e[..., None] * col(1.0, 0.4, 0.1) * 0.25 * seg(t, T_LOGO, T_LOGO + 1)
    return img

# ------------------------------------------------------------------ grade + text
def grade(img, t, seed):
    img = np.maximum(img, 0)
    br = np.clip(img - 0.5, 0, None)
    img = img + blur(br, 14) * 0.55 + blur(br, 60) * 0.45
    img = 1 - np.exp(-img * 1.55)
    lum = img.mean(2, keepdims=True)
    img = img + (1 - lum) ** 4 * col(0.010, 0.0, 0.022) * (t < T_BLACK)
    img = img * G["vig"]
    # chromatic aberration
    img[..., 0] = warp(img[..., 0], 1.004, W / 2, H / 2)
    img[..., 2] = warp(img[..., 2], 0.996, W / 2, H / 2)
    rng = np.random.default_rng(seed)
    gr = rng.normal(0, 1, (H // 2, W // 2)).astype(F32)
    gr = cv2.resize(gr, (W, H), interpolation=cv2.INTER_LINEAR)
    img = img + gr[..., None] * 0.016 * (0.4 + 0.6 * (1 - lum))
    return np.clip(img, 0, 1)

def hook_text(img, t):
    a = seg(t, T_HIT[2] + 0.12, T_HIT[2] + 0.25) * (1 - seg(t, 2.15, 2.25))
    if a <= 0:
        return img
    m = G["txt_hook"]
    lay = m[..., None] * col(0.96, 0.94, 1.0) + blur(m, 8)[..., None] * col(0.5, 0.2, 0.9) * 0.6
    img = img * (1 - m[..., None] * a) + lay * a
    gl = 0.0
    if t < T_HIT[2] + 0.35 or 1.78 < t < 1.86:
        gl = 0.6
    return glitch(img, t, gl, int(t * 1000)) if gl else img

# ------------------------------------------------------------------ master
def frame(fi):
    t = fi / FPS
    if t < T_VISTA:
        img = hook_frame(t)
    elif t < T_BUST:
        img = vista_frame(t)
    elif t < T_MONT:
        img = bust_frame(t)
    elif t < T_RUINS:
        img = montage_frame(t)
    elif t < T_PULL:
        img = ruins_frame(t)
    elif t < T_BLACK:
        img = pull_frame(t)
    else:
        img = logo_frame(t)
    # freeze glitch
    if T_FREEZE <= t < T_FREEZE + 0.1:
        img = glitch(img, t, 0.7, fi)
    out = grade(img, t, fi)
    if t < 2.3:
        out = hook_text(out, t)
    return (out * 255 + 0.5).astype(np.uint8)
