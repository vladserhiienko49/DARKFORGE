"""Procedural painters for the Embers of the Spire scenes. All return world.PL layers (BGRA uint8)."""
import numpy as np, cv2
from gfx import F, fbm, hexc
from world import PL

def cvs(wm, hm, A):
    h, w = int(hm * A), int(wm * A)
    return np.zeros((h, w, 3), F), np.zeros((h, w), F)

def pack(img, a):
    return np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.clip(a * 255, 0, 255).astype(np.uint8)])

def haze(img, col, amt):
    return img * (1 - amt) + np.asarray(col, F) * amt

def fillm(img, a, mask, col):
    m = mask > 0
    if np.ndim(col) == 1 or np.asarray(col).ndim == 1:
        img[m] = np.asarray(col, F)
    else:
        img[m] = col[m]
    a[m] = 1.0

def vgrad(h, w, top, bot):
    t = np.linspace(0, 1, h, dtype=F)[:, None, None]
    return np.asarray(top, F) * (1 - t) + np.asarray(bot, F) * t + np.zeros((h, w, 3), F)

def grunge(h, w, seed, amp=0.3, base=8):
    return (1 - amp + 2 * amp * fbm(h, w, seed, base, 5))[..., None]

def radial(h, w, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    return np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))

# ------------------------------------------------------------------ crypt
def brick_tile(wm, hm, A, base, seed, bw=0.46, bh=0.21, mortar=0.022, var=0.22):
    n = max(2, int(round(wm / bw))); twm = n * bw
    h, w = int(hm * A), int(twm * A)
    yy, xx = np.mgrid[0:h, 0:w].astype(F) / A
    row = (yy // bh).astype(int); off = (row % 2) * bw / 2; xo = xx + off
    col = ((xo // bw).astype(int)) % n
    fx = xo % bw; fy = yy % bh
    rng = np.random.default_rng(seed); rv = rng.random((row.max() + 2, n + 1))
    tone = rv[row, col]
    c = np.asarray(base, F) * (1 - var + 2 * var * tone)[..., None]
    edge = np.minimum(np.minimum(fx, bw - fx), np.minimum(fy, bh - fy))
    c = np.where((edge < mortar)[..., None], c * 0.32, c)
    c = np.where(((fy > bh - 0.04) & (edge >= mortar))[..., None], c * 1.22, c)
    c = np.where(((fy < 0.04) & (edge >= mortar))[..., None], c * 0.78, c)
    return c

def crypt_wall(wm, hm, A, seed, base='#343236', dark=1.0, Z=16, arches=True, name='wall'):
    bw = 0.46; n = int(6.9 / bw)
    tile = brick_tile(6.9, hm, A, hexc(base) * dark, seed)
    reps = int(np.ceil(wm / (n * bw)))
    img = np.tile(tile, (1, reps, 1))[:, :int(wm * A)]
    h, w = img.shape[:2]
    img *= grunge(h, w, seed + 1, 0.30, 7)
    st = cv2.blur(fbm(h, w, seed + 2, 40, 3), (1, max(3, h // 5)))
    img *= (0.7 + 0.5 * st)[..., None]
    a = np.ones((h, w), F)
    if arches:
        gap = 6.9
        for i in range(int(wm / gap)):
            cx = (i + 0.5) * gap * A; aw = 3.0 * A; top = 1.1 * A; bot = h
            m = np.zeros((h, w), np.uint8)
            cv2.rectangle(m, (int(cx - aw / 2), int(top + aw / 2)), (int(cx + aw / 2), bot), 1, -1)
            cv2.ellipse(m, (int(cx), int(top + aw / 2)), (int(aw / 2), int(aw / 2)), 0, 180, 360, 1, -1)
            fr = cv2.dilate(m, np.ones((int(0.28 * A) | 1, int(0.28 * A) | 1), np.uint8))
            img[(fr > 0) & (m == 0)] = hexc('#514b45') * dark * (0.8 + 0.3 * fbm(h, w, seed + 5, 30, 3))[(fr > 0) & (m == 0)][..., None]
            inner = vgrad(h, w, hexc('#0a0a0e'), hexc('#18171c')) * (0.8 + 0.5 * fbm(h, w, seed + 7, 20, 3))[..., None]
            img[m > 0] = inner[m > 0]
    return img, a

def column(wm, hm, A, seed, lightx=-0.6, base='#514b45', dark=1.0):
    h, w = int(hm * A), int(wm * A)
    img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F)
    cx = w / 2; sw = 0.82 * A * 0.5   # shaft half width
    xs = (np.arange(w, dtype=F) - cx) / sw
    u = np.clip(xs, -1, 1); inside = np.abs(xs) <= 1
    nz = np.sqrt(np.clip(1 - u * u, 0, 1)); sh = 0.18 + 0.95 * np.clip(u * lightx * -1 + nz * 0.55, 0, 1)
    shaft = np.asarray(hexc(base) * dark, F)[None, None, :] * sh[None, :, None] * np.ones((h, 1, 1), F)
    y0, y1 = int(0.45 * A), int(h - 0.55 * A)
    m = np.zeros((h, w), bool); m[y0:y1, :] = inside[None, :]
    img[m] = shaft[m]; a[m] = 1
    # block seams
    for yy in np.arange(y0, y1, int(0.62 * A)):
        img[yy:yy + 2, :][m[yy:yy + 2, :]] *= 0.55
    # base + capital (wider blocks)
    for (ya, yb, k) in ((0, y0, 1.35), (y1, h, 1.3)):
        wid = int(sw * k)
        m2 = np.zeros((h, w), bool); m2[ya:yb, int(cx - wid):int(cx + wid)] = True
        xs2 = (np.arange(w, dtype=F) - cx) / wid; sh2 = 0.30 + 0.80 * np.clip(1 - np.abs(xs2 + 0.35) ** 1.5, 0, 1)
        blk = np.asarray(hexc(base) * dark * 0.85, F)[None, None, :] * sh2[None, :, None] * np.ones((h, 1, 1), F)
        img[m2] = blk[m2]; a[m2] = 1
    img *= grunge(h, w, seed, 0.28, 9)
    img[a > 0] = np.clip(img[a > 0], 0, 255)
    return img, a

def altar(A=240):
    wm, hm = 15.0, 5.6
    h, w = int(hm * A), int(wm * A); cx = w // 2; gy = h - int(0.1 * A)
    img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F); lm = np.zeros((h, w), F)
    def cyl(xc, y_bot, wd, ht, col, k=1.0, seed=1):
        x0, x1, y0, y1 = int(xc - wd * A / 2), int(xc + wd * A / 2), int(y_bot - ht * A), int(y_bot)
        u = np.linspace(-1, 1, x1 - x0, dtype=F); sh = 0.25 + 0.9 * np.clip(-u * 0.6 + np.sqrt(1 - u * u) * 0.6, 0, 1)
        blk = np.asarray(col, F)[None, None, :] * sh[None, :, None] * np.ones((y1 - y0, 1, 1), F)
        blk *= grunge(y1 - y0, x1 - x0, seed, 0.3, 6)
        img[y0:y1, x0:x1] = blk; a[y0:y1, x0:x1] = 1
        # top lip
        img[y0:y0 + 3, x0:x1] *= 1.5
    stone, dk = hexc('#514b45'), hexc('#242226')
    cyl(cx, gy, 7.2, 0.45, dk * 1.3, seed=1); cyl(cx, gy - 0.45 * A, 5.8, 0.4, stone * 0.85, seed=2); cyl(cx, gy - 0.85 * A, 4.2, 0.35, stone * 0.7, seed=3)
    # stele
    sx0, sx1, sy0, sy1 = int(cx - 0.75 * A), int(cx + 0.75 * A), int(gy - 3.75 * A), int(gy - 1.2 * A)
    st = np.asarray(hexc('#1a191e'), F) * grunge(sy1 - sy0, sx1 - sx0, 4, 0.3, 8)
    st *= (0.7 + 0.5 * np.linspace(0, 1, sx1 - sx0, dtype=F)[None, :, None] * 0 + 0.3)  # flat
    img[sy0:sy1, sx0:sx1] = st; a[sy0:sy1, sx0:sx1] = 1
    cv2.fillPoly(img, [np.array([[sx0 - 8, sy0], [sx1 + 8, sy0], [cx, sy0 - int(0.9 * A)]], np.int32)], tuple(float(x) for x in hexc('#2c2a30')))
    cv2.fillPoly(a, [np.array([[sx0 - 8, sy0], [sx1 + 8, sy0], [cx, sy0 - int(0.9 * A)]], np.int32)], 1.0)
    cv2.rectangle(img, (sx0 - 6, sy0 - 4), (sx1 + 6, sy0 + int(0.2 * A)), tuple(float(x) for x in hexc('#34323a')), -1)
    # runes (emissive amber)
    rune = np.array([110, 200, 255], F)
    for k in range(5):
        y = int(gy - 1.5 * A - k * 0.5 * A); ww = int((0.9 - (k % 2) * 0.35) * A * 0.5)
        cv2.rectangle(img, (cx - ww, y), (cx + ww, y + 5), tuple(float(x) for x in rune), -1)
        lm[y - 6:y + 11, cx - ww - 6:cx + ww + 6] = 1.0
    cv2.rectangle(img, (cx - 4, int(gy - 3.4 * A)), (cx + 4, int(gy - 1.4 * A)), tuple(float(x) for x in rune), -1)
    lm[int(gy - 3.4 * A):int(gy - 1.4 * A), cx - 12:cx + 12] = 1
    # side pedestals for bracelets
    for sgn in (-1, 1):
        px = cx + sgn * 2.4 * A
        cyl(px, gy - 0.0 * A, 1.0, 1.15, stone * 0.9, seed=7 + sgn); cyl(px, gy - 1.15 * A, 1.1, 0.12, dk * 1.4, seed=9 + sgn)
    # rune stones + braziers further out
    for sgn in (-1, 1):
        rx = cx + sgn * 5.0 * A
        x0, x1 = int(rx - 0.35 * A), int(rx + 0.35 * A); y0, y1 = int(gy - 1.8 * A), int(gy)
        img[y0:y1, x0:x1] = np.asarray(dk * 1.1, F) * grunge(y1 - y0, x1 - x0, 11 + sgn, 0.3, 6); a[y0:y1, x0:x1] = 1
        cv2.rectangle(img, (int(rx - 4), int(gy - 1.4 * A)), (int(rx + 4), int(gy - 0.9 * A)), tuple(float(x) for x in rune), -1)
        lm[int(gy - 1.5 * A):int(gy - 0.8 * A), x0 - 10:x1 + 10] = 1
        bx = cx + sgn * 3.6 * A
        cyl(bx, gy, 0.5, 0.9, hexc('#2a2b2e'), seed=15 + sgn)
        cv2.ellipse(img, (int(bx), int(gy - 0.92 * A)), (int(0.22 * A), 8), 0, 0, 360, (40.0, 110.0, 255.0), -1)
    # lightmask: everything on altar reacts a little to flicker
    lm = np.maximum(lm, 0.15 * a)
    return img, a, lm

def stone_floor(wm, dm, A, seed, base='#292a2d', warm=(0, 0, 0), Z=4.0):
    """horizontal band, top edge = ground line, rows get taller toward the bottom."""
    h, w = int(dm * A), int(wm * A)
    img = np.zeros((h, w, 3), F)
    rng = np.random.default_rng(seed)
    y = 0.0; rowh = 0.16; ys = []
    while y < dm:
        ys.append((y, min(dm, y + rowh))); y += rowh; rowh *= 1.22
    for ri, (y0, y1) in enumerate(ys):
        sw = (y1 - y0) * 2.6; x = -rng.random() * sw
        while x < wm:
            ww = sw * (0.7 + 0.6 * rng.random())
            col = hexc(base) * (0.8 + 0.45 * rng.random())
            xa, xb, ya, yb = int(x * A), int((x + ww) * A), int(y0 * A), int(y1 * A)
            xa2, xb2 = max(xa, 0), min(xb, w)
            if xb2 > xa2:
                img[ya:yb, xa2:xb2] = col
                img[ya:ya + 2, xa2:xb2] *= 1.5
                if xb <= w: img[ya:yb, max(xb - 2, 0):xb] *= 0.4
            x += ww
        img[int(y0 * A):int(y0 * A) + 3] *= 0.45
    img *= grunge(h, w, seed + 1, 0.28, 10)
    fade = np.linspace(1.0, 0.35, h, dtype=F)[:, None, None]
    img = img * fade
    a = np.ones((h, w), F)
    return img, a

def corridor_ribs(wm, hm, A, seed, base='#3a373d', Z=2.4):
    """foreground pointed arch frames (alpha band), pass frame as wipes."""
    h, w = int(hm * A), int(wm * A)
    img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F)
    return img, a

def torch_bracket(img, a, x, y, A):
    """draw bracket (wood box 0.24x1.15) with base at (x,y) px."""
    wd, ht = int(0.24 * A), int(1.15 * A)
    img[y - ht:y, x - wd // 2:x + wd // 2] = hexc('#34251b'); a[y - ht:y, x - wd // 2:x + wd // 2] = 1
    img[y - ht:y - ht + 4, x - wd // 2 - 3:x + wd // 2 + 3] = hexc('#1a1410')

# ------------------------------------------------------------------ outdoors
def sky_layer(seed=1, top='#0a0c1a', mid='#2a2440', hor='#8a5a58', Z=400.0):
    wm, hm, A = 700.0, 500.0, 2.6
    h, w = int(hm * A), int(wm * A)
    t = np.linspace(0, 1, h, dtype=F)[:, None, None]
    stops = [(0.0, hexc(top)), (0.36, hexc(mid)), (0.62, hexc(hor)), (1.0, hexc(hor) * 0.6)]
    img = np.zeros((h, w, 3), F)
    tt = t[:, :, 0]
    for (t0, c0), (t1, c1) in zip(stops[:-1], stops[1:]):
        m_ = ((tt >= t0) & (tt <= t1))[..., None]
        img = np.where(m_, c0 * (1 - (t - t0) / (t1 - t0)) + c1 * ((t - t0) / (t1 - t0)), img)
    img = img + np.zeros((h, w, 3), F)
    cl = cv2.resize(fbm(40, 120, seed, 4, 4), (w, h), interpolation=cv2.INTER_CUBIC)
    band = np.exp(-((np.linspace(0, 1, h, dtype=F)[:, None] - 0.5) / 0.14) ** 2)
    img += (cl[..., None] - 0.45) * 55 * band[..., None] * np.array([0.8, 0.7, 1.0], F)
    rng = np.random.default_rng(seed)
    for _ in range(260):
        x, y = rng.integers(0, w), rng.integers(0, int(h * 0.45))
        img[y, x] += rng.uniform(40, 150)
    al = np.ones((h, w), F); al[int(h * 0.62):] = 0
    return PL(pack(img, al), A, -wm / 2, hm * 0.62, Z, name='sky')

def ridge(wm, hm, A, seed, col, hgt, rough=0.6, base_y=None, snow=False):
    h, w = int(hm * A), int(wm * A)
    xs = np.linspace(0, 1, w)
    n = sum(fbm(1, w, seed + k, 3 * 2 ** k, 1)[0] * (0.55 ** k) for k in range(5))
    n = (n - n.min()) / (n.max() - n.min())
    top = (1 - (0.35 + 0.65 * n) * hgt) * h
    img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F)
    yy = np.arange(h)[:, None]
    m = yy >= top[None, :]
    g = np.linspace(1.15, 0.55, h, dtype=F)[:, None, None]
    img[:] = np.asarray(col, F) * g
    a[:] = m
    return img, a

def mountain(Z=130.0, seed=5, shift=30.0):
    """Black Mountain silhouette (right side), returns layer + summit world coords for the Eye."""
    wm, hm, A = 210.0, 70.0, 14.0
    h, w = int(hm * A), int(wm * A)
    img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F)
    xs = np.linspace(-1, 1, w)
    prof = np.exp(-np.abs(xs) ** 0.95 * 2.5)
    nz = sum(fbm(1, w, seed + k, 4 * 2 ** k, 1)[0] * (0.5 ** k) for k in range(5)); nz = (nz - nz.min()) / (nz.max() - nz.min())
    jag = fbm(1, w, seed + 40, 60, 3)[0] - 0.5
    topy = (1 - np.clip(0.05 + prof * 0.8 + (nz - 0.5) * 0.20 * (0.3 + prof) + jag * 0.07 * (0.2 + prof), 0, 0.97)) * h
    crown = np.exp(-np.abs(xs - 0.02) * 60) * 0.03 * h
    topy -= crown
    yy = np.arange(h)[:, None]
    m = yy >= topy[None, :]
    g = np.linspace(0.9, 0.45, h, dtype=F)[:, None, None]
    img[:] = hexc('#0e0b16') * g * (0.8 + 0.4 * fbm(h, w, seed + 9, 12, 4))[..., None]; a[:] = m
    lo = int(w * 0.40); hi = int(w * 0.60); sx = float(lo + np.argmin(topy[lo:hi])); sy = float(topy[int(sx)])
    return PL(pack(img, a), A, -wm / 2 + shift, hm, Z, name='mountain'), (-wm / 2 + shift + sx / A, hm - sy / A)

def hills(seed, Z, col, hgt=0.7, wm=260.0, hm=22.0, A=12.0, name='hills', haze_col=None, amt=0.0):
    img, a = ridge(wm, hm, A, seed, col, hgt)
    if amt: img = haze(img, haze_col, amt)
    return PL(pack(img, a), A, -wm / 2, hm * 0.78, Z, name=name)

def pine(img, a, x, base_y, hgt, wid, col, rng):
    # trunk + stacked triangles
    n = rng.integers(5, 8)
    for i in range(n):
        t = i / n
        yb = base_y - hgt * (0.12 + 0.8 * t * 0.9); w_ = wid * (1.0 - t * 0.85)
        yt = yb - hgt * 0.22
        pts = np.array([[x - w_, yb], [x + w_, yb], [x + rng.uniform(-2, 2), yt]], np.int32)
        cv2.fillPoly(img, [pts], tuple(float(c) for c in col)); cv2.fillPoly(a, [pts], 1.0)
    cv2.rectangle(img, (int(x - wid * 0.07), int(base_y - hgt * 0.2)), (int(x + wid * 0.07), int(base_y)), tuple(float(c) for c in col), -1)
    cv2.rectangle(a, (int(x - wid * 0.07), int(base_y - hgt * 0.2)), (int(x + wid * 0.07), int(base_y)), 1.0, -1)

def dead_tree(img, a, x, base_y, hgt, col, rng, depth=0, ang=-90.0, th=None, L=None):
    th = th if th is not None else hgt * 0.035; L = L if L is not None else hgt * 0.42
    x2 = x + np.cos(np.radians(ang)) * L; y2 = base_y + np.sin(np.radians(ang)) * L
    cv2.line(img, (int(x), int(base_y)), (int(x2), int(y2)), tuple(float(c) for c in col), max(1, int(th)), cv2.LINE_AA)
    cv2.line(a, (int(x), int(base_y)), (int(x2), int(y2)), 1.0, max(1, int(th)), cv2.LINE_AA)
    if depth < 5 and L > 8:
        for s_ in (-1, 1):
            if rng.random() < 0.85:
                dead_tree(img, a, x2, y2, hgt, col, rng, depth + 1, ang + s_ * rng.uniform(18, 42), th * 0.68, L * rng.uniform(0.62, 0.78))

def forest_layer(seed, Z, wm, hm, A, col, count, hmin, hmax, dead=0.0, amt=0.0, hcol=None, name='forest', ybase=None):
    h, w = int(hm * A), int(wm * A)
    img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F); rng = np.random.default_rng(seed)
    base = h - 2 if ybase is None else ybase
    for i in range(count):
        x = rng.uniform(0, w); hg = rng.uniform(hmin, hmax) * A
        if rng.random() < dead: dead_tree(img, a, x, base, hg, col, rng)
        else: pine(img, a, x, base, hg, hg * 0.22, col, rng)
    img = haze(img, hcol, amt) if amt else img
    return PL(pack(img, a), A, -wm / 2, hm, Z, name=name)

def houses(seed, Z, wm=120.0, hm=14.0, A=16.0):
    h, w = int(hm * A), int(wm * A); img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F); lm = np.zeros((h, w), F)
    rng = np.random.default_rng(seed); x = 3.0
    while x < wm - 8:
        bw = rng.uniform(5, 9); bh = rng.uniform(3, 5); rh = rng.uniform(2.5, 4)
        x0, x1, y1 = int(x * A), int((x + bw) * A), h - 2
        pts = np.array([[x0, y1 - bh * A], [x1, y1 - bh * A], [(x0 + x1) / 2, y1 - (bh + rh) * A]], np.int32)
        cv2.rectangle(img, (x0, int(y1 - bh * A)), (x1, y1), (40, 36, 34), -1); cv2.rectangle(a, (x0, int(y1 - bh * A)), (x1, y1), 1.0, -1)
        cv2.fillPoly(img, [pts], (28, 26, 26)); cv2.fillPoly(a, [pts], 1.0)
        for wx in (x + bw * 0.3, x + bw * 0.65):
            if rng.random() < 0.7:
                c0 = (int(wx * A), int(y1 - bh * 0.6 * A)); cv2.rectangle(img, (c0[0] - 5, c0[1] - 6), (c0[0] + 5, c0[1] + 6), (90, 170, 255), -1)
                cv2.circle(lm, c0, 18, 1.0, -1)
        x += bw + rng.uniform(4, 14)
    lm = cv2.GaussianBlur(lm, (0, 0), 8)
    return PL(pack(img, a), A, -wm / 2, hm, Z, lm=(np.clip(lm, 0, 1) * 255).astype(np.uint8), name='village')

def ground_band(wm, dm, A, seed, col='#1d1f1a', road='#3a3228', Z=4.0, road_w=0.75):
    """outdoor ground strip under the characters: grass edge + dirt road with ruts."""
    h, w = int(dm * A), int(wm * A)
    t = np.linspace(0, 1, h, dtype=F)[:, None]
    img = np.zeros((h, w, 3), F)
    n = fbm(h, w, seed, 14, 5)
    gcol = hexc(col)[None, None, :] * (0.7 + 0.7 * n)[..., None]
    rcol = hexc(road)[None, None, :] * (0.65 + 0.8 * fbm(h, w, seed + 1, 30, 5))[..., None]
    mask = (t < road_w).astype(F)[..., None]
    edge = cv2.GaussianBlur((t < road_w).astype(F) * np.ones((1, w), F), (0, 0), 3.0)[..., None]
    img = rcol * edge + gcol * (1 - edge)
    rut = np.exp(-((t - 0.3) / 0.05) ** 2) + np.exp(-((t - 0.55) / 0.05) ** 2)
    img *= (1 - 0.25 * rut * (t < road_w))[..., None]
    img *= np.linspace(1.0, 0.35, h, dtype=F)[:, None, None]
    rng = np.random.default_rng(seed)
    for _ in range(int(wm * 14)):          # pebbles / grass tufts
        x, y = int(rng.uniform(0, w)), int(rng.uniform(2, h - 2))
        cv2.circle(img, (x, y), int(rng.integers(1, 4)), tuple(float(c) for c in (img[y, x] * rng.uniform(0.6, 1.4))), -1)
    return PL(pack(img, np.ones((h, w), F)), A, -wm / 2, 0.0, Z, name='ground')

def lamp_post(img, a, x, base_y, A, lantern_on=False):
    """Orest-style post: 2.8m wood post, crossbeam, iron lantern. coordinates px."""
    cv2.rectangle(img, (int(x - 0.09 * A), int(base_y - 2.8 * A)), (int(x + 0.09 * A), int(base_y)), (30, 52, 74), -1)
    cv2.rectangle(a, (int(x - 0.09 * A), int(base_y - 2.8 * A)), (int(x + 0.09 * A), int(base_y)), 1.0, -1)
    cv2.rectangle(img, (int(x - 0.05 * A), int(base_y - 2.78 * A)), (int(x + 0.8 * A), int(base_y - 2.66 * A)), (30, 52, 74), -1)
    cv2.rectangle(a, (int(x - 0.05 * A), int(base_y - 2.78 * A)), (int(x + 0.8 * A), int(base_y - 2.66 * A)), 1.0, -1)
    lx = x + 0.65 * A
    pts = np.array([[lx - 0.18 * A, base_y - 2.52 * A], [lx + 0.18 * A, base_y - 2.52 * A], [lx, base_y - 2.8 * A]], np.int32)
    cv2.fillPoly(img, [pts], (34, 34, 38)); cv2.fillPoly(a, [pts], 1.0)
    cv2.rectangle(img, (int(lx - 0.13 * A), int(base_y - 2.52 * A)), (int(lx + 0.13 * A), int(base_y - 2.18 * A)), (40, 80, 120) if not lantern_on else (110, 190, 255), -1)
    cv2.rectangle(a, (int(lx - 0.13 * A), int(base_y - 2.52 * A)), (int(lx + 0.13 * A), int(base_y - 2.18 * A)), 1.0, -1)
    return (lx / A, 2.35)

def graves(seed, Z, wm, hm, A, col, count, amt=0.0, hcol=None, name='graves', ybase=None):
    h, w = int(hm * A), int(wm * A); img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F); rng = np.random.default_rng(seed)
    base = h - 2 if ybase is None else ybase
    for i in range(count):
        x = rng.uniform(0, w); gh = rng.uniform(0.7, 1.9) * A; kind = rng.integers(0, 3); c = tuple(float(v) for v in np.asarray(col, F) * rng.uniform(0.8, 1.2))
        tilt = rng.uniform(-0.12, 0.12)
        if kind == 0:   # cross
            cv2.line(img, (int(x), int(base)), (int(x + tilt * gh), int(base - gh)), c, int(0.11 * A)); cv2.line(a, (int(x), int(base)), (int(x + tilt * gh), int(base - gh)), 1.0, int(0.11 * A))
            yc = int(base - gh * 0.72)
            cv2.line(img, (int(x - 0.38 * A), yc), (int(x + 0.38 * A), yc), c, int(0.1 * A)); cv2.line(a, (int(x - 0.38 * A), yc), (int(x + 0.38 * A), yc), 1.0, int(0.1 * A))
        elif kind == 1:  # headstone
            w_ = 0.55 * A
            pts = np.array([[x - w_ / 2, base], [x - w_ / 2, base - gh * 0.8], [x, base - gh], [x + w_ / 2, base - gh * 0.8], [x + w_ / 2, base]], np.int32)
            cv2.fillPoly(img, [pts], c); cv2.fillPoly(a, [pts], 1.0)
        else:           # mound + slab
            cv2.ellipse(img, (int(x), int(base)), (int(0.9 * A), int(0.25 * A)), 0, 180, 360, c, -1); cv2.ellipse(a, (int(x), int(base)), (int(0.9 * A), int(0.25 * A)), 0, 180, 360, 1.0, -1)
    img *= grunge(h, w, seed, 0.25, 12)
    if amt: img = haze(img, hcol, amt)
    return PL(pack(img, a), A, -wm / 2, hm, Z, name=name)

