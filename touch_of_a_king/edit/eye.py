"""Макро-око Леві: форма з його точок обличчя, намальоване у повній роздільності."""
from functools import lru_cache

import cv2
import numpy as np

from fx import H, SKIN, W, XX, YY, blur, hexc, lut, noise, over, ramp_lut, smooth
from levy import rig
from pieces import piece

UP = [33, 246, 161, 160, 159, 158, 157, 173, 133]
LO = [33, 7, 163, 144, 145, 153, 154, 155, 133]
CREASE = [247, 30, 29, 27, 28, 56, 190]
BROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
IRIS = ramp_lut([(0, '#7a6a45'), (.36, '#8a8a6e'), (.55, '#6c8fa2'), (.8, '#49677e'), (.93, '#2b3f52'), (1, '#111821')])


def _geo():
    """Контури ока у координатах кадру (ширина ока 800 px)."""
    lm = rig().lm
    c = lm[468]
    w = np.linalg.norm(lm[133] - lm[33])
    k = 800 / w
    ang = -np.arctan2(*(lm[133] - lm[33])[::-1])
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
    f = lambda ids: (lm[ids] - c) @ R.T * k + [540, 960]
    r = np.mean(np.linalg.norm(lm[469:473] - c, axis=1)) * 1.08 * k
    return f(UP), f(LO), f(CREASE), f(BROW), r


def _sp(pts, n=20):
    p = np.asarray(pts, np.float32)
    k = len(p)
    out = []
    for i in range(k - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, k - 1)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    out.append(p[-1])
    return np.array(out, np.float32)


def _line(img, pts, width, color, alpha=1.0, taper=True):
    m = np.zeros((H, W), np.uint8)
    n = len(pts)
    for i in range(n - 1):
        f = (i + .5) / (n - 1)
        wd = width * (np.sin(np.pi * (.08 + .84 * f)) if taper else 1)
        cv2.line(m, tuple((pts[i] * 4).astype(int)), tuple((pts[i + 1] * 4).astype(int)), 255, max(1, int(wd * 4)), cv2.LINE_8, 2)
    over(img, hexc(color), m.astype(np.float32) / 255 * alpha)


