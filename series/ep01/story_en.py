"""Episode 1 'Каземати → Орест' : frame_at(T) -> 1080x1920 BGR uint8."""
import sys, json, os
sys.path.insert(0, '/home/user/DARKFORGE/series/engine')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import knight, npcs, scenes, world
from world import W, H, grade, glow
from gfx import F, hexc

IMG = '/home/user/vladserhiienko49/embers-of-the-spire/docs/img'
FPS = 30; TOTAL = 90.0
VO = {d['key']: d for d in json.load(open('/home/user/DARKFORGE/series/ep01/vo_en/vo_en.json'))}
VO_START = {k: d['start'] for k, d in VO.items()}
FONT = '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
FONT_I = '/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf'
CINZEL = '/home/user/DARKFORGE/world_awakens/assets/fonts/Cinzel-Bold.ttf'

_S = {}
def S():
    if not _S:
        _S['K'] = knight.make_rig(); _S['O'] = npcs.make_orest(); _S['Wr'] = npcs.make_wraith()
        _S['hall'] = scenes.crypt_scene('hall'); _S['road'] = scenes.outdoor_scene('road'); _S['grave'] = scenes.outdoor_scene('grave')
        _S['img'] = {n: cv2.imread(f'{IMG}/{n}.jpg') for n in ('eye', 'serpent', 'arena')}
        _S['subs'] = build_subs()
    return _S

def ss(x): x = float(np.clip(x, 0, 1)); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def seg(T, a, b): return ss((T - a) / (b - a))

def cam_keys(T, keys):
    """keys: list of (t, x, y, ps); smoothstep between consecutive keys."""
    if T <= keys[0][0]: return dict(x=keys[0][1], y=keys[0][2], ps=keys[0][3])
    for (t0, *a), (t1, *b) in zip(keys[:-1], keys[1:]):
        if T <= t1:
            u = ss((T - t0) / max(1e-6, t1 - t0))
            return dict(x=lerp(a[0], b[0], u), y=lerp(a[1], b[1], u), ps=lerp(a[2], b[2], u))
    return dict(x=keys[-1][1], y=keys[-1][2], ps=keys[-1][3])

SHOT_CUTS = [5.9, 11.94, 16.25, 21.5, 26.2, 28.4, 36.3, 41.8, 45.4, 48.8, 50.5, 56.2, 58.4, 59.6, 67.0, 77.6, 83.4, 84.8, 87.0]
def drift(T):
    for c0, c1 in zip(SHOT_CUTS[:-1], SHOT_CUTS[1:]):
        if c0 <= T < c1: return 1.0 + 0.055 * ss((T - c0) / (c1 - c0))
    return 1.0

def bloom(f):
    sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(sm - 140, 0, None)
    bl = cv2.GaussianBlur(br, (0, 0), 12) + cv2.GaussianBlur(br, (0, 0), 36) * 0.6
    return f + cv2.resize(bl, (W, H), interpolation=cv2.INTER_LINEAR) * 0.5

def shake(T, amp=1.0):
    return dict(shx=amp * (2.2 * np.sin(T * 1.9) + 1.1 * np.sin(T * 4.3 + 1)), shy=amp * (1.8 * np.sin(T * 1.5 + 2) + 0.9 * np.sin(T * 3.7)))

# ------------------------------------------------------------------ subtitles
def wrap(draw, text, font, maxw):
    words = text.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def chunks(text, maxc=46):
    import re
    parts = re.findall(r'[^.?!…]+[.?!…]*', text.replace('«', '').replace('»', ''))
    out = []
    for p in parts:
        p = p.strip()
        if not p: continue
        if out and len(out[-1]) + len(p) < maxc: out[-1] += ' ' + p
        else: out.append(p)
    return out

def build_subs():
    subs = []
    for key, t0 in VO_START.items():
        d = VO[key]; kind = key[0]
        txt = d['text']
        subs.append(dict(t0=t0, t1=t0 + d['dur'] + 0.1, text=txt, orest=(kind == 'o'), kind=kind))
    return subs

