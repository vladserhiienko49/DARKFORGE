"""Living mage by the fire: composites rendered pose stills (A closed, B half, C open, D blink) into 1080x1920 video.
Lip-sync = mouth curve from the narration envelope; blinks; breathing, head nod/tilt that react to speech; procedural fire,
sparks and mist; memory windows with real game frames; subtitles.
usage: build_mage_video.py TIMELINE.json OUT_SILENT.mp4"""
import os, sys, json, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(HERE, "..", "stills")
IMG = os.environ.get("EMBERS_IMG", "/home/user/vladserhiienko49/embers-of-the-spire/docs/img")
W, H, FPS = 1080, 1920, 30
tl = json.load(open(sys.argv[1])); TOTAL = tl["total"]; NF = int(round(TOTAL * FPS))
mouth = np.array(tl["mouth"] + [0] * 400, np.float32)
MAGE_END = tl.get('mage_end', TOTAL)
rng = np.random.default_rng(8)

def load(n): return cv2.imread(os.path.join(ST, n)).astype(np.float32)
A, B, C, D = load("A_closed.png"), load("B_half.png"), load("C_open.png"), load("D_blink.png")
h0, w0 = A.shape[:2]                      # 1280x720 source
# eye region (source px) and neck pivot for head motion
EYE = (0.46 * w0, 0.294 * h0); NECK = (0.46 * w0, 0.40 * h0); MOUTH_C = (0.46 * w0, 0.37 * h0); ZOOM = 1.3; ZC = (0.46 * w0, 0.36 * h0)
yy, xx = np.mgrid[0:h0, 0:w0].astype(np.float32)
eye_mask = np.exp(-(((xx - EYE[0]) / (0.115 * w0)) ** 2 + ((yy - EYE[1]) / (0.026 * h0)) ** 2) * 1.5)[..., None].astype(np.float32)
jaw_w = np.exp(-(((xx - MOUTH_C[0]) / (0.14 * w0)) ** 2 + ((yy - MOUTH_C[1]) / (0.075 * h0)) ** 2)).astype(np.float32)

# blink schedule
blinks = []; t = 1.4
while t < TOTAL - 1: blinks.append(t); t += rng.uniform(2.6, 4.8)
def blink_at(t):
    v = 0.0
    for b in blinks:
        d = t - b
        if 0 <= d < 0.22: v = max(v, math.sin(math.pi * d / 0.22))
    return v

def smooth_noise(t, seed, f=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4)
    return sum(math.sin(t * f * k + ph[i - 1]) / k for i, k in enumerate((1, 1.7, 2.9, 4.3), 1)) / 2.2

def mage_frame(f):
    t = f / FPS; m = float(mouth[min(f, len(mouth) - 1)])
    if m < 0.5: img = A + (B - A) * (m * 2)
    else: img = B + (C - B) * ((m - 0.5) * 2)
    bl = blink_at(t)
    if bl > 0: img = img * (1 - eye_mask * bl) + D * eye_mask * bl
    # motion field: breathing + nod with speech + slow tilt + staff sway
    br = 0.0035 * math.sin(2 * math.pi * t / 4.2)
    nod = (2.2 * m - 1.0 + 1.2 * smooth_noise(t, 3, 0.9)) / 720 * w0 * 0.9           # px in source
    tilt = math.radians(0.9 * smooth_noise(t, 5, 0.6) + 0.5 * math.sin(2 * math.pi * t / 7.5))
    sway = 1.4 * smooth_noise(t, 7, 0.5)
    dy_ = (yy - NECK[1])
    wt = np.clip(1 - dy_ / (0.26 * h0), 0, 1) ** 1.4 * (dy_ < 0.26 * h0)            # head weight: 1 above neck, 0 at chest
    wt = np.where(dy_ > 0, np.clip(1 - dy_ / (0.14 * h0), 0, 1) ** 2, 1.0).astype(np.float32)
    ca, sa = math.cos(tilt), math.sin(tilt)
    rx = (xx - NECK[0]); ry = (yy - NECK[1])
    mx = NECK[0] + (ca * rx + sa * ry - rx) * wt + rx
    my = NECK[1] + (-sa * rx + ca * ry - ry) * wt + ry + nod * wt
    # breathing: scale about seat
    mx = (mx - w0 / 2) * (1 - br) + w0 / 2; my = (my - h0 * 0.95) * (1 - br) + h0 * 0.95
    my = my - jaw_w * m * 5.5 * (h0 / 1286)
    # staff sway (right edge)
    sw = np.clip((xx - 0.80 * w0) / (0.1 * w0), 0, 1) * sway * (1 - yy / h0 * 0.6)
    mx = mx + sw
    mx = ZC[0] + (mx - ZC[0]) / ZOOM; my = ZC[1] + (my - ZC[1]) / ZOOM
    out = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out

