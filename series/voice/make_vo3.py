"""Ep.1 approved dialogue (text with acute accents from the user/ChatGPT). Voices: narrator oleksa, Orest mykyta. No knight voice.
Accents (U+0301) are converted to '+' by ukrainian_tts. run: cd embers/work/cache && ../venv/bin/python make_vo3.py"""
import io, json, subprocess, numpy as np, soundfile as sf
from ukrainian_tts.tts import TTS
from ukrainian_tts.stress import sentence_to_stress, stress_with_model
OUT = "/home/user/DARKFORGE/series/ep01/vo3"; SR = 48000
# key, speaker, start, display text, [(segment accented text, pause_after_s)]
L = [
 ("n01", "N", 3.5, "Але все почалося зовсім не там.", [("Але́ все почало́ся зовсі́м не там.", 0)]),
 ("n02", "N", 7.2, "Холодний камінь під спиною.", [("Холо́дний ка́мінь під спи́ною.", 0)]),
 ("n03", "N", 12.9, "Ти не пам'ятаєш, як опинився в Казематах.", [("Ти не па́м’ятаєш, як опини́вся в Казема́тах.", 0)]),
 ("n04", "N", 17.4, "Знайди Камінь Присяги.", [("Знайди́ Ка́мінь Прися́ги.", 0)]),
 ("n05", "N", 19.9, "Він покаже шлях назовні.", [("Він пока́же шлях назо́вні.", 0)]),
 ("n06", "N", 22.3, "Князівству.", [("Князі́вству.", 0)]),
 ("n07", "N", 24.1, "Чи Чорній Горі.", [("Чи Чо́рній Горі́.", 0)]),
 ("n08", "N", 27.2, "Ти обираєш Чорну Гору.", [("Ти обира́єш Чо́рну Гору́.", 0)]),
 ("n09", "N", 37.6, "Назовні його вже чекав ліхтарник Орест.", [("Назо́вні його́ вже чека́в ліхта́рник О́рест.", 0)]),
 ("o10", "O", 42.3, "Бачиш вогні вздовж дороги?", [("Ба́чиш вогні́ вздовж доро́ги?", 0)]),
 ("o11", "O", 45.6, "Я запалюю їх щоночі, відколи впала Корона.", [("Я запалю́ю їх щоно́чі, відколи́ впала́ Коро́на.", 0)]),
 ("o12", "O", 50.8, "Тепер вони гаснуть.", [("Тепе́р вони́ гасну́ть.", 0)]),
 ("o13", "O", 53.3, "Принеси олію… і прожени тих мерців.", [("Принеси́ олі́ю…", 0.95), ("і прожени́ тих мерці́в.", 0)]),
 ("o14", "O", 57.6, "Тоді віддам тобі свій старий ліхтар.", [("Тоді́ відда́м тобі́ свій ста́рий ліхта́р.", 0)]),
 ("n16", "N", 62.2, "Олія. На Забутому кладовищі.", [("Олі́я.", 0.55), ("На Забу́тому кла́довищі.", 0)]),
 ("n17", "N", 68.6, "Ти знову бачиш небо.", [("Ти зно́ву ба́чиш не́бо.", 0)]),
 ("n18", "N", 70.9, "На північному заході височить Чорна Гора.", [("На півні́чному за́ході височи́ть Чо́рна Гора́.", 0)]),
 ("n19", "N", 75.6, "Її Око ледь помітно пульсує.", [("Її́ О́ко ле́дь помі́тно пульсу́є.", 0)]),
 ("n20", "N", 80.8, "Вартові між могилами вже тебе помітили.", [("Вартові́ між моги́лами вже тебе́ помі́тили.", 0)]),
]
SPK = {"N": ("oleksa", 0.90, 0.93, "preserved", "equalizer=f=140:t=q:w=1.0:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.6"),
       "O": ("mykyta", 0.85, 0.90, "shifted", "equalizer=f=230:t=q:w=1.0:g=2.2,equalizer=f=4200:t=q:w=1.0:g=-2.0")}
CH = ("highpass=f=75,afftdn=nr=9:nf=-48,{eq},deesser=i=0.35:m=0.5:f=0.5,"
      "acompressor=threshold=-21dB:ratio=2.2:attack=15:release=180:makeup=1,alimiter=limit=0.89:level=disabled")
tts = TTS(cache_folder=".", device="cpu"); info = []
def synth(text, spk):
    voice, pit, tem, fm, eq = SPK[spk]
    buf = io.BytesIO(); tts.tts(text.replace("’", "'"), voice, "model", buf); buf.seek(0)
    x, sr = sf.read(buf); x = (x.mean(1) if x.ndim > 1 else x).astype(np.float32); sf.write("/tmp/_r.wav", x, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_r.wav", "-af",
                    f"rubberband=pitch={pit}:tempo={tem}:formant={fm},aresample={SR},{CH.format(eq=eq)}", "/tmp/_p.wav"], check=True)
    y, _ = sf.read("/tmp/_p.wav"); y = y.astype(np.float32); idx = np.where(np.abs(y) > 0.01)[0]
    return y[max(0, idx[0] - int(0.04 * SR)):idx[-1] + int(0.12 * SR)]
prev_end = 0.0
for key, spk, start, disp, segs in L:
    parts = []
    for txt, pause in segs:
        parts.append(synth(txt, spk))
        if pause: parts.append(np.zeros(int(pause * SR), np.float32))
    y = np.concatenate(parts); dur = len(y) / SR
    start = max(start, prev_end + 0.5) if info else start
    sf.write(f"{OUT}/{key}.wav", y, SR)
    info.append(dict(key=key, spk=spk, start=round(start, 2), end=round(start + dur, 2), dur=round(dur, 2), text=disp,
                     stress=" ".join(sentence_to_stress(t.replace("’", "'"), stress_with_model) for t, _ in segs)))
    prev_end = start + dur; print(key, spk, info[-1]['start'], info[-1]['end'], flush=True)
json.dump(info, open(f"{OUT}/vo3.json", "w"), ensure_ascii=False, indent=1)
