"""Voiceover: Kokoro-82M (offline, Apache-2.0) -> processed WAV per line."""
import os, sys, subprocess, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M = os.environ["KOKORO_DIR"]
OUT = os.path.join(os.path.dirname(__file__), "vo"); os.makedirs(OUT, exist_ok=True)
LINES = [
    "Every world begins with a dream.",
    "Mine began with a single idea.",
    "I built this world from nothing.",
    "Its lands.",
    "Its stories.",
    "Its battles.",
    "And I'm still building.",
    "I made this game for you.",
    "I'm sharing my journey, my progress, and my world with you.",
    "You can follow the project on GitHub.",
    "But remember...",
    "This world is not finished.",
    "And neither am I.",
    "Welcome to DARKFORGE.",
]
k = Kokoro(os.path.join(M, "kokoro.onnx"), os.path.join(M, "voices.npz"))
v = np.load(os.path.join(M, "voices.npz"))
voice = v["am_onyx"] * 0.6 + v["am_michael"] * 0.4
info = []
for i, txt in enumerate(LINES):
    t = txt.replace("DARKFORGE", "Dark Forge")
    s, sr = k.create(t, voice=voice, speed=0.86, lang="en-us")
    raw = os.path.join(OUT, f"l{i:02d}_raw.wav"); sf.write(raw, s, sr)
    out = os.path.join(OUT, f"l{i:02d}.wav")
    af = ("rubberband=pitch=0.92:formant=preserved,highpass=f=60,equalizer=f=160:t=q:w=1.0:g=3,"
          "equalizer=f=3000:t=q:w=1.5:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=120,aresample=48000")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ac", "1", out], check=True)
    d, _ = sf.read(out)
    a = np.abs(d); nz = np.nonzero(a > a.max() * 0.02)[0]
    d = d[max(0, nz[0] - 1200):nz[-1] + 3000]
    sf.write(out, d / np.abs(d).max() * 0.9, 48000)
    info.append(dict(i=i, text=txt, dur=round(len(d) / 48000, 3)))
    print(i, info[-1]["dur"], txt)
json.dump(info, open(os.path.join(OUT, "lines.json"), "w"), indent=1)
