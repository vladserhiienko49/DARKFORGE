"""Narrator voice concept test. run: cd embers/work/cache && ../venv/bin/python /home/user/DARKFORGE/series/voice/vo_test.py"""
import io, sys
sys.path.insert(0, "/home/user/DARKFORGE/series/voice")
import soundfile as sf
from ukrainian_tts.tts import TTS
from vo_lib import transform, post
OUT = "/home/user/DARKFORGE/series/voice/tests"
L = [("a", "К+олись ц+е корол+івство м+ало +ім'+я. Теп+ер н+авіть кам+іння забул+о йог+о."),
     ("b", "Ти не пов+инен б+ув сюд+и прих+одити.")]
# (tag, voice, target_f0, formant_alpha, expr, tempo, fall)
V = [("A_dmytro", "dmytro", 80.0, 0.84, 1.35, 0.88, 0.14),
     ("B_mykyta", "mykyta", 80.0, 0.84, 1.35, 0.88, 0.14),
     ("C_oleksa", "oleksa", 80.0, 0.84, 1.35, 0.88, 0.14)]
tts = TTS(cache_folder=".", device="cpu")
for tag, voice, f0, al, ex, tp, fl in V:
    for k, txt in L:
        buf = io.BytesIO(); tts.tts(txt, voice, "model", buf); buf.seek(0)
        x, sr = sf.read(buf); y, sr = transform(x, sr, ex, 0.0, fl, alpha=al, target=f0); y = post(y, sr, tp)
        sf.write(f"{OUT}/{tag}_{k}.wav", y, 48000); print(tag, k, round(len(y) / 48000, 2), flush=True)