def fg_grass(seed, Z, wm, hm, A, col, count, blur=4.0):
    h, w = int(hm * A), int(wm * A); img = np.zeros((h, w, 3), F); a = np.zeros((h, w), F); rng = np.random.default_rng(seed)
    for i in range(count):
        x = rng.uniform(0, w); hg = rng.uniform(0.25, 1.0) * hm * A; lean = rng.uniform(-0.25, 0.25); wd = rng.uniform(3, 7)
        pts = np.array([[x - wd, h], [x + wd, h], [x + lean * hg, h - hg]], np.int32)
        cv2.fillPoly(img, [pts], tuple(float(c) for c in col)); cv2.fillPoly(a, [pts], 1.0)
    return PL(pack(img, a), A, -wm / 2, hm, Z, blur=blur, name='fg_grass')


def sky_screen(top='#080a18', mid='#2a2346', hor='#b4685c', seed=2):
    from world import W, H
    t = (np.arange(H, dtype=F) / (H / 2))[:, None, None]
    t = np.clip(t, 0, 1.0)
    img = np.where(t < 0.55, hexc(top) * (1 - t / 0.55) + hexc(mid) * (t / 0.55), hexc(mid) * (1 - (t - 0.55) / 0.45) + hexc(hor) * ((t - 0.55) / 0.45)) + np.zeros((H, W, 3), F)
    cl = cv2.resize(fbm(24, 72, seed, 4, 4), (W, H), interpolation=cv2.INTER_CUBIC)
    band = np.exp(-((np.arange(H, dtype=F)[:, None] - H * 0.40) / (H * 0.10)) ** 2)
    img += (cl[..., None] - 0.45) * 60 * band[..., None] * np.array([0.8, 0.7, 1.0], F)
    rng = np.random.default_rng(seed)
    for _ in range(320):
        x, y = rng.integers(0, W), rng.integers(0, int(H * 0.36))
        img[y, x] += rng.uniform(40, 160)
    img[int(H / 2):] = hexc(hor) * 0.6
    return img
