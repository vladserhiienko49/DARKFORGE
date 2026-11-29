"""Knight design sheet (front / side / back) built from the game's own armor spec (scripts/player/knight_armor.gd).
Colours = armor tier 2 (blue steel) as seen in docs/img/knight.jpg. run: python3 sheet.py"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 1920 * SS, 1080 * SS
S = 420 * SS          # px per metre
FLOOR = 975 * SS

def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (4, 2, 0)], np.float32)  # BGR
C = dict(steel=hexc('#3a4a66'), dark=hexc('#1c2438'), trim=hexc('#8a6a34'), leather=hexc('#3b2a1c'),
         cloth=hexc('#4a1414'), chain=hexc('#55585e'), fur=hexc('#2a2420'), horn=hexc('#1c1a1a'),
         visor=hexc('#050405'), eyes=hexc('#3070ff'))
LIGHT = np.array([-0.55, 0.83]); LIGHT /= np.linalg.norm(LIGHT)

class Canvas:
    def __init__(self):
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        self.im = (np.array([22, 20, 18], np.float32) * (1 - y) + np.array([10, 9, 8], np.float32) * y) * np.ones((H, W, 3), np.float32)
    def put(self, mask, col, x0, y0, shade=None, edge=True):
        h, w = mask.shape
        cy0, cx0 = max(0, -y0), max(0, -x0)
        cy1, cx1 = min(h, H - y0), min(w, W - x0)
        if cy1 <= cy0 or cx1 <= cx0: return
        mask = mask[cy0:cy1, cx0:cx1]
        if shade is not None: shade = shade[cy0:cy1, cx0:cx1]
        y0, x0 = y0 + cy0, x0 + cx0
        h, w = mask.shape
        sub = self.im[y0:y0 + h, x0:x0 + w]
        c = np.ones((h, w, 3), np.float32) * col
        if shade is not None: c = c * shade[..., None]
        if edge:
            k = cv2.erode(mask.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
            rim = (mask.astype(np.float32) - k)[..., None]
            c = c * (1 - 0.55 * rim)
        a = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 0.8)[..., None]
        sub[:] = sub * (1 - a) + c * a

cv = Canvas()
def lum(nx, ny, amb=0.30, k=0.85):
    return amb + k * np.clip(nx * LIGHT[0] + ny * LIGHT[1], 0, 1)

def P(ox, x, y): return ox + x * S, FLOOR - y * S

def limb(ox, p0, p1, r0, r1, col, cap=True, amb=0.30):
    (x0, y0), (x1, y1) = P(ox, *p0), P(ox, *p1)
    r0 *= S; r1 *= S
    pad = int(max(r0, r1)) + 4
    bx0, bx1 = int(min(x0, x1)) - pad, int(max(x0, x1)) + pad
    by0, by1 = int(min(y0, y1)) - pad, int(max(y0, y1)) + pad
    ys, xs = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
    dx, dy = x1 - x0, y1 - y0; L = np.hypot(dx, dy) + 1e-6
    ux, uy = dx / L, dy / L
    t = ((xs - x0) * ux + (ys - y0) * uy) / L
    d = (xs - x0) * (-uy) + (ys - y0) * ux
    w = r0 + (r1 - r0) * np.clip(t, 0, 1)
    m = (np.abs(d) <= w) & (t >= 0) & (t <= 1)
    if cap:
        m |= ((xs - x0) ** 2 + (ys - y0) ** 2 <= r0 ** 2) | ((xs - x1) ** 2 + (ys - y1) ** 2 <= r1 ** 2)
    u = np.clip(d / np.maximum(w, 1), -1, 1)
    nz = np.sqrt(1 - u ** 2)
    nx = u * (-uy) * -1 * 0 + u * (-uy); ny = -u * ux
    # normal in image space (y down) -> flip y for light
    sh = lum(u * -uy, -(u * ux) * -1 * 0 + (-u * ux) * -1 + nz * 0.0, amb)
    sh = lum(-u * uy * 1.0, u * ux * -1.0 * -1.0 * 0 + nz * 0.55 + (-u * ux) * 0, amb)
    cv.put(m, col, bx0, by0, sh)

def ell(ox, cx, cy, rx, ry, col, amb=0.28, rot=0.0):
    px, py = P(ox, cx, cy); rx *= S; ry *= S
    pad = int(max(rx, ry)) + 4
    ys, xs = np.mgrid[int(py) - pad:int(py) + pad, int(px) - pad:int(px) + pad].astype(np.float32)
    a, b = np.cos(rot), np.sin(rot)
    X = ((xs - px) * a + (ys - py) * b) / rx; Y = (-(xs - px) * b + (ys - py) * a) / ry
    r2 = X * X + Y * Y; m = r2 <= 1
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    sh = lum(X * 0.9, -Y * 0.9 + nz * 0.0, amb) * 0 + (amb + 0.85 * np.clip(-X * 0.55 - Y * 0.60 + nz * 0.55, 0, 1))
    cv.put(m, col, int(px) - pad, int(py) - pad, sh)

def box(ox, cx, cy, w, h, col, rot=0.0, grad=0.25, amb=0.78):
    px, py = P(ox, cx, cy); w *= S; h *= S
    pad = int(np.hypot(w, h) / 2) + 4
    ys, xs = np.mgrid[int(py) - pad:int(py) + pad, int(px) - pad:int(px) + pad].astype(np.float32)
    a, b = np.cos(rot), np.sin(rot)
    X = (xs - px) * a + (ys - py) * b; Y = -(xs - px) * b + (ys - py) * a
    m = (np.abs(X) <= w / 2) & (np.abs(Y) <= h / 2)
    sh = amb + grad * (-X / (w / 2 + 1e-6)) * 0.6 + 0.12 * (-Y / (h / 2 + 1e-6))
    cv.put(m, col, int(px) - pad, int(py) - pad, np.clip(sh, 0.2, 1.3))

def frustum(ox, cx, y0, y1, w0, w1, col, amb=0.30, bulge=0.0):
    """vertical tapered cylinder seen from the side of its axis; half-width w0 at y0 (bottom), w1 at y1 (top)."""
    x0, ya = P(ox, cx, y0); _, yb = P(ox, cx, y1)
    ya, yb = int(ya), int(yb)
    pad = int(max(w0, w1) * S) + 4
    ys, xs = np.mgrid[yb:ya, int(x0) - pad:int(x0) + pad].astype(np.float32)
    t = (ya - ys) / max(1, (ya - yb))
    w = (w0 + (w1 - w0) * t + bulge * np.sin(np.pi * t)) * S
    d = xs - x0
    m = np.abs(d) <= w
    u = np.clip(d / np.maximum(w, 1), -1, 1); nz = np.sqrt(1 - u ** 2)
    sh = amb + 0.85 * np.clip(-u * 0.55 + nz * 0.62, 0, 1)
    cv.put(m, col, int(x0) - pad, yb, sh)

def glow(ox, cx, cy, r, col, a=0.9):
    px, py = P(ox, cx, cy); r *= S
    pad = int(r * 4)
    ys, xs = np.mgrid[int(py) - pad:int(py) + pad, int(px) - pad:int(px) + pad].astype(np.float32)
    g = np.exp(-((xs - px) ** 2 + (ys - py) ** 2) / (2 * r * r))[..., None] * a
    sub = cv.im[int(py) - pad:int(py) + pad, int(px) - pad:int(px) + pad]
    sub[:] = np.clip(sub + g * col * 1.0, 0, 255)

def tri(ox, pts, col, amb=0.8):
    arr = np.array([P(ox, *p) for p in pts], np.float32)
    x0, y0 = arr.min(0).astype(int) - 3; x1, y1 = arr.max(0).astype(int) + 3
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(m, [(arr - [x0, y0]).astype(np.int32)], 1)
    cv.put(m.astype(bool), col, x0, y0, np.ones(m.shape, np.float32) * amb)

# ------------------------------------------------------------------ pieces shared by views
def cape(ox, hw, y_top=1.50, y_bot=0.40, flare=0.04):
    box(ox, 0, (y_top + y_bot) / 2, hw * 2, y_top - y_bot, C['cloth'], grad=0.18, amb=0.62)
    box(ox, 0, y_bot, hw * 2 + flare, 0.04, C['trim'], grad=0.1, amb=0.85)

def sword_back(ox, front=True, flip=False):
    sx = -1 if flip else 1
    ax, ay = 0.17 * sx, 1.60
    d = np.array([-0.36 * sx, -0.93])         # blade direction (towards left hip)
    up = -d
    p_tip = np.array([ax, ay]) + d * 0.99
    limb(ox, (ax, ay) + d * 0.02, tuple(p_tip), 0.047, 0.043, C['leather'], amb=0.5)
    for k in (0.15, 0.99):
        q = np.array([ax, ay]) + d * k * 0.99
        limb(ox, tuple(q - d * 0.03), tuple(q + d * 0.03), 0.052, 0.052, C['trim'], amb=0.6)
    g0 = np.array([ax, ay]); g1 = g0 + up * 0.20
    limb(ox, tuple(g0), tuple(g1), 0.026, 0.026, C['leather'], amb=0.55)
    perp = np.array([-up[1], up[0]])
    limb(ox, tuple(g0 + perp * 0.17), tuple(g0 - perp * 0.17), 0.020, 0.020, C['trim'], amb=0.8)
    ell(ox, *(g1 + up * 0.04), 0.038, 0.038, C['trim'], amb=0.5)

def helm(ox, view):
    k = 0.70; cy = 1.69
    hw = (0.24 if view != 'side' else 0.25) * k
    frustum(ox, 0, cy - 0.20 * k, cy + 0.20 * k, hw, hw * 1.03, C['steel'], amb=0.28)
    ell(ox, 0, cy + 0.20 * k, hw * 1.03, 0.18 * k, C['steel'], amb=0.28)
    if view in ('front', 'back'):
        box(ox, 0, cy + 0.34 * k, 0.026, 0.17 * k, C['trim'], amb=0.9)
    else:
        box(ox, 0, cy + 0.385 * k, 0.40 * k, 0.035, C['trim'], amb=0.9)
    for s_ in ((-1, 1) if view != 'side' else (1,)):
        bx, by = (0.235 * k * s_ if view != 'side' else 0.0), cy + 0.15 * k
        mx, my = (bx + 0.07 * s_, by + 0.08) if view != 'side' else (0.01, by + 0.08)
        tip = (bx + 0.13 * s_, by + 0.19) if view != 'side' else (0.02, by + 0.19)
        limb(ox, (bx, by), (mx, my), 0.032, 0.022, C['horn'], amb=0.55)
        tri(ox, [(mx - 0.022, my), (mx + 0.022, my), tip], C['horn'], 0.6)
    if view == 'front':
        box(ox, 0, cy + 0.03 * k, 0.15, 0.022, C['visor'], amb=1)
        box(ox, 0, cy - 0.05 * k, 0.022, 0.10, C['visor'], amb=1)
        box(ox, 0, cy - 0.12 * k, 0.17, 0.022, C['trim'], amb=0.9)
        for s_ in (-1, 1):
            glow(ox, 0.04 * s_, cy + 0.03 * k, 0.011, np.array([40, 120, 255], np.float32), 1.0)
    elif view == 'side':
        fx = -hw - 0.005
        box(ox, fx, cy + 0.03 * k, 0.025, 0.022, C['visor'], amb=1)
        box(ox, fx, cy - 0.05 * k, 0.025, 0.10, C['visor'], amb=1)
        glow(ox, fx, cy + 0.03 * k, 0.011, np.array([40, 120, 255], np.float32), 1.0)
        box(ox, fx + 0.02, cy - 0.12 * k, 0.025, 0.022, C['trim'], amb=0.9)

def torso(ox, view):
    hw, td = (0.255, 0.2) if view != 'side' else (0.20, 0.2)
    wid = hw if view != 'side' else td
    # chain under-layer, cuirass, bands, yoke, fur, gorget
    frustum(ox, 0, 0.98, 1.10, wid * 0.80, wid * 0.85, C['chain'], amb=0.3)
    frustum(ox, 0, 1.02, 1.52, wid * 0.88, wid * 1.04, C['steel'], amb=0.30, bulge=0.012)
    if view == 'front':
        for k in range(3):
            box(ox, 0, 1.09 + 0.05 * k, 0.34, 0.045, C['steel'], amb=0.95 - 0.04 * k)
        box(ox, 0, 1.32, 0.05, 0.30, C['dark'], amb=0.9)
        box(ox, 0, 1.32, 0.10, 0.10, C['trim'], rot=np.pi / 4, amb=0.95)
    if view == 'back':
        box(ox, 0, 1.30, 0.05, 0.40, C['dark'], amb=0.9)
    box(ox, 0, 1.52, wid * 2 * 0.86 + 0.08, 0.035, C['trim'], amb=0.9)
    ell(ox, 0, 1.58, wid * 1.05, 0.05, C['fur'], amb=0.5)
    frustum(ox, 0, 1.58, 1.70, 0.12, 0.10, C['steel'], amb=0.3)

def hips(ox, view):
    wd = 0.26 if view != 'side' else 0.22
    frustum(ox, 0, 0.88, 1.00, wd * 0.9, wd * 0.88, C['leather'], amb=0.4)
    if view == 'front': box(ox, 0, 0.94, 0.09, 0.07, C['trim'], amb=0.95)
    frustum(ox, 0, 0.72, 0.89, wd * 1.0, wd * 0.90, C['steel'], amb=0.3)
    if view != 'side':
        for s_ in (-1, 1): box(ox, 0.22 * s_, 0.72, 0.09, 0.22, C['dark'], rot=-0.12 * s_, amb=0.85)
    if view == 'front':
        box(ox, 0, 0.60, 0.25, 0.60 - 0.06, C['cloth'], amb=0.62)
        box(ox, 0, 0.30, 0.255, 0.03, C['trim'], amb=0.9)
    elif view == 'back':
        pass
    else:
        box(ox, -0.20, 0.60, 0.03, 0.56, C['cloth'], amb=0.6)

def leg(ox, hx, kx_off=0.0, ankle_off=0.0, depth=False, fwd=0.0, view='front'):
    hip = (hx, 0.92); knee = (hx + kx_off, 0.50); ank = (hx + ankle_off, 0.10)
    limb(ox, hip, knee, 0.105, 0.085, C['chain'], amb=0.30)
    limb(ox, (hip[0], hip[1] - 0.02), (knee[0], knee[1] + 0.04), 0.095, 0.085, C['steel'], amb=0.30)
    ell(ox, knee[0], knee[1], 0.088, 0.088, C['steel'], amb=0.28)
    if view == 'front': box(ox, knee[0], knee[1] - 0.04, 0.11, 0.10, C['dark'], amb=0.9)
    limb(ox, (knee[0], knee[1] - 0.06), (ank[0], ank[1] + 0.12), 0.082, 0.062, C['steel'], amb=0.30)
    limb(ox, (ank[0], ank[1] + 0.12), (ank[0], ank[1] + 0.02), 0.078, 0.080, C['leather'], amb=0.35)
    limb(ox, (knee[0] + (ank[0] - knee[0]) * 0.2, 0.22), (ank[0], 0.22), 0.088, 0.088, C['trim'], amb=0.6, cap=False)
    # sabaton
    if view == 'side':
        box(ox, ank[0] - 0.07, 0.04, 0.26, 0.08, C['dark'], amb=0.9)
    else:
        box(ox, ank[0], 0.04, 0.118, 0.085, C['dark'], amb=0.9)

def arm(ox, s_, sh, el, wr, view='front', gaunt=True):
    # pauldron lames + arm
    limb(ox, sh, el, 0.075, 0.068, C['steel'], amb=0.3)
    ell(ox, el[0], el[1], 0.07, 0.07, C['dark'], amb=0.3)
    limb(ox, el, wr, 0.067, 0.056, C['steel'], amb=0.3)
    limb(ox, (el[0] + (wr[0] - el[0]) * 0.93, el[1] + (wr[1] - el[1]) * 0.93), wr, 0.072, 0.072, C['trim'], amb=0.6, cap=False)
    # gauntlet
    gx, gy = wr[0] + (wr[0] - el[0]) * 0.28, wr[1] + (wr[1] - el[1]) * 0.28
    limb(ox, wr, (gx, gy), 0.075, 0.062, C['dark'], amb=0.35)
    ell(ox, gx, gy - 0.03, 0.055, 0.065, C['steel'], amb=0.3)
    # pauldron
    ell(ox, sh[0], sh[1] + 0.02, 0.175, 0.14, C['steel'], amb=0.28)
    for k in range(3):
        ell(ox, sh[0] + 0.005 * s_ * k, sh[1] - 0.04 - 0.045 * k, 0.17 - 0.013 * k, 0.03, C['dark'] if k % 2 == 0 else C['steel'], amb=0.4)

def shield(ox, cx, cy, edge_on=False, back=False):
    if edge_on:
        ell(ox, cx, cy, 0.035, 0.27, C['dark'], amb=0.3)
        return
    ell(ox, cx, cy, 0.285, 0.285, C['trim'], amb=0.35)
    ell(ox, cx, cy, 0.255, 0.255, C['leather'] if back else C['steel'], amb=0.32)
    if back:
        box(ox, cx, cy, 0.06, 0.40, C['dark'], amb=0.5); ell(ox, cx, cy, 0.06, 0.06, C['trim'], amb=0.5)
    else:
        ell(ox, cx, cy, 0.075, 0.075, C['trim'], amb=0.45)
        ell(ox, cx, cy, 0.04, 0.04, hexc('#ffb040') * 1.0, amb=0.8)

# ------------------------------------------------------------------ views
def view_front(ox):
    cape(ox, 0.27, 1.50, 0.40)
    sword_back(ox)
    leg(ox, -0.115, -0.015, -0.03); leg(ox, 0.115, 0.015, 0.03)
    hips(ox, 'front')
    torso(ox, 'front')
    arm(ox, -1, (-0.335, 1.46), (-0.40, 1.19), (-0.43, 0.93))
    arm(ox, 1, (0.335, 1.46), (0.40, 1.19), (0.43, 0.93))
    shield(ox, 0.50, 1.00)
    ell(ox, 0.335, 1.46 + 0.02, 0.0, 0.0, C['steel'])  # no-op guard
    helm(ox, 'front')

def view_side(ox):
    # facing left: x_img = z (front = left)
    box(ox, 0.215, 1.20, 0.045, 1.28, C['leather'], amb=0.5)            # scabbard edge-on
    cape_pts = [(0.17, 1.50), (0.21, 1.50), (0.30, 0.40), (0.23, 0.40)]
    tri(ox, cape_pts, C['cloth'], 0.6)
    tri(ox, [(0.23, 0.40), (0.30, 0.40), (0.30, 0.36), (0.23, 0.36)], C['trim'], 0.9)
    leg(ox, 0.03, -0.05, -0.04, view='side'); leg(ox, -0.03, 0.06, 0.09, view='side')
    hips(ox, 'side'); torso(ox, 'side')
    arm(ox, -1, (-0.01, 1.46), (-0.06, 1.20), (-0.13, 0.95), view='side')
    shield(ox, -0.12, 1.02, edge_on=True)
    helm(ox, 'side')

def view_back(ox):
    leg(ox, -0.115, -0.015, -0.03, view='back'); leg(ox, 0.115, 0.015, 0.03, view='back')
    hips(ox, 'back')
    torso(ox, 'back')
    arm(ox, -1, (-0.335, 1.46), (-0.40, 1.19), (-0.43, 0.93))
    arm(ox, 1, (0.335, 1.46), (0.40, 1.19), (0.43, 0.93))
    shield(ox, -0.50, 1.00, back=True)
    cape(ox, 0.27, 1.50, 0.40)
    sword_back(ox)
    helm(ox, 'back')

view_front(420 * SS)
view_side(960 * SS)
view_back(1500 * SS)

img = cv2.resize(cv.im, (W // SS, H // SS), interpolation=cv2.INTER_AREA)
# film grain + vignette
yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
v = 1 - 0.35 * np.clip(((xx / img.shape[1] - .5) ** 2 + (yy / img.shape[0] - .5) ** 2) * 2.2, 0, 1)
img = np.nan_to_num(img); img = np.clip(img * v[..., None] + np.random.default_rng(1).normal(0, 2.2, img.shape[:2])[..., None], 0, 255).astype(np.uint8)
pil = Image.fromarray(img[:, :, ::-1]); d = ImageDraw.Draw(pil)
F = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
f1 = ImageFont.truetype(F, 34); f2 = ImageFont.truetype(F, 22)
d.text((60, 36), "EMBERS OF THE SPIRE — ЛИЦАР · дизайн-лист", font=f1, fill=(215, 200, 170))
d.text((60, 82), "Побудовано з броні в коді гри (knight_armor.gd), кольори як у docs/img/knight.jpg", font=f2, fill=(150, 140, 125))
for x, t in ((420, "СПЕРЕДУ"), (960, "ЗБОКУ"), (1500, "ЗЗАДУ")):
    w = d.textlength(t, font=f2); d.text((x - w / 2, 1032), t, font=f2, fill=(170, 160, 140))
pal = [('steel', '#3a4a66'), ('dark', '#1c2438'), ('trim', '#8a6a34'), ('leather', '#3b2a1c'), ('cloth', '#4a1414'), ('chain', '#55585e'), ('fur', '#2a2420'), ('eyes', '#ff7a30')]
for i, (n, h) in enumerate(pal):
    x = 1560 - 0 + 0;
    d.rectangle((60 + i * 44, 1030, 60 + i * 44 + 36, 1062), fill=h, outline=(90, 85, 75))
pil.save('/home/user/DARKFORGE/series/knight/knight_sheet.png')
print('saved')