_sub_cache = {}
def sub_overlay(sb):
    key = sb['text']
    if key in _sub_cache: return _sub_cache[key]
    f = ImageFont.truetype(CINZEL, 50)
    tmp = Image.new('L', (W, 300), 0); d = ImageDraw.Draw(tmp)
    lines = wrap(d, sb['text'], f, 880)
    mask = Image.new('L', (W, 300), 0); dm = ImageDraw.Draw(mask)
    outl = Image.new('L', (W, 300), 0); do = ImageDraw.Draw(outl)
    y = 150 - len(lines) * 36
    for ln in lines:
        w_ = dm.textlength(ln, font=f); x = (W - w_) / 2
        dm.text((x, y), ln, font=f, fill=255); do.text((x, y), ln, font=f, fill=255, stroke_width=4); y += 72
    a = np.asarray(mask, F) / 255; o = np.asarray(outl, F) / 255
    sh = np.clip(cv2.GaussianBlur(o, (0, 0), 6) * 2.4, 0, 1)
    col = np.array([205, 232, 250], F) if sb['kind'] == 'o' else np.array([232, 244, 250], F)
    _sub_cache[key] = (a, np.maximum(sh, o), col)
    return _sub_cache[key]

def apply_subs(f, T, subs):
    for sb in subs:
        if sb['t0'] - 0.04 <= T <= sb['t1'] + 0.12:
            a, sh, col = sub_overlay(sb)
            fade = float(np.clip(min((T - sb['t0'] + 0.04) / 0.14, (sb['t1'] + 0.12 - T) / 0.14), 0, 1))
            y0 = 1360
            reg = f[y0:y0 + 300]
            reg *= (1 - sh * 0.85 * fade)[..., None]
            reg += (a * fade)[..., None] * col
            break
    return f

# ------------------------------------------------------------------ game-style overlays
def panel_overlay(kicker, title, T, t0, t1, y=110):
    if not (t0 <= T <= t1): return None
    a = ss((T - t0) / 0.35) * ss((t1 - T) / 0.4)
    img = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle((160, 20, 920, 190), fill=(6, 6, 10, int(170 * a)), outline=(160, 125, 78, int(110 * a)), width=2)
    f1 = ImageFont.truetype(CINZEL, 28); f2 = ImageFont.truetype(CINZEL, 48)
    w1 = d.textlength(kicker, font=f1); w2 = d.textlength(title, font=f2)
    d.text(((W - w1) / 2, 40), kicker, font=f1, fill=(200, 160, 100, int(255 * a)))
    d.text(((W - w2) / 2, 92), title, font=f2, fill=(240, 228, 206, int(255 * a)))
    return np.asarray(img), y

def blend_rgba(f, rgba, y):
    a = rgba[..., 3:4].astype(F) / 255.0
    rgb = rgba[..., :3][..., ::-1].astype(F)
    reg = f[y:y + rgba.shape[0]]
    reg[:] = reg * (1 - a) + rgb * a

