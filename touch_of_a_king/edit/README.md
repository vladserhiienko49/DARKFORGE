# THE TOUCH OF A KING — едіт

30.0 с, 1080×1920, 30 fps. Сценарій із таймкодами: [SCENARIO.md](SCENARIO.md).

## Запуск

Потрібні Python 3.11+, `numpy opencv-python pillow`, `ffmpeg`.

```bash
python render.py stills 1.2 10.5 19.6     # окремі кадри в out/stills
python render.py video out/v2 4           # mp4 із субтитрами і без (_nosubs)
```

Рендер пропускає вже готові кадри: щоб перемалювати шматок, видали відповідні `frames/NNNN.jpg`.

## Файли

| файл | що |
|---|---|
| `scenes.py` | 19 кадрів |
| `render.py` | монтаж: склейки, ривки, спалахи, субтитри, mp4 |
| `levy.py`, `eye.py`, `actors.py` | Леві: обличчя з затвердженого портрета, макро-око, тіло й руки |
| `pieces.py`, `world.py`, `fx.py` | фігури, дошка й небо, ефекти |
| `assets/` | риг портрета (`design/paint/paint.py --layers assets`) і таймінги слів |

## Музика

The Living Tombstone — «My Ordinary Life». Пісні в ролику немає: її треба додати з бібліотеки TikTok так,
щоб «Stand still» стартувало на початку відео. Перевірка: «Touch me» ≈ 0:10.0, «None to guide us» ≈ 0:14.7.
Таймінги звірено за 19,2 с уривка з референсу; далі монтаж іде за сіткою 101,25 BPM.

Фото-основа портрета: див. [design/paint/README.md](../design/paint/README.md) (CC BY 2.0, потрібна атрибуція).
Шрифт Cinzel — SIL OFL (`fonts/LICENSE-Cinzel.txt`).
