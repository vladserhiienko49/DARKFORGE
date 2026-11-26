"""Final mix: English narration + score + bells + crackle; timeline.json with segments and bilingual subtitle chunks."""
import os, json, re
import numpy as np, soundfile as sf, scipy.signal as ss
H = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(H, "vo"); SR = 48000
lines = json.load(open(os.path.join(VO, "lines.json")))
S, t = [], 0.3
for l in lines: S.append(t); t += l["dur"] - 0.1 + l["pause"] * 0.88
D = [l["dur"] for l in lines]; vo_end = S[-1] + D[-1]
MAGE_END = round(vo_end + 2.8, 2); TOTAL = round(MAGE_END + 4.6, 2); n = int(TOTAL * SR); mt = np.arange(n) / SR
vo = np.zeros(n, np.float32)
for s, l in zip(S, lines):
    x, _ = sf.read(os.path.join(VO, f"l{l['i']:02d}.wav")); i0 = int(s * SR); x = x.astype(np.float32); vo[i0:i0 + len(x)] += x[: n - i0]
m, _ = sf.read(os.path.join(H, "..", "embers3", "audio", "music_raw.wav")); m = m.astype(np.float32)
m = m[:n]; m = np.pad(m, ((0, n - len(m)), (0, 0))) if len(m) < n else m
env = np.abs(vo); env = ss.sosfiltfilt(ss.butter(2, 3.0, "low", fs=SR, output="sos"), env); env = np.clip(env / 0.10, 0, 1)
sm_ = np.clip((mt - vo_end) / (MAGE_END + 1.0 - vo_end), 0, 1); sm_ = sm_ * sm_ * (3 - 2 * sm_)
m = m * ((1 - 0.66 * env) * (0.75 + 0.25 * np.clip((mt - 20) / 25, 0, 1)) * (1 - 0.8 * sm_) * np.clip(mt / 2.5, 0, 1) * np.clip((TOTAL - mt) / 2.6, 0, 1) * 0.46)[:, None]
def bell(f0, dur=6.0, amp=0.12):
    tt = np.arange(int(dur * SR)) / SR; y = np.zeros_like(tt)
    for r, a_, d in ((1, 1, 3.5), (2.0, .5, 2.6), (2.76, .6, 2.0), (4.07, .35, 1.4), (5.4, .2, 1.0), (0.5, .4, 4.5)): y += a_ * np.sin(2 * np.pi * f0 * r * tt + 0.3 * r) * np.exp(-tt / d)
    y *= np.minimum(1, tt / 0.004); return (y / np.abs(y).max() * amp).astype(np.float32)
bells = np.zeros((n, 2), np.float32)
for tb, f, am in ((0.0, 220, 0.08), (S[1] - 0.1, 261.6, 0.06), (S[3] - 0.2, 196, 0.08), (S[10] - 0.2, 247, 0.06), (S[11] - 0.1, 174.6, 0.07), (MAGE_END + 0.1, 110, 0.2)):
    b = bell(f, 7.0, am); i0 = max(0, int(tb * SR)); L = min(len(b), n - i0); bells[i0:i0 + L, 0] += b[:L]; bells[i0:i0 + L, 1] += np.roll(b, 700)[:L]
rng = np.random.default_rng(21); cr = np.zeros(n, np.float32)
for _ in range(int(TOTAL * 10)):
    i0 = int(rng.uniform(0, TOTAL - 0.2) * SR); L = int(rng.uniform(0.003, 0.03) * SR); cr[i0:i0 + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3.5)) * rng.uniform(0.02, 0.16)
