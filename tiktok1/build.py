#!/usr/bin/env python3
"""Embers of the Spire – TikTok #1 (Hook A + Twist A, creepypasta)
9:16 1080x1920, 30fps, ~23s, seamless loop
"""
import os, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = "/home/user/DARKFORGE/tiktok1"
os.makedirs(OUT, exist_ok=True)

IMG = "/home/user/vladserhiienko49/embers-of-the-spire/docs/img"
CINZEL = "/home/user/DARKFORGE/world_awakens/assets/fonts/Cinzel-Bold.ttf"
SERIF  = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
XDISS  = 0.5   # transition overlap seconds

# ── helpers ──────────────────────────────────────────────────────
def ss(x):
    x = float(np.clip(x, 0, 1))
    return x*x*(3-2*x)

def lerp(a, b, t): return a + (b-a)*t

def ken_burns(im, cx, cy, zoom):
    ih, iw = im.shape[:2]
    tar_ar = W/H  # 0.5625
    if iw/ih >= tar_ar:
        base_ch, base_cw = float(ih), ih*tar_ar
    else:
        base_cw, base_ch = float(iw), iw/tar_ar
    cw = base_cw / zoom
    ch = base_ch / zoom
    x0 = float(np.clip(cx*iw - cw/2, 0, iw-cw))
    y0 = float(np.clip(cy*ih - ch/2, 0, ih-ch))
    crop = cv2.getRectSubPix(im, (int(round(cw)), int(round(ch))), (x0+cw/2, y0+ch/2))
    return cv2.resize(crop, (W, H), interpolation=cv2.INTER_LANCZOS4)

def grade(fr):
    x = fr.astype(np.float64) / 255.0
    x = np.clip(x, 0, 1) ** 1.18        # darken
    x[:,:,0] = np.clip(x[:,:,0]*1.06, 0, 1)   # B+
    x[:,:,1] = np.clip(x[:,:,1]*1.00, 0, 1)
    x[:,:,2] = np.clip(x[:,:,2]*0.90, 0, 1)   # R-
    gray = x.mean(axis=2, keepdims=True)
    x = x*0.75 + gray*0.25              # desaturate 25%
    return np.clip(x*255, 0, 255).astype(np.float32)

rng = np.random.default_rng(42)
_GRAIN = [rng.normal(0,1,(H,W)).astype(np.float32)*8 for _ in range(10)]
_yy,_xx = np.mgrid[0:H,0:W].astype(np.float32)
_vr2 = ((_xx-W/2)/(W/2))**2 + ((_yy-H/2)/(H/2))**2
VIG = (1 - 0.52*np.clip(_vr2-0.25, 0, 1)**0.75)[...,None].astype(np.float32)

def crt(fr, fidx):
    fr = fr + _GRAIN[fidx % 10][...,None]
    fr *= VIG
    r = np.roll(fr[:,:,2], 1, axis=1)
    b = np.roll(fr[:,:,0], -1, axis=1)
    fr[:,:,2] = r; fr[:,:,0] = b
    return np.clip(fr, 0, 255)

# ── text ─────────────────────────────────────────────────────────
def text_layer(lines, fpath, fsz, alpha, y_ctr):
    if not lines or alpha <= 0: return None
    img = Image.new("RGBA", (W, H), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    try: font = ImageFont.truetype(fpath, fsz)
    except: font = ImageFont.truetype(SERIF, fsz)
    lh = int(fsz*1.38)
    total_h = len(lines)*lh
    y0 = int(y_ctr - total_h//2)
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0,0), line, font=font)
        tw = bbox[2]-bbox[0]
        x = (W-tw)//2
        y = y0 + i*lh
        for dx,dy in [(-2,-2),(0,-2),(2,-2),(-2,0),(2,0),(-2,2),(0,2),(2,2),(0,3)]:
            draw.text((x+dx,y+dy), line, font=font, fill=(0,0,0,int(220*alpha)))
        draw.text((x,y), line, font=font, fill=(255,255,255,int(255*alpha)))
    arr = np.array(img)
    return arr[:,:,[2,1,0,3]]  # BGRA

