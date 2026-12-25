"""Увесь звук синтезовано тут (numpy/scipy) -> assets/audio/*.ogg. Сторонніх семплів немає."""
import numpy as np, os, subprocess, sys
from scipy import signal
from multiprocessing import Pool
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/audio/'); SR = 44100
rng = np.random.default_rng(1)
def T(d): return np.arange(int(d * SR)) / SR
def nz(d, s=None): return (np.random.default_rng(s) if s is not None else rng).normal(size=int(d * SR))
def flt(x, f, t='low', o=2): return signal.sosfilt(signal.butter(o, np.clip(np.array(f) / (SR / 2), 1e-4, .99), t, output='sos'), x)
def bp(x, f, q=5): b, a = signal.iirpeak(min(f / (SR / 2), .98), q); return signal.lfilter(b, a, x)
def env(d, a=.002, k=8): t = T(d); return np.minimum(t / a, 1) * np.exp(-t * k)
def pad(x, d): return np.pad(x, (0, max(0, int(d * SR) - len(x))))[:int(d * SR)]
def add(a, b, t=0): i = int(t * SR); a[i:i + len(b)] += b[:max(0, len(a) - i)]; return a
def verb(x, d=1.2, wet=.25, lo=3500, s=5):
    t = T(d); ir = np.stack([flt(np.random.default_rng(s + i).normal(size=len(t)) * np.exp(-t * 6 / d), lo) for i in range(1)])[0]; ir /= np.sqrt((ir ** 2).sum()); y = signal.fftconvolve(x, ir); y[:len(x)] += x * (1 / wet); return y * wet
def save(n, x, g=.9, loop=False, stereo=None, q=4):
    x = np.asarray(x, float); x = x - x.mean(-1, keepdims=True); x = x / (np.abs(x).max() + 1e-9) * g
    if not loop: f = min(len(x.T), int(.02 * SR)); x[..., -f:] *= np.linspace(1, 0, f)
    ch = 1 if x.ndim == 1 else 2; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), O + n + '.ogg'], input=x.T.astype(np.float32).tobytes(), check=True)
def loopify(x, f=1.): n = int(f * SR); w = np.sqrt(np.linspace(0, 1, n)); y = x[..., n:].copy(); y[..., -n:] = y[..., -n:] * w[::-1] + x[..., :n] * w; return y
def shot(n, crack, body, boom, dec, tail, mech=.35, drive=3, seed=0):
    d = 1.6; y = nz(d, seed) * np.exp(-T(d) * 160) * 1.6 * crack; y += flt(nz(d, seed + 1), [180, body], 'band') * env(d, .0006, dec) * 2.6; t = T(d); y += np.sin(2 * np.pi * (boom * t + 55 / 22 * (1 - np.exp(-t * 22)))) * env(d, .001, dec * .55) * 1.6
    y = np.tanh(y * drive) / np.tanh(drive); tl = flt(nz(d, seed + 2), 1100) * np.minimum(t / .02, 1) * np.exp(-t * tail) * 1.3; tl += flt(nz(d, seed + 3), [300, 900], 'band') * np.exp(-((t - .19) / .05) ** 2) * .35; y = y + tl * .55
    for tt, f in ((.045, 2700), (.075, 3500)): add(y, bp(nz(.05, seed + 4), f, 8) * env(.05, .0005, 90) * 3, tt) if mech else 0
    save(n, np.tanh(y * 1.3), .95)
def metal(fs, d=.12, k=45, s=0, nb=.6): t = T(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * k * (1 + i * .3)) for i, f in enumerate(fs)) / len(fs) + flt(nz(d, s), [1500, 7000], 'band') * np.exp(-t * k * 2.2) * nb
def seq(d, *ev):
    y = np.zeros(int(d * SR))
    for t, x, g in ev: add(y, x * g, t)
    return y
