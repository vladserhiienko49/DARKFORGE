"""Музичний вступ 0–17,31 с, один дубль.

python3 intro.py --stills 0.6,2.8,4.4 --out DIR
python3 intro.py --frames 0 518 --out DIR      (вже готові кадри пропускаються)
Фінал 1080×1920 30 fps: --frames 0 518 --width 1080 --samples 8 --threshold 0.15 [--gpu]
Зборка відео: ../build_intro.sh DIR вихід.mp4 аудіо.mp3
"""
import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import pig as P  # noqa: E402
import yard as Y  # noqa: E402

END = 17.31
HIT = 2.87
DROPS = {"shtof": 3.10, "garlic": 3.30, "bread": 3.51, "salo": 3.70, "cucumbers": 3.91,
         "sausage": 4.11, "knife": 4.31}
POUR = 5.31
CHASE = [6.11 + 0.4001 * i for i in range(12)]  # 6.11 .. 10.51
GRAB = 10.91
RETURN = 14.11
BEATS_END = [14.11 + 0.4001 * i for i in range(9)]

REST = {"shtof": (-1.75, 0.75, 1.1), "garlic": (-1.05, -0.75, 0.0), "bread": (2.55, 1.0, 0.0),
        "salo": (1.45, -0.65, 0.0), "cucumbers": (-2.35, -0.55, 0.0), "sausage": (-0.2, 1.85, 0.0),
        "knife": (0.95, -1.35, 0.0), "onion": (1.15, 1.35, 0.0), "kerosene": (-3.35, 1.7, 0.0)}

# місця, куди ковбаса відстрибує на кожен біт
HOPS = [(-0.2, 1.85), (-1.0, 1.7), (0.55, 2.05), (-0.55, 2.15), (0.95, 1.8), (0.0, 1.55), (-1.05, 2.1),
        (0.4, 2.2), (-0.35, 1.65), (0.9, 2.15), (-0.8, 1.9), (0.3, 1.9), (0.0, 2.25)]

# камера: (час, позиція) і (час, ціль)
CAM = [(0.00, (-1.55, -2.55, 0.62)), (0.14, (-1.5, -2.55, 0.62)), (1.40, (-0.15, -3.0, 0.82)),
       (2.70, (1.35, -3.5, 1.25)), (2.87, (1.35, -3.6, 1.25)),
       (3.02, (1.15, -4.3, 1.7)), (3.10, (1.15, -4.3, 1.7)), (3.22, (0.55, -5.3, 2.15)),
       (3.30, (0.55, -5.3, 2.15)), (3.42, (0.05, -6.0, 2.55)), (3.51, (0.05, -6.0, 2.55)),
       (3.62, (0.3, -6.9, 2.95)), (3.70, (0.3, -6.9, 2.95)), (3.82, (0.6, -7.7, 3.35)),
       (3.91, (0.6, -7.7, 3.35)), (4.02, (0.15, -8.6, 3.8)), (4.11, (0.15, -8.6, 3.8)),
       (4.22, (-0.2, -9.6, 4.25)), (4.31, (-0.2, -9.6, 4.25)), (4.45, (-0.35, -10.4, 4.6)),
       (5.05, (-1.9, -9.6, 3.8)), (5.31, (-1.6, -9.0, 3.4)), (5.72, (-1.2, -8.3, 3.1)),
       (6.05, (0.4, -7.9, 2.75)), (8.50, (-1.7, -8.3, 2.95)), (10.80, (0.9, -8.4, 3.15)),
       (10.93, (0.9, -8.4, 3.15)), (11.45, (-4.5, -6.0, 3.6)), (12.70, (-7.6, -4.2, 2.6)),
       (14.05, (-9.3, -1.2, 1.7)), (14.11, (-9.3, -1.2, 1.7)), (14.65, (1.9, -5.0, 2.25)),
       (15.95, (-0.75, -4.0, 1.7)), (17.31, (0.12, -2.75, 1.42))]
