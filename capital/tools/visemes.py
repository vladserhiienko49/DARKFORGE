# align.json + виділений вокал -> anim/lyrics_data.js (лише форми рота й таймінги, без тексту).
# python visemes.py align.json vocals.wav ../anim/lyrics_data.js
import sys, json
import numpy as np, soundfile as sf

V = {}
for chars, code in [('ая', 'A'), ('оё', 'O'), ('ую', 'U'), ('эе', 'E'), ('иый', 'I'), ('мбп', 'M'), ('фв', 'F'),
                    ('л', 'L'), ('тднр', 'T'), ('сзц', 'S'), ('шщчж', 'H'), ('кгх', 'K')]:
    V.update({c: code for c in chars})
WHOLE = {'cool': 'KUL', 'snickers': 'SNIKERS', 'mars': 'MARS'}
ROM = {'K': 'K', 'U': 'U', 'L': 'L', 'S': 'S', 'N': 'T', 'I': 'I', 'E': 'E', 'R': 'T', 'M': 'M', 'A': 'A'}
VOWELS = set('AOUEI')

words = json.load(open(sys.argv[1], encoding='utf-8'))
x, sr = sf.read(sys.argv[2], dtype='float32')
x = x.mean(1); hop = sr // 50
env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x), hop)]); env /= env.max()
loud = lambda t: env[min(len(env) - 1, int(t * 50))] > .09

syl, wt = [], []
per_line = {}
for n, w in enumerate(words):
    nxt = words[n + 1]['t0'] if n + 1 < len(words) else w['t1'] + 1
    chars = []
    for c, a, b in w['c']:
        if len(c) > 1:  # латинське слово: ділимо час між звуками
            codes = [ROM[ch] for ch in WHOLE[c]]
            step = (b - a) / len(codes)
            chars += [[k, a + i * step, a + (i + 1) * step] for i, k in enumerate(codes)]
        elif c in V:
            chars.append([V[c], a, b])
    # приголосна коротка, голосна тягнеться до наступного звука
    for i, (k, a, b) in enumerate(chars):
        end = chars[i + 1][1] if i + 1 < len(chars) else b
        if i + 1 == len(chars):   # кінець слова: протяжна голосна триває, поки звучить голос
            limit = min(nxt - .03, b + (.9 if k in VOWELS else .12))
            end = b + .06
            while end < limit and (k not in VOWELS or loud(end)):
                end += .02
        end = max(end, a + .05)
        if k not in VOWELS and end - a > .13:
            prev_v = syl[-1] if syl and syl[-1][2] in VOWELS else None
            if i + 1 == len(chars) or prev_v is None:
                a2 = end - .11 if prev_v is None else a
                end = a + .11 if prev_v else end
                a = a2
            else:                 # голосна співається довше, приголосна — перед наступним складом
                prev_v[1] = round(end - .11, 3); a = end - .11
        gain = 1.15 if w['w'].lower() == 'капитал' else 1
        syl.append([round(a, 3), round(end, 3), k, gain])
    li = w['line']; per_line[li] = per_line.get(li, -1) + 1
    wt.append([w['t0'], w['t1'], li, per_line[li]])

# вокаліз між «Капитал!» (розпізнається як «о»): тримаємо О, поки звучить голос
for a, b in [(53.9, 56.6), (61.6, 64.6)]:
    t, start = a, None
    while t < b + .02:
        on = t < b and loud(t)
        if on and start is None:
            start = t
        if not on and start is not None:
            if t - start > .15:
                syl.append([round(start, 3), round(t, 3), 'O', .75])
            start = None
        t += .02
syl.sort()
open(sys.argv[3], 'w').write('// згенеровано tools/visemes.py\nconst SYL = ' + json.dumps(syl, separators=(',', ':')) +
                             ';\n// [початок, кінець, рядок, слово в рядку]\nconst WORDS = ' + json.dumps(wt, separators=(',', ':')) + ';\n')
print(len(syl), 'звуків,', len(wt), 'слів')