def composite(fr, bgra):
    if bgra is None: return fr
    a = bgra[:,:,3:4]/255.0
    # darken text background
    band = cv2.GaussianBlur((bgra[:,:,3]>8).astype(np.float32), (0,0), 30)
    fr = fr * (1 - 0.42 * np.clip(band,0,1)[...,None])
    for c in range(3):
        fr[:,:,c] = fr[:,:,c]*(1-a[:,:,0]) + bgra[:,:,c]*a[:,:,0]
    return fr

# ── shot / title definitions ──────────────────────────────────────
# kb0/kb1: (cx, cy, zoom) start→end
SHOTS = [
    # 1: moonrise – moon + castle atmosphere, opener
    dict(img="moonrise", dur=4.0,
         kb0=(0.44, 0.38, 1.00), kb1=(0.46, 0.41, 1.07),
         text=["POV: ти знайшов гру","на старому ПК.","Папка: «НЕ ВИДАЛЯЙ»"],
         tt=(0.3, 0.9, 3.0, 3.8), ty=1480, fsz=60, font=SERIF),
    # 2: castle – imposing dark fortress, slow pan up
    dict(img="castle", dur=3.5,
         kb0=(0.50, 0.55, 1.00), kb1=(0.50, 0.40, 1.07),
         text=[], tt=None, ty=1500, fsz=65, font=SERIF),
    # 3: serpent – magical boss fight, zoom in
    dict(img="serpent", dur=3.5,
         kb0=(0.50, 0.44, 1.00), kb1=(0.50, 0.40, 1.10),
         text=["Ти натискаєш запустити."],
         tt=(0.3, 0.8, 2.5, 3.3), ty=1540, fsz=68, font=SERIF),
    # 4: eye – glowing eye mechanism, WTF moment
    dict(img="eye", dur=3.5,
         kb0=(0.50, 0.44, 1.00), kb1=(0.50, 0.40, 1.10),
         text=["І не можеш зупинитись."],
         tt=(0.3, 0.8, 2.5, 3.3), ty=1540, fsz=68, font=SERIF),
    # 5: ruins – same location as moonrise but night, loop-ready
    dict(img="ruins", dur=3.5,
         kb0=(0.46, 0.41, 1.07), kb1=(0.44, 0.38, 1.00),  # reverse of moonrise
         text=[], tt=None, ty=1500, fsz=65, font=SERIF,
         fade_out=True, fade_out_start=2.0),
]

TITLES = [
    dict(text=["Ця гра справжня."],       dur=1.5, fsz=78, font=SERIF),
    dict(text=["Її зробив","один розробник."],  dur=1.5, fsz=72, font=SERIF),
    dict(text=["І я досі","її не закінчив."],   dur=1.5, fsz=72, font=SERIF),
    dict(text=["EMBERS OF THE SPIRE","@darkforge_49"], dur=2.2, fsz=70, font=CINZEL),
    dict(text=[], dur=0.4, fsz=0, font=SERIF),  # final black → loop
]

# ── build timeline with overlap ───────────────────────────────────
t = 0.0
shot_wins = []
for i, s in enumerate(SHOTS):
    t0 = t; t1 = t0 + s["dur"]; shot_wins.append((t0, t1))
    t = t1 - (XDISS if i < len(SHOTS)-1 else 0)

title_wins = []
for ti in TITLES:
    title_wins.append((t, t+ti["dur"])); t += ti["dur"]

TOTAL_S = t
TOTAL_F = int(round(TOTAL_S * FPS))
print(f"Timeline: {TOTAL_S:.2f}s = {TOTAL_F} frames")
for i,(t0,t1) in enumerate(shot_wins):
    print(f"  shot {i} ({SHOTS[i]['img']}): {t0:.2f}–{t1:.2f}s")
for i,(t0,t1) in enumerate(title_wins):
    print(f"  title {i}: {t0:.2f}–{t1:.2f}s")

# ── preload images ────────────────────────────────────────────────
imgs = {}
for s in SHOTS:
    n = s["img"]
    if n not in imgs:
        p = os.path.join(IMG, n+".jpg")
        im = cv2.imread(p)
        if im is None: raise FileNotFoundError(p)
        imgs[n] = im.astype(np.float32)
        print(f"  loaded {n}: {im.shape}")

