"""Аналіз пісні: темп, біти, такти, секції, вокальна активність.
python3 analyze.py song.mp3 out_dir  -> analysis.json + analysis.png"""
import json, sys
from pathlib import Path
import numpy as np
import librosa, librosa.display
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
y, sr = librosa.load(src, sr=22050)
hop = 256
dur = len(y) / sr
onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
tempo, beats = librosa.beat.beat_track(onset_envelope=onset, sr=sr, hop_length=hop, units="time")
# вокал: відокремлення повторюваного акомпанементу (nn_filter)
S, _ = librosa.magphase(librosa.stft(y, hop_length=512))
bg = librosa.decompose.nn_filter(S, aggregate=np.median, metric="cosine", width=int(librosa.time_to_frames(2, sr=sr, hop_length=512)))
bg = np.minimum(S, bg)
mask = librosa.util.softmask(S - bg, 8 * bg, power=2)
fg = mask * S
f = librosa.fft_frequencies(sr=sr)
band = (f > 250) & (f < 3500)
voc = fg[band].sum(0) / (S[band].sum(0) + 1e-9)
vocr = np.convolve(voc, np.ones(4) / 4, "same")
voc = np.convolve(voc, np.ones(15) / 15, "same")
vt = librosa.frames_to_time(np.arange(len(voc)), sr=sr, hop_length=512)
rms = librosa.feature.rms(y=y, hop_length=512)[0]
bass = S[(f > 30) & (f < 150)].sum(0)
rt = vt[: len(rms)]
chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=512)
mfcc = librosa.feature.mfcc(y=y, sr=sr, hop_length=512, n_mfcc=13)
bf = librosa.time_to_frames(beats, sr=sr, hop_length=512)
feat = np.vstack([librosa.util.normalize(librosa.util.sync(chroma, bf), axis=0),
                  librosa.util.normalize(librosa.util.sync(mfcc, bf), axis=1)])
rec = librosa.segment.recurrence_matrix(feat, mode="affinity", sym=True)
json.dump({"duration": dur, "tempo": float(np.atleast_1d(tempo)[0]), "beats": [round(float(b), 3) for b in beats],
           "onset_fps": sr / hop, "onset": [round(float(v), 3) for v in onset / onset.max()],
           "env_fps": sr / 512, "rms": [round(float(v), 4) for v in rms / rms.max()],
           "bass": [round(float(v), 4) for v in bass / bass.max()], "voc": [round(float(v), 4) for v in voc],
           "vocr": [round(float(v), 4) for v in vocr]},
          open(out / "analysis.json", "w"))
fig, ax = plt.subplots(4, 1, figsize=(22, 13))
for a, (t, v, n) in zip(ax, ((rt, rms, "гучність"), (rt, bass[:len(rt)], "бас"), (vt, voc, "вокал (оцінка)"))):
    a.plot(t, v, lw=.6); a.set_title(n); a.set_xlim(0, dur); a.set_xticks(np.arange(0, dur, 5))
ax[3].imshow(librosa.amplitude_to_db(S, ref=np.max)[:200], aspect="auto", origin="lower", extent=[0, dur, 0, 200])
ax[3].set_xticks(np.arange(0, dur, 5))
plt.tight_layout(); plt.savefig(out / "analysis.png", dpi=80)
plt.figure(figsize=(10, 10)); plt.imshow(rec, origin="lower", extent=[0, dur, 0, dur], cmap="magma")
plt.xticks(np.arange(0, dur, 10)); plt.yticks(np.arange(0, dur, 10)); plt.tight_layout(); plt.savefig(out / "ssm.png", dpi=110)
ib = np.diff(beats)
print(f"dur={dur:.3f} tempo={float(np.atleast_1d(tempo)[0]):.2f} beats={len(beats)} median_ibi={np.median(ib):.4f} std={ib.std():.4f} first={beats[:10].round(2)}")