def voice(n, d, f0, f1, form, rough, breath, seed, drive=3, sub=0, trem=0, vib=0, low=5200, rev=.12):
    r = np.random.default_rng(seed); t = T(d); u = t / d; ctl = lambda k: np.interp(u, np.linspace(0, 1, k), r.normal(size=k)); f = (f0 + (f1 - f0) * u ** .8) * (1 + .10 * ctl(int(6 + d * 5)) + .07 * rough * ctl(int(40 * d)) + vib * np.sin(2 * np.pi * 6.5 * t)); ph = np.cumsum(f) / SR; p = ph % 1; g = (np.exp(-p * 9) - .11) * (1 + rough * .7 * np.interp(ph, np.arange(int(ph[-1]) + 2), r.normal(size=int(ph[-1]) + 2)))
    if sub: q = (ph / 2) % 1; g += sub * (np.exp(-q * 7) - .13)
    x = g + breath * r.normal(size=len(t)) * (.35 + .65 * (p < .5)); y = 0
    for i, (a, b, w) in enumerate(form):
        cut = 24; z = np.zeros(len(t)); m = np.linspace(a, b, cut); L = len(t) // cut + 1
        for k in range(cut):   # ковзні форманти
            i0 = max(0, k * L - L // 2); i1 = min(len(t), (k + 1) * L + L // 2); s = bp(x[i0:i1], m[k], 4.5 + i); s *= signal.windows.tukey(len(s), .6) if len(s) else 1; z[i0:i1] += s
        y = y + z * w
    e = np.minimum(u / .08, 1) * np.minimum((1 - u) / .35, 1) ** 1.2; y = y * e * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * 21 * t)));  y = np.tanh(y / (np.abs(y).max() + 1e-9) * drive); return verb(flt(y, low), .5, rev, 2600)[:int((d + .25) * SR)]
A = [(520, 800, 1), (1050, 1250, .8), (2500, 2600, .35)]; U = [(330, 260, 1), (800, 650, .7), (2300, 2200, .2)]; E = [(450, 650, 1), (1700, 1500, .8), (2700, 2900, .5)]
def zv(n, p, ro, br, sub, k=1., dr=3, lo=5200, ds=1.):
    sc = lambda F: [(a * k, b * k, w) for a, b, w in F]; s = abs(hash(n)) % 999 if False else sum(map(ord, n))
    save(f'{n}_idle1', voice(n, 1.7 * ds, p, p * .8, sc(U), ro, br, s, dr, sub, .25, low=lo), .7); save(f'{n}_idle2', voice(n, 1.3 * ds, p * .85, p * 1.05, sc(A), ro, br * 1.3, s + 1, dr, sub, .4, low=lo), .7); save(f'{n}_alert', voice(n, 1.2 * ds, p * 1.2, p * 1.7, sc(A), ro * 1.2, br, s + 2, dr * 1.6, sub, .2, low=lo), .95); save(f'{n}_attack', voice(n, .6 * ds, p * 1.5, p * 1.1, sc(E), ro * 1.3, br, s + 3, dr * 1.8, sub, low=lo), .95); save(f'{n}_pain', voice(n, .38 * ds, p * 1.7, p * 1.2, sc(E), ro, br, s + 4, dr * 1.5, sub, low=lo), .85); save(f'{n}_die', voice(n, 1.4 * ds, p * 1.5, p * .55, sc(A), ro * 1.4, br * 1.5, s + 5, dr, sub, .3, low=lo), .9)
