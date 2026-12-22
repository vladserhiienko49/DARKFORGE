# Примусове вирівнювання тексту по виділеному вокалу (torchaudio MMS_FA).
# python align.py vocals.wav lyrics.txt out.json FROM:TO:перший-останній_рядок ...
# Кожен фрагмент вирівнюється окремо: так точніше, ніж одним шматком.
import sys, json, re, torch, soundfile as sf, torchaudio
from torchaudio.pipelines import MMS_FA as B

RU = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', ['a','b','v','g','d','e','o','z','z','i','i','k','l','m','n','o','p','r','s','t','u','f','h','ts','ch','sh','sh','','i','','e','u','a']))
RU.update({'е': 'e', 'ё': 'yo', 'ю': 'yu', 'я': 'ya', 'ж': 'zh'})
EN = {'snickers': 'snikers', 'mars': 'mars', 'cool': 'kul'}

x, sr = sf.read(sys.argv[1], dtype='float32')
lines = open(sys.argv[2], encoding='utf-8').read().split('\n')
model = B.get_model(); model.eval()
dic = B.get_dict(star=None)

def align(t0, t1, items):
    w = torch.from_numpy(x[int(t0 * sr):int(t1 * sr)].mean(1))[None]
    w = torchaudio.functional.resample(w, sr, B.sample_rate)
    w = w / w.abs().max()
    words = []
    for li, wd in items:
        low = wd.lower()
        parts = [(low, EN[low])] if low in EN else [(c, RU[c]) for c in low]
        words.append({'w': wd, 'line': li, 'parts': parts})
    with torch.inference_mode():
        em = model(w)[0]
    roman = [''.join(r for _, r in wd['parts']) for wd in words]
    spans = B.get_aligner()(em[0], [[dic[c] for c in r if c in dic] for r in roman])
    sec = w.shape[1] / em.shape[1] / B.sample_rate
    for wd, sp in zip(words, spans):
        k, chars = 0, []
        for cyr, r in wd['parts']:
            if not r:
                continue
            a, b = sp[k], sp[k + len(r) - 1]
            chars.append([cyr, round(t0 + a.start * sec, 3), round(t0 + b.end * sec, 3)])
            k += len(r)
        wd['t0'], wd['t1'] = chars[0][1], chars[-1][2]
        wd['score'] = round(sum(s.score for s in sp) / len(sp), 2)
        wd['c'] = chars
        del wd['parts']
    return words

words = []
for seg in sys.argv[4:]:
    t0, t1, rng = seg.split(':')
    if '/' in rng:   # рядок/номер_слова
        li, k = map(int, rng.split('/'))
        items = [(li, re.findall(r"[A-Za-zА-Яа-яЁё]+", lines[li])[k])]
    else:
        lo, hi = map(int, rng.split('-'))
        items = [(li, wd) for li in range(lo, hi + 1) for wd in re.findall(r"[A-Za-zА-Яа-яЁё]+", lines[li])]
    words += align(float(t0), float(t1), items)
json.dump(words, open(sys.argv[3], 'w'), ensure_ascii=False)
for wd in words:
    print(f"{wd['t0']:7.2f} {wd['t1']:7.2f} {wd['score']:.2f} {wd['line']} {wd['w']}")
