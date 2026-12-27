"""Риг затвердженого портрета: обличчя, що грає.

Малюнок (assets/rig.npz) зроблений design/paint/paint.py --layers і тут не
перемальовується: рухаються повіки, райдужки, брови, щоки, губи, щелепа,
плечі, а голова повертається як обʼємна (глибина точок обличчя з його фото,
assets/depth.npy). Тому це те саме лице в кожному кадрі.
"""
import sys
from functools import lru_cache

import cv2
import numpy as np
from scipy.spatial import Delaunay

from fx import HERE, Layer, blur, hexc, smooth

sys.path.insert(0, f'{HERE}/../design/paint')
from paint import draw_eyes  # noqa: E402

UP_IN = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
LO_IN = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
BROW_L = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
BROW_R = [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
ANCHOR = (850.0, 900.0)  # між очима: за цю точку голову ставлять у кадр
G = 4  # крок сітки полів зсуву
MAX_JAW = 96.0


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
        gy, gx = np.mgrid[0:self.H // G + 1, 0:self.W // G + 1].astype(np.float32) * G
        self.gx, self.gy = gx, gy
        self._prepare_head(z['lm3'])

    # ----- обʼємна голова -----
    def _prepare_head(self, lm3):
        depth = np.load(f'{HERE}/assets/depth.npy')  # z кожної точки (мінус = ближче)
        face = np.c_[lm3[:468, 0], lm3[:468, 1], -depth]
        self.pivot = np.array([835.0, 1150.0, -430.0])
        # волосся, вуха, шия: еліпсоїд навколо голови
        cx, cy, rx, ry, rz = 835.0, 850.0, 560.0, 700.0, 330.0
        xs, ys = np.meshgrid(np.arange(250, 1460, 90), np.arange(150, 1750, 90))
        ring = np.c_[xs.ravel(), ys.ravel()].astype(np.float64)
        hull = Delaunay(face[:, :2])
        ring = ring[hull.find_simplex(ring) < 0]
        d2 = ((ring[:, 0] - cx) / rx) ** 2 + ((ring[:, 1] - cy) / ry) ** 2
        rz_ = self.pivot[2] + rz * np.sqrt(np.clip(1 - d2, 0, 1)) + 60
        near = np.array([face[np.argmin(((face[:, :2] - p) ** 2).sum(1))] for p in ring])
        dist = np.hypot(*(near[:, :2] - ring).T)
        w = np.exp(-(dist / 130) ** 2)
        ring = np.c_[ring, near[:, 2] * w + rz_ * (1 - w)]
        border = np.array([(x, y) for x in np.linspace(-40, self.W + 40, 9) for y in (-40, self.H + 40)]
                          + [(x, y) for x in (-40, self.W + 40) for y in np.linspace(-40, self.H + 40, 11)])
        pts = np.vstack([face, ring, np.c_[border, np.zeros(len(border))]])
        self.pts = pts
        n_move = len(face) + len(ring)
        # голова рухається, плечі стоять: плавна вага по шиї
        self.pw = smooth(1760, 1380, pts[:, 1])
        self.pw[n_move:] = 0
        q = np.c_[self.gx.ravel(), self.gy.ravel()]
        tri = Delaunay(pts[:, :2])
        s = tri.find_simplex(q)
        s = np.maximum(s, 0)
        T = tri.transform[s]
        b = np.einsum('ijk,ik->ij', T[:, :2], q - T[:, 2])
        self.bary = np.c_[b, 1 - b.sum(1)].astype(np.float32)
        self.vert = tri.simplices[s]

    def _rotate(self, p, yaw, pitch, roll):
        """3D-поворот навколо осі шиї з легкою перспективою. yaw>0: ніс праворуч, pitch>0: підборіддя вниз."""
        a, b, c = np.radians(yaw), np.radians(pitch), np.radians(roll)
        Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        Rx = np.array([[1, 0, 0], [0, np.cos(b), np.sin(b)], [0, -np.sin(b), np.cos(b)]])
        Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
        q = (p - self.pivot) @ (Rz @ Rx @ Ry).T + self.pivot
        f = 5200.0
        k = (f - p[:, 2]) / (f - q[:, 2])
        q[:, 0] = 835 + (q[:, 0] - 835) * k
        q[:, 1] = 950 + (q[:, 1] - 950) * k
        return q

    def _head_field(self, yaw, pitch, roll):
        """Щільна зворотна карта повороту голови."""
        new = self._rotate(self.pts, yaw, pitch, roll)
        d = ((new[:, :2] - self.pts[:, :2]) * self.pw[:, None]).astype(np.float32)
        field = (d[self.vert] * self.bary[..., None]).sum(1).reshape(self.gx.shape + (2,))
        field = cv2.GaussianBlur(field.astype(np.float32), (0, 0), 5)
        inv = field
        for _ in range(3):  # D(p) беремо в точці-джерелі
            mx = (self.gx - inv[..., 0]) / G
            my = (self.gy - inv[..., 1]) / G
            inv = cv2.remap(field, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        big = cv2.resize(inv, None, fx=G, fy=G, interpolation=cv2.INTER_LINEAR)[:self.H, :self.W]
        return (self.xx - big[..., 0]).astype(np.float32), (self.yy - big[..., 1]).astype(np.float32)

    # ----- міміка -----
    def _bump(self, mx, my, cx, cy, rx, ry, dx, dy):
        """Зсунути ділянку на (dx, dy): зворотна карта для remap."""
        x0, x1 = max(0, int(cx - rx * 3)), min(self.W, int(cx + rx * 3))
        y0, y1 = max(0, int(cy - ry * 3)), min(self.H, int(cy + ry * 3))
        g = np.exp(-(((self.xx[y0:y1, x0:x1] - cx) / rx) ** 2 + ((self.yy[y0:y1, x0:x1] - cy) / ry) ** 2))
        mx[y0:y1, x0:x1] -= g * dx
        my[y0:y1, x0:x1] -= g * dy

    def _brow(self, mx, my, cx, cy, dy):
        """Брова з лобом: вгору тягнеться широко, до повіки згасає швидко (інакше око «тече»)."""
        x0, x1 = max(0, int(cx - 390)), min(self.W, int(cx + 390))
        y0, y1 = max(0, int(cy - 330)), min(self.H, int(cy + 130))
        yy = self.yy[y0:y1, x0:x1] - cy
        g = np.exp(-((self.xx[y0:y1, x0:x1] - cx) / 130) ** 2 - (yy / np.where(yy > 0, 46.0, 115.0)) ** 2)
        my[y0:y1, x0:x1] -= g * dy

    def _close_mouth(self, img, amount=.95):
        """Зімкнути губи з напіввідкритого стану фото."""
        lm = self.lm
        up, lo = lm[UP_IN], lm[LO_IN]
        x0, x1 = int(up[0, 0]) - 6, int(up[-1, 0]) + 6
        y0, y1 = int(up[:, 1].min()) - 30, int(lo[:, 1].max()) + 260
        xs = np.arange(x0, x1, dtype=np.float32)
        yu = np.interp(xs, up[:, 0], up[:, 1])
        yl = np.interp(xs, lo[:, 0], lo[:, 1])
        gap = np.clip(yl - yu - 3, 0, None) * np.clip((xs - up[0, 0]) / 30, 0, 1) * np.clip((up[-1, 0] - xs) / 30, 0, 1)
        move = gap * amount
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

    def _open_jaw(self, img, alpha, jaw, pucker):
        """Опустити щелепу й намалювати ротову порожнину з зубами."""
        lm = self.lm
        up = lm[UP_IN]
        lx, rx = up[0, 0], up[-1, 0]
        line = np.interp(np.arange(self.W), up[:, 0], up[:, 1]).astype(np.float32)
        x0, x1 = int(lx - 230), int(rx + 230)
        chin = lm[152, 1]
        y0, y1 = int(up[:, 1].min()) - 10, int(chin + 260)
        xs = np.arange(x0, x1, dtype=np.float32)
        u = np.clip((xs - lx) / (rx - lx), 0, 1)
        shape = np.clip(np.sin(np.pi * u), 0, 1) ** .6 * (1 - pucker * .15)  # форма отвору
        J = jaw * MAX_JAW
        lat = smooth(230, 40, np.maximum(np.maximum(lx - xs, xs - rx), 0))
        roi_y = np.arange(y0, y1, dtype=np.float32)
        ys = np.arange(y0 - 120, y1 + 40, dtype=np.float32)
        mapy = np.empty((len(roi_y), len(xs)), np.float32)
        low = np.empty(len(xs), np.float32)
        for i, x in enumerate(xs):
            yl = line[int(x)] + 2
            inside = lx <= x <= rx
            m = J * (shape[i] if inside else 0) if inside else 0
            side = J * .45 * lat[i]
            move = max(m, side * (1 - u[i] * (1 - u[i]) * 4) if inside else side)
            w = np.interp(ys, [yl - 1, yl + 1, chin + 20, chin + 230], [0, 1, .9, 0])
            if not inside:
                w = np.interp(ys, [yl - 60, yl + 60, chin + 20, chin + 230], [0, 1, .9, 0])
            dst = ys + move * w
            mapy[:, i] = np.interp(roi_y, np.maximum.accumulate(dst), ys)
            low[i] = yl + move
        mapx = np.tile(xs, (len(roi_y), 1))
        img[y0:y1, x0:x1] = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR)
        alpha[y0:y1, x0:x1] = cv2.remap(alpha, mapx, mapy, cv2.INTER_LINEAR)
        # порожнина
        inner = (xs >= lx + 4) & (xs <= rx - 4)
        top = np.stack([xs[inner], line[xs[inner].astype(int)] + 1], 1)
        bot = np.stack([xs[inner], np.maximum(low[inner], top[:, 1])], 1)
        gap = bot[:, 1] - top[:, 1]
        if gap.max() < 3:
            return img, alpha
        bx0, bx1 = int(lx) - 10, int(rx) + 10
        by0, by1 = int(top[:, 1].min()) - 10, int(bot[:, 1].max()) + 14
        h, w_ = by1 - by0, bx1 - bx0
        off = np.array([bx0, by0], np.float32)

        def fill(pts, soft=1.0):
            m = np.zeros((h, w_), np.uint8)
            cv2.fillPoly(m, [((pts - off) * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
            return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), soft)

        roi = img[by0:by1, bx0:bx1]
        hole = fill(np.vstack([top, bot[::-1]]), 1.2)

        def over(col, a):
            a = a[..., None]
            roi[:] = roi * (1 - a) + col * a

        over(hexc('#2b0c12'), hole)
        cx = (lx + rx) / 2 - bx0
        yyy, xxx = np.mgrid[0:h, 0:w_].astype(np.float32)
        mid_bot = bot[:, 1].max() - by0
        tongue = np.clip(1 - np.hypot((xxx - cx) / ((rx - lx) * .3), (yyy - mid_bot) / max(gap.max() * .5, 4)), 0, 1)
        over(hexc('#8e3a42'), np.clip(tongue * 2.2, 0, 1) * hole)
        th = np.minimum(gap * .42, 21)
        u_b = np.stack([top[:, 0], top[:, 1] + th * np.clip(np.sin(np.pi * np.linspace(0, 1, len(th))) * 1.8, 0, 1)], 1)
        teeth = fill(np.vstack([top, u_b[::-1]]), .8) * hole
        shade = np.clip(1.0 - ((xxx - cx) / ((rx - lx) * .55)) ** 2 * .45, 0, 1)
        over((hexc('#e8dccd') * shade[..., None]).astype(np.float32), teeth)
        for k in (-.27, -.135, 0, .135, .27):
            gxp = int(cx + k * (rx - lx))
            seam = np.zeros((h, w_), np.float32)
            cv2.line(seam, (gxp, 0), (gxp, h), 1.0, 2)
            over(hexc('#8a6a64'), seam * teeth * .5)
        if gap.max() > 30:
            l_t = np.stack([bot[:, 0], bot[:, 1] - np.minimum(gap * .16, 9)], 1)
            low_teeth = fill(np.vstack([l_t, bot[::-1]]), .8) * hole
            over(hexc('#bfae9f'), low_teeth)
        # контур губ по краю отвору
        for edge, col, wd in ((top, '#4e1a24', 4), (bot, '#6a2a30', 3)):
            cv2.polylines(roi, [((edge - off) * 4).astype(np.int32)], False, [float(v) for v in hexc(col)], wd, cv2.LINE_AA, 2)
        return img, alpha

    # ----- кадр -----
    def render(self, blink=0.0, gaze=(0.0, 0.0), wide=0.0, brow_l=0.0, brow_r=0.0, furrow=0.0,
               mouth=0.75, smile=0.0, smirk=0.0, roll=0.0, yaw=0.0, pitch=0.0, breathe=0.0, cut_shirt=False,
               squint=0.0, jaw=0.0, frown=0.0, press=0.0, pucker=0.0, inner=0.0, shrug=0.0, turn=0.0):
        """-> Layer у координатах фото (1689x2143), якір між очима."""
        img = self.base.copy()
        lm = self.lm
        squint = squint + max(smile + smirk * .5, 0) * .35
        draw_eyes(img, lm, gaze=gaze, blink=blink, wide=wide, lid_col=self.lid.astype(np.float32), squint=squint)
        jaw = float(np.clip(max(jaw, (.75 - mouth) * .65), 0, 1))
        yaw, pitch, roll = np.clip(yaw, -16, 16), np.clip(pitch, -13, 13), np.clip(roll, -14, 14)
        img = self._close_mouth(img)
        alpha = self.person.copy()
        if jaw > .02:
            img, alpha = self._open_jaw(img, alpha, jaw, pucker)

        mx, my = self.xx.copy(), self.yy.copy()
        bl = sum(blink) / 2 if isinstance(blink, (tuple, list)) else blink
        for pts, up, sx in ((BROW_L, brow_l, 1), (BROW_R, brow_r, -1)):
            p = lm[pts]
            mid = p.mean(0)
            lift = float(np.clip(up - bl * .12 + wide * .15, -1, 1.25))
            self._brow(mx, my, mid[0], mid[1], -lift * 34)
            pi = lm[55 if sx == 1 else 285]
            self._bump(mx, my, pi[0], pi[1], 56, 46, sx * furrow * 16, furrow * 18 - inner * 24)
        for corner, sx, extra in ((61, -1, 0.0), (291, 1, smirk)):
            c = lm[corner]
            amt = min(smile * .7 + extra * .65, 1.0)  # без гумових губ
            if amt or frown or pucker or press:
                self._bump(mx, my, c[0], c[1], 60, 50, sx * (amt * 30 - pucker * 30 + press * 7),
                           -amt * 36 + frown * 36 + press * 6)
                self._bump(mx, my, c[0] + sx * 75, c[1] - 140, 90, 80, sx * max(amt, 0) * 9, -max(amt, 0) * 30)  # щока
        if press:
            up, lo = lm[13], lm[14]
            self._bump(mx, my, up[0], up[1] - 14, 80, 18, 0, press * 7)
            self._bump(mx, my, lo[0], lo[1] + 14, 80, 20, 0, -press * 9)
        if pucker:
            mid = lm[13]
            self._bump(mx, my, mid[0], mid[1] - 20, 60, 30, 0, -pucker * 7)
        img = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

        # окуляри: ближче до камери, тому зсуваються своєю 3D-трансформацією
        glass, ga = self.glass, self.ga
        if yaw or pitch or roll:
            ids = [33, 133, 362, 263, 168, 6, 234, 454, 70, 300, 50, 280]
            p3 = self.pts[ids].copy()
            p3[[0, 1, 2, 3, 4, 5, 8, 9, 10, 11], 2] += 15
            q = self._rotate(p3, yaw, pitch, roll)
            M = np.linalg.lstsq(np.c_[p3[:, :2], np.ones(len(ids))], q[:, :2], rcond=None)[0].T.astype(np.float32)
            head_x, head_y = self._head_field(yaw, pitch, roll)
            img = cv2.remap(img, head_x, head_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            alpha = cv2.remap(alpha, head_x, head_y, cv2.INTER_LINEAR)
            cloth = cv2.remap(self.cloth, head_x, head_y, cv2.INTER_LINEAR)
            glass = cv2.warpAffine(glass, M, (self.W, self.H))
            ga = cv2.warpAffine(ga, M, (self.W, self.H))
        else:
            cloth = self.cloth
        img = img * (1 - ga[..., None]) + glass
        alpha = np.maximum(alpha, ga * self.person.max())
        if cut_shirt:
            alpha = alpha * (1 - cloth)

        # плечі й грудна клітка
        if breathe or shrug or turn:
            mx, my = self.xx.copy(), self.yy.copy()
            chest = smooth(1520, 1950, self.yy)
            side = smooth(120, 520, np.abs(self.xx - 850))
            my += (breathe * 14 + shrug * 70 * side) * chest
            mx -= (self.xx - 850) * (breathe * .018 + turn * np.sign(self.xx - 850) * .055) * chest
            mx -= turn * 24 * chest
            img = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            alpha = cv2.remap(alpha, mx, my, cv2.INTER_LINEAR)

        fade = np.clip((self.H - 6 - self.yy) / 260, 0, 1)
        alpha = alpha * fade
        return Layer((img * alpha[..., None]).astype(np.float32), alpha.astype(np.float32), ANCHOR)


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
