"""Mix v3: new narration (with pauses), score, bells, crackle; timeline.json with segments for the compositor."""
import os, json
import numpy as np, soundfile as sf, scipy.signal as ss
H = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(H, "..", "vo"); SR = 48000
lines = json.load(open(os.path.join(VO, "lines.json")))
starts, t = [], 0.3
for l in lines:
    starts.append(t); t += l["dur"] - 0.12 + l["pause"]
S = starts; D = [l["dur"] for l in lines]
vo_end = S[-1] + D[-1]
MAGE_END = round(vo_end + 3.6, 2); TOTAL = round(MAGE_END + 5.6, 2)
n = int(TOTAL * SR); mt = np.arange(n) / SR
vo = np.zeros(n, np.float32)
for s, l in zip(S, lines):
    x, _ = sf.read(os.path.join(VO, f"l{l['i']:02d}.wav")); i0 = int(s * SR); x = x.astype(np.float32); vo[i0:i0 + len(x)] += x[: n - i0]
m, _ = sf.read(os.path.join(H, "music_raw.wav")); m = m.astype(np.float32)
if m.ndim == 1: m = np.stack([m, m], 1)
m = m[:n]; m = np.pad(m, ((0, n - len(m)), (0, 0))) if len(m) < n else m
env = np.abs(vo); env = ss.sosfiltfilt(ss.butter(2, 3.0, "low", fs=SR, output="sos"), env); env = np.clip(env / 0.10, 0, 1)
sm_ = np.clip((mt - vo_end) / (MAGE_END + 1.0 - vo_end), 0, 1); sm_ = sm_ * sm_ * (3 - 2 * sm_)
swell = 0.7 + 0.3 * np.clip((mt - 40) / 40, 0, 1)
m = m * ((1 - 0.62 * env) * swell * (1 - 0.82 * sm_) * np.clip(mt / 2.5, 0, 1) * np.clip((TOTAL - mt) / 2.6, 0, 1) * 0.5)[:, None]
def bell(f0, dur=6.0, amp=0.12):
    tt = np.arange(int(dur * SR)) / SR; y = np.zeros_like(tt)
    for r, a_, d in ((1, 1, 3.5), (2.0, .5, 2.6), (2.76, .6, 2.0), (4.07, .35, 1.4), (5.4, .2, 1.0), (0.5, .4, 4.5)):
        y += a_ * np.sin(2 * np.pi * f0 * r * tt + 0.3 * r) * np.exp(-tt / d)
    y *= np.minimum(1, tt / 0.004); return (y / np.abs(y).max() * amp).astype(np.float32)
bells = np.zeros((n, 2), np.float32)
for tb, f, am in ((0.0, 220, 0.09), (S[1] - 0.3, 261.6, 0.08), (S[5] - 0.2, 196, 0.07), (S[13] - 0.3, 247, 0.07), (S[15] - 0.1, 174.6, 0.08), (MAGE_END + 0.1, 110, 0.2)):
    b = bell(f, 7.0, am); i0 = max(0, int(tb * SR)); L = min(len(b), n - i0)
    bells[i0:i0 + L, 0] += b[:L]; bells[i0:i0 + L, 1] += np.roll(b, 700)[:L]
rng = np.random.default_rng(21)
cr = np.zeros(n, np.float32)
for _ in range(int(TOTAL * 9)):
    i0 = int(rng.uniform(0, TOTAL - 0.2) * SR); L = int(rng.uniform(0.003, 0.03) * SR)
    cr[i0:i0 + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3.5)) * rng.uniform(0.02, 0.16)
cr = ss.sosfilt(ss.butter(2, 900, "high", fs=SR, output="sos"), cr).astype(np.float32)
rum = ss.sosfilt(ss.butter(2, [60, 400], "band", fs=SR, output="sos"), rng.normal(0, 1, n)).astype(np.float32) * 0.012
wind = ss.sosfilt(ss.butter(2, [150, 900], "band", fs=SR, output="sos"), rng.normal(0, 1, n)).astype(np.float32) * 0.025 * (0.5 + 0.5 * np.sin(2 * np.pi * mt / 11))
fo = np.clip(mt / 1.5, 0, 1) * np.clip((TOTAL - mt) / 3.0, 0, 1)
amb = np.stack([cr * 0.4 + rum + wind, np.roll(cr, 200) * 0.4 + rum + np.roll(wind, 300)], 1) * fo[:, None]
mix = np.stack([vo, vo], 1) + m + bells + amb
mix = mix / max(1.0, np.abs(mix).max() / 0.92)
sf.write(os.path.join(H, "mix.wav"), mix.astype(np.float32), SR)
# mouth curve
FPS = 30; nf = int(TOTAL * FPS)
e = np.abs(vo); e = ss.sosfiltfilt(ss.butter(2, 9.0, "low", fs=SR, output="sos"), e)
mouth = np.array([e[int(f / FPS * SR): int((f + 1) / FPS * SR) + 1].max() if int(f / FPS * SR) < n else 0 for f in range(nf)])
mouth = np.clip(mouth / np.percentile(mouth[mouth > 0.01], 92), 0, 1) ** 0.8; mouth = np.convolve(mouth, [0.25, 0.5, 0.25], "same")
# subtitles
def chunks(text, maxw=5):
    ws = text.replace("…", "").split(); out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= maxw or (w.endswith((".", "?", "!", ",")) and len(cur) >= 3): out.append(cur); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += cur
        else: out.append(cur)
    res = []
    for c in out:
        if len(c) > 3: h = (len(c) + 1) // 2; res.append(" ".join(c[:h]) + "\n" + " ".join(c[h:]))
        else: res.append(" ".join(c))
    return res
