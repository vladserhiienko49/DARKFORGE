"""English narration for the final reel: Kokoro-82M (offline) deep male voice (am_onyx/am_michael blend), phonemes checked by hand
(Godot fixed), then WORLD-vocoder ageing (lower f0, longer vocal tract, faint rasp, livelier contour) + chest EQ + small room.
run: KOKORO_DIR=<assets> embers/work/venv/bin/python final/tts_en.py [test]"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss, pyworld as pw
from kokoro_onnx import Kokoro
M = os.environ["KOKORO_DIR"]; OUT = "/home/user/DARKFORGE/final/vo"; TEST = "test" in sys.argv
# (english, ukrainian, speed, pause_after, expr, semitones, fall)
L = [
 ("I fell in love with dark fantasy.", "Я закохався в темне фентезі.", 0.88, 0.7, 1.35, -0.3, 0.10),
 ("Old kingdoms. Dangerous roads. Secrets better left unspoken.", "Старі королівства. Небезпечні дороги. Таємниці, яких краще не розкривати.", 0.9, 0.9, 1.4, 0.0, 0.08),
 ("And one day, I decided to build a world of my own.", "І одного дня я вирішив створити власний світ.", 0.9, 0.9, 1.4, 0.5, 0.10),
 ("Embers of the Spire.", "Embers of the Spire.", 0.84, 0.9, 1.3, -0.5, 0.12),
 ("Every land, every story, every character and quest... I imagined it all myself.", "Кожну землю, історію, персонажа й завдання… усе це я придумав сам.", 0.92, 0.6, 1.5, 0.6, 0.08),
 ("Claude Code and ChatGPT helped me turn those ideas into code, on the Godot engine.", "Claude Code та ChatGPT допомогли мені втілити ці ідеї в код на рушії Godot.", 0.94, 0.5, 1.3, 0.0, 0.08),
 ("But the ideas, the choices, the direction... those are mine.", "Але ідеї, рішення й напрямок — мої.", 0.9, 0.9, 1.5, 0.4, 0.14),
 ("I wanted it to become popular. I wanted people to walk through this world, and remember it.", "Я хотів, щоб гра стала популярною, щоб люди пройшли цим світом і запам'ятали його.", 0.9, 1.0, 1.45, 0.2, 0.12),
 ("Now I'm working on a new game.", "Зараз я працюю над новою грою.", 0.92, 0.45, 1.3, -0.4, 0.08),
 ("But I still return to Embers of the Spire, to test it and fix what's broken.", "Але я повертаюся до Embers of the Spire — тестую її й виправляю помилки.", 0.93, 0.9, 1.3, -0.3, 0.10),
 ("The game's website is linked in my profile.", "Сайт гри — за посиланням у шапці мого профілю.", 0.92, 0.8, 1.3, 0.2, 0.08),
 ("After all... every great world begins with someone's small idea.", "Адже кожен великий світ починається з чиєїсь маленької ідеї.", 0.84, 0.0, 1.5, -0.8, 0.22),
]
FIX = {"ɡˈɑːdɑːt": "ɡˈɑːdoʊ"}
k = Kokoro(os.path.join(M, "kokoro.onnx"), os.path.join(M, "voices.npz")); v = np.load(os.path.join(M, "voices.npz"))
voice = v["am_onyx"] * 0.65 + v["am_michael"] * 0.35
def sn(n, rate, seed):
    r = np.random.default_rng(seed); kk = max(2, int(n / rate)); a = r.normal(0, 1, kk + 2); return np.interp(np.linspace(0, kk, n), np.arange(kk + 2), a)
def age(x, sr, expr, st, fall, alpha=0.91, target=92.0):
    x = x.astype(np.float64); f0, t = pw.harvest(x, sr, f0_floor=55, f0_ceil=300, frame_period=5.0); f0 = pw.stonemask(x, f0, t, sr)
    sp = pw.cheaptrick(x, f0, t, sr); ap = pw.d4c(x, f0, t, sr); vv = f0 > 0; m = np.exp(np.mean(np.log(f0[vv])))
    f = np.zeros_like(f0); f[vv] = m * (f0[vv] / m) ** expr; idx = np.where(vv)[0]; kx = (idx - idx[0]) / max(1, idx[-1] - idx[0])
    f[idx] *= (1 + 0.03 * (1 - kx)) * (1 - fall * np.clip((kx - 0.72) / 0.28, 0, 1) ** 1.5)
    f *= (target / m) * 2 ** (st / 12); jit = 1 + 0.008 * sn(len(f), 28, 1) + 0.004 * sn(len(f), 6, 2); f[vv] *= jit[vv]
    nb = sp.shape[1]; src = np.arange(nb) / alpha; i0 = np.clip(src.astype(int), 0, nb - 2); w = (src - i0)[None, :]
    sp2 = np.exp((1 - w) * np.log(sp[:, i0] + 1e-16) + w * np.log(sp[:, np.clip(i0 + 1, 0, nb - 1)] + 1e-16)); ap2 = np.clip(ap ** 0.82, 0, 0.97)
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), sr, 5.0); return y.astype(np.float32)
def post(y, sr):
    y = y + 0.28 * ss.sosfilt(ss.butter(2, [80, 240], "band", fs=sr, output="sos"), y)
    y = ss.sosfilt(ss.butter(2, 65, "high", fs=sr, output="sos"), y); y = ss.sosfilt(ss.butter(4, 9500, "low", fs=sr, output="sos"), y)
    n = int(sr * 1.1); tt = np.arange(n) / sr; rng = np.random.default_rng(2); ir = rng.normal(0, 1, n) * np.exp(-tt / 0.26); ir[:int(.01 * sr)] = 0
    wet = np.pad(ss.fftconvolve(y, ir.astype(np.float32)), (0, 1))[: len(y) + n]
    out = np.concatenate([y, np.zeros(n)]) + wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * 0.12
    return (out / np.abs(out).max() * 0.89).astype(np.float32)
SEL = [0, 3, 10] if TEST else range(len(L)); info = []
for i in SEL:
    en, ua, spd, pause, expr, st, fall = L[i]
    ph = k.tokenizer.phonemize(en.replace("...", ","), "en-us")
    for a, b in FIX.items(): ph = ph.replace(a, b)
    x, sr = k.create(ph, voice=voice, speed=spd, lang="en-us", is_phonemes=True)
    sf.write("/tmp/_en.wav", x, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_en.wav", "-ar", "24000", "/tmp/_en24.wav"], check=True)
    x, sr = sf.read("/tmp/_en24.wav"); y = age(x, sr, expr, st, fall)
    sf.write("/tmp/_en2.wav", y, sr); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_en2.wav", "-ar", "48000", "/tmp/_en48.wav"], check=True)
    y, sr = sf.read("/tmp/_en48.wav"); y = post(y.astype(np.float32), sr)
    idx = np.where(np.abs(y) > 0.012)[0]; y = y[max(0, idx[0] - 600): min(len(y), idx[-1] + int(0.25 * 48000))]
    sf.write(f"{OUT}/{'t' if TEST else 'l'}{i:02d}.wav", y, 48000)
    info.append(dict(i=i, en=en, ua=ua, dur=round(len(y) / 48000, 3), pause=pause)); print(i, info[-1]["dur"], flush=True)
if not TEST: json.dump(info, open(f"{OUT}/lines.json", "w"), ensure_ascii=False, indent=1)
