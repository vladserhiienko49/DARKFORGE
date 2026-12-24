"""Голос Лазаря: Qwen3-TTS VoiceDesign, що "продовжує" еталонний зразок.

Тембр задає тільки reference.wav. Модель Base не потрібна: режим продовження є
в самій VoiceDesign, але офіційна обгортка qwen_tts його не відкриває, тому це
неофіційний прийом, перевірений на qwen-tts 0.1.1.
"""
import json
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "voice.json").read_text(encoding="utf-8"))


class Lazar:
    def __init__(self, model_dir: str):
        self.tts = Qwen3TTSModel.from_pretrained(model_dir, device_map="cpu", dtype=torch.bfloat16)
        # У VoiceDesign немає кодувальника тембру: тембр береться з кодів зразка.
        self.tts.model.generate_speaker_prompt = lambda prompt: [None] * len(prompt["ref_code"])
        wav, sr = sf.read(HERE / CONFIG["reference_audio"], dtype="float32")
        self.code = self.tts.model.speech_tokenizer.encode(wav, sr=sr).audio_codes[0]
        self.ref_ids = self.tts._tokenize_texts(
            [self.tts._build_ref_text(CONFIG["reference_text"])])[0]

    @torch.no_grad()
    def say(self, text: str, seed: int, instruct: str = "", sampling: dict | None = None):
        """Повертає (wav, sr): тільки нова репліка, без еталонного зразка."""
        tts = self.tts
        torch.manual_seed(seed)
        instruct_ids = None
        if instruct:
            instruct_ids = [tts._tokenize_texts([tts._build_instruct_text(instruct)])[0]]
        codes, _ = tts.model.generate(
            input_ids=tts._tokenize_texts([tts._build_assistant_text(text)]),
            ref_ids=[self.ref_ids],
            instruct_ids=instruct_ids,
            voice_clone_prompt={"ref_code": [self.code], "ref_spk_embedding": [None],
                                "x_vector_only_mode": [False], "icl_mode": [True]},
            languages=[CONFIG["language"]],
            non_streaming_mode=True,
            **tts._merge_generate_kwargs(**(CONFIG["sampling"] if sampling is None else sampling),
                                         max_new_tokens=CONFIG["max_new_tokens"]),
        )
        full = torch.cat([self.code.to(codes[0].device), codes[0]], dim=0)
        wavs, sr = tts.model.speech_tokenizer.decode([{"audio_codes": full}])
        wav = wavs[0]
        return wav[int(self.code.shape[0] / full.shape[0] * len(wav)):], sr
