"""Перевірка дубля: той самий голос, той самий тон, правильні слова."""
import difflib
import re
from pathlib import Path

import numpy as np
import parselmouth
import soundfile as sf
import soxr
import torch
from faster_whisper import WhisperModel
from speechbrain.inference.speaker import EncoderClassifier

HERE = Path(__file__).resolve().parent
CACHE = Path.home() / ".cache" / "lazar-qc"


def _mono16k(wav: np.ndarray, sr: int) -> np.ndarray:
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    if sr != 16000:
        wav = soxr.resample(wav, sr, 16000)
    return wav.astype(np.float32)


def _voiced(x: np.ndarray) -> np.ndarray:
    fr = x[: len(x) // 480 * 480].reshape(-1, 480)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)
    return fr[db > np.percentile(db, 95) - 35].reshape(-1)


def _words(text: str) -> str:
    text = text.lower().replace("\u0301", "").replace("ё", "е")
    return " ".join(re.sub(r"[^а-я0-9]+", " ", text).split())


class Checker:
    def __init__(self):
        self.ecapa = EncoderClassifier.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb", savedir=str(CACHE / "ecapa"))
        self.asr = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
        wav, sr = sf.read(HERE / "reference.wav", dtype="float32")
        self.anchor = self.embed(_voiced(_mono16k(wav, sr)))

    def embed(self, x: np.ndarray) -> np.ndarray:
        with torch.no_grad():
            e = self.ecapa.encode_batch(torch.from_numpy(x.copy())[None])[0, 0].numpy()
        return e / np.linalg.norm(e)

    def check(self, wav: np.ndarray, sr: int, text: str) -> dict:
        x = _mono16k(np.asarray(wav, dtype=np.float32), sr)
        v = _voiced(x)
        pitch = parselmouth.Sound(v.astype(np.float64), 16000).to_pitch_ac(
            time_step=0.01, pitch_floor=60, pitch_ceiling=350, very_accurate=True)
        f0 = pitch.selected_array["frequency"]
        f0 = f0[f0 > 0]
        segments, _ = self.asr.transcribe(x, language="ru")
        heard = _words(" ".join(s.text for s in segments))
        return {
            "similarity": round(float(self.embed(v) @ self.anchor), 3),
            "f0": round(float(np.median(f0))) if len(f0) else 0,
            "words": round(difflib.SequenceMatcher(None, _words(text), heard).ratio(), 3),
            "seconds": round(len(x) / 16000, 1),
            "heard": heard,
        }
