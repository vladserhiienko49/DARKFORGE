"""Риг затвердженого портрета: моргання, погляд, брови, рот, поворот голови.

Малюнок (assets/rig.npz) зроблений design/paint/paint.py --layers. Тут він лише
рухається малими зсувами, тому зовнішність однакова в усіх кадрах.
"""
import sys
from functools import lru_cache

import cv2
import numpy as np
from scipy.interpolate import griddata

from fx import HERE, Layer, blur, smooth

sys.path.insert(0, f'{HERE}/../design/paint')
from paint import draw_eyes  # noqa: E402

UP_IN = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
LO_IN = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
ANCHOR = (850.0, 900.0)  # між очима: за цю точку голову ставлять у кадр


class Rig:
    def __init__(self):
        z = np.load(f'{HERE}/assets/rig.npz')
        f = lambda k: z[k].astype(np.float32) / 255
        self.base, self.glass, self.ga = f('base'), f('glass'), f('glass_a')
        self.person, self.cloth = f('person'), f('cloth')
        self.lm, self.lid = z['lm'], z['lid']
        self.H, self.W = self.person.shape
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.yy, self.xx = yy, xx
        # голова крутиться, плечі стоять: плавна вага по шиї
        self.head_w = smooth(1800, 1430, yy).astype(np.float32)
        # карта глибини з 3D-координат точок обличчя (для легкого паралаксу)
        lm3 = z['lm3']
        small = 8
        gx, gy = np.meshgrid(np.arange(0, self.W, small), np.arange(0, self.H, small))
        d = griddata(lm3[:, :2], -lm3[:, 2], (gx, gy), method='linear')
        hull_val = np.nan_to_num(d, nan=float(np.nanpercentile(-lm3[:, 2], 8)))
        d = cv2.GaussianBlur(hull_val.astype(np.float32), (0, 0), 6)
        d = cv2.resize(d, (self.W, self.H))
        lo, hi = np.percentile(-lm3[:, 2], [5, 99])
        self.depth = np.clip((d - lo) / (hi - lo), -.2, 1.2).astype(np.float32) * self.head_w
        self.bbox = None

    # ----- локальні зсуви обличчя -----
    def _bump(self, mx, my, cx, cy, rx, ry, dx, dy):
        """Зсунути ділянку на (dx, dy): зворотна карта для remap."""
        x0, x1 = max(0, int(cx - rx * 3)), min(self.W, int(cx + rx * 3))
        y0, y1 = max(0, int(cy - ry * 3)), min(self.H, int(cy + ry * 3))
        g = np.exp(-(((self.xx[y0:y1, x0:x1] - cx) / rx) ** 2 + ((self.yy[y0:y1, x0:x1] - cy) / ry) ** 2))
        mx[y0:y1, x0:x1] -= g * dx
        my[y0:y1, x0:x1] -= g * dy

    def _close_mouth(self, img, amount):
        """Підняти нижню губу з підборіддям (amount 0..1; від'ємне — відкрити ширше)."""
        lm = self.lm
        up, lo = lm[UP_IN], lm[LO_IN]
        x0, x1 = int(up[0, 0]) - 6, int(up[-1, 0]) + 6
        y0, y1 = int(up[:, 1].min()) - 30, int(lo[:, 1].max()) + 260
        xs = np.arange(x0, x1, dtype=np.float32)
        yu = np.interp(xs, up[:, 0], up[:, 1])
        yl = np.interp(xs, lo[:, 0], lo[:, 1])
        ends = np.clip((xs - x0) / 50, 0, 1) * np.clip((x1 - xs) / 50, 0, 1)
        gap = np.clip(yl - yu - 3, 0, None) * np.clip((xs - up[0, 0]) / 30, 0, 1) * np.clip((up[-1, 0] - xs) / 30, 0, 1)
        move = gap * amount if amount >= 0 else (26 * amount) * ends
        ys = np.arange(y0 - 60, y1 + 60, dtype=np.float32)
        roi_y = np.arange(y0, y1, dtype=np.float32)
        mapy = np.empty((len(roi_y), len(xs)), np.float32)
        for i in range(len(xs)):
            lo_edge = max(yl[i], yu[i] + 4)
            w = np.interp(ys, [yu[i], lo_edge, lo_edge + 60, y1 - 4], [0, 1, .8, 0])
            dst = ys - move[i] * w
            mapy[:, i] = np.interp(roi_y, np.maximum.accumulate(dst), ys)
        mapx = np.tile(xs, (len(roi_y), 1))
        img[y0:y1, x0:x1] = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR)
        return img

    def render(self, blink=0.0, gaze=(0.0, 0.0), wide=0.0, brow_l=0.0, brow_r=0.0, furrow=0.0,
               mouth=0.75, smile=0.0, smirk=0.0, roll=0.0, yaw=0.0, pitch=0.0, breathe=0.0, cut_shirt=False):
        """-> Layer у координатах фото (1689x2143), якір між очима."""
        img = self.base.copy()
        lm = self.lm
        draw_eyes(img, lm, gaze=gaze, blink=blink, wide=wide, lid_col=self.lid.astype(np.float32))
        if abs(mouth) > .01:
            img = self._close_mouth(img, mouth)
        if brow_l or brow_r or furrow or smile or smirk:
            mx, my = self.xx.copy(), self.yy.copy()
            for inner, outer, up, sx in ((55, 46, brow_l, 1), (285, 276, brow_r, -1)):
                pi, po = lm[inner], lm[outer]
                mid = (pi + po) / 2
                self._bump(mx, my, mid[0], mid[1], 90, 34, 0, -up * 24)
                self._bump(mx, my, pi[0], pi[1], 40, 30, sx * furrow * 9, furrow * 11)
            for corner, sx, extra in ((61, -1, 0), (291, 1, smirk)):
                c = lm[corner]
                amt = smile + extra
                if amt:
                    self._bump(mx, my, c[0], c[1], 48, 40, sx * amt * 13, -amt * 17)
                    self._bump(mx, my, c[0] + sx * 50, c[1] - 90, 70, 60, 0, -amt * 8)
            img = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

        # окуляри зсуваються окремо (вони ближче до камери)
        glass, ga = self.glass, self.ga
        if yaw or pitch:
            gdx, gdy = yaw * 2.1, pitch * 1.6
            M = np.float32([[1, 0, gdx - yaw * 1.5], [0, 1, gdy - pitch * 1.2]])
            glass = cv2.warpAffine(glass, M, (self.W, self.H))
            ga = cv2.warpAffine(ga, M, (self.W, self.H))
        img = img * (1 - ga[..., None]) + glass
        alpha = np.maximum(self.person, ga * self.person.max())
        if cut_shirt:
            alpha = alpha * (1 - self.cloth)

        if roll or yaw or pitch or breathe:
            mx, my = self.xx.copy(), self.yy.copy()
            if yaw or pitch:
                mx -= (self.depth - .35) * yaw * 3.0
                my -= (self.depth - .35) * pitch * 2.4
            if roll:
                px, py = 850.0, 1560.0
                a = np.radians(roll) * self.head_w
                c, s = np.cos(a), np.sin(a)
                dx, dy = mx - px, my - py
                mx, my = px + c * dx + s * dy, py - s * dx + c * dy
            if breathe:
                chest = smooth(1500, 2100, self.yy)
                my += breathe * 9 * chest
                mx -= (mx - 850) * breathe * .012 * chest
            img = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            alpha = cv2.remap(alpha, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)

        fade = np.clip((self.H - 6 - self.yy) / 260, 0, 1)
        alpha = alpha * fade
        return Layer(img * alpha[..., None], alpha, ANCHOR)

    def eye_screen(self, x, y, s, which=0):
        """Де на екрані опиниться око, якщо голову поставити в (x, y) з масштабом s."""
        p = self.lm[468 if which == 0 else 473]
        return (x + (p[0] - ANCHOR[0]) * s, y + (p[1] - ANCHOR[1]) * s)


@lru_cache(maxsize=1)
def rig():
    return Rig()


def light(layer_rgb, a, warm=1.0, cool=1.0, key=1.0, key_pos=(360, 620), warm_col='#ffb452', cool_col='#6f9dff'):
    """Те саме кіношне світло, що й на затвердженому портреті (вже в координатах кадру)."""
    from fx import XX, YY, rim
    if key:
        k = np.clip(1.12 - np.hypot((XX - key_pos[0]) / 1000, (YY - key_pos[1]) / 1650) * .5, .7, 1.12)
        layer_rgb = layer_rgb * (1 + (k - 1) * key)[..., None]
        shade = np.clip((XX - 640) / 420, 0, 1) * key
        layer_rgb = layer_rgb * (1 - shade[..., None] * (1 - np.array([.82, .68, .68], np.float32)))
    if warm:
        layer_rgb = rim(layer_rgb, a, -11, 5, warm_col, .65 * warm, 11)
    if cool:
        layer_rgb = rim(layer_rgb, a, 13, 3, cool_col, .6 * cool, 7)
    return np.clip(layer_rgb, 0, 1)


def sharpen(rgb, amt=.4):
    return rgb + (rgb - blur(rgb, 1.4)) * amt
