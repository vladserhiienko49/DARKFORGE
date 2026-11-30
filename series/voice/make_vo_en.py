"""EN VO for ep.1: narrator (Kokoro am_onyx, clean, deepened) + Orest (British elder blend + WORLD ageing/rasp). Knight silent.
run: cd embers/work/cache && KOKORO_DIR=<assets> ../venv/bin/python make_vo_en.py"""
import os, json, subprocess, numpy as np, soundfile as sf, scipy.signal as ss, pyworld as pw
from kokoro_onnx import Kokoro
M = os.environ["KOKORO_DIR"]; OUT = "/home/user/DARKFORGE/series/ep01/vo_en"; SR = 48000
L = [
 ("n01", "N", 3.5, "But everything began somewhere else.", [("But everything began somewhere else.", 0)]),
 ("n02", "N", 7.2, "Cold stone beneath your back.", [("Cold stone... beneath your back.", 0)]),
 ("n03", "N", 12.9, "You don't remember how you ended up in the Dungeons.", [("You don't remember how you ended up... in the Dungeons.", 0)]),
 ("n04", "N", 17.4, "Find the Oathstone.", [("Find the Oathstone.", 0)]),
 ("n05", "N", 19.9, "It will show you the way out.", [("It will show you the way out.", 0)]),
 ("n06", "N", 22.3, "To the Principality.", [("To the Principality.", 0)]),
 ("n07", "N", 24.1, "Or to the Black Mountain.", [("Or to the Black Mountain.", 0)]),
 ("n08", "N", 27.2, "You choose the Black Mountain.", [("You choose the Black Mountain.", 0)]),
 ("n09", "N", 37.6, "Outside, a lamplighter named Orest was already waiting.", [("Outside, a lamplighter named Orest was already waiting.", 0)]),
 ("o10", "O", 42.3, "See those lights along the road?", [("See those lights along the road?", 0)]),
 ("o11", "O", 45.6, "I've been lighting them every night since the Crown fell.", [("I've been lighting them every night, since the Crown fell.", 0)]),
 ("o12", "O", 50.8, "Now they're going out.", [("Now they're going out.", 0)]),
 ("o13", "O", 53.3, "Bring me some oil... and drive those dead things away.", [("Bring me some oil.", 0.85), ("And drive those dead things away.", 0)]),
 ("o14", "O", 57.6, "Then I'll give you my old lantern.", [("Then I'll give you my old lantern.", 0)]),
 ("n16", "N", 62.2, "Oil. At the Forgotten Cemetery.", [("Oil.", 0.5), ("At the Forgotten Cemetery.", 0)]),
 ("n17", "N", 68.6, "You see the sky again.", [("You see the sky again.", 0)]),
 ("n18", "N", 70.9, "The Black Mountain rises in the northwest.", [("The Black Mountain rises in the northwest.", 0)]),
 ("n19", "N", 75.6, "Its Eye pulses faintly.", [("Its Eye... pulses faintly.", 0)]),
 ("n20", "N", 80.8, "The guards among the graves have already spotted you.", [("The guards among the graves... have already spotted you.", 0)]),
]
k = Kokoro(os.path.join(M, "kokoro.onnx"), os.path.join(M, "voices.npz")); v = np.load(os.path.join(M, "voices.npz"))
VN = v["am_onyx"]; VO_ = v["bm_george"] * 0.65 + v["am_michael"] * 0.35
def sn(n, rate, seed):
    r = np.random.default_rng(seed); kk = max(2, int(n / rate)); a = r.normal(0, 1, kk + 2); return np.interp(np.linspace(0, kk, n), np.arange(kk + 2), a)
def age(x, sr, expr=1.25, target=98.0, alpha=0.90, rasp=0.88):
    x = x.astype(np.float64); f0, t = pw.harvest(x, sr, f0_floor=55, f0_ceil=300, frame_period=5.0); f0 = pw.stonemask(x, f0, t, sr)
    sp = pw.cheaptrick(x, f0, t, sr); ap = pw.d4c(x, f0, t, sr); vv = f0 > 0; m = np.exp(np.mean(np.log(f0[vv])))
    f = np.zeros_like(f0); f[vv] = m * (f0[vv] / m) ** expr; idx = np.where(vv)[0]; kx = (idx - idx[0]) / max(1, idx[-1] - idx[0])
    f[idx] *= (1 + 0.03 * (1 - kx)) * (1 - 0.10 * np.clip((kx - 0.75) / 0.25, 0, 1) ** 1.5)
    f *= target / m; f[vv] *= (1 + 0.010 * sn(len(f), 24, 1) + 0.005 * sn(len(f), 6, 2))[vv]
    nb = sp.shape[1]; src = np.arange(nb) / alpha; i0 = np.clip(src.astype(int), 0, nb - 2); w = (src - i0)[None, :]
    sp2 = np.exp((1 - w) * np.log(sp[:, i0] + 1e-16) + w * np.log(sp[:, np.clip(i0 + 1, 0, nb - 1)] + 1e-16)); ap2 = np.clip(ap ** rasp, 0, 0.97)
    return pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), sr, 5.0).astype(np.float32)
CH = {"N": "highpass=f=70,equalizer=f=130:t=q:w=1.0:g=2.5,equalizer=f=3000:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=2.4:attack=12:release=160:makeup=1,alimiter=limit=0.89:level=disabled",
      "O": "highpass=f=80,equalizer=f=220:t=q:w=1.0:g=2.0,equalizer=f=4500:t=q:w=1.0:g=-3.5,lowpass=f=7500,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=2.0:attack=15:release=180:makeup=1,alimiter=limit=0.89:level=disabled"}
def synth(text, spk):
    ph = k.tokenizer.phonemize(text, "en-us").replace("ˈɔːɹɛst", "ˈɔɹɛst")
    if spk == "N":
        x, sr = k.create(ph, voice=VN, speed=0.86, lang="en-us", is_phonemes=True); pit = 0.93
    else:
        x, sr = k.create(ph, voice=VO_, speed=0.88, lang="en-us", is_phonemes=True)
        x = age(np.asarray(x, np.float32), sr); pit = 1.0
    sf.write("/tmp/_e.wav", x, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_e.wav", "-af", f"rubberband=pitch={pit}:formant=preserved,aresample={SR},{CH[spk]}", "/tmp/_p.wav"], check=True)
    y, _ = sf.read("/tmp/_p.wav"); y = y.astype(np.float32); idx = np.where(np.abs(y) > 0.01)[0]
    return y[max(0, idx[0] - int(0.04 * SR)):idx[-1] + int(0.12 * SR)]
info = []; prev_end = 0.0
for key, spk, start, disp, segs in L:
    parts = []
    for txt, pause in segs:
        parts.append(synth(txt, spk))
        if pause: parts.append(np.zeros(int(pause * SR), np.float32))
    y = np.concatenate(parts); dur = len(y) / SR; start = max(start, prev_end + 0.45) if info else start
    sf.write(f"{OUT}/{key}.wav", y, SR)
    info.append(dict(key=key, spk=spk, start=round(start, 2), end=round(start + dur, 2), dur=round(dur, 2), text=disp)); prev_end = start + dur
    print(key, spk, info[-1]['start'], info[-1]['end'], flush=True)
json.dump(info, open(f"{OUT}/vo_en.json", "w"), ensure_ascii=False, indent=1)
