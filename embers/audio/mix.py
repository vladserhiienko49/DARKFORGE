"""Mix narration + score + quiet ambience; write timeline.json for the video builder."""
import os, json
import numpy as np, soundfile as sf, scipy.signal as ss
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
lines = json.load(open(os.path.join(H, "vo", "lines.json")))
GAPS = [0.25, 0.24, 0.25, 0.25, 0.25, 0.8, 0.5]          # start of line i = end of line i-1 + gap
starts, t = [], GAPS[0]
for i, l in enumerate(lines):
    starts.append(t); t += l["dur"] + (GAPS[i + 1] if i + 1 < len(GAPS) else 0)
vo_end = starts[-1] + lines[-1]["dur"]
TOTAL = round(vo_end + 2.3, 2)
n = int(TOTAL * SR)
vo = np.zeros(n, np.float32)
for s, l in zip(starts, lines):
    x, _ = sf.read(os.path.join(H, "vo", f"l{l['i']:02d}.wav")); i0 = int(s * SR)
    vo[i0:i0 + len(x)] += x[: n - i0].astype(np.float32)
# music
m, _ = sf.read(os.path.join(H, "music_raw.wav")); m = m.astype(np.float32)
if m.ndim == 1: m = np.stack([m, m], 1)
m = m[:n]
if len(m) < n: m = np.pad(m, ((0, n - len(m)), (0, 0)))
# duck under voice (envelope follower, smooth)
env = np.abs(vo); env = ss.sosfiltfilt(ss.butter(2, 3.0, "low", fs=SR, output="sos"), env)
env = np.clip(env / 0.12, 0, 1)
duck = 1 - 0.55 * env
mt = np.arange(n) / SR
swell = 0.55 + 0.45 * np.clip((mt - 30) / 16, 0, 1)          # music grows toward the end
fade_in = np.clip(mt / 2.0, 0, 1); fade_out = np.clip((TOTAL - mt) / 2.6, 0, 1)
m = m * (duck * swell * fade_in * fade_out * 0.62)[:, None]
# ambience: low wind + sparse ember crackle
rng = np.random.default_rng(9)
w = rng.normal(0, 1, n).astype(np.float32)
w = ss.sosfilt(ss.butter(2, [120, 700], "band", fs=SR, output="sos"), w)
w *= (0.5 + 0.5 * np.sin(2 * np.pi * mt / 9.0 + 1.0)) * 0.5 + 0.35
w *= 0.035 * fade_in * fade_out
cr = np.zeros(n, np.float32)
for _ in range(int(TOTAL * 2.2)):
    i0 = int(rng.uniform(0, TOTAL - 0.1) * SR); L = int(rng.uniform(0.002, 0.01) * SR)
    cr[i0:i0 + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.01, 0.05)
cr = ss.sosfilt(ss.butter(2, 1500, "high", fs=SR, output="sos"), cr) * fade_out
amb = np.stack([w + cr, np.roll(w, 400) + np.roll(cr, 90)], 1)
voice = np.stack([vo, vo], 1) * 1.0
mix = voice + m + amb
mix = mix / max(1.0, np.abs(mix).max() / 0.92)
sf.write(os.path.join(H, "mix.wav"), mix.astype(np.float32), SR)
# ---------------- timeline for video
ends = [s + l["dur"] - 0.2 for s, l in zip(starts, lines)]
def chunks(text, maxw=5):
    ws = text.replace("…", "").split(); out, cur = [], []
    for w_ in ws:
        cur.append(w_)
        if len(cur) >= maxw or w_.endswith((".", "?", "!")) and len(cur) >= 3:
            out.append(cur); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += cur
        else: out.append(cur)
    res = []
    for c in out:
        if len(c) > 3:
            h = (len(c) + 1) // 2; res.append(" ".join(c[:h]) + "\n" + " ".join(c[h:]))
        else: res.append(" ".join(c))
    return res
subs = []
for s, e, l in zip(starts, ends, lines):
    cs = chunks(l["text"]); tot = sum(len(c.replace("\n", " ")) for c in cs); t0 = s
    for c in cs:
        d = (e - s) * len(c.replace("\n", " ")) / tot
        subs.append({"text": c, "t0": round(t0 + 0.03, 2), "t1": round(t0 + d - 0.03, 2)}); t0 += d
B = lambda i: starts[i]
shots = []
def add(img, t0, t1, cx0=.5, cx1=.5, z0=1.0, z1=1.1, cy=.5): shots.append(dict(img=img, t0=round(t0, 2), t1=round(t1, 2), cx0=cx0, cx1=cx1, z0=z0, z1=z1, cy=cy))
# hook: starts at t=0 with the first phrase
add("moonrise", 0, B(1) - 0.0, .60, .48, 1.0, 1.14)
d1 = (B(2) - B(1)) / 3
add("village", B(1), B(1) + d1, .45, .60, 1.0, 1.12); add("castle", B(1) + d1, B(1) + 2 * d1, .40, .55, 1.0, 1.12)
add("ruins", B(1) + 2 * d1, B(2), .35, .50, 1.0, 1.15)
d2 = (B(3) - B(2)) / 2
add("knight", B(2), B(2) + d2, .45, .52, 1.05, 1.2); add("hut", B(2) + d2, B(3), .50, .50, 1.0, 1.15)
d3 = (B(4) - B(3)) / 3
add("fort", B(3), B(3) + d3, .40, .55, 1.0, 1.12); add("arena", B(3) + d3, B(3) + 2 * d3, .5, .5, 1.0, 1.15, .6)
add("river", B(3) + 2 * d3, B(4), .60, .45, 1.0, 1.12)
d4 = (B(5) - 0.8 - B(4)) / 5
tt = B(4)
for img, a, b, z0, z1 in (("village", .55, .45, 1.0, 1.12), ("battle", .5, .5, 1.1, 1.0), ("atlas", .5, .5, 1.0, 1.1), ("bridge", .65, .5, 1.0, 1.12), ("witch", .55, .5, 1.0, 1.12)):
    add(img, tt, tt + d4, a, b, z0, z1); tt += d4
add("mountain", B(5) - 0.8, B(6) - 0.2, .5, .5, 1.0, 1.22)
dl = (TOTAL - B(6) + 0.2) / 2
add("tower", B(6) - 0.2, B(6) - 0.2 + dl, .45, .55, 1.0, 1.15)
add("altar", B(6) - 0.2 + dl, TOTAL, .45, .5, 1.0, 1.2, .45)
json.dump({"total": TOTAL, "starts": [round(s, 2) for s in starts], "shots": shots, "subs": subs}, open(os.path.join(H, "timeline.json"), "w"), ensure_ascii=False, indent=1)
print("total", TOTAL, "vo_end", round(vo_end, 2), "starts", [round(s, 1) for s in starts])
