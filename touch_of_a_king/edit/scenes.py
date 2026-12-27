"""19 кадрів за SCENARIO.md. Кожна функція: (t — час відео, u — час від початку кадру) -> кадр."""
from functools import lru_cache

import cv2
import numpy as np

import actors
import levy
from acting import K, alive, pulse
from eye import macro_eye
from fx import (GILT, H, INK, W, XX, YY, Layer, add, affine_frame, blur, chroma, comp, dir_blur, dust, ease_io, ease_out,
                glow, hexc, lum, lut, noise, over, rays, ring, shards, smooth, text_layer, to_gilt, to_ink, zoom_blur)
from pieces import piece, turning
from world import board, clock, design, project, sky, stand


def B(k):
    return .144 + k * (60 / 101.25)


def blank(c='#000000'):
    return np.ones((H, W, 3), np.float32) * hexc(c)


# ---------- персонаж ----------
def put_levy(img, x, y, s, rot=0.0, mode='color', warm=1.0, cool=1.0, key=1.0, gold=None, warm_col='#ffb452',
             cool_col='#6f9dff', blur_s=0.0, alpha=1.0, t=None, **face):
    """Затверджений образ у кадрі. mode: color | ink. gold: маска кадру, де він уже золотий."""
    lay = levy.rig().render(**(face if t is None else alive(t, face)))
    rgb, a = lay.warp(x, y, s, rot)
    plain = rgb / np.maximum(a, 1e-3)[..., None]
    if mode == 'ink':
        rgb = to_ink(np.clip(plain, 0, 1), 1.14) * a[..., None]
        warm_col, cool_col = '#f4efe6', '#b9c4d8'
    elif isinstance(mode, float):  # 0 = чорнило, 1 = колір
        ink = to_ink(np.clip(plain, 0, 1), 1.14) * a[..., None]
        rgb = ink * (1 - mode) + rgb * mode
    if gold is not None:
        g = to_gilt(np.clip(plain, 0, 1), 1.15, .17) * a[..., None]
        m = gold[..., None]
        rgb = rgb * (1 - m) + g * m
    rgb = levy.light(rgb, a, warm, cool, key, warm_col=warm_col, cool_col=cool_col)
    if blur_s:
        rgb, a = blur(rgb, blur_s), blur(a, blur_s)
    comp(img, rgb * alpha, a * alpha)
    return a


def put_body(img, x, y, s, params, mode='ink', rot=0.0, arms=((8, 4), (8, 4)), spread=0, hi=1.0, rim=1.0,
             rim_col='#f4efe6', outline=0.0, blur_s=0.0, legs=None, alpha=1.0, t=None, shrug=0.0, lean=0.0):
    if t is not None:
        params = alive(t, params)
        shrug += .12 * np.sin(t * 2.5)
        lean += .5 * np.sin(t * 1.4)
    lay = actors.body(params, arms=arms, spread=spread, hi=hi, legs=legs, shrug=shrug, lean=lean)
    rgb, a = lay.warp(x, y, s / hi, rot)
    plain = np.clip(rgb / np.maximum(a, 1e-3)[..., None], 0, 1)
    if mode == 'ink':
        rgb = to_ink(plain, 1.12) * a[..., None]
    elif isinstance(mode, float):
        rgb = to_ink(plain, 1.12) * a[..., None] * (1 - mode) + rgb * mode
    if rim:
        from fx import rim as rimf
        rgb = rimf(rgb, a, -max(2, 13 * s), 4 * s, rim_col, .75 * rim, max(3, 14 * s))
        rgb = rimf(rgb, a, max(2, 10 * s), 3 * s, '#9fb4ff' if mode != 'ink' else '#cfd6e6', .3 * rim, max(3, 10 * s))
    if outline:
        d = cv2.dilate(a, np.ones((17, 17), np.uint8))
        over(img, hexc('#fbf7ef'), np.clip(d - a, 0, 1) * outline)
    if blur_s:
        rgb, a = blur(rgb, blur_s), blur(a, blur_s)
    comp(img, np.clip(rgb, 0, 1) * alpha, a * alpha)


def glint_on(img, alpha_mask, prog, y=860, strength=.5):
    """Світлова смуга, що ковзає по окулярах."""
    if not 0 < prog < 1:
        return
    gx = -300 + prog * 1900
    band = np.exp(-((XX + (YY - y) * .6 - gx) / 60) ** 2) + .5 * np.exp(-((XX + (YY - y) * .6 - gx - 140) / 22) ** 2)
    img += (band * np.exp(-((YY - y) / 150) ** 2) * alpha_mask * strength)[..., None]


def gold_pieces(img, t, items, mat='gold', spin=1.0):
    """Фігури в повітрі: (назва, x, y, розмір, розмиття, фаза)."""
    for name, x, y, s, bl, ph in items:
        lay = piece(name, mat)
        dy = np.sin(t * 1.7 + ph) * 26
        rot = np.sin(t * .9 * spin + ph * 2) * 28 + (ph - 3) * 9
        lay.draw(img, x, y + dy, s, rot, blur_s=bl)


# ---------- 01: Stand still ----------
FIELD = [('king', 'black', -3.4, 10, 5.4), ('queen', 'white', 3.6, 12, 5.0), ('bishop', 'black', 2.7, 8.5, 2.6),
         ('rook', 'white', -2.6, 7.4, 2.0), ('knight', 'black', -5.2, 15, 3.6), ('rook', 'black', 5.8, 17, 3.0),
         ('pawn', 'white', -1.7, 5.4, 1.1), ('pawn', 'black', 1.9, 6.6, 1.1), ('pawn', 'white', 3.2, 6.0, 1.1),
         ('bishop', 'white', -1.8, 13, 2.6), ('king', 'white', 7.5, 24, 6.0), ('queen', 'black', -8, 24, 6.0)]


def field(img, cam, level=None, center=(0, 6), t=0.0, haze='#8a8581'):
    """Фігури на дошці від далеких до близьких. level(відстань) -> скільки фігура вже золота."""
    for name, mat, X, Z, h in sorted(FIELD, key=lambda f: -f[3]):
        lay = None
        if level is not None:
            lv = level(np.hypot(X - center[0], Z - center[1]))
            if lv > 0:
                lay = turning(name, min(lv, 1.0), mat)
        stand(img, cam, name, mat, X, Z, h, layer=lay, haze=hexc(haze))


def s01(t, u):
    p = ease_io(u / B(3))
    cam = dict(x=0.0, z=-2.2 + p * 2.3, yh=820, f=1000, hc=2.0)
    img = sky(t, 'mono', 820, (540, 560), 470, .62)
    clock(img, 850, 300, 330, t * .5, t * 2.2, .16)
    clock(img, 130, 560, 190, -t * .7, -t * 3, .12)
    board(img, cam)
    field(img, cam)
    sx, sy, s = project(cam, 0, 6)
    hpx = 3.3 * s
    face = dict(blink=1, smile=K(t, (.4, .1), (1.5, .5)), pitch=K(t, (0, 9), (.9, 7), (1.7, -6)),
                yaw=K(t, (.3, -9), (1.1, 6), (1.8, 0)), brow_l=K(t, (1.0, 0), (1.5, .6)), brow_r=K(t, (1.0, 0), (1.5, .6)))
    breath = K(t, (.5, 0), (1.3, 1), (1.85, .15))
    put_body(img, sx, sy - hpx * .795, hpx / 2150, face, mode='ink', rim=1.0, t=t, shrug=breath,
             arms=((8 + 9 * breath, 4 + 5 * breath), (8 + 9 * breath, 4 + 5 * breath)))
    dust(img, t, 1, 90, vel=(12, -40), size=(1, 3), color='#e9e4da', alpha=.55)
    stand(img, cam, 'pawn', 'black', -1.05, 2.4, 1.0, reflect=0)
    # поява з чорнильного виплеску
    k = ease_out((u + .1) / .45, 2)
    if k < 1:
        m = smooth(k * 1.9 - .06, k * 1.9 + .06, np.hypot((XX - 540) / 900, (YY - 1000) / 1100) + (noise(5, 0, 0, 2, 2) - .5) * 1.1)
        over(img, hexc('#040306'), m)
    return img


