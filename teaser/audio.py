"""DARKFORGE teaser — procedural score + sound design + VO mix. Writes 48k stereo wav."""
import os, sys
import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
DUR = 30.0
N = int(SR * DUR)
A = os.environ["DF_ASSETS"]
VO = os.path.join(A, "..", "vo")
rng = np.random.default_rng(1)

def tt(d):
    return np.arange(int(d * SR)) / SR

def sos(kind, f, order=4):
    return signal.butter(order, f, kind, fs=SR, output="sos")

def lp(x, f, o=4): return signal.sosfilt(sos("low", f, o), x)
def hp(x, f, o=4): return signal.sosfilt(sos("high", f, o), x)
def bp(x, f1, f2, o=2): return signal.sosfilt(sos("band", [f1, f2], o), x)

def noise(d):
    return rng.standard_normal(int(d * SR))

def saw(f, d, ph=0.0):
    t = tt(d)
    if np.ndim(f):
        p = np.cumsum(f) / SR + ph
    else:
        p = f * t + ph
    return 2 * (p % 1.0) - 1

def expenv(d, dec, att=0.002):
    t = tt(d)
    return np.minimum(1, t / att) * np.exp(-t / dec)

def adsr(d, a, r):
    t = tt(d)
    return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, np.maximum(0, (d - t) / max(r, 1e-4)))

def stereo(x, pan=0.0, width=0.0):
    l = x * np.sqrt(0.5 * (1 - pan)); r = x * np.sqrt(0.5 * (1 + pan))
    if width:
        dl = int(width * SR / 1000)
        r = np.concatenate([np.zeros(dl), r[:-dl] if dl else r])
    return np.stack([l, r], 1)

class Bus:
    def __init__(self):
        self.b = np.zeros((N + SR * 4, 2))
    def put(self, x, t, g=1.0, pan=0.0, width=0.0):
        if x.ndim == 1:
            x = stereo(x, pan, width)
        i = int(t * SR)
        if i < 0:
            x = x[-i:]; i = 0
        j = min(len(self.b), i + len(x))
        self.b[i:j] += x[:j - i] * g

def make_ir(d, dec, lpf=6000, seed=0):
    r = np.random.default_rng(seed)
    t = tt(d)
    e = np.exp(-t / dec)
    l = lp(r.standard_normal(len(t)) * e, lpf); rr = lp(r.standard_normal(len(t)) * e, lpf)
    pre = int(0.012 * SR)
    ir = np.zeros((len(t) + pre, 2)); ir[pre:, 0] = l; ir[pre:, 1] = rr
    return ir / np.sqrt((ir ** 2).sum())

def reverb(x, ir, wet=0.3):
    if x.ndim == 1:
        x = stereo(x)
    out = np.zeros((len(x) + len(ir) - 1, 2))
    for c in range(2):
        out[:, c] = signal.fftconvolve(x[:, c], ir[:, c])
    out[:len(x)] = out[:len(x)] * wet + x * (1 - wet) * 1.0
    out[len(x):] *= wet
    return out

HALL = make_ir(4.5, 1.1, 5000, 1)
ROOM = make_ir(1.2, 0.25, 7000, 2)
CATH = make_ir(6.0, 1.8, 3500, 3)

# ------------------------------------------------------------------ instruments
def hammer(big=1.0, seed=0):
    r = np.random.default_rng(seed)
    d = 3.0
    t = tt(d)
    x = np.zeros(len(t))
    for f, a, dc in ((312, 1.0, 1.6), (745, 0.7, 1.1), (1291, 0.55, 0.8), (2013, 0.4, 0.6), (2877, 0.3, 0.45), (3961, 0.25, 0.3), (5230, 0.15, 0.2)):
        f *= r.uniform(0.985, 1.015)
        x += a * np.sin(2 * np.pi * f * t + r.random() * 6) * np.exp(-t / dc)
    x *= 0.35
    click = hp(noise(d) * expenv(d, 0.004), 1500) * 1.2
    thud_f = 85 * np.exp(-t / 0.08) + 45
    thud = np.sin(2 * np.pi * np.cumsum(thud_f) / SR) * expenv(d, 0.28) * 1.4
    body = lp(noise(d) * expenv(d, 0.06), 400) * 1.2
    out = x + click + thud + body
    if big > 1:
        sub_f = 60 * np.exp(-t / 0.4) + 28
        out += np.sin(2 * np.pi * np.cumsum(sub_f) / SR) * expenv(d, 0.9, 0.003) * 1.6 * (big - 1)
        out += lp(noise(d) * expenv(d, 0.5), 180) * 1.5 * (big - 1)
    return np.tanh(out * 1.3)