def nameplate(f, T, t0, t1, sx, sy, title, sub):
    if not (t0 <= T <= t1): return
    a = ss((T - t0) / 0.4) * ss((t1 - T) / 0.4)
    img = Image.new('RGBA', (700, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(CINZEL, 44); f2 = ImageFont.truetype(FONT_I, 28)
    w1 = d.textlength(title, font=f1); w2 = d.textlength(sub, font=f2)
    for dx, dy in ((-2, 0), (2, 0), (0, 2), (0, -2)):
        d.text(((700 - w1) / 2 + dx, 10 + dy), title, font=f1, fill=(0, 0, 0, int(200 * a)))
    d.text(((700 - w1) / 2, 10), title, font=f1, fill=(232, 199, 142, int(255 * a)))
    d.text(((700 - w2) / 2, 70), sub, font=f2, fill=(200, 190, 175, int(230 * a)))
    x0 = int(sx - 350); y0 = int(sy - 65)
    arr = np.asarray(img)
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + 700), min(H, y0 + 130)
    if xb <= xa or yb <= ya: return
    sub_ = arr[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub_[..., 3:4].astype(F) / 255
    reg = f[ya:yb, xa:xb]; reg[:] = reg * (1 - al) + sub_[..., :3][..., ::-1].astype(F) * al

# ------------------------------------------------------------------ portal
def draw_portal(f, scn, cam, X, T, k=1.0, x_flip=False):
    sx, sy, sc = scn.project(cam, X, 1.75, scn.Z0)
    ps = cam['ps']
    if sx < -600 or sx > W + 600: return
    pulse = 0.8 + 0.2 * np.sin(T * 3.1)
    glow(f, sx, sy, 1.9 * ps, (240, 60, 150), 0.55 * k * pulse)
    glow(f, sx, sy, 5.0 * ps, (200, 40, 110), 0.22 * k)
    for r_, col, th in ((1.0, (255, 70, 175), 0.05), (0.92, (255, 150, 220), 0.025)):
        ov = np.zeros((H, W, 3), F)
        cv2.ellipse(ov, (int(sx), int(sy)), (int(0.42 * ps * r_ * (1 + 0.04 * np.sin(T * 5))), int(1.75 * ps * r_)), 0, 0, 360, tuple(float(c) for c in col), max(2, int(th * ps)), cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 2.5)
        f += ov * k
    rng = np.random.default_rng(5)
    for i in range(36):
        ph = rng.random() * 6.28; sp = 0.4 + rng.random()
        ang = (T * sp + ph) % 6.28
        px = sx + np.cos(ang) * 0.42 * ps * 1.05; py = sy + np.sin(ang) * 1.75 * ps * 1.05
        cv2.circle(f, (int(px), int(py)), 3, (255, 200, 240), -1, cv2.LINE_AA)

# ------------------------------------------------------------------ hook
HOOK = [(0.0, 'eye', 0.50, 0.54, 1.30, 1.48), (1.2, 'serpent', 0.62, 0.50, 1.30, 1.45), (2.4, 'arena', 0.68, 0.50, 1.15, 1.35)]
def hook_frame(T):
    s = S()
    if T >= 4.7: return np.zeros((H, W, 3), F)
    rev = False; Tt = T
    if T >= 3.6:    # rewind glitch of the last shot
        rev = True; Tt = 3.6 - (T - 3.6) * 3.2
        if Tt < 2.4: return np.zeros((H, W, 3), F)
    cur = HOOK[0]
    for h_ in HOOK:
        if Tt >= h_[0]: cur = h_
    nxt_t = [h[0] for h in HOOK if h[0] > cur[0]]
    t0 = cur[0]; t1 = nxt_t[0] if nxt_t else 3.6
    im = s['img'][cur[1]]
    u = (Tt - t0) / (t1 - t0)
    zoom = lerp(cur[4], cur[5], u) * 1.30
    ih, iw = im.shape[:2]
    ch = ih / zoom; cw = ch * W / H
    cx = cur[2] * iw; cy = cur[3] * ih + (u - 0.5) * 18
    cx = np.clip(cx, cw / 2, iw - cw / 2); cy = np.clip(cy, ch / 2, ih - ch / 2)
    M = np.array([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, H / ch, -(cy - ch / 2) * H / ch]], np.float32)
    f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC).astype(F)
    f = cv2.GaussianBlur(f, (0, 0), 1.2) * 0.55 + f * 0.45
    f = np.clip((f / 255.0) ** 1.25 * 255 * 1.05, 0, 255)
    f[..., 0] *= 1.08; f[..., 2] *= 0.95
    # beat punches
    for bt in (0.0, 1.2, 2.4):
        d_ = T - bt
        if 0 <= d_ < 0.18:
            f += (255 - f) * (1 - d_ / 0.18) ** 2 * 0.65
    if rev:
        r = np.random.default_rng(int(T * 90))
        off = r.integers(-60, 60); band = r.integers(0, H - 200)
        f[band:band + 160] = np.roll(f[band:band + 160], off, axis=1)
        f[..., 2] = np.roll(f[..., 2], 14, axis=1); f[..., 0] = np.roll(f[..., 0], -14, axis=1)
    if T > 4.3: f *= (1 - ss((T - 4.3) / 0.4))
    return f