cr = ss.sosfilt(ss.butter(2, 900, "high", fs=SR, output="sos"), cr).astype(np.float32)
rum = ss.sosfilt(ss.butter(2, [60, 400], "band", fs=SR, output="sos"), rng.normal(0, 1, n)).astype(np.float32) * 0.012
fo = np.clip(mt / 1.5, 0, 1) * np.clip((TOTAL - mt) / 3.0, 0, 1)
amb = np.stack([cr * 0.45 + rum, np.roll(cr, 200) * 0.45 + rum], 1) * fo[:, None]
mix = np.stack([vo, vo], 1) + m + bells + amb; mix = mix / max(1.0, np.abs(mix).max() / 0.92)
sf.write(os.path.join(H, "audio", "mix_v2.wav"), mix.astype(np.float32), SR)
def split_n(words, n_):
    k = len(words); idx = [round(i * k / n_) for i in range(n_ + 1)]; return [" ".join(words[idx[i]:idx[i + 1]]) for i in range(n_)]
def chunks_en(text, maxw=6):
    ws = text.replace("...", "…").split(); out, cur = [], []
    for w in ws:
        cur.append(w)
        if (len(cur) >= 3 and re.search(r"[.,…?!]$", w)) or len(cur) >= maxw: out.append(cur); cur = []
    if cur:
        if out and len(cur) <= 2: out[-1] += cur
        else: out.append(cur)
    return [" ".join(c) for c in out]
subs = []
for s, l in zip(S, lines):
    en = chunks_en(l["en"]); ua = split_n(l["ua"].split(), len(en)); tot = sum(len(c) for c in en); t0 = s; e_ = s + l["dur"] - 0.2
    for a, b in zip(en, ua):
        d = (e_ - s) * len(a) / tot; subs.append({"en": a, "ua": b, "t0": round(t0, 2), "t1": round(t0 + d - 0.04, 2)}); t0 += d
def T(i, a): return round(S[i] + D[i] * a, 2)
segs = [
 dict(k="mage", o=0.0, sp=0.6, t0=0.0, t1=S[1] - 0.1),
 dict(k="game", img="moonrise", t0=S[1] - 0.1, t1=T(1, 0.38)), dict(k="game", img="castle", t0=T(1, 0.38), t1=T(1, 0.68)), dict(k="game", img="altar", t0=T(1, 0.68), t1=S[2] - 0.1),
 dict(k="mage", o=1.95, sp=0.6, t0=S[2] - 0.1, t1=S[3] - 0.1),
 dict(k="game", img="mountain", t0=S[3] - 0.1, t1=S[4] - 0.1),
 dict(k="game", img="map", t0=S[4] - 0.1, t1=T(4, 0.36)), dict(k="game", img="witch", t0=T(4, 0.36), t1=T(4, 0.68)), dict(k="game", img="journal", t0=T(4, 0.68), t1=S[5] - 0.1),
 dict(k="game", img="hut", t0=S[5] - 0.1, t1=T(5, 0.72)), dict(k="still", img="site_engine", t0=T(5, 0.72), t1=S[6] - 0.1),
 dict(k="game", img="knight", t0=S[6] - 0.1, t1=S[7] - 0.1),
 dict(k="game", img="bridge", t0=S[7] - 0.1, t1=T(7, 0.36)), dict(k="game", img="fort", t0=T(7, 0.36), t1=T(7, 0.7)), dict(k="game", img="river", t0=T(7, 0.7), t1=S[8] - 0.1),
 dict(k="game", img="tower", t0=S[8] - 0.1, t1=S[9] - 0.1),
 dict(k="game", img="battle", t0=S[9] - 0.1, t1=T(9, 0.55)), dict(k="game", img="arena", t0=T(9, 0.55), t1=S[10] - 0.1),
 dict(k="site", t0=S[10] - 0.1, t1=S[11] - 0.1, y0=0, y1=2200),
 dict(k="mage", o=4.45, sp=round(3.55 / (MAGE_END - (S[11] - 0.1)), 3), t0=S[11] - 0.1, t1=MAGE_END),
]
json.dump(dict(total=TOTAL, mage_end=MAGE_END, starts=[round(x, 2) for x in S], subs=subs, segs=segs), open(os.path.join(H, "timeline_v2.json"), "w"), ensure_ascii=False)
print("total", TOTAL, "mage_end", MAGE_END, "starts", [round(x, 1) for x in S])
