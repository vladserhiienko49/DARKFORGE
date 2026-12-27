"""Шаховий світ: небо з чорнильними хмарами, нескінченна дошка, золоті креслення, годинник."""
import cv2
import numpy as np

from fx import GILT, H, INK, W, XX, YY, blur, hexc, lut, noise, noise_tex, ramp_lut, smooth, text_layer
from pieces import piece

SKY = {
    'mono': ramp_lut([(0, '#050508'), (.35, '#17171f'), (.6, '#45434c'), (.8, '#8a8684'), (1, '#e8e2d8')]),
    'night': ramp_lut([(0, '#03040a'), (.35, '#10152b'), (.6, '#2b3050'), (.8, '#6c6488'), (1, '#e6d8d0')]),
    'gold': ramp_lut([(0, '#0c0502'), (.3, '#2c1606'), (.55, '#6e3d0b'), (.75, '#c8861f'), (.9, '#ffd470'), (1, '#fff6d0')]),
}


def sky(t, mode='mono', horizon=900, sun=(540, 700), sun_r=520, sun_i=.5, speed=1.0):
    """Мальоване небо: два шари хмар + ореол."""
    a = noise(11, t * 22 * speed, 0, .7, 1.6)
    b = noise(23, -t * 37 * speed + 400, 80, 1.3, 2.6)
    warp = noise(5, t * 9, t * 5, 1.1, 1.1)
    c = np.clip((a * .65 + b * .35 - .5) * 2.4 + (warp - .5) * .8 + .5, 0, 1)
    c = np.floor(c * 7 + smooth(.35, .65, (c * 7) % 1)) / 7  # мальовані плями
    vert = smooth(-200, horizon, YY)
    d2 = ((XX - sun[0]) / sun_r) ** 2 + ((YY - sun[1]) / sun_r) ** 2
    v = .08 + .22 * vert + (c - .5) * (.28 + .3 * vert) + np.exp(-d2) * sun_i
    return lut(SKY[mode], v)


def project(cam, X, Z, y=0.0):
    """Світ -> екран. cam = dict(x, z, yh, f, hc). Повертає (sx, sy, масштаб px/од.)."""
    dz = Z - cam['z']
    if dz < .15:
        return None
    s = cam['f'] / dz
    return (W / 2 + s * (X - cam['x']), cam['yh'] + s * (cam['hc'] - y), s)


