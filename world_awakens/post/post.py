"""Post-processing for DARKFORGE - THE WORLD AWAKENS.
Reads Cycles multilayer EXRs (Combined + Mist), adds atmospheric fog, sun god-rays, bloom,
AgX tone mapping (Punchy look), grade, upscales to 1080x1920, grain/vignette, writes PNG frames.
usage: python3 post.py EXR_DIR OUT_DIR [start end] [--workers N]"""
import os, sys, json, math, glob
import numpy as np
import cv2
import OpenEXR, Imath

HERE = os.path.dirname(os.path.abspath(__file__))
CAM = json.load(open(os.path.join(HERE, "..", "blender", "camera.json")))
FPS = 30
OW, OH = 1080, 1920
SUN_ELEV, SUN_AZ = math.radians(7.0), math.radians(6.0)
SUN_DIR = np.array([math.sin(SUN_AZ) * math.cos(SUN_ELEV), math.cos(SUN_AZ) * math.cos(SUN_ELEV), math.sin(SUN_ELEV)])
T_STAGE = 40.3

def read_exr(path):
    f = OpenEXR.InputFile(path)
    hd = f.header()
    dw = hd["dataWindow"]; w = dw.max.x - dw.min.x + 1; h = dw.max.y - dw.min.y + 1
    chans = list(hd["channels"].keys())
    pt = Imath.PixelType(Imath.PixelType.FLOAT)
    def ch(name):
        return np.frombuffer(f.channel(name, pt), np.float32).reshape(h, w)
    comb = [c for c in chans if "Combined" in c]
    if comb:
        pre = comb[0].rsplit(".", 1)[0]
        rgb = np.dstack([ch(pre + ".R"), ch(pre + ".G"), ch(pre + ".B")])
    else:
        rgb = np.dstack([ch("R"), ch("G"), ch("B")])
    mist = [c for c in chans if "Mist" in c]
    m = ch(mist[0]) if mist else None
    if m is None:
        mp = os.path.join(os.path.dirname(path), "m" + os.path.basename(path)[1:6] + "_mist.exr")
        if os.path.exists(mp):
            g = OpenEXR.InputFile(mp)
            m = np.frombuffer(g.channel("R", pt), np.float32).reshape(h, w)
        else:
            m = np.zeros((h, w), np.float32)
    return rgb, m

# ---------------------------------------------------------------- AgX (approximation of Blender's AgX + Punchy look)
AGX = np.array([[0.842479062253094, 0.0423282422610123, 0.0423756549057051],
                [0.0784335999999992, 0.878468636469772, 0.0784336],
                [0.0792237451477643, 0.0791661274605434, 0.879142973793104]], np.float32)
AGX_INV = np.array([[1.19687900512017, -0.0528968517574562, -0.0529716355144438],
                    [-0.0980208811401368, 1.15190312990417, -0.0980434501171241],
                    [-0.0990297440797205, -0.0989611768448433, 1.15107367264116]], np.float32)
def agx(rgb, punchy=True, sat=1.3, power=1.25):
    v = np.maximum(rgb, 1e-10) @ AGX
    mn, mx = -12.47393, 4.026069
    v = (np.clip(np.log2(v), mn, mx) - mn) / (mx - mn)
    x2 = v * v; x4 = x2 * x2
    v = 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + 0.4298 * x2 + 0.1191 * v - 0.00232
    if punchy:
        luma = (v * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
        v = np.maximum(v, 0) ** power
        luma = (v * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
        v = luma + sat * (v - luma)
    v = v @ AGX_INV
    return np.clip(v, 0, 1)

def blur(img, s):
    if s > 8:
        f = max(2, int(s / 4)); h, w = img.shape[:2]
        sm = cv2.resize(img, (w // f, h // f), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), s / f)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(img, (0, 0), s)

def sun_screen(fi, w, h):
    c = CAM[fi - 1]
    M = np.array(c["m"])
    R = M[:3, :3]
    d = R.T @ SUN_DIR
    if d[2] >= -0.05:
        return None
    sw = 24.0 * w / h
    x = w / 2 + (d[0] / -d[2]) * c["lens"] / sw * w
    y = h / 2 - (d[1] / -d[2]) * c["lens"] / 24.0 * h
    return x, y

def radial_blur(img, cx, cy, steps=28, length=0.55):
    h, w = img.shape[:2]
    acc = np.zeros_like(img)
    wsum = 0.0
    for i in range(steps):
        s = 1.0 - length * i / steps
        M = np.array([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]], np.float32)
        wt = (1 - i / steps) ** 1.5
        acc += cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR) * wt
        wsum += wt
    return acc / wsum

def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))