# ---------- 02: eyes closed ----------
def s02(t, u):
    hard = t >= B(4)
    uu = t - B(4) if hard else u
    img = blur(sky(t, 'night', 1300, (700, 520), 620, .45), 9)
    clock(img, 830, 560, 520, t * .4, t * 1.6, .09)
    dust(img, t, 2, 40, vel=(-25, -15), size=(2, 6), color='#d8d4e6', alpha=.3)
    push = ease_out(uu / .5, 3)
    s = (1.46 + .07 * push) if hard else (.98 + .09 * push)
    a = put_levy(img, 470 if hard else 548, 930 if hard else 890, s, rot=5 - 1.5 * push if hard else -3 + 1.5 * push,
                 mode='ink', warm=1.2, t=t,
                 blink=K(t, (2.2, 1.0), (2.32, .72), (2.44, 1.0)),  # повіки ворухнулись
                 yaw=K(t, (1.9, -12), (2.45, 7), (2.55, 9), (3.1, -5)), pitch=K(t, (1.9, 8), (2.5, -5), (2.75, -8), (3.1, 3)),
                 roll=K(t, (1.9, -4), (2.5, 3), (3.1, -2)), brow_l=K(t, (2.0, 0), (2.4, .9), (2.75, .1)),
                 brow_r=K(t, (2.0, 0), (2.4, .9), (2.75, .1)), jaw=K(t, (2.2, 0), (2.45, .12), (2.7, 0)),
                 furrow=K(t, (2.6, 0), (3.0, .7)), press=K(t, (2.7, 0), (2.95, .8)), smile=K(t, (2.5, .5), (2.8, 0)))
    glint_on(img, a, (t - 2.55) / .4, 930, .6)
    dust(img, t, 3, 14, vel=(-60, 25), size=(4, 11), color='#f4efe6', alpha=.22)
    return img


# ---------- 03: the world passes him by ----------
def _pass_layer(img, t, speed, seed, count, size, bl, mats, y_rng, shade=1.0):
    rng = np.random.default_rng(seed)
    lay_rgb = np.zeros((H, W, 3), np.float32)
    lay_a = np.zeros((H, W), np.float32)
    span = W + 1100
    names = ['king', 'queen', 'rook', 'bishop', 'knight', 'pawn']
    for i in range(count):
        name = names[int(rng.integers(0, 6))]
        mat = mats[int(rng.integers(0, len(mats)))]
        x = (rng.random() * span - t * speed * rng.uniform(.85, 1.15)) % span - 550
        y = rng.uniform(*y_rng)
        s = rng.uniform(*size)
        rot = rng.uniform(-35, 35) + t * rng.uniform(-60, 60)
        if -300 < x < W + 300:
            rgb, a = piece(name, mat).warp(x, y, s, rot)
            lay_rgb = lay_rgb * (1 - a[..., None]) + rgb
            lay_a = lay_a + a * (1 - lay_a)
    if bl:
        k = int(bl) | 1
        lay_rgb, lay_a = cv2.blur(lay_rgb, (k, 3)), cv2.blur(lay_a, (k, 3))
    comp(img, lay_rgb * shade, lay_a)


