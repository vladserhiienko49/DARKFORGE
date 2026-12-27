"""Спільні інструменти: кольори, шари, шум, світло, ефекти. Кадр = float32 BGR 0..1."""
import os
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32) / 255


def ramp_lut(stops):
    xs = [s[0] for s in stops]
    cols = np.array([hexc(s[1]) for s in stops])
    t = np.linspace(0, 1, 256)
    return np.stack([np.interp(t, xs, cols[:, c]) for c in range(3)], axis=1).astype(np.float32)


INK = ramp_lut([(0, '#060609'), (.22, '#1f1e26'), (.45, '#514f58'), (.68, '#9b9794'), (.86, '#d9d4cc'), (1, '#fbf7ef')])
GILT = ramp_lut([(0, '#0e0703'), (.2, '#3a2107'), (.4, '#7c4a0e'), (.6, '#c8871f'), (.76, '#f0bb45'), (.9, '#ffe08a'), (1, '#fff8dd')])
NIGHT = ramp_lut([(0, '#05050b'), (.4, '#141a2e'), (.7, '#34395a'), (1, '#8d86a8')])
SKIN = ramp_lut([(0, '#1d0d18'), (.2, '#4a2030'), (.38, '#854441'), (.54, '#b76c57'), (.68, '#d99274'), (.81, '#eeb795'), (.92, '#fbd9bb'), (1, '#fff0dd')])


def lut(table, v):
    return table[np.clip(v * 255, 0, 255).astype(np.uint8)]


def lum(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def to_ink(img, contrast=1.18):
    return lut(INK, (lum(img) - .46) * contrast + .48)


def to_gilt(img, contrast=1.15, lift=.02):
    return lut(GILT, (lum(img) - .46) * contrast + .5 + lift)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ease_out(t, p=3):
    return 1 - (1 - np.clip(t, 0, 1)) ** p


def ease_io(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, s):
    if s <= 0:
        return a
    if s > 6:  # швидке велике розмиття через зменшення
        k = max(2, int(s / 3))
        h, w = a.shape[:2]
        sm = cv2.resize(a, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), s / k)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a, (0, 0), s)


def over(img, color, alpha):
    if np.isscalar(alpha):
        img *= 1 - alpha
        img += alpha * np.asarray(color, np.float32)
        return img
    a = alpha[..., None] if alpha.ndim == 2 else alpha
    img *= 1 - a
    img += a * color
    return img


def comp(img, rgb, a):
    """Накласти шар із попередньо помноженим кольором."""
    img *= 1 - a[..., None]
    img += rgb
    return img


def add(img, light):
    img += light
    return img


def screen(img, color, a):
    a = a[..., None] if a.ndim == 2 else a
    img[:] = 1 - (1 - img) * (1 - np.clip(a * color, 0, 1))
    return img


# ---------- шари ----------
class Layer:
    """RGBA з попередньо помноженим кольором і точкою-якорем."""

    def __init__(self, rgb, a, anchor=(0, 0)):
        self.rgb, self.a, self.anchor = rgb.astype(np.float32), a.astype(np.float32), np.array(anchor, np.float32)
        self._mips = {}

    def mip(self, k):
        if k not in self._mips:
            h, w = self.a.shape
            size = (max(1, round(w * k)), max(1, round(h * k)))
            self._mips[k] = (cv2.resize(self.rgb, size, interpolation=cv2.INTER_AREA),
                             cv2.resize(self.a, size, interpolation=cv2.INTER_AREA))
        return self._mips[k]

    def warp(self, x, y, s, rot=0.0, flip=False, size=(W, H)):
        """Повний кадр із шаром: якір у (x, y), масштаб s, поворот rot (градуси)."""
        k = 1.0
        for cand in (.5, .25, .125):
            if s <= cand * 1.15:
                k = cand
        rgb, a = (self.rgb, self.a) if k == 1.0 else self.mip(k)
        M = cv2.getRotationMatrix2D((0, 0), -rot, s / k)
        if flip:
            M[:, 0] *= -1
        M[:, 2] = np.array([x, y]) - M[:, :2] @ (self.anchor * k)
        return (cv2.warpAffine(rgb, M, size, flags=cv2.INTER_LINEAR), cv2.warpAffine(a, M, size, flags=cv2.INTER_LINEAR))

    def draw(self, img, x, y, s, rot=0.0, flip=False, alpha=1.0, blur_s=0, tint=None, tint_a=0.0):
        rgb, a = self.warp(x, y, s, rot, flip, (img.shape[1], img.shape[0]))
        if blur_s:
            rgb, a = blur(rgb, blur_s), blur(a, blur_s)
        if tint is not None and tint_a:
            rgb = rgb * (1 - tint_a) + tint * a[..., None] * tint_a
        if alpha != 1:
            rgb, a = rgb * alpha, a * alpha
        return comp(img, rgb, a)


