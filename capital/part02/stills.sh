#!/bin/sh
# Кадри-перевірка в один аркуш: part02/stills.sh NAME t1,t2,...
set -e
cd "$(dirname "$0")/.."; mkdir -p renders/st; rm -f renders/st/$1_*.png
node part02/render.js --stills "$2" renders/st/$1
python3 - "$1" <<'PY'
import glob, sys
from PIL import Image
n = sys.argv[1]
fs = sorted(glob.glob(f'renders/st/{n}_*.png'), key=lambda p: float(p.rsplit('_', 1)[1][:-4]))
W, H = 540, 960
s = Image.new('RGB', (W * 4, H * ((len(fs) + 3) // 4)))
for i, f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS), ((i % 4) * W, (i // 4) * H))
s.save(f'renders/st/{n}.jpg', quality=88)
PY
