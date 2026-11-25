"""Generate voice lines with Kokoro (offline) and process them (deeper, gritty)."""
import os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
A = os.environ["DF_ASSETS"]; OUT = os.path.join(A, "..", "vo"); os.makedirs(OUT, exist_ok=True)
k = Kokoro(os.path.join(A, "kokoro.onnx"), os.path.join(A, "voices.npz"))
LINES = {"knight": "You shouldn't be here.", "built": "He built this world.", "why": "But he never told me why."}
voice = np.load(os.path.join(A, "voices.npz"))
mix = voice["am_onyx"] * 0.7 + voice["am_fenrir"] * 0.3
for name, txt in LINES.items():
    s, sr = k.create(txt, voice=mix, speed=0.80, lang="en-us")
    raw = os.path.join(OUT, name + "_raw.wav"); sf.write(raw, s, sr)
    out = os.path.join(OUT, name + ".wav")
    af = ("rubberband=pitch=0.84:formant=preserved,"
          "highpass=f=55,equalizer=f=140:t=q:w=1.2:g=5,equalizer=f=3200:t=q:w=1.5:g=2,"
          "acompressor=threshold=-20dB:ratio=4:attack=5:release=80,"
          "aresample=48000")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ac", "1", out], check=True)
    d, _ = sf.read(out); print(name, round(len(d) / 48000, 2))