LOGS = cv2.imread(os.path.join(ST, 'fire_logs.png'), cv2.IMREAD_UNCHANGED)
LOGS_RGB = (LOGS[..., :3].astype(np.float32) / (257.0 if LOGS.dtype == np.uint16 else 1.0)); LOGS_A = LOGS[..., 3:4].astype(np.float32) / (65535.0 if LOGS.dtype == np.uint16 else 255.0)
LW = 600; LH = int(LW * LOGS.shape[0] / LOGS.shape[1])
LOGS_RGB = cv2.resize(LOGS_RGB, (LW, LH), interpolation=cv2.INTER_AREA); LOGS_A = cv2.resize(LOGS_A, (LW, LH), interpolation=cv2.INTER_AREA)[..., None]
# ---------------- procedural fire (low-res field) + sparks + mist
FW, FH = 270, 110
fy, fx = np.mgrid[0:FH, 0:FW].astype(np.float32)
def vnoise(shape, scale, seed):
    r = np.random.default_rng(seed); g = r.random((int(shape[0] / scale) + 3, int(shape[1] / scale) + 3)).astype(np.float32)
    return g
_noise_cache = {}
def fbm(t, seed):
    base = []
    for o, (sc_, sp) in enumerate(((22, 1.7), (11, 2.6), (5.5, 3.9))):
        key = (seed, o)
        if key not in _noise_cache: _noise_cache[key] = vnoise((FH * 4, FW), sc_, seed * 10 + o)
        g = _noise_cache[key]
        ox = (math.sin(t * 0.9 + o) * 2.0) ; oy = t * sp * (FH / 40) * 1.0
        M = np.float32([[1, 0, 0], [0, 1, 0]])
        yy_ = (fy + oy) / sc_; xx_ = (fx + ox) / sc_
        base.append(cv2.remap(g, xx_.astype(np.float32), (yy_ % (g.shape[0] - 3)).astype(np.float32), cv2.INTER_LINEAR) * (0.55 ** o))
    return sum(base) / (1 + 0.55 + 0.3)
def fire_layer(t):
    n = fbm(t, 1)
    base = fy / FH                                   # 0 at sprite top .. 1 at bottom
    prof = np.exp(-((fx - FW / 2) / (FW * (0.26 + 0.16 * base) * (0.35 + 0.65 * base ** 0.6 + 0.25))) ** 2)
    v = prof * (base ** 0.9) * 1.7 + (n - 0.5) * 1.15 * (0.4 + base) - 0.12
    v *= (0.92 + 0.10 * math.sin(t * 17) + 0.06 * math.sin(t * 7.3))
    inten = np.clip((v - 0.30) / 0.55, 0, 1.25)
    r = np.clip(inten * 2.0, 0, 1); g = np.clip(inten * 1.55 - 0.3, 0, 1) ** 1.25; b = np.clip(inten * 1.3 - 0.9, 0, 1) ** 1.7
    rgb = np.dstack([b, g, r])
    a = np.clip(inten * 1.6, 0, 1)
    return rgb.astype(np.float32), a.astype(np.float32)

