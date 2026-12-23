# Нова доріжка губ для всієї пісні -> lipsync/track.js
#   python3 lipsync/build_track.py VOC01.wav VOC02_abs.wav VOC03_from129.wav   (вокал, виділений demucs; запуск із capital/)
# Таймінги складів беруться з наявних lyrics_data.js; тут: російська вимова (наголоси, редукція),
# уточнення початків фраз за вокалом і плавна коартикуляція.
import sys, re, json, difflib, subprocess
import numpy as np

R, FPS, END = 16000, 100, 196.0
PARTS = [('anim/lyrics_data.js', 'audio/lyrics.txt'), ('part02/lyrics_data.js', 'audio/lyrics2.txt'), ('part03/lyrics_data.js', 'part03/lyrics.txt')]
# слово -> номер наголошеного голосного (-1: без наголосу, службове)
STRESS = dict(я=0, ем=0, на=-1, обед=1, золотые=2, слитки=0, бриллиантовый=2, десерт=1, нефтяные=2, сливки=0, мне=0, имя=0, вельзевул=2,
              хозяин=1, стратосферы=2, нереальный=2, мой=0, респект=1, без=-1, меры=0, в=-1, левой=0, руке=1, правой=0, пиар=1, менеджер=0,
              карл=0, маркс=0, капитал=2, города=2, морями=1, запиваю=2, моя=1, борода=2, небо=0, заслоняет=2, гром=0, и=-1, молнии=0,
              туманы=1, дожди=1, мои=1, ботинки=1, лижут=0, министры=1, вожди=1, моё=1, лицо=1, мадонна=1, внутри=1, из=-1, тухлых=0,
              груш=0, все=0, колени=1, оркестр=1, туш=0)
CONS = {c: k for chars, k in (('мбп', 'M'), ('фв', 'F'), ('л', 'L'), ('тдн', 'T'), ('р', 'R'), ('сзц', 'S'), ('шщчж', 'H'), ('кгх', 'K'), ('й', 'J')) for c in chars}
QUAL = dict(а='A', я='A', о='O', ё='O', у='U', ю='U', э='E', е='E', и='I', ы='I')
LATIN = dict(cool=['K', 'U', 'L'], snickers=['S', 'T', 'I', 'K', 'i', 'R', 'S'], mars=['M', 'A', 'R', 'S'])
OLD = {'J': 'I', 'R': 'T', 'a': None, 'i': None, 'u': None}   # як ці звуки називались у старих даних

def letters(word):
    w = word.lower()
    if w in LATIN:
        return [(k, {'i': 'E'}.get(k, {'R': 'T'}.get(k, k))) for k in LATIN[w]]
    st, out, n = STRESS[w], [], 0
    for i, c in enumerate(w):
        if c in QUAL:
            if n == st or c == 'ё':
                v = QUAL[c]
            elif c in 'ао':
                v = 'a'
            elif c in 'уюё':
                v = 'u'
            elif c in 'ея' and i == len(w) - 1:
                v = 'a'
            else:
                v = 'i'
            n += 1
            out.append((v, QUAL[c]))
        elif c in CONS:
            k = CONS[c]
            out.append((k, {'J': 'I', 'R': 'T'}.get(k, k)))
    return out

segs, matched, total = [], 0, 0
for data, txt in PARTS:
    src = open(data, encoding='utf-8').read()
    syl = json.loads(re.search(r'SYL\s*=\s*(\[\[.*?\]\])', src, re.S).group(1))
    words = json.loads(re.search(r'WORDS\s*=\s*(\[\[.*?\]\])', src, re.S).group(1))
    lines = [l.strip() for l in open(txt, encoding='utf-8') if l.strip()]
    words.sort()
    out = [[a, b, k, g] for a, b, k, g in syl]
    full = dict(a='A', i='I', u='U')
    for n, (t0, t1, li, k) in enumerate(words):
        toks = re.findall(r'[A-Za-zА-Яа-яЁё]+', lines[li])
        if k >= len(toks):
            continue
        hi = words[n + 1][0] - .06 if n + 1 < len(words) else t1 + 1
        idx = [i for i, s in enumerate(syl) if t0 - .06 <= s[0] < min(hi, t1 + 1.0)]
        exp = letters(toks[k])
        sm = difflib.SequenceMatcher(None, [syl[i][2] for i in idx], [e[1] for e in exp], autojunk=False)
        total += len(exp)
        for a, b, size in sm.get_matching_blocks():
            for j in range(size):
                v = exp[b + j][0]
                out[idx[a + j]][2] = full.get(v, v) if toks[k].lower() == 'капитал' else v
                matched += 1
    segs += out
