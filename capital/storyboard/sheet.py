"""Збирає ескізи в аркуші з підписами: python3 sheet.py <renders_dir>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CAPS = [("1 · 0:00–0:08", "Кит-скарбничка і монета"), ("2 · 0:08–0:12", "Восьминіг штампує місто"),
        ("3 · 0:12–0:15", "Півень-будильник, тостер"), ("4 · 0:15–0:23", "Завод-паща, жираф-кран"),
        ("5 · 0:23–0:31", "Корова → гроші"), ("6 · 0:31–0:35", "Монети-птахи, равлик"),
        ("7 · 0:35–0:38", "Вуса-руки, гусак-секретар"), ("8 · 0:38–0:46", "Їсть хмарочос, сосиска тікає"),
        ("9 · 0:46–0:54", "Бегемот-банкомат"), ("10а · 0:54–0:57", "Колос із будинків"),
        ("10б · 0:57–1:01", "Грошовий торнадо"), ("10в · 1:01–1:05", "Робітник-гігант"),
        ("10г · 1:05–1:09", "Капітал теж маріонетка")]
d = Path(sys.argv[1])
font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
CW, CH, TH = 540, 960, 96
for n, (a, b) in enumerate(((0, 8), (8, 13)), 1):
    sheet = Image.new("RGB", (CW * 4 + 50, (CH + TH) * ((b - a + 3) // 4) + 10), "#14100f")
    draw = ImageDraw.Draw(sheet)
    for k, i in enumerate(range(a, b)):
        x, y = 10 + (k % 4) * (CW + 10), 10 + (k // 4) * (CH + TH)
        sheet.paste(Image.open(d / f"board_{i+1:02d}.png").convert("RGB").resize((CW, CH), Image.LANCZOS), (x, y))
        draw.text((x + 6, y + CH + 8), CAPS[i][0], font=font(30), fill="#f0b23a")
        draw.text((x + 6, y + CH + 48), CAPS[i][1], font=font(32), fill="#f3e4c4")
    sheet.save(d / f"STORYBOARD_{n}.jpg", quality=90)