def j_guns1(): shot('shot_ak74', 1, 3600, 74, 26, 5.5, seed=10); shot('shot_m4a1', 1.3, 4800, 88, 32, 6, seed=20); shot('shot_mp5', .8, 3400, 105, 42, 8, seed=30); shot('shot_glock17', 1.1, 4200, 118, 44, 8, seed=40)
def j_guns2(): shot('shot_shotgun', .9, 2300, 52, 13, 3.8, 0, 4, 50); shot('shot_sniper', 1.6, 3000, 46, 10, 2.4, 0, 5, 60); shot('shot_lmg', 1.1, 3000, 64, 24, 5, seed=70); shot('shot_turret', 1.1, 5200, 100, 36, 7, seed=80)
def j_mech():
    c = lambda s, *f: metal(f, .12, 55, s); save('mag_out', seq(.4, (0, c(1, 1900, 3100), .7), (.06, flt(nz(.14, 3), [900, 3500], 'band') * env(.14, .03, 20), .5), (.17, c(2, 900, 1500), .5)), .6); save('mag_in', seq(.4, (0, flt(nz(.08, 4), [800, 3000], 'band') * env(.08, .02, 30), .5), (.08, c(3, 700, 1250, 2600), 1), (.115, c(4, 2100, 3900), .8)), .75); save('bolt', seq(.45, (0, c(5, 1300, 2800, 4100), .8), (.05, flt(nz(.09, 6), [1500, 5000], 'band') * env(.09, .02, 25), .5), (.17, c(7, 900, 2100, 3300), 1.2)), .8); save('pump', seq(.55, (0, c(8, 600, 1500), 1), (.03, flt(nz(.12, 9), [700, 3500], 'band') * env(.12, .03, 18), .8), (.24, c(10, 500, 1300, 2900), 1.3)), .85); save('shell_in', seq(.25, (0, c(11, 1500, 2300), .5), (.07, c(12, 800, 1700), 1)), .6); save('dry', c(13, 2300, 4100), .5); save('equip', seq(.4, (0, flt(nz(.25, 14), [400, 2500], 'band') * env(.25, .06, 14), .6), (.16, c(15, 1100, 2400), .6)), .55); save('ads', flt(nz(.14, 16), [600, 2600], 'band') * env(.14, .04, 25), .25)
    for i in range(3): save(f'casing{i}', seq(.6, *[(t, metal((4200 + i * 400, 6100, 8300), .15, 40, 20 + i, .1), g) for t, g in ((0, 1), (.13 + i * .02, .6), (.21 + i * .03, .35), (.27 + i * .03, .2))]), .3)
def j_hits():
    for i in range(3): save(f'hit_flesh{i}', flt(nz(.22, i), 900 + 300 * i) * env(.22, .001, 30) + np.sin(2 * np.pi * 95 * T(.22)) * env(.22, .001, 26) * .5 + flt(nz(.22, i + 9), [1200, 3200], 'band') * np.exp(-((T(.22) - .035) / .02) ** 2) * .5, .7); save(f'hit_stone{i}', flt(nz(.25, 20 + i), [700, 6000], 'band') * env(.25, .0006, 38) + bp(nz(.25, 30 + i), 2500 + 600 * i, 12) * env(.25, .001, 24) * 2, .55); save(f'hit_metal{i}', metal((1300 + 260 * i, 2750 + 170 * i, 4900), .4, 14, 40 + i, .8), .5)
    save('headshot', seq(.35, (0, flt(nz(.1, 50), 2500) * env(.1, .0005, 50), 1.2), (.01, metal((640, 1180), .3, 22, 51, .1), .5), (.05, flt(nz(.25, 52), [500, 2500], 'band') * env(.25, .02, 18), .7)), .9); save('dismember', seq(.6, (0, flt(nz(.12, 53), [900, 5000], 'band') * env(.12, .0005, 45), 1.2), (.03, flt(nz(.45, 54), 1300) * env(.45, .01, 10) * (1 + np.sin(T(.45) * 160)) * .6, 1)), .9)
    for i in range(4): save(f'step{i}', flt(nz(.2, 60 + i), [120, 1500 + 200 * i], 'band') * env(.2, .004, 32) + flt(nz(.2, 70 + i), [2500, 7000], 'band') * env(.2, .012, 40) * .22, .5); save(f'step_heavy{i}', flt(nz(.6, 80 + i), 170) * env(.6, .004, 9) * 3 + flt(nz(.6, 90 + i), 900) * env(.6, .002, 18) * .4, .9)
    save('land', flt(nz(.3, 100), 700) * env(.3, .002, 20), .6); save('melee', flt(nz(.25, 101), [500, 3000], 'band') * np.exp(-((T(.25) - .09) / .05) ** 2), .5)