subs = []
for s, l in zip(S, lines):
    cs = chunks(l["text"]); tot = sum(len(c.replace("\n", " ")) for c in cs); t0 = s; e_ = s + l["dur"] - 0.3
    for c in cs:
        d = (e_ - s) * len(c.replace("\n", " ")) / tot; subs.append({"text": c, "t0": round(t0, 2), "t1": round(t0 + d - 0.04, 2)}); t0 += d
def T(i, a): return round(S[i] + D[i] * a, 2)
segs = [
 dict(k="mage", cam="M", t0=0.0, t1=T(0, 0.45)),
 dict(k="mage", cam="W", t0=T(0, 0.45), t1=S[1] - 0.1, wins=[("moonrise", T(0, 0.5), S[1] - 0.1)]),
 dict(k="game", img="mountain", t0=S[1] - 0.1, t1=S[2] - 0.2),
 dict(k="mage", cam="W", t0=S[2] - 0.2, t1=S[3] - 0.1, wins=[("castle", S[2], T(2, 0.4)), ("ruins", T(2, 0.4), T(2, 0.75)), ("fort", T(2, 0.75), S[3] - 0.15)]),
 dict(k="mage", cam="M", t0=S[3] - 0.1, t1=S[4] - 0.1),
 dict(k="mage", cam="W", t0=S[4] - 0.1, t1=S[5] - 0.2, wins=[("village", S[4] + 0.2, S[5] - 0.25)]),
 dict(k="game", img="atlas", t0=S[5] - 0.2, t1=T(5, 0.36)), dict(k="game", img="journal", t0=T(5, 0.36), t1=T(5, 0.68)), dict(k="game", img="knight", t0=T(5, 0.68), t1=S[6] - 0.15),
 dict(k="mage", cam="W", t0=S[6] - 0.15, t1=S[8] - 0.1, wins=[("code", S[6] + 1.0, S[8] - 0.3)]),
 dict(k="mage", cam="M", t0=S[8] - 0.1, t1=S[9] - 0.15),
 dict(k="game", img="bridge", t0=S[9] - 0.15, t1=T(9, 0.36)), dict(k="game", img="fort", t0=T(9, 0.36), t1=T(9, 0.7)), dict(k="game", img="hut", t0=T(9, 0.7), t1=S[10] - 0.1),
 dict(k="mage", cam="W", t0=S[10] - 0.1, t1=S[11] - 0.1),
 dict(k="mage", cam="M", t0=S[11] - 0.1, t1=S[12] - 0.1, wins=[("tower", T(11, 0.2), S[12] - 0.3)]),
 dict(k="game", img="battle", t0=S[12] - 0.1, t1=T(12, 0.4)), dict(k="game", img="arena", t0=T(12, 0.4), t1=T(12, 0.75)), dict(k="game", img="altar", t0=T(12, 0.75), t1=S[13] - 0.1),
 dict(k="site", t0=S[13] - 0.1, t1=S[15] - 0.1, y0=0, y1=5200),
 dict(k="mage", cam="M", t0=S[15] - 0.1, t1=MAGE_END),
]
gaze = [dict(w="L", t0=T(0, 0.55), t1=T(0, 0.8)), dict(w="R", t0=T(4, 0.15), t1=T(4, 0.5)), dict(w="T", t0=T(10, 0.3), t1=T(10, 0.8)),
        dict(w="L", t0=T(11, 0.2), t1=T(11, 0.45)), dict(w="T", t0=T(3, 0.1), t1=T(3, 0.3)), dict(w="R", t0=T(2, 0.5), t1=T(2, 0.7))]
json.dump(dict(total=TOTAL, mage_end=MAGE_END, starts=[round(x, 2) for x in S], mouth=[round(float(x), 3) for x in mouth], subs=subs, segs=segs, gaze=gaze),
          open(os.path.join(H, "timeline.json"), "w"), ensure_ascii=False)
print("total", TOTAL, "mage_end", MAGE_END, "starts", [round(x, 1) for x in S])
