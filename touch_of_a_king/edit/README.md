# THE TOUCH OF A KING — едіт

30.0 с, 1080×1920, 30 fps. Сценарій із таймкодами: [SCENARIO.md](SCENARIO.md).

## Запуск

Потрібні Python 3.11+, `numpy opencv-python pillow scipy`, `ffmpeg`.

```bash
python render.py stills 1.2 10.5 19.6     # окремі кадри в out/stills
python render.py video out/v4 4           # mp4 із субтитрами і без (_nosubs)
pip install soundfile                     # лише для preview зі звуком
python preview_audio.py уривок.wav out/v4/touch_of_a_king.mp4 out/v4/PREVIEW_with_sound.mp4
```

Рендер пропускає вже готові кадри: щоб перемалювати шматок, видали відповідні `frames/NNNN.jpg`.

## Файли

| файл | що |
|---|---|
| `scenes.py` | 19 кадрів |
| `render.py` | монтаж: склейки, ривки, спалахи, субтитри, mp4 |
| `levy.py`, `eye.py`, `actors.py` | Леві: обличчя з затвердженого портрета, макро-око, тіло й руки |
| `acting.py` | гра: ключові кадри, моргання, погляд, дрібні рухи голови |
| `preview_audio.py` | PREVIEW з повною звуковою доріжкою |
| `pieces.py`, `world.py`, `fx.py` | фігури, дошка й небо, ефекти |
| `assets/` | риг портрета (`design/paint/paint.py --layers assets`), глибина обличчя для поворотів і таймінги слів |

## Музика

The Living Tombstone — «My Ordinary Life». Пісні в ролику немає: її треба додати з бібліотеки TikTok так,
щоб «Stand still» стартувало на початку відео. Перевірка: «Touch me» ≈ 0:10.0, «None to guide us» ≈ 0:14.7.
Таймінги звірено за 19,2 с уривка з референсу; далі монтаж іде за сіткою 101,25 BPM.
У PREVIEW після 19,1 с повторюється приспів 9,6–19,1 с: це не справжнє продовження пісні.

`assets/depth.npy` — глибина 468 точок обличчя: медіана з кількох ракурсів (кадри публічних відео, у репозиторій
не входять), усереднена з фото портрета. Текстура обличчя — лише затверджений портрет.

Фото-основа портрета: див. [design/paint/README.md](../design/paint/README.md) (CC BY 2.0, потрібна атрибуція).
Шрифт Cinzel — SIL OFL (`fonts/LICENSE-Cinzel.txt`).
