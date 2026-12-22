# Ручне уточнення lipsync PART 02 за спектрограмою вокалу + огинаюча гучності.
# python refine_lips_p2.py vocals.wav ../part02/lyrics_data.js ../part02/lyrics_env.js
# Вікна замінюються цілком, тому скрипт можна запускати повторно.
import sys, json, re
import numpy as np
try:
    import soundfile as sf
    x, sr = sf.read(sys.argv[1], dtype='float32')
except ImportError:
    from scipy.io import wavfile
    sr, x = wavfile.read(sys.argv[1]); x = x.astype('float32'); x /= max(1, np.abs(x).max())

K = 1.15   # «Капитал!» — ширше рот
FIX = [   # (початок вікна, кінець вікна, підсилення, [(t0, t1, звук)])
    (87.15, 88.20, 1, [(87.15, 87.45, 'U'), (87.56, 87.66, 'M'), (87.66, 87.92, 'O'), (87.92, 88.18, 'A')]),
    (88.20, 89.50, 1, [(88.22, 88.36, 'M'), (88.36, 88.56, 'O'), (88.56, 88.62, 'T'), (88.62, 88.76, 'O'), (88.76, 88.86, 'T'), (88.86, 89.30, 'A')]),
    (89.50, 90.18, 1, [(89.62, 89.74, 'T'), (89.74, 89.97, 'E'), (89.97, 90.04, 'M'), (90.04, 90.17, 'O')]),
    (94.60, 95.95, 1, [(94.66, 94.92, 'I'), (95.18, 95.30, 'M'), (95.30, 95.52, 'O'), (95.52, 95.66, 'I'), (95.66, 95.76, 'M'), (95.76, 95.90, 'O')]),
    (113.73, 117.00, K, [(113.75, 113.81, 'K'), (113.81, 113.96, 'A'), (113.96, 114.08, 'M'), (114.08, 114.17, 'I'), (114.17, 114.28, 'T'), (114.28, 114.72, 'A'), (114.72, 114.84, 'L')]),
    (118.20, 119.70, K, [(118.26, 118.38, 'K'), (118.38, 118.61, 'A'), (118.61, 118.72, 'M'), (118.72, 118.93, 'I'), (118.93, 119.02, 'T'), (119.02, 119.42, 'A'), (119.42, 119.58, 'L')]),
    (121.35, 122.50, K, [(121.40, 121.44, 'K'), (121.44, 121.58, 'A'), (121.58, 121.67, 'M'), (121.67, 121.79, 'I'), (121.79, 121.89, 'T'), (121.89, 122.24, 'A'), (122.24, 122.36, 'L')]),
    (125.85, 127.40, K, [(125.90, 125.95, 'K'), (125.95, 126.18, 'A'), (126.18, 126.27, 'M'), (126.27, 126.53, 'I'), (126.53, 126.63, 'T'), (126.63, 127.00, 'A'), (127.00, 127.16, 'L')]),
]

src = open(sys.argv[2], encoding='utf-8').read()
m = re.search(r'const SYL = (\[.*?\]);', src, re.S)
syl = json.loads(m.group(1))
for a, b, gain, new in FIX:
    syl = [s for s in syl if not (a <= s[0] < b)] + [[t0, t1, k, gain] for t0, t1, k in new]
syl.sort()
open(sys.argv[2], 'w', encoding='utf-8').write(src[:m.start(1)] + json.dumps(syl, separators=(',', ':')) + src[m.end(1):])

x = x.mean(1) if x.ndim > 1 else x
hop = sr // 100
env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(int(68.8 * sr), min(len(x), int(131 * sr)), hop)])
env = np.clip(env / np.percentile(env, 99), 0, 1)
open(sys.argv[3], 'w').write('// згенеровано tools/refine_lips_p2.py: гучність вокалу, 100 значень/с, з 68.8 с\nconst ENV2 = ' + json.dumps([round(float(v), 2) for v in env], separators=(',', ':')) + ';\n')
print(len(syl), 'звуків,', len(env), 'значень гучності')