TGT = [(0.00, (0.0, 0.0, 0.55)), (2.62, (0.0, 0.0, 0.6)), (2.79, (0.0, 0.0, 0.95)), (2.95, (0.0, 0.0, 0.6)),
       (3.22, (-0.45, 0.3, 1.1)), (3.62, (0.15, 0.4, 0.85)), (4.45, (0.0, 0.6, 0.9)),
       (5.05, (-1.25, 0.4, 1.3)), (5.31, (-0.95, 0.1, 1.55)), (5.72, (-0.75, 0.1, 1.45)),
       (6.05, (0.1, 2.6, 0.55)), (8.50, (-0.1, 2.4, 0.75)), (10.80, (0.1, 2.4, 0.75)),
       (10.93, (0.1, 2.4, 0.7)), (11.45, (-14.0, 4.0, -1.8)), (12.70, (-19.0, 5.5, -2.2)),
       (14.05, (-21.0, 9.0, -1.6)), (14.11, (-21.0, 9.0, -1.6)), (14.65, (0.0, 0.1, 0.7)),
       (17.31, (0.0, 0.0, 0.74))]
LENS = [(0.0, 62), (2.87, 62), (3.02, 50), (4.45, 46), (5.31, 52), (6.05, 58), (10.93, 58),
        (11.45, 45), (14.11, 52), (14.65, 58), (17.31, 78)]


def scalar(t, keys):
    return C.path(t, [(k, (v, 0, 0)) for k, v in keys]).x


