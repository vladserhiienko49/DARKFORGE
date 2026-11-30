"""Scene builders + frame composer."""
import numpy as np, cv2, os, pickle
from gfx import F, hexc, fbm
import world as Wd
from world import PL, Fog, Scene, W, H, flick, glow, flame_patch, add_patch, Particles, draw_layer, draw_fog, render_char, scene_lights, grade
import paint as P

CACHE = '/home/user/DARKFORGE/series/engine/_scene_%s.pkl'

# ------------------------------------------------------------------ floor / back fills
def floor_frame(cam, scn, kind, t=0):
    """screen-space perspective floor below the horizon + ceiling/sky above (flat fill)."""
    ps, cx, cy = cam['ps'], cam['x'], cam['y']
    hy = H / 2 + cam.get('shy', 0)
    out = np.zeros((H, W, 3), F)
    ys = np.arange(H, dtype=F)
    below = ys > hy + 1
    out[:] = scn.back_col
    if getattr(scn, 'sky_img', None) is not None: out[:int(hy) + 1] = scn.sky_img[:int(hy) + 1] if int(hy) + 1 <= H else scn.sky_img
    if cy <= 0.05: return out
    r = ys[below] - hy
    sc = r / cy                                   # px per metre at that row (for plane Y=0)
    Zd = ps * scn.Z0 / sc                         # depth in metres
    xs = np.arange(W, dtype=F)[None, :]
    xw = cx + (xs - W / 2) / sc[:, None]
    T = 2.4
    fv = (Zd / T)
    row = np.floor(fv)
    xw2 = xw + (row[:, None] % 2) * T / 2
    fu = (xw2 / T) % 1.0; fvr = (fv % 1.0)[:, None]
    du = np.minimum(fu, 1 - fu) * T; dv = np.minimum(fvr, 1 - fvr) * T
    foot = (1.0 / sc)[:, None] * 1.6 + 0.012
    seam = np.clip(1 - np.minimum(du, dv * np.ones_like(du)) / (foot + 0.03), 0, 1) ** 1.5
    cid = np.floor(xw2 / T) * 7.13 + row[:, None] * 3.71
    var = 0.78 + 0.35 * (np.sin(cid * 12.9898) * 43758.5453 % 1.0)
    n = fbm(64, 64, 3, 6, 4)
    u_ = ((xw * 40) % 64).astype(np.float32); v_ = ((Zd[:, None] * np.ones_like(xw) * 40) % 64).astype(np.float32)
    grain = cv2.remap(n, u_, v_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    if kind == 'stone':
        col = scn.floor_col[None, None, :] * (var * (0.7 + 0.6 * grain) * (1 - 0.8 * seam))[..., None]
    else:  # outdoor dirt/grass
        road = np.exp(-((Zd - (scn.Z0 + 0.6)) / 1.7) ** 6)[:, None]
        gcol = scn.floor_col[None, None, :] * (0.55 + 0.9 * grain)[..., None]
        rcol = scn.road_col[None, None, :] * (0.6 + 0.9 * grain)[..., None]
        rut = (np.exp(-((Zd - (scn.Z0 + 0.1)) / 0.12) ** 2) + np.exp(-((Zd - (scn.Z0 + 1.1)) / 0.12) ** 2))[:, None]
        col = (rcol * (1 - 0.35 * rut[..., None]) * road[..., None] + gcol * (1 - road[..., None]))
    # distance fog toward the back colour
    fogk = np.clip(1 - (Zd / 40.0), 0, 1)[:, None, None] ** 0.7
    col = col * fogk + np.asarray(scn.back_col, F) * (1 - fogk)
    out[below] = col
    return out

def set_back(scn, back_col, floor_col, road_col=None):
    scn.back_col = np.asarray(back_col, F); scn.floor_col = np.asarray(floor_col, F); scn.road_col = np.asarray(road_col if road_col is not None else floor_col, F)

# ------------------------------------------------------------------ crypt hall
def crypt_scene(kind='hall'):
    key = CACHE % kind
    layers = []; flames = []; lights = []
    Z0 = 4.0
    dark = 0.85
    wall, a = P.crypt_wall(100, 9, 110, 1, dark=0.75, arches=True)
    wall = P.haze(wall, hexc('#0d0d12'), 0.35)
    layers.append(PL(P.pack(wall, a), 110, -25, 8.2, 16.0, name='far_wall'))
    # mid columns with torches
    cols = []
    for i in range(0, 16):
        cx = -12 + i * 7.0
        img, aa = P.column(1.6, 7.4, 100, 20 + i, lightx=-0.7, dark=0.9)
        h, w = aa.shape
        lm = np.zeros((h, w), F)
        # torch bracket on column left side
        bx, by = int(w / 2 - 0.45 * 100), int(h - 2.0 * 100)
        P.torch_bracket(img, aa, bx, by, 100)
        yy, xx = np.mgrid[0:h, 0:w].astype(F)
        lm = np.exp(-((xx - bx) ** 2 + (yy - (by - 1.2 * 100)) ** 2) / (2 * 110.0 ** 2))
        img = P.haze(img, hexc('#0d0d12'), 0.18)
        layers.append(PL(P.pack(img, aa), 100, cx - 0.8, 7.4 - 0.5 + 0.0, 9.0, lm=(np.clip(lm, 0, 1) * 255).astype(np.uint8), name='col%d' % i, dyn=0.9))
        # ground level for column: its image bottom must sit at Y=0 -> y_top = hm_img
        layers[-1].y_top = aa.shape[0] / 100.0
        flames.append(dict(X=cx - 0.45, Y=3.3, Z=9.0, size=0.5, seed=100 + i))
        lights.append(dict(X=cx - 0.6, Y=2.8, Z=Z0 - 2.2, z=1.2, col=(70, 150, 255), k=0.9, r=5.5, seed=100 + i))
    # altar
    if kind == 'hall':
        alt, aa, lm = P.altar(240)
        layers.append(PL(P.pack(alt, aa), 240, 14 - 7.5, 5.5, Z0 + 0.02, lm=(np.clip(lm, 0, 1) * 255).astype(np.uint8), name='altar', dyn=0.6))
        for sgn in (-1, 1):
            flames.append(dict(X=14 + sgn * 3.6, Y=0.93, Z=Z0 + 0.02, size=0.55, seed=300 + sgn))
        lights.append(dict(X=14, Y=2.4, Z=Z0 - 1.5, z=1.0, col=(80, 160, 230), k=1.1, r=7.0, seed=400))
    # foreground columns (blurred wipes)
    for i in range(6):
        img, aa = P.column(2.4, 9.0, 60, 70 + i, lightx=-0.7, dark=0.30)
        layers.append(PL(P.pack(img, aa), 60, -6 + i * 12.5 - 1.2, 9.0, 2.1, blur=7.0, name='fgcol%d' % i))
    scn = Scene(Z0, layers, fog=[Fog(11.0, 4.0, 0.0, (40, 36, 34), 0.55, 1, speed=0.35, wm=120, x0=-30), Fog(2.8, 2.6, -0.5, (50, 46, 44), 0.18, 5, speed=0.5, wm=120, x0=-30)],
                ambient=(0.30, 0.27, 0.32), rim=(30, 22, 14))
    scn.flames = flames; scn.lights = lights
    set_back(scn, hexc('#08080c'), hexc('#2a2b2f'))
    scn.floor_kind = 'stone'
    scn.parts = [Particles(220, (-20, 70, 0, 7), 3, 'dust', col=(150, 190, 235), speed=(0.02, 0.01), Zr=(1.5, 12))]
    scn.tint = (1.0, 0.98, 1.04)
    return scn

# ------------------------------------------------------------------ outdoors
def outdoor_scene(kind='road'):
    Z0 = 4.0
    layers = []; flames = []; lights = []
    mt, summit = P.mountain(130.0, 5, 30.0)
    layers.append(mt)
    layers.append(P.hills(11, 95.0, hexc('#1a1626'), 0.55, wm=260, hm=22, A=11, haze_col=hexc('#5a4050'), amt=0.45))
    layers.append(P.hills(12, 60.0, hexc('#15121e'), 0.7, wm=220, hm=22, A=14, haze_col=hexc('#4a3848'), amt=0.35))
    if kind == 'road':
        layers.append(P.houses(7, 46.0, wm=160, hm=14, A=16))
    layers.append(P.forest_layer(21, 26.0, 130, 16, 22, hexc('#0e0d14'), 70, 7, 12, dead=0.25, amt=0.35, hcol=hexc('#3a3040'), name='forest_far'))
    layers.append(P.forest_layer(22, 13.0, 90, 14, 28, hexc('#0b0a10'), 34, 7, 13, dead=0.35, amt=0.2, hcol=hexc('#2a2430'), name='forest_mid'))
    if kind == 'grave':
        layers.append(P.graves(31, 12.0, 90, 4, 40, hexc('#2a2a30'), 60, amt=0.35, hcol=hexc('#3a3040'), name='graves_far'))
        layers.append(P.graves(32, Z0 + 0.05, 80, 3.0, 90, hexc('#1c1c22'), 26, amt=0.0, hcol=hexc('#3a3040'), name='graves_mid'))
    lampsX = []
    if kind == 'road':
        h = 4; A = 80
        lampsX = [-10.5, -7.0, -3.5, 0.0, 10.0, 13.5, 17.0, 20.5, 24.0, 27.5, 31.0, 34.5]
        wm = 80; img = np.zeros((int(5 * A), int(wm * A), 3), F); aa = np.zeros(img.shape[:2], F)
        for x in lampsX:
            P.lamp_post(img, aa, (x + 40) * A, img.shape[0] - 2, A)
        # Orest's own post + barrel
        P.lamp_post(img, aa, (5.0 + 40) * A, img.shape[0] - 2, A)
        cv2.rectangle(img, (int((4.2 + 40) * A), int(img.shape[0] - 0.8 * A)), (int((4.6 + 40) * A), img.shape[0] - 2), (30, 48, 66), -1); cv2.rectangle(aa, (int((4.2 + 40) * A), int(img.shape[0] - 0.8 * A)), (int((4.6 + 40) * A), img.shape[0] - 2), 1.0, -1)
        img = P.haze(img, hexc('#1a1626'), 0.12)
        layers.append(PL(P.pack(img, aa), A, -40, 5.0, Z0 + 0.03, name='posts'))
        for x in lampsX + [5.0]:
            lx = x + 0.65
            flames.append(dict(X=lx, Y=2.36, Z=Z0 + 0.03, size=0.28, seed=int(x * 7) + 500, lamp=True, tag=x))
            lights.append(dict(X=lx, Y=2.2, Z=Z0 - 1.2, z=1.0, col=(80, 160, 255), k=1.0, r=4.8, seed=int(x * 7) + 500, lamp=True, tag=x))
    layers.append(P.fg_grass(41, 1.8, 60, 1.4, 90, hexc('#08080b'), 150, blur=7.0))
    fogs = [Fog(40.0, 14, 0, (90, 66, 78), 0.55, 3, speed=0.2, wm=300, A=8, x0=-120), Fog(14.0, 4, 0, (80, 58, 70), 0.6, 4, speed=0.3, wm=160, x0=-60),
            Fog(3.0, 2.4, -0.3, (74, 56, 66), 0.16 if kind == 'road' else 0.28, 6, speed=0.45, wm=120, x0=-50)]
    if kind == 'grave': fogs.append(Fog(6.0, 3.0, 0, (96, 74, 86), 0.7, 7, speed=0.25, wm=140, x0=-60))
    scn = Scene(Z0, layers, fog=fogs, ambient=(0.45, 0.40, 0.52), rim=(40, 26, 30))
    scn.flames = flames; scn.lights = lights; scn.summit = summit
    scn.sky_img = P.sky_screen()
    set_back(scn, hexc('#2a2038'), hexc('#1a1c18'), hexc('#3b3226'))
    scn.floor_kind = 'dirt'
    scn.parts = [Particles(160, (-30, 60, 0, 6), 9, 'ash', col=(120, 150, 190), speed=(0.03, -0.01), Zr=(1.8, 14))]
    scn.tint = (1.04, 0.99, 0.97)
    return scn

# ------------------------------------------------------------------ frame composer
def compose(scn, cam, t, actors, lamps_on=None, eye_k=0.0, extra=None, light_boost=1.0):
    f = floor_frame(cam, scn, scn.floor_kind, t)
    if scn.layers and scn.layers[0].name == 'sky':
        f = f  # sky drawn as a layer
    fk = flick(1, t)
    items = []
    for l in scn.layers: items.append((l.Z, 0, l))
    for g in scn.fogs: items.append((g.Z, 1, g))
    items.sort(key=lambda x: -x[0])
    def flames_at(zmin, zmax):
        for fl in scn.flames:
            if not (zmin < fl['Z'] <= zmax): continue
            inten = 1.0
            if fl.get('lamp') and lamps_on is not None: inten = float(lamps_on(fl['tag'], t))
            if inten < 0.03: continue
            sx, sy, sc = scn.project(cam, fl['X'], fl['Y'], fl['Z'])
            if sx < -200 or sx > W + 200 or sy < -200 or sy > H + 200: continue
            size = fl['size'] * sc * (0.35 + 0.65 * inten)
            if size < 3: continue
            patch, fv = flame_patch(size, fl['seed'], t)
            add_patch(f, patch * 0.9, sx, sy)
            glow(f, sx, sy - size * 0.4, size * 2.4, (40, 120, 255), 0.45 * fv * light_boost * inten)
            glow(f, sx, sy - size * 0.4, size * 6.0, (20, 70, 200), 0.10 * fv * light_boost * inten)
    back_items = [it for it in items if it[0] > scn.Z0]; front_items = [it for it in items if it[0] <= scn.Z0]
    def run(lst, after=None):
        for Zv, kind, obj in lst:
            if kind == 0:
                f_ = draw_layer(f, obj, cam, scn, fk)
                f[:] = f_
                if obj.name == 'mountain' and eye_k > 0 and hasattr(scn, 'summit'):
                    sx, sy, sc = scn.project(cam, scn.summit[0], scn.summit[1], obj.Z)
                    pulse = 0.55 + 0.45 * np.sin(t * 2.4)
                    rc = max(14.0, 0.10 * cam['ps'])
                    glow(f, sx, sy, rc, (70, 170, 255), 1.1 * eye_k * pulse)
                    glow(f, sx, sy, rc * 3.6, (40, 110, 240), 0.55 * eye_k * pulse)
                    glow(f, sx, sy, rc * 9.0, (30, 70, 200), 0.20 * eye_k * pulse)
            else:
                f[:] = draw_fog(f, obj, cam, scn, t)
    run(back_items)
    flames_at(scn.Z0, 1e9)
    # actors
    lights = scene_lights(scn, cam, t, flick)
    if lamps_on is not None:
        lights = []
        for l, ld in zip([l for l in scn.lights if l.get('on', True)], scene_lights(scn, cam, t, flick)):
            iv = float(lamps_on(l['tag'], t)) if l.get('lamp') else 1.0
            if iv < 0.03: continue
            lights.append(dict(ld, k=ld['k'] * iv))
    for ac in actors:
        res = render_char(ac['rig'], ac['pose'], ac.get('root', (0, 0)), cam, scn, (ac['x'], 0.0), flip=ac.get('flip', False), hide=ac.get('hide', ()), lights=[dict(l, k=l['k'] * light_boost) for l in lights], ambient=ac.get('ambient'), rim=ac.get('rim'))
        if res is None: continue
        lit, a, (x0, y0), (ox, oy) = res
        sh = np.zeros((H, W), F)
        cv2.ellipse(sh, (int(ox), int(oy)), (int(0.55 * cam['ps']), int(0.09 * cam['ps'])), 0, 0, 360, 0.55, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), max(2.0, 0.05 * cam['ps']))
        f *= (1 - sh[..., None])
        k = ac.get('fade', 1.0)
        h_, w_ = a.shape
        reg = f[y0:y0 + h_, x0:x0 + w_]
        reg[:] = reg * (1 - (a * k)[..., None]) + np.clip(lit, 0, 255) * (a * k)[..., None]
    flames_at(0, scn.Z0)
    run(front_items)
    for p in scn.parts or []:
        f = p.draw(f, cam, scn, t, 1.0)
    if extra: f = extra(f)
    return f