def j_voice1(): zv('infected', 92, 1., .30, .4); zv('infectedf', 175, 1., .35, .5, 1.15); zv('runner', 210, 1.5, .45, .7, 1.2, 5, 7000, .8)
def j_voice2(): zv('brute', 48, 1.1, .25, .8, .72, 4, 3200, 1.3); zv('stalker', 130, 2.2, .8, .9, 1.35, 4, 8000, .9); zv('titan', 30, 1.2, .3, 1, .55, 6, 2400, 1.8); zv('subject_x', 74, 1.8, .4, 1, 1., 6, 6000, 1.2)
def j_player():
    F = [(560, 480, 1), (1150, 1050, .6), (2500, 2400, .2)]
    for i in range(3): save(f'hurt{i}', voice('h', .28, 150 - i * 12, 105, F, .4, .22, 200 + i, 2, rev=.05), .7)
    save('player_die', voice('d', 1.1, 150, 70, F, .6, .4, 210, 2), .85); t = T(.9); save('heartbeat', np.sin(2 * np.pi * 48 * t) * (np.exp(-((t - .08) / .05) ** 2) + .7 * np.exp(-((t - .33) / .05) ** 2)), .9); save('heal', seq(.9, (0, flt(nz(.4, 3), [1500, 6000], 'band') * env(.4, .1, 7), .5), (.45, metal((900, 1700), .1, 50, 4), .6), (.55, flt(nz(.3, 5), [600, 2000], 'band') * env(.3, .05, 12), .5)), .5); save('radio', seq(.6, (0, flt(nz(.12, 6), [900, 3000], 'band'), .4), (.12, np.sin(2 * np.pi * 1250 * T(.09)), .5), (.3, flt(nz(.25, 7), [900, 3000], 'band') * env(.25, .01, 8), .5)), .35)
