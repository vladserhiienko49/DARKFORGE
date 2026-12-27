#!/usr/bin/env python3
"""2D-малюнок персонажа по реальному референсу.

Геометрія (контури, очі, брови, волосся) знімається з фото, а всі поверхні
малюються заново: тональні площини, мазки, лінії, окуляри, світло, фон.

    python paint.py photo.jpg parse.npy landmarks.npy out.png
"""
import sys

import cv2
import numpy as np

rng = np.random.default_rng(7)

# ---------- ручна розмітка для референсу Collision 2024 (пікселі фото) ----------
def crop_pts(pts):
    return np.array([[380 + x / 2, 620 + y / 2] for x, y in pts], np.float32)


LENS_L_OUT = crop_pts([(530, 215), (600, 150), (720, 143), (860, 172), (980, 228), (1048, 298), (1078, 380), (1058, 455),
                       (992, 535), (902, 605), (800, 640), (690, 635), (588, 593), (518, 512), (492, 420), (494, 300)])
LENS_L_IN = crop_pts([(548, 238), (612, 178), (720, 168), (850, 196), (958, 246), (1018, 310), (1040, 388), (1015, 450),
                      (962, 515), (882, 578), (790, 608), (692, 603), (602, 564), (542, 495), (518, 410), (518, 302)])
LENS_R_OUT = crop_pts([(1213, 368), (1280, 303), (1390, 293), (1522, 318), (1632, 373), (1718, 433), (1740, 510), (1722, 602),
                       (1662, 705), (1582, 770), (1500, 800), (1388, 790), (1298, 743), (1228, 662), (1188, 560), (1184, 450)])
LENS_R_IN = crop_pts([(1236, 388), (1292, 332), (1390, 320), (1510, 344), (1612, 394), (1692, 450), (1710, 515), (1696, 595),
                      (1644, 684), (1570, 742), (1494, 768), (1396, 760), (1316, 718), (1252, 648), (1213, 555), (1210, 460)])
BRIDGE = crop_pts([(1040, 278), (1105, 268), (1215, 300), (1252, 330), (1205, 368), (1140, 330), (1078, 355)])
TEMPLE_L = crop_pts([(505, 135), (370, 140), (210, 178), (115, 235), (68, 335), (92, 340), (150, 252), (205, 262), (320, 218), (505, 205)])
TEMPLE_R = crop_pts([(1720, 432), (1830, 440), (1828, 505), (1785, 520), (1760, 610), (1715, 600), (1735, 515)])
HINGES = [crop_pts([(432, 150), (515, 145), (522, 205), (436, 208)]), crop_pts([(1745, 440), (1812, 452), (1808, 505), (1742, 492)])]

EYE_L = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
EYE_R = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
UP_L = [33, 246, 161, 160, 159, 158, 157, 173, 133]
UP_R = [362, 398, 384, 385, 386, 387, 388, 466, 263]
LO_L = [33, 7, 163, 144, 145, 153, 154, 155, 133]
LO_R = [362, 382, 381, 380, 374, 373, 390, 249, 263]
CREASE_L = [247, 30, 29, 27, 28, 56, 190]
CREASE_R = [414, 286, 258, 257, 259, 260, 467]


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32) / 255  # BGR


def ramp(t, stops):
    xs = [s[0] for s in stops]
    cols = np.array([hexc(s[1]) for s in stops])
    return np.dstack([np.interp(t, xs, cols[:, c]) for c in range(3)]).astype(np.float32)


SKIN = [(0, '#1d0d18'), (.2, '#4a2030'), (.38, '#854441'), (.54, '#b76c57'), (.68, '#d99274'), (.81, '#eeb795'), (.92, '#fbd9bb'), (1, '#fff0dd')]
HAIR = [(0, '#0d070b'), (.18, '#1c0f12'), (.36, '#34201c'), (.56, '#59392a'), (.76, '#8c6344'), (1, '#d9ab7a')]
SHIRT = [(0, '#0c040c'), (.2, '#22081a'), (.42, '#48102d'), (.62, '#741d42'), (.82, '#a93a5c'), (1, '#e58a8f')]
TEETH = [(0, '#2a0f16'), (.35, '#5c2a30'), (.6, '#b98f84'), (1, '#f4ebe0')]


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def poly_mask(shape, pts, aa=4):
    m = np.zeros((shape[0], shape[1]), np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(pts) * aa).astype(np.int32)], 255, cv2.LINE_AA, 2)
    return m.astype(np.float32) / 255


def spline(pts, n=14, closed=False):
    p = np.asarray(pts, np.float32)
    k = len(p)
    out = []
    for i in range(k if closed else k - 1):
        g = lambda j: p[j % k] if closed else p[min(max(j, 0), k - 1)]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out, np.float32)


