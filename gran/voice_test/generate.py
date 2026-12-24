#!/usr/bin/env python3
"""Тест голосів Лазаря: Silero (ru_eduard, ru_dmitriy) і Piper (denis).

Запуск:
    python generate.py ПАПКА_З_МОДЕЛЯМИ

У папці моделей мають лежати:
    v5_cis_base.pt                 https://models.silero.ai/models/tts/ru/v5_cis_base.pt
    ru_RU-denis-medium.onnx        https://huggingface.co/rhasspy/piper-voices (ru/ru_RU/denis/medium)
    ru_RU-denis-medium.onnx.json

Потрібно: pip install torch piper-tts, ffmpeg у PATH.
MP3 з'являться в out/ поруч зі скриптом.
"""
import io
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import torch
from piper_tts import PiperVoice

OUT = Path(__file__).resolve().parent / "out"

# (ім'я файлу, текст для Piper, текст для Silero з наголосами "+")
LINES = [
    (
        "01_test",
        "Ты думаешь, я не заметил? Здесь что-то не так. Дверь была закрыта. "
        "А теперь скажи мне… кто открыл её изнутри?",
        "Т+ы д+умаешь, +я не зам+етил? Зд+есь чт+о-то не т+ак. Дв+ерь был+а закр+ыта. "
        "А теп+ерь скаж+и мн+е… кт+о откр+ыл е+ё изнутр+и?",
    ),
    ("02_ne_dvigaysya", "Не двигайся.", "Не дв+игайся."),
    ("03_ne_doveryayu", "Я тебе не доверяю.", "+Я теб+е не довер+яю."),
    ("04_malo_vremeni", "У нас мало времени.", "У н+ас м+ало вр+емени."),
    ("05_preduprezhdal", "Я предупреждал.", "+Я предупрежд+ал."),
]

SILERO_VOICES = ["ru_eduard", "ru_dmitriy"]
SILERO_RATE = 48000


def save_mp3(samples: np.ndarray, rate: int, path: Path) -> None:
    """float32 моно -> MP3, пік вирівняний до -1 dB, щоб порівнювати чесно."""
    peak = float(np.abs(samples).max())
    if peak == 0:
        raise RuntimeError(f"Порожнє аудіо: {path.name}")
    samples = (samples / peak * 0.891).astype(np.float32)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(rate), "-ac", "1",
         "-i", "-", "-b:a", "192k", str(path)],
        input=samples.tobytes(),
        check=True,
    )
    print(f"{path.name:40s} {len(samples) / rate:5.1f} c")


def silero(models: Path) -> None:
    model = torch.package.PackageImporter(models / "v5_cis_base.pt").load_pickle("tts_models", "model")
    model.to(torch.device("cpu"))
    for voice in SILERO_VOICES:
        for name, _, text in LINES:
            audio = model.apply_tts(text=text, speaker=voice, sample_rate=SILERO_RATE)
            save_mp3(audio.numpy(), SILERO_RATE, OUT / f"silero_{voice}_{name}.mp3")


def piper(models: Path) -> None:
    voice = PiperVoice.load(models / "ru_RU-denis-medium.onnx")
    for name, text, _ in LINES:
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav:
            voice.synthesize_wav(text, wav)
        buf.seek(0)
        with wave.open(buf, "rb") as wav:
            rate = wav.getframerate()
            pcm = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16)
        save_mp3(pcm.astype(np.float32) / 32768, rate, OUT / f"piper_denis_{name}.mp3")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    models = Path(sys.argv[1]).resolve()
    OUT.mkdir(exist_ok=True)
    torch.manual_seed(0)
    silero(models)
    piper(models)


if __name__ == "__main__":
    main()