# ------------------------------------------------------------------ hall
HERO_V = 1.3
def hall_hero(T):
    """returns (pose, root_y, x, hide, extra)"""
    K = S()['K']
    if T < 10.4:
        tl = max(0.0, (T - 6.2)) * 1.5
        pose, y = knight.wake_pose(tl); pose = dict(pose); return pose, y, 3.2, ('sword_hand',)
    if T < 16.25:
        x = 3.2 + HERO_V * (T - 10.4); pose = knight.walk_pose(T - 10.4, speed=HERO_V / 1.2); return pose, knight.ground_offset(K, pose) + 0.93 * 0 + 0.93 - 0.93, x, ('sword_hand',)
    if T < 22.0:
        pose = knight.idle_pose(T); return pose, knight.ground_offset(K, pose), 10.8, ('sword_hand',)
    if T < 25.2:
        x = 10.8 + HERO_V * (T - 22.0); pose = knight.walk_pose(T - 22.0, speed=HERO_V / 1.2); return pose, knight.ground_offset(K, pose), x, ('sword_hand',)
    if T < 28.4:
        pose = knight.idle_pose(T)
        u = seg(T, 25.2, 26.0)
        pose['uarm_n'] = lerp(pose['uarm_n'], 72, u); pose['farm_n'] = lerp(pose['farm_n'], 22, u)
        return pose, knight.ground_offset(K, pose), 15.0, ('sword_hand',)
    x = min(43.3, 33.0 + HERO_V * (T - 28.4)); pose = knight.walk_pose(T - 28.4, speed=HERO_V / 1.2)
    return pose, knight.ground_offset(K, pose), x, ('sword_hand',)

def hall_cam(T):
    hx = hall_hero(T)[2]
    if T < 11.94:
        u = seg(T, 5.9, 11.94)
        return dict(x=lerp(3.6, hx + 1.3, u), y=lerp(0.5, 1.1, u), ps=lerp(430, 330, u))
    if T < 16.25:
        return dict(x=hx + 1.0, y=1.4, ps=240)
    if T < 21.5:
        return cam_keys(T, [(16.25, 12.2, 1.55, 270), (21.5, 12.7, 1.6, 330)])
    if T < 26.2:
        return cam_keys(T, [(21.5, 11.9, 1.8, 380), (25.3, 15.4, 1.75, 420), (26.2, 15.5, 1.75, 440)])
    if T < 30.6:
        u = seg(T, 28.4, 30.6)
        return dict(x=lerp(31.5, hx + 0.9, u), y=1.4, ps=240)
    return dict(x=min(hx + 0.9, 42.2), y=1.4 + 0.1 * seg(T, 33, 36), ps=lerp(240, 300, seg(T, 32.0, 36.3)))

def hall_frame(T):
    s = S(); scn = s['hall']; K = s['K']
    pose, ry, hx, hide = hall_hero(T)
    cam = hall_cam(T); cam.update(shake(T, 0.8)); cam['ps'] *= drift(T)
    # bracelets float (drawn as extras)
    def extra(f):
        Zr = 3.4
        for X, col, hi in ((11.6, (110, 215, 255), 0), (16.4, (255, 190, 120), 1)):
            Y = 1.5 + 0.06 * np.sin(T * 1.7 + X)
            sx, sy, sc = scn.project(cam, X, Y, Zr)
            if hi:
                u = seg(T, 24.9, 25.7)
                hxs, hys, _ = scn.project(cam, hx + 0.72, 1.42, scn.Z0)
                sx, sy = lerp(sx, hxs, u), lerp(sy, hys, u)
            r = 0.30 * sc * (1.0 - (0.35 * seg(T, 24.9, 25.7) if hi else 0))
            if -r < sx < W + r:
                glow(f, sx, sy, r * 1.6, col, 0.55); glow(f, sx, sy, r * 4.0, col, 0.14)
                ov = np.zeros((H, W, 3), F)
                cv2.ellipse(ov, (int(sx), int(sy)), (int(r), int(r * 0.34)), 0, 0, 360, tuple(float(c) for c in col), max(2, int(0.045 * sc)), cv2.LINE_AA)
                f += cv2.GaussianBlur(ov, (0, 0), 1.6) * 1.1
        if T > 28.0: draw_portal(f, scn, cam, 44.0, T, k=0.9 + 0.5 * seg(T, 33.0, 36.3))
        return f
    pose = dict(pose)
    act = [dict(rig=K, pose=pose, root=(0, ry - 0.93 + 0.93 - 0.0 - 0.93 + 0.0 + (0 if T >= 10.4 else 0.0)), x=hx, hide=hide)]
    # root_xy semantic: y offset added to joint (0.93). wake pose gives absolute root height.
    if T < 10.4: act[0]['root'] = (0, ry - 0.93)
    else: act[0]['root'] = (0, ry)
    f = scenes.compose(scn, cam, T, act, extra=extra, light_boost=1.0 + 0.5 * seg(T, 25.2, 26.0))
    if T >= 25.9: f = f + np.array([255, 150, 70], F) * 0.0
    return f

