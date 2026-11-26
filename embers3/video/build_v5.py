"""Embers of the Spire — story reel v5 compositor (9:16, 1080x1920, 30 fps).
Living mage (wide + medium rendered pose sets: lip-sync, blink, gaze shifts, head motion), small 3D campfire with procedural flames,
sparks, smoke; real game cutaways, memory windows, real code card, real website scroll, subtitles, final title card.
usage: build_v5.py TIMELINE.json OUT.mp4   (env FSTART / FCOUNT render a frame range)"""
import os, sys, json, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", "stills")
IMG = os.environ.get("EMBERS_IMG", "/home/user/vladserhiienko49/embers-of-the-spire/docs/img")
FD = os.path.join(HERE, "..", "..", "world_awakens", "assets", "fonts")
W, H, FPS = 1080, 1920, 30
tl = json.load(open(sys.argv[1])); TOTAL = tl["total"]; NF = int(round(TOTAL * FPS)); MAGE_END = tl["mage_end"]
mouth = np.array(tl["mouth"] + [0] * 600, np.float32); segs = tl["segs"]; gaze_ev = tl["gaze"]; subs = tl["subs"]
rng = np.random.default_rng(8)

def ld(n): return cv2.imread(os.path.join(ST, n + ".png")).astype(np.float32)
SETS = {}
for key, par in (("W", dict(EYE=(0.46, 0.294), NECK=(0.46, 0.40), MOUTH=(0.46, 0.37), ZOOM=1.3, ZC=(0.46, 0.36))),
                 ("M", dict(EYE=(0.447, 0.378), NECK=(0.447, 0.54), MOUTH=(0.447, 0.455), ZOOM=1.0, ZC=(0.447, 0.42)))):
    im = {k: ld(f"{key}_{k}") for k in "ABCDLRT"}; h0, w0 = im["A"].shape[:2]
    yy, xx = np.mgrid[0:h0, 0:w0].astype(np.float32)
    par.update(im=im, h0=h0, w0=w0, yy=yy, xx=xx,
               eye=np.exp(-(((xx - par["EYE"][0] * w0) / (0.115 * w0)) ** 2 + ((yy - par["EYE"][1] * h0) / (0.03 * h0)) ** 2) * 1.5)[..., None].astype(np.float32),
               jaw=np.exp(-(((xx - par["MOUTH"][0] * w0) / (0.15 * w0)) ** 2 + ((yy - par["MOUTH"][1] * h0) / (0.075 * h0)) ** 2)).astype(np.float32))
    SETS[key] = par

blinks = []; t_ = 1.4
while t_ < TOTAL - 1: blinks.append(t_); t_ += rng.uniform(2.4, 4.6)
def blink_at(t):
    v = 0.0
    for b in blinks:
        d = t - b
        if 0 <= d < 0.2: v = max(v, math.sin(math.pi * d / 0.2))
    return v
def gaze_w(t):
    out = {"L": 0.0, "R": 0.0, "T": 0.0}
    for g in gaze_ev:
        a = np.clip(min((t - g["t0"]) / 0.22, (g["t1"] - t) / 0.22), 0, 1)
        out[g["w"]] = max(out[g["w"]], float(a * a * (3 - 2 * a)))
    return out
def snoise(t, seed, f=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4)
    return sum(math.sin(t * f * k + ph[i - 1]) / k for i, k in enumerate((1, 1.7, 2.9, 4.3), 1)) / 2.2

