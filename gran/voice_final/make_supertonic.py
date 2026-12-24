#!/usr/bin/env python3
"""Інтонації для кандидата №7 (Supertonic 3, пресет M2).

Емоцій модель не має: інтонація задається темпом, пунктуацією і паузами.
Пресет голосу не змінюється. Запуск:  python make_supertonic.py
"""
from pathlib import Path

import numpy as np
import soundfile as sf
from supertonic import TTS

RAW = Path(__file__).resolve().parent / "raw"
# назва: (текст, темп, пауза між реченнями; 0 = весь текст одним шматком, seed)
MOODS = {
    "1_calm": ("Я всё видел. Ты вернулся сюда ночью, один, и думал, что никто не узнает. Зря.", 0.95, 0, 1),
    "2_tense": ("Я всё видел! Ты вернулся сюда ночью — один — и думал, что никто не узнает? Зря!", 1.2, 0, 1),
    "3_cold": ("Я всё видел. Ты вернулся сюда ночью. Один. И думал, что никто не узнает. Зря.", 0.85, 0.45, 1),
    "4_aggr": ("Я всё видел! Ты вернулся сюда ночью! Один! И думал, что никто не узнает?! Зря!", 1.1, 0.15, 2),
}


def main() -> None:
    RAW.mkdir(exist_ok=True)
    tts = TTS(auto_download=True)
    style = tts.get_voice_style("M2")
    for mood, (text, speed, pause, seed) in MOODS.items():
        np.random.seed(seed)
        extra = {"max_chunk_length": 10, "silence_duration": pause} if pause else {}
        wav, _ = tts.synthesize(text, voice_style=style, lang="ru", speed=speed, total_steps=16, **extra)
        sf.write(RAW / f"M2_{mood}_1.wav", wav.squeeze(), tts.sample_rate)
        print(f"M2_{mood}")


if __name__ == "__main__":
    main()