@lru_cache(maxsize=None)
def _skin():
    """Шкіра навколо ока: обʼєм, пори, складки, брова."""
    up, lo, crease, brow, r = _geo()
    cx, cy = 540, 960
    v = .66 - ((XX - cx + 180) / 1500) ** 2 - ((YY - cy - 120) / 2300) ** 2
    v += .13 * np.exp(-(((XX - 540) / 520) ** 2 + ((YY - 620) / 150) ** 2))       # надбрівʼя
    v -= .17 * np.exp(-(((XX - 540) / 560) ** 2 + ((YY - 800) / 120) ** 2))       # западина під бровою
    v += .10 * np.exp(-(((XX - 420) / 420) ** 2 + ((YY - 1340) / 220) ** 2))      # вилиця
    v -= .10 * np.exp(-(((XX - 560) / 430) ** 2 + ((YY - 1150) / 80) ** 2))       # під оком
    v += .28 * np.clip((XX - 990) / 300, 0, 1) - .16 * np.exp(-((XX - 1000) / 90) ** 2)  # перенісся
    v += (noise(61, 0, 0, 2.6, 2.6) - .5) * .12 + (noise(67, 0, 0, 9, 9) - .5) * .09
    img = lut(SKIN, np.clip(v, 0, 1))
    red = np.clip(noise(71, 0, 0, 1.6, 1.6) - .45, 0, 1) * 1.5 + .5 * np.exp(-(((XX - 930) / 130) ** 2 + ((YY - 990) / 120) ** 2))
    over(img, img * np.array([.82, .8, 1.06], np.float32), np.clip(red, 0, .8))
    rng = np.random.default_rng(19)
    for _ in range(2600):  # мазки по формі навколо ока
        x, y = rng.uniform(0, W), rng.uniform(200, 1800)
        a = np.arctan2(y - cy, x - cx) + 1.5708 + rng.uniform(-.25, .25)
        ln = rng.uniform(30, 90)
        col = np.clip(img[int(min(y, H - 1)), int(x)] * rng.uniform(.9, 1.1), 0, 1)
        cv2.line(img, (int(x), int(y)), (int(x + np.cos(a) * ln), int(y + np.sin(a) * ln)), col.tolist(), int(rng.uniform(3, 9)), cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), 1.2)
    bs = _sp(np.vstack([brow[:5], brow[5:][::-1]]), 10)
    bm = np.zeros((H, W), np.uint8)
    cv2.fillPoly(bm, [(bs * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
    bm = blur(bm.astype(np.float32) / 255, 16)
    over(img, hexc('#2a1617'), bm * .75)
    ys, xs = np.nonzero(bm > .3)
    top = _sp(brow[:5])
    for i in rng.integers(0, len(xs), 1100):
        x, y = xs[i], ys[i]
        a = -.55 + (x - 200) / 900 * .9 + rng.uniform(-.2, .2)
        ln = rng.uniform(28, 70)
        p = np.array([[x, y], [x + np.cos(a) * ln * .5, y + np.sin(a) * ln * .5 - 4], [x + np.cos(a) * ln, y + np.sin(a) * ln]], np.float32)
        col = ('#1b0e0f', '#2e1a17', '#4a2d22', '#6e4634')[int(rng.uniform(0, 3.3))]
        _line(img, _sp(p, 5), rng.uniform(2.5, 5), col, .9)
    return img


def macro_eye(openness=1.0, gaze=(0.0, 0.0), pupil=1.0, gold=0.0, reflect='king', glint=-1.0):
    """openness 0..1.2; gold 0..1: наскільки світ у відблиску золотий; glint 0..1: відблиск по лінзі."""
    up, lo, crease, brow, r = _geo()
    img = _skin().copy()
    mid = np.sin(np.linspace(0, np.pi, len(up)))[:, None]
    lo_s = _sp(lo)
    up_open = up - mid * [0, max(openness - 1, 0) * 90]
    up_s = _sp(up_open)
    o = min(openness, 1.0)
    up_s[:, 1] = np.interp(up_s[:, 0], lo_s[:, 0], lo_s[:, 1]) * (1 - o) + up_s[:, 1] * o
    om = np.zeros((H, W), np.uint8)
    cv2.fillPoly(om, [(np.vstack([up_s, lo_s[::-1]]) * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
    om = om.astype(np.float32) / 255
    cx, cy = 540 + gaze[0] * r, 960 + gaze[1] * r
    topline = np.interp(XX, up_s[:, 0], up_s[:, 1]).astype(np.float32)
    shade = np.clip(1 - (YY - topline) / (r * 1.1), 0, 1)
    scl = lut(ramp_lut([(0, '#8a5a5e'), (.4, '#c3aaa6'), (1, '#efe7e2')]), np.clip(1 - np.abs(XX - 540) / 520, 0, 1))
    scl = scl * (1 - .45 * shade)[..., None]
    over(img, scl.astype(np.float32), om)
    rng = np.random.default_rng(5)
    for _ in range(26):  # судинки
        sx = rng.choice([-1, 1])
        x, y = 540 + sx * rng.uniform(300, 390), 960 + rng.uniform(-40, 50)
        pts = [(x, y)]
        for _ in range(6):
            x -= sx * rng.uniform(8, 22)
            y += rng.uniform(-10, 10)
            pts.append((x, y))
        _line(img, np.array(pts, np.float32), 1.8, '#a8555c', .35 * o)
    d = np.hypot(XX - cx, YY - cy) / r
    th = np.arctan2(YY - cy, XX - cx)
    fib = noise(73, 0, 0, 1, 1)
    pol = cv2.remap(fib, ((th + np.pi) * 300).astype(np.float32) % 2048, (d * 40).astype(np.float32),
                    cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    iris = lut(IRIS, np.clip(d, 0, 1))
    iris = iris * (1 + (pol - .5) * 1.5 * smooth(.3, .5, d) * smooth(1.0, .8, d))[..., None]
    iris = iris * (1 + .55 * np.clip((YY - cy) / r, 0, 1) * smooth(.35, .7, d))[..., None]
    if gold:
        iris = iris * (1 - gold * .22) + lut(ramp_lut([(0, '#1c0e02'), (.4, '#b4741a'), (.7, '#ffd470'), (1, '#1c1004')]), np.clip(d, 0, 1)) * gold * .22 * (1 + (pol - .5) * 1.4)[..., None]
    iris = iris * (1 - .55 * shade)[..., None]
    over(img, np.clip(iris, 0, 1).astype(np.float32), np.clip((1.02 - d) * r / 4, 0, 1) * om)
    pr = .36 * pupil
    over(img, hexc('#06050a'), np.clip((pr + .03 - d + (pol - .5) * .05) * r / 6, 0, 1) * om)
    # відблиск: фігура, що стоїть перед ним
    if reflect:
        lay = piece(reflect, 'gold' if gold > .3 else 'white')
        rgb, a = lay.warp(cx - r * .28, cy + r * .48, r * .95 / 1040, -6)
        a = a * om * np.clip((1.0 - d) * r / 8, 0, 1) * (.55 + .25 * gold)
        img[:] = 1 - (1 - img) * (1 - np.clip(rgb * om[..., None] * (.55 + .3 * gold), 0, 1) * (d < 1)[..., None])
    for dx, dy, rx, ry, al in ((-.42, -.42, .2, .15, .95), (.4, -.3, .07, .09, .8), (.34, .42, .05, .05, .6)):
        dd = np.hypot((XX - cx - dx * r) / (rx * r), (YY - cy - dy * r) / (ry * r))
        over(img, hexc('#ffffff'), np.clip((1.15 - dd) * 3, 0, 1) * om * al)
    # повіки
    lid_up = up_s.copy()
    _line(img, lid_up + [0, -8], 34, '#24101a', .96)
    _line(img, lo_s[6:-4] + [0, 6], 13, '#7a3a40', .7)
    _line(img, lo_s[20:-16] + [0, -6], 7, '#f4c5b0', .8 * o)
    cr = _sp(crease) + [0, -30 - (openness - 1) * 60 + (1 - o) * 46]
    _line(img, cr, 17, '#63292c', .7)
    _line(img, cr + [0, 16], 9, '#f0bca0', .45)
    for k, (row, ln, al) in enumerate(((lid_up, 1.0, .95), (lo_s, .45, .6))):
        for i in range(70 if k == 0 else 30):
            j = int((i + rng.uniform(0, .8)) / (70 if k == 0 else 30) * (len(row) - 1) * .96) + 2
            j = min(j, len(row) - 1)
            p = row[j]
            side = (p[0] - 540) / 400
            sgn = -1 if k == 0 else 1
            sag = sgn * (1 - 1.9 * (1 - o)) if k == 0 else sgn
            L = rng.uniform(34, 80) * ln
            if k == 1:
                p = p + [0, 8]
                al = .4
            pts = np.array([p, p + [side * L * .5, sag * L * .55], p + [side * L * 1.05 + 8, sag * L * .72]], np.float32)
            _line(img, _sp(pts, 6), rng.uniform(4, 7) * (1 if k == 0 else .45), '#160a10' if k == 0 else '#43222a', al)
    # прозора оправа окулярів
    frame = np.zeros((H, W), np.uint8)
    th = np.linspace(0, 2 * np.pi, 160)
    c_, s_ = np.cos(th), np.sin(th)
    rimx = 500 + np.sign(c_) * np.abs(c_) ** .62 * 560
    rimy = 1010 + np.sign(s_) * np.abs(s_) ** .7 * np.where(s_ < 0, 455, 520) + np.where(s_ > 0, c_ * 40, 0)
    cv2.polylines(frame, [(np.stack([rimx, rimy], 1) * 4).astype(np.int32)], True, 255, 58, cv2.LINE_AA, 2)
    br = _sp(np.array([[1052, 830], [1120, 780], [1230, 790]], np.float32))
    cv2.polylines(frame, [(br * 4).astype(np.int32)], False, 255, 46, cv2.LINE_AA, 2)
    cv2.line(frame, (0, 800), (int(rimx.min()) + 30, 850), 255, 70, cv2.LINE_AA)
    f = frame.astype(np.float32) / 255
    sh = cv2.warpAffine(f, np.float32([[1, 0, 26], [0, 1, 60]]), (W, H))
    over(img, img * np.array([.62, .55, .66], np.float32), blur(sh, 14) * .8)
    refr = cv2.warpAffine(img, np.float32([[1.02, 0, -8], [0, 1.02, -14]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    over(img, refr.astype(np.float32), f)
    over(img, hexc('#e8d2c8'), f * .3)
    edge = np.clip(f - cv2.erode(f, np.ones((9, 9), np.uint8)), 0, 1)
    over(img, hexc('#5a3038'), edge * .7)
    hi = cv2.warpAffine(f, np.float32([[1, 0, 9], [0, 1, 16]]), (W, H))
    spec = np.clip(f - hi, 0, 1) * (.55 + .45 * np.sin(np.arctan2(YY - 990, XX - 540) * 2 + 1))
    img += blur(spec, 2)[..., None] * .8
    if 0 <= glint <= 1:
        gx = -500 + glint * 2100
        band = np.exp(-(((XX + YY * .55 - gx - 500) / 90) ** 2)) + .6 * np.exp(-(((XX + YY * .55 - gx - 730) / 30) ** 2))
        inside = np.clip(1.0 - np.hypot((XX - 540) / 600, (YY - 990) / 550), 0, .08) / .08
        img += (band * inside * .42)[..., None]
    return np.clip(img, 0, 1).astype(np.float32)