def over(img, color, alpha):
    a = np.clip(alpha, 0, 1)[..., None]
    img *= 1 - a
    img += a * color


def stroke(img, pts, width, color, alpha=1.0, taper=True):
    """Мазок із звуженими кінцями (малюється тільки у своєму прямокутнику)."""
    pts = np.asarray(pts, np.float32)
    pad = int(width) + 3
    x0, y0 = np.floor(pts.min(0)).astype(int) - pad
    x1, y1 = np.ceil(pts.max(0)).astype(int) + pad
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    s = 4
    m = np.zeros(((y1 - y0) * s, (x1 - x0) * s), np.uint8)
    q = (pts - [x0, y0]) * s
    n = len(q)
    for i in range(n - 1):
        f = (i + .5) / (n - 1)
        w = width * (np.sin(np.pi * (.08 + .84 * f)) if taper else 1)
        cv2.line(m, tuple(q[i].astype(int)), tuple(q[i + 1].astype(int)), 255, max(1, int(w * s)), cv2.LINE_8)
    a = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * alpha
    reg = img[y0:y1, x0:x1]
    reg *= 1 - a
    reg += a * np.asarray(color, np.float32)


def orientation(gray, inner=1.5, outer=9):
    g = blur(gray, inner)
    gx, gy = cv2.Scharr(g, cv2.CV_32F, 1, 0), cv2.Scharr(g, cv2.CV_32F, 0, 1)
    jxx, jyy, jxy = blur(gx * gx, outer), blur(gy * gy, outer), blur(gx * gy, outer)
    return .5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2


def flow_strokes(img, mask, ang, count, length, width, colorfn, alpha, curl=0.0, seeds=None):
    ys, xs = np.nonzero(mask > .35) if seeds is None else seeds
    if len(xs) == 0:
        return
    idx = rng.integers(0, len(xs), count)
    h, w = mask.shape
    for i in idx:
        p = np.array([xs[i], ys[i]], np.float32)
        L = length * rng.uniform(.55, 1.35)
        steps = 9
        pts = [p.copy()]
        prev = None
        for _ in range(steps):
            x, y = int(np.clip(p[0], 0, w - 1)), int(np.clip(p[1], 0, h - 1))
            d = np.array([np.cos(ang[y, x]), np.sin(ang[y, x])], np.float32)
            if prev is None:
                prev = d if d[1] > 0 else -d
            if d @ prev < 0:
                d = -d
            prev = d
            p = p + d * L / steps
            pts.append(p.copy())
        pts = np.array(pts)
        if curl:
            t = np.linspace(0, 1, len(pts))
            n = np.array([-prev[1], prev[0]])
            pts = pts + n * (np.sin(t * np.pi * rng.uniform(1.2, 2.6) + rng.uniform(0, 6)) * curl * rng.uniform(.4, 1.3))[:, None]
        stroke(img, pts, width * rng.uniform(.6, 1.35), colorfn(xs[i], ys[i]), alpha * rng.uniform(.6, 1))


def soft_posterize(L, mask, levels, sigma, mix):
    """Тональні «площини» з гладкими намальованими краями."""
    vals = L[mask > .5]
    if len(vals) == 0:
        return L
    qs = np.quantile(vals, np.linspace(0, 1, levels + 1))
    means = [vals[(vals >= qs[i]) & (vals <= qs[i + 1])].mean() for i in range(levels)]
    out = np.full(L.shape, means[0], np.float32)
    for i in range(1, levels):
        m = np.clip((blur((L > qs[i]).astype(np.float32), sigma) - .5) * 5 + .5, 0, 1)
        out += m * (means[i] - means[i - 1])
    return out * mix + L * (1 - mix)


