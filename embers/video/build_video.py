"""Embers of the Spire — story reel (9:16, 1080x1920, 30 fps).
Real in-game screenshots (docs/img of the game repo) with slow Ken Burns moves, soft dissolves, subtitles.
usage: build_video.py TIMELINE.json OUT_SILENT.mp4"""
import os, sys, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

IMG = os.environ.get("EMBERS_IMG", "/home/user/vladserhiienko49/embers-of-the-spire/docs/img")
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
XF = 0.7   # dissolve length, s

tl = json.load(open(sys.argv[1]))
total = tl["total"]
shots = tl["shots"]          # [{img, t0, t1, cx0, cx1, z0, z1}]
subs = tl["subs"]            # [{text, t0, t1}]
NF = int(round(total * FPS))

_cache = {}
def load(name):
    if name not in _cache:
        im = cv2.imread(os.path.join(IMG, name + ".jpg"))
        _cache[name] = im
    return _cache[name]

def kb(shot, t):
    im = load(shot["img"]); h0, w0 = im.shape[:2]
    k = np.clip((t - shot["t0"]) / max(1e-3, shot["t1"] - shot["t0"] + XF), 0, 1)
    k = k * k * (3 - 2 * k)
    z = (shot["z0"] + (shot["z1"] - shot["z0"]) * k) * 1.22   # crop away top/bottom HUD
    ch = h0 / z; cw = ch * 9 / 16
    cx = (shot["cx0"] + (shot["cx1"] - shot["cx0"]) * k) * w0
    cx = np.clip(cx, cw / 2, w0 - cw / 2)
    cy = h0 * (shot.get("cy", 0.5) - 0.03)
    cy = np.clip(cy, ch / 2, h0 - ch / 2)
    x0, y0 = cx - cw / 2, cy - ch / 2
    M = np.array([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]], np.float32)
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
VIG = (1 - 0.42 * np.clip(r2 - 0.25, 0, None) ** 1.1)[..., None]
font = ImageFont.truetype(FONT, 66)

def sub_layer(text):
    img = Image.new("L", (W, 420), 0); d = ImageDraw.Draw(img)
    lines = text.split("\n")
    y = 420 // 2 - len(lines) * 45
    for ln in lines:
        w = d.textlength(ln, font=font)
        d.text(((W - w) / 2, y), ln, font=font, fill=255)
        y += 90
    a = np.asarray(img, np.float32) / 255
    sh = cv2.GaussianBlur(a, (0, 0), 6) * 1.6
    return a, np.clip(sh, 0, 1)

sub_cache = {}
def apply_subs(frame, t):
    for i, s in enumerate(subs):
        if s["t0"] - 0.05 <= t <= s["t1"] + 0.15:
            if i not in sub_cache: sub_cache[i] = sub_layer(s["text"])
            a, sh = sub_cache[i]
            fade = min(1, (t - s["t0"] + 0.05) / 0.25, (s["t1"] + 0.15 - t) / 0.25)
            fade = float(np.clip(fade, 0, 1))
            y0 = 1330
            reg = frame[y0:y0 + 420]
            reg *= (1 - sh * 0.75 * fade)[..., None]
            reg += (a * fade)[..., None] * np.array([205, 232, 245], np.float32)   # BGR warm ivory
            break
    return frame

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                       "-profile:v", "high", "-level", "4.2", "-color_primaries", "bt709", "-color_trc", "bt709",
                       "-colorspace", "bt709", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
rng = np.random.default_rng(3)
for f in range(NF):
    t = f / FPS
    cur = [i for i, s in enumerate(shots) if s["t0"] <= t < s["t1"] + XF]
    if not cur: cur = [len(shots) - 1]
    base = kb(shots[cur[0]], t)
    if len(cur) > 1:
        nxt = shots[cur[1]]
        a = np.clip((t - nxt["t0"]) / XF, 0, 1); a = a * a * (3 - 2 * a)
        base = base * (1 - a) + kb(nxt, t) * a
    # grade: lift contrast, slightly cool shadows, warm highlights
    x = base / 255.0
    x = np.clip(x, 0, 1) ** 0.88
    x = np.clip((x - 0.5) * 1.1 + 0.5, 0, 1)
    x[..., 2] *= 1.04; x[..., 0] *= 1.03
    fr = x * 255 * VIG
    g = cv2.resize(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))
    fr += g[..., None] * 3.2
    fr = apply_subs(fr, t)
    fo = np.clip((total - t) / 1.6, 0, 1)
    fi = np.clip(t / 0.35, 0, 1) * 0.35 + 0.65     # tiny soft start
    fr *= fo * fi
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
print("video ok", NF)
