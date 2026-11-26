"""DarkForge — Embers of the Spire final reel compositor (9:16, 1080x1920, 30 fps).
Approved night wizard clip (static camera, untouched motion) + real game frames + real website shots + bilingual subtitles + title card.
usage: build_final.py TIMELINE.json OUT.mp4   (env FSTART / FCOUNT for a frame range)"""
import os, sys, json, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FIN = os.path.join(HERE, "..")
IMG = "/home/user/vladserhiienko49/embers-of-the-spire/docs/img"; FD = os.path.join(FIN, "..", "world_awakens", "assets", "fonts")
SITE_FULL = os.path.join(FIN, "..", "embers3", "stills", "site_full.png")
W, H, FPS = 1080, 1920, 30
tl = json.load(open(sys.argv[1])); TOTAL = tl["total"]; NF = int(round(TOTAL * FPS)); MAGE_END = tl["mage_end"]; segs = tl["segs"]; subs = tl["subs"]
WIZ = np.load(os.path.join(FIN, "wiz.npy"), mmap_mode="r"); NW = WIZ.shape[0]; WFPS = 24.0
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.5 * np.clip(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2 - 0.2, 0, None) ** 1.05)[..., None]
grn = np.random.default_rng(3)
def grain(a): return cv2.resize(grn.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] * a

# ---------------- sparks / mist
N = 46; _s = np.random.default_rng(31)
SP = dict(period=_s.uniform(2.2, 4.8, N), off=_s.uniform(0, 5, N), x0=_s.normal(0, 40, N), vx=_s.normal(18, 40, N), vy=_s.uniform(120, 300, N), sz=_s.uniform(1.2, 3.0, N), ph=_s.uniform(0, 6.28, N))
def sparks(t, base, spread=1.0):
    ov = np.zeros((H, W, 3), np.float32)
    for i in range(N):
        tt = (t + SP["off"][i]) % SP["period"][i]; k = tt / SP["period"][i]
        x = base[0] + SP["x0"][i] * spread + SP["vx"][i] * tt + 22 * math.sin(tt * 2.1 + SP["ph"][i]); y = base[1] - SP["vy"][i] * tt * 2.2
        if not (0 <= x < W and 0 <= y < H): continue
        life = math.sin(math.pi * k) ** 0.6 * (0.6 + 0.4 * math.sin(t * 23 + i * 5)); col = (30, 150 + 60 * (1 - k), 255); rr = max(1, int(SP["sz"][i] * (1 - 0.5 * k)))
        cv2.circle(ov, (int(x), int(y)), rr + 2, tuple(c * 0.25 * life for c in col), -1); cv2.circle(ov, (int(x), int(y)), rr, tuple(c * life * 1.4 for c in col), -1)
    return ov
