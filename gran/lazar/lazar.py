#!/usr/bin/env python3
"""Репліки голосом Лазаря.

python lazar.py "Не двигайся. Я всё видел." -o out/scene1.mp3 --mood cold
python lazar.py --file lines.txt -o out/            (по репліці на рядок)

Кожна репліка генерується кілька разів; лишається дубль, найближчий до еталона.
Емоція (--mood) міняє тільки темп і гучність готового дубля, тембр не чіпає.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import soundfile as sf

from engine import CONFIG, Lazar
from qc import Checker


def problems(r: dict) -> list:
    out = []
    limit = CONFIG["min_similarity" if r["seconds"] >= 2.5 else "min_similarity_short"]
    if r["words"] < 0.95:
        out.append(f"слова не збігаються (почуто: «{r['heard']}»)")
    if r["similarity"] < limit:
        out.append("тембр далекий від еталона")
    low, high = CONFIG["f0_hz"]
    if not low <= r["f0"] <= high:
        out.append(f"незвичний тон {r['f0']} Гц")
    return out


def score(r: dict) -> float:
    low, high = CONFIG["f0_hz"]
    off = max(0, low - r["f0"], r["f0"] - high)
    return r["similarity"] - (1.0 if r["words"] < 0.95 else 0) - 0.003 * off


def export(wav, sr, path: Path, mood: str | None):
    m = CONFIG["moods"].get(mood, {"tempo": 1.0, "gain_db": 0})
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "take.wav"
        sf.write(raw, wav, sr)
        af = f"atempo={m['tempo']},loudnorm=I={-16 + m['gain_db']}:TP=-1.5:LRA=11"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", "48000", str(path)], check=True)


def main():
    ap = argparse.ArgumentParser(description="Репліки голосом Лазаря")
    ap.add_argument("text", nargs="?", help="репліка російською")
    ap.add_argument("--file", help="файл із репліками, по одній на рядок")
    ap.add_argument("-o", "--out", default="out", help="файл (.mp3/.wav) або тека")
    ap.add_argument("--mood", choices=sorted(CONFIG["moods"]))
    ap.add_argument("--takes", type=int, default=CONFIG["takes"], help="скільки дублів на репліку")
    ap.add_argument("--seed", type=int, default=1, help="перший seed; зміни, щоб отримати інші дублі")
    a = ap.parse_args()
    if bool(a.text) == bool(a.file):
        ap.error("дай або текст, або --file")
    lines = [a.text] if a.text else [s.strip() for s in Path(a.file).read_text(encoding="utf-8").splitlines() if s.strip()]
    out = Path(a.out)
    single = bool(a.text) and out.suffix in (".mp3", ".wav")

    voice, qc = Lazar(), Checker()
    bad = 0
    for n, line in enumerate(lines, 1):
        takes = []
        for seed in range(a.seed, a.seed + a.takes):
            wav, sr = voice.say(line, seed)
            r = qc.check(wav, sr, line)
            takes.append((score(r), seed, wav, sr, r))
        _, seed, wav, sr, r = max(takes, key=lambda t: t[0])
        path = out if single else out / f"{n:02d}.mp3"
        export(wav, sr, path, a.mood)
        issues = problems(r)
        bad += bool(issues)
        info = {"text": line, "seed": seed, "mood": a.mood, **r, "problems": issues}
        path.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{path}: seed {seed}, схожість {r['similarity']}, тон {r['f0']} Гц"
              + (f"  УВАГА: {'; '.join(issues)}" if issues else "  OK"), flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