# ------------------------------------------------------------------ road
def road_hero(T):
    K = S()['K']
    if T < 39.2:
        x = lerp(-1.0, 1.6, (T - 36.3) / 2.9) if T > 36.3 else -1.0; pose = knight.walk_pose(T - 36.3, speed=0.75)
        if T < 36.3: pose = knight.idle_pose(T)
        return pose, knight.ground_offset(K, pose), x
    if T < 60.4:
        pose = knight.idle_pose(T)
        if 25 < T < 0: pass
        return pose, knight.ground_offset(K, pose), 1.6
    if T < 72.5:
        x = 1.6 + HERO_V * (T - 60.4); pose = knight.walk_pose(T - 60.4, speed=HERO_V / 1.2)
        return pose, knight.ground_offset(K, pose), x
    x = 1.6 + HERO_V * (72.5 - 60.4) + HERO_V * (T - 72.5); pose = knight.walk_pose(T - 60.4, speed=HERO_V / 1.2)
    return pose, knight.ground_offset(K, pose), x

def lamps_state(hx_fn):
    def fn(tag, t):
        if tag == 5.0 and t < 63.0: return 1.0
        # lamps ahead of the hero die as he approaches; the ones behind him already dead after 60
        if t < 59.6: return 1.0
        # lamp i dies at time hero is 7 m before it
        t_die = 60.4 + max(0.0, (tag - 7.0 - 1.6)) / HERO_V if tag > 1.0 else 60.0 + abs(tag) * 0.18
        if tag == 5.0: t_die = 61.6
        u = (t - t_die)
        if u < 0: return 1.0
        v = 1 - u / 0.9
        if v <= 0: return 0.0
        return float(np.clip(v * (0.7 + 0.3 * np.sin(u * 40)), 0, 1))
    return fn

def orest_state(T):
    talk = 0.0; point = 0.0; lift = 0.0; nod = 0.0
    if 42.6 <= T < 51.4: talk = 1.0; nod = 0.7
    if 52.2 <= T < 59.0: talk = 0.8
    lift = seg(T, 55.8, 56.8) * (1 - seg(T, 58.2, 59.2))
    point = seg(T, 53.4, 54.0) * (1 - seg(T, 55.0, 55.6))
    return npcs.orest_pose(T, talk=talk, point=point * 0.0, lift=lift, nod=nod)

def road_cam(T):
    hx = road_hero(T)[2]
    if T < 41.8: return cam_keys(T, [(36.3, 1.2, 1.3, 200), (41.8, 2.0, 1.35, 235)])
    if T < 45.4: return cam_keys(T, [(41.8, 2.6, 1.3, 330), (45.4, 2.65, 1.3, 350)])
    if T < 48.8: return cam_keys(T, [(45.4, 3.55, 1.52, 1350), (48.8, 3.58, 1.52, 1500)])
    if T < 50.5: return cam_keys(T, [(48.8, 1.68, 1.78, 1550), (50.5, 1.7, 1.78, 1700)])
    if T < 56.2: return cam_keys(T, [(50.5, 2.6, 1.3, 330), (56.2, 2.7, 1.3, 345)])
    if T < 58.4: return cam_keys(T, [(56.2, 3.45, 1.25, 850), (58.4, 3.45, 1.25, 920)])
    if T < 59.6: return cam_keys(T, [(58.4, 2.6, 1.3, 330), (59.6, 2.6, 1.3, 330)])
    if T < 67.0: return cam_keys(T, [(59.6, 2.6, 1.3, 330), (61.0, 3.4, 1.35, 230), (67.0, 1.6 + HERO_V * (67 - 60.4) + 1.2, 1.4, 150)])
    if T < 73.5:
        u = seg(T, 67.5, 73.5)
        return dict(x=1.6 + HERO_V * (T - 60.4) * (1 - u * 0.6) + 1.0, y=lerp(1.4, 11.5, u), ps=lerp(150, 130, u))
    return dict(x=1.6 + HERO_V * (73.5 - 60.4) * 0.7 + 4.5, y=11.5, ps=130)

