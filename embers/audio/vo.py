"""Narration for the Embers of the Spire story reel: Ukrainian TTS (robinhad/ukrainian-tts, voice Dmytro),
aged into a calm old storyteller (lower pitch, slight rasp, warm EQ, small room).
run with the venv python from the folder holding model.pth etc:  cd work/cache && ../venv/bin/python ../../audio/vo.py"""
import os, sys, json, subprocess, io
import numpy as np, soundfile as sf, scipy.signal as ss
from ukrainian_tts.tts import TTS

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo")
LINES = [
    "Я пам'ятаю час, коли ці землі ще не були такими тихими.",
    "Тут стояло королівство. Тепер лишилися попіл, руїни, і ліхтарі, що гаснуть.",
    "Я не хотів історії про героя. Я хотів місце, де ти не знаєш, кому вірити.",
    "Чому темне фентезі? Бо лише в темряві видно вогонь. А ідея родом зі старих ігор. Грубих, дивних, і тому живих.",
    "Ти прокинешся в селі, де гаснуть ліхтарі. Дороги, руїни, бої, клаптики мапи, і кінь. І кожен вибір матиме ціну.",
    "Але є гора, про яку навіть старі книги мовчать.",
    "Кажуть, на ній прокинулось Око. І воно дивиться у відповідь.",
]
SR = 48000
os.makedirs(OUT, exist_ok=True)
tts = TTS(cache_folder=".", device="cpu")

def age(x, sr):
    x = x.astype(np.float32)
    if x.ndim > 1: x = x.mean(1)
    sf.write("/tmp/_v_in.wav", x, sr)
    # pitch down ~1.6 semitones, slightly slower, keep formants natural-ish
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_v_in.wav", "-af",
                    "rubberband=pitch=0.91:tempo=1.0:formant=preserved:pitchq=quality,aresample=48000", "/tmp/_v_out.wav"], check=True)
    y, sr = sf.read("/tmp/_v_out.wav"); y = y.astype(np.float32)
    if y.ndim > 1: y = y.mean(1)
    # envelope for rasp
    env = np.abs(ss.hilbert(y)); env = ss.sosfiltfilt(ss.butter(2, 18, "low", fs=sr, output="sos"), env)
    env = env / (env.max() + 1e-9)
    rng = np.random.default_rng(5)
    noise = rng.normal(0, 1, len(y)).astype(np.float32)
    noise = ss.sosfilt(ss.butter(3, [1800, 6500], "band", fs=sr, output="sos"), noise)
    y = y + noise * env * 0.045 * np.abs(y).max()
    y = np.tanh(y * 1.5) / 1.5                                   # mild hoarse saturation
    y = ss.sosfilt(ss.butter(2, 120, "high", fs=sr, output="sos"), y)
    low = ss.sosfilt(ss.butter(2, 220, "low", fs=sr, output="sos"), y); y = y + 0.35 * low   # warmth
    y = ss.sosfilt(ss.butter(4, 7800, "low", fs=sr, output="sos"), y)
    # small room
    n = int(sr * 1.4); t = np.arange(n) / sr
    ir = rng.normal(0, 1, n) * np.exp(-t / 0.33); ir[:int(0.012 * sr)] = 0
    wet = np.pad(ss.fftconvolve(y, ir.astype(np.float32)), (0, 1))[: len(y) + n]
    wet = wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * 0.55
    out = np.concatenate([y, np.zeros(n)]) + wet * 0.30
    out = out / np.abs(out).max() * 0.89
    return out.astype(np.float32)

info = []
for i, txt in enumerate(LINES):
    buf = io.BytesIO(); tts.tts(txt, "dmytro", "model", buf); buf.seek(0)
    x, sr = sf.read(buf)
    y = age(x, sr)
    # trim trailing silence (keep a little tail)
    idx = np.where(np.abs(y) > 0.012)[0]
    y = y[: min(len(y), idx[-1] + int(0.3 * SR))]
    sf.write(os.path.join(OUT, f"l{i:02d}.wav"), y, SR)
    dur = len(y) / SR
    info.append({"i": i, "text": txt, "dur": round(dur, 3)})
    print(i, round(dur, 2), flush=True)
json.dump(info, open(os.path.join(OUT, "lines.json"), "w"), ensure_ascii=False, indent=1)