# ── per-shot frame ────────────────────────────────────────────────
INTRO_FADE = 0.3  # brief brightness fade-in for first shot (seamless loop)

def shot_frame(i, t_local):
    s = SHOTS[i]
    k = ss(t_local/s["dur"])
    cx = lerp(s["kb0"][0], s["kb1"][0], k)
    cy = lerp(s["kb0"][1], s["kb1"][1], k)
    zm = lerp(s["kb0"][2], s["kb1"][2], k)
    fr = ken_burns(imgs[s["img"]], cx, cy, zm)
    fr = grade(fr)
    # brief intro brightness ramp for first shot (smooth loop)
    if i == 0 and t_local < INTRO_FADE:
        bri = 0.35 + 0.65*ss(t_local/INTRO_FADE)
        fr *= bri
    # text
    if s.get("text") and s.get("tt"):
        fi, ts, te, fo = s["tt"]
        if fi <= t_local <= fo:
            if t_local < ts: a = ss((t_local-fi)/(ts-fi))
            elif t_local <= te: a = 1.0
            else: a = ss((fo-t_local)/(fo-te))
            a = float(np.clip(a, 0, 1))
            if a > 0:
                layer = text_layer(s["text"], s["font"], s["fsz"], a, s["ty"])
                fr = composite(fr, layer)
    # fade to black at end
    if s.get("fade_out"):
        fo_start = s.get("fade_out_start", s["dur"]-1.5)
        if t_local >= fo_start:
            black = ss((t_local-fo_start)/(s["dur"]-fo_start))
            fr = fr*(1-float(black))
    return fr

def title_frame(ti, t_local):
    fr = np.zeros((H,W,3), np.float32)
    dur = ti["dur"]
    fade = min(0.4, dur/4)
    if t_local < fade: a = ss(t_local/fade)
    elif t_local > dur-fade: a = ss((dur-t_local)/fade)
    else: a = 1.0
    a = float(np.clip(a, 0, 1))
    if ti.get("text") and a > 0:
        layer = text_layer(ti["text"], ti["font"], ti["fsz"], a, H//2)
        fr = composite(fr, layer)
    return fr

# ── main render ───────────────────────────────────────────────────
vid_path = f"{OUT}/video_silent.mp4"
ffcmd = [
    "ffmpeg","-y","-loglevel","error",
    "-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","slow","-crf","17",
    "-pix_fmt","yuv420p","-profile:v","high","-level","4.2",
    "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
    "-movflags","+faststart", vid_path
]
pipe = subprocess.Popen(ffcmd, stdin=subprocess.PIPE)
print(f"Rendering {TOTAL_F} frames…")

for f in range(TOTAL_F):
    t_now = f/FPS

    if t_now < shot_wins[-1][1]:   # shot phase
        fr_acc = np.zeros((H,W,3), np.float32)
        w_acc = 0.0
        for i,(t0,t1) in enumerate(shot_wins):
            if t_now < t0-0.001 or t_now > t1+0.001: continue
            tl = t_now - t0
            w = 1.0
            if i > 0 and tl < XDISS: w = ss(tl/XDISS)
            if i < len(SHOTS)-1 and (t1-t_now) < XDISS: w *= ss((t1-t_now)/XDISS)
            if w < 0.001: continue
            fr_acc += shot_frame(i, tl) * w
            w_acc += w
        fr = (fr_acc / w_acc if w_acc > 0 else fr_acc)
        fr = crt(fr, f)

    else:                           # title phase
        fr = None
        for i,(t0,t1) in enumerate(title_wins):
            if t0 <= t_now < t1:
                fr = crt(title_frame(TITLES[i], t_now-t0), f)
                break
        if fr is None: fr = np.zeros((H,W,3), np.float32)

    pipe.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    if f % 90 == 0:
        print(f"  {f}/{TOTAL_F}  t={t_now:.1f}s", flush=True)

pipe.stdin.close()
ret = pipe.wait()
print(f"Video render done (rc={ret}): {vid_path}")
