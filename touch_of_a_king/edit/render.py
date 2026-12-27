#!/usr/bin/env python3
"""Монтаж і рендер THE TOUCH OF A KING.

    python render.py stills 0.5 2.2 ...     # окремі кадри в out/stills
    python render.py video out/v1 [procs]   # усі кадри + mp4
"""
import json
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np

cv2.setNumThreads(1)

import fx  # noqa: E402
from fx import H, HERE, W, affine_frame, chroma, dir_blur, ease_out, finish, hexc, noise, over, smooth, text_layer  # noqa: E402
from scenes import B, SHOTS  # noqa: E402

FPS, DUR = 30, 30.0
N = int(DUR * FPS)

# (час, сила ривка, спалах, колір спалаху)
ACCENTS = [(B(0), .7, 0, None), (B(1), .3, 0, None), (B(2), .35, 0, None), (B(3), .5, .35, '#ffffff'), (B(5), .9, .2, '#ffffff'),
           (B(6), .7, 0, None), (B(7), .7, 0, None), (B(8), .5, 0, None), (5.28, 1.0, .5, '#ffffff'), (B(9), .5, 0, None),
           (B(10), .8, .25, '#ffffff'), (B(11), .4, 0, None), (6.89, 1.0, .6, '#ffffff'), (B(12), .4, 0, None),
           (B(13), .8, .3, '#ffffff'), (B(14), .45, 0, None), (8.80, 1.1, .35, '#ffffff'), (B(16), .6, 0, None),
           (10.46, 1.5, .95, '#fff0c0'), (11.19, 1.1, .6, '#ffd870'), (B(20), 1.0, .4, '#ffd870'), (B(21), 1.0, .4, '#ffd870'),
           (B(22), .9, .35, '#ffd870'), (B(23), .45, 0, None), (B(24), 1.8, 1.0, '#fff6dd'), (14.74, 1.0, 0, None),
           (B(25), .8, 0, None), (B(26), .9, .2, '#ffd870'), (B(27), 1.0, .4, '#ffd870'), (16.89, .7, 0, None),
           (B(29), 1.1, .35, '#ffffff'), (17.87, 1.0, .35, '#ffd870'), (B(32), 2.0, 1.0, '#ffffff'), (B(33), .8, .15, '#ffd870'),
           (B(34), .8, .15, '#ffd870'), (B(35), .8, .15, '#ffd870'), (B(36), 1.2, .45, '#ffd870'), (B(37), 1.2, .45, '#ffd870'),
           (B(38), .9, .3, '#ffd870'), (B(38) + .34, 1.6, .55, '#fff0c0'), (B(39), 1.2, .45, '#ffd870'), (B(40), 1.0, .5, '#fff0c0'),
           (B(41), .5, 0, None), (B(42), .9, .3, '#ffd870'), (B(43), .6, 0, None), (B(44), 2.0, 1.0, '#fff6dd'),
           (B(46), .4, 0, None), (28.0, 1.0, .65, '#fff0c0'), (B(48), .5, 0, None)]
# склейки з «хлистом»: (час, напрямок x, y)
WHIPS = [(B(5), 1, 0), (B(13), 0, 1), (B(21), -1, 0), (B(27), 0, -1), (B(40), 0, 1)]
# склейки чорнильним мазком: (час, колір краю)
WIPES = [(B(10), '#f4efe6'), (B(16), '#0a0810'), (B(22), '#ffd27a')]

CHUNKS = [(0, 'STAND STILL', 0, 2), (0, 'EYES CLOSED', 2, 4), (0, 'LET THE WORLD', 4, 7), (0, 'JUST PASS ME BY', 7, 11),
          (1, 'PAIN PILLS', 0, 2), (1, 'NICE CLOTHES', 2, 4), (1, 'IF I FALL', 4, 7), (1, 'I THINK I FLY', 7, 11),
          (2, 'TOUCH ME', 0, 2), (2, 'MIDAS', 2, 3), (2, 'MAKE ME PART', 3, 6), (2, 'OF YOUR DESIGN', 6, 9),
          (3, 'NONE TO GUIDE US', 0, 4), (3, 'I FEEL FEAR', 4, 7), (3, 'FOR THE VERY', 7, 10), (3, 'LAST TIME', 10, 12)]


def captions():
    words = json.load(open(f'{HERE}/assets/words.json'))
    lines = [[w for w in words if w['line'] == i] for i in range(4)]
    out = []
    for li, text, a, b in CHUNKS:
        ws = lines[li][a:b]
        out.append((ws[0]['t0'] - .05, ws[-1]['t1'] + .35, text.split(), [w['t0'] for w in ws]))
    for i in range(len(out) - 1):
        out[i] = (out[i][0], min(out[i][1], out[i + 1][0]), out[i][2], out[i][3])
    out[-1] = (out[-1][0], 19.08, out[-1][2], out[-1][3])  # перед дропом субтитр зникає
    return out


CAPS = captions()