N_SPARK = 46
sp_seed = np.random.default_rng(31)
SP = dict(period=sp_seed.uniform(2.2, 4.8, N_SPARK), off=sp_seed.uniform(0, 5, N_SPARK), x0=sp_seed.normal(0, 40, N_SPARK),
          vx=sp_seed.normal(18, 40, N_SPARK), vy=sp_seed.uniform(120, 300, N_SPARK), sz=sp_seed.uniform(1.2, 3.0, N_SPARK), ph=sp_seed.uniform(0, 6.28, N_SPARK))
def draw_sparks(img, t, base_xy):
    ov = np.zeros((H, W, 3), np.float32)
    for i in range(N_SPARK):
        tt = ((t + SP["off"][i]) % SP["period"][i]); k = tt / SP["period"][i]
        x = base_xy[0] + SP["x0"][i] + SP["vx"][i] * tt + 22 * math.sin(tt * 2.1 + SP["ph"][i])
        y = base_xy[1] - SP["vy"][i] * tt * 2.2 + 30 * tt * tt * 0.0
        if not (0 <= x < W and 0 <= y < H): continue
        life = math.sin(math.pi * k) ** 0.6 * (0.6 + 0.4 * math.sin(t * 23 + i * 5))
        col = (30, 150 + 60 * (1 - k), 255)
        rr = max(1, int(SP["sz"][i] * (1 - 0.5 * k)))
        cv2.circle(ov, (int(x), int(y)), rr + 2, tuple(c * 0.25 * life for c in col), -1)
        cv2.circle(ov, (int(x), int(y)), rr, tuple(c * life * 1.4 / 255 * 255 / 255 * 255 / 255 for c in col), -1)
    return ov
def smoke(t):
    ov = np.zeros((H, W, 3), np.float32)
    for i in range(7):
        per = 4.5; tt = (t + i * per / 7) % per; k = tt / per
        x = FIRE_X + 30 * math.sin(tt * 1.3 + i) + 90 * k * math.sin(i * 1.7 + 0.6)
        y = H - 250 - 520 * k
        r = int(24 + 75 * k); al = math.sin(math.pi * k) ** 1.2 * 0.10
        c = np.zeros((2 * r + 1, 2 * r + 1), np.float32); cv2.circle(c, (r, r), r, 1.0, -1); c = cv2.GaussianBlur(c, (0, 0), r * 0.55) * al
        x0, y0 = int(x - r), int(y - r)
        if 0 <= x0 and x0 + 2 * r + 1 < W and 0 <= y0 and y0 + 2 * r + 1 < H:
            ov[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1] += c[..., None] * np.array([105, 112, 125], np.float32) * 0.9
    return ov
mist_n = np.random.default_rng(2).random((60, 34)).astype(np.float32)
def mist(t):
    m = cv2.resize(mist_n, (W, H), interpolation=cv2.INTER_CUBIC)
    M = np.float32([[1, 0, (t * 9) % W], [0, 1, 0]])
    m = cv2.warpAffine(m, M, (W, H), borderMode=cv2.BORDER_WRAP)
    return np.clip(m - 0.35, 0, 1) * 0.5

# ---------------- subtitles
FONT = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"; font = ImageFont.truetype(FONT, 66)
subs = tl["subs"]; sub_cache = {}
def sub_layer(text):
    img = Image.new("L", (W, 300), 0); d = ImageDraw.Draw(img); ls = text.split("\n"); y = 150 - len(ls) * 45
    for ln in ls:
        w_ = d.textlength(ln, font=font); d.text(((W - w_) / 2, y), ln, font=font, fill=255); y += 90
    a = np.asarray(img, np.float32) / 255
    return a, np.clip(cv2.GaussianBlur(a, (0, 0), 7) * 1.7, 0, 1)
def apply_subs(fr, t):
    for i, s in enumerate(subs):
        if s["t0"] - 0.05 <= t <= s["t1"] + 0.12:
            if i not in sub_cache: sub_cache[i] = sub_layer(s["text"])
            a, sh = sub_cache[i]
            fd = float(np.clip(min((t - s["t0"] + 0.05) / 0.22, (s["t1"] + 0.12 - t) / 0.22), 0, 1))
            y0 = 1360; reg = fr[y0:y0 + 300]
            reg *= (1 - sh * 0.8 * fd)[..., None]; reg += (a * fd)[..., None] * np.array([205, 232, 245], np.float32)
            break
    return fr