def mage_frame(key, f):
    P = SETS[key]; im = P["im"]; h0, w0, xx, yy = P["h0"], P["w0"], P["xx"], P["yy"]; t = f / FPS; m = float(mouth[min(f, len(mouth) - 1)])
    img = im["A"] + (im["B"] - im["A"]) * (m * 2) if m < 0.5 else im["B"] + (im["C"] - im["B"]) * ((m - 0.5) * 2)
    g = gaze_w(t); gs = g["L"] + g["R"] + g["T"]
    if gs > 0:
        # eyes: direct-gaze eye pixels (from A) replaced by the gaze pose; mouth keeps lip-sync
        alt = (im["L"] * g["L"] + im["R"] * g["R"] + im["T"] * g["T"]) / gs
        a = P["eye"] * min(1.0, gs); img = img * (1 - a) + alt * a
    bl = blink_at(t)
    if bl > 0: img = img * (1 - P["eye"] * bl) + im["D"] * P["eye"] * bl
    NECK = (P["NECK"][0] * w0, P["NECK"][1] * h0); ZC = (P["ZC"][0] * w0, P["ZC"][1] * h0); Z = P["ZOOM"]
    br = 0.0035 * math.sin(2 * math.pi * t / 4.2)
    nod = (2.2 * m - 1.0 + 1.2 * snoise(t, 3, 0.9)) / 720 * w0 * 0.9
    tilt = math.radians(0.9 * snoise(t, 5, 0.6) + 0.5 * math.sin(2 * math.pi * t / 7.5))
    sway = 1.4 * snoise(t, 7, 0.5)
    dy_ = yy - NECK[1]
    wt = np.where(dy_ > 0, np.clip(1 - dy_ / (0.14 * h0), 0, 1) ** 2, 1.0).astype(np.float32)
    ca, sa = math.cos(tilt), math.sin(tilt); rx = xx - NECK[0]; ry = yy - NECK[1]
    mx = NECK[0] + (ca * rx + sa * ry - rx) * wt + rx; my = NECK[1] + (-sa * rx + ca * ry - ry) * wt + ry + nod * wt
    mx = (mx - w0 / 2) * (1 - br) + w0 / 2; my = (my - h0 * 0.95) * (1 - br) + h0 * 0.95
    my = my - P["jaw"] * m * 5.5 * (h0 / 1286)
    mx = mx + np.clip((xx - 0.80 * w0) / (0.1 * w0), 0, 1) * sway * (1 - yy / h0 * 0.6)
    mx = ZC[0] + (mx - ZC[0]) / Z; my = ZC[1] + (my - ZC[1]) / Z
    out = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fr = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    return fr

# ---------------- fire
LOGS = cv2.imread(os.path.join(ST, "fire_logs.png"), cv2.IMREAD_UNCHANGED)
LOGS_RGB = LOGS[..., :3].astype(np.float32) / (257.0 if LOGS.dtype == np.uint16 else 1.0); LOGS_A = LOGS[..., 3:4].astype(np.float32) / (65535.0 if LOGS.dtype == np.uint16 else 255.0)
LW = 600; LH = int(LW * LOGS.shape[0] / LOGS.shape[1])
LOGS_RGB = cv2.resize(LOGS_RGB, (LW, LH), interpolation=cv2.INTER_AREA); LOGS_A = cv2.resize(LOGS_A, (LW, LH), interpolation=cv2.INTER_AREA)[..., None]
FW, FH = 270, 110; fy, fx = np.mgrid[0:FH, 0:FW].astype(np.float32)
_nc = {}
def fbm(t, seed):
    base = []
    for o, (sc_, sp) in enumerate(((22, 1.7), (11, 2.6), (5.5, 3.9))):
        key = (seed, o)
        if key not in _nc: _nc[key] = np.random.default_rng(seed * 10 + o).random((int(FH * 4 / sc_) + 3, int(FW / sc_) + 3)).astype(np.float32)
        g = _nc[key]; ox = math.sin(t * 0.9 + o) * 2.0; oy = t * sp * (FH / 40)
        base.append(cv2.remap(g, ((fx + ox) / sc_).astype(np.float32), (((fy + oy) / sc_) % (g.shape[0] - 3)).astype(np.float32), cv2.INTER_LINEAR) * (0.55 ** o))
    return sum(base) / 1.85
