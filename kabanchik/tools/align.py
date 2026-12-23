"""Пословне вирівнювання тексту: Demucs (вокал) + torchaudio MMS_FA.

python align.py Кабанчик.mp3 words.json
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import soundfile as sf
import torch
import torchaudio
from torchaudio.functional import forced_align, merge_tokens
from torchaudio.pipelines import MMS_FA

V = [
    """У мене налитий самогон стаканчик
Біля хати бродить молодий кабанчик
Скоро буде свято весела гулянка
Ой яка ж чудова гарна буде п'янка
Скоро буде свято весела гулянка
Ой яка ж чудова гарна буде п'янка""",
    """Куме не тушуйтесь та заходьте зліва
А я підкрадуся із за нашой сливи
Відганяйте куме хряка від дороги
Ой тримайте звіра хапайте за ноги
Відганяйте куме хряка від дороги
Ой тримайте звіра хапайте за ноги""",
    """Цілий день в городі кабана ловили
У мене і кума вже немає сили
Годі вже ловити забіяку хряка
Бо завиєм скоро як оті собаки
Годі вже ловити забіяку хряка
Бо завиєм скоро як оті собаки""",
    """Хочеться поїсти ковбаси свинини
Потекла у кума і у мене слина
Але як здуріла звірюка хвостата
Все перевернула і город і хату
Але як здуріла звірюка хвостата
Все перевернула і город і хату""",
]
C = """Наливай куме горілки стаканчик
Бігає по полю весело кабанчик
Наливай куме горілки стаканчик
Бігає по полю весело кабанчик"""

# секції з timing.json: (назва, текст, початок, кінець)
SECTIONS = [("v1", V[0], 17.31, 36.51), ("c1", C, 36.51, 49.31), ("v2", V[1], 62.11, 81.31),
            ("c2", C, 81.31, 94.11), ("v3", V[2], 106.91, 126.11), ("c3", C, 126.11, 138.91),
            ("v4", V[3], 151.71, 170.91), ("c4", C, 170.91, 183.71)]

ROM = dict(zip("абвгґдежзийклмнопрстуфхцчшщюяєіїь'",
               ["a", "b", "v", "h", "g", "d", "e", "zh", "z", "y", "y", "k", "l", "m", "n", "o", "p", "r",
                "s", "t", "u", "f", "kh", "ts", "ch", "sh", "shch", "yu", "ya", "ye", "i", "yi", "", ""]))


def vocals(mp3, tmp):
    wav = Path(tmp) / "song.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-map", "0:a", "-ar", "44100", str(wav)], check=True)
    subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs", "-o", tmp,
                    str(wav)], check=True)
    out = Path(tmp) / "voc16.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(Path(tmp) / "htdemucs/song/vocals.wav"),
                    "-ac", "1", "-ar", "16000", str(out)], check=True)
    return out


def main(mp3, dst):
    with tempfile.TemporaryDirectory() as tmp:
        x, sr = sf.read(vocals(mp3, tmp), dtype="float32")
    model = MMS_FA.get_model(with_star=False).eval()
    vocab = MMS_FA.get_dict(star=None)
    result = []
    for name, text, a, b in SECTIONS:
        a0 = a - 0.6
        seg = torch.from_numpy(x[int(a0 * sr):int((b + 0.6) * sr)]).unsqueeze(0)
        with torch.inference_mode():
            emission, _ = model(seg)
        lines = [ln.split() for ln in text.split("\n")]
        words = [w for ln in lines for w in ln]
        roman = ["".join(ROM[c] for c in w.lower()) for w in words]
        tokens = torch.tensor([[vocab[c] for w in roman for c in w]])
        ali, scores = forced_align(emission, tokens, blank=0)
        spans = merge_tokens(ali[0], scores[0].exp())
        sec = seg.shape[1] / emission.shape[1] / sr
        i = k = 0
        for li, ln in enumerate(lines):
            for w in ln:
                sp = spans[i:i + len(roman[k])]
                result.append({"section": name, "line": li, "word": w,
                               "start": round(a0 + sp[0].start * sec, 3), "end": round(a0 + sp[-1].end * sec, 3),
                               "score": round(sum(s.score for s in sp) / len(sp), 2)})
                i += len(roman[k])
                k += 1
    Path(dst).write_text(json.dumps(result, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
