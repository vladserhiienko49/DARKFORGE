"""Тіло Леві, вигляд зі спини та руки: мальовані деталі з обʼємом, голова з затвердженого портрета."""
from functools import lru_cache

import cv2
import numpy as np

from fx import GILT, SKIN, Layer, blur, cel, hexc, inflate_normals, lut, ndot, noise, ramp_lut, smooth
from levy import rig

BLAZER = ramp_lut([(0, '#07080f'), (.35, '#161b2b'), (.6, '#2b344c'), (.8, '#4a5674'), (1, '#8a96b8')])
SHIRT = ramp_lut([(0, '#12050d'), (.35, '#3a0e24'), (.6, '#6e1b3e'), (.8, '#a33a5e'), (1, '#e58a98')])
PANTS = ramp_lut([(0, '#05050a'), (.4, '#12131d'), (.65, '#242738'), (.85, '#3d425a'), (1, '#6f7696')])
SHOE = ramp_lut([(0, '#030304'), (.5, '#140f10'), (.75, '#3a2a26'), (1, '#d8c0a8')])
LIGHT = (-.55, -.5, .66)


def _spline(pts, n=10):
    """Замкнений Catmull-Rom; точка (x, y, 1) — гострий кут."""
    p = [np.array(q[:2], np.float32) for q in pts]
    sharp = [len(q) > 2 for q in pts]
    k = len(p)
    out = []
    for i in range(k):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % k], p[(i + 2) % k]
        m1 = (c - b) if sharp[i] else (c - a) / 2
        m2 = (c - b) if sharp[(i + 1) % k] else (d - b) / 2
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append((2 * t3 - 3 * t2 + 1) * b + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * c + (t3 - t2) * m2)
    return np.array(out, np.float32)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        self.tex = noise(41, 0, 0, 2.4, 2.4, w, h) - .5
        self.tex2 = noise(43, 0, 0, 6, 1.6, w, h) - .5

    def mask(self, pts=None, raw=None):
        if raw is not None:
            return raw
        m = np.zeros((self.h, self.w), np.uint8)
        cv2.fillPoly(m, [(_spline(pts) * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
        return m.astype(np.float32) / 255

    def paint(self, m, table, R=30, lo=.18, gain=.66, grain=.14, line=.8, base_add=None, spec=0.0, steps=4):
        ys, xs = np.nonzero(m > .01)
        if len(xs) == 0:
            return m
        pad = 12
        x0, x1 = max(0, xs.min() - pad), min(self.w, xs.max() + pad)
        y0, y1 = max(0, ys.min() - pad), min(self.h, ys.max() + pad)
        sm = m[y0:y1, x0:x1]
        n = inflate_normals(sm, R)
        v = lo + gain * cel(np.clip(ndot(n, LIGHT), 0, 1), steps, .08, .65)
        v += self.tex[y0:y1, x0:x1] * grain + self.tex2[y0:y1, x0:x1] * grain * .6
        if base_add is not None:
            v = v + base_add[y0:y1, x0:x1]
        col = lut(table, v)
        if spec:
            col = col + (np.clip(ndot(n, (-.45, -.55, .7)), 0, 1) ** 30 * spec)[..., None]
        if line:
            ink = np.clip(sm - cv2.erode(sm, np.ones((5, 5), np.uint8)), 0, 1) * line
            col = col * (1 - ink[..., None]) + hexc('#0c0508') * ink[..., None]
        a = sm[..., None]
        self.rgb[y0:y1, x0:x1] = self.rgb[y0:y1, x0:x1] * (1 - a) + col * a
        self.a[y0:y1, x0:x1] = self.a[y0:y1, x0:x1] + sm * (1 - self.a[y0:y1, x0:x1])
        return m

    def stroke(self, pts, width, color, alpha=1.0):
        q = np.array(pts, np.float32)
        if len(q) > 2:
            t = np.linspace(0, len(q) - 1, len(q) * 10)
            q = np.stack([np.interp(t, np.arange(len(q)), q[:, i]) for i in (0, 1)], 1)
        pad = int(width) + 3
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - pad, 0)
        x1 = min(self.w, int(np.ceil(q[:, 0].max())) + pad)
        y1 = min(self.h, int(np.ceil(q[:, 1].max())) + pad)
        if x1 <= x0 or y1 <= y0:
            return
        q = q - [x0, y0]
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for i in range(len(q) - 1):
            f = (i + .5) / (len(q) - 1)
            cv2.line(m, tuple((q[i] * 4).astype(int)), tuple((q[i + 1] * 4).astype(int)), 255,
                     max(1, int(width * np.sin(np.pi * (.08 + .84 * f)) * 4)), cv2.LINE_8, 2)
        a = (m.astype(np.float32) / 255 * alpha)[..., None] * (self.a[y0:y1, x0:x1] > .02)[..., None]
        self.rgb[y0:y1, x0:x1] = self.rgb[y0:y1, x0:x1] * (1 - a) + hexc(color) * a

    def layer(self, anchor):
        return Layer(self.rgb * self.a[..., None], self.a.copy(), anchor)

    def straight(self, anchor):
        """Шар, у якого колір уже помножений (для складання через alpha-over)."""
        return Layer(self.rgb.copy() * (self.a > 0)[..., None] * self.a[..., None], self.a.copy(), anchor)


def _floral(c, mask, seed=5, step=46):
    """Візерунок сорочки: листя й пташині «пера» як на портреті."""
    rng = np.random.default_rng(seed)
    lay = np.zeros((c.h, c.w), np.uint8)
    for gy in range(0, c.h, step):
        for gx in range(0, c.w, step):
            x, y = gx + rng.uniform(-14, 14) + (step / 2) * (gy // step % 2), gy + rng.uniform(-14, 14)
            if not (0 <= int(x) < c.w and 0 <= int(y) < c.h) or mask[int(y), int(x)] < .5:
                continue
            a = rng.uniform(0, 6.3)
            for k in range(3):
                aa = a + k * 2.1
                ctr = (int((x + np.cos(aa) * 9) * 4), int((y + np.sin(aa) * 9) * 4))
                cv2.ellipse(lay, ctr, (44, 16), np.degrees(aa), 0, 360, 255, -1, cv2.LINE_AA, 2)
    m = lay.astype(np.float32) / 255 * mask
    c.rgb = c.rgb * (1 - m[..., None] * .6) + hexc('#d2557a') * m[..., None] * .6


def _capsule(shape, pts, radii):
    m = np.zeros(shape, np.uint8)
    for (p, q), (r0, r1) in zip(zip(pts[:-1], pts[1:]), zip(radii[:-1], radii[1:])):
        for t in np.linspace(0, 1, 26):
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            cv2.circle(m, (int(x * 4), int(y * 4)), int((r0 + (r1 - r0) * t) * 4), 255, -1, cv2.LINE_AA, 2)
    return m.astype(np.float32) / 255


# ---------- тіло: координати 1100x2300, голова зверху ----------
CX = 550


@lru_cache(maxsize=None)
def _legs(spread=0):
    c = Canvas(1100, 2300)
    for s in (-1, 1):
        x = CX + s * 4
        foot = CX + s * (112 + spread * 90)
        leg = c.mask([(x - s * 6, 1100, 1), (x + s * 184, 1100, 1), (x + s * 190, 1350), (foot + s * 76, 1640),
                      (foot + s * 66, 2010), (foot + s * 70, 2060, 1), (foot - s * 66, 2066, 1), (foot - s * 74, 1640),
                      (x + s * 2, 1310)])
        c.paint(leg, PANTS, R=75)
        c.stroke([(x + s * 86, 1200), (foot + s * 4, 1630), (foot + s * 4, 2040)], 6, '#05050a', .8)
        c.stroke([(x + s * 100, 1210), (foot + s * 16, 1630), (foot + s * 16, 2030)], 4, '#6b7292', .5)
        c.stroke([(foot - s * 62, 1650), (foot + s * 20, 1688)], 9, '#05050a', .6)
        c.stroke([(foot - s * 60, 1990), (foot + s * 30, 2012), (foot + s * 60, 1996)], 9, '#05050a', .7)
        shoe = c.mask([(foot - s * 56, 2052), (foot + s * 54, 2048), (foot + s * 128, 2104), (foot + s * 130, 2146, 1),
                       (foot - s * 60, 2150, 1), (foot - s * 70, 2100)])
        c.paint(shoe, SHOE, R=40, spec=.5)
    return c.straight((CX, 420))


@lru_cache(maxsize=None)
def _thigh(s):
    c = Canvas(600, 700)
    m = c.mask([(300 - 92, 60), (300 + 92, 60), (300 + 88, 240), (300 + 66, 460), (300 + 58, 520), (300 - 58, 520),
                (300 - 66, 460), (300 - 88, 240)])
    c.paint(m, PANTS, R=70)
    c.stroke([(300, 130), (300 + s * 6, 470)], 6, '#05050a', .7)
    return c.straight((300, 100))


@lru_cache(maxsize=None)
def _shin(s):
    c = Canvas(600, 800)
    m = c.mask([(300 - 62, 50), (300 + 62, 50), (300 + 68, 140), (300 + 58, 520, 1), (300 - 58, 520, 1), (300 - 68, 140)])
    c.paint(m, PANTS, R=50)
    c.stroke([(300, 90), (300 + s * 4, 500)], 6, '#05050a', .7)
    c.stroke([(300 - 40, 480), (300 + 20, 496), (300 + 46, 484)], 8, '#05050a', .7)
    shoe = c.mask([(300 - 56, 512), (300 + 54, 508), (300 + s * 96 + 30 * (s < 0) - 30 * (s > 0), 564),
                   (300 + s * 100, 606, 1), (300 - s * 62, 610, 1), (300 - s * 72, 560)])
    c.paint(shoe, SHOE, R=40, spec=.5)
    return c.straight((300, 90))


@lru_cache(maxsize=None)
def _torso():
    c = Canvas(1100, 2300)
    shirt = c.mask([(468, 392), (CX, 440), (632, 392), (700, 470), (690, 1150, 1), (410, 1150, 1), (400, 470)])
    c.paint(shirt, SHIRT, R=80, lo=.28)
    _floral(c, shirt)
    for y in (560, 690, 820, 950):
        c.paint(c.mask(raw=_capsule((c.h, c.w), [(CX + 3, y), (CX + 3, y + 1)], [9, 9])), PANTS, R=8, lo=.4)
    for s in (-1, 1):
        x = lambda d: CX + s * d
        half = c.mask([(x(72), 404, 1), (x(170), 424), (x(272), 468), (x(292), 560), (x(234), 700), (x(206), 920),
                       (x(228), 1120), (x(236), 1246, 1), (x(40), 1270, 1), (x(4), 900, 1), (x(40), 700), (x(66), 500)])
        c.paint(half, BLAZER, R=85)
        lap = c.mask([(x(72), 404, 1), (x(122), 452), (x(160), 560, 1), (x(122), 588, 1), (x(148), 622, 1), (x(14), 880, 1),
                      (x(40), 700), (x(62), 500)])
        c.paint(lap, BLAZER, R=14, lo=.3, line=1.0)
        col = c.mask([(x(68), 388, 1), (x(4), 446, 1), (x(62), 520, 1), (x(108), 430, 1)])
        c.paint(col, SHIRT, R=16, lo=.42)
        c.stroke([(x(196), 560), (x(150), 720), (x(178), 900)], 7, '#05070d', .7)
        c.stroke([(x(120), 960), (x(196), 990)], 9, '#05070d', .7)
    c.paint(c.mask([(CX - 172, 604, 1), (CX - 150, 578, 1), (CX - 136, 596, 1), (CX - 120, 574, 1), (CX - 108, 600, 1)]),
            SHIRT, R=8, lo=.7)
    c.stroke([(CX - 190, 610), (CX - 96, 598)], 5, '#05070d', .8)
    c.paint(c.mask(raw=_capsule((c.h, c.w), [(CX + 14, 912), (CX + 14, 913)], [15, 15])), PANTS, R=14, spec=.5)
    belt = c.mask([(CX - 190, 1140, 1), (CX + 190, 1140, 1), (CX + 188, 1180, 1), (CX - 188, 1180, 1)])
    c.a *= 1 - belt * .0
    return c.straight((CX, 420))


@lru_cache(maxsize=None)
def _upper_arm(s):
    c = Canvas(500, 700)
    m = c.mask([(250 - 46, 40), (250 + 46, 40), (250 + 78, 110), (250 + 62, 420), (250 + 50, 500), (250 - 50, 500),
                (250 - 62, 420), (250 - 74, 110)])
    c.paint(m, BLAZER, R=55)
    c.stroke([(250 - 30 * s, 180), (250 + 10 * s, 330), (250 - 20 * s, 450)], 7, '#05070d', .6)
    return c.straight((250, 90))


@lru_cache(maxsize=None)
def _forearm(s):
    c = Canvas(500, 800)
    cuff = c.mask([(250 - 36, 420), (250 + 36, 420), (250 + 33, 470), (250 - 33, 470)])
    hand = _capsule((c.h, c.w), [(250, 462), (250 - s * 4, 530)], [30, 42])
    for i, (dx, ln) in enumerate(((-27, 92), (-7, 108), (13, 104), (32, 86))):
        f = _capsule((c.h, c.w), [(250 + s * dx * .9, 540), (250 + s * dx * 1.05, 540 + ln * .6), (250 + s * dx * .8, 540 + ln)],
                     [13, 11, 8.5])
        c.paint(f, SKIN, R=12, lo=.4, gain=.5, grain=.06)
    c.paint(hand, SKIN, R=34, lo=.42, gain=.48, grain=.06)
    th = _capsule((c.h, c.w), [(250 - s * 28, 500), (250 - s * 52, 552), (250 - s * 46, 598)], [20, 15, 11])
    c.paint(th, SKIN, R=16, lo=.42, gain=.48, grain=.06)
    c.paint(cuff, SHIRT, R=20, lo=.45)
    sleeve = c.mask([(250 - 52, 50), (250 + 52, 50), (250 + 56, 130), (250 + 42, 440, 1), (250 - 42, 440, 1), (250 - 56, 130)])
    c.paint(sleeve, BLAZER, R=46)
    c.stroke([(250 - 34, 120), (250 + 20, 160)], 7, '#05070d', .6)
    return c.straight((250, 90))


@lru_cache(maxsize=None)
def _joint():
    c = Canvas(300, 300)
    c.paint(c.mask(raw=_capsule((300, 300), [(150, 150), (150, 151)], [82, 82])), BLAZER, R=80, line=0)
    return c.straight((150, 150))


def _head(params):
    params = dict(params)
    params['cut_shirt'] = True
    return rig().render(**params)


def body(params=None, arms=((8, 4), (8, 4)), spread=0, hi=1.0, head_layer=None, legs=None, shrug=0.0, lean=0.0):
    """Повна фігура спереду. arms: (плече, лікоть) у градусах від тулуба; якщо сума < -40, кисть перед торсом.
    shrug: плечі вгору 0..1, lean: нахил корпусу в градусах. hi: масштаб полотна (для середніх планів)."""
    pad = 400  # запас, щоб розведені руки не обрізались
    size = (int((1100 + 2 * pad) * hi), int(2300 * hi))
    canvas = np.zeros((size[1], size[0], 3), np.float32)
    alpha = np.zeros((size[1], size[0]), np.float32)

    def put(layer, x, y, s=1.0, rot=0.0, upper=False):
        if upper and lean:  # верх тіла нахиляється навколо таза
            r = np.radians(lean)
            dx, dy = x - CX, y - 1150
            x, y = CX + dx * np.cos(r) - dy * np.sin(r), 1150 + dx * np.sin(r) + dy * np.cos(r)
            rot += lean
        rgb, a = layer.warp((x + pad) * hi, y * hi, s * hi, rot, size=size)
        canvas[:] = canvas * (1 - a[..., None]) + rgb
        alpha[:] = alpha + a * (1 - alpha)

    if legs is None:
        put(_legs(spread), CX, 420)
    else:  # (стегно, коліно) в градусах для лівої й правої
        for s, (h_, k_) in zip((-1, 1), legs):
            hx, hy = CX + s * 92, 1150
            kx = hx + s * np.sin(np.radians(h_)) * 450
            ky = hy + np.cos(np.radians(h_)) * 450
            put(_shin(s), kx, ky, 1.0, -s * (h_ - k_))
            put(_thigh(s), hx, hy, 1.0, -s * h_)
    front = []
    for s, (a1, a2) in zip((-1, 1), arms):
        sx, sy = CX + s * 236, 520 - 34 * shrug
        ex = sx + s * np.sin(np.radians(a1)) * 350
        ey = sy + np.cos(np.radians(a1)) * 350
        fore = (_forearm(s), ex, ey, 1.0, -s * (a1 + a2))
        if a1 + a2 < -40:
            front.append(fore)
        else:
            put(*fore, upper=True)
        put(_upper_arm(s), sx, sy, 1.06, -s * a1, upper=True)
        if a1 > 40:
            put(_joint(), sx - s * 10, sy + 6, upper=True)
    head = head_layer if head_layer is not None else _head(params or {})
    put(head, CX + 4, 205 + 6 * shrug, .25, upper=True)
    put(_torso(), CX, 420 - 10 * shrug, upper=True)
    for f in front:
        put(*f, upper=True)
    return Layer(canvas, alpha, ((CX + pad) * hi, 420 * hi))


@lru_cache(maxsize=None)
def _back_body():
    """Леві зі спини: кучері, вуха, шия, піджак (без рук)."""
    c = Canvas(1100, 2300)
    legs = _legs(0)
    c.rgb = legs.rgb / np.maximum(legs.a, 1e-4)[..., None] * (legs.a > 0)[..., None]
    c.a = legs.a.copy()
    for s in (-1, 1):
        x = lambda d: CX + s * d
        ear = c.mask(raw=_capsule((c.h, c.w), [(x(112), 188), (x(106), 236)], [26, 17]))
        c.paint(ear, SKIN, R=18, lo=.34)
    neck = c.mask([(CX - 74, 230), (CX + 74, 230), (CX + 82, 420), (CX - 82, 420)])
    c.paint(neck, SKIN, R=60, lo=.16, gain=.55)
    back = c.mask([(CX - 92, 396, 1), (CX, 420), (CX + 92, 396, 1), (CX + 250, 462), (CX + 262, 560), (CX + 200, 800),
                   (CX + 190, 960), (CX + 216, 1190, 1), (CX - 216, 1190, 1), (CX - 190, 960), (CX - 200, 800),
                   (CX - 262, 560), (CX - 250, 462)])
    c.paint(back, BLAZER, R=130, lo=.14)
    c.stroke([(CX, 470), (CX + 4, 800), (CX, 1180)], 6, '#05070d', .8)
    c.stroke([(CX - 190, 640), (CX - 120, 760), (CX - 160, 960)], 9, '#05070d', .5)
    c.stroke([(CX + 190, 640), (CX + 120, 760), (CX + 160, 960)], 9, '#05070d', .5)
    collar = c.mask([(CX - 96, 392), (CX, 372), (CX + 96, 392), (CX + 100, 420), (CX, 436), (CX - 100, 420)])
    c.paint(collar, BLAZER, R=14, lo=.26)
    skull = c.mask([(CX - 104, 150), (CX - 92, 62), (CX - 36, 26), (CX + 50, 24), (CX + 100, 66), (CX + 108, 150),
                    (CX + 94, 236), (CX + 66, 288), (CX + 26, 300), (CX - 24, 298), (CX - 68, 284), (CX - 96, 232)])
    hair_ramp = ramp_lut([(0, '#0d070b'), (.3, '#24130f'), (.6, '#4b2f22'), (.85, '#8c6344'), (1, '#d9ab7a')])
    c.paint(skull, hair_ramp, R=80, lo=.1, gain=.45)
    rng = np.random.default_rng(3)
    ys, xs = np.nonzero(skull > .9)
    for i in rng.integers(0, len(xs), 700):
        x, y = float(xs[i]), float(ys[i])
        r = rng.uniform(5, 13) * (1 if y < 170 else .6)
        a0 = rng.uniform(0, 6.3)
        turn = rng.uniform(2.4, 4.6) * rng.choice([-1, 1])
        arc = [(x + np.cos(a0 + turn * k) * r * (1 - .3 * k), y - 8 * (y < 120) + np.sin(a0 + turn * k) * r * (1 - .3 * k))
               for k in np.linspace(0, 1, 6)]
        lit = np.clip(1.1 - np.hypot(x - 480, y - 50) / 220, 0, 1)
        c.stroke(arc, 4.5, '#10080a', .7)
        col = hair_ramp[int(np.clip(.25 + .55 * lit + rng.uniform(-.08, .1), 0, 1) * 255)]
        hx = '#%02x%02x%02x' % tuple(int(v * 255) for v in col[::-1])
        c.a = np.maximum(c.a, c.mask(raw=_capsule((c.h, c.w), [arc[0], arc[2]], [2, 2])))
        c.stroke(arc, 2.8, hx, .95)
    return c.straight((CX, 420))


def back_view(arms=((8, 4), (8, 4)), shrug=0.0):
    """Вигляд зі спини з рухомими руками."""
    pad = 400
    size = (1100 + 2 * pad, 2300)
    canvas = np.zeros((size[1], size[0], 3), np.float32)
    alpha = np.zeros((size[1], size[0]), np.float32)

    def put(layer, x, y, s=1.0, rot=0.0):
        rgb, a = layer.warp(x + pad, y, s, rot, size=size)
        canvas[:] = canvas * (1 - a[..., None]) + rgb
        alpha[:] = alpha + a * (1 - alpha)

    for s, (a1, a2) in zip((-1, 1), arms):
        sx, sy = CX + s * 222, 520 - 34 * shrug
        ex = sx + s * np.sin(np.radians(a1)) * 350
        ey = sy + np.cos(np.radians(a1)) * 350
        put(_forearm(s), ex, ey, 1.0, -s * (a1 + a2))
        put(_upper_arm(s), sx, sy, 1.06, -s * a1)
        if a1 > 40:
            put(_joint(), sx - s * 10, sy + 6)
    put(_back_body(), CX, 420 - 8 * shrug)
    return Layer(canvas, alpha, (CX + pad, 420))


# ---------- великі руки (макро) ----------
def _skin_part(c, mask, lo=.34, R=60, red=None):
    c.paint(mask, SKIN, R=R, lo=lo, gain=.53, grain=.12, line=.55, spec=.04, steps=5, base_add=red)
    blush = (np.clip(noise(59, 0, 0, 2.2, 2.2, c.w, c.h) - .46, 0, 1) * 1.6 * (mask > .9))[..., None]
    c.rgb = c.rgb * (1 - blush * .22) + hexc('#b8505a') * blush * .22


def _nail(c, tip, ang, w, l):
    m = np.zeros((c.h, c.w), np.uint8)
    cv2.ellipse(m, (int(tip[0] * 4), int(tip[1] * 4)), (int(l * 4), int(w * 4)), ang, 0, 360, 255, -1, cv2.LINE_AA, 2)
    m = m.astype(np.float32) / 255 * (c.a > .5)
    c.paint(m, ramp_lut([(0, '#5a2a30'), (.5, '#c98a7c'), (1, '#ffe8dc')]), R=w, lo=.45, gain=.4, line=.5, spec=.5)


@lru_cache(maxsize=None)
def pointing_hand():
    """Рука тягнеться вниз-ліворуч, вказівний палець уперед. Якір — кінчик пальця."""
    c = Canvas(1400, 1600)
    S = (c.h, c.w)
    wr = _capsule(S, [(1330, 90), (990, 430), (860, 580)], [190, 140, 128])
    _skin_part(c, wr, R=130)
    # зігнуті мізинець, безіменний, середній: позаду
    for base, knee, tip, r in (((900, 600), (870, 880), (960, 830), 56), ((800, 640), (720, 950), (830, 920), 64),
                               ((710, 660), (580, 965), (700, 975), 70)):
        _skin_part(c, _capsule(S, [base, knee, tip], [r * 1.12, r, r * .72]), lo=.3, R=r)
    palm = c.mask([(720, 420), (900, 440), (975, 560), (930, 700), (800, 740), (640, 740), (600, 620), (650, 500)])
    _skin_part(c, palm, lo=.34, R=130)
    for p in ((760, 660), (860, 640)):
        c.stroke([(p[0] - 40, p[1] + 36), (p[0], p[1]), (p[0] + 44, p[1] - 6)], 7, '#8a4044', .3)
    idx = _capsule(S, [(660, 640), (470, 900), (340, 1100), (232, 1262)], [98, 72, 60, 46])
    _skin_part(c, idx, R=66)
    for k, d in ((470, 900), (340, 1100)):
        for off in (-14, 8):
            c.stroke([(k - 42, d - 30 + off), (k, d + off), (k + 46, d + 24 + off)], 6, '#8a4044', .34)
    _nail(c, (262, 1208), -56, 30, 56)
    thumb = _capsule(S, [(860, 500), (800, 800), (660, 965), (556, 1035)], [110, 82, 62, 46])
    _skin_part(c, thumb, R=70)
    c.stroke([(752, 920), (800, 950), (830, 1000)], 7, '#8a4044', .32)
    _nail(c, (578, 1012), -36, 27, 46)
    cuff = c.mask([(1010, 230), (1240, 450), (1165, 525), (935, 305)])
    c.paint(cuff, SHIRT, R=40, lo=.42)
    sleeve = c.mask([(1070, 175), (1200, -30, 1), (1420, -30, 1), (1420, 300, 1), (1285, 392)])
    c.paint(sleeve, BLAZER, R=90, lo=.2)
    return c.straight((232, 1300))


@lru_cache(maxsize=None)
def open_hand():
    """Розкрита долоня перед обличчям (пальці вгору). Якір — центр долоні."""
    c = Canvas(1200, 1700)
    S = (c.h, c.w)
    _skin_part(c, _capsule(S, [(640, 1720), (610, 1300), (600, 1120)], [230, 168, 165]), R=170)
    fingers = (((420, 920), (340, 640), (292, 470), (262, 345), 74), ((540, 870), (522, 540), (512, 350), (505, 205), 80),
               ((668, 880), (700, 560), (716, 380), (728, 250), 78), ((780, 940), (862, 700), (912, 565), (952, 462), 66))
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    for a, b, cc, d, r in fingers:
        _skin_part(c, _capsule(S, [a, mid(a, b), b, mid(b, cc), cc, mid(cc, d), d],
                               [r * 1.1, r * .84, r * .93, r * .72, r * .8, r * .66, r * .7]), R=r)
    thumb = _capsule(S, [(520, 1250), (300, 1080), (240, 1012), (190, 940), (160, 888), (130, 830)], [150, 98, 76, 82, 62, 62])
    _skin_part(c, thumb, R=90)
    palm = c.mask([(380, 900), (520, 850), (690, 860), (820, 930), (830, 1120), (770, 1300), (600, 1350), (440, 1300),
                   (330, 1130)])
    red = (noise(47, 0, 0, 3, 3, c.w, c.h) - .5) * .12
    c.paint(palm, SKIN, R=190, lo=.36, gain=.52, grain=.09, line=0, base_add=red.astype(np.float32))
    for cx_, cy_, rx, ry, k in ((440, 1180, 130, 190, .13), (770, 1150, 90, 200, .09), (600, 930, 240, 60, .07),
                                (590, 1110, 150, 120, -.1)):
        d = np.zeros((c.h, c.w), np.float32)
        cv2.ellipse(d, (cx_, cy_), (rx, ry), 20 if cx_ < 600 else -12, 0, 360, 1.0, -1)
        d = cv2.GaussianBlur(d, (0, 0), 38) * (palm > .5)
        c.rgb = np.clip(c.rgb * (1 + d[..., None] * k * 2.2), 0, 1)
    for pts in (((392, 992), (540, 1040), (680, 1030), (805, 975)), ((376, 1042), (500, 1090), (640, 1160), (700, 1250)),
                ((390, 1050), (470, 1190), (500, 1330))):
        c.stroke(pts, 6, '#8a4044', .34)
    for a, b, cc, d, r in fingers:
        for p, q in ((b, cc), (a, b)):
            c.stroke([(p[0] - r * .55, p[1] + 5), (p[0], p[1] - 4), (p[0] + r * .55, p[1] + 4)], 5, '#8a4044', .32)
    sleeve = c.mask([(380, 1480), (850, 1480), (980, 1720, 1), (300, 1720, 1)])
    c.paint(sleeve, BLAZER, R=100, lo=.2)
    cuff = c.mask([(420, 1430), (810, 1430), (840, 1500), (395, 1500)])
    c.paint(cuff, SHIRT, R=36, lo=.42)
    return c.straight((600, 1060))


@lru_cache(maxsize=None)
def _reach(kind):
    lay = pointing_hand() if kind == 'point' else open_hand()
    h, w = lay.a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if kind == 'point':
        d = np.hypot(xx - 232, yy - 1270) / 1500
    else:
        d = (yy - 180) / 1500
    return d + (noise(53, 0, 0, 2.5, 2.5, w, h) - .5) * .16


def cursed(kind, level, hot=1.0):
    """Рука, по якій повзе золото (level 0..1: від кінчиків пальців)."""
    lay = pointing_hand() if kind == 'point' else open_hand()
    if level <= 0:
        return lay
    d = _reach(kind)
    m = smooth(level + .012, level - .012, d)[..., None]
    base = lay.rgb
    v = cv2.cvtColor(base / np.maximum(lay.a, 1e-4)[..., None] * (lay.a > 0)[..., None], cv2.COLOR_BGR2GRAY)
    sheen = blur(v, 3) - blur(v, 18)
    gold = lut(GILT, (v - .45) * 1.15 + .42 + sheen * 2.6) * lay.a[..., None]
    rgb = base * (1 - m) + gold * m
    if hot and level < 1.2:
        front = np.exp(-((d - level) / .02) ** 2) * lay.a
        rgb = rgb + front[..., None] * np.array([.5, .86, 1.0], np.float32) * hot
        rgb = rgb + blur(front, 18)[..., None] * np.array([.08, .45, .9], np.float32) * hot
    return Layer(rgb.astype(np.float32), lay.a, lay.anchor)
