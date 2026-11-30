"""Ep.1 audio PASS 2 (3 voices, re-timed, dynamic ducking). Based on audio.py: original synth score + game SFX/ambience (own assets, upsampled) + Oleksa VO, ducked mix. run: python3 audio.py"""
import sys, json, numpy as np, soundfile as sf, scipy.signal as ss, subprocess
sys.path.insert(0, '/home/user/DARKFORGE/series/ep01')
SR = 48000; T = 90.0; N = int(SR * T)
GA = '/home/user/vladserhiienko49/embers-of-the-spire/audio'
VO_DIR = '/home/user/DARKFORGE/series/ep01/vo_en'
rng = np.random.default_rng(11)
t = np.arange(N) / SR
VO_START = {d['key']: d['start'] for d in json.load(open(VO_DIR + '/vo_en.json'))}
LEVEL = dict(n=1.45, o=1.6, k=1.0)

def lp(x, f, o=2): return ss.sosfilt(ss.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return ss.sosfilt(ss.butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return ss.sosfilt(ss.butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def sm(x, a, b): return np.clip((x - a) / (b - a), 0, 1)
def env(a, b, att, rel): return sm(t, a, a + att) * (1 - sm(t, b - rel, b))

def game(name, gain=1.0, pitch=1.0):
    import os
    path = next(p for p in (f'{GA}/sfx/{name}.wav', f'{GA}/ambient/{name}.wav', f'{GA}/music/{name}.wav') if os.path.exists(p))
    x, sr = sf.read(path, dtype='float32'); x = x.mean(1) if x.ndim > 1 else x
    n = int(len(x) * SR / (sr * pitch)); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    x = lp(x, 11000); return x * gain

def place(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(x) <= 0: return
    a = max(0, -i); b = min(len(x), N - i)
    seg = x[a:b] * gain
    buf[0, i + a:i + b] += seg * (1 - max(0, pan)); buf[1, i + a:i + b] += seg * (1 + min(0, pan))

def loop_bed(name, a, b, gain, fade=1.5):
    x = game(name); reps = int(np.ceil((b - a) * SR / len(x))) + 1
    y = np.tile(x, reps)[:int((b - a) * SR)]
    e = np.ones(len(y)); f = int(fade * SR); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
    return y * e * gain

def reverb(x, size=2.2, decay=2.6, wet=0.3, hpf=250):
    n = int(SR * size); ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * decay); ir = lp(ir, 5500); ir /= np.sqrt(np.sum(ir ** 2))
    w = ss.fftconvolve(x, ir)[:len(x)]; return x * (1 - wet) + hp(w, hpf) * wet * 1.6

# ------------------------------------------------------------------ synth building blocks
def saw_stack(f, voices=5, det=9, dur=None):
    n = N if dur is None else int(dur * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    for v in range(voices):
        c = (v - (voices - 1) / 2) / max(1, (voices - 1) / 2) * det; ff = f * 2 ** (c / 1200)
        out += 2 * ((ff * tt + rng.random()) % 1) - 1
    return out / voices

def boom(dur=3.0, f0=95, f1=26):
    n = int(dur * SR); tt = np.arange(n) / SR
    ph = np.cumsum(f1 + (f0 - f1) * np.exp(-tt * 5)) / SR
    x = np.sin(2 * np.pi * ph) * np.exp(-tt * 1.15)
    k = lp(rng.normal(0, 1, n), 2600) * np.exp(-tt * 5.0) * 0.5
    return x + k

def whoosh(dur, f0, f1, rev=False, gain=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR; nz = rng.normal(0, 1, n); out = np.zeros(n); blk = 2400
    fc = f0 * (f1 / f0) ** (tt / dur)
    for i in range(0, n, blk):
        f = float(fc[min(i, n - 1)]); out[i:i + blk] = bp(nz[i:i + blk + 0], max(60, f * 0.6), min(20000, f * 1.6), 1)[:len(out[i:i + blk])]
    e = (np.sin(np.pi * tt / dur) ** 2) if not rev else (sm(tt, 0, dur) ** 2 * (1 - sm(tt, dur * 0.96, dur)))
    return out * e * gain

def clank(vol=1.0):
    n = int(0.22 * SR); tt = np.arange(n) / SR; nz = rng.normal(0, 1, n)
    x = bp(nz, 1800, 7000, 2) * np.exp(-tt * 38) + 0.5 * np.sin(2 * np.pi * rng.uniform(1900, 3100) * tt) * np.exp(-tt * 60)
    return x * vol * 0.35

def cloth(vol=1.0, dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), 500, 3000, 1) * np.sin(np.pi * tt / dur) ** 2 * vol * 0.3

def drip():
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = rng.uniform(1100, 1900)
    return (np.sin(2 * np.pi * f * tt * (1 + 0.4 * np.exp(-tt * 40))) * np.exp(-tt * 28)) * 0.5

# ------------------------------------------------------------------ MUSIC
def score():
    M = np.zeros(N)
    def chord(notes, a, b, att, rel, lpf=1300, g=1.0, vox=False):
        nonlocal M
        lay = np.zeros(N)
        for m in notes: lay += saw_stack(hz(m), 3, 6) / len(notes) * 1.0
        lay = lp(lay, min(lpf, 1500))
        if vox:   # choir-like formant colour
            lay = (bp(lay, 650, 900, 1) * 1.2 + bp(lay, 1050, 1300, 1) * 0.8 + lay * 0.25)
        M += lay * env(a, b, att, rel) * g
    # drone through everything
    rum = lp(rng.normal(0, 1, N), 70, 3); rum /= np.abs(rum).max()
    rum *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 1.0) ** 2
    M += hp(rum, 32, 2) * env(5.0, 89.5, 3.0, 2.5) * 0.45
    # kazemats 5.9-26: Dm, Gm
    chord([38, 45, 50, 53, 57], 5.9, 21.5, 4.0, 3.0, g=0.55)
    chord([31, 43, 50, 53, 58], 15.0, 27.0, 4.0, 2.5, g=0.5)
    chord([38, 50, 57, 62, 65], 20.5, 27.0, 4.0, 1.0, lpf=2200, g=0.45, vox=True)
    # corridor 28.4-36.3 : rising tension
    chord([29, 41, 48, 53, 56], 27.0, 36.8, 2.0, 0.5, lpf=1800, g=0.6)
    chord([34, 46, 53, 58, 62], 31.0, 36.3, 3.5, 0.4, lpf=2600, g=0.5, vox=True)
    # arrival 36.3-59 : colder, open
    chord([34, 46, 50, 53, 58], 36.2, 49.0, 2.5, 3.0, g=0.38)
    chord([29, 41, 48, 53, 57], 46.0, 59.4, 3.0, 2.0, g=0.34)
    # journey 59-78 : warm heroic (Dm - Bb - F - C) building
    prog = [([38, 50, 57, 62, 65], 59.0, 64.0), ([34, 46, 53, 58, 62], 63.0, 69.0), ([41, 53, 57, 60, 65], 68.0, 73.5), ([36, 48, 55, 60, 64], 72.5, 78.3)]
    for i, (n_, a, b) in enumerate(prog):
        chord(n_, a, b, 2.2, 2.0, lpf=2300, g=0.40 + 0.07 * i, vox=(i >= 2))
    # tension 77.6-87 : cluster + tremolo
    chord([38, 39, 45, 50, 51], 77.2, 87.0, 3.5, 0.3, lpf=1700, g=0.55)
    chord([62, 63, 69], 82.0, 87.0, 2.5, 0.2, lpf=3200, g=0.28, vox=True)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 7.5 * t)
    M *= np.where((t > 78) & (t < 87), 0.7 + 0.3 * trem, 1.0)
    # soft low plucks through the journey
    for i, tt0 in enumerate(np.arange(59.5, 77.5, 3.5)):
        n = int(2.6 * SR); tt = np.arange(n) / SR; f = hz([38, 38, 34, 41, 36, 38][i % 6] - 12 + 12)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 1.6) * 0.5 + np.sin(2 * np.pi * f * 2 * tt) * np.exp(-tt * 3) * 0.15
        j = int(tt0 * SR); M[j:j + n] += x[:min(n, N - j)] * 0.5
    # reverb on pads
    M = reverb(M, 2.8, 2.0, 0.35)
    # risers
    def riser(a, b, f0, f1, g):
        nonlocal M
        n = int((b - a) * SR); tt = np.arange(n) / SR; u = tt / (b - a)
        ph = np.cumsum(f0 * (f1 / f0) ** u) / SR
        x = (np.sin(2 * np.pi * ph) * 0.5 + lp(rng.normal(0, 1, n), 4000) * 0.35) * u ** 2.2
        j = int(a * SR); M[j:j + n] += x * g
    riser(0.0, 3.4, 70, 900, 0.35); riser(21.0, 26.0, 90, 800, 0.30); riser(29.0, 36.2, 80, 1400, 0.40)
    riser(77.6, 84.7, 70, 1000, 0.40)
    # impacts
    for at, g, d in ((0.0, 1.0, 2.6), (1.2, 0.8, 2.2), (2.4, 0.9, 2.4), (26.2, 1.0, 3.2), (36.3, 0.8, 3.2), (84.8, 1.0, 3.6), (87.0, 1.1, 5.0)):
        b = boom(d); b = reverb(np.pad(b, (0, int(1.5 * SR))), 2.4, 2.2, 0.3)
        j = int(at * SR); M[j:j + len(b)] += b[:min(len(b), N - j)] * g * 0.9
    # hook: hard stop at 4.4 -> silence until 5.8
    M *= 1 - 0.85 * (sm(t, 4.0, 4.4) * (1 - sm(t, 5.5, 6.5)))
    # heartbeat of the Eye on the mountain (period of the visual pulse 2.62 s) 67.5-77
    for tt0 in np.arange(67.5, 77.0, 2.62):
        b = boom(1.2, 70, 30) * 0.45; j = int(tt0 * SR); M[j:j + len(b)] += b[:min(len(b), N - j)]
    return M

# ------------------------------------------------------------------ SFX
def walk_steps(buf, t0, t1, speed, kind, vol=0.8):
    q = 0.25
    k = 0
    while True:
        tt = t0 + (0.25 + 0.5 * k) * 1.1 / speed
        if tt >= t1: break
        nm = f'step_{kind}_{(k % 4) + 1}'
        place(buf, reverb(np.pad(game(nm, 1.0 + 0.2 * rng.random(), 0.9 + 0.2 * rng.random()), (0, 4000)), 1.0, 4.0, 0.18) * vol, tt, 1.0)
        if kind == 'stone': place(buf, clank(0.42), tt + 0.01, 1.0)
        place(buf, cloth(0.28), tt + 0.02, 1.0)
        k += 1

def sfx():
    B = np.zeros((2, N))
    # beds
    place(B, loop_bed('amb_dungeon', 5.5, 36.8, 0.7) , 5.5, 1.0)
    place(B, loop_bed('amb_fire', 6.0, 36.0, 0.35), 6.0, 1.0)
    place(B, loop_bed('amb_wind', 36.0, 78.3, 0.55, 2.0), 36.0, 1.0)
    place(B, loop_bed('amb_night', 36.0, 78.3, 0.5, 2.0), 36.0, 1.0)
    place(B, loop_bed('amb_wind', 77.0, 87.2, 0.9, 1.5), 77.0, 1.0)
    # hook
    for at in (0.0, 1.2, 2.4):
        place(B, game('sword_swing_1', 1.6, 0.8), at + 0.02, 1.0); place(B, whoosh(0.7, 3000, 300, gain=0.5), at - 0.05, 1.0)
        place(B, game('parry_ring_1', 0.8, 0.9), at + 0.05, 0.7)
    place(B, game('strange_whisper', 1.2), 3.3, 1.0); place(B, whoosh(1.0, 200, 5000, rev=True, gain=0.7), 3.6, 1.0)
    # kazemats
    for at in (5.3, 7.7, 9.9, 10.9, 11.8, 12.4, 14.9, 18.3, 23.0, 27.5):
        place(B, reverb(drip(), 2.0, 2.5, 0.5), at, 0.9, pan=rng.uniform(-0.6, 0.6))
    for at in (6.5, 7.2, 8.0, 8.9, 9.6):
        place(B, cloth(1.2, 0.5), at, 1.0); place(B, clank(1.1), at + 0.1, 0.8)
    place(B, game('torch_on', 1.0), 6.0, 0.6)
    for at in (8.2, 9.0, 9.7): place(B, cloth(1.0, 0.6), at, 0.8); place(B, clank(0.9), at + 0.15, 0.7)
    walk_steps(B, 10.4, 16.25, 1.3 / 1.2, 'stone'); walk_steps(B, 22.0, 25.2, 1.3 / 1.2, 'stone'); walk_steps(B, 28.4, 36.3, 1.3 / 1.2, 'stone')
    place(B, game('discover', 1.2), 21.5, 0.5)
    place(B, whoosh(1.2, 400, 6000, rev=True, gain=0.7), 25.0, 1.0)
    place(B, whoosh(1.6, 4000, 300, gain=0.8), 26.2, 1.0); place(B, game('parry_ring_2', 1.0, 0.8), 26.2, 0.8)
    # portal
    tp = np.arange(int(7.5 * SR)) / SR
    hum = (np.sin(2 * np.pi * (90 + 50 * tp / 7.5) * tp) * 0.25 + np.sin(2 * np.pi * (180 + 150 * tp / 7.5) * tp) * 0.12) * (tp / 7.5) ** 1.5
    place(B, hum, 29.0, 1.0)
    place(B, whoosh(1.6, 300, 8000, rev=True, gain=1.0), 34.6, 1.0); place(B, whoosh(2.2, 7000, 200, gain=0.9), 36.3, 1.0)
    # road
    walk_steps(B, 36.3, 39.2, 0.75, 'dirt', 0.9)
    place(B, game('crow_1', 0.7), 40.2, 0.35, pan=0.5); place(B, game('owl_1', 0.7), 62.9, 0.25, pan=-0.5)
    place(B, game('distant_bell', 0.8), 44.0, 0.6)
    for at in (42.0, 44.6, 47.0, 51.9): place(B, reverb(cloth(0.8, 0.4), 0.6, 4, 0.1), at, 1.0)
    place(B, game('quest_accept', 1.3), 58.9, 0.8)
    # cuts (sub thump + air)
    for at in (41.8, 45.4, 48.8, 50.5, 56.2, 58.4):
        place(B, boom(0.7, 60, 38) * 0.55, at, 1.0); place(B, whoosh(0.4, 2500, 600, gain=0.3), at - 0.12, 1.0)
    place(B, game('wolf_howl', 0.8), 79.0, 0.4, pan=0.6)
    # lamps die
    lamps = [-10.5, -7.0, -3.5, 0.0, 10.0, 13.5, 17.0, 20.5, 24.0, 27.5, 31.0, 34.5]
    for tag in lamps + [5.0]:
        td = 61.6 if tag == 5.0 else (60.4 + max(0.0, (tag - 7.0 - 1.6)) / 1.3 if tag > 1.0 else 60.0 + abs(tag) * 0.18)
        place(B, reverb(np.pad(game('torch_off', 1.1, 0.85), (0, 2000)), 1.0, 3.0, 0.2), td + 0.1, 0.55, pan=float(np.clip((tag - 12) / 25, -1, 1)))
    walk_steps(B, 60.4, 77.6, 1.3 / 1.2, 'dirt', 0.75)
    # mountain eye
    place(B, game('far_horn', 1.1, 0.8), 66.4, 0.6)
    place(B, whoosh(1.2, 600, 5000, gain=0.7), 76.9, 1.0)
    # cemetery
    walk_steps(B, 77.6, 83.1, 1.0 / 1.2, 'dirt', 0.8)
    place(B, game('strange_scrape', 1.0), 79.6, 0.7); place(B, game('wraith_growl_1', 1.4, 0.8), 82.9, 0.8); place(B, game('strange_whisper', 1.2), 78.8, 0.6)
    place(B, game('sword_swing_2', 1.8, 0.7), 83.3, 0.9); place(B, clank(1.5), 83.4, 1.0); place(B, game('parry_ring_1', 1.0, 0.7), 83.55, 0.6)
    place(B, game('wraith_growl_2', 1.8, 0.7), 84.8, 1.0); place(B, game('wraith_growl_1', 1.8, 0.62), 86.0, 0.9)
    place(B, reverb(np.pad(game('wraith_death', 1.2, 0.6), (0, SR)), 3, 2, 0.5), 86.6, 0.8)
    place(B, whoosh(0.5, 5000, 300, gain=0.9), 86.6, 1.0)
    # doors / stone / gate
    n = int(2.4 * SR); tt = np.arange(n) / SR
    grind = lp(rng.normal(0, 1, n), 420, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * tt)) ** 1.5 * np.sin(np.pi * tt / 2.4) ** 1.2
    place(B, reverb(grind * 0.9, 2.0, 2.5, 0.35), 26.5, 1.0)
    place(B, boom(1.4, 70, 30) * 0.7, 28.5, 1.0)
    place(B, reverb(grind * 0.6, 1.5, 3.0, 0.3), 8.9, 0.5)
    return B

