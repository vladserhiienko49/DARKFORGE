"""Шахові фігури, намальовані з обʼємом: обсидіан, слонова кістка, золото."""
from functools import lru_cache

import cv2
import numpy as np

from fx import GILT, INK, Layer, blur, cel, inflate_normals, lut, noise, smooth

# профілі: (висота від низу, радіус); висота фігури в одиницях
BASE = [(0, 200), (24, 214), (58, 212), (70, 178), (96, 186), (122, 176), (132, 138)]
PROFILES = {
    'pawn': BASE[:-1] + [(132, 132), (190, 100), (270, 68), (310, 66), (318, 112), (344, 116), (356, 76), (372, 66),
                         (392, 100), (430, 118), (470, 108), (505, 74), (520, 30), (526, 0)],
    'rook': BASE + [(150, 128), (260, 104), (420, 100), (440, 140), (462, 144), (478, 122), (488, 150), (600, 156), (604, 0)],
    'bishop': BASE + [(200, 92), (330, 60), (420, 56), (432, 118), (458, 122), (470, 70), (496, 58), (520, 92), (570, 114),
                      (630, 100), (690, 62), (724, 30), (732, 46), (756, 46), (772, 0)],
    'queen': BASE + [(210, 90), (380, 60), (560, 56), (574, 132), (600, 138), (612, 84), (640, 66), (690, 80), (770, 130),
                     (800, 146), (812, 120), (822, 60), (850, 40), (858, 0)],
    'king': BASE + [(220, 96), (400, 66), (600, 60), (614, 138), (642, 146), (656, 88), (680, 70), (720, 82), (820, 128),
                    (842, 132), (858, 116), (866, 62), (884, 56), (894, 0)],
}
HEIGHT = {'pawn': 526, 'rook': 660, 'bishop': 772, 'queen': 900, 'king': 1040, 'knight': 760}
KNIGHT = [(-170, 130), (-150, 200), (-120, 300), (-60, 380), (-30, 430), (-90, 450), (-190, 420), (-235, 455), (-240, 510),
          (-200, 555), (-120, 590), (-60, 660), (-20, 690), (10, 755), (45, 690), (95, 720), (112, 650), (170, 570),
          (198, 470), (190, 360), (150, 260), (160, 130)]