# ---------- шум ----------
@lru_cache(maxsize=None)
def noise_tex(seed=1, size=2048, base=4, octaves=6, gain=.55):
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32)
    amp, tot = 1.0, 0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.random((n, n)).astype(np.float32)
        g = np.pad(g, 2, mode='wrap')
        up = cv2.resize(g, (size + 4 * size // n, size + 4 * size // n), interpolation=cv2.INTER_CUBIC)
        k = 2 * size // n
        out += up[k:k + size, k:k + size] * amp
        tot += amp
        amp *= gain
    out /= tot
    out -= out.min()
    return out / out.max()


def noise(seed=1, ox=0.0, oy=0.0, sx=1.0, sy=1.0, w=W, h=H):
    """Вікно з тайлової текстури шуму."""
    t = noise_tex(seed)
    M = np.float32([[sx, 0, ox], [0, sy, oy]])
    return cv2.warpAffine(t, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)


# ---------- світло й об'єм ----------
def inflate_normals(mask, R):
    """Псевдообʼєм для плоскої фігури: нормалі з відстані до краю."""
    d = cv2.distanceTransform((mask > .5).astype(np.uint8), cv2.DIST_L2, 5)
    h = np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) * R
    h = cv2.GaussianBlur(h, (0, 0), max(1.0, R * .12))
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def ndot(n, d):
    d = np.array(d, np.float32)
    d /= np.linalg.norm(d)
    return n[..., 0] * d[0] + n[..., 1] * d[1] + n[..., 2] * d[2]


def cel(v, steps=4, soft=.08, mix=.6):
    """Тональні сходинки з мʼяким краєм: мальований вигляд."""
    q = np.floor(v * steps)
    f = v * steps - q
    q = (q + smooth(.5 - soft, .5 + soft, f)) / steps
    return v * (1 - mix) + q * mix


def rim(rgb, a, dx, dy, color, amount, soft=8):
    """Контурне світло по силуету (кольор уже помножений на альфу)."""
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    m = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    r = np.clip(a - m, 0, 1)
    r = np.maximum(blur(r, 1.2), blur(r, soft) * .85) * a
    r = np.clip(r * amount, 0, 1)[..., None]
    return rgb + r * (hexc(color) * a[..., None] - rgb * hexc(color))


def glow(img, layer, sigma, strength=1.0):
    img += blur(layer, sigma) * strength
    return img


# ---------- частинки ----------
def dust(img, t, seed, n, box=(0, 0, W, H), vel=(0, -60), size=(1, 4), color='#ffd489', alpha=1.0, swirl=30, halo=True):
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    lw, lh = x1 - x0, y1 - y0
    p = rng.random((n, 6))
    lay = np.zeros((img.shape[0], img.shape[1], 3), np.float32)
    col = hexc(color)
    for i in range(n):
        a, b, c, d, e, f = p[i]
        sp = .5 + c
        x = x0 + (a * lw + vel[0] * t * sp + np.sin(t * (1 + d * 2) + e * 6.3) * swirl) % lw
        y = y0 + (b * lh + vel[1] * t * sp + np.cos(t * (1 + e) + d * 6.3) * swirl * .4) % lh
        r = size[0] + (size[1] - size[0]) * d ** 2
        tw = .55 + .45 * np.sin(t * (3 + f * 8) + a * 9)
        cv2.circle(lay, (int(x * 4), int(y * 4)), int(r * 4), (col * float(tw * alpha)).tolist(), -1, cv2.LINE_AA, 2)
    img += lay
    if halo:
        img += blur(lay, 14) * 1.6
    return img


def shards(img, t, seed, n, cx, cy, speed=900, size=(8, 46), color_a='#ffe08a', color_b='#8a5510', grav=500, alpha=1.0):
    """Уламки, що розлітаються з точки."""
    if t < 0:
        return img
    rng = np.random.default_rng(seed)
    lay = np.zeros((img.shape[0], img.shape[1], 3), np.float32)
    mask = np.zeros(img.shape[:2], np.float32)
    ca, cb = hexc(color_a), hexc(color_b)
    for i in range(n):
        ang = rng.uniform(0, 6.283)
        sp = speed * rng.uniform(.15, 1) ** .7
        drag = (1 - np.exp(-t * 2.2)) / 2.2
        x = cx + np.cos(ang) * sp * drag
        y = cy + np.sin(ang) * sp * drag + grav * t * t * .5 * rng.uniform(.4, 1)
        r = rng.uniform(*size)
        spin = rng.uniform(-7, 7)
        rot = rng.uniform(0, 6.283) + spin * t
        pts = []
        for k in range(3):
            aa = rot + k * 2.1 + rng.uniform(-.4, .4)
            rr = r * rng.uniform(.35, 1)
            pts.append((x + np.cos(aa) * rr, y + np.sin(aa) * rr * (.35 + .65 * abs(np.cos(t * spin + i)))))
        col = ca if np.sin(t * spin * 2 + i) > 0 else cb
        q = (np.array(pts) * 4).astype(np.int32)
        cv2.fillConvexPoly(lay, q, (col * alpha).tolist(), cv2.LINE_AA, 2)
        cv2.fillConvexPoly(mask, q, float(alpha), cv2.LINE_AA, 2)
    img *= 1 - mask[..., None]
    img += lay
    img += blur(lay, 10) * .7
    return img


def ring(img, cx, cy, r, width, color='#ffd27a', alpha=1.0, squash=1.0):
    d = np.hypot(XX - cx, (YY - cy) / squash) - r
    a = np.exp(-(d / width) ** 2) * alpha
    a += np.exp(-(d / (width * 5)) ** 2) * alpha * .35
    img += a[..., None] * hexc(color)
    return img


def rays(img, cx, cy, t, n=18, color='#ffcf6a', alpha=.35, speed=.15, inner=80, outer=1500):
    ang = np.arctan2(YY - cy, XX - cx) + t * speed
    d = np.hypot(XX - cx, YY - cy)
    v = np.clip(np.sin(ang * n) * .6 + np.sin(ang * (n * 2 + 3) - t * .7) * .4, 0, 1)
    v *= smooth(inner, inner * 3, d) * (1 - smooth(outer * .4, outer, d))
    img += (v * alpha)[..., None] * hexc(color)
    return img


# ---------- фінальна обробка ----------
def affine_frame(img, zoom=1.0, dx=0.0, dy=0.0, rot=0.0, cx=W / 2, cy=H / 2):
    if zoom == 1 and dx == 0 and dy == 0 and rot == 0:
        return img
    M = cv2.getRotationMatrix2D((cx, cy), rot, zoom)
    M[0, 2] += dx
    M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def dir_blur(img, dx, dy):
    n = int(max(abs(dx), abs(dy)))
    if n < 3:
        return img
    k = np.zeros((n | 1, n | 1), np.float32)
    c = (n | 1) // 2
    d = np.array([dx, dy], np.float32) / n
    cv2.line(k, (int(c - d[0] * c), int(c - d[1] * c)), (int(c + d[0] * c), int(c + d[1] * c)), 1.0, 1)
    return cv2.filter2D(img, -1, k / k.sum(), borderType=cv2.BORDER_REFLECT)


def zoom_blur(img, amount, cx=W / 2, cy=H / 2, n=6):
    if amount < .004:
        return img
    acc = img.copy()
    for i in range(1, n):
        acc += affine_frame(img, 1 + amount * i / (n - 1), cx=cx, cy=cy)
    return acc / n


def chroma(img, px):
    if px < .6:
        return img
    out = img.copy()
    for c, k in ((0, -1), (2, 1)):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + k * px / 700)
        out[..., c] = cv2.warpAffine(img[..., c], M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return out


_VIG = 1 - np.clip(np.hypot((XX - W / 2) / (W * .85), (YY - H * .46) / (H * .68)) - .5, 0, 1) * .8


def finish(img, frame_i, bloom=.55, grain=.02, vig=1.0):
    np.clip(img, 0, 1.6, out=img)
    bright = np.clip(img - .7, 0, 1)
    b = blur(bright, 24)
    img = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(b * bloom * 1.6, 0, 1))
    img = img * (1 - (1 - _VIG[..., None]) * vig)
    img = img + (img - cv2.GaussianBlur(img, (0, 0), 1.6)) * .35
    rng = np.random.default_rng(frame_i)
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * grain
    return np.clip(img + g[..., None], 0, 1)


