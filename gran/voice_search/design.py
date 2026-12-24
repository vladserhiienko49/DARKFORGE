#!/usr/bin/env python3
"""Нові голоси за текстовим описом (Qwen3-TTS VoiceDesign, Apache 2.0) на CPU.

Описи складені за вимірами референсів (тон, темп, манера). Голоси з референсів
НЕ клонуються: модель отримує тільки текст.

Запуск:  python design.py ПАПКА_МОДЕЛІ [SEEDS]
Потрібно: pip install qwen-tts soundfile
"""
import sys
import time
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

OUT = Path(__file__).resolve().parent / "raw"  # чернетки, не в git
TEXT = (
    "Ты думаешь, я не заметил? Здесь что-то не так. Дверь была закрыта. "
    "А теперь скажи мне… кто открыл её изнутри?"
)
DESIGNS = {
    "A": "Young adult man, about 28, native Russian. Medium male pitch, clear voice with a light rasp. "
         "Vivid storyteller: lively intonation with wide pitch movement, fast pace, short pauses.",
    "B": "Adult man, about 35, native Russian. Low-medium pitch, dry husky voice. "
         "Tense thriller narrator: very fast, confident and restrained, short sharp accents.",
    "C": "Adult man, about 30, native Russian. Medium pitch, slightly rough, crisp articulation. "
         "Documentary storyteller: energetic but calm, fast pace, clear phrase endings.",
}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    OUT.mkdir(exist_ok=True)
    model = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map="cpu", dtype=torch.bfloat16)
    for seed in range(1, seeds + 1):
        for key, instruct in DESIGNS.items():
            path = OUT / f"qwen_{key}{seed}.wav"
            if path.exists():
                continue
            torch.manual_seed(seed)
            t = time.time()
            wavs, sr = model.generate_voice_design(
                text=TEXT, language="Russian", instruct=instruct, max_new_tokens=300
            )
            sf.write(path, wavs[0], sr)
            print(f"{path.name}: {len(wavs[0]) / sr:.1f} c аудіо за {time.time() - t:.0f} c", flush=True)


if __name__ == "__main__":
    main()
