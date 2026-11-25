"""Sound design + final mix for DARKFORGE - THE WORLD AWAKENS.
All SFX are synthesised here (original). Music: music_raw.wav (music.py). VO: vo/*.wav (vo.py).
Output: mix.wav (48 kHz stereo float)."""
import os, sys, json, math
import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
SR = 48000
DUR = 44.5
N = int(SR * DUR)
rng = np.random.default_rng(3)

def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=4): return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=4): return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], "band", fs=SR, output="sos"), x)
def noise(d): return rng.standard_normal(int(d * SR))
def env(d, a, r):
    t = tt(d); return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, np.maximum(0, (d - t) / max(r, 1e-4)))
def expd(d, dec, att=0.002):
    t = tt(d); return np.minimum(1, t / att) * np.exp(-t / dec)

class Bus:
    def __init__(self): self.b = np.zeros((N + SR * 3, 2))
    def put(self, x, t, g=1.0, pan=0.0, width_ms=0.0):
        if x.ndim == 1:
            l = x * math.sqrt(0.5 * (1 - pan)); r = x * math.sqrt(0.5 * (1 + pan))
            if width_ms:
                d = int(width_ms * SR / 1000); r = np.concatenate([np.zeros(d), r[:-d]])
            x = np.stack([l, r], 1)
        i = int(t * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(len(self.b), i + len(x)); self.b[i:j] += x[:j - i] * g

def ir(d, dec, lpf, seed):
    r = np.random.default_rng(seed); t = tt(d); e = np.exp(-t / dec)
    a = np.stack([lp(r.standard_normal(len(t)) * e, lpf), lp(r.standard_normal(len(t)) * e, lpf)], 1)
    return a / np.sqrt((a ** 2).sum())
HALL = ir(3.5, 0.8, 6000, 1); ROOM = ir(0.8, 0.12, 8000, 2)
def reverb(x, IR, wet):
    if x.ndim == 1: x = np.stack([x, x], 1)
    out = np.zeros((len(x) + len(IR) - 1, 2))
    for c in range(2): out[:, c] = signal.fftconvolve(x[:, c], IR[:, c])
    out[:len(x)] = out[:len(x)] * wet + x * (1 - wet); out[len(x):] *= wet
    return out

def shaped_noise(d, f0, f1, bw=0.7, envl=None):
    n = noise(d); f, ts, Z = signal.stft(n, SR, nperseg=1024)
    k = np.clip(ts / d, 0, 1); fc = f0 * (f1 / f0) ** k
    g = np.exp(-((np.log2(np.maximum(f, 1))[:, None] - np.log2(fc)[None, :]) / bw) ** 2)
    _, y = signal.istft(Z * g, SR, nperseg=1024); y = y[:int(d * SR)]
    y = np.pad(y, (0, max(0, int(d * SR) - len(y))))
    y /= np.abs(y).max() + 1e-9
    return y * envl[:len(y)] if envl is not None else y

# ------------------------------------------------------------------ sounds
def wind(d):
    t = tt(d)
    g = 0.6 + 0.4 * lp(rng.standard_normal(len(t)), 0.3, 2) * 40
    g = np.clip(g, 0.2, 1.4)
    a = lp(noise(d), 500, 2) * g; b = bp(noise(d), 600, 2500) * g * 0.25
    return a + b

def grass_rustle(d):
    t = tt(d)
    g = np.clip(lp(rng.standard_normal(len(t)), 0.6, 2) * 60 + 0.5, 0, 1.5)
    return hp(noise(d), 2500, 2) * g * 0.5 + bp(noise(d), 900, 3000) * g * 0.3

def bird(seed):
    r = np.random.default_rng(seed)
    out = np.zeros(int(1.2 * SR)); tpos = 0
    for _ in range(r.integers(2, 5)):
        d = r.uniform(0.06, 0.16); t = tt(d)
        f0 = r.uniform(2600, 4200); f1 = f0 * r.uniform(1.15, 1.6)
        f = f0 + (f1 - f0) * np.sin(np.pi * t / d) + 120 * np.sin(2 * np.pi * 38 * t)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2
        i = int(tpos * SR); out[i:i + len(s)] += s; tpos += d + r.uniform(0.03, 0.12)
    return out

def footstep(seed, heavy=1.0):
    r = np.random.default_rng(seed)
    d = 0.45
    crunch = bp(noise(d), 700, 5000) * expd(d, 0.07, 0.01) * 0.6
    for _ in range(8):
        i = int(r.uniform(0, 0.12) * SR); c = hp(noise(0.01), 3000) * expd(0.01, 0.002) * r.uniform(0.1, 0.4)
        crunch[i:i + len(c)] += c
    thud = lp(noise(d), 160) * expd(d, 0.06, 0.004) * 2.0 * heavy
    t = tt(d)
    clink = sum(np.sin(2 * np.pi * f * r.uniform(0.97, 1.03) * t) * np.exp(-t / dc) * a
                for f, a, dc in ((1850, 0.10, 0.08), (2740, 0.07, 0.06), (4100, 0.05, 0.04)))
    return crunch + thud + clink * 0.8

def armor_jingle(d, seed):
    r = np.random.default_rng(seed); out = np.zeros(int(d * SR))
    for _ in range(int(d * 6)):
        i = int(r.uniform(0, d - 0.1) * SR); dd = 0.08; t = tt(dd)
        f = r.uniform(1500, 4500)
        s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.48 * t)) * np.exp(-t / 0.02) * r.uniform(0.02, 0.07)
        out[i:i + len(s)] += s
    return out

