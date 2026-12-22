"""PART 03: форми рота (ручна звірка за спектрограмою), гучність вокалу й сильні удари.
python3 part03/audio.py vocals_from_129s.wav   -> lyrics_data.js, lyrics_env.js, beats.js"""
import sys, json, subprocess, pathlib, numpy as np, soundfile as sf
D = pathlib.Path(__file__).resolve().parent
K = 1.15
def L(gain, spec):
    out = []
    for item in spec.split():
        a, b, v = item.split(':'); out.append([float(a), float(b), v, gain])
    return out
S = []
# В левой руке — Snickers, в правой руке — Mars
S += L(1, '144.89:144.93:F 144.93:144.98:L 144.98:145.10:E 145.10:145.14:F 145.14:145.21:O 145.21:145.24:I 145.24:145.28:T 145.28:145.35:U 145.42:145.46:K 145.46:145.76:E')
S += L(1, '145.79:145.89:S 145.89:145.93:T 145.93:146.14:I 146.15:146.21:K 146.21:146.40:E 146.40:146.46:T 146.46:146.58:S')
S += L(1, '146.83:146.86:M 146.86:146.93:T 146.93:147.05:A 147.05:147.09:F 147.09:147.17:O 147.17:147.20:I 147.20:147.23:T 147.23:147.32:U 147.39:147.45:K 147.45:147.72:E')
S += L(1, '147.76:147.87:M 147.87:148.07:A 148.07:148.13:T 148.13:148.30:S')
# Мой пиар-менеджер — Карл Маркс
S += L(1, '148.75:148.84:M 148.84:148.98:O 148.98:149.02:I 149.04:149.11:M 149.11:149.36:I 149.36:149.55:A 149.55:149.63:T 149.66:149.77:M 149.77:150.00:E 150.00:150.05:T 150.05:150.12:E 150.12:150.18:T 150.19:150.28:H 150.28:150.55:E 150.56:150.68:T')
S += L(1, '150.96:151.00:K 151.00:151.22:A 151.22:151.29:T 151.29:151.40:L 151.41:151.47:M 151.47:151.66:A 151.66:151.72:T 151.73:151.80:K 151.80:151.95:S')
# Моё лицо — Мадонна, внутри из тухлых груш
S += L(1, '152.28:152.37:M 152.37:152.52:O 152.52:152.83:O 152.83:152.89:L 152.89:152.96:I 153.02:153.12:S 153.12:153.28:O 153.29:153.35:M 153.35:153.47:A 153.52:153.58:T 153.58:153.77:O 153.77:153.86:T 153.86:154.02:A')
S += L(1, '154.21:154.26:F 154.26:154.30:T 154.30:154.41:U 154.45:154.50:T 154.50:154.55:T 154.55:154.82:I 154.82:154.90:S 154.95:154.99:T 154.99:155.10:U 155.10:155.17:K 155.17:155.22:L 155.22:155.33:I 155.33:155.40:K 155.40:155.46:K 155.46:155.52:T 155.52:155.70:U 155.70:155.89:H')
# Все на колени! Оркестр, туш!
S += L(K, '156.28:156.36:F 156.36:156.43:S 156.43:156.70:E 156.76:156.86:T 156.86:157.00:A 157.08:157.13:K 157.13:157.31:A 157.31:157.39:L 157.39:157.60:E 157.60:157.68:T 157.68:157.83:I')
S += L(K, '158.10:158.21:O 158.21:158.26:T 158.30:158.36:K 158.36:158.56:E 158.56:158.63:S 158.63:158.68:T 158.68:158.86:E 158.86:158.91:T 159.02:159.07:T 159.07:159.30:U 159.30:159.46:H')
# Капитал ×8: К-А, П (зімкнені губи), И, Т, А, Л
for k0, a0, m0, i0, t0, a1, l0, l1 in [
    (159.47, 159.50, 159.69, 159.78, 159.90, 160.01, 160.44, 160.52), (163.99, 164.03, 164.28, 164.37, 164.64, 164.73, 165.17, 165.24),
    (167.07, 167.12, 167.27, 167.35, 167.50, 167.58, 168.02, 168.09), (171.63, 171.67, 171.90, 171.99, 172.27, 172.36, 172.86, 172.93),
    (174.71, 174.74, 174.89, 174.96, 175.12, 175.20, 175.64, 175.71), (179.22, 179.25, 179.49, 179.59, 179.86, 179.96, 180.45, 180.52),
    (182.34, 182.38, 182.50, 182.59, 182.76, 182.84, 183.29, 183.36), (186.85, 186.88, 187.15, 187.25, 187.48, 187.58, 188.03, 188.10)]:
    S += [[k0, a0, 'K', K], [a0, m0, 'A', K], [m0, i0, 'M', K], [i0, round(t0 - .03, 2), 'I', K], [t0, a1, 'T', K], [a1, l0, 'A', K], [l0, l1, 'L', K]]
