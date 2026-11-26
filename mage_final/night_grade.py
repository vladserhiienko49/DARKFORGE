"""Night relight (post only): background crushed to near-black, subject kept readable, warm campfire light pool that follows the
fire's real flicker. Source video is untouched in motion/duration/camera. usage: night_grade.py IN.mp4 OUT.mp4"""
import sys, subprocess, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]; W, H, FPS = 768, 1344, 24
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx / W; Y = yy / H
def ell(cx, cy, rx, ry, p=2.0): return np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) ** (p / 2) * 1.0)
SUBJ = np.clip(ell(0.50, 0.55, 0.40, 0.40, 3.0), 0, 1)                    # figure + fire (soft, wide feather)
FACE = ell(0.50, 0.30, 0.16, 0.11, 2.2)
HANDS = np.clip(ell(0.20, 0.57, 0.10, 0.07) + ell(0.80, 0.50, 0.12, 0.09) + ell(0.50, 0.62, 0.20, 0.10), 0, 1)
FIRE_ROI = (slice(int(H * 0.62), int(H * 0.88)), slice(int(W * 0.30), int(W * 0.66)))
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
rng = np.random.default_rng(1); fl_s = None; n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
    lin = img ** 2.2; R, G, B = lin[..., 0], lin[..., 1], lin[..., 2]
    lum = 0.2126 * R + 0.7152 * G + 0.0722 * B
    # real flicker of the fire drives the light
    fl = float(np.mean(lum[FIRE_ROI]));  fl_s = fl if fl_s is None else 0.7 * fl_s + 0.3 * fl
    fk = np.clip(fl_s / 0.075, 0.6, 1.5)
    green = np.clip((G - np.maximum(R, B) * 0.92) / 0.05, 0, 1)             # forest foliage / background cast
    flame = np.clip((R - 0.35) / 0.25, 0, 1) * np.clip((R - B) / 0.3, 0, 1)                # actual flames/sparks
    flame = cv2.GaussianBlur(flame, (0, 0), 3)
    S = np.clip(SUBJ * (1 - 0.85 * green), 0, 1); S = cv2.GaussianBlur(S, (0, 0), 6)
    keep = np.clip(S + 0.0 * flame, 0, 1)
    # dim: background heavily (-4 EV), subject moderately (-1.1 EV), face lifted back a bit
    gain = 0.016 * (1 - keep) + 0.50 * keep
    gain = gain * (1 + 0.45 * FACE) * (1 + 0.15 * HANDS)
    out = lin * gain[..., None]
    # background: drop colour toward faint cold black
    bgL = lum[..., None] * (1 - keep[..., None]) * 0.02
    out = out * (1 - (1 - keep[..., None]) * 0.7) + bgL * np.array([0.8, 0.95, 1.2], np.float32) * 0.7
    # warm pool from the fire: relights the subject (uses the real image as albedo), stronger near fire, with the real flicker
    d = np.sqrt(((X - 0.49) / 0.50) ** 2 + ((Y - 0.78) / 0.62) ** 2)
    pool = np.clip(1.0 - d, 0, 1) ** 1.6
    warm = np.array([1.00, 0.52, 0.17], np.float32)
    out = out + (lin * np.maximum(S, 0.35 * SUBJ)[..., None]) * pool[..., None] * warm * 1.2 * fk
    # slight overall warm tint on the subject
    out = out * (1 + (np.array([1.08, 0.96, 0.80], np.float32) - 1) * keep[..., None])
    # flames stay bright, un-dimmed (kept physically small, no bloom)
    out = np.maximum(out, lin * flame[..., None] * 0.9)
    # soft vignette
    vg = 1 - 0.55 * np.clip(((X - 0.5) / 0.6) ** 2 + ((Y - 0.5) / 0.75) ** 2 - 0.15, 0, 1)
    out = out * vg[..., None]
    img2 = np.clip(out, 0, 1) ** (1 / 2.2)
    img2 = img2 + rng.normal(0, 0.008, img2.shape).astype(np.float32) * (0.4 + (1 - img2.mean(2, keepdims=True)))
    enc.stdin.write((np.clip(img2, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("frames", n)