def fire_layer(t):
    n = fbm(t, 1); base = fy / FH
    prof = np.exp(-((fx - FW / 2) / (FW * (0.26 + 0.16 * base) * (0.35 + 0.65 * base ** 0.6 + 0.25))) ** 2)
    v = prof * (base ** 0.9) * 1.7 + (n - 0.5) * 1.15 * (0.4 + base) - 0.12
    v *= (0.92 + 0.10 * math.sin(t * 17) + 0.06 * math.sin(t * 7.3)); inten = np.clip((v - 0.30) / 0.55, 0, 1.25)
    r = np.clip(inten * 2.0, 0, 1); g = np.clip(inten * 1.55 - 0.3, 0, 1) ** 1.25; b = np.clip(inten * 1.3 - 0.9, 0, 1) ** 1.7
    return np.dstack([b, g, r]).astype(np.float32), np.clip(inten * 1.6, 0, 1).astype(np.float32)
N_SPARK = 46; _sp = np.random.default_rng(31)
SP = dict(period=_sp.uniform(2.2, 4.8, N_SPARK), off=_sp.uniform(0, 5, N_SPARK), x0=_sp.normal(0, 40, N_SPARK), vx=_sp.normal(18, 40, N_SPARK),
          vy=_sp.uniform(120, 300, N_SPARK), sz=_sp.uniform(1.2, 3.0, N_SPARK), ph=_sp.uniform(0, 6.28, N_SPARK))
def sparks(t, base_xy, spread=1.0):
    ov = np.zeros((H, W, 3), np.float32)
    for i in range(N_SPARK):
        tt = (t + SP["off"][i]) % SP["period"][i]; k = tt / SP["period"][i]
        x = base_xy[0] + SP["x0"][i] * spread + SP["vx"][i] * tt + 22 * math.sin(tt * 2.1 + SP["ph"][i]); y = base_xy[1] - SP["vy"][i] * tt * 2.2
        if not (0 <= x < W and 0 <= y < H): continue
        life = math.sin(math.pi * k) ** 0.6 * (0.6 + 0.4 * math.sin(t * 23 + i * 5)); col = (30, 150 + 60 * (1 - k), 255); rr = max(1, int(SP["sz"][i] * (1 - 0.5 * k)))
        cv2.circle(ov, (int(x), int(y)), rr + 2, tuple(c * 0.25 * life for c in col), -1); cv2.circle(ov, (int(x), int(y)), rr, tuple(c * life * 1.4 for c in col), -1)
    return ov
def smoke(t):
    ov = np.zeros((H, W, 3), np.float32)
    for i in range(7):
        per = 4.5; tt = (t + i * per / 7) % per; k = tt / per
        x = FIRE_X + 30 * math.sin(tt * 1.3 + i) + 90 * k * math.sin(i * 1.7 + 0.6); y = H - 250 - 520 * k
        r = int(24 + 75 * k); al = math.sin(math.pi * k) ** 1.2 * 0.10
        c = np.zeros((2 * r + 1, 2 * r + 1), np.float32); cv2.circle(c, (r, r), r, 1.0, -1); c = cv2.GaussianBlur(c, (0, 0), r * 0.55) * al
        x0, y0 = int(x - r), int(y - r)
        if 0 <= x0 and x0 + 2 * r + 1 < W and 0 <= y0 and y0 + 2 * r + 1 < H: ov[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1] += c[..., None] * np.array([105, 112, 125], np.float32) * 0.9
    return ov