def s03(t, u):
    dur = B(8) - B(5)
    beats = sum(ease_out((t - B(k)) / .28, 3) for k in (5, 6, 7) if t > B(k))
    tt = u + beats * .34  # світ стрибає вперед на кожну долю
    img = sky(tt * 6, 'mono', 1500, (540, 800), 560, .5, speed=2)
    clock(img, (900 - tt * 420) % 1900 - 350, 520, 420, tt * 5, tt * 40, .3, tilt=-tt)
    clock(img, (1900 - tt * 620) % 1900 - 350, 1350, 300, tt * 7, tt * 55, .25, tilt=tt * 1.4)
    _pass_layer(img, tt, 900, 3, 16, (.22, .42), 25, ('white', 'black'), (300, 1650), .85)
    _pass_layer(img, tt, 1900, 4, 9, (.5, .75), 61, ('black', 'white'), (500, 1900))
    rng = np.random.default_rng(8)
    streak = np.zeros((H // 4, W // 4), np.float32)
    for i in range(46):
        y = int(rng.random() * H / 4)
        ln = rng.uniform(30, 150)
        x = (rng.random() * 500 - tt * rng.uniform(600, 1100)) % 500 - 160
        cv2.line(streak, (int(x), y), (int(x + ln), y), float(rng.uniform(.2, .7)), 1, cv2.LINE_AA)
    img += cv2.resize(streak, (W, H))[..., None] * .5
    i = 0 if t < B(6) else 1 if t < B(7) else 2
    sc, px, py, rr = ((.66, 545, 840, 0.0), (.86, 455, 900, -4.5), (.71, 610, 860, 3.5))[i]
    s = sc + .025 * ease_out((t - B(5 + i)) / .45)
    peek = K(t, (3.62, 0), (3.74, 1), (4.2, 1), (4.3, 0))  # одним оком за фігурою
    put_levy(img, px, py, s, rot=rr, mode='ink', warm=1.3, cool=1.2, t=t,
             blink=(1.0, 1.0 - .75 * peek) if peek > 0 else 1.0,
             gaze=K(t, (3.7, (.55, .05)), (4.22, (-.6, .1))),
             yaw=K(t, (3.11, -10), (3.6, 4), (3.72, 11), (4.25, -12), (4.45, -6), (4.89, 8)),
             pitch=K(t, (3.11, 3), (3.7, -5), (4.3, 6), (4.6, -6)), roll=K(t, (3.11, 3), (3.7, -5), (4.29, 4), (4.89, -3)),
             brow_r=K(t, (3.6, 0), (3.75, 1.0), (4.25, .7), (4.4, 0)), brow_l=K(t, (4.3, 0), (4.55, .5)),
             smirk=K(t, (4.3, 0), (4.5, .9)), smile=K(t, (3.11, .15), (4.89, .5)), shrug=pulse(t, B(7), .14, .35))
    _pass_layer(img, tt, 3100, 12, 4, (1.0, 1.45), 151, ('black',), (1250, 2300))
    return img


# ---------- 04: eye opens ----------
def s04(t, u):
    snap = ease_out((t - 5.26) / .13, 3)
    op = .0 + 1.12 * snap - .1 * ease_io((t - 5.5) / .3)
    pupil = 1.35 - .5 * ease_out((t - B(9)) / .18, 3)
    g = (-.12 * ease_out((t - 5.62) / .14), .02)
    img = macro_eye(op, g, pupil, gold=0.0, glint=(t - 5.5) / .5)
    img = lut(INK, (lum(img) - .46) * 1.16 + .47) * .82 + img * .18
    z = 1.0 + .16 * ease_io(u / 1.18) + .06 * snap
    return affine_frame(img, z, cx=540, cy=960)


# ---------- 05: nice clothes ----------
def s05(t, u):
    frz = 6.89
    if t >= B(12):
        uu = t - B(12)
        img = blur(sky(t, 'mono', 1500, (420, 700), 600, .6), 6)
        design(img, t * 1.5, .7, 600, 820, 1.0, .28, '#e9e4da')
        k = ease_out(uu / .35, 3)
        a = put_levy(img, 520 + 20 * k, 880, 1.22 - .1 * k, rot=-4 + 2.5 * k, mode='ink', warm=1.3, t=t,
                     smile=K(t, (7.26, .1), (7.55, .8)), smirk=K(t, (7.26, .4), (7.5, 1.0)),
                     brow_r=K(t, (7.26, .1), (7.4, 1.3), (7.85, .8)), brow_l=K(t, (7.26, 0), (7.45, -.35)),
                     gaze=K(t, (7.26, (0, .15)), (7.42, (-.55, 0)), (7.56, (-.55, 0)), (7.68, (0, 0))),
                     yaw=K(t, (7.26, -12), (7.5, -5), (7.85, 9)), pitch=K(t, (7.26, 7), (7.5, -5), (7.85, 0)),
                     roll=K(t, (7.26, 0), (7.6, -6)))
        glint_on(img, a, (uu - .08) / .3, 880, .7)
        dust(img, t, 5, 50, vel=(20, -90), size=(2, 6), color='#f4efe6', alpha=.4)
        return img
    tt = frz if frz <= t < frz + .26 else (t - .26 if t >= frz + .26 else t)
    p = ease_io((tt - B(10)) / (frz - B(10)))
    img = sky(tt, 'mono', 1500, (540, 760), 600, .62)
    design(img, tt * 1.5, .5, 540, 780, .8, .22, '#e9e4da')
    s = 1.55 - .25 * p
    y = -90 + p * 700  # камера їде від взуття й костюма вгору до обличчя
    face = dict(smile=K(tt, (6.3, .1), (6.95, .8)), smirk=K(tt, (6.7, 0), (6.9, .9)),
                brow_r=K(tt, (6.7, 0), (6.87, 1.2)), brow_l=K(tt, (6.3, -.3), (6.8, -.3), (6.95, .5)),
                gaze=K(tt, (6.1, (.1, .65)), (6.6, (.1, .65)), (6.78, (0, 0))),  # оглядає костюм, тоді на глядача
                pitch=K(tt, (6.1, 11), (6.6, 10), (6.85, -6), (7.2, -2)), yaw=K(tt, (6.1, 7), (6.6, -5), (6.9, 6)),
                roll=K(tt, (6.6, 0), (6.9, -6)))
    tug = pulse(tt, 6.42, .1, .14) + pulse(tt, 6.66, .1, .2)  # поправляє піджак на грудях
    reach = K(tt, (6.07, 0), (6.4, 1), (6.92, 1), (7.2, .25))
    frozen = frz <= t < frz + .26
    if frozen:
        over(img, hexc('#f4efe6'), .1)
        m = smooth(.02, -.02, np.hypot((XX - 540) / 700, (YY - 800) / 850) - .72 + (noise(17, 0, 0, 2.5, 2.5) - .5) * .8)
        over(img, hexc('#08070b'), m)
    put_body(img, 540, y, s, face, mode='ink', hi=1.5, rim=.55, outline=1.0 if frozen else 0.0, t=tt,
             arms=((10 + 8 * p, 6 + 6 * tug), (14 + 24 * reach - 3 * tug, -138 * reach - 9 * tug)),
             shrug=.8 * pulse(tt, 6.4, .2, .4), lean=K(tt, (6.07, 2), (6.9, -2.5)))
    dust(img, tt, 5, 60, vel=(20, -90), size=(2, 5), color='#f4efe6', alpha=.4)
    return img


# ---------- 06: if I fall, I think I fly ----------
def s06(t, u):
    fly_t = 8.80
    f = ease_out((t - fly_t) / .5, 3)
    fall = ease_io((t - B(13)) / (fly_t - B(13)))
    img = sky(t * 3, 'night' if t < fly_t else 'mono', 1700, (540, 700 - 500 * f), 640, .35 + .4 * f, speed=2)
    spin = -t * 55 + 140 * f
    clock(img, 540, 1150 + 900 * f, 700 + 120 * fall, t * 4, t * 30, .34, tilt=np.radians(spin))
    rng = np.random.default_rng(14)
    names = ['king', 'queen', 'rook', 'bishop', 'knight', 'pawn']
    scroll = -(t - B(13)) * 620 if t < fly_t else -(fly_t - B(13)) * 620 + (t - fly_t) * 3400
    for i in range(12):
        x = 90 + rng.random() * 900
        y = (rng.random() * 2500 + scroll * rng.uniform(.7, 1.2)) % 2500 - 300
        s = rng.uniform(.16, .5)
        rot = rng.uniform(0, 360) + t * rng.uniform(-160, 160)
        piece(names[i % 6], 'black' if i % 3 else 'white').draw(img, x, y, s, rot, blur_s=2.5 if s > .38 else 0)
    if t >= fly_t:
        img = dir_blur(img, 0, 46 * (1 - f) + 14)
    def pose(tm):
        f_ = ease_out((tm - fly_t) / .5, 3)
        fl_ = ease_io((tm - B(13)) / (fly_t - B(13)))
        rot_ = -105 * fl_ * (1 - f_)
        s_ = .9 - .2 * fl_ + .16 * f_
        x_ = 540 + 110 * fl_ * (1 - f_)
        y_ = 760 + 110 * fl_ - 180 * f_ - max(0, tm - 9.3) * 900
        c = 330 * s_  # крутимо навколо центра тіла, а не шиї
        r = np.radians(rot_)
        return x_ + np.sin(r) * c, y_ + c - np.cos(r) * c, s_, rot_

    flail = 1 - f
    arms = ((128 - 100 * f + 26 * np.sin(t * 13) * flail, 28 - 20 * f + 34 * np.sin(t * 13 + 1.2) * flail),
            (112 - 90 * f + 26 * np.sin(t * 11 + 2) * flail, 40 - 30 * f + 34 * np.sin(t * 11 + 3.4) * flail))
    face = dict(jaw=K(t, (7.9, .15), (8.15, .95), (8.75, .8), (8.95, .25), (9.6, .1)), wide=K(t, (7.9, .3), (8.15, 1.1), (8.75, 1), (8.95, 0)),
                brow_l=K(t, (7.9, .3), (8.15, 1.3), (8.75, 1.1), (9.0, .2)), brow_r=K(t, (7.9, .3), (8.15, 1.3), (8.75, 1.1), (9.0, .6)),
                inner=K(t, (8.0, 0), (8.3, .8), (8.8, 0)), smile=K(t, (8.75, 0), (9.0, 1.0)), squint=K(t, (8.8, 0), (9.1, .5)),
                gaze=K(t, (7.9, (0, 0)), (8.2, (-.4, .55)), (8.6, (.4, .5)), (8.9, (0, -.3)), (9.4, (0, 0))),
                yaw=K(t, (7.9, 0), (8.2, -12), (8.6, 12), (9.0, 0), (9.6, 8)), pitch=K(t, (8.0, 0), (8.3, 9), (8.8, 6), (9.1, -10)))
    kick = np.sin(t * 7) * 6
    legs = ((34 + kick, 62), (12 - kick, 28)) if t < fly_t else ((6 + 20 * (1 - f), 10 * (1 - f)), (10, 44 * f))
    if B(13) + .15 < t < fly_t + .25:
        for lag, al in ((.13, .14), (.065, .26)):
            gx, gy, gs, gr = pose(t - lag)
            put_body(img, gx, gy, gs, face, mode='ink', rot=gr, arms=arms, legs=legs, rim=0, alpha=al, t=t - lag)
    px, py, ps, pr = pose(t)
    put_body(img, px, py, ps, face, mode='ink', rot=pr, arms=arms, legs=legs, rim=.6, t=t,
             shrug=1.0 - f, lean=-5 * flail)
    dust(img, t, 6, 70, vel=(0, -1500 if t < fly_t else 2600), size=(1, 4), color='#f4efe6', alpha=.6, swirl=6)
    return img


# ---------- 07: Touch me ----------
def _close_cam(t):
    return dict(x=0.0, z=0.0, yh=780, f=1350, hc=1.15)


def s07(t, u):
    hit = 10.46
    th = hit if hit <= t < hit + .17 else (t - .17 if t >= hit + .17 else t)
    cam = _close_cam(t)
    g = ease_out((th - hit) / .75, 2) if th > hit else 0.0
    img = sky(th * .5, 'mono', 800, (540, 620), 420, .55)
    board(img, cam, wave=(0, 3.4, g * 2.6) if g else None, mode='mono')
    stand(img, cam, 'rook', 'white', -2.6, 8, 1.8)
    stand(img, cam, 'queen', 'white', 2.4, 7, 2.2)
    stand(img, cam, 'pawn', 'white', -1.2, 5.5, 1.1)
    img = blur(img, 4.5)
    seen = K(th, (10.42, 0), (10.56, 1))
    put_levy(img, 235, 500, .5 + .03 * ease_io(u / 1.5), rot=4, mode='ink', warm=.5 + seen, cool=.8, blur_s=1.2, t=t,
             alpha=.94 * float(smooth(0, .25, u)),
             gaze=K(th, (9.63, (.75, -.25)), (10.0, (.65, .15)), (10.46, (.55, .65))),
             yaw=K(th, (9.63, 3), (10.46, 12), (10.65, 7)), pitch=K(th, (9.63, -3), (10.46, 8), (10.62, -3), (11.19, 2)),
             roll=K(th, (9.63, 2), (10.46, -5)), furrow=.6 * (1 - seen), press=.6 * (1 - seen), wide=1.1 * seen,
             brow_l=K(th, (10.0, -.2), (10.46, 0), (10.58, 1.2)), brow_r=K(th, (10.0, .3), (10.46, .2), (10.58, 1.3)),
             jaw=K(th, (10.46, 0), (10.6, .7), (11.0, .45)))
    ks = 1.06
    kx, ky = 470, 1700
    top = ky - 1040 * ks
    lay = turning('king', -.34 * g, 'black', 2.0, hot=1.2) if g else piece('king', 'black', 2.0)
    lay.draw(img, kx, ky, ks / 2)
    ap = ease_io((th - B(16)) / (hit - B(16)))
    fx_, fy_ = kx + 26 + (1 - ap) * 430, top + 6 - (1 - ap) * 380
    hand = actors.cursed('point', .075 * g, hot=1.0)
    hand.draw(img, fx_, fy_ + np.sin(t * 9) * 3 * (1 - ap), .84, rot=2 * (1 - ap))
    if th >= hit:
        d = t - hit
        cx, cy = kx + 26, top + 14
        ring(img, cx, cy, 40 + ease_out(d / .7) * 900, 9 + d * 30, '#ffd27a', max(0, 1 - d / .7), .55)
        ring(img, cx, cy, 20 + ease_out(d / .5) * 420, 5, '#fff3c8', max(0, 1 - d / .45))
        img += (np.exp(-((XX - cx) ** 2 + (YY - cy) ** 2) / (2 * (60 + 40 * np.exp(-d * 8)) ** 2)) * (.45 + np.exp(-d * 6)))[..., None] * hexc('#ffc860')
        shards(img, d - .02, 11, 60, cx, cy, 900, (4, 18), grav=900)
    z = 1.0 + .14 * ease_io(u / 1.56) + (.07 if hit <= t < hit + .17 else 0)
    return affine_frame(img, z, cx=496, cy=top + 40)


# ---------- 08: Midas ----------
def s08(t, u):
    p = ease_out(u / .7, 2)
    img = sky(t * 2, 'gold', 1500, (540, 800), 560, .42)
    img = img * .75
    rays(img, 540, 820, t, 16, '#ffcf6a', .28, .6)
    put_levy(img, 225, 520, .62, rot=-7, mode='color', warm=1.6, cool=.4, t=t,
             gaze=K(t, (11.19, (.6, .5)), (11.6, (.5, -.15)), (11.95, (0, 0))),
             yaw=K(t, (11.19, 10), (11.6, 5), (11.99, -4)), pitch=K(t, (11.19, 8), (11.7, -7)),
             wide=K(t, (11.19, 1.0), (11.6, .7), (11.95, 0)), brow_l=K(t, (11.19, 1.1), (11.6, .7), (11.95, .2)),
             brow_r=K(t, (11.19, 1.2), (11.95, .9)), jaw=K(t, (11.19, .65), (11.55, .4), (11.8, .1)),
             smile=K(t, (11.4, 0), (11.85, 1.0)))
    lay = turning('king', -(.34 + .7 * p), 'black', 2.0, hot=1.3)
    lay.draw(img, 540 + 30 * u, 2720 - 90 * p, 1.15 + .06 * u, rot=-7 + 12 * p)
    shards(img, u, 21, 46, 540, 700, 1100, (5, 22), grav=700, alpha=.95)
    dust(img, t, 7, 110, vel=(0, -260), size=(2, 6), alpha=.9)
    return img


# ---------- 09: make me part of your ----------
def s09(t, u):
    second = t >= B(21)
    uu = t - B(21 if second else 20)
    name, mat = ('knight', 'white') if second else ('pawn', 'black')
    side = -1 if second else 1
    cam = dict(x=side * (.5 - uu * .5), z=uu * 1.2, yh=700, f=1350, hc=1.5)
    g = ease_out(uu / .42, 2)
    img = sky(t, 'mono', 700, (540 - side * 200, 420), 420, .4)
    goldsky = sky(t, 'gold', 700, (540 - side * 200, 420), 460, .5)
    img = img * (1 - .75 * g) + goldsky * .75 * g
    board(img, cam, wave=(0, 3.6, .4 + g * 5), mode='mono')
    stand(img, cam, 'rook', 'gold', -2.2 * side, 7.5, 2.0)
    stand(img, cam, 'bishop', 'white' if second else 'black', 2.6 * side, 8.5, 2.4)
    img = blur(img, 2.5)
    sx, sy, s = project(cam, 0, 3.0)
    lay = turning(name, g, mat, 2.0, hot=1.4)
    rot = side * (-9 * (1 - ease_out(uu / .2))) - (5 * ease_out((uu - .1) / .3) if second else 0)
    lay.draw(img, sx, sy + 90, .72 if second else .98, rot=rot)
    ring(img, sx, sy + 90, 60 + ease_out(uu / .45) * 800, 10, '#ffd27a', max(0, .9 - uu / .5), .28)
    shards(img, uu, 31 + second, 34, sx, sy - 300, 800, (4, 15), grav=600)
    dust(img, t, 8 + second, 70, vel=(side * 60, -220), size=(2, 5), alpha=.85)
    return img


# ---------- 10: design ----------
def s10(t, u):
    p = u / (B(24) - B(22))
    cam = dict(x=0.0, z=-2.6 + 2.8 * ease_io(p), yh=930 - 40 * p, f=950, hc=3.0 - .5 * p)
    R = 1.0 + ease_out(p, 2) * 22
    g = ease_out(p * 1.3, 2)
    img = sky(t, 'mono', 900, (540, 600), 520, .35) * (1 - g) + sky(t, 'gold', 900, (540, 600), 560, .52) * g
    design(img, t * 1.4, ease_out(p * 1.15, 2), 540, 560, .78, .95)
    board(img, cam, wave=(0, 6, R), mode='mono', fog=hexc('#8a8581') * (1 - g) + hexc('#c98a2a') * g)
    field(img, cam, level=lambda d: (R - d) / 2.5, haze='#b9872f')
    sx, sy, s = project(cam, 0, 5.2)
    hpx = 3.9 * s
    up = ease_io((t - B(22) - .1) / .7)
    face = dict(smile=K(t, (13.3, .1), (14.2, 1.0)), jaw=K(t, (13.3, 0), (13.6, .45), (14.2, .2)),
                gaze=K(t, (13.2, (0, .5)), (13.45, (-.7, -.4)), (13.9, (.7, -.55)), (14.25, (0, -.1))),
                brow_l=K(t, (13.2, 0), (13.5, 1.0)), brow_r=K(t, (13.2, 0), (13.5, 1.1)),
                yaw=K(t, (13.2, 0), (13.45, -13), (13.95, 13), (14.3, 0)), pitch=K(t, (13.2, 8), (13.7, -11), (14.3, -4)),
                roll=K(t, (13.2, 0), (13.6, -5), (14.0, 5)))
    wave = 7 * np.sin(t * 5.3)
    put_body(img, sx, sy - hpx * .795, hpx / 2150, face, mode=float(g), rim=1.2, rim_col='#ffd27a', t=t,
             arms=((9 + 62 * up + wave, 6 + 48 * up), (9 + 62 * up - wave, 6 + 48 * up)), shrug=.9 * up, lean=-2 * up)
    ring(img, sx, sy, R * 70, 14, '#ffd27a', .7 * (1 - p), .24)
    dust(img, t, 10, 120, vel=(10, -170), size=(1, 4), alpha=.9)
    return img


# ---------- 11: None to guide us ----------
def s11(t, u):
    p = u / (B(27) - B(24))
    img = sky(t, 'gold', 1600, (540, 760), 560, .4, speed=2) * .82
    rays(img, 540, 800, t, 14, '#ffd27a', .4, .35)
    design(img, t * .8 + u * .4, 1.0, 540, 800, 1.05 + .08 * p, .55)
    gold_pieces(img, t, [('rook', 120, 560 - 60 * p, .2, 3.0, 1), ('bishop', 960, 470 - 40 * p, .22, 3.0, 4),
                         ('knight', 930, 1180, .3, 1.2, 2), ('pawn', 110, 1220, .26, 1.2, 5)])
    i = 0 if t < B(25) else 1 if t < B(26) else 2
    sc, px, py, rr = ((.83, 540, 850, -3.5), (1.34, 470, 930, 4.5), (1.0, 615, 850, -6.0))[i]
    s = sc + .06 * ease_out((t - B(24 + i)) / .5)
    lookup = ease_out((t - 14.74) / .25)
    put_levy(img, px, py, s, rot=rr + 1.5 * p, mode='color', warm=1.5, cool=.8, t=t,
             gaze=K(t, (14.4, (-.75, -.15)), (14.7, (-.6, .1)), (14.85, (.1, -.5)), (15.0, (.7, -.1)), (15.4, (.55, .2)),
                    (15.6, (-.2, 0)), (15.95, (0, 0))),
             yaw=K(t, (14.37, -13), (14.75, -7), (14.96, 12), (15.45, 6), (15.6, -8), (16.1, 2)),
             pitch=K(t, (14.37, 4), (14.75, -9), (14.96, 3), (15.55, 8), (15.9, -5)),
             roll=K(t, (14.37, -3), (14.96, 5), (15.55, -6), (16.1, -1)),
             furrow=K(t, (14.37, 1.0), (14.75, .2), (14.96, .9), (15.55, 1.0), (15.95, .3)),
             brow_l=K(t, (14.7, -.4), (14.85, .8), (15.05, -.3), (15.9, .5)), brow_r=K(t, (14.7, -.2), (14.85, 1.1), (15.05, .2), (15.9, .9)),
             press=K(t, (14.96, 0), (15.2, .8), (15.55, 0)), jaw=K(t, (14.7, 0), (14.85, .35), (15.0, 0), (15.7, .15)),
             frown=K(t, (15.4, 0), (15.65, .8), (16.0, 0)), squint=K(t, (15.0, 0), (15.2, .6), (15.55, 0)))
    gold_pieces(img, t, [('queen', 40 - 90 * p, 1760, .75, 9, 3), ('king', 1070 + 90 * p, 1900, .8, 9, 6)])
    dust(img, t, 12, 90, vel=(0, -330), size=(2, 7), alpha=.85)
    return img


# ---------- 12: I feel ----------
def s12(t, u):
    p = u / (B(29) - B(27))
    img = sky(t, 'gold', 1900, (260, 420), 500, .2) * .42
    put_levy(img, 830, 560, 1.0, rot=5, mode='color', warm=1.4, cool=.4, blur_s=2.6, t=t,
             wide=K(t, (16.15, .1), (16.7, .5), (16.95, 1.2)), inner=K(t, (16.5, 0), (16.95, 1.0)),
             brow_l=K(t, (16.15, -.2), (16.9, 1.0)), brow_r=K(t, (16.15, .2), (16.9, 1.1)),
             gaze=K(t, (16.15, (0, 0)), (16.35, (-.6, .65)), (16.95, (-.5, .7)), (17.2, (-.65, .5))),
             yaw=K(t, (16.15, 5), (16.45, -10), (17.0, -13), (17.34, -7)),
             pitch=K(t, (16.15, -3), (16.45, 9), (16.95, 10), (17.15, 2)), roll=K(t, (16.15, 0), (17.0, -6)),
             jaw=K(t, (16.6, .1), (16.95, .6), (17.34, .4)))
    img *= .76
    lv = .12 + .5 * ease_io(p) + .06 * ease_out((t - 16.89) / .12)
    tremble = np.sin(t * 47) * (2 + 5 * ease_out((t - 16.89) / .2))
    hand = actors.cursed('open', lv, hot=1.25)
    hand.draw(img, 500 + tremble, 1180 - 90 * ease_out(u / .4), .93 + .08 * p, rot=-9 + 6 * ease_io(p) + tremble * .12)
    dust(img, t, 13, 60, box=(150, 300, 900, 1400), vel=(0, -200), size=(2, 6), alpha=.9)
    return img


# ---------- 13: fear for the very last ----------
def s13(t, u):
    cut = 17.87
    if t >= cut:
        uu = t - cut
        img = macro_eye(1.16, (.04 * np.sin(t * 40), -.03), .85 + .55 * ease_io(uu / .6), gold=ease_out(uu / .4),
                        glint=(t - 18.1) / .35)
        img = img * .84 + to_gilt(img) * .16
        return affine_frame(img, 1.18 + .22 * ease_io(uu / .65), np.sin(t * 61) * 3, np.cos(t * 53) * 3, cx=540, cy=960)
    p = u / (cut - B(29))
    img = blur(sky(t, 'gold', 1700, (540, 500), 500, .3), 8) * .5
    design(img, t, 1.0, 540, 880, 1.2, .2)
    front = 1900 - 620 * ease_out(u / 1.0, 2)
    gm = smooth(-40, 40, YY - front + (noise(29, 0, -t * 90, 2, 2) - .5) * 300)
    scare = ease_out((t - 17.34) / .14, 3)
    a = put_levy(img, 540, 880, 1.1 + .12 * ease_io(p), mode='color', gold=gm, warm=1.1, cool=1.0, t=t,
                 wide=1.2 * scare, brow_l=1.2 * scare, brow_r=1.2 * scare, inner=1.0 * scare, furrow=.3,
                 jaw=K(t, (17.34, 0), (17.48, .75), (17.68, .5), (17.87, .65)),
                 gaze=K(t, (17.34, (0, -.1)), (17.46, (.1, .75)), (17.68, (-.1, .75)), (17.8, (0, 0))),
                 pitch=K(t, (17.34, -6), (17.48, 11), (17.68, 9), (17.84, -5)),
                 yaw=np.sin(t * 29) * 1.2 + K(t, (17.34, 6), (17.55, -8), (17.85, 2)),
                 roll=np.sin(t * 38) * .9, breathe=np.sin(t * 17) * 1.2, shrug=.9 * scare)
    edge = np.exp(-((YY - front + (noise(29, 0, -t * 90, 2, 2) - .5) * 300) / 16) ** 2) * a
    img += edge[..., None] * hexc('#ffe08a') * .7 + blur(edge, 18)[..., None] * hexc('#ffb840') * .7
    dust(img, t, 14, 70, vel=(0, -260), size=(2, 6), alpha=.9)
    return img


# ---------- 14: time ----------
def s14(t, u):
    frz = 18.52
    img = sky(frz, 'gold', 1700, (540, 640), 520, .3) * .4
    clock(img, 540, 800, 760, 5.9, 0.02 + .35 * max(0, .14 - u) * 8, .5, '#ffe6b0')
    close = ease_io((u - .1) / .34)
    gm = smooth(-40, 40, YY - 1290 + (noise(29, 0, -frz * 90, 2, 2) - .5) * 300)
    put_levy(img, 540, 880, .93, mode='color', gold=gm, warm=1.0, cool=.9, wide=.6 * (1 - close), t=t,
             blink=close, brow_l=.6 * (1 - close), brow_r=.6 * (1 - close), inner=.8 * (1 - close),
             jaw=.45 * (1 - close), press=.7 * close, pitch=-5 + 16 * close, roll=-6 * close, shrug=.8 * (1 - close))
    dust(img, frz, 14, 70, vel=(0, -260), size=(2, 6), alpha=.7)
    img *= 1 - .9 * ease_io((u - .34) / .25)
    return img


# ---------- 15: DROP ----------
def portrait_bg(t, strength=1.0):
    img = sky(t, 'gold', 1700, (600, 720), 520, .42, speed=1.5) * .66
    rays(img, 560, 820, t, 18, '#ffcf6a', .3 * strength, .22)
    design(img, t * .6, 1.0, 560, 830, .95, .42 * strength)
    return img


def ribbons(img, t, alpha=1.0, y0=1650):
    lay = np.zeros((H, W), np.uint8)
    rng = np.random.default_rng(7)
    xs = np.linspace(-60, 1140, 90)
    for k in range(9):
        base, amp, fq = y0 + rng.uniform(-140, 190), rng.uniform(30, 90), rng.uniform(3, 6)
        ys = base - (xs / 1140) * rng.uniform(100, 320) + np.sin(xs / 1140 * fq + k + t * 2.2) * amp
        cv2.polylines(lay, [np.stack([xs * 4, ys * 4], 1).astype(np.int32)], False, int(rng.uniform(120, 255)),
                      int(rng.uniform(2, 6)), cv2.LINE_AA, 2)
    m = lay.astype(np.float32) / 255 * alpha
    img += (m + blur(m, 14) * 1.6)[..., None] * hexc('#ffbe55')


def s15(t, u):
    p = u / (B(36) - B(32))
    img = portrait_bg(t)
    gold_pieces(img, t, [('rook', 110, 700, .2, 3.0, 2), ('queen', 975, 640, .24, 3.0, 5)])
    open_ = ease_out((t - B(32) - .07) / .1, 3)
    smirk = ease_out((t - B(33)) / .2, 3)
    s = .80 - .10 * ease_out(u / .5, 3) + .05 * ease_io(p)
    px, py, rr = 543, 850, 0.0
    if B(34) <= t < B(35):
        s, px, py, rr = 1.24 + .05 * ease_out((t - B(34)) / .5), 500, 900, 4.0
    elif t >= B(35):
        s, px, py, rr = .84 + .03 * ease_out((t - B(35)) / .5), 570, 850, -3.5
    nod = sum(pulse(t, B(k), .07, .3) for k in (32, 33, 34, 35))  # кивок у кожну долю
    a = put_levy(img, px, py, s, rot=rr, mode='color', warm=1.5, cool=1.1, t=t, blink=1 - open_,
                 wide=K(t, (19.2, 1.1), (19.6, .2), (19.8, 0)), furrow=K(t, (19.11, .8), (19.55, .2), (19.75, 0)),
                 gaze=K(t, (19.18, (0, 0)), (19.3, (-.75, -.1)), (19.55, (-.7, -.1)), (19.68, (0, 0)), (20.29, (0, 0)),
                        (20.42, (.7, -.15)), (20.75, (.65, -.15)), (20.9, (0, 0))),
                 yaw=K(t, (19.11, 0), (19.32, -12), (19.56, -11), (19.72, 4), (20.29, -6), (20.45, 11), (20.75, 9),
                       (20.92, -7), (21.45, 6)),
                 pitch=K(t, (19.11, 6), (19.3, -6), (19.7, 0), (20.9, -5), (21.45, -2)) + 7 * nod,
                 roll=K(t, (19.11, 0), (19.75, -5), (20.29, 6), (20.89, -5), (21.45, 3)),
                 smirk=K(t, (19.68, 0), (19.85, 1.0), (20.5, .6), (20.95, 1.0)), smile=K(t, (19.7, 0), (20.0, .5), (20.9, .5), (21.1, 1.0)),
                 jaw=K(t, (19.11, .2), (19.4, .35), (19.7, 0), (20.9, 0), (21.1, .4), (21.45, .2)),
                 brow_r=K(t, (19.11, .9), (19.6, .2), (19.82, 1.35), (20.6, .8), (20.95, 1.3)),
                 brow_l=K(t, (19.11, .9), (19.6, .1), (19.82, -.35), (20.35, .7), (20.95, -.3), (21.2, .7)),
                 shrug=.8 * nod)
    glint_on(img, a, (t - B(34)) / .4, 850, .7)
    ribbons(img, t, .9)
    for k in (32, 33, 34, 35):
        d = t - B(k)
        if 0 <= d < .55:
            ring(img, 560, 830, 200 + ease_out(d / .55) * 1100, 8 + 26 * d, '#ffd27a', .8 * (1 - d / .55))
    shards(img, u, 41, 170, 560, 850, 2300, (5, 27), grav=420)
    dust(img, t, 15, 130, vel=(0, -200), size=(1, 5), alpha=.9)
    return img


# ---------- 16: чотири удари ----------
def s16(t, u):
    i = min(3, int((t - B(36)) / (60 / 101.25)))
    uu = t - B(36 + i)
    if i == 0:  # кінь
        img = sky(t, 'gold', 1600, (540, 900), 600, .3) * .6
        rays(img, 540, 900, t * 3, 12, '#ffd27a', .45, .8)
        lay = piece('knight', 'gold', 2.0)
        e = ease_out(uu / .4, 3)
        lay.draw(img, 640 - 130 * e, 1900 - 420 * e, .86 + .1 * uu, rot=22 * (1 - e) - 14 * e)
        img = zoom_blur(img, .14 * (1 - e), 540, 900)
        shards(img, uu, 51, 40, 540, 1350, 1300, (6, 24))
        return img
    if i == 1:  # око
        img = macro_eye(1.0 - .12 * ease_out((uu - .25) / .2), (.1 * ease_out((uu - .15) / .1), 0), .8, gold=1.0,
                        reflect='queen', glint=uu / .42)
        img = img * .84 + to_gilt(img) * .16
        return affine_frame(img, 1.32 - .2 * ease_out(uu / .5), cx=540, cy=960)
    if i == 2:  # удар ферзем
        slam = .34
        cam = dict(x=0.0, z=0.0, yh=800, f=1350, hc=1.3)
        img = sky(t, 'gold', 800, (540, 560), 460, .45)
        d = uu - slam
        board(img, cam, wave=(0, 3.3, 30), mode='gold', fog=hexc('#c98a2a'), shine=.02)
        stand(img, cam, 'king', 'black', 2.1, 7.5, 2.6)
        stand(img, cam, 'pawn', 'gold', -2.0, 6, 1.1)
        img = blur(img, 3)
        fall = min(uu / slam, 1.0) ** 2.4
        by = 450 + 1150 * fall
        lay = piece('queen', 'gold', 2.0)
        lay.draw(img, 500, by, .5, rot=-9 * (1 - fall))
        hand = actors.cursed('point', 1.3, hot=0)
        lift = ease_out(max(d - .04, 0) / .2)
        hand.draw(img, 520 + 160 * lift, by - 880 - 260 * lift, .7, rot=-4)
        if d < 0:
            img = dir_blur(img, 0, 30 * fall)
        else:
            ring(img, 500, 1600, 80 + ease_out(d / .3) * 950, 14, '#fff0bd', max(0, 1 - d / .3), .26)
            shards(img, d, 52, 60, 500, 1590, 1500, (5, 24), grav=1400)
        return img
    # злет над дошкою
    cam = dict(x=np.sin(uu * 3) * .25, z=uu * 11, yh=760, f=900, hc=2.1 + uu * 1.4)
    img = sky(t, 'gold', 760, (540, 520), 520, .55)
    design(img, t * 2, 1.0, 540, 500, .8, .6)
    board(img, cam, wave=(0, 6, 80), mode='gold', fog=hexc('#d79a34'))
    names = ['king', 'queen', 'rook', 'bishop', 'knight', 'pawn']
    for row in range(14, -1, -1):
        for side in (-1, 1):
            Z = 3 + row * 2.2
            stand(img, cam, names[(row * 2 + (side > 0)) % 6], 'gold', side * (1.7 + (row % 3) * .45), Z, 3.3, reflect=.25)
    img = zoom_blur(img, .045, 540, 760)
    dust(img, t, 16, 90, vel=(0, 900), size=(1, 4), alpha=.9)
    return img


# ---------- 17: проти чорного короля ----------
def s17(t, u):
    p = u / (B(44) - B(40))
    cam = dict(x=0.0, z=-1.2 + 2.2 * ease_io(p), yh=1000, f=900, hc=2.6 - .5 * p)
    img = sky(t, 'gold', 1000, (540, 620), 640, .55)
    rays(img, 540, 660, t, 20, '#ffd27a', .22, .12)
    design(img, t * .5, 1.0, 540, 620, .72, .38)
    wave_t = t - B(42)
    R = 1.0 + ease_io(wave_t / .9) * 12 if wave_t > 0 else 1.0
    board(img, cam, wave=(0, 4.6, R), mode='mono', fog=hexc('#b07a24'))
    for X, Z, n in ((-5, 14, 'rook'), (5, 14, 'rook'), (-3.4, 11, 'bishop'), (3.4, 11, 'knight'), (-4.2, 8, 'pawn'), (4.2, 8, 'pawn')):
        stand(img, cam, n, 'gold', X, Z, 3.0 if n != 'pawn' else 2.0, haze=hexc('#c98a2a'))
    fall = ease_io((t - B(43)) / (B(44) - B(43))) ** 2
    sx, sy, s = project(cam, 0, 12)
    ks = 8.0 * s / 1040
    piece('king', 'black', 2.0).draw(img, sx + 190 * ks * fall * 1.0, sy, ks / 2, rot=58 * fall)
    lx, ly, ls = project(cam, 0, 4.6)
    hpx = 3.1 * ls
    cheer = ease_out((t - B(43) - .12) / .3, 3)  # король валиться — кулак угору
    ready = K(t, (B(42) - .02, 0), (B(42) + .2, 1))
    lay = actors.back_view(arms=((8 + 14 * ready, 4 + 20 * ready), (8 + 14 * ready + 108 * cheer, 4 + 20 * ready + 62 * cheer)),
                           shrug=.8 * pulse(t, B(42), .2, .6) + cheer)
    rgb, a = lay.warp(lx, ly - hpx * .795, hpx / 2150)
    from fx import rim as rimf
    rgb = rgb * .72
    e = max(2, hpx * .007)
    rgb = rimf(rgb, a, -e, -1, '#ffc860', .9, e)
    rgb = rimf(rgb, a, e, -1, '#ffc860', .9, e)
    rgb = rimf(rgb, a, 0, e, '#fff0bd', .8, e)
    comp(img, np.clip(rgb, 0, 1), a)
    if wave_t > 0:
        ring(img, lx, ly, R * 90, 12, '#fff0bd', max(0, 1 - wave_t / .9), .24)
    dust(img, t, 17, 110, vel=(-20, -120), size=(1, 5), alpha=.9)
    if B(41) <= t < B(42):  # його обличчя: дивиться вгору на чорного короля
        uu = t - B(41)
        img = blur(img, 7) * .55
        put_levy(img, 540, 900, 1.12 + .1 * ease_out(uu / .55), rot=-3, mode='color', warm=1.7, cool=1.0, t=t,
                 gaze=K(t, (24.44, (0, .5)), (24.6, (0, -.45)), (24.86, (.05, -.42)), (25.0, (0, 0))),
                 pitch=K(t, (24.44, 8), (24.66, -11), (24.85, -10), (25.02, 6)), yaw=K(t, (24.44, -10), (25.0, 7)),
                 roll=K(t, (24.44, 3), (25.0, -4)), furrow=K(t, (24.44, .2), (24.7, 1.0)), press=K(t, (24.55, 0), (24.75, 1.0), (24.9, 0)),
                 brow_l=K(t, (24.44, .8), (24.75, -.4)), brow_r=K(t, (24.44, .8), (24.75, -.2), (24.95, .9)),
                 squint=K(t, (24.6, 0), (24.85, .8)), smirk=K(t, (24.82, 0), (25.0, 1.0)), shrug=.6)
        dust(img, t, 17, 40, vel=(-20, -120), size=(1, 5), alpha=.9)
    elif t >= B(43):
        img = affine_frame(img, 1.22 + .1 * ease_io((t - B(43)) / .6), cx=610, cy=ly - hpx * .6, rot=2)
    return img


# ---------- 18: король розбивається, народжується назва ----------
def title_layers():
    return ((text_layer('THE TOUCH', 128, 'Black', 6), 330), (text_layer('OF A KING', 128, 'Black', 6), 470))


@lru_cache(maxsize=None)
def _title_points():
    m = np.zeros((H, W), np.float32)
    for lay, y in title_layers():
        rgb, a = lay.warp(540, y, 1.0)
        m += (lum(rgb) > .25)
    ys, xs = np.nonzero(m)
    rng = np.random.default_rng(9)
    idx = rng.choice(len(xs), 2600, replace=False)
    start_a = rng.uniform(0, 6.283, len(idx))
    start_r = rng.uniform(150, 900, len(idx))
    start = np.stack([540 + np.cos(start_a) * start_r, 1300 + np.sin(start_a) * start_r * .7], 1)
    return np.stack([xs[idx], ys[idx]], 1).astype(np.float32), start.astype(np.float32), rng.uniform(0, 1, len(idx))


def assemble_title(img, d):
    """d — секунди від удару: пил злітається в літери."""
    tgt, start, phase = _title_points()
    lay = np.zeros((H, W, 3), np.float32)
    burst = np.clip(d / .45, 0, 1)
    origin = np.array([540, 1300], np.float32)
    p0 = origin + (start - origin) * ease_out(burst, 3)
    k = ease_io((d - .35 - phase * .5) / .75)[:, None]
    mid = np.sin(k[:, 0] * np.pi)[:, None] * np.stack([np.cos(phase * 40) * 180, np.sin(phase * 33) * 140], 1)
    pos = p0 * (1 - k) + tgt * k + mid
    col = hexc('#ffd489')
    for (x, y), ph in zip(pos, phase):
        cv2.circle(lay, (int(x * 4), int(y * 4)), int((2.0 + ph * 2.2) * 4), (col * (.6 + .5 * ph)).tolist(), -1, cv2.LINE_AA, 2)
    img += lay * (1 - .6 * smooth(1.35, 1.75, d)) + blur(lay, 10) * 1.3
    solid = smooth(1.3, 1.75, d)
    if solid > 0:
        for lay_, y in title_layers():
            lay_.draw(img, 540, y, 1.0, alpha=float(solid))


def s18(t, u):
    img = sky(t, 'gold', 1500, (540, 1250), 620, .5) * (.75 - .4 * ease_io((u - .5) / 1.0))
    cam = dict(x=0.0, z=0.0, yh=1100, f=900, hc=2.0)
    board(img, cam, wave=(0, 4, 40), mode='gold', fog=hexc('#8a5a18'))
    img *= .85
    flat = piece('king', 'black', 2.0)
    if u < .12:
        turning('king', 1.0, 'black', 2.0).draw(img, 620, 1430, .42, rot=58 + 260 * u)
    rise = ease_out((u - .45) / .75, 3)
    if u > .45:
        put_levy(img, 543, 1010 + 260 + 700 * (1 - rise), .60, mode='color', warm=1.6, cool=1.1, t=t,
                 gaze=K(t, (26.7, (-.6, -.35)), (27.05, (-.55, -.45)), (27.35, (.6, -.45)), (27.7, (.3, -.4)), (28.0, (0, -.35))),
                 yaw=K(t, (26.7, -10), (27.1, -8), (27.45, 11), (28.0, 2)), pitch=K(t, (26.7, -6), (27.3, -10), (28.0, -6)),
                 roll=K(t, (26.7, 4), (27.4, -5), (28.0, 0)), wide=K(t, (26.7, 1.0), (27.3, .6), (27.9, .1)),
                 brow_l=K(t, (26.7, 1.1), (27.6, .6), (28.0, .2)), brow_r=K(t, (26.7, 1.2), (28.0, .9)),
                 jaw=K(t, (26.7, .6), (27.2, .45), (27.7, 0)), smile=K(t, (27.2, 0), (27.8, 1.0)))
    shards(img, u, 61, 190, 560, 1330, 2100, (8, 62), grav=900)
    shards(img, u - .06, 62, 90, 560, 1300, 1100, (4, 20), color_a='#fff8dd', grav=300)
    ring(img, 560, 1380, 100 + ease_out(u / .7) * 1200, 14, '#fff0bd', max(0, 1 - u / .7), .3)
    assemble_title(img, u)
    dust(img, t, 18, 120, vel=(0, -120), size=(1, 5), alpha=.8)
    return img


# ---------- 19: фінал ----------
def s19(t, u):
    img = portrait_bg(t, .8)
    img *= .82
    arrive = ease_out(u / .7, 3)
    wink = K(t, (29.1, 0.0), (29.18, 1.0), (29.32, 1.0), (29.42, 0.0))
    a = put_levy(img, 543, 1010 + 260 * (1 - arrive), .60 + .025 * ease_io(u / 2), mode='color', warm=1.6, cool=1.1, t=t,
                 blink=(0.0, wink) if wink > 0 else 0.0,  # підморгування одним оком
                 gaze=K(t, (28.0, (0, -.35)), (28.14, (0, -.48)), (28.36, (0, -.45)), (28.52, (0, 0))),
                 pitch=K(t, (28.0, -6), (28.3, -9), (28.6, 2), (28.75, 8), (28.92, -1), (29.5, 0)),
                 yaw=K(t, (28.0, 2), (28.3, -8), (28.62, 3), (29.2, 9), (29.7, 3)),
                 roll=K(t, (28.5, 0), (28.8, -4), (29.2, 7), (29.8, 3)),
                 smile=K(t, (28.0, 1.0), (28.3, .4), (28.6, .7), (29.1, 1.0)), smirk=K(t, (28.4, .2), (28.62, 1.0)),
                 brow_r=K(t, (28.0, .9), (28.45, .2), (28.62, 1.3), (29.0, 1.0)), brow_l=K(t, (28.0, .2), (28.6, -.2)),
                 jaw=K(t, (29.25, 0), (29.45, .16), (29.8, .1)))
    glint_on(img, a, (t - B(48)) / .45, 1010, .75)  # без появи з прозорості: портрет уже в кадрі з s18
    ribbons(img, t, .9, 1720)
    for lay, y in title_layers():
        lay.draw(img, 540, y, 1.0 + .03 * ease_io(u / 2))
    tgt_glow = np.exp(-(((XX - 540) / 520) ** 2 + ((YY - 400) / 150) ** 2))
    img += tgt_glow[..., None] * hexc('#ffb03a') * (.14 + .2 * np.exp(-u * 5))
    dust(img, t, 19, 110, vel=(0, -90), size=(1, 4), alpha=.8)
    img *= 1 - ease_io((t - 29.55) / .42)  # у чорне: початок петлі теж чорний
    return img


SHOTS = [(0.0, s01), (B(3), s02), (B(5), s03), (B(8), s04), (B(10), s05), (B(13), s06), (B(16), s07), (11.19, s08),
         (B(20), s09), (B(22), s10), (B(24), s11), (B(27), s12), (B(29), s13), (18.52, s14), (B(32), s15), (B(36), s16),
         (B(40), s17), (B(44), s18), (28.0, s19)]
