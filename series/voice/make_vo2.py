"""Ep.1 dialogue pass: 3 distinct Ukrainian VITS voices (narrator oleksa / Orest mykyta / knight dmytro).
Manual stress marks (+ before stressed vowel) on every content word; model stress only for function words.
run: cd embers/work/cache && ../venv/bin/python /home/user/DARKFORGE/series/voice/make_vo2.py"""
import io, json, subprocess, numpy as np, soundfile as sf, pyworld as pw
from ukrainian_tts.tts import TTS
from ukrainian_tts.stress import sentence_to_stress, stress_with_model
OUT = "/home/user/DARKFORGE/series/ep01/vo2"
# key, speaker, display text, stressed text
L = [
 ("n01", "N", "Але все почалося зовсім не там.", "Ал+е вс+е почал+ося зовс+ім не т+ам."),
 ("n02", "N", "Холодний камінь під спиною.", "Хол+одний кам+інь під спин+ою."),
 ("n03", "N", "Десь за стінами крапає вода.", "Д+есь за ст+інами кр+апає вод+а."),
 ("n04", "N", "Ти не пам'ятаєш, як опинився в Казематах.", "Ти не пам'ят+аєш, як опин+ився в Казем+атах."),
 ("n05", "N", "Знайди Камінь Присяги.", "Знайд+и Кам+інь Прис+яги."),
 ("n06", "N", "Він покаже шлях назовні.", "В+ін пок+аже шл+ях наз+овні."),
 ("n07", "N", "Князівству.", "Княз+івству."),
 ("n08", "N", "Чи Чорній Горі.", "Ч+и Ч+орній Гор+і."),
 ("n09", "N", "Ти обираєш Чорну Гору.", "Ти обир+аєш Ч+орну Гор+у."),
 ("n10", "N", "Назовні його вже чекав ліхтарник Орест.", "Наз+овні йог+о вж+е чек+ав ліхт+арник Ор+ест."),
 ("o01", "O", "Бачиш вогні вздовж дороги?", "Б+ачиш вогн+і взд+овж дор+оги?"),
 ("o02", "O", "Я запалюю їх щоночі, відколи впала Корона.", "Я зап+алюю ї+х щон+очі, в+ідколи вп+ала Кор+она."),
 ("o03", "O", "Тепер вони гаснуть.", "Теп+ер вон+и г+аснуть."),
 ("o04", "O", "Принеси олію… і прожени тих мерців.", "Принес+и ол+ію, і прожен+и т+их мерц+ів."),
 ("o05", "O", "Тоді віддам тобі свій старий ліхтар.", "Тод+і відд+ам тоб+і св+ій стар+ий ліхт+ар."),
 ("k01", "K", "Принесу.", "Принес+у."),
 ("n11", "N", "Олія — на Забутому кладовищі.", "Ол+ія. На Заб+утому кладов+ищі."),
 ("n12", "N", "А ліхтарі гаснуть один за одним.", "А ліхтар+і г+аснуть од+ин за одн+им."),
 ("n13", "N", "Ти знову бачиш небо.", "Ти зн+ову б+ачиш н+ебо."),
 ("n14", "N", "На північному заході височіє Чорна Гора.", "На півн+ічному зах+оді височ+іє Ч+орна Гор+а."),
 ("n15", "N", "Її Око ледь помітно пульсує.", "Ї+ї +Око л+едь пом+ітно пульс+ує."),
 ("n16", "N", "Вартові між могилами вже тебе помітили.", "Вартов+і м+іж мог+илами вж+е теб+е пом+ітили."),
]
# voice, rubberband pitch, tempo, formant mode, extra eq
SPK = {
 "N": ("oleksa", 0.90, 0.93, "preserved", "equalizer=f=140:t=q:w=1.0:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.6"),
 "O": ("mykyta", 0.85, 0.88, "shifted", "equalizer=f=230:t=q:w=1.0:g=2.2,equalizer=f=4200:t=q:w=1.0:g=-2.0"),
 "K": ("dmytro", 1.00, 0.92, "preserved", "equalizer=f=500:t=q:w=1.2:g=1.5,equalizer=f=6500:t=q:w=1.0:g=-3.0"),
}
CH = ("highpass=f=75,afftdn=nr=9:nf=-48,{eq},deesser=i=0.35:m=0.5:f=0.5,"
      "acompressor=threshold=-21dB:ratio=2.6:attack=12:release=150:makeup=1,alimiter=limit=0.89:level=disabled")
tts = TTS(cache_folder=".", device="cpu"); info = []
for key, spk, text, st in L:
    voice, pit, tem, fm, eq = SPK[spk]
    buf = io.BytesIO(); tts.tts(st, voice, "model", buf); buf.seek(0)
    x, sr = sf.read(buf); x = (x.mean(1) if x.ndim > 1 else x).astype(np.float32)
    sf.write("/tmp/_r.wav", x, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_r.wav", "-af",
                    f"rubberband=pitch={pit}:tempo={tem}:formant={fm},aresample=48000,{CH.format(eq=eq)}", f"{OUT}/{key}.wav"], check=True)
    y, sr2 = sf.read(f"{OUT}/{key}.wav"); y = y.astype(np.float64)
    # trim leading/trailing silence
    idx = np.where(np.abs(y) > 0.01)[0]; y = y[max(0, idx[0] - int(0.04 * sr2)):idx[-1] + int(0.12 * sr2)]
    sf.write(f"{OUT}/{key}.wav", y.astype(np.float32), sr2)
    f0, _ = pw.harvest(y, sr2, f0_floor=60, f0_ceil=400, frame_period=10.0); f = f0[f0 > 0]
    info.append(dict(key=key, spk=spk, text=text, stress=sentence_to_stress(st, stress_with_model), dur=round(len(y) / sr2, 2), f0=round(float(np.median(f)), 1)))
    print(key, spk, info[-1]["dur"], 'f0', info[-1]["f0"], flush=True)
json.dump(info, open(f"{OUT}/vo2.json", "w"), ensure_ascii=False, indent=1)