def draw_caption(img, t):
    for start, end, words, times in CAPS:
        if not start <= t < end:
            continue
        big = words == ['MIDAS']
        size = 130 if big else 68
        lays = [text_layer(w, size, 'Black', 3, gradient=(start > 10.0), color='#fbf7ef') for w in words]
        gap = size * .34
        widths = [l.a.shape[1] - size for l in lays]
        total = sum(widths) + gap * (len(words) - 1)
        k = min(1.0, 940 / total)
        x = 540 - total * k / 2
        for lay, wd, tw in zip(lays, widths, times):
            if t >= tw - .04:
                pop = ease_out((t - tw + .04) / .14, 3)
                lay.draw(img, x + wd * k / 2, 1385 + (1 - pop) * 26, k * (1.35 - .35 * pop), alpha=float(pop))
            x += (wd + gap) * k


def shot_at(t):
    for i in range(len(SHOTS) - 1, -1, -1):
        if t >= SHOTS[i][0] - 1e-6:
            return i
    return 0


def raw(i, t):
    start, fn = SHOTS[i]
    return fn(t, t - start)


def frame(n):
    t = n / FPS
    i = shot_at(t + .5 / FPS)
    img = raw(i, t)
    for when, col in WIPES:
        d = t - when
        if -.001 <= d < .2:
            prev = raw(i - 1, when - .02)
            p = ease_out(d / .2, 2) * 1.5 - .25
            field = (fx.XX + (noise(5, 0, 0, 1.6, 1.6) - .5) * 900 + (noise(13, 0, 0, 5, 1.2) - .5) * 420) / W
            m = smooth(p - .03, p + .03, field)[..., None]
            img = img * (1 - m) + prev * m
            edge = np.exp(-((field - p) / .07) ** 2)
            over(img, hexc(col), np.clip(edge * 1.3, 0, 1))
    for when, dx, dy in WHIPS:
        d = t - when
        if -.1 < d < .1:
            k = (1 - abs(d) / .1) ** 2
            sgn = 1 if d < 0 else -1
            img = affine_frame(img, 1.0, -dx * sgn * k * 240, -dy * sgn * k * 240)
            img = dir_blur(img, dx * k * 150, dy * k * 150)
    # ривки: чіткий поштовх і швидке загасання
    zoom, ox, oy, rot, fl, ch = 1.0, 0.0, 0.0, 0.0, None, 0.0
    for j, (when, s, f, col) in enumerate(ACCENTS):
        d = t - when + .5 / FPS
        if 0 <= d < .4:
            e = np.exp(-d / .075)
            zoom += .052 * s * e
            ang = j * 2.4
            kick = np.cos(d * 52) * e * 17 * s
            ox += np.cos(ang) * kick
            oy += np.sin(ang) * kick
            rot += np.sin(ang * 1.7) * .7 * s * e * np.cos(d * 40)
            ch += 7 * s * e
            if f and d < .3:
                fl = (f * np.exp(-d / .065), col)
    img = affine_frame(img, zoom + abs(rot) * .012 + (abs(ox) + abs(oy)) / 900, ox, oy, rot)
    img = chroma(img, ch)
    if fl:
        a = min(fl[0], .92)
        img = 1 - (1 - np.clip(img, 0, 1)) * (1 - a * hexc(fl[1]))
    img = finish(img.astype(np.float32), n, bloom=.5 if t > 10.4 else .35, grain=.018)
    return (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)


JPG = [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]


def write(args):
    n, out = args
    cv2.imwrite(f'{out}/{n:04d}.jpg', frame(n), JPG)
    return n


def captioned(img8, n):
    img = img8.astype(np.float32) / 255
    draw_caption(img, n / FPS)
    return (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)


def caption_pass(args):
    n, out = args
    cv2.imwrite(f'{out}/frames_sub/{n:04d}.jpg', captioned(cv2.imread(f'{out}/frames/{n:04d}.jpg'), n), JPG)


def encode(frames, mp4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{frames}/%04d.jpg', '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p',
                    '-profile:v', 'high', '-movflags', '+faststart', '-r', str(FPS), mp4], check=True)


def main():
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{HERE}/out/stills', exist_ok=True)
        for s in sys.argv[2:]:
            n = round(float(s) * FPS)
            cv2.imwrite(f'{HERE}/out/stills/{float(s):05.2f}.jpg', captioned(frame(n), n))
        return
    out = sys.argv[2]
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    frames = f'{out}/frames'
    os.makedirs(frames, exist_ok=True)
    os.makedirs(f'{out}/frames_sub', exist_ok=True)
    todo = [n for n in range(N) if not os.path.exists(f'{frames}/{n:04d}.jpg')]
    with Pool(procs) as pool:
        for k, _ in enumerate(pool.imap_unordered(write, [(n, frames) for n in todo], chunksize=4)):
            if k % 100 == 0:
                print(f'{k}/{len(todo)}', flush=True)
        pool.map(caption_pass, [(n, out) for n in range(N)], chunksize=16)
    encode(frames, f'{out}/touch_of_a_king_nosubs.mp4')
    encode(f'{out}/frames_sub', f'{out}/touch_of_a_king.mp4')
    print('OK', out)


if __name__ == '__main__':
    main()
