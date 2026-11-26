"""Narration v3 (old mage): user's exact text, manual stress ('+' before stressed vowel), local Ukrainian VITS voice,
aged by combined pitch+formant lowering (bigger vocal tract), chest warmth, vocal-fry roughness, slower pace.
run: cd embers/work/cache && ../venv/bin/python ../../../embers2/vo3.py VOICE [test]"""
import os, sys, io, json, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss, librosa
from ukrainian_tts.tts import TTS
OUT = "/home/user/DARKFORGE/embers2/vo3"; os.makedirs(OUT, exist_ok=True)
VOICE = sys.argv[1]; TEST = len(sys.argv) > 2
LINES = [
 ("Знаєш… я завжди вірив, що найцікавіші історії народжуються не серед світла,", "Зн+аєш, я з+авжди в+ірив, що найцік+авіші іст+орії народж+уються не с+ередь св+ітла,"),
 ("а там, де воно давно згасло.", "а там, д+е воно+ давн+о згасл+о."),
 ("Саме тому я вирішив створити Embers of the Spire.", "С+аме том+у я вир+ішив створ+ити +Ембез оф зе Спа+йр."),
 ("Це світ темного фентезі — світ старих королівств, небезпечних доріг і таємниць,", "Ц+е св+іт т+емного ф+ентезі, св+іт стар+их корол+івств, небезп+ечних дор+іг і таємн+иць,"),
 ("які краще було б не розкривати.", "як+і кр+аще бул+о б не розкрив+ати."),
 ("Тут можна вирушити в подорож верхи, досліджувати землі, битися, виконувати завдання…", "Т+ут м+ожна вир+ушити в п+одорож верх+и, досл+іджувати землі+, б+итися, викон+увати завд+ання,"),
 ("і зустрічати вибори, наслідки яких можуть змінити твою історію.", "і зустріч+ати в+ибори, н+аслідки як+их м+ожуть змін+ити твою+ іст+орію."),
 ("А десь далеко височіє Eye Mountain…", "А д+есь дал+еко високі+є Ай М+аунтін."),
 ("Я створюю цю гру, бо хочу, щоб гравець не просто пройшов її.", "Я ств+орюю ц+ю гр+у, бо х+очу, щоб грав+ець не пр+осто пройш+ов її+."),
 ("Я хочу, щоб він відчув, ніби справді побував у цьому світі.", "Я х+очу, щоб в+ін відч+ув, н+ібито спр+авді побув+ав у ц+ьому св+іті."),
 ("Адже деякі історії… не закінчуються навіть після того, як згасає останнє багаття.", "Адж+е д+еякі іст+орії, не зак+інчуються н+авіть п+ісля того+, як згас+ає ост+аннє бага+ття."),
]
LINES[7] = (LINES[7][0], "А д+есь дал+еко високі+є Ай М+аунтін.".replace("високі+є", "височ+іє"))
LINES[5] = (LINES[5][0], LINES[5][1].replace("землі+", "земл+і"))
LINES[9] = (LINES[9][0], LINES[9][1].replace("побув+ав", "побув+ав"))
if TEST: LINES = [LINES[0], LINES[2], LINES[10]]
tts = TTS(cache_folder=".", device="cpu")
def age(x, sr):
    x = (x.mean(1) if x.ndim > 1 else x).astype(np.float32)
    sf.write("/tmp/_in.wav", x, sr)
    # pitch AND formants lowered together (bigger, older-sounding speaker), slightly slower
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_in.wav", "-af",
                    "rubberband=pitch=0.76:tempo=0.97:formant=shifted:pitchq=quality,aresample=48000", "/tmp/_out.wav"], check=True)
    y, sr = sf.read("/tmp/_out.wav"); y = y.astype(np.float32)
    t = np.arange(len(y)) / sr
    env = np.abs(ss.hilbert(y)); env = ss.sosfiltfilt(ss.butter(2, 15, "low", fs=sr, output="sos"), env); env /= env.max() + 1e-9
    # vocal-fry roughness: slow irregular amplitude modulation + band noise gated by the voice
    rng = np.random.default_rng(4)
    mod = 1 + 0.10 * np.sin(2 * np.pi * 38 * t + 3 * np.sin(2 * np.pi * 0.7 * t))
    y = y * mod
    nz = ss.sosfilt(ss.butter(3, [1500, 6000], "band", fs=sr, output="sos"), rng.normal(0, 1, len(y))).astype(np.float32)
    y = y + nz * env * 0.03 * np.abs(y).max()
    y = y + 0.45 * ss.sosfilt(ss.butter(2, [90, 260], "band", fs=sr, output="sos"), y)      # chest
    y = ss.sosfilt(ss.butter(4, 8000, "low", fs=sr, output="sos"), y)
    n = int(sr * 1.2); tt = np.arange(n) / sr; ir = rng.normal(0, 1, n) * np.exp(-tt / 0.3); ir[:int(.012 * sr)] = 0
    wet = np.pad(ss.fftconvolve(y, ir.astype(np.float32)), (0, 1))[: len(y) + n]
    out = np.concatenate([y, np.zeros(n)]) + wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * 0.14
    return (out / np.abs(out).max() * 0.89).astype(np.float32)
info = []
for i, (clean, st) in enumerate(LINES):
    buf = io.BytesIO(); tts.tts(st, VOICE, "model", buf); buf.seek(0)
    x, sr = sf.read(buf); y = age(x, sr)
    idx = np.where(np.abs(y) > 0.012)[0]; y = y[: min(len(y), idx[-1] + int(0.3 * 48000))]
    tag = "t" if TEST else "l"
    sf.write(f"{OUT}/{tag}_{VOICE}_{i:02d}.wav", y, 48000)
    f0, _, _ = librosa.pyin(y[::2], fmin=50, fmax=250, sr=24000)
    info.append({"i": i, "text": clean, "dur": round(len(y) / 48000, 3)})
    print(VOICE, i, info[-1]["dur"], "f0med", round(float(np.nanmedian(f0)), 1), flush=True)
if not TEST: json.dump(info, open(f"{OUT}/lines_{VOICE}.json", "w"), ensure_ascii=False, indent=1)