segs.sort()
print(f'звуків {len(segs)}, зіставлено з вимовою {matched}/{total}')

# огинаюча вокалу, 100 значень/с
def pcm(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
voc = np.zeros(int(END * R) + R, np.float32)
a, b, c = (pcm(f) for f in sys.argv[1:4])
voc[:len(a)] = a
voc[int(68.8 * R):int(129 * R)] = b[int(68.8 * R):int(129 * R)]
i = int(129 * R); voc[i:i + len(c)] = c[:len(voc) - i]
hop = R // FPS
env = np.array([np.sqrt(np.mean(voc[max(0, i * hop - hop):i * hop + 2 * hop] ** 2)) for i in range(int(END * FPS) + 2)])
ref = np.array([np.percentile(env[max(0, i - 250):i + 250], 95) for i in range(len(env))])
loud = np.clip(env / np.maximum(ref, .25 * np.percentile(env, 99)), 0, 1)
E = lambda t: float(loud[min(len(loud) - 1, max(0, int(round(t * FPS))))])

# початок фрази: якщо голос зазвучав раніше за мітку, рот відкривається разом із голосом
snapped = []
for n, s in enumerate(segs):
    if n and s[0] - segs[n - 1][1] < .15:
        continue
    lo = max(s[0] - .28, segs[n - 1][1] + .02 if n else 0)
    t = s[0]
    while t - .01 >= lo and E(t - .01) > .16:
        t -= .01
    if s[0] - t > .03:
        snapped.append(s[0] - t); s[0] = round(t, 3)
print(f'початків фраз зсунуто раніше: {len(snapped)}, найбільше на {max(snapped, default=0):.2f} с')

# форми: o відкриття, w ширина, r округлення
SH = dict(A=(.95, 1.02, 0), a=(.58, 1.02, 0), O=(.74, .86, .9), U=(.36, .76, 1), u=(.3, .82, .75), E=(.6, 1.14, 0), I=(.33, 1.24, 0), i=(.3, 1.13, 0),
          J=(.24, 1.2, 0), M=(0, .96, 0), F=(.13, 1.0, 0), L=(.44, 1.02, 0), T=(.25, 1.06, 0), R=(.3, 1.0, .1), S=(.16, 1.2, 0), H=(.25, .84, .65), K=(.38, 1.02, 0))
TEETH = dict(I=2, J=2, S=2, H=2, U=0, u=0)
VOW = set('AaOUuEIi')
# губні мусять читатися: щонайменше 2 кадри, час позичається в сусідніх голосних
for n, s in enumerate(segs):
    if s[2] not in 'MF':
        continue
    need = .085 - (s[1] - s[0])
    if need <= 0:
        continue
    nxt = segs[n + 1] if n + 1 < len(segs) else None
    prv = segs[n - 1] if n else None
    if nxt and nxt[2] in VOW and nxt[1] - nxt[0] > .14:
        s[1] = round(s[0] + .085, 3); nxt[0] = max(nxt[0], s[1])
    elif prv and prv[2] in VOW and prv[1] - prv[0] > .14:
        s[0] = round(s[1] - .085, 3); prv[1] = min(prv[1], s[0])
    else:
        s[1] = round(s[0] + .085, 3)
    if nxt:
        s[1] = min(s[1], max(nxt[0], s[0] + .05))

def neighbor(n, d):
    for m in range(n + d, n + 3 * d + d, d):
        if 0 <= m < len(segs) and segs[m][2] in VOW and abs(segs[m][0] - segs[n][0]) < .5:
            return SH[segs[m][2]]
    return None

keys = []   # (t, o, w, r, m, f, l, teeth, гучність-залежність)
for n, (t0, t1, k, gain) in enumerate(segs):
    o, w, r = SH[k]
    d = max(.02, t1 - t0)
    nv, pv = neighbor(n, 1), neighbor(n, -1)
    if k in 'KTRLJ':   # язикові звуки не закривають рота між голосними
        near = [v[0] for v in (pv, nv) if v]
        if near:
            o = .55 * o + .45 * min(near)
    if k not in VOW and nv and nv[2] > .5:   # губи округлюються заздалегідь перед О/У
        r = max(r, nv[2] * (.35 if k == 'M' else .7)); w = w * .55 + nv[1] * .45
    o = min(1, o * gain)
    flags = (1 if k == 'M' else 0, 1 if k == 'F' else 0, 1 if k == 'L' else (.5 if k == 'T' else 0), TEETH.get(k, 1))
    if k in VOW:
        inn, out_ = min(.05, d * .3), min(.015, d * .1)
        keys.append((t0 + inn, o, w, r, *flags, 1))
        step = t0 + inn + .12
        while step < t1 - out_ - .06:   # довга нота: рот живе разом із голосом
            keys.append((step, o, w, r, *flags, 1)); step += .12
        if t1 - out_ > t0 + inn + .02:
            keys.append((t1 - out_, o * .9, w, r, *flags, 1))
    elif k in 'MF':
        keys.append((t0 + .012, o, w, r, *flags, 0)); keys.append((max(t0 + .045, t1), o, w, r, *flags, 0))
    else:
        keys.append(((t0 + t1) / 2, o, w, r, *flags, 0))
keys.sort()

# фрази, де рот «співає»; у паузах > .3 с керує сцена (усмішка)
phr = []
for s in segs:
    if phr and s[0] - phr[-1][1] < .3:
        phr[-1][1] = max(phr[-1][1], s[1])
    else:
        phr.append([s[0], s[1]])
track = [None] * (int(END * FPS) + 1)
shuts = [(s[0] + .008, max(s[0] + .045, s[1])) for s in segs if s[2] == 'M']
kt = [k[0] for k in keys]
for a, b in phr:
    for i in range(int((a - .07) * FPS), int((b + .2) * FPS) + 1):
        t = i / FPS
        if not 0 <= i < len(track):
            continue
        j = int(np.searchsorted(kt, t, 'right'))
        p = keys[j - 1] if j and keys[j - 1][0] >= a - .02 else (a - .07, 0, 1, 0, 0, 0, 0, 1, 0)
        q = keys[j] if j < len(keys) and keys[j][0] <= b + .02 else (max(b, p[0]) + .11, 0, 1, 0, 0, 0, 0, 1, 0)
        u = min(1, max(0, (t - p[0]) / max(1e-3, q[0] - p[0]))); u = u * u * (3 - 2 * u)
        o, w, r = (p[x] + (q[x] - p[x]) * u for x in (1, 2, 3))
        near = p if u < .5 else q
        vd = p[8] + (q[8] - p[8]) * u
        e = E(t)
        o *= 1 - vd + vd * (.74 + .34 * e ** .7)        # гучніше — ширше
        if a <= t <= b:
            o *= 1 - vd + vd * min(1, max(0, (max(E(t + d / FPS) for d in range(-7, 8)) - .04) / .12))   # голос мовчить — рот прикривається
        shut = any(x <= t <= y for x, y in shuts)   # губи зімкнені лише поки звучить М/Б/П
        if shut:
            o = 0
        track[i] = [round(min(1, o), 3), round(w, 3), round(r, 2), 1 if shut else 0, near[5], near[6], near[7]]
out = '// згенеровано lipsync/build_track.py: [o, w, r, m, f, l, teeth] 100 разів/с від 0 с; 0 = рот веде сцена\nconst LIPTRACK = ' + json.dumps([v or 0 for v in track], separators=(',', ':')) + ';\n'
open('lipsync/track.js', 'w', encoding='utf-8').write(out)