# ---------------- memory windows
WX, WY, WW, WH = 704, 700, 336, 430
wcache = {}
def win_src(name):
    if name not in wcache:
        im = cv2.imread(os.path.join(IMG, name + ".jpg")).astype(np.float32); hh, ww = im.shape[:2]
        ch = int(hh * 0.78); cw = int(ch * WW / WH)
        x0 = (ww - cw) // 2; y0 = int(hh * 0.10); wcache[name] = im[y0:y0 + ch, x0:x0 + cw]
    return wcache[name]
rm = np.zeros((WH, WW), np.float32)
cv2.rectangle(rm, (10, 10), (WW - 11, WH - 11), 1.0, -1); rm = cv2.GaussianBlur(rm, (0, 0), 6)
wy_, wx_ = np.mgrid[0:WH, 0:WW].astype(np.float32)
wvig = (1 - 0.55 * np.clip(((wx_ - WW / 2) / (WW / 2)) ** 2 + ((wy_ - WH / 2) / (WH / 2)) ** 2 - 0.3, 0, 1))[..., None]
def draw_window(fr, t):
    for w in tl["wins"]:
        if w["t0"] - 0.1 <= t <= w["t1"] + 0.55:
            a_in = np.clip((t - w["t0"]) / 0.55, 0, 1); a_out = np.clip((w["t1"] + 0.55 - t) / 0.55, 0, 1)
            al = float(min(a_in, a_out)); al = al * al * (3 - 2 * al)
            if al <= 0.001: return fr
            src = win_src(w["img"]); k = (t - w["t0"]) / max(0.5, w["t1"] - w["t0"]); z = 1.0 + 0.10 * k
            hh, ww = src.shape[:2]; cw, ch = ww / z, hh / z; cx = ww / 2 + (k - 0.5) * ww * 0.05; cy = hh / 2
            Mx = np.float32([[WW / cw, 0, -(cx - cw / 2) * WW / cw], [0, WH / ch, -(cy - ch / 2) * WH / ch]])
            im = cv2.warpAffine(src, Mx, (WW, WH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            # memory tint: slightly desaturated, cool-warm, soft glow, reveal blur -> sharp
            g = im.mean(2, keepdims=True); im = g * 0.25 + im * 0.75
            im = im * np.array([1.05, 0.98, 0.92], np.float32) * wvig * 1.25
            bl = (1 - al) * 5 + 0.2
            if bl > 0.4: im = cv2.GaussianBlur(im, (0, 0), bl)
            sc = 0.94 + 0.06 * al; cxw, cyw = WX + WW / 2, WY + WH / 2
            Ms = np.float32([[sc, 0, cxw - sc * (WW / 2) - WX], [0, sc, cyw - sc * (WH / 2) - WY]])
            # place into full frame with soft mask and thin gold frame
            canvas = np.zeros((WH, WW, 3), np.float32); mask = rm.copy()
            canvas = cv2.warpAffine(im, np.float32([[sc, 0, WW / 2 * (1 - sc)], [0, sc, WH / 2 * (1 - sc)]]), (WW, WH), borderMode=cv2.BORDER_CONSTANT)
            mask = cv2.warpAffine(rm, np.float32([[sc, 0, WW / 2 * (1 - sc)], [0, sc, WH / 2 * (1 - sc)]]), (WW, WH))
            reg = fr[WY:WY + WH, WX:WX + WW]
            # glow behind
            glow = cv2.GaussianBlur(mask, (0, 0), 16)[..., None] * np.array([40, 95, 150], np.float32) * 0.55 * al
            reg += glow
            m3 = (mask * al)[..., None]
            reg[:] = reg * (1 - m3) + canvas * m3
            # frame line
            fl = np.zeros((WH, WW), np.float32); cv2.rectangle(fl, (12, 12), (WW - 13, WH - 13), 1.0, 2)
            fl = cv2.warpAffine(fl, np.float32([[sc, 0, WW / 2 * (1 - sc)], [0, sc, WH / 2 * (1 - sc)]]), (WW, WH))
            reg += cv2.GaussianBlur(fl, (0, 0), 1.2)[..., None] * np.array([90, 175, 225], np.float32) * al * 1.1
            return fr
    return fr

# ---------------- final title card (Embers of the Spire / DarkForge)
FD = os.path.join(HERE, "..", "..", "world_awakens", "assets", "fonts")
def spaced(draw, text, font, cx, y, tracking, fill):
    ws = [draw.textlength(c, font=font) for c in text]; tot = sum(ws) + tracking * (len(text) - 1); x = cx - tot / 2
    for c, w_ in zip(text, ws):
        draw.text((x, y), c, font=font, fill=fill); x += w_ + tracking
TC = {}
def title_layers():
    if TC: return TC
    L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L)
    f1 = ImageFont.truetype(os.path.join(FD, "Cinzel-Black.ttf"), 150); f2 = ImageFont.truetype(os.path.join(FD, "Cinzel-Bold.ttf"), 74)
    f3 = ImageFont.truetype(os.path.join(FD, "Cinzel-Regular.ttf"), 46)
    spaced(d, "EMBERS", f1, W / 2, 760, 20, 255); spaced(d, "OF THE SPIRE", f2, W / 2, 940, 16, 255)
    # divider with diamond
    d.line([(W / 2 - 250, 1060), (W / 2 - 24, 1060)], fill=200, width=2); d.line([(W / 2 + 24, 1060), (W / 2 + 250, 1060)], fill=200, width=2)
    d.polygon([(W / 2, 1044), (W / 2 + 14, 1060), (W / 2, 1076), (W / 2 - 14, 1060)], fill=255)
    L2 = Image.new("L", (W, H), 0); d2 = ImageDraw.Draw(L2); spaced(d2, "DARKFORGE", f3, W / 2, 1120, 26, 255)
    TC["a"] = np.asarray(L, np.float32) / 255; TC["b"] = np.asarray(L2, np.float32) / 255
    return TC
def title_frame(tt, f):
    T = title_layers(); fr = np.zeros((H, W, 3), np.float32)
    g = np.exp(-(((xx2 - W / 2) / 520) ** 2 + ((yy2 - 980) / 420) ** 2))[..., None]
    fr += g * np.array([16, 22, 40], np.float32) * 1.0
    fr += g * np.array([8, 24, 52], np.float32) * (0.6 + 0.4 * math.sin(tt * 1.7))
    fr += mist(tt + 5)[..., None] * np.array([40, 32, 28], np.float32) * 0.7
    fr += draw_sparks(fr, tt + 3.0, (W / 2, H - 200)) * 0.8
    k = float(np.clip((tt - 0.5) / 1.8, 0, 1)); k = k * k * (3 - 2 * k)
    k2 = float(np.clip((tt - 1.7) / 1.5, 0, 1)); k2 = k2 * k2 * (3 - 2 * k2)
    zoom = 1.035 - 0.035 * float(np.clip(tt / 5.0, 0, 1))
    M = np.float32([[zoom, 0, W / 2 * (1 - zoom)], [0, zoom, 980 * (1 - zoom)]])
    A_ = cv2.warpAffine(T["a"], M, (W, H)); B_ = cv2.warpAffine(T["b"], M, (W, H))
    vgrad = np.clip(1.0 - (yy2 - 760) / 340, 0, 1)[..., None]
    col = np.array([205, 232, 245], np.float32) * (1 - vgrad) + np.array([95, 170, 225], np.float32) * vgrad       # ivory -> ember gold (BGR)
    glow = cv2.GaussianBlur(A_, (0, 0), 22)[..., None] * np.array([35, 100, 190], np.float32) * 1.3 * k
    fr += glow + A_[..., None] * col * k * (0.92 + 0.08 * math.sin(tt * 6))
    fr += B_[..., None] * np.array([150, 185, 205], np.float32) * k2 + cv2.GaussianBlur(B_, (0, 0), 10)[..., None] * np.array([30, 70, 120], np.float32) * k2
    fr = fr * VIG
    fo = float(np.clip((TOTAL - t_abs(tt)) / 1.4, 0, 1)); fi = float(np.clip(tt / 0.6, 0, 1))
    return fr * fo * fi + cv2.resize(grn_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] * 2.0
def t_abs(tt): return MAGE_END + tt
# ---------------- main loop
yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx2 - W / 2) / (W / 2)) ** 2 + ((yy2 - H / 2) / (H / 2)) ** 2
VIG = (1 - 0.5 * np.clip(r2 - 0.2, 0, None) ** 1.05)[..., None]
FIRE_X, FIRE_Y = 0.48 * W, 1.0 * H                      # fire base (bottom centre)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
                       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