_mn = np.random.default_rng(2).random((60, 34)).astype(np.float32)
def mist(t):
    m = cv2.resize(_mn, (W, H), interpolation=cv2.INTER_CUBIC); m = cv2.warpAffine(m, np.float32([[1, 0, (t * 9) % W], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_WRAP)
    return np.clip(m - 0.35, 0, 1) * 0.5
yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
FIRE_X = 0.48 * W
def draw_fire(fr, t):
    rgb, al = fire_layer(t); fw_, fh_ = 330, 250
    rgb = cv2.GaussianBlur(cv2.resize(rgb, (fw_, fh_), interpolation=cv2.INTER_CUBIC) * 255, (0, 0), 1.6)
    al = cv2.GaussianBlur(cv2.resize(al, (fw_, fh_), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)[..., None]
    cx_ = int(FIRE_X); fb_ = H - 86; reg = fr[fb_ - fh_:fb_, cx_ - fw_ // 2: cx_ + fw_ // 2]; reg[:] = reg * (1 - al * 0.9) + rgb * al * 1.2
    fr += np.exp(-(((xx2 - FIRE_X) / 330) ** 2 + ((yy2 - (H - 150)) / 260) ** 2))[..., None] * np.array([20, 70, 150], np.float32) * (0.8 + 0.2 * math.sin(t * 19)) * 0.7
    ly0 = H - LH - 6; lx0 = cx_ - LW // 2; reg2 = fr[ly0:ly0 + LH, lx0:lx0 + LW]; reg2[:] = reg2 * (1 - LOGS_A) + LOGS_RGB * LOGS_A * 1.15
    return fr + sparks(t, (FIRE_X, H - 200)) + smoke(t)

# ---------------- game / site cutaways
_gc = {}
def game_frame(name, t, t0, t1):
    if name not in _gc: _gc[name] = cv2.imread(os.path.join(IMG, name + ".jpg")).astype(np.float32)
    im = _gc[name]; h0, w0 = im.shape[:2]
    if name in ('atlas', 'journal', 'map', 'inventory', 'cards'):
        k = np.clip((t - t0) / max(0.5, t1 - t0), 0, 1); z = 1.0 + 0.06 * k
        bgc = cv2.GaussianBlur(cv2.resize(im[:, int(w0 * 0.3):int(w0 * 0.7)], (W, H)), (0, 0), 25) * 0.35
        fw = int((W - 50) * z); fh = int(fw * h0 / w0); small = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_CUBIC)
        fr = bgc.copy(); y0_ = (H - fh) // 2 - 60; x0_ = (W - fw) // 2
        ys0, xs0 = max(0, y0_), max(0, x0_); ys1, xs1 = min(H, y0_ + fh), min(W, x0_ + fw)
        fr[ys0:ys1, xs0:xs1] = small[ys0 - y0_: ys1 - y0_, xs0 - x0_: xs1 - x0_] * 1.05
        cv2.rectangle(fr, (max(0, x0_) , max(0, y0_)), (min(W - 1, x0_ + fw), min(H - 1, y0_ + fh)), (90, 175, 225), 2)
        return fr + sparks(t * 0.6, (W * 0.5, H - 100), 4.0) * 0.5
    k = np.clip((t - t0) / max(0.5, t1 - t0), 0, 1); k = k * k * (3 - 2 * k)
    ch = h0 * 0.80 / (1 + 0.10 * k); cw = ch * 9 / 16; cx = w0 * (0.5 + (k - 0.5) * 0.06); cy = h0 * 0.46
    x0, y0 = cx - cw / 2, cy - ch / 2
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    fr = fr * np.array([1.05, 1.0, 0.95], np.float32) * 1.12
    return fr + sparks(t * 0.6, (W * 0.5, H - 100), 4.0) * 0.5
SITE = None
def site_frame(t, t0, t1, y0, y1):
    global SITE
    if SITE is None: SITE = cv2.imread(os.path.join(ST, "site_full.png")).astype(np.float32)
    k = np.clip((t - t0) / max(0.5, t1 - t0), 0, 1); k = k * k * (3 - 2 * k)
    sh, sw = SITE.shape[:2]; sc = W / sw; rows = int(H / sc); yy_ = int(y0 + (y1 - y0) * k)
    crop = SITE[yy_: yy_ + rows]
    if crop.shape[0] < rows: crop = np.pad(crop, ((0, rows - crop.shape[0]), (0, 0), (0, 0)))
    fr = cv2.resize(crop, (W, H), interpolation=cv2.INTER_AREA)
    # phone-like dark bezel
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (14, 14), (W - 15, H - 15), 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    return fr * m * 0.98 + sparks(t * 0.7, (W * 0.3, H - 100), 5.0) * 0.4

# ---------------- subtitles
FONT = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"; font = ImageFont.truetype(FONT, 66); sub_cache = {}
def sub_layer(text):
    img = Image.new("L", (W, 300), 0); d = ImageDraw.Draw(img); ls = text.split("\n"); y = 150 - len(ls) * 45
    for ln in ls: w_ = d.textlength(ln, font=font); d.text(((W - w_) / 2, y), ln, font=font, fill=255); y += 90
    a = np.asarray(img, np.float32) / 255; return a, np.clip(cv2.GaussianBlur(a, (0, 0), 7) * 1.8, 0, 1)
def apply_subs(fr, t):
    for i, s in enumerate(subs):
        if s["t0"] - 0.05 <= t <= s["t1"] + 0.12:
            if i not in sub_cache: sub_cache[i] = sub_layer(s["text"])
            a, sh = sub_cache[i]; fd = float(np.clip(min((t - s["t0"] + 0.05) / 0.22, (s["t1"] + 0.12 - t) / 0.22), 0, 1))
            y0 = 1360; reg = fr[y0:y0 + 300]; reg *= (1 - sh * 0.85 * fd)[..., None]; reg += (a * fd)[..., None] * np.array([205, 232, 245], np.float32); break
    return fr

# ---------------- windows (memory frames + real code card)
WX, WY, WW, WH = 704, 700, 336, 430; _wc = {}
def win_src(name):
    if name not in _wc:
        if name == "code":
            im = cv2.imread(os.path.join(ST, "code_card.png")).astype(np.float32); _wc[name] = im
        else:
            im = cv2.imread(os.path.join(IMG, name + ".jpg")).astype(np.float32); hh, ww = im.shape[:2]; ch = int(hh * 0.78); cw = int(ch * WW / WH)
            _wc[name] = im[int(hh * 0.10): int(hh * 0.10) + ch, (ww - cw) // 2: (ww - cw) // 2 + cw]
    return _wc[name]
rm = np.zeros((WH, WW), np.float32); cv2.rectangle(rm, (10, 10), (WW - 11, WH - 11), 1.0, -1); rm = cv2.GaussianBlur(rm, (0, 0), 6)
wy_, wx_ = np.mgrid[0:WH, 0:WW].astype(np.float32)
wvig = (1 - 0.5 * np.clip(((wx_ - WW / 2) / (WW / 2)) ** 2 + ((wy_ - WH / 2) / (WH / 2)) ** 2 - 0.3, 0, 1))[..., None]
def draw_window(fr, t, wins):
    for (name, a0, a1) in wins:
        if a0 - 0.1 <= t <= a1 + 0.55:
            al = float(min(np.clip((t - a0) / 0.55, 0, 1), np.clip((a1 + 0.55 - t) / 0.55, 0, 1))); al = al * al * (3 - 2 * al)
            if al <= 0.001: return fr
            src = win_src(name); k = (t - a0) / max(0.5, a1 - a0); z = 1.0 + (0.04 if name == "code" else 0.10) * k
            hh, ww = src.shape[:2]; cw, ch = ww / z, hh / z
            Mx = np.float32([[WW / cw, 0, -(ww / 2 + (k - 0.5) * ww * 0.04 - cw / 2) * WW / cw], [0, WH / ch, -(hh / 2 - ch / 2) * WH / ch]])
            im = cv2.warpAffine(src, Mx, (WW, WH), flags=cv2.INTER_AREA if name == "code" else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if name != "code":
                g = im.mean(2, keepdims=True); im = (g * 0.25 + im * 0.75) * np.array([1.05, 0.98, 0.92], np.float32) * wvig * 1.25
            bl = (1 - al) * 5 + 0.2
            if bl > 0.4: im = cv2.GaussianBlur(im, (0, 0), bl)
            sc = 0.94 + 0.06 * al; Ms = np.float32([[sc, 0, WW / 2 * (1 - sc)], [0, sc, WH / 2 * (1 - sc)]])
            canvas = cv2.warpAffine(im, Ms, (WW, WH)); mask = cv2.warpAffine(rm, Ms, (WW, WH)); reg = fr[WY:WY + WH, WX:WX + WW]
            reg += cv2.GaussianBlur(mask, (0, 0), 16)[..., None] * np.array([40, 95, 150], np.float32) * 0.55 * al
            m3 = (mask * al)[..., None]; reg[:] = reg * (1 - m3) + canvas * m3
            fl = np.zeros((WH, WW), np.float32); cv2.rectangle(fl, (12, 12), (WW - 13, WH - 13), 1.0, 2); fl = cv2.warpAffine(fl, Ms, (WW, WH))
            reg += cv2.GaussianBlur(fl, (0, 0), 1.2)[..., None] * np.array([90, 175, 225], np.float32) * al * 1.1
            return fr
    return fr

# ---------------- title card
TC = {}
def spaced(draw, text, font_, cx, y, tracking, fill):
    ws = [draw.textlength(c, font=font_) for c in text]; tot = sum(ws) + tracking * (len(text) - 1); x = cx - tot / 2
    for c, w_ in zip(text, ws): draw.text((x, y), c, font=font_, fill=fill); x += w_ + tracking
def title_layers():
    if TC: return TC
    L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L)
    f1 = ImageFont.truetype(os.path.join(FD, "Cinzel-Black.ttf"), 150); f2 = ImageFont.truetype(os.path.join(FD, "Cinzel-Bold.ttf"), 74); f3 = ImageFont.truetype(os.path.join(FD, "Cinzel-Regular.ttf"), 44)
    spaced(d, "EMBERS", f1, W / 2, 760, 20, 255); spaced(d, "OF THE SPIRE", f2, W / 2, 940, 16, 255)
    d.line([(W / 2 - 250, 1060), (W / 2 - 24, 1060)], fill=200, width=2); d.line([(W / 2 + 24, 1060), (W / 2 + 250, 1060)], fill=200, width=2)
    d.polygon([(W / 2, 1044), (W / 2 + 14, 1060), (W / 2, 1076), (W / 2 - 14, 1060)], fill=255)
    L2 = Image.new("L", (W, H), 0); d2 = ImageDraw.Draw(L2); spaced(d2, "CREATED BY", f3, W / 2, 1120, 20, 255)
    f4 = ImageFont.truetype(os.path.join(FD, "Cinzel-Bold.ttf"), 62); spaced(d2, "DARKFORGE", f4, W / 2, 1190, 26, 255)
    TC["a"] = np.asarray(L, np.float32) / 255; TC["b"] = np.asarray(L2, np.float32) / 255; return TC
VIG = (1 - 0.5 * np.clip(((xx2 - W / 2) / (W / 2)) ** 2 + ((yy2 - H / 2) / (H / 2)) ** 2 - 0.2, 0, None) ** 1.05)[..., None]
grn = np.random.default_rng(3)
def title_frame(tt):
    T = title_layers(); fr = np.zeros((H, W, 3), np.float32)
    # the campfire dies down: small fading glow + last embers at the bottom
    dying = float(np.clip(1 - tt / 3.2, 0, 1))
    fr += np.exp(-(((xx2 - W / 2) / 540) ** 2 + ((yy2 - 1000) / 430) ** 2))[..., None] * np.array([16, 22, 40], np.float32)
    fr += np.exp(-(((xx2 - W / 2) / 360) ** 2 + ((yy2 - (H - 60)) / 200) ** 2))[..., None] * np.array([15, 60, 130], np.float32) * dying * (0.85 + 0.15 * math.sin(tt * 17))
    fr += mist(tt + 5)[..., None] * np.array([40, 32, 28], np.float32) * 0.7 + sparks(tt + 3.0, (W / 2, H - 60), 3.0) * (0.25 + 0.75 * dying)
    k = float(np.clip((tt - 0.6) / 2.0, 0, 1)); k = k * k * (3 - 2 * k); k2 = float(np.clip((tt - 1.9) / 1.6, 0, 1)); k2 = k2 * k2 * (3 - 2 * k2)
    zoom = 1.035 - 0.035 * float(np.clip(tt / 5.0, 0, 1)); M = np.float32([[zoom, 0, W / 2 * (1 - zoom)], [0, zoom, 980 * (1 - zoom)]])
    A_ = cv2.warpAffine(T["a"], M, (W, H)); B_ = cv2.warpAffine(T["b"], M, (W, H))
    vg = np.clip(1.0 - (yy2 - 760) / 340, 0, 1)[..., None]; col = np.array([205, 232, 245], np.float32) * (1 - vg) + np.array([95, 170, 225], np.float32) * vg
    fr += cv2.GaussianBlur(A_, (0, 0), 22)[..., None] * np.array([35, 100, 190], np.float32) * 1.3 * k + A_[..., None] * col * k * (0.92 + 0.08 * math.sin(tt * 6))
    fr += B_[..., None] * np.array([150, 185, 205], np.float32) * k2 + cv2.GaussianBlur(B_, (0, 0), 10)[..., None] * np.array([30, 70, 120], np.float32) * k2
    fr = fr * VIG; fo = float(np.clip((TOTAL - (MAGE_END + tt)) / 1.5, 0, 1)); fi = float(np.clip(tt / 0.7, 0, 1))
    return fr * fo * fi + cv2.resize(grn.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] * 2.0

# ---------------- segments
def seg_frame(sg, f, t):
    if sg["k"] == "mage":
        fr = mage_frame(sg["cam"], f)
        fl = 1.0 + 0.10 * math.sin(t * 13.1) * math.sin(t * 5.3 + 1) + 0.06 * math.sin(t * 31)
        wgt = np.clip(1.1 - (yy2 / H) * 0.9, 0.15, 1.0)[..., None]
        fr = fr * (1 + (fl - 1) * wgt * 1.6) * np.array([0.97, 1.0, 1.04], np.float32)
        fr = draw_fire(fr, t); fr = draw_window(fr, t, [tuple(w) for w in sg.get("wins", [])])
    elif sg["k"] == "game": fr = game_frame(sg["img"], t, sg["t0"], sg["t1"])
    else: fr = site_frame(t, sg["t0"], sg["t1"], sg["y0"], sg["y1"])
    fr = fr + mist(t)[..., None] * np.array([55, 40, 30], np.float32) * 0.5 * (0.4 + 0.6 * (yy2 / H))[..., None]
    br = np.clip(fr - 190, 0, None); fr = fr + cv2.GaussianBlur(br, (0, 0), 14) * 0.6
    x = np.clip(fr * 0.98 / 255.0, 0, 1) ** 0.95; x = np.clip((x - 0.5) * 1.08 + 0.5, 0, 1) * VIG
    return x * 255
XF = 0.5
def active(t):
    cur = [s for s in segs if s["t0"] <= t < s["t1"] + XF]
    return cur if cur else [segs[-1]]
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", sys.argv[2]], stdin=subprocess.PIPE)
F0 = int(os.environ.get("FSTART", 0)); F1 = min(NF, F0 + int(os.environ.get("FCOUNT", NF)))
for f in range(F0, F1):
    t = f / FPS
    if t >= MAGE_END: fr = title_frame(t - MAGE_END)
    else:
        cur = active(t); fr = seg_frame(cur[0], f, t)
        if len(cur) > 1:
            a = np.clip((t - cur[1]["t0"]) / XF, 0, 1); a = a * a * (3 - 2 * a); fr = fr * (1 - a) + seg_frame(cur[1], f, t) * a
        fr = fr + cv2.resize(grn.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] * 2.8
        fr = apply_subs(fr, t)
        fr *= float(np.clip((MAGE_END - t) / 1.1, 0, 1)) * (0.5 + 0.5 * float(np.clip(t / 0.5, 0, 1)))
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print("video ok", F0, F1)