S.sort()
words = json.load(open(D / 'align.json', encoding='utf-8'))
cnt, WT = {}, []
for w in words:
    li = w['line']; cnt[li] = cnt.get(li, -1) + 1
    WT.append([round(w['t0'] + 129, 3), round(w['t1'] + 129, 3), li, cnt[li]])
dump = lambda v: json.dumps(v, separators=(',', ':'))
(D / 'lyrics_data.js').write_text('// згенеровано part03/audio.py\nconst SYL = ' + dump(S) + ';\n// [початок, кінець, рядок, слово]\nconst WORDS = ' + dump(WT) + ';\n')

x, sr = sf.read(sys.argv[1]); x = x.mean(1)
hop = sr // 100
env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(2 * sr, len(x), hop)])   # з 131.0 с
env = np.clip(env / np.percentile(env[1300:5800], 99), 0, 1)
(D / 'lyrics_env.js').write_text('// гучність вокалу, 100 значень/с, з 131.0 с\nconst ENV3 = ' + dump([round(float(v), 2) for v in env]) + ';\n')

# сильні удари
SR, HOP, N = 22050, 110, 1024
BEAT, DROP, T0, T1 = 0.47618, 7.862, 131.0, 190.6
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D.parent / 'audio/capital.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
y = np.frombuffer(raw, 'f4'); win = np.hanning(N)
i0, i1 = int((T0 - 1) * SR / HOP), int((T1 + .5) * SR / HOP)
Sp = np.log1p(30 * np.abs(np.fft.rfft(np.stack([y[i * HOP - N // 2:i * HOP + N // 2] * win for i in range(i0, i1)]), axis=1)))
f = np.fft.rfftfreq(N, 1 / SR); flux = np.maximum(0, np.diff(Sp, axis=0))
low = flux[:, (f > 30) & (f < 180)].sum(1); high = flux[:, (f > 1500) & (f < 7000)].sum(1)
low /= np.percentile(low, 99); high /= np.percentile(high, 99)
o = low + .7 * high; times = (np.arange(1, i1 - i0)) * HOP / SR + i0 * HOP / SR
beats = []; k = int(np.ceil((T0 - DROP) / BEAT))
while DROP + k * BEAT < T1:
    g = DROP + k * BEAT; m = (times > g - .09) & (times < g + .09); j = np.flatnonzero(m)[np.argmax(o[m])]
    beats.append((times[j], float(o[j]))); k += 1
med = np.median([b[1] for b in beats])
MUST = [131.19, 158.14, 159.05, 159.49, 164.0, 167.08, 171.64, 174.72, 179.23, 182.35, 186.86, 188.9, 189.4, 189.75, 190.05]
out = []
for t, e in beats:
    if any(abs(t - m) < .3 for m in MUST) or e < 1.04 * med: continue
    if not out or t - out[-1][0] > .7: out.append((round(float(t), 3), round(min(1.0, e / (1.7 * med)), 2)))
for m in MUST:
    w = (times > m - .08) & (times < m + .08); j = np.flatnonzero(w)[np.argmax(o[w])]
    out.append((round(float(times[j]), 3), 1.0 if m in (131.19, 158.14, 159.05) else .8))
out = sorted(x for x in out if x[0] >= 131.0)
(D / 'beats.js').write_text('// згенеровано part03/audio.py: [час удару, сила]\nconst BEATS = [' + ', '.join(f'[{t}, {a}]' for t, a in out) + '];\n')
print(len(S), 'звуків', len(env), 'гучність', len(out), 'ударів'); print(' '.join(f'{t:.2f}:{a}' for t, a in out))