def draw_eyes(img, lm, gaze=(0.0, 0.0), blink=0.0, wide=0.0, lid_col=None, squint=0.0):
    """Очі поверх малюнка. gaze у радіусах райдужки, blink 0..1 (або пара для лівого й правого), wide -1..1, squint 0..1."""
    blinks = blink if isinstance(blink, (tuple, list)) else (blink, blink)
    H, W = img.shape[:2]
    local_rng = np.random.default_rng(11)
    for side_i, (eye, up, lo_, crease, iris_i) in enumerate(((EYE_L, UP_L, LO_L, CREASE_L, 468), (EYE_R, UP_R, LO_R, CREASE_R, 473))):
        blink = blinks[side_i]
        c0 = lm[iris_i]
        r = np.mean(np.linalg.norm(lm[iris_i + 1:iris_i + 5] - c0, axis=1)) * 1.06
        x0, y0 = np.floor(lm[crease + eye].min(0) - [40, 50]).astype(int)
        x1, y1 = np.ceil(lm[crease + eye].max(0) + [40, 40]).astype(int)
        roi = img[y0:y1, x0:x1]
        off = np.array([x0, y0], np.float32)
        top, bot, cr = lm[up] - off, lm[lo_] - off, lm[crease] - off
        c = c0 - off
        ew = np.ptp(lm[eye][:, 0])
        hump = np.sin(np.linspace(0, np.pi, len(top)))[:, None]
        top = top + hump * [0, -wide * r * .42]
        hump_b = np.sin(np.linspace(0, np.pi, len(bot)))[:, None]
        bot = bot + hump_b * [0, wide * r * .14 - squint * r * .42]
        top_s, bot_s = spline(top), spline(bot)
        if top_s[0, 0] > top_s[-1, 0]:
            top_s = top_s[::-1]
        if bot_s[0, 0] > bot_s[-1, 0]:
            bot_s = bot_s[::-1]
        opening = np.vstack([top_s, bot_s[::-1]])
        om = poly_mask(roi.shape, opening)
        h, w = roi.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        ic = c + np.array(gaze, np.float32) * r
        sclera = ramp(np.clip(1 - np.abs(xx - c[0]) / ew, 0, 1), [(0, '#7d585c'), (.45, '#ac9593'), (1, '#d0c1bd')])
        topline = np.interp(xx, top_s[:, 0], top_s[:, 1]).astype(np.float32)
        sclera *= (1 - .42 * np.clip(1 - (yy - topline) / (r * 1.4), 0, 1))[..., None]
        over(roi, sclera, om)
        d = np.hypot(xx - ic[0], yy - ic[1]) / r
        th_ = np.arctan2(yy - ic[1], xx - ic[0])
        iris = ramp(np.clip(d, 0, 1), [(0, '#6e6248'), (.42, '#68787a'), (.62, '#5f7886'), (.84, '#435765'), (1, '#161d26')])
        spokes = .5 + .5 * np.sin(th_ * 34 + np.sin(th_ * 9) * 2)
        iris *= (1 + .22 * (spokes - .5) * np.clip((d - .4) * 3, 0, 1))[..., None]
        iris *= (1 + .35 * np.clip(yy - ic[1], 0, r) / r)[..., None]
        iris *= (1 - .45 * np.clip(1 - (yy - topline) / (r * .9), 0, 1))[..., None]
        over(roi, np.clip(iris, 0, 1) * .96, np.clip((1.04 - d) * r / 2, 0, 1) * om)
        pupil = .42 - wide * .08
        over(roi, hexc('#0b0a10'), np.clip((pupil - d) * r / 1.6, 0, 1) * om)
        for dx, dy, rr, a in ((-.34, -.36, .16, .95), (.36, .34, .08, .55)):
            dd = np.hypot(xx - (ic[0] + dx * r), yy - (ic[1] + dy * r))
            over(roi, hexc('#ffffff'), np.clip(rr * r - dd + .7, 0, 1) * om * a)
        line_top = top_s
        if blink > .01:  # повіка їде вниз по очному яблуку
            by = np.interp(top_s[:, 0], bot_s[:, 0], bot_s[:, 1])
            line_top = top_s.copy()
            line_top[:, 1] += (by - top_s[:, 1]) * min(blink, 1)
            lid = poly_mask(roi.shape, np.vstack([top_s + [0, -3], line_top[::-1] + [0, 1]]))
            col = lid_col if lid_col is not None else hexc('#a86a58')
            shade = np.clip((yy - topline) / (r * 1.6), 0, 1)
            lid_rgb = np.clip(col * (1.14 - .30 * np.abs(shade - .42))[..., None], 0, 1)
            over(roi, lid_rgb.astype(np.float32), lid)
            hi_ = np.exp(-(((xx - c[0]) / (ew * .26)) ** 2 + ((yy - c[1] + r * .15) / (r * .5)) ** 2))
            over(roi, hexc('#e6ab8d'), hi_ * lid * .5)
        stroke(roi, line_top + [0, -1.5], 9, hexc('#22101a'), .95)
        stroke(roi, bot_s[18:-6] + [0, 1.5], 3.2, hexc('#5a2a30'), .6)
        stroke(roi, bot_s[30:-20] + [0, -1], 2, hexc('#f2c3ae'), .7 * (1 - blink))
        stroke(roi, spline(cr) + [0, -5 - wide * 3], 4.5, hexc('#5e2b2c'), .6)
        for i in range(16):
            j = int(local_rng.uniform(.05, .95) * (len(line_top) - 1))
            side = (line_top[j][0] - c[0]) / ew
            sag = 1 - 2 * min(blink, 1)
            stroke(roi, [line_top[j] + [0, -2 * sag], line_top[j] + [side * 9, -7 * sag], line_top[j] + [side * 18, -10 * sag]], 2.2, hexc('#1c0c14'), .75)