def lines():
    out = []
    for k, st in VO_START.items():
        x, sr = sf.read(f'{VO_DIR}/{k}.wav', dtype='float32'); out.append((k, st, len(x) / sr))
    return out

def smooth_env(x, att, rel):
    y = np.zeros_like(x); c = 0.0
    a_ = 1 - np.exp(-1 / (att * SR)); r_ = 1 - np.exp(-1 / (rel * SR))
    for i in range(0, len(x), 48):
        tgt = x[i]; c += ((a_ if tgt > c else r_) * 48) * (tgt - c) if False else (tgt - c) * (1 - np.exp(-48 / SR / (att if tgt > c else rel)))
        y[i:i + 48] = c
    return y

def duck_curve():
    d = np.zeros(N)
    for k, st, du in lines():
        depth = {'n': 1.0, 'o': 0.9, 'k': 0.8}[k[0]]
        i0 = int(max(0, st - 0.3) * SR); i1 = int((st + du + 0.35) * SR)
        d[i0:i1] = np.maximum(d[i0:i1], depth)
    return np.clip(smooth_env(d, 0.12, 0.7), 0, 1)

SWELL = [(0, 1.0), (3.4, 1.0), (4.4, 0.3), (6.4, 0.8), (20.0, 0.85), (26.0, 1.05), (27.4, 0.75), (28.4, 0.8), (36.0, 1.05), (37.4, 0.7), (58.0, 0.78), (62.0, 0.9), (67.0, 0.95),
         (76.5, 1.0), (77.6, 0.8), (84.5, 1.1), (87.0, 1.15), (89.0, 0.9), (90.0, 0.7)]