def cape_flutter(d):
    t = tt(d)
    g = np.clip(lp(rng.standard_normal(len(t)), 2.0, 2) * 30 + 0.4, 0, 1.2)
    return bp(noise(d), 150, 900) * g * 0.35

def shimmer(d=2.0, base=1760):
    t = tt(d); out = np.zeros(len(t))
    for i, m in enumerate((1, 1.5, 2.0, 2.5, 3.0)):
        out += np.sin(2 * np.pi * base * m * t + i) * (0.5 + 0.5 * np.sin(2 * np.pi * (5 + i) * t)) / (i + 1)
    return out * env(d, 0.25, 1.2) * 0.25

def rumble(d):
    t = tt(d)
    x = lp(noise(d), 90, 4) * 3 + np.sin(2 * np.pi * 36 * t) * 0.4 + np.sin(2 * np.pi * 54.5 * t) * 0.2
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t))

def impact(d=4.0):
    t = tt(d)
    f = 28 + 60 * np.exp(-t / 0.25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * expd(d, 1.1, 0.004) * 1.4
    s += lp(noise(d), 120) * expd(d, 0.5, 0.003) * 1.2
    s += bp(noise(d), 300, 1500) * expd(d, 0.05, 0.001) * 0.4
    return np.tanh(s * 1.3)

def reverse_swell(d):
    x = hp(noise(d), 1500) * expd(d, d / 3)
    y = reverb(x, HALL, 0.95)[:int(d * SR)]
    return y[::-1]

def forge_tone(d=4.0):
    """the final memorable sound: a deep resonant metallic bloom, soft attack."""
    t = tt(d)
    out = np.zeros(len(t))
    for f, a, dc in ((73.4, 1.0, 2.5), (146.8, 0.5, 2.0), (220.6, 0.35, 1.6), (293.9, 0.2, 1.4),
                     (512.0, 0.12, 0.9), (871.0, 0.08, 0.6), (1309.0, 0.05, 0.5)):
        out += a * np.sin(2 * np.pi * f * t) * np.exp(-t / dc)
    out *= np.minimum(1, t / 0.03)
    return out * 0.6

# ------------------------------------------------------------------ build
def step_times():
    import anim as AN
    ts = np.arange(0, DUR, 1 / 240)
    ph = np.array([AN.knight_state(t)[2] for t in ts])
    amp = np.array([AN.knight_state(t)[3] for t in ts])
    out = []
    for i in range(1, len(ts)):
        k0, k1 = np.floor(ph[i - 1] / np.pi), np.floor(ph[i] / np.pi)
        if k1 > k0 and amp[i] > 0.25:
            out.append((ts[i], amp[i]))
    # shuffle steps during the turn
    out += [(20.6, 0.5), (21.05, 0.45), (21.55, 0.4)]
    return out

def load_vo(i):
    x, sr = sf.read(os.path.join(HERE, "vo", f"l{i:02d}.wav"))
    return x if x.ndim == 1 else x.mean(1)

def split_on_silence(x, n):
    e = lp(np.abs(x), 20, 2)
    quiet = e < e.max() * 0.04
    # find gaps
    gaps = []; i = 0
    while i < len(x):
        if quiet[i]:
            j = i
            while j < len(x) and quiet[j]: j += 1
            if j - i > int(0.09 * SR) and i > 0 and j < len(x): gaps.append(((i + j) // 2, j - i))
            i = j
        else: i += 1
    gaps = sorted(gaps, key=lambda g: -g[1])[:n - 1]
    cuts = sorted(g[0] for g in gaps)
    parts = np.split(x, cuts)
    return parts

VO_TIMES = {0: 0.8, 1: 3.8, 2: 7.0, 3: 12.5, 4: 13.8, 5: 15.1, 6: 17.6, 7: 22.3, 8: 25.2, 9: 28.9, 10: 32.0, 11: 33.6, 12: 36.0, 13: 41.4}

def build():
    amb = Bus(); sfx = Bus(); vo = Bus()
    # ambience: wind + grass whole field section, fading in the eye scene
    w = wind(DUR) * 0.12
    w *= np.interp(tt(DUR), [0, 1.0, 29.0, 34.0, 40.3, 40.4, DUR], [0, 1, 1, 0.35, 0.2, 0, 0])
    amb.put(w, 0, 1.0, width_ms=12)
    g = grass_rustle(DUR) * 0.05
    g *= np.interp(tt(DUR), [0, 1.0, 22.0, 30.0, 34.0, DUR], [0, 1, 1, 0.6, 0.0, 0.0])
    amb.put(g, 0, 1.0, width_ms=7)
    for i, t in enumerate(np.concatenate([rng.uniform(0.5, 21, 14), rng.uniform(22, 29, 3)])):
        amb.put(reverb(bird(i) * 0.05, HALL, 0.6), t, 1.0, pan=rng.uniform(-0.8, 0.8))
    # footsteps + armor
    for i, (t, a) in enumerate(step_times()):
        sfx.put(reverb(footstep(i, 0.8 + 0.4 * a) * 0.22 * a, ROOM, 0.15), t, 1.0, pan=0.15 * (1 if i % 2 else -1))
    sfx.put(armor_jingle(9.3, 1), 0.0, 0.7); sfx.put(armor_jingle(9.0, 2), 11.3, 0.7)
    sfx.put(armor_jingle(1.6, 3) * 1.4, 20.4, 0.8)          # turning
    sfx.put(armor_jingle(1.0, 4), 22.1, 0.6)                 # gesture
    cf = cape_flutter(DUR) * np.interp(tt(DUR), [0, 9.0, 9.6, 11.2, 11.8, 20.2, 21.0, 22.0, 30, 33], [1, 1, 0.4, 0.4, 1, 1, 1.2, 0.4, 0.3, 0.0])
    sfx.put(cf * 0.25, 0, 1.0, width_ms=5)
    # magical ambience on titles
    for t in (0.9, 6.9, 12.4, 22.2):
        sfx.put(reverb(shimmer(2.2), HALL, 0.6), t, 0.35, width_ms=9)
    # eye scene
    rb = rumble(10.5) * np.interp(tt(10.5), [0, 3.0, 6.0, 7.6, 9.6, 10.5], [0, 0.4, 0.8, 1.0, 0.6, 0.0])
    sfx.put(rb * 0.55, 31.0, 1.0)
    sfx.put(reverse_swell(1.6) * 0.7, 36.2, 1.0)
    sfx.put(impact(4.0), 37.75, 0.62)                        # eye opens: deep bass impact
    sfx.put(bp(noise(0.5), 200, 900) * expd(0.5, 0.12) * 0.15, 37.75, 1.0)   # wet lid
    sfx.put(reverse_swell(0.5) * 0.5, 39.8, 1.0)
    sfx.put(reverb(forge_tone(4.2), HALL, 0.45), 40.55, 0.55)  # final memorable tone under the title
    sfx.put(reverb(shimmer(3.0, 1174.7), HALL, 0.7), 40.8, 0.3)
    # VO
    for i, t in VO_TIMES.items():
        x = load_vo(i)
        vo.put(reverb(np.concatenate([x, np.zeros(SR // 2)]), ROOM, 0.12), t, 1.0)
    # music
    mu, sr = sf.read(os.path.join(HERE, "music_raw.wav"))
    if mu.ndim == 1: mu = np.stack([mu, mu], 1)
    mu = mu[:N]
    mus = Bus(); mus.put(mu / (np.abs(mu).max() + 1e-9), 0, 1.0)
    # ducking under VO
    e = lp(np.abs(vo.b).max(1), 6, 2); e = np.clip(e / (e.max() + 1e-9) * 3, 0, 1)
    duck = 1 - 0.35 * e
    mix = mus.b * 0.42 * duck[:, None] + amb.b * 0.9 * (1 - 0.2 * e)[:, None] + sfx.b * 0.85 + vo.b * 0.95
    mix = mix[:N]
    fe = int(0.6 * SR); mix[-fe:] *= np.linspace(1, 0, fe)[:, None] ** 2
    fi = int(0.05 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    peak = np.abs(mix).max()
    mix = mix / peak * 0.89
    sf.write(os.path.join(HERE, "sfx_stem.wav"), (sfx.b[:N] + amb.b[:N]) / peak * 0.89, SR, subtype="FLOAT")
    sf.write(os.path.join(HERE, "vo_stem.wav"), vo.b[:N] / peak * 0.89, SR, subtype="FLOAT")
    sf.write(os.path.join(HERE, "music_stem.wav"), mus.b[:N] * 0.42 / peak * 0.89, SR, subtype="FLOAT")
    sf.write(os.path.join(HERE, "mix.wav"), mix, SR, subtype="FLOAT")
    m = mix.mean(1)
    print(" ".join(f"{i}:{20*np.log10(np.sqrt((m[i*SR:(i+1)*SR]**2).mean())+1e-9):.0f}" for i in range(int(DUR))))

if __name__ == "__main__":
    build()
