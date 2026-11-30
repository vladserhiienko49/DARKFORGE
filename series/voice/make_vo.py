"""Ep.1 narration: Ukrainian VITS voice 'oleksa', natural (no heavy vocoder), ffmpeg clean-up chain.
run: cd embers/work/cache && ../venv/bin/python /home/user/DARKFORGE/series/voice/make_vo.py"""
import io, json, subprocess, sys
import numpy as np, soundfile as sf
from ukrainian_tts.tts import TTS
OUT = "/home/user/DARKFORGE/series/ep01/vo"
L = [
 ("v1", "Але все почалося зовсім не там…", "Ал+е вс+е почал+ося зовс+ім не т+ам."),
 ("v2", "Холодний камінь під спиною. Десь за стінами крапає вода. Ти не пам'ятаєш, як опинився в Казематах.",
        "Хол+одний к+амінь під спин+ою. Дес+ь за ст+інами крап+ає вод+а. Ти не пам'ят+аєш, як оп+инився в Казем+атах."),
 ("v3", "Знайди Камінь Присяги. Він покаже шлях назовні.", "Зн+айди К+амінь Прис+яги. В+ін покаж+е шл+ях назовн+і."),
 ("v4", "Камінь вимагає присяги. Князівству — чи Чорній Горі.", "К+амінь вим+агає прис+яги. Кн+язівству. Ч+и Ч+орній Гор+і."),
 ("v5", "Ти обираєш Чорну Гору.", "Ти обир+аєш Ч+орну Гор+у."),
 ("v6", "Назовні на нього вже чекав ліхтарник Орест.", "Назовн+і на н+ього вж+е чек+ав л+іхтарник Ор+ест."),
 ("o1", "«Бачиш вогні вздовж дороги? Я запалюю їх щоночі, відколи впала Корона. Тепер вони гаснуть.»",
        "Б+ачиш вогн+і вздовж дор+оги? Я запал+юю ї+х щон+очі, в+ідколи вп+ала Кор+она. Теп+ер в+они г+аснуть."),
 ("o2", "«Принеси олію і прожени тих мерців. Тоді віддам тобі свій старий ліхтар.»",
        "Принес+и ол+ію і прож+ени т+их мерц+ів. Т+оді відд+ам т+обі св+ій ст+арий л+іхтар."),
 ("v7", "Олія — біля Забутого кладовища. А ліхтарі гаснуть один за одним.", "Ол+ія. Б+іля Заб+утого кладов+ища. А л+іхтарі г+аснуть од+ин за одн+им."),
 ("v8", "Ти знову бачиш небо. На північному заході височіє Чорна Гора. А її Око ледь помітно пульсує у далечині.",
        "Ти зн+ову б+ачиш н+ебо. На півн+ічному зах+оді височ+іє Ч+орна Гор+а. А ї+ї Ок+о л+едь пом+ітно пульс+ує у далеч+ині."),
 ("v9", "Вартові між могилами вже тебе помітили.", "Вартов+і м+іж могил+ами вж+е теб+е пом+ітили."),
]
tts = TTS(cache_folder=".", device="cpu")
CH = ("highpass=f=75,afftdn=nr=10:nf=-45,equalizer=f=150:t=q:w=1.0:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.8,"
      "deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-21dB:ratio=3:attack=10:release=140:makeup=4,alimiter=limit=0.9")
info = []
for key, text, st in L:
    buf = io.BytesIO(); tts.tts(st, "oleksa", "model", buf); buf.seek(0)
    x, sr = sf.read(buf); x = (x.mean(1) if x.ndim > 1 else x).astype(np.float32)
    sf.write("/tmp/_vo_raw.wav", x, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_vo_raw.wav", "-af",
                    f"rubberband=pitch=0.955:tempo=0.94:formant=preserved,aresample=48000,{CH}", f"{OUT}/{key}.wav"], check=True)
    y, sr2 = sf.read(f"{OUT}/{key}.wav"); info.append(dict(key=key, text=text, dur=round(len(y) / sr2, 2)))
    print(key, info[-1]["dur"], flush=True)
json.dump(info, open(f"{OUT}/vo.json", "w"), ensure_ascii=False, indent=1)
