#!/usr/bin/env python3
"""Інтонації для кандидатів №2 (C6) і №5 (A9) із закріпленим голосом.

Запуск:  python make_qwen.py ПАПКА_МОДЕЛІ_VoiceDesign [ДУБЛІВ]
Дублі пишуться в raw/; кращий обирається на слух.
"""
import sys
from pathlib import Path

import soundfile as sf

from qwen_lock import LockedVoice

HERE = Path(__file__).resolve().parent
SEARCH = HERE.parent / "voice_search"
# Зразки голосу: оригінальні записи кандидатів (не змінювати).
REFS = {"C6": SEARCH / "raw" / "qwen_C6.wav", "A9": SEARCH / "raw" / "qwen_A9.wav"}
REF_TEXT = (
    "Ты думаешь, я не заметил? Здесь что-то не так. Дверь была закрыта. "
    "А теперь скажи мне… кто открыл её изнутри?"
)
LINE = "Я всё видел. Ты вернулся сюда ночью, один, и думал, что никто не узнает. Зря."
MOODS = {
    "1_calm": "Calm everyday speech. Relaxed, natural, unhurried.",
    "2_tense": "Tense and alert. Urgent, held-back anxiety, slightly faster.",
    "3_cold": "Cold confidence. Low, slow, quiet menace, no emotion on the surface.",
    "4_aggr": "Mild aggression. Firm, sharp, irritated, strong accents, no shouting.",
}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    takes = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    raw = HERE / "raw"
    raw.mkdir(exist_ok=True)
    voice = LockedVoice(sys.argv[1])
    for name, path in REFS.items():
        ref = voice.reference(path, REF_TEXT)
        for mood, instruct in MOODS.items():
            for seed in range(1, takes + 1):
                out = raw / f"{name}_{mood}_{seed}.wav"
                if out.exists():
                    continue
                wav, sr = voice.say(ref, LINE, seed=seed, instruct=instruct)
                sf.write(out, wav, sr)
                print(out.name, flush=True)


if __name__ == "__main__":
    main()