def boom(d=3.0, f0=70, f1=26, dec=1.0, g=1.0):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * expenv(d, dec, 0.004)
    s += lp(noise(d) * expenv(d, dec * 0.6, 0.002), 150) * 0.8
    return np.tanh(s * 1.5 * g)

def shaped_noise(d, f_from, f_to, bw=0.6, curve=1.0, env=None):
    n = noise(d)
    f, tseg, Z = signal.stft(n, SR, nperseg=1024)
    tn = np.clip(tseg / d, 0, 1) ** curve
    fc = f_from * (f_to / f_from) ** tn
    lf = np.log2(np.maximum(f, 1))[:, None]
    g = np.exp(-((lf - np.log2(fc)[None, :]) / bw) ** 2)
    _, y = signal.istft(Z * g, SR, nperseg=1024)
    y = y[:int(d * SR)]
    y /= np.abs(y).max() + 1e-9
    if env is not None:
        y *= env[:len(y)]
    return y

def whoosh(d=0.6, up=True):
    e = np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 2
    return shaped_noise(d, 300 if up else 3000, 3000 if up else 300, 0.8, 1.0, e)

def riser(d=1.5):
    t = tt(d)
    e = (t / d) ** 2.5
    n = shaped_noise(d, 400, 8000, 0.7, 2.0, e)
    f = 80 * (16 ** ((t / d) ** 2))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * e * 0.4
    return n + s

def reverse_swell(d=1.2):
    x = hp(noise(d), 2000) * expenv(d, 0.5)
    x = reverb(x, HALL, 0.9)[:int(d * SR)]
    return x[::-1]

def taiko(f0=110, d=1.2, g=1.0):
    t = tt(d)
    f = 48 + (f0 - 48) * np.exp(-t / 0.05)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * expenv(d, 0.35, 0.001)
    s += lp(noise(d) * expenv(d, 0.03), 900) * 0.8
    return np.tanh(s * 1.6 * g)

def snare(d=0.6):
    return hp(noise(d) * expenv(d, 0.12, 0.001), 800) * 0.8 + np.sin(2 * np.pi * 190 * tt(d)) * expenv(d, 0.06) * 0.6

def cymbal(d=2.0):
    return hp(noise(d), 5000) * expenv(d, 0.6, 0.002) * 0.5

def thunder(d=3.0, seed=0):
    r = np.random.default_rng(seed)
    crack = hp(noise(0.3) * expenv(0.3, 0.05, 0.001), 1200) * 1.5
    t = tt(d)
    rum = lp(noise(d), 220) * np.minimum(1, t / 0.1) * np.exp(-t / 1.1) * (1 + 0.6 * np.sin(t * 13) * np.sin(t * 5.3))
    out = rum * 2.2
    out[:len(crack)] += crack
    for _ in range(12):
        i = int(r.uniform(0.02, 0.8) * SR)
        c = hp(noise(0.05) * expenv(0.05, 0.01), 800) * r.uniform(0.2, 0.8)
        out[i:i + len(c)] += c
    return np.tanh(out)

def pad(freqs, d, voices=5, cutoff=1800, att=0.8, rel=1.0, det=0.12):
    out = np.zeros(int(d * SR))
    for f in freqs:
        for v in range(voices):
            fd = f * 2 ** (r_(-det, det) / 12)
            out += saw(fd, d, rng.random())
    out = lp(out, cutoff, 2) / (len(freqs) * voices) ** 0.5
    return out * adsr(d, att, rel)