def board(img, cam, wave=None, mode='mono', fog=None, shine=0.0):
    """Шахова підлога з чесною перспективою. wave = (X, Z, радіус) золотої хвилі."""
    y0 = max(0, int(cam['yh']) + 1)
    if y0 >= H:
        return img
    yy, xx = YY[y0:] - cam['yh'], XX[y0:] - W / 2
    Z = cam['f'] * cam['hc'] / yy
    X = xx * Z / cam['f'] + cam['x']
    Zw = Z + cam['z']
    kx = cam['f'] / np.maximum(Z, 1e-3)
    kz = yy * yy / (cam['f'] * cam['hc'])
    cx = np.clip(np.sin(np.pi * X) * kx * .5, -1, 1)
    cz = np.clip(np.sin(np.pi * Zw) * kz * .5, -1, 1)
    chk = (cx * cz) * .5 + .5
    ox, oz = (X * 60) % 2048, (Zw * 60) % 2048
    tex = cv2.remap(noise_tex(31), ox.astype(np.float32), oz.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    vein = cv2.remap(noise_tex(37), (ox * 2.3 % 2048).astype(np.float32), (oz * 2.3 % 2048).astype(np.float32),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    marble = (tex - .5) * .34 + np.exp(-((vein - .5) / .012) ** 2) * .12
    v = .11 + chk * .6 + marble
    col = lut(INK, v)
    if wave is not None:
        gx, gz, R = wave
        d = np.hypot(X - gx, Zw - gz) + (tex - .5) * 1.6
        g = smooth(R + .12, R - .12, d)[..., None]
        refl = .1 * np.sin((X + Zw) * 2.3) + .08 * np.sin(X * 7 - Zw * 3)
        gold = lut(GILT, .2 + chk * .52 + marble + refl * chk + shine)
        col = col * (1 - g) + gold * g
        if R > 0:
            front = np.exp(-((d - R) / .16) ** 2)[..., None]
            col = col + front * np.array([.45, .85, 1.0], np.float32) * np.clip(1 - kz / 90, 0, 1)[..., None]
    f = np.clip(1 - np.exp(-Z / 16), 0, 1)[..., None]
    fc = fog if fog is not None else (hexc('#8a8581') if mode == 'mono' else hexc('#c98a2a') if mode == 'gold' else hexc('#383652'))
    col = col * (1 - f) + fc * f
    edge = smooth(0, 4, YY[y0:] - cam['yh'])[..., None]
    img[y0:] = img[y0:] * (1 - edge) + col * edge
    return img


def stand(img, cam, name, mat, X, Z, height=1.6, y=0.0, rot=0.0, reflect=.28, layer=None, haze=None):
    """Поставити фігуру на дошку (height — у клітинах, для короля)."""
    p = project(cam, X, Z, y)
    if p is None:
        return
    sx, sy, s = p
    lay = layer if layer is not None else piece(name, mat)
    ks = height * s / 1040
    if sx < -400 * ks or sx > W + 400 * ks or ks > 6:
        return
    if reflect and y == 0:
        rgb, a = lay.warp(sx, sy, ks, rot)
        rows = np.nonzero(a.any(axis=1))[0]
        if len(rows):
            top, bot = rows[0], min(H - 1, int(sy))
            h = max(0, min(bot - top, H - 1 - bot))
            if h > 2:
                fa = a[bot - h:bot][::-1] * (np.linspace(1, 0, h, dtype=np.float32)[:, None] * reflect)
                fr = rgb[bot - h:bot][::-1] * (np.linspace(1, 0, h, dtype=np.float32)[:, None, None] * reflect)
                img[bot:bot + h] = img[bot:bot + h] * (1 - fa[..., None]) + fr
    if y >= 0:  # контактна тінь
        g = project(cam, X, Z, 0)
        r = .34 * s * height / 1.6
        x0, x1 = int(max(g[0] - r * 2, 0)), int(min(g[0] + r * 2, W))
        y0, y1 = int(max(g[1] - r * .7, 0)), int(min(g[1] + r * .7, H))
        if x1 > x0 and y1 > y0:
            d = ((XX[y0:y1, x0:x1] - g[0]) / r) ** 2 + ((YY[y0:y1, x0:x1] - g[1]) / (r * .24)) ** 2
            img[y0:y1, x0:x1] *= 1 - np.exp(-d * 1.6)[..., None] * .6
    hz = None if haze is None else np.clip(1 - np.exp(-(Z - cam['z']) / 18), 0, .85)
    dof = max(0.0, (Z - cam['z'] - 12) * .18)
    lay.draw(img, sx, sy, ks, rot, blur_s=min(dof, 3.0), tint=haze, tint_a=hz or 0.0)


def design(img, t, progress, cx, cy, scale=1.0, alpha=1.0, color='#ffd27a'):
    """«Задум»: золоті креслення, що самі себе малюють."""
    if progress <= 0 or alpha <= 0:
        return img
    lay = np.zeros((H, W), np.uint8)

    def arc(r, a0, frac, th):
        cv2.ellipse(lay, (int(cx * 4), int(cy * 4)), (int(r * scale * 4), int(r * scale * 4)), 0,
                    a0, a0 + 360 * min(1, frac), 255, th, cv2.LINE_AA, 2)

    def line(p, q, th, frac=1.0):
        q = (p[0] + (q[0] - p[0]) * frac, p[1] + (q[1] - p[1]) * frac)
        cv2.line(lay, (int(p[0] * 4), int(p[1] * 4)), (int(q[0] * 4), int(q[1] * 4)), 255, th, cv2.LINE_AA, 2)

    def pt(r, a):
        return (cx + np.cos(a) * r * scale, cy + np.sin(a) * r * scale)

    for i, (r, th, sp) in enumerate(((210, 3, 40), (330, 2, -25), (352, 2, -25), (500, 3, 15), (660, 2, -9), (840, 2, 6))):
        arc(r, t * sp + i * 70, progress * 1.6 - i * .1, th)
    for n, r, sp, step in ((12, 500, .12, 5), (8, 330, -.2, 3), (16, 660, .05, 7)):
        ang = np.arange(n) / n * 6.2832 + t * sp
        for i in range(n):
            f = np.clip(progress * 2 - i / n, 0, 1)
            if f > 0:
                line(pt(r, ang[i]), pt(r, ang[(i + step) % n]), 1, f)
    for i in range(96):  # зубці шестерні
        a = i / 96 * 6.2832 - t * .1
        if i / 96 < progress * 1.4:
            line(pt(840, a), pt(876 if i % 8 else 920, a), 3 if i % 8 == 0 else 2)
    for i in range(24):
        a = i / 24 * 6.2832 + t * .05
        line(pt(120, a), pt(1300, a), 1, np.clip(progress * 1.5 - .4, 0, 1))
    m = lay.astype(np.float32) / 255
    d = np.hypot(XX - cx, YY - cy)
    m *= np.clip(1.25 - d / (1300 * scale), 0, 1) * alpha
    col = hexc(color)
    img += (m * .85 + blur(m, 16) * 2.2)[..., None] * col
    return img


ROMAN = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def clock(img, cx, cy, r, hour, minute, alpha=1.0, color='#e9e2d6', tilt=0.0):
    """Напівпрозорий циферблат."""
    if r < 8 or alpha <= 0:
        return img
    lay = np.zeros((H, W), np.uint8)
    c = (int(cx * 4), int(cy * 4))
    for k, th in ((1.0, 6), (.95, 2), (.66, 2)):
        cv2.circle(lay, c, int(r * k * 4), 255, max(1, int(th * r / 400)), cv2.LINE_AA, 2)
    for i in range(60):
        a = i / 60 * 6.2832 + tilt
        r0 = .86 if i % 5 == 0 else .9
        p = (int((cx + np.sin(a) * r * r0) * 4), int((cy - np.cos(a) * r * r0) * 4))
        q = (int((cx + np.sin(a) * r * .94) * 4), int((cy - np.cos(a) * r * .94) * 4))
        cv2.line(lay, p, q, 255, max(1, int((5 if i % 5 == 0 else 2) * r / 500)), cv2.LINE_AA, 2)
    for ang, ln, th in ((hour, .46, .05), (minute, .74, .03)):
        a = ang + tilt
        d = np.array([np.sin(a), -np.cos(a)])
        n = np.array([-d[1], d[0]])
        o = np.array([cx, cy])
        pts = np.array([o - d * r * .12, o + n * r * th, o + d * r * ln, o - n * r * th])
        cv2.fillConvexPoly(lay, (pts * 4).astype(np.int32), 255, cv2.LINE_AA, 2)
    m = lay.astype(np.float32) / 255 * alpha
    col = hexc(color)
    img *= 1 - m[..., None] * .8
    img += m[..., None] * col * .8
    for i, s in enumerate(ROMAN):
        a = i / 12 * 6.2832 + tilt
        x, y = cx + np.sin(a) * r * .76, cy - np.cos(a) * r * .76
        sc = r / 700
        if -80 < x < W + 80 and -80 < y < H + 80 and sc > .12:
            text_layer(s, 90, 'Bold', 0, False, color).draw(img, x, y, sc, np.degrees(a), alpha=alpha * .85)
    return img