_mn = np.random.default_rng(2).random((60, 34)).astype(np.float32)
def mist(t):
    m = cv2.resize(_mn, (W, H), interpolation=cv2.INTER_CUBIC); m = cv2.warpAffine(m, np.float32([[1, 0, (t * 9) % W], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_WRAP)
    return np.clip(m - 0.35, 0, 1) * 0.5

# ---------------- sources
def wiz_frame(t_clip):
    f = min(t_clip * WFPS, NW - 1.001); i0 = int(f); a = f - i0; i1 = min(i0 + 1, NW - 1)
    im = WIZ[i0].astype(np.float32) * (1 - a) + WIZ[i1].astype(np.float32) * a
    sc = H / im.shape[0]; im = cv2.resize(im, (int(round(im.shape[1] * sc)), H), interpolation=cv2.INTER_LANCZOS4)
    x0 = (im.shape[1] - W) // 2; im = im[:, x0:x0 + W]
    sh = cv2.GaussianBlur(im, (0, 0), 1.3); return np.clip(im + (im - sh) * 0.35, 0, 255)
_gc = {}
def game_frame(name, t, t0, t1):
    if name not in _gc: _gc[name] = cv2.imread(os.path.join(IMG, name + ".jpg")).astype(np.float32)
    im = _gc[name]; h0, w0 = im.shape[:2]; k = np.clip((t - t0) / max(0.5, t1 - t0), 0, 1); k = k * k * (3 - 2 * k)
    if name in ("map", "journal", "atlas", "inventory", "cards"):
        z = 1.0 + 0.06 * k; bg = cv2.GaussianBlur(cv2.resize(im[:, int(w0 * 0.3):int(w0 * 0.7)], (W, H)), (0, 0), 25) * 0.32
        fw = int((W - 50) * z); fh = int(fw * h0 / w0); small = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_CUBIC)
        fr = bg.copy(); y0 = (H - fh) // 2 - 80; x0 = (W - fw) // 2; ys0, xs0, ys1, xs1 = max(0, y0), max(0, x0), min(H, y0 + fh), min(W, x0 + fw)
        fr[ys0:ys1, xs0:xs1] = small[ys0 - y0: ys1 - y0, xs0 - x0: xs1 - x0] * 1.05; cv2.rectangle(fr, (max(0, x0), max(0, y0)), (min(W - 1, x0 + fw), min(H - 1, y0 + fh)), (90, 175, 225), 2)
        return fr + sparks(t * 0.6, (W * 0.5, H - 100), 4.0) * 0.5
    ch = h0 * 0.80 / (1 + 0.10 * k); cw = ch * 9 / 16; cx = w0 * (0.5 + (k - 0.5) * 0.06); cy = h0 * 0.46; x0, y0 = cx - cw / 2, cy - ch / 2
    fr = cv2.warpAffine(im, np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return fr * np.array([1.05, 1.0, 0.95], np.float32) * 1.12 + sparks(t * 0.6, (W * 0.5, H - 100), 4.0) * 0.5
_still = {}
def still_frame(name, t, t0, t1):
    if name not in _still: _still[name] = cv2.imread(os.path.join(FIN, name + ".png")).astype(np.float32)
    im = _still[name]; k = np.clip((t - t0) / max(0.5, t1 - t0), 0, 1); k = k * k * (3 - 2 * k)
    z = 1.0 + 0.05 * k; sc = W / im.shape[1] * z; sm = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    fr = np.zeros((H, W, 3), np.float32); y0 = (H - sm.shape[0]) // 2; x0 = (W - sm.shape[1]) // 2
    ys0, xs0 = max(0, y0), max(0, x0); ys1, xs1 = min(H, y0 + sm.shape[0]), min(W, x0 + sm.shape[1]); fr[ys0:ys1, xs0:xs1] = sm[ys0 - y0: ys1 - y0, xs0 - x0: xs1 - x0]
    return fr + sparks(t * 0.7, (W * 0.3, H - 100), 5.0) * 0.4
SITE = None
def site_frame(t, t0, t1, y0, y1):
    global SITE
    if SITE is None: SITE = cv2.imread(SITE_FULL).astype(np.float32)
    k = np.clip((t - t0) / max(0.5, t1 - t0), 0, 1); k = k * k * (3 - 2 * k); sh, sw = SITE.shape[:2]; sc = W / sw; rows = int(H / sc); yy_ = int(y0 + (y1 - y0) * k)
    crop = SITE[yy_: yy_ + rows]; crop = np.pad(crop, ((0, rows - crop.shape[0]), (0, 0), (0, 0))) if crop.shape[0] < rows else crop
    fr = cv2.resize(crop, (W, H), interpolation=cv2.INTER_AREA); m = np.zeros((H, W), np.float32); cv2.rectangle(m, (14, 14), (W - 15, H - 15), 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    return fr * m + sparks(t * 0.7, (W * 0.3, H - 100), 5.0) * 0.4

# ---------------- bilingual subtitles (EN prominent, UA smaller) on a soft dark band at the bottom
F_EN = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf", 50); F_UA = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerif.ttf", 40)
BAND_Y = 1655; BAND_H = H - BAND_Y; sub_cache = {}
band = np.clip((np.arange(BAND_H) / BAND_H) ** 0.8, 0, 1)[:, None] * 0.72
def sub_layer(en, ua):
    img = Image.new("RGB", (W, BAND_H), (0, 0, 0)); d = ImageDraw.Draw(img)
    we = d.textlength(en, font=F_EN); wu = d.textlength(ua, font=F_UA)
    if we > W - 70: en = en  # long chunks are kept short by the chunker
    d.text(((W - we) / 2, 70), en, font=F_EN, fill=(240, 246, 250)); d.text(((W - wu) / 2, 140), ua, font=F_UA, fill=(150, 200, 232))
    a = np.asarray(img, np.float32); mask = (a.sum(2) > 30).astype(np.float32); sh = np.clip(cv2.GaussianBlur(mask, (0, 0), 5) * 1.8, 0, 1)
    return a[..., ::-1].copy(), sh
def apply_subs(fr, t):
    reg = fr[BAND_Y:]; reg *= (1 - band * 0.0)[..., None]
    for i, s in enumerate(subs):
        if s["t0"] - 0.05 <= t <= s["t1"] + 0.12:
            if i not in sub_cache: sub_cache[i] = sub_layer(s["en"], s["ua"])
            a, sh = sub_cache[i]; fd = float(np.clip(min((t - s["t0"] + 0.05) / 0.2, (s["t1"] + 0.12 - t) / 0.2), 0, 1))
            reg *= (1 - band * 0.65 * fd)[..., None]; reg *= (1 - sh * 0.5 * fd)[..., None]; m = (a.sum(2, keepdims=True) > 30).astype(np.float32); reg[:] = reg * (1 - m * fd) + a * m * fd
            break
    return fr

# ---------------- title card
TC = {}
def spaced(draw, text, font_, cx, y, tr, fill):
    ws = [draw.textlength(c, font=font_) for c in text]; tot = sum(ws) + tr * (len(text) - 1); x = cx - tot / 2
    for c, w_ in zip(text, ws): draw.text((x, y), c, font=font_, fill=fill); x += w_ + tr
def title_layers():
    if TC: return TC
    L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L)
    f1 = ImageFont.truetype(os.path.join(FD, "Cinzel-Black.ttf"), 150); f2 = ImageFont.truetype(os.path.join(FD, "Cinzel-Bold.ttf"), 74); f3 = ImageFont.truetype(os.path.join(FD, "Cinzel-Regular.ttf"), 44); f4 = ImageFont.truetype(os.path.join(FD, "Cinzel-Bold.ttf"), 62)
    spaced(d, "EMBERS", f1, W / 2, 760, 20, 255); spaced(d, "OF THE SPIRE", f2, W / 2, 940, 16, 255)
    d.line([(W / 2 - 250, 1060), (W / 2 - 24, 1060)], fill=200, width=2); d.line([(W / 2 + 24, 1060), (W / 2 + 250, 1060)], fill=200, width=2); d.polygon([(W / 2, 1044), (W / 2 + 14, 1060), (W / 2, 1076), (W / 2 - 14, 1060)], fill=255)
    L2 = Image.new("L", (W, H), 0); d2 = ImageDraw.Draw(L2); spaced(d2, "CREATED BY", f3, W / 2, 1120, 20, 255); spaced(d2, "DARKFORGE", f4, W / 2, 1190, 26, 255)
    TC["a"] = np.asarray(L, np.float32) / 255; TC["b"] = np.asarray(L2, np.float32) / 255; return TC
def title_frame(tt):
    T = title_layers(); fr = np.zeros((H, W, 3), np.float32); dying = float(np.clip(1 - tt / 3.0, 0, 1))
    fr += np.exp(-(((xx - W / 2) / 540) ** 2 + ((yy - 1000) / 430) ** 2))[..., None] * np.array([16, 22, 40], np.float32)
    fr += np.exp(-(((xx - W / 2) / 360) ** 2 + ((yy - (H - 60)) / 200) ** 2))[..., None] * np.array([15, 60, 130], np.float32) * dying * (0.85 + 0.15 * math.sin(tt * 17))
    fr += mist(tt + 5)[..., None] * np.array([40, 32, 28], np.float32) * 0.7 + sparks(tt + 3.0, (W / 2, H - 60), 3.0) * (0.25 + 0.75 * dying)
    k = float(np.clip((tt - 0.6) / 1.9, 0, 1)); k = k * k * (3 - 2 * k); k2 = float(np.clip((tt - 1.8) / 1.5, 0, 1)); k2 = k2 * k2 * (3 - 2 * k2)
    zoom = 1.035 - 0.035 * float(np.clip(tt / 5.0, 0, 1)); M = np.float32([[zoom, 0, W / 2 * (1 - zoom)], [0, zoom, 980 * (1 - zoom)]])
    A_ = cv2.warpAffine(T["a"], M, (W, H)); B_ = cv2.warpAffine(T["b"], M, (W, H))
    vg = np.clip(1.0 - (yy - 760) / 340, 0, 1)[..., None]; col = np.array([205, 232, 245], np.float32) * (1 - vg) + np.array([95, 170, 225], np.float32) * vg
    fr += cv2.GaussianBlur(A_, (0, 0), 22)[..., None] * np.array([35, 100, 190], np.float32) * 1.3 * k + A_[..., None] * col * k * (0.92 + 0.08 * math.sin(tt * 6))
    fr += B_[..., None] * np.array([150, 185, 205], np.float32) * k2 + cv2.GaussianBlur(B_, (0, 0), 10)[..., None] * np.array([30, 70, 120], np.float32) * k2
    fr = fr * VIG; fo = float(np.clip((TOTAL - (MAGE_END + tt)) / 1.5, 0, 1)); fi = float(np.clip(tt / 0.7, 0, 1))
    return fr * fo * fi + grain(2.0)

# ---------------- segments
def seg_frame(sg, t):
    if sg["k"] == "mage": fr = wiz_frame(sg["o"] + (t - sg["t0"]) * sg.get("sp", 1.0))
    elif sg["k"] == "game": fr = game_frame(sg["img"], t, sg["t0"], sg["t1"])
    elif sg["k"] == "still": fr = still_frame(sg["img"], t, sg["t0"], sg["t1"])
    else: fr = site_frame(t, sg["t0"], sg["t1"], sg["y0"], sg["y1"])
    if sg["k"] == "mage": fr = fr + sparks(t, (W * 0.48, H - 330), 0.6) * 0.0
    else: fr = fr + mist(t)[..., None] * np.array([55, 40, 30], np.float32) * 0.35
    x = np.clip(fr / 255.0, 0, 1) ** 0.97; x = np.clip((x - 0.5) * 1.05 + 0.5, 0, 1) * VIG
    return x * 255
XF = 0.5
def active(t):
    cur = [s for s in segs if s["t0"] <= t < s["t1"] + XF]; return cur if cur else [segs[-1]]
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                       "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", sys.argv[2]], stdin=subprocess.PIPE)
F0 = int(os.environ.get("FSTART", 0)); F1 = min(NF, F0 + int(os.environ.get("FCOUNT", NF)))
for f in range(F0, F1):
    t = f / FPS
    if t >= MAGE_END: fr = title_frame(t - MAGE_END)
    else:
        cur = active(t); fr = seg_frame(cur[0], t)
        if len(cur) > 1:
            a = np.clip((t - cur[1]["t0"]) / XF, 0, 1); a = a * a * (3 - 2 * a); fr = fr * (1 - a) + seg_frame(cur[1], t) * a
        fr = fr + grain(2.2); fr = apply_subs(fr, t)
        fr *= float(np.clip((MAGE_END - t) / 1.1, 0, 1)) * (0.4 + 0.6 * float(np.clip(t / 0.6, 0, 1)))
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print("video ok", F0, F1)