def r_(a, b):
    return rng.uniform(a, b)

def choir(freqs, d, att=0.6, rel=1.0, vowel="a"):
    t = tt(d)
    out = np.zeros(len(t))
    form = {"a": [(700, 1.0), (1220, 0.5), (2600, 0.25)], "o": [(450, 1.0), (800, 0.6), (2830, 0.15)]}[vowel]
    for f in freqs:
        for v in range(4):
            vib = 1 + 0.006 * np.sin(2 * np.pi * r_(4.5, 6) * t + r_(0, 6))
            src = saw(f * vib * 2 ** (r_(-0.1, 0.1) / 12), d)
            y = sum(bp(src, fc * 0.85, fc * 1.15) * a for fc, a in form)
            out += y
    out /= (len(freqs) * 4) ** 0.5
    return out * adsr(d, att, rel) * 2.5

def braam(d=2.5, root=32.7):
    t = tt(d)
    x = sum(saw(root * m * 2 ** (r_(-0.08, 0.08) / 12), d) for m in (1, 1, 2, 2, 3, 4))
    cut = 150 + 1800 * np.minimum(1, t / 0.5) * np.exp(-t / 1.4)
    f, ts, Z = signal.stft(x, SR, nperseg=2048)
    c = np.interp(ts, t, cut)
    g = 1 / (1 + (f[:, None] / c[None, :]) ** 4)
    _, y = signal.istft(Z * g, SR, nperseg=2048)
    y = y[:len(t)] * adsr(d, 0.05, 0.8)
    return np.tanh(y * 1.4)

def strings_ostinato(notes, d, step):
    out = np.zeros(int(d * SR))
    n_steps = int(d / step)
    for i in range(n_steps):
        f = notes[i % len(notes)]
        nd = step * 0.9
        s = sum(saw(f * 2 ** (r_(-0.08, 0.08) / 12), nd) for _ in range(4)) / 2
        s = lp(s, 2500, 2) * adsr(nd, 0.005, 0.05) * (1.0 if i % 4 == 0 else 0.7)
        j = int(i * step * SR)
        out[j:j + len(s)] += s
    return out

def growl(d=1.0):
    t = tt(d)
    f0 = 85 + 40 * np.sin(np.pi * t / d) + 12 * lp(noise(d), 30) * 10
    src = saw(f0, d) + 0.6 * hp(noise(d), 300) * 0.3
    am = 1 + 0.5 * np.sin(2 * np.pi * 27 * t)
    y = sum(bp(src * am, fc * 0.8, fc * 1.2) * a for fc, a in ((400, 1.0), (900, 0.7), (2200, 0.35)))
    y *= np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6
    return np.tanh(y * 3)

def creak(d=1.0, seed=3):
    r = np.random.default_rng(seed)
    x = np.zeros(int(d * SR))
    tpos = 0.0
    while tpos < d - 0.01:
        i = int(tpos * SR); x[i] = r.uniform(0.5, 1)
        tpos += r.uniform(0.006, 0.03)
    y = bp(x, 500, 1500) * 4 + bp(x, 2200, 3200) * 1.5
    return y * np.sin(np.pi * tt(d) / d)

def ping(f=1760, d=1.5):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * 0.6 + np.sin(2 * np.pi * f * 1.5 * t) * 0.3 + np.sin(2 * np.pi * f * 2.76 * t) * 0.15) * expenv(d, 0.35)

