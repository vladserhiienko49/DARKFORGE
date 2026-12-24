#!/bin/sh
# Встановлення голосової системи в теку .venv + завантаження моделі (~4,5 ГБ) у ./model
# Потрібні: Python 3.10+ (перевірено на 3.13), ffmpeg, інтернет. Потрібно ~10 ГБ місця і ~12 ГБ RAM.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt
if [ ! -f model/model.safetensors ]; then
  HF_HUB_DISABLE_XET=1 .venv/bin/python -c "
import json; from huggingface_hub import snapshot_download
c = json.load(open('voice.json', encoding='utf-8'))
snapshot_download(c['model'], revision=c['model_revision'], local_dir='model')"
fi
echo "Готово: .venv/bin/python lazar.py \"Не двигайся.\" -o out/test.mp3"