def main():
    M = score(); B = sfx(); duck = duck_curve()
    G = np.interp(t, [a for a, b in SWELL], [b for a, b in SWELL])
    V = np.zeros((2, N))
    for k, st, du in lines():
        x, sr = sf.read(f'{VO_DIR}/{k}.wav', dtype='float32'); x = x.mean(1) if x.ndim > 1 else x
        fd = int(0.012 * sr); x = x.copy(); x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
        r = reverb(np.pad(x, (0, int(0.5 * SR))), 0.4, 8.0, 0.04, 300)
        pan = {'n': 0.0, 'o': -0.12, 'k': 0.12}[k[0]]
        place(V, r, st, LEVEL[k[0]] * 2.6, pan=pan)
    mus = np.stack([M, np.roll(M, int(0.012 * SR))]); mus = np.stack([hp(mus[0], 40), hp(mus[1], 40)])
    mus *= (G * (1 - 0.45 * duck))[None, :]
    sfxb = B * (1 - 0.4 * duck)[None, :]
    mix = V + mus * 1.7 + sfxb * 0.62
    peak = np.max(np.abs(mix)); mix = np.tanh(mix / peak * 1.4) / np.tanh(1.4) * 0.95
    sf.write('/home/user/DARKFORGE/series/ep01/mixEN_raw.wav', mix.T.astype(np.float32), SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/home/user/DARKFORGE/series/ep01/mixEN_raw.wav', '-af',
                    'loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:st=0:d=0.05,afade=t=out:st=88.6:d=1.4',
                    '/home/user/DARKFORGE/series/ep01/mixEN.wav'], check=True)
    sf.write('/home/user/DARKFORGE/series/ep01/stemEN_vo.wav', V.T.astype(np.float32), SR)
    sf.write('/home/user/DARKFORGE/series/ep01/stemEN_music.wav', mus.T.astype(np.float32), SR)
    sf.write('/home/user/DARKFORGE/series/ep01/stemEN_sfx.wav', sfxb.T.astype(np.float32), SR)
    print('mixEN done')

if __name__ == '__main__':
    main()
