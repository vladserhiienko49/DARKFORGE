"""Голос Лазаря: офіційне клонування Qwen3-TTS Base з еталона reference.wav.

Режим "тільки тембр" (x-vector): зі зразка береться лише відбиток голосу,
а інтонацію задає сам текст репліки.
"""
import json
import os
from pathlib import Path

import torch
from qwen_tts import Qwen3TTSModel

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "voice.json").read_text(encoding="utf-8"))
MODEL_DIR = os.environ.get("LAZAR_MODEL", str(HERE / "model"))


class Lazar:
    def __init__(self, model_dir: str = MODEL_DIR):
        if not Path(model_dir).is_dir():
            raise SystemExit(f"Немає моделі в {model_dir}. Спершу запусти: sh setup.sh")
        self.tts = Qwen3TTSModel.from_pretrained(model_dir, device_map="cpu", dtype=torch.bfloat16)
        self.prompt = self.tts.create_voice_clone_prompt(
            ref_audio=str(HERE / CONFIG["reference_audio"]), x_vector_only_mode=True)

    def say(self, text: str, seed: int):
        """Повертає (wav, sr). Той самий текст і seed на тому самому ПК дають той самий дубль."""
        torch.manual_seed(seed)
        wavs, sr = self.tts.generate_voice_clone(
            text=text, language=CONFIG["language"], voice_clone_prompt=self.prompt,
            non_streaming_mode=True, max_new_tokens=CONFIG["max_new_tokens"])
        return wavs[0], sr