def road_frame(T):
    s = S(); scn = s['road']; K = s['K']; O = s['O']
    pose, ry, hx = road_hero(T)
    cam = road_cam(T); cam.update(shake(T, 0.7 if T < 60 else 0.5)); cam['ps'] *= drift(T)
    act = [dict(rig=O, pose=orest_state(T), x=3.6, flip=True, root=(0, 0)),
           dict(rig=K, pose=pose, root=(0, ry), x=hx, hide=('sword_hand',))]
    lamps = lamps_state(None)
    eye_k = seg(T, 66.0, 69.0) if T < 77 else 1.0
    def extra(f):
        if T < 41.5:
            draw_portal(f, scn, cam, -1.9, T, k=1.0 - seg(T, 38.0, 41.0))
        nameplate(f, T, 41.9, 45.0, *scn.project(cam, 3.6, 1.95, scn.Z0)[:2], 'OREST', 'Roadside Lamplighter') if 41.9 <= T <= 45.0 else None
        if T >= 67.5 and T < 77:
            pass
        return f
    f = scenes.compose(scn, cam, T, act, lamps_on=lamps, eye_k=eye_k, extra=extra)
    # portal arrival light
    if 36.3 <= T < 37.6:
        f = f + (np.array([255, 150, 235], F) * (1 - seg(T, 36.3, 37.6)) ** 1.5 * 0.9)
    return f

# ------------------------------------------------------------------ cemetery
def grave_hero(T):
    K = S()['K']
    t0 = 77.6
    x_stop = 3.5
    x = min(x_stop, -1.5 + 1.0 * (T - t0))
    if x < x_stop - 0.01:
        pose = knight.walk_pose(T - t0, speed=1.0 / 1.2 * 1.0)
        return pose, knight.ground_offset(K, pose), x, ('sword_hand',)
    pose = knight.idle_pose(T)
    u = seg(T, 83.3, 84.0)
    pose['uarm_n'] = lerp(pose['uarm_n'], 72, u); pose['farm_n'] = lerp(pose['farm_n'], 22, u); pose['sword_hand'] = lerp(180, -140, u)
    hide = () if T > 83.35 else ('sword_hand',)
    return pose, knight.ground_offset(K, pose), x_stop, hide

def grave_cam(T):
    hx = grave_hero(T)[2]
    if T < 83.4: return dict(x=hx + 1.0, y=1.3, ps=205)
    if T < 84.8: return cam_keys(T, [(83.4, 4.7, 1.4, 215), (84.8, 4.9, 1.5, 240)])
    return cam_keys(T, [(84.8, 6.05, 1.85, 1000), (87.0, 6.0, 1.85, 1650)])

def grave_frame(T):
    s = S(); scn = s['grave']; K = s['K']; Wr = s['Wr']
    pose, ry, hx, hide = grave_hero(T)
    cam = grave_cam(T); cam.update(shake(T, 0.9 + 1.5 * seg(T, 84.8, 87.0))); cam['ps'] *= drift(T)
    rise = seg(T, 80.4, 83.0)
    menace = seg(T, 83.4, 85.0)
    act = [dict(rig=Wr, pose=npcs.wraith_pose(T, rise=rise, menace=menace), x=6.2, flip=True, root=(0, -0.5 * (1 - rise)), fade=float(np.clip(rise * 1.3, 0, 1)) * 0.95 + 0.05 * rise,
                ambient=np.array([0.42, 0.34, 0.40], F), rim=np.array([150, 70, 90], F)),
           dict(rig=K, pose=pose, root=(0, ry), x=hx, hide=hide)]
    def extra(f):
        # wraith eyes glow
        if rise > 0.05:
            sx, sy, sc = scn.project(cam, 6.2 - 0.17, 1.0 + 0.02 + 0.6 + 0.03 + 0.19, scn.Z0)
            glow(f, sx, sy, 0.10 * cam['ps'] * (1 + menace), (40, 40, 255), 0.55 * rise * (0.8 + 0.2 * np.sin(T * 9)))
            glow(f, sx, sy, 0.45 * cam['ps'], (30, 30, 200), 0.22 * rise)
        return f
    f = scenes.compose(scn, cam, T, act, eye_k=1.0, extra=extra)
    return f