def _normals(name, k):
    """-> mask, normals, (w, h). k: пікселів на одиницю."""
    H = HEIGHT[name]
    w, h = int(520 * k), int((H + 30) * k)
    cx, by = w / 2, h - 8 * k
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ht = (by - yy) / k  # висота кожного пікселя
    prof = PROFILES.get(name, BASE + [(160, 150), (170, 0)])
    hs = np.array([p[0] for p in prof], np.float32)
    rs = np.array([p[1] for p in prof], np.float32)
    grid = np.arange(0, H + 2, .5, dtype=np.float32)
    r = np.interp(grid, hs, rs, right=0).astype(np.float32)
    r = cv2.GaussianBlur(r[None], (0, 0), 3.0)[0] * (r > 0)
    slope = np.clip(np.gradient(r, .5), -3, 3)
    rr = np.interp(ht, grid, r, left=0, right=0) * k
    sl = np.interp(ht, grid, slope)
    dx = xx - cx
    mask = np.clip(rr - np.abs(dx) + .5, 0, 1) * (ht >= 0)
    nx = np.clip(dx / np.maximum(rr, 1), -1, 1)
    n = np.dstack([nx, sl * np.sqrt(np.clip(1 - nx * nx, 0, 1)), np.sqrt(np.clip(1 - nx * nx, 0, 1))])
    n = (n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-4)).astype(np.float32)

    def flat(pts, R):
        m = np.zeros((h, w), np.uint8)
        q = np.array([(cx + x * k, by - y * k) for x, y in pts])
        cv2.fillPoly(m, [(q * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
        m = m.astype(np.float32) / 255
        return m, inflate_normals(m, R * k)

    def put(m, nn):
        nonlocal mask, n
        n = n * (1 - m[..., None]) + nn * m[..., None]
        mask = np.maximum(mask, m)

    if name == 'king':
        put(*flat([(-24, 884), (-24, 940), (-74, 940), (-74, 988), (-24, 988), (-24, 1036), (24, 1036), (24, 988),
                   (74, 988), (74, 940), (24, 940), (24, 884)], 22))
    if name == 'queen':
        for i in range(-3, 4):
            x = i * 42
            put(*flat([(x - 20, 800), (x - 4 + i * 6, 862 - abs(i) * 5), (x + 4 + i * 6, 862 - abs(i) * 5), (x + 20, 800)], 10))
            c = (x + i * 6, 870 - abs(i) * 5)
            put(*flat([(c[0] + 15 * np.cos(a), c[1] + 15 * np.sin(a)) for a in np.linspace(0, 6.28, 14)], 16))
        put(*flat([(30 * np.cos(a), 876 + 26 * np.sin(a)) for a in np.linspace(0, 6.28, 20)], 30))
    if name == 'rook':
        for x0, x1 in ((-156, -84), (-40, 40), (84, 156)):
            put(*flat([(x0, 596), (x0, 656), (x1, 656), (x1, 596)], 16))
    if name == 'bishop':
        cut = np.zeros((h, w), np.uint8)
        cv2.line(cut, (int(cx - 20 * k), int(by - 600 * k)), (int(cx + 80 * k), int(by - 690 * k)), 255, int(16 * k), cv2.LINE_AA)
        c = cut.astype(np.float32) / 255
        n = n * (1 - c[..., None]) + np.array([-.6, -.6, .3], np.float32) * c[..., None]
    if name == 'knight':
        put(*flat(KNIGHT, 90))
    return mask.astype(np.float32), n.astype(np.float32), (w, h), (cx, by)


def shade(n, mask, material, seed=3, k=1.0):
    h, w = mask.shape
    tex = noise(seed, 0, 0, 2.2 / k, .9 / k, w, h) - .5
    nx, ny, nz = n[..., 0], n[..., 1], n[..., 2]
    key = np.clip(nx * -.55 + ny * -.5 + nz * .67, 0, 1)
    refl = np.dstack([2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1])
    spec = np.clip(refl[..., 0] * -.48 + refl[..., 1] * -.5 + refl[..., 2] * .72, 0, 1) ** 24
    edge = np.clip(1 - nz, 0, 1) ** 2
    if material == 'gold':
        rx, ry = refl[..., 0], refl[..., 1]
        v = (.47 - ry * .3 + .26 * np.sin(rx * 4.6 + .9) * np.clip(1 - np.abs(ry), 0, 1)
             + .34 * np.exp(-((ry + .08) / .1) ** 2) - .22 * np.exp(-((ry - .3) / .16) ** 2) + tex * .16)
        rgb = lut(GILT, cel(np.clip(v + key * .12, 0, 1), 6, .12, .45))
        rgb = rgb + (spec * .9)[..., None] * np.array([.75, .93, 1.0], np.float32)
        rgb = rgb + (edge * np.clip(nx, 0, 1) * .5)[..., None] * np.array([.3, .7, 1.0], np.float32)
        line_col = np.array([.02, .1, .22], np.float32)
    elif material == 'white':
        v = .34 + .56 * cel(key, 4, .08, .6) + tex * .12
        rgb = lut(INK, np.clip(v, 0, 1)) + (spec * .35)[..., None]
        rgb = rgb + (edge * np.clip(nx, 0, 1) * .25)[..., None]
        line_col = np.array([.07, .06, .06], np.float32)
    else:  # black
        v = .07 + .24 * cel(key, 4, .08, .6) + tex * .08
        rgb = lut(INK, np.clip(v, 0, 1)) + (spec * .75)[..., None]
        rgb = rgb + (edge * np.clip(nx * .9 - ny * .2, 0, 1) * .85)[..., None] * np.array([1.0, .9, .82], np.float32)
        line_col = np.array([.01, .01, .02], np.float32)
    rgb = np.clip(rgb, 0, 1).astype(np.float32)
    ink = np.clip(mask - cv2.erode(mask, np.ones((max(3, int(5 * k)),) * 2, np.uint8)), 0, 1)
    rgb = rgb * (1 - ink[..., None] * .8) + line_col * ink[..., None] * .8
    return rgb


@lru_cache(maxsize=None)
def piece(name, material, k=1.0):
    mask, n, (w, h), anchor = _normals(name, k)
    rgb = shade(n, mask, material, k=k)
    return Layer(rgb * mask[..., None], mask, anchor)


@lru_cache(maxsize=None)
def _height01(name, k):
    lay = piece(name, 'black', k)
    h, w = lay.a.shape
    yy = np.arange(h, dtype=np.float32)[:, None].repeat(w, 1)
    v = (lay.anchor[1] - yy) / (HEIGHT[name] * k)
    return v + (noise(9, 0, 0, 3 / k, 3 / k, w, h) - .5) * .22


def turning(name, level, src='black', k=1.0, hot=1.0):
    """Фігура, яку золото заповнює знизу (level 0..1) або згори (level < 0)."""
    a = piece(name, src, k)
    g = piece(name, 'gold', k)
    v = _height01(name, k)
    if level < 0:
        v, level = 1 - v, -level
    lv = level * 1.3 - .12
    m = smooth(lv + .015, lv - .015, v)[..., None]
    rgb = a.rgb * (1 - m) + g.rgb * m
    if 0 < level < 1 and hot:
        front = (np.exp(-((v - lv) / .028) ** 2) * a.a)[..., None]
        rgb = rgb + front * np.array([.55, .88, 1.0], np.float32) * hot
        rgb = rgb + blur(front[..., 0], 16)[..., None] * np.array([.1, .5, .9], np.float32) * hot
    return Layer(rgb.astype(np.float32), a.a, a.anchor)
