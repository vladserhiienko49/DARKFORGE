import numpy as np, subprocess
from scipy.signal import butter, sosfilt, fftconvolve

import sys
SR = 48000
T = float(sys.argv[1]) if len(sys.argv)>1 else 44.5
IMPACT = float(sys.argv[2]) if len(sys.argv)>2 else 39.0
K = IMPACT/39.0
N = int(SR * T)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def smooth(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1)

def saw_stack(f, n=1.0, voices=5, det=9):
    out = np.zeros(N)
    for v in range(voices):
        c = (v - (voices - 1) / 2) / ((voices - 1) / 2 or 1) * det
        ff = f * 2 ** (c / 1200)
        ph = rng.random()
        out += 2 * ((ff * t + ph) % 1) - 1
    return out / voices

def window(a, b, att, rel):
    return smooth(t, a, a + att) * (1 - smooth(t, b - rel, b))

# chord progression (MIDI): Dm  Bb  Gm  A  -> Dm at impact
chords = [
    (0.0, 12.0*K, [38, 45, 50, 53, 57]),
    (10.0*K, 22.0*K, [34, 46, 50, 53, 58]),
    (20.0*K, 32.0*K, [31, 43, 50, 53, 58]),
    (30.0*K, IMPACT+0.2, [33, 45, 49, 52, 57]),
    (39.0, 46.0, [26, 38, 45, 50, 53, 57, 62]),
]
pad = np.zeros(N)
for a, b, notes in chords:
    layer = np.zeros(N)
    for m in notes:
        layer += saw_stack(hz(m))
    layer = lp(layer, 1400 if a < 39 else 2600)
    att = 4.0 if a < 39 else 0.35
    rel = 3.5 if a < 39 else 5.0
    pad += layer * window(a, min(b, T), att*min(1,K+.2), rel) / len(notes)

# slow filter-ish swell via amplitude LFO
pad *= 0.8 + 0.2 * np.sin(2 * np.pi * t / 9.0 - 1.0)

# dark drone
drone = (np.sin(2 * np.pi * hz(26) * t) * 0.9 + np.sin(2 * np.pi * hz(38) * t) * 0.4
         + 0.15 * lp(saw_stack(hz(26), voices=3, det=5), 200))
drone *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * t)

# whispery wind / texture
wind = bp(rng.normal(0, 1, N), 300, 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 13 + 2) ** 2)

# tension riser 31 -> 39
r = smooth(t, 31*K, IMPACT) * (t < IMPACT)
sweep = 200 * (20 ** smooth(t, 31*K, IMPACT))
noise = rng.normal(0, 1, N)
riser = np.zeros(N)
blk = 4800
for i in range(0, N, blk):
    f = float(sweep[min(i, N - 1)])
    riser[i:i + blk] = bp(noise[i:i + blk + 0], f, min(f * 1.8, 20000), 1)[:len(riser[i:i + blk])]
riser *= r ** 2
gl = np.cumsum(110 * 4 ** smooth(t, 31*K, IMPACT)) / SR
tone = np.sin(2 * np.pi * gl) * r ** 2 * 0.35

# impact at 39 s
ti = np.clip(t - IMPACT, 0, None) * (t >= IMPACT)
boom = np.sin(2 * np.pi * np.cumsum(28 + 70 * np.exp(-ti * 4)) / SR) * np.exp(-ti * 0.9) * (t >= IMPACT)
crash = lp(rng.normal(0, 1, N), 5000) * np.exp(-ti * 1.6) * (t >= IMPACT) * 0.5
sub_hit = np.sin(2 * np.pi * hz(26) * t) * np.exp(-ti * 0.55) * (t >= IMPACT)

# reverb on pad/riser/crash bus
ir_n = int(SR * 3.0)
ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 2.2)
ir = lp(ir, 3500)
ir /= np.sqrt(np.sum(ir ** 2))
wet_in = pad * 1.0 + riser * 0.5 + tone * 0.4 + crash * 0.6 + wind * 0.15
wet = fftconvolve(wet_in, ir)[:N]

tension = 0.28 + 0.72 * smooth(t, 3*K, IMPACT-1) ** 1.4
mix = (pad * 0.9 + wet * 0.7) * tension + drone * 0.7 + wind * 0.08 * tension \
      + riser * 0.55 + tone * 0.6 + boom * 2.6 + sub_hit * 1.6 + crash * 1.6

# near-silent start, then rise; final fade
mix *= smooth(t, 0.4, 2.5) ** 1.3
mix *= 1 - smooth(t, T - 1.2, T)

# stereo: slight decorrelated width
dly = int(SR * 0.017)
L = mix + 0.25 * np.roll(wet, dly)
R = mix + 0.25 * np.roll(wet, -dly)
st = np.stack([L, R], 1)
st = np.tanh(st * 1.6 / np.max(np.abs(st)) * 1.6)
st /= np.max(np.abs(st)) / 0.95
raw = sys.argv[3] if len(sys.argv)>3 else '/home/user/DARKFORGE/world_awakens/output/_music_raw.wav'
import scipy.io.wavfile as wf
wf.write(raw, SR, (st * 32767).astype(np.int16))
print('ok')