class Intro:
    def __init__(self, width, samples):
        sc = self.sc = C.reset()
        self.sky = C.sky(sc, 1.0)
        Y.table()
        Y.backdrop()
        self.glass, self.vodka = Y.glass()
        self.props = {"shtof": Y.shtof(), "garlic": Y.garlic(), "bread": Y.bread(), "salo": Y.salo(),
                      "cucumbers": Y.cucumbers(), "sausage": Y.sausage(), "knife": Y.knife(),
                      "onion": Y.onion()}
        for k, o in self.props.items():
            o.location = REST[k]
        self.hand = Y.hand(self.props["shtof"])
        kero, self.flame = Y.kerosene()
        kero.location = REST["kerosene"]
        self.bulbs = Y.garland()

        self.pig = P.PigHead()
        self.pig.root.scale = (1.7, 1.7, 1.7)
        self.tail = P.Tail()
        self.tail.root.scale = (2.0, 2.0, 2.0)
        Y.grass("field", 1500, (-44, -9), (-9, 24), 5.0, 31, blades=30, spread=0.8)

        crumb = C.mat("crumb", (0.6, 0.4, 0.17), 0.8)
        rnd = random.Random(7)
        self.crumbs = []
        for _ in range(38):
            r = rnd.uniform(0.018, 0.055)
            x, y = rnd.uniform(-1.5, 1.5), rnd.uniform(-1.3, 1.0)
            if math.hypot(x, y) < 0.5:
                x += 0.8
            o = C.blob("crumbp", (r, r * 0.8, r * 0.6), crumb, (x, y, r * 0.5), lumps=0.4, sub=2)
            self.crumbs.append((o, Vector((x, y, r * 0.5)), rnd.uniform(0, 1)))

        water = C.mat("stream", (0.98, 0.97, 0.9), 0.0, trans=1.0, ior=1.33)
        self.stream = C.tube("stream", [(0, 0, 0), (0, 0, 1)], [0.04, 0.04], water, n=10)

        # світло: низьке помаранчеве сонце з-за столу, синє небесне заповнення, теплий ключ
        self.sun = C.sun(3.2, (1.0, 0.45, 0.16), 9, 28, 3)
        C.sun(0.55, (0.35, 0.5, 1.0), 42, 215, 25)
        self.key = C.lamp("AREA", 110, (1.0, 0.66, 0.4), (-4.0, -5.0, 3.5), 3.0)
        C.aim(self.key, (0, 0, 0.5))
        self.rim = C.lamp("AREA", 55, (1.0, 0.5, 0.2), (2.6, 2.0, 1.6), 0.9)
        C.aim(self.rim, (0, 0, 0.5))
        self.kero_light = C.lamp("POINT", 0, (1.0, 0.55, 0.18), (-3.35, 1.7, 1.45), 0.12)
        self.cam = C.camera(sc)
        C.render_settings(sc, width, samples)
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = 0.45

    # ---------- анімація трансформацій (запікається в ключі) ----------
    def pose(self, t):
        self.pose_glass(t)
        self.pose_props(t)
        self.pose_pig(t)
        self.pose_camera(t)

    def jolt(self, t):
        """Струс столу й камери від ударів."""
        k = 0.0
        for at, a in [(HIT, 1.0), *[(v, 0.55) for v in DROPS.values()], (POUR, 0.3), (GRAB, 0.8)]:
            k += a * C.impulse(t, at, 14, 11)
        return k

    def pose_glass(self, t):
        g = self.glass
        rnd = random.Random(int(round(t * C.FPS)) * 13 + 1)
        x = y = 0.0
        z = 0.565
        rx = rz = 0.0
        ry = 0.0
        if t < 2.70:
            a = C.ramp(t, 0.10, 0.25) * (0.7 + 0.5 * C.ramp(t, 1.6, 2.6))
            # «танець»: перевернута рюмка повзе колом і дрібно цокоче
            x = 0.16 * math.sin(t * 2.6) * a + rnd.uniform(-0.012, 0.012) * a
            y = 0.09 * math.sin(t * 5.2) * a + rnd.uniform(-0.012, 0.012) * a
            rx = math.pi + rnd.uniform(-0.05, 0.05) * a
            ry = rnd.uniform(-0.05, 0.05) * a
            rz = t * 1.7
            z += abs(rnd.uniform(0, 0.05)) * a
        elif t < HIT:
            u = (t - 2.70) / (HIT - 2.70)
            x0, y0 = 0.16 * math.sin(2.7 * 2.6), 0.09 * math.sin(2.7 * 5.2)
            x, y = x0 * (1 - u), y0 * (1 - u)
            z += 0.62 * math.sin(math.pi * min(u * 0.88, 1.0)) * (1 - C.ramp(u, 0.8, 1.0))
            rx = math.pi + math.pi * C.smooth(u)
            rz = 2.7 * 1.7
        else:
            rz = 2.7 * 1.7
            z += 0.09 * abs(C.impulse(t, HIT, 10, 7))
            for at in DROPS.values():
                z += 0.035 * abs(C.impulse(t, at, 16, 8))
        g.location = (x, y, z)
        g.rotation_euler = (rx, ry, rz)
        for o, base, ph in self.crumbs:
            h = 0.0
            if 0.14 < t < 2.70:
                h = 0.09 * max(0.0, math.sin(t * 19 + ph * 40)) * (0.4 + ph)
            for at in (HIT, *DROPS.values()):
                d = t - at
                if 0 <= d < 0.26:
                    h += (0.25 + 0.3 * ph) * math.sin(math.pi * d / 0.26)
            o.location = base + Vector((0, 0, h))

    def pose_props(self, t):
        for name, at in [*DROPS.items(), ("onion", 4.31)]:
            o = self.props[name]
            p = Vector(REST[name])
            fall = 0.2
            if t < at - fall:
                p.z += 40  # ще не в кадрі
            elif t < at:
                u = (t - (at - fall)) / fall
                p.z += 7.0 * (1 - u * u)
            sq = C.impulse(t, at, 13, 6)
            o.location = p
            o.rotation_euler = (0, 0, 0)
            o.scale = (1 + 0.14 * sq, 1 + 0.14 * sq, 1 - 0.2 * sq)
            if t < at:
                o.scale = (0.95, 0.95, 1.08)
                spin = (at - t) * 6 if t > at - fall else 0
                o.rotation_euler = (spin * 0.25, spin * 0.35, spin * 0.2)
        # ніж: встромлюється лезом і дрижить
        k = self.props["knife"]
        k.scale = (1, 1, 1)
        k.rotation_euler = (math.radians(-6), math.radians(14 + 16 * C.impulse(t, DROPS["knife"], 4.5, 9) *
                                                           (t >= DROPS["knife"])), 0.3)
        self.pose_pour(t)
        self.pose_sausage(t)

    def pose_pour(self, t):
        s = self.props["shtof"]
        rest = Vector(REST["shtof"])
        up = Vector((-2.03, 0.02, 2.36))
        lift = C.ramp(t, 5.02, POUR) * (1 - C.ramp(t, 5.74, 6.04))
        tilt = C.ramp(t, 5.10, POUR + 0.02) * (1 - C.ramp(t, 5.68, 5.95))
        if t > 4.0:
            s.location = rest.lerp(up, lift)
            s.rotation_euler = (0, math.radians(104) * tilt, 0)
        # рука в'їжджає зліва, бере штоф і відпускає після наливу
        away = (1 - C.ramp(t, 4.62, 5.0)) + C.ramp(t, 6.02, 6.4)
        self.hand.location = (-9.0 * away, -0.6 * away, -0.6 * away)
        self.hand.hide_render = t < 4.62 or t > 6.4
        for c in self.hand.children:
            c.hide_render = self.hand.hide_render

    def sausage_at(self, t):
        i = sum(1 for b in CHASE if t >= b - 0.17)
        if i == 0:
            return Vector((*HOPS[0], 0))
        at = CHASE[i - 1]
        a, b = Vector((*HOPS[i - 1], 0)), Vector((*HOPS[i], 0))
        u = C.clamp((t - (at - 0.17)) / 0.17)
        return a.lerp(b, C.smooth(u)) + Vector((0, 0, 0.75 * math.sin(math.pi * u)))

    def pose_sausage(self, t):
        o = self.props["sausage"]
        if t < 5.9:
            return
        if t < GRAB:
            p = self.sausage_at(t)
            o.location = p
            o.rotation_euler = (0, 0, p.x * 0.5)
            return
        # вкрадена: тягнеться за край столу, далі мчить полем
        if t < 11.3:
            u = (t - GRAB) / (11.3 - GRAB)
            a = self.sausage_at(GRAB - 0.01)
            o.location = a.lerp(Vector((-3.0, 4.6, -0.2)), u * u) + Vector((0, 0, 0.9 * math.sin(math.pi * u)))
            o.rotation_euler = (u * 1.3, -u * 0.6, u * 2)
        else:
            p = self.runner(t - 0.42)
            o.location = p + Vector((0, 0, -0.05 + 0.3 * abs(math.sin(t * 15))))
            o.rotation_euler = (0.9 + 0.3 * math.sin(t * 11), 0.2 * math.sin(t * 8), t * 3)

    @staticmethod
    def runner(t):
        """Траєкторія хвоста над травою (зиґзаґ із кидком на кожен біт)."""
        u = C.clamp((t - 11.1) / 3.0)
        x = C.lerp(-13.0, -24.0, u)
        y = C.lerp(3.5, 10.0, u) + 2.6 * math.sin((t - 11.1) * math.pi / 0.8)
        hop = abs(math.sin((t - 6.11) * math.pi / C.BEAT))
        return Vector((x, y, -3.6 + 0.75 * hop))

    def pose_pig(self, t):
        head = self.pig.root
        hidden = t < 5.55 or t > GRAB + 0.55
        for o in [head, *head.children_recursive]:
            o.hide_render = hidden
        ears = sniff = 0.0
        x, y, z, ang = 0.85, 4.8, -5.5, -60.0
        if 5.55 <= t < 6.11:
            # лише п'ятак: ніс догори, двічі нюхає
            rise = C.ramp(t, 5.62, 5.86)
            z = C.lerp(-4.0, -1.3, rise)
            ang = -68
            sniff = math.sin((t - 5.82) * 2 * math.pi * 5) if 5.82 < t < 6.05 else 0.0
        elif 6.11 <= t < GRAB:
            k = C.ramp(t, 6.11, 6.5)
            prev = self.sausage_at(t - 0.13)
            jab = sum(C.impulse(t, b + 0.12, 11) for b in CHASE)
            x = C.lerp(0.85, prev.x * 1.05, k)
            y = C.lerp(4.8, 4.6, k) - 0.55 * min(jab, 1.0)
            z = C.lerp(-1.3, -0.85, k) + 0.25 * min(jab, 1.0) + 0.55 * C.ramp(t, 8.6, 9.0) * (1 - C.ramp(t, 9.6, 9.9))
            ang = -55 - 6 * min(jab, 1.0)
            sniff = math.sin(t * 2 * math.pi * 2.5) * 0.7
            ears = sum(C.impulse(t, b, 8, 5) for b in CHASE) * 0.7
        elif t >= GRAB:
            u = C.clamp((t - GRAB) / 0.5)
            a = self.sausage_at(GRAB - 0.01)
            x = C.lerp(a.x, -3.5, u * u)
            y = 3.9 + 1.5 * u
            z = -0.9 - 4.5 * u * u
            ang = -45
            ears = 1.0 * math.sin(u * 9)
        head.location = (x, y, z)
        head.rotation_euler = (math.radians(ang), math.radians(6 * math.sin(t * 3.1)), 0)
        self.pig.set_snout(sniff)
        self.pig.set_ears(ears, ears * 0.7)

        tail = self.tail.root
        show = (11.25 <= t <= 14.3) or (15.62 <= t <= 16.55)
        for o in [tail, *tail.children_recursive]:
            o.hide_render = not show
        if 15.62 <= t <= 16.55:  # хвіст промайнув за столом: видно крізь рюмку
            u = (t - 15.62) / 0.93
            tail.location = (C.lerp(4.5, -5.0, u), 4.6, -0.55 + 0.45 * abs(math.sin(t * 16)))
            tail.rotation_euler = (0, math.radians(20 * math.sin(t * 13)), math.radians(-90))
        else:
            tail.location = self.runner(t)
            tail.rotation_euler = (0, math.radians(24 * math.sin(t * 13)), math.radians(-90))

    def pose_camera(self, t):
        pos = C.path(t, CAM)
        tgt = C.path(t, TGT)
        j = self.jolt(t)
        pos += Vector((0.03 * j, 0, 0.07 * j))
        tgt += Vector((0, 0, 0.045 * j))
        pos.z += 0.02 * math.sin(t * 2.2)
        lens = scalar(t, LENS)
        focus = Vector((0, 0, 0.6))
        aperture = 0.11
        if 4.5 <= t < 5.2:
            aperture = 0.09
            focus = Vector((-0.7, 0.3, 0.8))
        elif 5.62 <= t < GRAB + 0.3:
            focus = Vector((0, 0.6, 0.6)).lerp(Vector((0.5, 2.7, 0.55)), C.ramp(t, 5.68, 5.95))
            aperture = 0.13
        elif 11.3 <= t < 14.3:
            focus = self.runner(t) + Vector((0, 0, 1.0))
            aperture = 0.22
        fstop = (lens / 1000) / aperture
        C.set_camera(self.cam, pos, tgt, lens, fstop, focus)

    # ---------- геометрія та матеріали (не запікаються) ----------
    def dynamic(self, t):
        level = 0.93 * C.ramp(t, POUR + 0.04, 5.74)
        ripple = 0.0
        if t > RETURN:
            ripple = sum(C.impulse(t, b, 5.5) for b in BEATS_END) * 0.020
        if POUR < t < 6.3:
            ripple = 0.018 * (1 - C.ramp(t, 5.8, 6.3))
        for at in (GRAB,):
            ripple += 0.03 * C.impulse(t, at, 3) * (t >= at)
        Y.liquid(self.vodka, level, ripple, t * 26)

        pouring = POUR - 0.04 < t < 5.73
        self.stream.hide_render = not pouring
        if pouring:
            s = self.props["shtof"]
            mouth = s.matrix_world @ Vector((0, 0, 2.06))
            end = Vector((0.0, 0.0, 0.2 + 0.76 * level))
            fall = C.ramp(t, POUR - 0.04, POUR + 0.07)
            thin = 1 - C.ramp(t, 5.62, 5.73)
            pts, rad = [], []
            for i in range(14):
                u = i / 13 * fall
                p = mouth.lerp(end, u)
                p.z = C.lerp(mouth.z, end.z, u ** 1.7)
                p.x += 0.006 * math.sin(u * 30 - t * 50)
                pts.append(p)
                rad.append((0.052 - 0.018 * u) * (0.25 + 0.75 * thin))
            C.update_tube(self.stream.data, pts, rad, 10)

        # лампа й гірлянда
        lit = C.ramp(t, 4.51, 4.62)
        flick = 1 + 0.08 * math.sin(t * 27) + 0.05 * math.sin(t * 41)
        beat = max(0.0, C.impulse((t - 6.11) % C.BEAT, 0, 7)) if t > 6.11 else 0.0
        self.flame.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = \
            18 * lit * flick
        self.kero_light.data.energy = 70 * lit * flick * (1 + 0.5 * C.impulse(t, 4.51, 6) * (t >= 4.51))
        for i, m in enumerate(self.bulbs):
            on = C.ramp(t, 4.91 + 0.012 * (i % 16), 4.99 + 0.012 * (i % 16))
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = \
                on * (7 + (5 * beat if (i + int(max(t - 6.11, 0) / C.BEAT)) % 2 else 0))
        # початок: темнувато, на ударі 2,87 подвір'я «прокидається»
        wake = C.ramp(t, HIT - 0.02, HIT + 0.1)
        self.sky.inputs["Strength"].default_value = C.lerp(0.55, 1.0, wake)
        self.key.data.energy = C.lerp(28, 115, wake) + 70 * C.impulse(t, HIT, 6) * (t >= HIT)
        self.sc.view_settings.exposure = C.lerp(-0.5, 0.6, C.ramp(t, 0.0, 0.16)) + 0.0
        self.rim.data.energy = 55 + (90 * C.impulse(t, 0.14, 4) if t >= 0.14 else 0)

    def bake(self):
        sc = self.sc
        n = int(round(END * C.FPS))
        sc.frame_start, sc.frame_end = 0, n - 1
        moving = [self.glass, self.hand, self.cam, self.pig.root, self.pig.snout, self.tail.root,
                  *self.pig.ears, *self.props.values(), *[c[0] for c in self.crumbs]]
        hide = [self.hand, *self.hand.children, self.pig.root, *self.pig.root.children_recursive,
                self.tail.root, *self.tail.root.children_recursive]
        for f in range(-1, n + 1):
            self.pose(max(f, 0) / C.FPS)
            for o in moving:
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
                o.keyframe_insert("scale", frame=f)
            for o in hide:
                o.keyframe_insert("hide_render", frame=f)
            self.cam.data.keyframe_insert("lens", frame=f)
            self.cam.data.dof.keyframe_insert("focus_distance", frame=f)
            self.cam.data.dof.keyframe_insert("aperture_fstop", frame=f)

    def render(self, frame, path):
        self.sc.frame_set(frame)
        self.dynamic(frame / C.FPS)
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", help="часи в секундах через кому")
    ap.add_argument("--frames", nargs=2, type=int, help="перший і останній кадр")
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--width", type=int, default=540)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--threshold", type=float, default=0.1)
    ap.add_argument("--gpu", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    s = Intro(a.width, a.samples)
    s.sc.cycles.adaptive_threshold = a.threshold
    if a.gpu:
        print("GPU:", C.use_gpu(s.sc) or "не знайдено, рендер на CPU")
    s.bake()
    if a.stills:
        frames = [int(round(float(x) * C.FPS)) for x in a.stills.split(",")]
    else:
        frames = range(a.frames[0], a.frames[1] + 1, a.step)
    for f in frames:
        path = os.path.join(a.out, "f%04d.png" % f)
        if a.frames and os.path.exists(path):
            continue
        s.render(f, path)
        print("FRAME", f, flush=True)


if __name__ == "__main__":
    main()
