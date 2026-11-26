"""Mix: old-mage narration + dark-fantasy score (embers/audio/music_raw.wav) + old bells + campfire crackle + wind.
Writes audio/mix.wav and timeline.json (line timing, envelope-driven mouth curve, subtitle chunks, memory windows)."""
import os, json
import numpy as np, soundfile as sf, scipy.signal as ss
H = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(H, "..", "vo3"); SR = 48000
V = "dmytro"
lines = json.load(open(os.path.join(VO, f"lines_{V}.json")))
GAP = [0.45, 0.35, 0.8, 0.3, 0.7, 0.35, 0.6, 0.8, 0.35, 0.6]      # gap after line i (paragraph breaks longer)
starts, t = [], 0.25
for i, l in enumerate(lines):
    starts.append(t); t += l["dur"] - 0.1 + (GAP[i] if i < len(GAP) else 0)
vo_end = starts[-1] + lines[-1]["dur"]
MAGE_END = round(vo_end + 3.4, 2); TOTAL = round(MAGE_END + 5.2, 2); n = int(TOTAL * SR); mt = np.arange(n) / SR
vo = np.zeros(n, np.float32)
for s, l in zip(starts, lines):
    x, _ = sf.read(os.path.join(VO, f"l_{V}_{l['i']:02d}.wav")); i0 = int(s * SR); x = x.astype(np.float32)
    vo[i0:i0 + len(x)] += x[: n - i0]
# music
m, _ = sf.read(os.path.join(H, "..", "..", "embers", "audio", "music_raw.wav")); m = m.astype(np.float32)
if m.ndim == 1: m = np.stack([m, m], 1)
m = m[:n]; m = np.pad(m, ((0, n - len(m)), (0, 0))) if len(m) < n else m
env = np.abs(vo); env = ss.sosfiltfilt(ss.butter(2, 3.0, "low", fs=SR, output="sos"), env); env = np.clip(env / 0.10, 0, 1)
swell = 0.6 + 0.4 * np.clip((mt - 30) / 20, 0, 1)
sm_ = np.clip((mt - vo_end) / (MAGE_END + 1.0 - vo_end), 0, 1); sm_ = sm_ * sm_ * (3 - 2 * sm_)
m = m * ((1 - 0.6 * env) * swell * (1 - 0.82 * sm_) * np.clip(mt / 2.5, 0, 1) * np.clip((TOTAL - mt) / 2.6, 0, 1) * 0.55)[:, None]
# bells
def bell(f0, dur=6.0, amp=0.12):
    tt = np.arange(int(dur * SR)) / SR; y = np.zeros_like(tt)
    for r, a_, d in ((1, 1, 3.5), (2.0, .5, 2.6), (2.76, .6, 2.0), (4.07, .35, 1.4), (5.4, .2, 1.0), (0.5, .4, 4.5)):
        y += a_ * np.sin(2 * np.pi * f0 * r * tt + 0.3 * r) * np.exp(-tt / d)
    y *= np.minimum(1, tt / 0.004); return (y / np.abs(y).max() * amp).astype(np.float32)
bells = np.zeros((n, 2), np.float32)
for tb, f in ((0.0, 220), (starts[3] - 0.2, 261.6), (starts[7] - 0.3, 196), (MAGE_END + 0.1, 110)):
    b = bell(f, 7.0, 0.16 if tb > 40 else 0.09); i0 = max(0, int(tb * SR)); L = min(len(b), n - i0)
    bells[i0:i0 + L, 0] += b[:L]; bells[i0:i0 + L, 1] += np.roll(b, 700)[:L]
# campfire crackle + wind
rng = np.random.default_rng(21)
cr = np.zeros(n, np.float32)
for _ in range(int(TOTAL * 9)):
    i0 = int(rng.uniform(0, TOTAL - 0.2) * SR); L = int(rng.uniform(0.003, 0.03) * SR)
    cr[i0:i0 + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3.5)) * rng.uniform(0.02, 0.16)
cr = ss.sosfilt(ss.butter(2, 900, "high", fs=SR, output="sos"), cr).astype(np.float32)
rum = ss.sosfilt(ss.butter(2, [60, 400], "band", fs=SR, output="sos"), rng.normal(0, 1, n)).astype(np.float32) * 0.012
wind = ss.sosfilt(ss.butter(2, [150, 900], "band", fs=SR, output="sos"), rng.normal(0, 1, n)).astype(np.float32) * 0.025 * (0.5 + 0.5 * np.sin(2 * np.pi * mt / 11))
fo = np.clip(mt / 1.5, 0, 1) * np.clip((TOTAL - mt) / 3.0, 0, 1)
amb = np.stack([cr * 0.35 + rum + wind, np.roll(cr, 200) * 0.35 + rum + np.roll(wind, 300)], 1) * fo[:, None]
mix = np.stack([vo, vo], 1) * 1.0 + m + bells + amb
mix = mix / max(1.0, np.abs(mix).max() / 0.92)
sf.write(os.path.join(H, "mix.wav"), mix.astype(np.float32), SR)
# ---------------- mouth curve (30 fps) from the narration only
FPS = 30; nf = int(TOTAL * FPS)
e = np.abs(vo); e = ss.sosfiltfilt(ss.butter(2, 9.0, "low", fs=SR, output="sos"), e)
mouth = np.array([e[int(f / FPS * SR): int((f + 1) / FPS * SR) + 1].max() if int(f / FPS * SR) < n else 0 for f in range(nf)])
mouth = np.clip(mouth / np.percentile(mouth[mouth > 0.01], 92), 0, 1) ** 0.8
mouth = np.convolve(mouth, [0.25, 0.5, 0.25], "same")
# ---------------- subtitles
def chunks(text, maxw=5):
    ws = text.replace("…", "").split(); out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= maxw or (w.endswith((".", "?", "!")) and len(cur) >= 2): out.append(cur); cur = []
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
for s, l in zip(starts, lines):
    cs = chunks(l["text"]); tot = sum(len(c.replace("\n", " ")) for c in cs); t0 = s; e_ = s + l["dur"] - 0.25
    for c in cs:
        d = (e_ - s) * len(c.replace("\n", " ")) / tot
        subs.append({"text": c, "t0": round(t0, 2), "t1": round(t0 + d - 0.04, 2)}); t0 += d
# ---------------- memory windows (real game frames) keyed to what the mage mentions
S, D = starts, [l["dur"] for l in lines]
def seg(i, a, b): return (round(S[i] + D[i] * a, 2), round(S[i] + D[i] * b, 2))
wins = [("village",) + seg(1, 0.0, 1.0),
        ("moonrise",) + seg(2, 0.35, 1.0),
        ("castle",) + seg(3, 0.05, 0.5), ("ruins",) + seg(3, 0.5, 1.0),
        ("tower",) + seg(4, 0.0, 1.0),
        ("bridge",) + seg(5, 0.0, 0.42), ("battle",) + seg(5, 0.5, 1.0),
        ("knight",) + seg(6, 0.1, 1.0),
        ("mountain",) + seg(7, 0.0, 1.15),
        ("fort",) + seg(8, 0.1, 1.0), ("river",) + seg(9, 0.15, 1.0)]
json.dump({"total": TOTAL, "mage_end": MAGE_END, "fps": FPS, "starts": [round(x, 2) for x in starts], "mouth": [round(float(x), 3) for x in mouth],
           "subs": subs, "wins": [{"img": a, "t0": b, "t1": c} for a, b, c in wins]},
          open(os.path.join(H, "timeline.json"), "w"), ensure_ascii=False)
print("total", TOTAL, "starts", [round(x, 1) for x in starts])