# ---------- текст ----------
@lru_cache(maxsize=None)
def text_layer(text, size, weight='Black', spacing=0, gradient=True, color='#ffffff'):
    font = ImageFont.truetype(f'{HERE}/fonts/Cinzel-{weight}.ttf', size)
    widths = [font.getlength(ch) for ch in text]
    tw = int(sum(widths) + spacing * (len(text) - 1)) + size
    th = int(size * 1.6)
    m = Image.new('L', (tw, th), 0)
    d = ImageDraw.Draw(m)
    x = size / 2
    for ch, wd in zip(text, widths):
        d.text((x, th / 2), ch, font=font, fill=255, anchor='lm')
        x += wd + spacing
    a = np.asarray(m, np.float32) / 255
    if gradient:
        v = np.linspace(0, 1, th, dtype=np.float32)[:, None].repeat(tw, 1)
        rgb = lut(ramp_lut([(0, '#fff8dd'), (.35, '#ffe08a'), (.5, '#fff1bd'), (.62, '#c8871f'), (1, '#f0bb45')]), (v - .2) / .6)
    else:
        rgb = np.ones((th, tw, 3), np.float32) * hexc(color)
    sh = cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, size * .06]]), (tw, th))
    sh = np.clip(blur(sh, size * .07) * 1.5, 0, .85)
    out_a = a + sh * (1 - a)
    return Layer(rgb * a[..., None], out_a, (tw / 2, th / 2))
