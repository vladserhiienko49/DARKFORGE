"""Лист дизайну кабанчика: 4 ракурси в тому самому вечірньому світлі.

python3 design.py --out DIR [--width 540]
"""
import argparse
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import pig as P  # noqa: E402
import yard as Y  # noqa: E402

# (ім'я, позиція камери, ціль, об'єктив)
VIEWS = (("front34", (6.2, -10.5, 1.0), (0.0, 1.0, -0.6), 72),
         ("side", (20.0, 1.3, 0.2), (0.0, 1.3, -0.75), 72),
         ("back34", (-8.5, 12.0, 2.0), (0.0, 1.8, -0.6), 82),
         ("face", (1.9, -7.2, 0.5), (0.0, -0.4, 0.0), 80))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=540)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--only")
    a = ap.parse_args()
    sc = C.reset()
    C.sky(sc, 1.0)
    pig = P.Pig()
    soil = C.noise_mat("soil", (0.09, 0.06, 0.025), (0.05, 0.07, 0.02), scale=0.6, rough=0.95, bump=0.6)
    C.box("ground", (400, 400, 1), soil, (0, 0, pig.FLOOR - 0.5))
    Y.grass("near", 260, (-12, 12), (-6, 14), 0.55, 3, z=pig.FLOOR, blades=14, spread=0.5)
    Y.grass("far", 700, (-40, 40), (-40, 45), 1.3, 9, z=pig.FLOOR - 0.6, blades=14, spread=0.9)
    C.sun(3.2, (1.0, 0.45, 0.16), 9, 28, 3)
    C.sun(0.55, (0.35, 0.5, 1.0), 42, 215, 25)
    key = C.lamp("AREA", 260, (1.0, 0.68, 0.44), (5.0, -7.0, 3.5), 4.0)
    C.aim(key, (0, 0.5, -0.5))
    cam = C.camera(sc)
    C.render_settings(sc, a.width, a.samples)
    sc.view_settings.exposure = 0.6
    os.makedirs(a.out, exist_ok=True)
    for name, pos, tgt, lens in VIEWS:
        if a.only and name not in a.only.split(","):
            continue
        C.set_camera(cam, pos, tgt, lens, (lens / 1000) / 0.09)
        sc.render.filepath = os.path.join(a.out, name + ".png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
