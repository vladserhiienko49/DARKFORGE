"""Сильні удари PART 02 з аудіо -> part02/beats.js. Запуск: python3 tools/beats_p2.py"""
import subprocess, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SR, HOP, N = 22050, 110, 1024
BEAT, DROP, T0, T1 = 0.47618, 7.862, 68.8, 130.7
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT / 'audio/capital.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, 'f4')
win = np.hanning(N)
i0, i1 = int((T0 - 1) * SR / HOP), int((T1 + .5) * SR / HOP)
S = np.log1p(30 * np.abs(np.fft.rfft(np.stack([x[i * HOP - N // 2:i * HOP + N // 2] * win for i in range(i0, i1)]), axis=1)))
f = np.fft.rfftfreq(N, 1 / SR)
flux = np.maximum(0, np.diff(S, axis=0))
low = flux[:, (f > 30) & (f < 180)].sum(1); high = flux[:, (f > 1500) & (f < 7000)].sum(1)
low /= np.percentile(low, 99); high /= np.percentile(high, 99)
env = low + .7 * high
times = (np.arange(1, i1 - i0)) * HOP / SR + i0 * HOP / SR
beats = []
k = int(np.ceil((T0 - DROP) / BEAT))
while DROP + k * BEAT < T1 - .1:
    g = DROP + k * BEAT
    m = (times > g - .09) & (times < g + .09)
    j = np.flatnonzero(m)[np.argmax(env[m])]
    beats.append((k, g, times[j], float(env[j]), float(low[j]), float(high[j])))
    k += 1
med = np.median([b[3] for b in beats])
strong = [(round(t, 3), round(min(1.0, e / (1.6 * med)), 2)) for k, g, t, e, lo, hi in beats if e > 1.0 * med]
# два сильні удари не ближче ніж .4 с
out = []
for t, a in strong:
    if not out or t - out[-1][0] > .4: out.append((t, a))
(ROOT / 'part02/beats.js').write_text('// згенеровано tools/beats_p2.py: [час удару, сила]\nconst BEATS = [' + ', '.join(f'[{t}, {a}]' for t, a in out) + '];\n')
print(len(beats), 'долей,', len(out), 'сильних; зсув від сітки, мс: медіана', round(float(np.median([abs(t - g) for k, g, t, *r in beats])) * 1000))
print(' '.join(f'{t:.2f}:{a}' for t, a in out))