_YY, _XX = None, None
def process(fi, exr_dir, out_dir):
    global _YY, _XX
    path = os.path.join(exr_dir, f"f{fi:05d}.exr")
    rgb, mist = read_exr(path)
    h, w = mist.shape
    t = (fi - 1) / FPS
    stage = t >= T_STAGE
    # ---- atmospheric fog (aerial perspective)
    if not stage:
        sky = mist > 0.999
        band = np.zeros_like(sky); band[int(h * 0.35):int(h * 0.75)] = True
        sel = sky & band
        if sel.sum() > 500:
            fogc = np.percentile(rgb[sel], 25, axis=0)
        else:
            fogc = np.array([1.0, 0.78, 0.62], np.float32) * 0.6
        fl = float(fogc.mean())
        fogc = fogc / max(fl, 1e-6) * min(fl, 0.75)
        fogc = fogc * np.array([1.06, 0.96, 0.86], np.float32)
        amt = 0.42 * (1 - 0.6 * smooth(seg(t, 29.5, 34.0)))
        f = (np.clip(mist, 0, 1) ** 1.6 * amt) * (1 - sky)
        rgb = rgb * (1 - f[..., None]) + fogc[None, None, :] * f[..., None]
        # ---- god rays from the sun
        sp = sun_screen(fi, w, h)
        lum = rgb.mean(2)
        if sp is not None:
            thr = max(4.0, float(np.percentile(lum, 99.0)))
            bright = np.clip(lum - thr, 0, 6.0)[..., None] * (mist > 0.98)[..., None] * rgb / (lum[..., None] + 1e-6)
            rays = radial_blur(bright.astype(np.float32), sp[0], sp[1])
            k = 0.55 * (1 - smooth(seg(t, 29.0, 33.0)))
            rgb = rgb + rays * k * np.array([1.0, 0.82, 0.6], np.float32)
    # ---- bloom
    lum = rgb.mean(2, keepdims=True)
    br = np.clip(rgb - 2.5, 0, None)
    br = br / (1 + br * 0.05)
    rgb = rgb + blur(br, 5) * 0.06 + blur(br, 18) * 0.05 + blur(br, 50) * 0.04
    # ---- exposure + tone map
    ev = 0.0 if not stage else 0.35
    out = agx(rgb * (2 ** ev))
    # ---- grade (display space): warm highlights, cool shadows, gentle contrast
    l = out.mean(2, keepdims=True)
    out = out + (1 - l) ** 3 * np.array([-0.01, 0.0, 0.018], np.float32) + l ** 2 * np.array([0.04, 0.015, -0.035], np.float32)
    out = np.clip(out, 0, 1)
    out = out * out * (3 - 2 * out) * 0.25 + out * 0.75
    out = np.clip(out, 0, 1)
    # ---- upscale + sharpen
    out = cv2.resize(out, (OW, OH), interpolation=cv2.INTER_LANCZOS4)
    sh = cv2.GaussianBlur(out, (0, 0), 1.1)
    out = np.clip(out + (out - sh) * 0.45, 0, 1)
    # ---- chromatic aberration (subtle, edges)
    if _YY is None:
        _YY, _XX = np.mgrid[0:OH, 0:OW].astype(np.float32)
    r2 = ((_XX - OW / 2) / (OW / 2)) ** 2 + ((_YY - OH / 2) / (OH / 2)) ** 2
    vig = 1 - 0.28 * np.clip(r2 - 0.35, 0, None) ** 1.2
    out = out * vig[..., None]
    Mr = np.array([[1.0015, 0, -OW / 2 * 0.0015], [0, 1.0015, -OH / 2 * 0.0015]], np.float32)
    out[..., 0] = cv2.warpAffine(out[..., 0], Mr, (OW, OH), borderMode=cv2.BORDER_REPLICATE)
    # ---- grain
    g = np.random.default_rng(fi).normal(0, 1, (OH // 2, OW // 2)).astype(np.float32)
    g = cv2.resize(g, (OW, OH), interpolation=cv2.INTER_LINEAR)
    l = out.mean(2, keepdims=True)
    out = out + g[..., None] * 0.011 * (0.5 + 0.8 * (1 - l))
    # ---- fades: eye -> darkness, first frames
    if 39.95 <= t < T_STAGE:
        out *= 1 - smooth(seg(t, 39.95, 40.28))
    out = np.clip(out, 0, 1)
    cv2.imwrite(os.path.join(out_dir, f"p{fi:05d}.png"), (out[..., ::-1] * 255 + 0.5).astype(np.uint8))
    return fi

def _job(a):
    return process(*a)

if __name__ == "__main__":
    exr_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    frames = sorted(int(os.path.basename(p)[1:6]) for p in glob.glob(os.path.join(exr_dir, "f*.exr")))
    if len(sys.argv) > 4 and sys.argv[3].isdigit():
        a, b = int(sys.argv[3]), int(sys.argv[4]); frames = [f for f in frames if a <= f <= b]
    frames = [f for f in frames if not os.path.exists(os.path.join(out_dir, f"p{f:05d}.png"))]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 1
    if workers > 1:
        from multiprocessing import Pool
        with Pool(workers) as pool:
            for fi in pool.imap_unordered(_job, [(f, exr_dir, out_dir) for f in frames], chunksize=4):
                print("post", fi, flush=True)
    else:
        for fi in frames:
            process(fi, exr_dir, out_dir)
            print("post", fi, flush=True)
