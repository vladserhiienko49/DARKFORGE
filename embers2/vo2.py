"""Narration v2: Ukrainian TTS (robinhad/ukrainian-tts, VITS) with MANUAL stress marks ('+' before the stressed vowel)
and only gentle ageing (small pitch drop with formants preserved, faint rasp, warm EQ). No saturation/tempo hacks.
run: cd embers/work/cache && ../venv/bin/python ../../embers2/vo2.py [voice]"""
import os, sys, io, json, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
from ukrainian_tts.tts import TTS
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo"); os.makedirs(OUT, exist_ok=True)
VOICE = sys.argv[1] if len(sys.argv) > 1 else "dmytro"
LINES = [  # (clean subtitle text, stressed text)
 ("Кажуть, на Чорній Горі прокинулось Око.", "К+ажуть, на Ч+орній Г+орі прокин+улось +Око."),
 ("Я пам'ятаю ті землі, коли вони ще були королівством.", "Я пам'+ятаю ті земл+і, кол+и вон+и ще були+ корол+івством."),
 ("Тепер там лише попіл, руїни і ліхтарі, що гаснуть один за одним.", "Теп+ер там л+ише п+опіл, ру+їни і ліхтар+і, що г+аснуть од+ин за одн+им."),
 ("Я не хотів чергової історії про героя. Я хотів світ, де сам не знаєш, кому вірити.", "Я не хот+ів ч+ергової іст+орії про гер+оя. Я хот+ів світ, де сам не зн+аєш, ком+у в+ірити."),
 ("Темне фентезі — бо в темряві вогонь цінніший. Мене надихнули старі ігри: грубі, дивні, моторошні.", "Т+емне ф+ентезі, бо в т+емряві вог+онь ц+інніший. Мен+е надихн+ули стар+і +ігри: груб+і, д+ивні, мот+орошні."),
 ("Ти прокинешся в селі, де гаснуть ліхтарі. Дороги, туман, руїни, бої, кінь і клаптики старої мапи.", "Ти прокин+ешся в сел+і, де г+аснуть ліхтар+і. Дор+оги, тум+ан, ру+їни, бо+ї, кінь і кл+аптики стар+ої м+апи."),
 ("І кожен вибір матиме свою ціну.", "І к+ожен в+ибір м+атиме свою+ ц+ілу."),
 ("Але я так і не сказав найголовнішого... Чому Око дивиться саме на тебе?", "Ал+е я так і не сказ+ав найголовн+ішого. Чом+у +Око д+ивиться с+аме на тебе+?"),
]
LINES[6] = (LINES[6][0], "І к+ожен в+ибір м+атиме свою+ ц+іну.")
tts = TTS(cache_folder=".", device="cpu")
def age(x, sr):
    x = x.astype(np.float32); x = x.mean(1) if x.ndim > 1 else x
    sf.write("/tmp/_in.wav", x, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_in.wav", "-af",
                    "rubberband=pitch=0.94:formant=preserved:pitchq=quality,aresample=48000", "/tmp/_out.wav"], check=True)
    y, sr = sf.read("/tmp/_out.wav"); y = y.astype(np.float32)
    env = np.abs(ss.hilbert(y)); env = ss.sosfiltfilt(ss.butter(2, 15, "low", fs=sr, output="sos"), env); env /= env.max() + 1e-9
    nz = ss.sosfilt(ss.butter(3, [2500, 7000], "band", fs=sr, output="sos"), np.random.default_rng(1).normal(0, 1, len(y))).astype(np.float32)
    y = y + nz * env * 0.012 * np.abs(y).max()
    y = y + 0.28 * ss.sosfilt(ss.butter(2, 200, "low", fs=sr, output="sos"), y)
    y = ss.sosfilt(ss.butter(4, 9000, "low", fs=sr, output="sos"), y)
    n = int(sr * 1.0); t = np.arange(n) / sr; ir = np.random.default_rng(2).normal(0, 1, n) * np.exp(-t / 0.25); ir[:int(.01 * sr)] = 0
    wet = np.pad(ss.fftconvolve(y, ir.astype(np.float32)), (0, 1))[: len(y) + n]
    out = np.concatenate([y, np.zeros(n)]) + wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * 0.12
    return (out / np.abs(out).max() * 0.89).astype(np.float32)
info = []
for i, (clean, st) in enumerate(LINES):
    buf = io.BytesIO(); tts.tts(st, VOICE, "model", buf); buf.seek(0)
    x, sr = sf.read(buf); y = age(x, sr)
    idx = np.where(np.abs(y) > 0.012)[0]; y = y[: min(len(y), idx[-1] + int(0.3 * 48000))]
    sf.write(os.path.join(OUT, f"{VOICE}_{i:02d}.wav"), y, 48000)
    info.append({"i": i, "text": clean, "dur": round(len(y) / 48000, 3)}); print(i, info[-1]["dur"], flush=True)
json.dump(info, open(os.path.join(OUT, f"lines_{VOICE}.json"), "w"), ensure_ascii=False, indent=1)