grn_rng = np.random.default_rng(3)
F0 = int(os.environ.get('FSTART', 0)); F1 = min(NF, F0 + int(os.environ.get('FCOUNT', NF)))
for f in range(F0, F1):
    t = f / FPS
    src = mage_frame(f)
    fr = cv2.resize(src, (W, H), interpolation=cv2.INTER_CUBIC)
    # fire light flicker on the figure (warm, stronger low and centre)
    fl = 1.0 + 0.10 * math.sin(t * 13.1) * math.sin(t * 5.3 + 1) + 0.06 * math.sin(t * 31)
    wgt = np.clip(1.1 - (yy2 / H) * 0.9, 0.15, 1.0)[..., None]
    fr = fr * (1 + (fl - 1) * wgt * 1.6) * np.array([0.97, 1.0, 1.04], np.float32)
    # fire: small flames between the logs, then the 3D log pile in front
    rgb, al = fire_layer(t)
    fw_, fh_ = 330, 250
    rgb = cv2.resize(rgb, (fw_, fh_), interpolation=cv2.INTER_CUBIC) * 255; al = cv2.GaussianBlur(cv2.resize(al, (fw_, fh_), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)[..., None]
    rgb = cv2.GaussianBlur(rgb, (0, 0), 1.6)
    cx_ = int(FIRE_X); fb_ = H - 86
    reg = fr[fb_ - fh_:fb_, cx_ - fw_ // 2: cx_ + fw_ // 2]
    reg[:] = reg * (1 - al * 0.9) + rgb * al * 1.2
    # warm glow on the ground / robe
    gl = np.exp(-(((xx2 - FIRE_X) / 330) ** 2 + ((yy2 - (H - 150)) / 260) ** 2))[..., None] * np.array([20, 70, 150], np.float32) * (0.8 + 0.2 * math.sin(t * 19))
    fr += gl * 0.7
    ly0 = H - LH - 6; lx0 = cx_ - LW // 2
    reg2 = fr[ly0:ly0 + LH, lx0:lx0 + LW]
    reg2[:] = reg2 * (1 - LOGS_A) + LOGS_RGB * LOGS_A * 1.15
    # sparks
    fr = fr + draw_sparks(fr, t, (FIRE_X, H - 200)) + smoke(t)
    # mist
    fr += mist(t)[..., None] * np.array([55, 40, 30], np.float32) * 0.5 * (0.4 + 0.6 * (yy2 / H))[..., None]
    # memory window
    fr = draw_window(fr, t)
    # bloom
    br = np.clip(fr - 190, 0, None); fr += cv2.GaussianBlur(br, (0, 0), 14) * 0.6
    # grade
    x = np.clip(fr * 0.98 / 255.0, 0, 1) ** 0.95
    x = np.clip((x - 0.5) * 1.08 + 0.5, 0, 1) * VIG
    fr = x * 255 + (cv2.resize(grn_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]) * 2.8
    fr = apply_subs(fr, t)
    fo = float(np.clip((MAGE_END - t) / 1.1, 0, 1)); fi = 0.5 + 0.5 * float(np.clip(t / 0.5, 0, 1))
    fr *= fo * fi
    if t >= MAGE_END: fr = title_frame(t - MAGE_END, f)
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print("video ok", NF)
