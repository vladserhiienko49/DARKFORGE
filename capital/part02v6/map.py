# Карта таймкодів уривка (0:00 = 1:18.20 пісні). Запуск із capital/: python3 -I part02v6/map.py
import json, re
S0, END = 78.2, 138.2
lines = [l for l in open('audio/lyrics2.txt', encoding='utf-8').read().splitlines() if l.strip()]
words = json.loads(re.search(r'WORDS\s*=\s*(\[\[.*?\]\])', open('part02/lyrics_data.js', encoding='utf-8').read(), re.S).group(1))
beats = json.loads(re.search(r'BEATS\s*=\s*(\[\[.*?\]\])', open('part02/beats.js', encoding='utf-8').read(), re.S).group(1))
def tc(s): t = s - S0; return f'{int(t//60)}:{t % 60:05.2f}'
rows = {}
for s, e, l, w in words:
    if S0 <= s < END: rows.setdefault(l, []).append((s, e, w))
out = ['# Уривок «Капитал»: пісня 1:18.20–2:18.20, 60.00 с', '', '## Вокал і слова (час у відео)']
prev = S0
for l in sorted(rows):
    r = rows[l]; a, b = r[0][0], max(x[1] for x in r)
    if a - prev > 1.0: out.append(f'- {tc(prev)}–{tc(a)} — без вокалу')
    text = [x for x in re.split(r'[\s-]+', lines[l]) if x != '—']
    merged = {}
    for s, e, w in r: merged.setdefault(w, [s, e]); merged[w][1] = e
    ws = ' · '.join(f'{text[w] if w < len(text) else "?"} {tc(v[0])}' for w, v in sorted(merged.items()))
    out.append(f'- **{tc(a)}–{tc(b)}** «{lines[l]}»: {ws}'); prev = b
if END - prev > 1.0: out.append(f'- {tc(prev)}–{tc(END)} — без вокалу')
scenes = [(78.2,'політ у отвір свинки (стик із PART 01)'),(80.24,'падіння крізь монетний двір'),(82.14,'стіл із містом на тарілці'),(83.8,'«Я ем города»: їсть місто й п’є море'),(87.8,'борода росте'),(89.68,'борода затуляє небо й сонце'),(91.55,'грім і гроза'),(95.22,'черевики, міністри й вожді'),(99.14,'Snickers, Mars, Карл Маркс'),(113.75,'чотири «Капитал!»'),(130.70,'замах молотком, удар на 0:52.98'),(131.0,'PART 03 до кінця уривка')]
out += ['', '## Сцени'] + [f'- {tc(t)} — {n}' for t, n in scenes]
out += ['', '## Удари (усі; * — сильні)', ', '.join(tc(t) + ('*' if k >= .85 else '') for t, k in beats if S0 <= t < END)]
open('part02v6/timecodes.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
