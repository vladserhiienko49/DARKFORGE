"""Narration v4 — old mage, new text. Ukrainian VITS (robinhad/ukrainian-tts) + WORLD-vocoder voice transformation:
lower f0 with a LONGER vocal tract (formants warped down), livelier intonation (f0 deviation exaggerated per phrase),
sentence-final falls, faint irregular jitter, extra aperiodicity (rasp). Manual stress marks ('+' before the stressed vowel).
run: cd embers/work/cache && ../venv/bin/python /home/user/DARKFORGE/embers3/vo4.py [voice] [test]"""
import os, sys, io, json, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss, pyworld as pw
from ukrainian_tts.tts import TTS
OUT = "/home/user/DARKFORGE/embers3/vo_s"; VOICE = sys.argv[1] if len(sys.argv) > 1 else "dmytro"; TEST = "test" in sys.argv
# (subtitle text, stressed text, pause_after_s, expr, semitone_shift, tempo, end_fall)
P = [
 ("Знаєте… я побачив багато відео про темне фентезі. І так захопився, що вирішив створити власну гру.",
  "Зн+аєте. Я поб+ачив баг+ато від+ео пр+о т+емне ф+ентезі. І т+ак захопив+ся, щ+о вир+ішив створ+ити вл+асну гр+у.", 0.9, 1.45, -0.5, 0.95, 0.10),
 ("Так з'явилася Embers of the Spire.", "Т+ак з'яв+илася +Ембез оф зе Спа+йр.", 0.8, 1.5, 0.5, 0.95, 0.08),
 ("Світ, сценарій, персонажів і всі завдання вигадав я сам.", "Св+іт, сцен+арій, персон+ажів і вс+і завд+ання вигад+ав я с+ам.", 0.4, 1.5, 0.8, 0.98, 0.06),
 ("А втілити ці ідеї в код мені допомагали Claude Code та ChatGPT.", "А втіл+ити ц+і ід+еї в к+од мен+і допомаг+али Кл+од К+оуд та Чат Дж+і-П+і-Т+і.", 0.9, 1.35, 0.0, 0.98, 0.10),
 ("Гра зроблена на Godot.", "Гр+а зр+облена на Год+о.", 0.7, 1.3, 0.0, 0.97, 0.06),
 ("Я хотів, щоб вона стала популярною, і щоб люди побували в цьому світі.", "Я хот+ів, щоб вон+а ст+ала попул+ярною, і щ+об л+юди побув+али в ц+ьому св+іті.", 0.9, 1.5, 0.4, 0.97, 0.12),
 ("Зараз я працюю над новою грою, але час від часу повертаюся до Embers of the Spire, тестую її, виправляю помилки.",
  "З+араз я пр+ацюю н+ад нов+ою гр+ою, ал+е ч+ас від ч+асу повертаюс+я до +Ембез оф зе Спа+йр, тест+ую +її, випр+авляю пом+илки.", 0.8, 1.3, -0.5, 0.93, 0.10),
 ("Сайт гри — за посиланням у шапці мого профілю.", "С+айт гр+и, за посил+анням у ш+апці мог+о проф+ілю.", 0.8, 1.35, 0.2, 0.96, 0.08),
 ("Адже кожен великий світ колись починався з маленької ідеї…", "Адж+е к+ожен вел+икий св+іт кол+ись почин+ався з мал+енької ід+еї.", 0.0, 1.5, -0.8, 0.86, 0.22),
]
if TEST: P = [P[0], P[8], P[15]]
tts = TTS(cache_folder=".", device="cpu")
def smooth_noise(n, rate, seed):
    r = np.random.default_rng(seed); k = max(2, int(n / rate)); v = r.normal(0, 1, k + 2)
    return np.interp(np.linspace(0, k, n), np.arange(k + 2), v)
def transform(x, sr, expr, st, fall, alpha=0.88, target=88.0):
    x = (x.mean(1) if x.ndim > 1 else x).astype(np.float64)
    f0, t = pw.harvest(x, sr, f0_floor=60, f0_ceil=320, frame_period=5.0); f0 = pw.stonemask(x, f0, t, sr)
    sp = pw.cheaptrick(x, f0, t, sr); ap = pw.d4c(x, f0, t, sr)
    v = f0 > 0; m = np.exp(np.mean(np.log(f0[v])))
    # loose declination + exaggerated deviation
    f = np.zeros_like(f0); f[v] = m * (f0[v] / m) ** expr
    idx = np.where(v)[0]; k = (idx - idx[0]) / max(1, idx[-1] - idx[0])
    f[idx] *= (1 + 0.04 * (1 - k)) * (1 - fall * np.clip((k - 0.72) / 0.28, 0, 1) ** 1.5)
    f *= (target / m) * 2 ** (st / 12)
    jit = 1 + 0.012 * smooth_noise(len(f), 28, 1) + 0.006 * smooth_noise(len(f), 6, 2); f[v] *= jit[v]
    # formants down: sp'(f) = sp(f / alpha)
    nb = sp.shape[1]; src = np.arange(nb) / alpha; i0 = np.clip(src.astype(int), 0, nb - 2); w = (src - i0)[None, :]
    sp2 = np.exp((1 - w) * np.log(sp[:, i0] + 1e-16) + w * np.log(sp[:, np.clip(i0 + 1, 0, nb - 1)] + 1e-16))
    ap2 = np.clip(ap ** 0.78, 0, 0.97)
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), sr, 5.0)
    return y.astype(np.float32), sr
def post(y, sr, tempo):
    sf.write("/tmp/_v4in.wav", y, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_v4in.wav", "-af", f"rubberband=tempo={min(1.06, tempo * 1.08):.3f}:pitch=1.0:formant=preserved:pitchq=quality,aresample=48000", "/tmp/_v4out.wav"], check=True)
    y, sr = sf.read("/tmp/_v4out.wav"); y = y.astype(np.float32)
    y = y + 0.30 * ss.sosfilt(ss.butter(2, [80, 240], "band", fs=sr, output="sos"), y)
    y = ss.sosfilt(ss.butter(2, 70, "high", fs=sr, output="sos"), y); y = ss.sosfilt(ss.butter(4, 9500, "low", fs=sr, output="sos"), y)
    n = int(sr * 1.1); tt = np.arange(n) / sr; rng = np.random.default_rng(2); ir = rng.normal(0, 1, n) * np.exp(-tt / 0.26); ir[:int(.01 * sr)] = 0
    wet = np.pad(ss.fftconvolve(y, ir.astype(np.float32)), (0, 1))[: len(y) + n]
    out = np.concatenate([y, np.zeros(n)]) + wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * 0.12
    return (out / np.abs(out).max() * 0.89).astype(np.float32)
info = []
for i, (clean, st_txt, pause, expr, st, tempo, fall) in enumerate(P):
    buf = io.BytesIO(); tts.tts(st_txt, VOICE, "model", buf); buf.seek(0)
    x, sr = sf.read(buf); y, sr = transform(x, sr, expr, st, fall); y = post(y, sr, tempo)
    idx = np.where(np.abs(y) > 0.012)[0]; y = y[: min(len(y), idx[-1] + int(0.25 * 48000))]
    tag = "t" if TEST else "l"; sf.write(f"{OUT}/{tag}{i:02d}.wav", y, 48000)
    info.append({"i": i, "text": clean, "dur": round(len(y) / 48000, 3), "pause": pause}); print(i, info[-1]["dur"], flush=True)
json.dump(info, open(f"{OUT}/lines{'_test' if TEST else ''}.json", "w"), ensure_ascii=False, indent=1)