# ------------------------------------------------------------------ master
def _core(T):
    s = S()
    if T < 5.9:
        f = hook_frame(T); tint = (1.0, 1.0, 1.02); vig = 0.5
    elif T < 36.3:
        f = hall_frame(T); tint = (1.0, 0.98, 1.04); vig = 0.55
    elif T < 77.6:
        f = road_frame(T); tint = (1.04, 0.99, 0.97); vig = 0.55
    elif T < 87.0:
        f = grave_frame(T); tint = (1.04, 0.98, 1.0); vig = 0.6
    else:
        f = np.zeros((H, W, 3), F); tint = (1, 1, 1); vig = 0
    f = grade(f, T, tint=tint, vig=vig, grain=2.8, contrast=1.10, seed=int(T * 7)); f = bloom(f)
    # transitions
    if 5.9 <= T < 6.5: f *= ss((T - 5.9) / 0.6)
    if 6.0 <= T <= 9.5:
        pass
    # whip blur into cemetery
    if 77.0 <= T < 78.2:
        u = 1 - abs((T - 77.6) / 0.6)
        if u > 0:
            k = int(5 + 120 * u) | 1
            f = cv2.blur(f, (k, 1))
    # flashes
    if 25.9 <= T < 28.4:
        u = seg(T, 25.9, 26.35) * (1 - seg(T, 26.35, 27.5))
        f = f * (1 - 0.8 * u) + np.array([255, 225, 190], F) * u * 0.8
    if 35.5 <= T < 36.4: f = f * (1 - seg(T, 35.5, 36.2)) + np.array([255, 180, 240], F) * seg(T, 35.5, 36.2)
    if 36.3 <= T < 37.8: pass
    if 87.0 <= T: f *= 0
    # location title
    if 6.1 <= T <= 9.4:
        a = ss((T - 6.1) / 0.6) * ss((9.4 - T) / 0.6)
        im = Image.new('L', (W, 120), 0); d = ImageDraw.Draw(im); ft = ImageFont.truetype(CINZEL, 54)
        txt = 'T H E   D U N G E O N S'
        d.text(((W - d.textlength(txt, font=ft)) / 2, 30), txt, font=ft, fill=255)
        m = np.asarray(im, F) / 255
        reg = f[1230:1350]; reg += m[..., None] * np.array([190, 210, 235], F) * 0.9 * a
    # quest toast
    q = panel_overlay('NEW QUEST', 'The Lamps Are Dying', T, 58.9, 62.6, y=140)
    if q is not None: blend_rgba(f, *q)
    # end card
    if T >= 87.2:
        pass
    f = apply_subs(f, T, s['subs'])
    return np.clip(f, 0, 255).astype(np.uint8)

XF_CUTS = [21.5, 41.8, 45.4, 48.8, 50.5, 56.2, 58.4, 83.4]
def frame_at(T):
    f = _core(T)
    for c in XF_CUTS:
        if c <= T < c + 0.2:
            prev = _core(c - 1 / 30).astype(F); a = ss((T - c) / 0.2)
            return np.clip(prev * (1 - a) + f.astype(F) * a, 0, 255).astype(np.uint8)
    return f

def end_card(T):
    f = np.zeros((H, W, 3), F)
    if T >= 88.0:
        a = ss((T - 88.0) / 0.7)
        im = Image.new('L', (W, 300), 0); d = ImageDraw.Draw(im)
        f1 = ImageFont.truetype(CINZEL, 66); f2 = ImageFont.truetype(CINZEL, 36)
        t1 = 'EMBERS OF THE SPIRE'; t2 = 'DARKFORGE  ·  EPISODE 1'
        d.text(((W - d.textlength(t1, font=f1)) / 2, 60), t1, font=f1, fill=255)
        f2 = ImageFont.truetype(CINZEL, 34)
        d.text(((W - d.textlength(t2, font=f2)) / 2, 160), t2, font=f2, fill=160)
        m = np.asarray(im, F) / 255
        f[880:1180] += m[..., None] * np.array([205, 220, 235], F) * a
    return f

_old = frame_at
def frame_final(T):
    if T >= 87.0:
        return np.clip(end_card(T), 0, 255).astype(np.uint8)
    return _old(T)