def draw_glasses(img, skin):
    H, W = img.shape[:2]
    src = img
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fr_out = [spline(LENS_L_OUT, 8, True), spline(LENS_R_OUT, 8, True)]
    fr_in = [spline(LENS_L_IN, 8, True), spline(LENS_R_IN, 8, True)]
    frame = np.zeros((H, W), np.float32)
    lens = np.zeros((H, W), np.float32)
    for o, i in zip(fr_out, fr_in):
        frame += poly_mask(src.shape, o) - poly_mask(src.shape, i)
        lens += poly_mask(src.shape, i)
    for p in (BRIDGE, TEMPLE_L, TEMPLE_R):
        frame = np.maximum(frame, poly_mask(src.shape, spline(p, 8, True)))
    frame = np.clip(frame, 0, 1)
    shadow = cv2.warpAffine(frame, np.float32([[1, 0, 9], [0, 1, 22]]), (W, H))
    over(img, img * [.60, .52, .62], blur(shadow, 5) * skin * (1 - frame) * .75)
    over(img, hexc('#cfe2f2'), lens * .045)
    for o in (LENS_L_IN, LENS_R_IN):
        x0, y0 = o.min(0)
        x1, y1 = o.max(0)
        for k, wdt, a in ((.16, 34, .11), (.34, 12, .13)):
            gl = poly_mask(src.shape, [(x0 + (x1 - x0) * k, y1), (x0 + (x1 - x0) * k + wdt, y1),
                                       (x0 + (x1 - x0) * (k + .42) + wdt, y0), (x0 + (x1 - x0) * (k + .42), y0)])
            over(img, hexc('#ffffff'), gl * poly_mask(src.shape, o) * a)
    refr = cv2.warpAffine(img, np.float32([[1, 0, 4], [0, 1, 3]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    img[:] = img * (1 - frame[..., None]) + refr * frame[..., None]
    over(img, ramp((yy - 640) / 420, [(0, '#f4ddd2'), (.5, '#e7c4b4'), (1, '#f1dccd')]), frame * .40)
    for o, i in zip(fr_out, fr_in):
        stroke(img, np.vstack([o, o[:1]]), 3.2, hexc('#6a3a42'), .55, taper=False)
        stroke(img, np.vstack([i, i[:1]]), 2.6, hexc('#7a4a50'), .45, taper=False)
        n = len(o)
        stroke(img, o[: int(n * .34)] + [1.5, 4], 4.6, hexc('#ffffff'), .95)
        stroke(img, i[int(n * .5): int(n * .74)] + [0, 2], 3.6, hexc('#ffffff'), .85)
        stroke(img, o[int(n * .78): int(n * .98)] + [3, 0], 2.6, hexc('#dcefff'), .8)
    for p in (TEMPLE_L, TEMPLE_R, BRIDGE):
        s_ = spline(p, 8, True)
        stroke(img, np.vstack([s_, s_[:1]]), 2.6, hexc('#6a3a42'), .5, taper=False)
    stroke(img, spline(TEMPLE_L[:5]) + [2, 8], 4, hexc('#ffffff'), .75)
    stroke(img, spline(BRIDGE[:3]) + [0, 7], 4, hexc('#ffffff'), .8)
    for h_ in HINGES:
        over(img, hexc('#d9d3cc'), poly_mask(src.shape, h_) * .9)
        stroke(img, np.vstack([h_, h_[:1]]), 3, hexc('#2c2228'), .75, taper=False)
        c = h_.mean(0)
        stroke(img, [c + [-9, -6], c + [8, -4]], 4, hexc('#ffffff'), 1)


def main(photo, parse, landmarks, out, layers=None):
    src = cv2.imread(photo)
    lab_ = np.load(parse)
    lm = np.load(landmarks)[:, :2].astype(np.float32)
    H, W = src.shape[:2]

    # --- прибрати петличний мікрофон і оправу (окуляри намалюємо самі) ---
    rm = np.zeros((H, W), np.uint8)
    cv2.circle(rm, (552, 1078), 46, 255, -1)
    cv2.line(rm, (398, 1080), (525, 1072), 255, 16)
    cv2.ellipse(rm, (562, 1140), (38, 50), 0, 0, 360, 255, -1)
    cv2.ellipse(rm, (415, 1092), (20, 34), 0, 0, 360, 255, -1)
    ring = np.clip(poly_mask(src.shape, LENS_L_OUT) - poly_mask(src.shape, LENS_L_IN)
                   + poly_mask(src.shape, LENS_R_OUT) - poly_mask(src.shape, LENS_R_IN)
                   + poly_mask(src.shape, BRIDGE) + poly_mask(src.shape, TEMPLE_L) + poly_mask(src.shape, TEMPLE_R), 0, 1)
    rm = np.maximum(rm, cv2.dilate((ring > .2).astype(np.uint8) * 255, np.ones((15, 15), np.uint8)))
    clean = cv2.inpaint(src, rm, 9, cv2.INPAINT_TELEA)

    smooth = clean.copy()
    for _ in range(3):
        smooth = cv2.bilateralFilter(smooth, 0, 24, 7)
    L = cv2.cvtColor(smooth, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) / 255
    A = blur(cv2.cvtColor(smooth, cv2.COLOR_BGR2LAB)[..., 1].astype(np.float32), 14) - 128
    gray = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255

    def cls(*ids):
        m = np.isin(lab_, ids).astype(np.float32)
        return np.clip((blur(m, 2.2) - .5) * 3 + .5, 0, 1)

    face = cls(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)
    neck = cls(17, 15)
    skin = np.clip(face + neck, 0, 1)
    hair = cls(13)
    cloth = cls(18)
    person = cls(*range(1, 19))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # --- шкіра ---
    tone = soft_posterize(L, skin, 7, 5.5, .55)
    lo, hi = np.quantile(L[skin > .5], [.02, .985])
    t = np.clip((tone - lo) / (hi - lo), 0, 1) * .93 + .02
    img = ramp(t, SKIN)
    warm = np.clip((A - np.median(A[skin > .5])) / 14, -.4, 1) * skin
    over(img, img * [.86, .84, 1.08], warm * .7)

    # --- сорочка ---
    tc = soft_posterize(L, cloth, 6, 2.2, .7)
    lo, hi = np.quantile(L[cloth > .5], [.02, .965])
    cl = np.clip((tc - lo) / (hi - lo), 0, 1) ** .55
    over(img, ramp(cl, SHIRT), cloth)
    detail = np.clip((L - blur(L, 9)) * 4.5, -.3, .45)
    over(img, hexc('#e0668a'), np.clip(detail * 1.5, 0, .85) * cloth)
    chroma = np.clip((np.abs(src.astype(np.float32)[..., 0] - src[..., 2]) - 60) / 60, 0, 1)  # пташки
    hsv = cv2.cvtColor(clean, cv2.COLOR_BGR2HSV)
    bird = ((hsv[..., 0] > 12) & (hsv[..., 0] < 130) & (hsv[..., 1] > 110) & (hsv[..., 2] > 70)).astype(np.float32)
    over(img, clean.astype(np.float32) / 255, blur(bird, 1.5) * cloth * .85)

    # --- волосся: темна основа ---
    th = soft_posterize(L, hair, 4, 4, .7)
    lo, hi = np.quantile(L[hair > .5], [.02, .97])
    hn = np.clip((th - lo) / (hi - lo + 1e-5), 0, 1)
    over(img, ramp(hn * .62, HAIR), hair)

    # --- мазки пензля по формі (шкіра, одяг) ---
    ang_form = orientation(blur(L, 3), 2, 16)
    base = img.copy()

    def jitter(amount):
        def f(x, y):
            k = 1 + rng.uniform(-amount, amount)
            return np.clip(base[y, x] * k + rng.uniform(-.012, .012, 3), 0, 1)
        return f

    flow_strokes(img, skin, ang_form, 9000, 34, 9, jitter(.07), .42)
    flow_strokes(img, cloth, ang_form, 3500, 46, 14, jitter(.14), .4)
    paint_mix = np.clip(skin + cloth, 0, 1)[..., None]
    img = base * (1 - paint_mix) + img * paint_mix

    # --- рот і зуби ---
    mouth = cls(10)
    lo, hi = np.quantile(L[mouth > .5], [.03, .97])
    over(img, ramp(np.clip((L - lo) / (hi - lo), 0, 1), TEETH), mouth)
    lips = cls(11, 12)
    over(img, np.clip(img * [1.04, .98, 1.12] + .05, 0, 1), lips * .8)
    over(img, np.clip(img * 1.18 + hexc('#2a1012'), 0, 1), cls(11) * .7)  # верхня губа світліша

    # --- борода й вуса: маска з темності фото + волоски ---
    local = blur(gray, 3)
    skin_med = np.median(gray[(skin > .5) & (yy > 900) & (yy < 1080)])
    under = np.interp(xx, [380, 500, 640, 760, 900, 1040, 1150, 1250], [880, 940, 1110, 1062, 1048, 1085, 1090, 900]).astype(np.float32)
    beard = np.clip((skin_med * .92 - local) / (skin_med * .42), 0, 1)
    beard *= np.clip((yy - under) / 45, 0, 1) * np.clip(face + neck * (yy < 1500), 0, 1) * (1 - np.clip(mouth + lips * .9, 0, 1))
    beard *= np.clip((1500 - yy) / 40, 0, 1)
    nose = cls(2)
    beard *= 1 - nose
    beard = blur(beard.astype(np.float32), 3)
    over(img, hexc('#35201e'), np.clip(blur(beard, 7) * .6, 0, .5))
    ang_hair = orientation(gray, 1.2, 7)

    def hairc(spread, lift):
        def f(x, y):
            v = np.clip((gray[y, x] - .05) * 1.5, 0, 1) * spread + lift + rng.uniform(-.09, .12)
            return ramp(np.full((1, 1), v, np.float32), HAIR)[0, 0]
        return f

    bys, bxs = np.nonzero(beard > .12)
    pick = rng.random(len(bxs)) < beard[bys, bxs]
    flow_strokes(img, beard, ang_hair, 4600, 16, 1.7, hairc(.66, .12), .75, curl=1.6, seeds=(bys[pick], bxs[pick]))
    soft_edge = np.clip(cv2.dilate(beard, np.ones((25, 25), np.uint8)) - beard * .6, 0, 1) * np.clip(face, 0, 1) * (1 - lips) * (1 - mouth) * (yy > under - 10)
    flow_strokes(img, soft_edge.astype(np.float32), ang_hair, 1100, 9, 1.2, hairc(.4, .1), .55)
    flow_strokes(img, beard, ang_hair, 1500, 14, 1.3, hairc(.5, .46), .65, curl=1.2, seeds=(bys[pick], bxs[pick]))

    # --- брови ---
    brows = cls(6, 7)
    brows = np.maximum(brows, np.clip((.36 - local) / .14, 0, 1) * cv2.dilate(brows, np.ones((13, 13), np.uint8)))
    over(img, hexc('#2b1718'), blur(brows.astype(np.float32), 2) * .8)
    flow_strokes(img, brows, ang_hair, 900, 24, 2.1, hairc(.5, .08), .9)

    # --- кучері ---
    ang_curl = orientation(gray, 2, 11)
    flow_strokes(img, hair, ang_curl, 2600, 46, 7.5, hairc(.55, .04), .75, curl=5)
    flow_strokes(img, hair, ang_curl, 2600, 34, 3.2, hairc(.7, .12), .85, curl=4.5)
    cy_, cx_ = np.nonzero(hair > .7)
    for i in rng.integers(0, len(cx_), 260):  # кучері-кільця з бліком зверху-зліва
        x, y = float(cx_[i]), float(cy_[i])
        r = rng.uniform(9, 19)
        a0 = rng.uniform(0, 6.3)
        turn = rng.uniform(2.2, 4.4) * rng.choice([-1, 1])
        arc = np.array([(x + np.cos(a0 + turn * k) * r * (1 - .35 * k), y + np.sin(a0 + turn * k) * r * (1 - .35 * k)) for k in np.linspace(0, 1, 14)])
        lit = np.clip(1.15 - np.hypot(x - 640, y - 330) / 560, 0, 1)
        stroke(img, arc + [2, 4], 6, hexc('#10080a'), .7)
        stroke(img, arc, 3.6, ramp(np.full((1, 1), .22 + .46 * lit + rng.uniform(-.06, .08), np.float32), HAIR)[0, 0], .75)
    top = hair * np.clip((760 - yy) / 300, 0, 1) * np.clip(.35 + (gray - .06) * 5, 0, 1)
    flow_strokes(img, top, ang_curl, 900, 30, 2.0, hairc(.5, .46), .7, curl=4)
    edge = hair * (1 - cv2.erode(hair, np.ones((17, 17), np.uint8)))
    edge *= (blur(person, 6) < .93)

    if not layers:
        draw_eyes(img, lm)

    # --- лінії форми ---
    ink = hexc('#451a22')

    def line(ids, w, a, off=(0, 0), col=ink):
        stroke(img, spline(lm[ids]) + np.array(off, np.float32), w, col, a)

    line([98, 97, 2], 3, .25)
    line([2, 326, 327, 294], 3.4, .35)
    line([49, 48, 64], 3, .3)
    line([78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308], 4, .6)
    line([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], 2.6, .35)
    line([181, 84, 17, 314, 405], 3, .22, (0, 9))

    # --- вухо: лінії раковини ---
    ear = [(392, 850), (356, 835), (338, 880), (342, 950), (362, 1005), (392, 1030)]
    stroke(img, spline(ear), 5, ink, .5)
    stroke(img, spline([(398, 925), (378, 940), (372, 975), (392, 1000), (408, 985)]), 4, ink, .45)

    # --- силуетні та внутрішні контури ---
    def contour(mask, w, col, a, lo_y=0, hi_y=10 ** 6):
        cs, _ = cv2.findContours((mask > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for c_ in cs:
            if len(c_) < 120:
                continue
            p = c_[:, 0, :].astype(np.float32)
            for i in range(0, len(p), 26):
                seg = p[i:i + 34:3]
                if len(seg) > 3 and lo_y < seg[:, 1].mean() < hi_y and 3 < seg[:, 0].mean() < W - 4:
                    stroke(img, seg, w * rng.uniform(.6, 1.2), col, a)

    contour(face, 3.4, hexc('#3a141e'), .5, 560, 1420)
    contour(cloth, 5, hexc('#0d030a'), .75)
    contour(neck, 3, hexc('#3a141e'), .45, 1100, 1900)

    if not layers:
        draw_glasses(img, skin)

    # --- гудзики ---
    for bx, by, br in ((451, 1712, 23), (769, 1918, 25)):
        over(img, hexc('#2b2430'), poly_mask(src.shape, cv2.ellipse2Poly((bx, by), (br, br + 3), 0, 0, 360, 10)))
        stroke(img, spline([(bx - br + 6, by - 3), (bx - 4, by - br + 6), (bx + 10, by - br + 8)]), 4, hexc('#cfc4d8'), .9)

    if layers:
        black, white = np.zeros_like(img), np.ones_like(img)
        draw_glasses(black, skin)
        draw_glasses(white, skin)
        ga = np.clip(1 - (white - black).mean(axis=2), 0, 1)
        lid = np.median(img[(skin > .9) & (np.abs(yy - lm[27, 1] + 6) < 6) & (np.abs(xx - lm[27, 0]) < 40)], axis=0)
        np.savez_compressed(f'{layers}/rig.npz', base=(np.clip(img, 0, 1) * 255).astype(np.uint8),
                            glass=(np.clip(black, 0, 1) * 255).astype(np.uint8), glass_a=(ga * 255).astype(np.uint8),
                            person=(person * 255).astype(np.uint8), hair=(hair * 255).astype(np.uint8),
                            face=(face * 255).astype(np.uint8), neck=(neck * 255).astype(np.uint8),
                            cloth=(cloth * 255).astype(np.uint8), lm=lm, lm3=np.load(landmarks), lid=lid)
        return
    compose(img, person, hair, edge, ang_curl, gray, out)


def compose(img, person, hair, edge, ang_curl, gray, out):
    """Фон, кіношне світло, пушок волосся, фінальна обробка. Канвас 9:16."""
    H, W = person.shape
    CH, oy = int(W * 16 / 9), 430
    canvas = np.zeros((CH, W, 3), np.float32)
    yy, xx = np.mgrid[0:CH, 0:W].astype(np.float32)
    bg = ramp(yy / CH, [(0, '#090a14'), (.3, '#141a2e'), (.7, '#0d0e1a'), (1, '#050409')])
    canvas[:] = bg
    glow = np.exp(-(((xx - W * .62) / 620) ** 2 + ((yy - 1050) / 700) ** 2))
    canvas += glow[..., None] * hexc('#8a5a22') * .75
    for _ in range(420):  # фактура фону широким пензлем
        x, y = rng.uniform(0, W), rng.uniform(0, CH)
        a = -1.0 + rng.uniform(-.25, .25)
        d = np.array([np.cos(a), np.sin(a)]) * rng.uniform(80, 260)
        c = canvas[int(y), int(x)] * rng.uniform(.75, 1.4)
        stroke(canvas, np.array([[x, y] + d * k for k in np.linspace(0, 1, 6)]), rng.uniform(18, 60), c, .32)

    def place(a):
        o = np.zeros((CH, W) + a.shape[2:], np.float32)
        h = min(H, CH - oy)
        o[oy:oy + h] = a[:h]
        return o

    alpha = place(person)
    alpha_full = alpha
    fg = place(img)

    # кіношне світло: тепла сторона зліва згори, холодна тінь справа
    key = np.clip(1.12 - np.hypot((xx - 420) / 1500, (yy - 900) / 2600) * .5, .7, 1.12)
    fg *= key[..., None] * np.array([.97, .99, 1.03], np.float32)
    shade = np.clip((xx - 900) / 650, 0, 1)
    fg = fg * (1 - shade[..., None] * (1 - np.array([.80, .66, .66], np.float32)))

    def rim(dx, dy, col, a, soft):
        m = cv2.warpAffine(alpha, np.float32([[1, 0, dx], [0, 1, dy]]), (W, CH), borderMode=cv2.BORDER_REPLICATE)
        r = np.clip(alpha - m, 0, 1)
        r = np.maximum(blur(r, 1.2), blur(r, soft) * .8) * alpha
        return 1 - (1 - fg) * (1 - np.clip(r * a, 0, 1)[..., None] * hexc(col))

    fg = rim(-15, 7, '#ffb452', .62, 14)
    fg = rim(18, 4, '#6f9dff', .6, 8)

    fade = np.clip((oy + H - 10 - yy) / 300, 0, 1)
    over(canvas, fg, alpha * fade)

    # пушок і окремі завитки по краю зачіски
    e = place(edge)
    ys, xs = np.nonzero(e > .4)
    ang = place(ang_curl)
    for i in rng.integers(0, len(xs), 1100):
        p = np.array([xs[i], ys[i]], np.float32)
        a = ang[ys[i], xs[i]] + rng.uniform(-.8, .8)
        d = np.array([np.cos(a), np.sin(a)])
        if d[1] > 0:
            d = -d
        n = np.array([-d[1], d[0]])
        ln = rng.uniform(10, 30)
        pts = [p + d * ln * k + n * np.sin(k * rng.uniform(3, 6)) * 5 for k in np.linspace(0, 1, 7)]
        warm = xs[i] > W * .56
        col = hexc('#a8713a') if (warm and rng.random() < .5) else hexc('#1d1013')
        stroke(canvas, pts, rng.uniform(1.2, 2.6), col, .85)

    # золоті «нитки» дотику
    gold = np.zeros_like(canvas)
    for k in range(9):
        x0, y0 = rng.uniform(-100, W * .5), rng.uniform(2620, 3050)
        rise, amp, fq = rng.uniform(200, 480), rng.uniform(50, 130), rng.uniform(3.5, 6)
        pts = [(x0 + t * 1900, y0 - t * rise + np.sin(t * fq + k) * amp) for t in np.linspace(0, 1, 90)]
        stroke(gold, pts, rng.uniform(3, 9), hexc('#ffbe55'), rng.uniform(.3, .75))
    for _ in range(380):
        x, y = rng.uniform(0, W), rng.uniform(0, CH)
        if 300 < x < 1400 and 500 < y < 2100:
            continue
        cv2.circle(gold, (int(x), int(y)), int(rng.uniform(1, 5)), (hexc('#ffd489') * rng.uniform(.3, 1)).tolist(), -1, cv2.LINE_AA)
    canvas += gold + blur(gold, 14) * 1.2

    canvas = np.clip(canvas, 0, 1)
    bright = np.clip(canvas - .72, 0, 1)
    canvas = 1 - (1 - canvas) * (1 - blur(bright, 18) * .7)
    vig = 1 - np.clip(np.hypot((xx - W / 2) / (W * .9), (yy - CH * .45) / (CH * .72)) - .5, 0, 1) * .7
    canvas *= vig[..., None]
    sharp = canvas + (canvas - blur(canvas, 2)) * .45
    grain = blur(rng.standard_normal((CH, W)).astype(np.float32), .7) * .022
    res = np.clip(sharp + grain[..., None], 0, 1)
    cv2.imwrite(out, (res * 255).astype(np.uint8))

    # чорнило + золото: колір лишається тільки там, де вже «торкнулось» золото
    lum = cv2.cvtColor(res.astype(np.float32), cv2.COLOR_BGR2GRAY)
    s_curve = np.clip((lum - .5) * 1.18 + .5, 0, 1)
    ink = ramp(s_curve, [(0, '#07070b'), (.4, '#4b4a52'), (.7, '#a9a5a2'), (1, '#f7f2ea')])
    gilt = ramp(s_curve, [(0, '#120a04'), (.35, '#6b3f0c'), (.62, '#d59a2c'), (.85, '#ffd978'), (1, '#fff6d8')])
    touch = np.clip((yy - 1780 + (xx - W / 2) * .35 + blur(rng.standard_normal((CH, W)).astype(np.float32), 30) * 2600) / 260, 0, 1)
    g_ = blur(gold, 3).max(axis=2)
    m = np.clip(touch * np.clip(alpha_full + g_ * 3, 0, 1) + g_ * 2.5, 0, 1)[..., None]
    rim_w = np.clip((xx - W * .5) / (W * .2), 0, 1) * np.clip(blur(alpha_full, 14) * (1 - blur(alpha_full, 14)) * 4, 0, 1)
    m = np.maximum(m, rim_w[..., None])
    mono = ink * (1 - m) + gilt * m
    cv2.imwrite(out.replace('.png', '_ink.png'), (np.clip(mono, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    if len(sys.argv) > 5 and sys.argv[4] == '--layers':
        main(*sys.argv[1:4], None, layers=sys.argv[5])
    else:
        main(*sys.argv[1:5])
