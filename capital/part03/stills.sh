#!/bin/sh
# Кадри-перевірка в один аркуш: part03/stills.sh NAME t1,t2,...  -> renders/st/NAME.jpg
set -e
cd "$(dirname "$0")/.."; mkdir -p renders/st; rm -f renders/st/$1_*.png
node part03/render.js --stills "$2" renders/st/$1
python3 - "$1" "$2" <<'PY'
import sys
from PIL import Image, ImageDraw
n, ts = sys.argv[1], sys.argv[2].split(',')
s = Image.new('RGB', (540 * 4, 960 * ((len(ts) + 3) // 4)))
for i, t in enumerate(ts):
    s.paste(Image.open(f'renders/st/{n}_{t}.png').convert('RGB').resize((540, 960), Image.LANCZOS), ((i % 4) * 540, (i // 4) * 960))
    ImageDraw.Draw(s).text(((i % 4) * 540 + 8, (i // 4) * 960 + 8), t, fill='white')
s.save(f'renders/st/{n}.jpg', quality=86)
PY