def j_world():
    d = 3.2; t = T(d); y = np.tanh((flt(nz(d, 1), 420) * env(d, .002, 3.2) * 5 + nz(d, 2) * np.exp(-t * 40) + np.sin(2 * np.pi * (34 * t + 6 * (1 - np.exp(-t * 9)))) * env(d, .001, 3) * 1.5) * 1.6) + flt(nz(d, 3), [500, 3000], 'band') * env(d, .1, 2.4) * .25; save('explosion', y, .98); t = T(9); f = 330 + 260 * (.5 - .5 * np.cos(2 * np.pi * t / 4.5)); ph = np.cumsum(f) / SR; save('siren', verb(flt(signal.sawtooth(2 * np.pi * ph) + .5 * signal.sawtooth(2 * np.pi * ph * 1.01), [300, 2200], 'band'), 2.5, .35, 1800), .7)
    t = T(1.6); save('power_off', np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 2)) / SR * 1.) * np.exp(-t * 1.5) + signal.sawtooth(2 * np.pi * np.cumsum(240 * np.exp(-t * 2.2)) / SR) * np.exp(-t * 2.5) * .4 + flt(nz(1.6, 4), [2000, 6000], 'band') * env(1.6, .001, 25), .8); save('power_on', seq(1.4, (0, metal((400, 900), .3, 16, 5), 1), (.1, np.sin(2 * np.pi * np.cumsum(50 + 70 * np.minimum(T(1.2), .7)) / SR) * np.minimum(T(1.2) * 3, 1) * .5, 1)), .7); t = T(2); save('generator', loopify(sum(np.sin(2 * np.pi * 42 * k * T(3) + k) / k for k in range(1, 9)) * (1 + .3 * np.sin(2 * np.pi * 21 * T(3))) + flt(nz(3, 6), 600) * 1.5), .5, True); t = T(3); save('heli', loopify((flt(nz(3, 7), 700) * 2 + np.sin(2 * np.pi * 88 * t) * .4) * (.15 + np.exp(-((t * 11) % 1) * 6))), .8, True); t = T(1.5); save('alarm', loopify(np.concatenate([signal.square(2 * np.pi * 620 * T(.5)) * .5, np.zeros(SR // 4), signal.square(2 * np.pi * 620 * T(.5)) * .5, np.zeros(SR // 4), np.zeros(SR // 4)]), .05), .35, True); save('door', seq(1.2, (0, flt(nz(1., 8), [80, 700], 'band') * env(1., .2, 3), 1), (.85, metal((190, 420, 800), .3, 14, 9), 1.2)), .8); save('charge', loopify(sum(np.sin(2 * np.pi * f * T(2.5)) for f in (180, 271, 362)) * (.6 + .4 * np.sin(2 * np.pi * 9 * T(2.5))) + flt(nz(2.5, 10), [2000, 6000], 'band') * .3, .5), .5, True)
def j_ui():
    b = lambda f, d=.06, k=60: np.sin(2 * np.pi * f * T(d)) * env(d, .002, k); save('ui_hover', b(1500, .04, 90) + flt(nz(.04, 1), [3000, 8000], 'band') * env(.04, .001, 120) * .4, .18); save('ui_click', seq(.16, (0, metal((1200, 2600), .08, 70, 2, .5), 1), (.03, b(520, .1, 40), .6)), .45); save('ui_back', seq(.16, (0, b(620), .7), (.05, b(420), .8)), .35); save('ui_buy', seq(.6, (0, metal((800, 2100), .1, 50, 3), 1), (.1, b(660, .2, 14), .5), (.2, b(990, .35, 9), .5)), .5); save('ui_deny', seq(.3, (0, signal.square(2 * np.pi * 160 * T(.1)) * .4, 1), (.14, signal.square(2 * np.pi * 130 * T(.13)) * .4, 1)), .35); save('loot', seq(.4, (0, flt(nz(.15, 4), [800, 4000], 'band') * env(.15, .03, 25), .7), (.09, b(880, .2, 18), .4), (.15, b(1320, .22, 16), .4)), .4); save('objective', seq(1.4, *[(i * .14, np.sin(2 * np.pi * f * T(1.)) * env(1., .01, 4), .6) for i, f in enumerate((392, 523, 659))]), .5); save('hitmark', b(2600, .03, 130) + b(1700, .03, 130), .3); save('killmark', seq(.12, (0, b(1300, .05, 60), 1), (.04, b(700, .07, 50), 1)), .4)
def pink(d, s, lo, hi): 
    r = np.random.default_rng(s); return flt(r.normal(size=int(d * SR)), [lo, hi], 'band')
def slow(d, s, n): return np.interp(np.linspace(0, 1, int(d * SR)), np.linspace(0, 1, n), np.random.default_rng(s).random(n))
def wind(d, s, lo=90, hi=500): return np.stack([pink(d, s + i, lo, hi) * (.2 + slow(d, s + 5 + i, 14) ** 2) + pink(d, s + 9 + i, 900, 1500) * slow(d, s + 5 + i, 14) ** 4 * .4 for i in (0, 1)])
def amb(n, y, evs, wet=.4, g=.55):
    for t, x, gn in evs: 
        v = verb(x, 3, wet, 1500); p = np.random.default_rng(int(t * 10)).random(); i = int(t * SR); m = min(len(v), y.shape[1] - i); y[0, i:i + m] += v[:m] * gn * p; y[1, i:i + m] += v[:m] * gn * (1 - p)
    save(n, loopify(y, 3), g, True, q=3)
def j_amb1():
    sh = lambda s: flt(nz(.4, s), 500) * env(.4, .002, 9); amb('amb_city', wind(33, 1) * 1.4, [(4, np.tile(np.pad(sh(1), (0, 1000)), 3), .5), (11, voice('x', 1.6, 90, 70, U, 1, .4, 5), .10), (17, sh(2), .9), (23, voice('x', 1.4, 210, 260, A, 1.4, .4, 6), .07), (27, metal((210, 380), .8, 5, 3), .3)]); amb('amb_industrial', wind(33, 20, 50, 260) + np.sin(2 * np.pi * 50 * T(33)) * .05, [(3, metal((130, 287, 512), 1.6, 3, 1), .6), (9, metal((210, 344, 671), 1.2, 4, 2), .5), (15, flt(nz(1.5, 3), [300, 800], 'band') * env(1.5, .3, 2), .5), (21, metal((97, 230, 410), 2., 2.5, 4), .7), (26, metal((330, 520), .8, 6, 5), .4)])
def j_amb2():
    dr = lambda f: np.sin(2 * np.pi * (f * T(.12) + 60 * T(.12) ** 2)) * env(.12, .001, 45); amb('amb_metro', wind(33, 40, 40, 200) * 1.2, [(1 + i * 1.9 + (i * 7 % 5) * .2, dr(900 + (i * 137) % 500), .35) for i in range(15)] + [(8, flt(nz(5, 1), 130) * np.sin(np.pi * T(5) / 5) * 3, .6), (20, voice('x', 1.8, 120, 90, U, 2, .7, 9), .08)], .6); h = sum(np.sin(2 * np.pi * 50 * k * T(33) + k) / k ** 1.3 for k in (1, 2, 3, 5, 7)) * .12; y = wind(33, 60, 60, 300) * .4; y[0] += h; y[1] += h * .9; amb('amb_lab', y, [(5, np.sin(2 * np.pi * 1000 * T(.12)), .06), (13, metal((700, 1130), .5, 9, 1), .15), (19, voice('x', 1.5, 74, 60, A, 1.6, .5, 11), .09), (27, flt(nz(.6, 2), [3000, 7000], 'band') * env(.6, .001, 7), .10)])
def j_amb3():
    y = wind(33, 80, 60, 420) * 1.6; t = T(33); y += np.sin(2 * np.pi * 36 * t) * (.4 + .4 * np.sin(2 * np.pi * t / 4.1)) * .5; amb('amb_epicenter', y, [(4, flt(nz(3, 1), 160) * env(3, .05, 1.5) * 4, .7), (14, voice('x', 2.5, 34, 28, U, 1, .4, 13), .35), (20, flt(nz(3, 2), 200) * env(3, .02, 1.6) * 4, .6), (26, voice('x', 2., 48, 60, A, 1, .4, 14), .2)]); y = np.stack([pink(27, 100 + i, 200, 2600) * (.8 + .2 * slow(27, 104, 9)) + pink(27, 110 + i, 3000, 9000) * .5 for i in (0, 1)]); amb('amb_rain', y, [], .4, .45)
def j_music1():
    d = 51.; y = np.zeros((2, int(d * SR))); t = T(d); ch = ((55, 82.4, 110, 130.8), (49, 73.4, 98, 123.5), (43.65, 65.4, 87.3, 130.8), (41.2, 61.7, 82.4, 123.5))
    for i in range(8):
        for k, f in enumerate(ch[i % 4]): e = T(9); w = np.sin(np.pi * np.clip(e / 9, 0, 1)) ** .8; [add(y[c], flt(signal.sawtooth(2 * np.pi * f * (1 + (c - .5) * .004) * e + k) + signal.sawtooth(2 * np.pi * f * 1.004 * e), 260 + 90 * k) * w * (.5 if k else .9), i * 6) for c in (0, 1)]
    for i, (tt, f) in enumerate(((3, 220), (6, 261.6), (9, 246.9), (15, 196), (18, 220), (21, 174.6), (27, 329.6), (30, 293.7), (33, 246.9), (39, 220), (42, 207.7))): x = verb(sum(np.sin(2 * np.pi * f * m * T(3)) * np.exp(-T(3) * (1.2 + m)) / m for m in (1, 2, 3, 4)), 3.5, .5, 2500, i); [add(y[c], x * .5 * (.6 + .4 * ((i + c) % 2)), tt) for c in (0, 1)]
    for i in range(8): x = verb(flt(nz(1, i), 90) * env(1, .003, 5) * 6, 3, .4, 300); [add(y[c], x * .5, i * 6) for c in (0, 1)]
    save('music_menu', loopify(y, 3), .7, True)
def j_music2():
    bpm = 132; b = 60 / bpm; bars = 16; d = bars * 4 * b; y = np.zeros(int(d * SR)); k = np.sin(2 * np.pi * (48 * T(.4) + 7 * (1 - np.exp(-T(.4) * 30)))) * env(.4, .001, 9); sn = flt(nz(.25, 1), [400, 5000], 'band') * env(.25, .001, 16); tm = np.sin(2 * np.pi * (80 * T(.4) + 4 * (1 - np.exp(-T(.4) * 20)))) * env(.4, .002, 9); hat = flt(nz(.06, 2), 7000, 'high') * env(.06, .001, 70)
    for br in range(bars):
        for s in range(16):
            tt = (br * 16 + s) * b / 4
            if s in (0, 3, 6, 10): add(y, k * 1.1, tt)
            if s in (4, 12): add(y, sn * .7, tt)
            if s % 2 == 0: add(y, hat * .25, tt)
            if br % 4 == 3 and s > 9: add(y, tm * .8, tt)
            f = (55, 55, 58.3, 51.9)[br // 2 % 4] * (1 if s % 8 < 5 else 1.5 if s % 2 else 2); x = flt(signal.sawtooth(2 * np.pi * f * T(b / 4)) + signal.square(2 * np.pi * f / 2 * T(b / 4)), 500 + 500 * abs(np.sin(br * .8 + s * .3))) * env(b / 4, .004, 10); add(y, np.tanh(x * 2) * .42, tt)
        if br % 2 == 0: e = T(b * 8); add(y, flt(sum(signal.sawtooth(2 * np.pi * q * e) for q in ((220, 261.6), (233, 277), (207.6, 246.9), (196, 233))[br // 4 % 4]), 1400) * np.sin(np.pi * e / e[-1]) * .16, br * 4 * b)
    save('music_combat', np.tanh(y * 1.1), .75, True)
def pad(d, fs, cut, gain=1., det=.004):
    t = T(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7; return np.stack([sum(flt(signal.sawtooth(2 * np.pi * f * (1 + (c - .5) * det) * t + k) + signal.sawtooth(2 * np.pi * f * (1 + det) * t), cut + 70 * k) for k, f in enumerate(fs)) * e * gain for c in (0, 1)])
def put2(y, x, t0): i = int(t0 * SR); m = min(x.shape[-1], y.shape[1] - i); y[:, i:i + m] += x[..., :m]
def note(f, d=3.5, k=1.1): return verb(sum(np.sin(2 * np.pi * f * m * T(d)) * np.exp(-T(d) * (k + m * .8)) / m ** 1.2 for m in (1, 2, 3, 4, 5)) * np.minimum(T(d) / .008, 1), 3.6, .55, 2800, int(f))
def j_cine1():   # тривога: дрон, пульс, низькі струнні
    d = 43.; y = np.zeros((2, int(d * SR)))
    for i, fs in enumerate(((36.7, 73.4, 110, 116.5), (34.6, 69.3, 103.8, 138.6), (36.7, 73.4, 87.3, 146.8), (32.7, 65.4, 98, 155.6), (36.7, 73.4, 110, 174.6))): put2(y, pad(10.5, fs, 210 + 40 * i, .8), i * 8)
    for i in range(27): put2(y, verb(np.sin(2 * np.pi * (44 * T(.5) + 5 * (1 - np.exp(-T(.5) * 20)))) * env(.5, .002, 8) * (1.4 + .05 * i), 1.6, .35, 500, i), i * 1.5)
    for i, (t0, f) in enumerate(((4, 293.7), (9.5, 277.2), (15, 233.1), (20, 220), (26, 293.7), (31, 311.1), (35, 277.2))): put2(y, note(f) * .55, t0)
    save('music_cine', loopify(y, 3), .75, True)
def j_cine2():   # надія/втрата: повільне піаноподібне + теплі педи
    d = 51.; y = np.zeros((2, int(d * SR)))
    for i, fs in enumerate(((55, 110, 164.8, 220), (43.65, 87.3, 130.8, 220), (65.4, 98, 130.8, 196), (49, 98, 146.8, 246.9)) * 2): put2(y, pad(8.5, fs, 380, .38, .003), i * 6)
    M = (440, 523.3, 659.3, 587.3, 523.3, 440, 392, 440, 523.3, 784, 659.3, 587.3, 493.9, 392, 440, 440)
    for i in range(32): put2(y, note(M[i % 16] * (.5 if i % 4 == 0 else 1), 4, .9) * (.9 if i % 4 == 0 else .6), i * 1.5 + (.04 if i % 3 else 0))
    save('music_hope', loopify(y, 3), .7, True)
def j_sting():
    d = 4.; t = T(d); y = flt(sum(signal.sawtooth(2 * np.pi * f * t * (1 + .002 * np.sin(2 * np.pi * 5 * t))) for f in (73.4, 77.8, 110, 155.6, 233)), 2600) * np.exp(-t * 1.1) * .25 + np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t * 7)) / SR) * np.exp(-t * 1.5) * 1.3 + flt(nz(d, 1), [200, 2500], 'band') * np.exp(-t * 5); save('sting', verb(np.tanh(y * 1.6), 3, .6, 2200), .95)
    d = 2.6; t = T(d); save('riser', flt(nz(d, 2), [200, 3800], 'band') * (t / d) ** 3 + flt(signal.sawtooth(2 * np.pi * np.cumsum(50 + 160 * (t / d) ** 2) / SR), 900) * (t / d) ** 2 * .6, .7)
    d = 1.4; t = T(d); save('whoosh', flt(nz(d, 3), [150, 2200], 'band') * np.exp(-((t - .5) / .2) ** 2) + np.sin(2 * np.pi * 46 * t) * np.exp(-((t - .55) / .25) ** 2) * .5, .55)
    q = lambda f, k=26: metal((f, f * 1.51, f * 2.76), .35, k, int(f), .05); save('coins', seq(.8, (0, q(3100), .8), (.07, q(3600), .7), (.13, q(2850), .8), (.22, q(3900), .5), (.3, q(3300), .4)), .4)
    save('organ', seq(1.2, (0, flt(nz(.25, 5), 700) * env(.25, .01, 14), 1.), (.12, flt(nz(.2, 6), [300, 1600], 'band') * env(.2, .02, 18), .7), (.2, note(196, .9, 3)[:int(.9 * SR)], .35), (.32, note(311, .8, 3)[:int(.8 * SR)], .3)), .6)
def j_amb4():
    ow = lambda f: np.sin(2 * np.pi * f * T(.5) + 1.5 * np.sin(2 * np.pi * 7 * T(.5))) * np.sin(np.pi * T(.5) / .5) ** 2; cr = lambda s: voice('x', .28, 480 + s * 30, 390, A, 1.2, .5, s, low=6000); y = wind(33, 120, 220, 1300) * .9 + wind(33, 140, 90, 380) * .8
    amb('amb_forest', y, [(3, cr(1), .16), (3.5, cr(2), .13), (10, ow(420), .10), (10.8, ow(390), .10), (17, flt(nz(.15, 4), [400, 2600], 'band') * env(.15, .002, 40), .35), (21, cr(3), .10), (26, ow(415), .07), (28, voice('x', 2.4, 260, 330, U, .3, .2, 8), .06)])
    d = 13; x = flt(nz(d, 7), [120, 900], 'band') * (.5 + .5 * slow(d, 3, 60)) * .7; r_ = np.random.default_rng(4)
    for i in range(130): add(x, flt(nz(.05, i), [1200, 7000], 'band') * env(.05, .0008, 110) * r_.random() ** 2 * 3.5, r_.random() * (d - .1))
    save('campfire', loopify(x, 1.5), .5, True)
def r(f): f()
if __name__ == '__main__':
    J = [v for k, v in list(globals().items()) if k.startswith('j_')]
    with Pool(4) as p: p.map(r, [j for j in J if len(sys.argv) < 2 or j.__name__ in sys.argv], 1)
    print(len(os.listdir(O)), 'files')
