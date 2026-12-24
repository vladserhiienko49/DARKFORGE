"""Закріплений голос на моделі Qwen3-TTS VoiceDesign, без моделі Base (+0 ГБ).

Модель отримує зразок голосу (наш же згенерований WAV) і "продовжує" його новим
текстом. Офіційна обгортка qwen_tts дозволяє це лише для Base, але сама модель
VoiceDesign має той самий режим. Це неофіційний прийом: після оновлення
qwen-tts (перевірено 0.1.1) його треба перевірити заново.
"""
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


class LockedVoice:
    def __init__(self, model_dir: str):
        self.tts = Qwen3TTSModel.from_pretrained(model_dir, device_map="cpu", dtype=torch.bfloat16)
        # У VoiceDesign немає кодувальника тембру: тембр береться тільки з кодів зразка.
        self.tts.model.generate_speaker_prompt = lambda prompt: [None] * len(prompt["ref_code"])

    def reference(self, wav_path, ref_text: str) -> dict:
        """Готує зразок один раз; далі він переюзається для всіх реплік."""
        wav, sr = sf.read(wav_path, dtype="float32")
        code = self.tts.model.speech_tokenizer.encode(wav, sr=sr).audio_codes[0]
        ref_ids = self.tts._tokenize_texts([self.tts._build_ref_text(ref_text)])[0]
        return {"code": code, "ids": ref_ids}

    @torch.no_grad()
    def say(self, ref: dict, text: str, seed: int, instruct: str | None = None):
        """Повертає (wav, sr): тільки нова репліка, без зразка."""
        tts = self.tts
        torch.manual_seed(seed)
        input_ids = tts._tokenize_texts([tts._build_assistant_text(text)])
        instruct_ids = None
        if instruct:
            instruct_ids = [tts._tokenize_texts([tts._build_instruct_text(instruct)])[0]]
        prompt = {"ref_code": [ref["code"]], "ref_spk_embedding": [None],
                  "x_vector_only_mode": [False], "icl_mode": [True]}
        codes, _ = tts.model.generate(
            input_ids=input_ids, ref_ids=[ref["ids"]], instruct_ids=instruct_ids,
            voice_clone_prompt=prompt, languages=["Russian"], non_streaming_mode=True,
            **tts._merge_generate_kwargs(max_new_tokens=300),
        )
        full = torch.cat([ref["code"].to(codes[0].device), codes[0]], dim=0)
        wavs, sr = tts.model.speech_tokenizer.decode([{"audio_codes": full}])
        wav = wavs[0]
        return wav[int(ref["code"].shape[0] / full.shape[0] * len(wav)):], sr