def glass(d=0.8, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros(int(d * SR))
    for _ in range(80):
        i = int(r.uniform(0, d * 0.7) ** 1.6 / (d * 0.7) ** 0.6 * SR)
        nd = r.uniform(0.01, 0.08)
        f = r.uniform(2500, 9000)
        s = np.sin(2 * np.pi * f * tt(nd)) * expenv(nd, nd / 3) * r.uniform(0.1, 0.5)
        out[i:i + len(s)] += s[:len(out) - i]
    out += hp(noise(d) * expenv(d, 0.05, 0.001), 3000) * 0.8
    return out

def crumble(d=1.0, seed=4):
    r = np.random.default_rng(seed)
    out = np.zeros(int(d * SR))
    for _ in range(300):
        i = int(r.uniform(0, d - 0.03) * SR)
        nd = r.uniform(0.004, 0.02)
        c = bp(noise(nd), 300, 4000) * expenv(nd, nd / 3) * r.uniform(0.2, 1)
        out[i:i + len(c)] += c
    # digital bitcrush sweep
    t = tt(d)
    f = 1200 * np.exp(-t / 0.4) + 80
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15 * np.exp(-t / 0.6)
    return out + sq

def heartbeat():
    d = 0.6
    a = taiko(70, d, 0.7)
    out = np.zeros(int(0.9 * SR)); out[:len(a)] += a
    j = int(0.24 * SR); out[j:j + len(a)] += a * 0.7
    return lp(out, 200)

def drone(d, f=41.2):
    t = tt(d)
    x = saw(f, d) + saw(f * 1.006, d) + saw(f * 1.5, d) * 0.5 + saw(f * 2.003, d) * 0.4
    x = lp(x, 260, 2)
    x *= 1 + 0.2 * np.sin(2 * np.pi * 0.25 * t)
    return x * 0.5

def tape_stop(x, i0, d):
    """apply tape stop starting at sample i0, length d seconds; silence after."""
    n = int(d * SR)
    rate = np.linspace(1, 0, n) ** 1.5
    pos = i0 + np.cumsum(rate)
    out = x.copy()
    for c in range(x.shape[1]):
        out[i0:i0 + n, c] = np.interp(pos, np.arange(len(x)), x[:, c]) * np.linspace(1, 0.3, n)
    out[i0 + n:] = 0
    return out

def load_vo(name):
    x, sr = sf.read(os.path.join(VO, name + ".wav"))
    if x.ndim > 1:
        x = x.mean(1)
    a = np.abs(x)
    th = a.max() * 0.03
    nz = np.nonzero(a > th)[0]
    x = x[max(0, nz[0] - int(0.03 * SR)):nz[-1] + int(0.08 * SR)]
    return x / np.abs(x).max()

# ------------------------------------------------------------------ build
def build():
    music = Bus(); sfx = Bus(); vo = Bus()
    # ---- hook
    for i, th in enumerate((0.10, 0.60, 1.10)):
        h = hammer(1.0 + (0.9 if i == 2 else 0.25 * i), seed=i)
        sfx.put(reverb(h, HALL, 0.35), th, [0.6, 0.75, 1.0][i])
    sfx.put(boom(3.0, 80, 24, 1.2), 1.10, 0.9)
    sfx.put(reverb(glass(0.9, 1), ROOM, 0.3), 1.10, 0.5)
    sfx.put(whoosh(0.5), 1.12, 0.35, width=12)
    sfx.put(reverse_swell(0.6), 0.5 - 0.0, 0.0)
    music.put(drone(5.5), 0.0, 0.55, width=8)
    music.put(reverb(choir([130.8, 155.6, 196.0], 1.3, 0.2, 1.0, "o"), CATH, 0.5), 1.15, 0.35)
    # ---- fly into helmet
    sfx.put(whoosh(0.6, True) + riser(0.6) * 0.5, 2.15, 0.6, width=10)
    sfx.put(reverse_swell(0.55), 2.2, 0.35)
    # ---- vista swell
    sfx.put(boom(3, 60, 30, 1.4), 2.75, 0.8)
    music.put(reverb(pad([65.4, 98.0, 130.8, 155.6, 196.0], 3.0, 6, 2200, 0.25, 0.3), HALL, 0.4), 2.75, 0.55, width=10)
    music.put(reverb(choir([261.6, 311.1, 392.0], 2.9, 0.5, 0.3), CATH, 0.5), 2.75, 0.45)
    for tb in (2.75, 3.6, 4.35, 4.95):
        music.put(reverb(taiko(105, 1.2, 1.0), HALL, 0.35), tb, 0.65)
    music.put(braam(2.0, 32.7), 3.0, 0.35)
    sfx.put(thunder(3.0, 1), 3.35, 0.7, width=15)
    sfx.put(thunder(2.5, 2), 4.55, 0.55, pan=0.4, width=15)
    sfx.put(growl(0.9) * 0.6, 3.9, 0.15, pan=-0.5)
    sfx.put(hp(noise(2.5), 3000) * expenv(2.5, 0.5) * 0.3, 5.3, 0.4)
    # ---- freeze
    music.b = tape_stop(music.b, int(5.4 * SR), 0.35)
    sfx.b[int(5.4 * SR):int(5.75 * SR)] *= np.linspace(1, 0, int(0.35 * SR))[:, None]
    sfx.b[int(5.75 * SR):] = 0
    tone = np.sin(2 * np.pi * 4186 * tt(4.6)) * 0.04 * adsr(4.6, 0.05, 1.0)
    hum = lp(saw(55, 4.6), 200) * 0.25 * adsr(4.6, 0.4, 0.5)
    sfx.put(tone + hum, 5.4, 1.0)
    sfx.put(reverb(glass(0.3, 9), ROOM, 0.4), 5.4, 0.3)
    # ---- cursor
    sfx.put(reverb(ping(2093, 1.2) * 0.4, CATH, 0.6), 5.85, 0.35)
    for i, tt_ in enumerate((6.55, 7.75, 9.05)):
        sfx.put(reverb(ping(1760 * [1, 0.89, 0.75][i]), CATH, 0.5), tt_, 0.45)
        sfx.put(boom(2.0, 55, 30, 0.6), tt_, 0.55)
    sfx.put(lp(noise(0.8), 400) * adsr(0.8, 0.1, 0.3) * 1.5 + whoosh(0.8) * 0.5, 6.65, 0.6)       # castle drag
    sfx.put(taiko(90, 1.0, 0.7), 7.3, 0.4)                                                       # castle set down
    sfx.put(reverb(crumble(1.0), HALL, 0.35), 7.8, 0.6)                                          # mountain delete
    sfx.put(reverb(glass(0.9, 5) * 1.3, HALL, 0.4), 9.05, 0.7)                                   # sky cracks
    sfx.put(boom(3.0, 70, 22, 1.5), 9.05, 0.9)
    music.put(reverb(pad([49.0, 51.9], 4.5, 4, 600, 1.0, 0.5), HALL, 0.4), 5.9, 0.35)
    # ---- knight turns
    music.put(reverb(pad([65.4, 69.3, 73.4], 5.2, 5, 900, 1.5, 0.3), HALL, 0.4), 9.9, 0.4)
    for i in range(4):
        sfx.put(heartbeat(), 10.0 + i * 0.85, 0.6)
    sfx.put(reverb(creak(1.1), ROOM, 0.3), 10.25, 0.5)
    sfx.put(reverb(ping(880, 2.0) * 0.5 + boom(2, 50, 30, 0.8) * 0.5, HALL, 0.4), 11.35, 0.6)
    sfx.put(np.sin(2 * np.pi * 3520 * tt(0.5)) * expenv(0.5, 0.05) * 0.1, 10.55, 1.0)            # cursor glitch out
    # ---- eye
    music.put(braam(2.4, 32.7), 13.2, 0.75)
    music.put(reverb(choir([130.8, 155.6, 185.0, 233.1], 1.9, 0.9, 0.2), CATH, 0.5), 13.1, 0.55)
    sfx.put(riser(1.6), 13.4, 0.55, width=10)
    sfx.put(reverse_swell(0.9), 14.1, 0.6)
    # ---- montage 15..21
    T0, S = 15.0, 0.75
    prog = [[65.4, 98.0, 130.8, 155.6], [51.9, 77.8, 103.8, 130.8], [43.7, 65.4, 87.3, 103.8], [49.0, 73.4, 98.0, 123.5]]
    for k in range(4):
        tk = T0 + k * 1.5
        ch = prog[k]
        music.put(reverb(pad(ch + [c * 2 for c in ch[1:]], 1.55, 5, 3000, 0.02, 0.1), HALL, 0.3), tk, 0.6, width=8)
        music.put(reverb(choir([c * 2 for c in ch[1:]], 1.55, 0.05, 0.15), CATH, 0.4), tk, 0.6)
        bass = lp(saw(ch[0] / 2, 1.5) + saw(ch[0], 1.5) * 0.6, 300) * adsr(1.5, 0.01, 0.05)
        music.put(np.tanh(bass * 1.5), tk, 0.5)
        music.put(reverb(strings_ostinato([ch[1] * 2, ch[2] * 2, ch[3] * 2, ch[2] * 2], 1.5, 0.1875), ROOM, 0.25), tk, 0.35, width=6)
    for i in range(8):
        tc = T0 + i * S
        music.put(reverb(taiko(120, 1.2, 1.4), HALL, 0.3), tc, 0.9)
        music.put(reverb(snare(), HALL, 0.3), tc, 0.5)
        music.put(cymbal(1.5), tc, 0.35 if i % 2 == 0 else 0.2, width=10)
        for k in (1, 2, 3):
            music.put(taiko(160 + k * 10, 0.4, 0.6), tc + k * S / 4, 0.35 + 0.1 * (k == 3))
    sh = [T0 + i * S for i in range(8)]
    sfx.put(whoosh(0.35) * 1.2 + hp(noise(0.35) * expenv(0.35, 0.05), 4000) * 0.5, sh[0], 0.8, width=10)          # slash
    sfx.put(reverb(ping(4200, 0.6) * 0.5, ROOM, 0.3), sh[0] + 0.12, 0.3)
    sfx.put(boom(2.0, 90, 28, 0.7, 1.4), sh[1] + 0.19, 1.0)                                                     # castle explodes
    sfx.put(lp(noise(1.2), 1500) * expenv(1.2, 0.35) , sh[1] + 0.19, 0.5, width=12)
    sfx.put(growl(0.8), sh[2] + 0.05, 0.55, width=8)                                                            # dragon
    sfx.put(whoosh(0.7) * 1.2, sh[2], 0.7, width=14)
    for k in range(4):                                                                                           # army stomps
        sfx.put(taiko(80, 0.5, 0.9), sh[3] + k * 0.1875, 0.45)
    sfx.put(reverb(choir([98.0, 146.8], 0.6, 0.02, 0.2, "o"), HALL, 0.4), sh[3], 0.5)
    sfx.put(thunder(1.5, 7) * 1.2, sh[4] + 0.2, 0.9, width=10)                                                   # lightning sword
    sfx.put(hp(noise(0.5), 2000) * expenv(0.5, 0.15) * np.sin(2 * np.pi * 60 * tt(0.5)) ** 2, sh[4] + 0.21, 0.6)
    sfx.put(shaped_noise(0.8, 200, 1200, 1.0, 1.0, adsr(0.8, 0.3, 0.1)) * 1.3, sh[5], 0.7, width=12)           # dark wave
    sfx.put(lp(noise(0.8), 250) * adsr(0.8, 0.4, 0.1) * 2, sh[5], 0.6)
    sfx.put(reverb(hammer(1.0, 7) * 0.6, HALL, 0.3), sh[6] + 0.35, 0.45)                                        # knight rises
    sfx.put(creak(0.5, 9) * 0.8, sh[6], 0.4)
    sfx.put(boom(1.0, 50, 25, 0.5), sh[7], 0.9)                                                                  # eye
    sfx.put(reverse_swell(0.7) * 1.2, sh[7] + 0.05, 0.7)
    # hard silence at 21.0
    for bus in (music, sfx):
        i0 = int(21.0 * SR)
        bus.b[i0 - int(0.01 * SR):i0] *= np.linspace(1, 0, int(0.01 * SR))[:, None]
        bus.b[i0:int(25.75 * SR)] = 0
    # ---- twist
    wind = shaped_noise(3.6, 300, 600, 1.2, 1.0, adsr(3.6, 1.5, 0.4)) * 0.05
    sfx.put(wind, 21.6, 1.0, width=20)
    sfx.put(reverb(pad([65.4, 77.8], 3.0, 3, 500, 2.0, 0.6), HALL, 0.5) * 0.25, 22.0, 1.0)
    # pull back
    sfx.put(reverse_swell(0.9) * 1.3 + stereo(whoosh(0.9, False)) * 0.8, 24.45, 0.8, width=14)
    sfx.put(boom(2.5, 45, 20, 0.9), 24.65, 0.7)
    sfx.put(reverb(choir([65.4, 98.0, 155.6], 1.1, 0.3, 0.4, "o"), CATH, 0.6) * 0.5, 24.75, 0.6)
    # ---- brand
    click = sum(bp(noise(0.08), f * 0.9, f * 1.1) * expenv(0.08, 0.008, 0.0005) * a for f, a in ((2600, 1.0), (5200, 0.5), (900, 0.6)))
    click2 = click.copy()
    sfx.put(reverb(click, ROOM, 0.25), 26.0, 0.9)
    sfx.put(reverb(click2 * 0.7, ROOM, 0.25), 26.07, 0.7)
    sizzle = hp(noise(1.4), 4000) * (np.abs(lp(noise(1.4), 30)) * 6) * adsr(1.4, 0.05, 0.7) * 0.35
    sfx.put(sizzle, 26.1, 0.6, width=8)
    music.put(reverb(pad([32.7, 65.4, 98.0], 4.0, 4, 500, 0.6, 1.0), HALL, 0.4), 26.05, 0.45)
    sfx.put(boom(2.0, 60, 30, 0.8), 26.1, 0.5)
    music.put(reverb(ping(523.3, 2.0) * 0.4, CATH, 0.6), 27.1, 0.35)
    music.put(reverb(choir([130.8, 155.6, 196.0, 261.6], 1.0, 0.6, 0.1), CATH, 0.5), 28.15, 0.55)
    sfx.put(riser(0.9) * 0.6, 28.2, 0.35)
    fin = reverb(hammer(2.2, 11), CATH, 0.45)
    sfx.put(fin, 29.1, 1.0)
    sfx.put(boom(3.0, 70, 22, 1.4, 1.3), 29.1, 1.0)
    music.put(reverb(braam(1.2, 32.7), HALL, 0.3), 29.1, 0.5)
    # ---- VO
    kn = load_vo("knight")
    k2 = np.concatenate([kn, np.zeros(SR)])
    dark = reverb(k2, HALL, 0.25)
    vo.put(dark, 11.6, 0.9)
    b1 = load_vo("built"); b2 = load_vo("why")
    vo.put(reverb(np.concatenate([b1, np.zeros(SR)]), ROOM, 0.18), 21.35, 0.95)
    t2 = 23.35
    vo.put(reverb(np.concatenate([b2, np.zeros(SR)]), ROOM, 0.18), t2, 0.95)
    print("vo lengths", len(kn) / SR, len(b1) / SR, len(b2) / SR, "why ends", t2 + len(b2) / SR)
    # ---- mix with sidechain duck under VO
    env = np.abs(vo.b).max(1)
    env = lp(env, 8, 2)
    env = np.clip(env / (env.max() + 1e-9), 0, 1)
    duck = 1 - 0.55 * np.clip(env * 3, 0, 1)
    mix = music.b * 0.8 * duck[:, None] + sfx.b * 0.95 * (1 - 0.3 * np.clip(env * 3, 0, 1))[:, None] + vo.b * 1.25
    mix = mix[:N]
    # end fade
    fe = int(0.35 * SR)
    mix[-fe:] *= np.linspace(1, 0, fe)[:, None] ** 2
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.6) * 0.9
    return mix

if __name__ == "__main__":
    out = sys.argv[1]
    mix = build()
    sf.write(out, mix.astype(np.float32), SR, subtype="FLOAT")
    print("written", out)
