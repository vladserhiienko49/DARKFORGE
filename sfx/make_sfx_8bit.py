"""8-bit SFX generator: key pickup + seamless footstep loop.

Тільки стандартна бібліотека. Запуск:  python make_sfx_8bit.py
Результат: key_pickup.wav, footsteps_loop.wav (поруч зі скриптом).
"""
import math
import os
import random
import struct
import wave

RATE = 22050
BITS_LEVELS = 24  # грубе квантування під 8-bit звучання
OUT = os.path.dirname(os.path.abspath(__file__))


def crush(s):
    """Квантування до кількох рівнів — дає 8-bit хрускіт."""
    s = max(-1.0, min(1.0, s))
    return round(s * BITS_LEVELS) / BITS_LEVELS


def write_wav(name, samples):
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        frames = b"".join(struct.pack("<h", int(crush(s) * 0.8 * 32767)) for s in samples)
        w.writeframes(frames)
    print("wrote", path, f"{len(samples) / RATE:.3f}s")


def square(freq, t, duty=0.5):
    return 1.0 if (freq * t) % 1.0 < duty else -1.0


def key_pickup():
    # Висхідний арпеджіо-хвіст: G5 C6 E6 G6 + коротке "дзень" фіналу
    notes = [(784, 0.05), (1047, 0.05), (1319, 0.05), (1568, 0.05), (2093, 0.22)]
    out = []
    for freq, dur in notes:
        n = int(RATE * dur)
        for i in range(n):
            t = i / RATE
            env = math.exp(-t * (6.0 if dur < 0.1 else 3.0))
            out.append(square(freq, t) * env)
    # Легкий вібрато-хвіст на фіналі, щоб не звучало сухо
    tail_start = len(out) - int(RATE * 0.22)
    for i in range(tail_start, len(out)):
        t = (i - tail_start) / RATE
        out[i] *= 0.85 + 0.15 * math.sin(2 * math.pi * 7 * t)
    # Короткі фейди на початку і в кінці — без клацань
    fade_in = int(RATE * 0.001)
    fade_out = int(RATE * 0.01)
    for i in range(fade_in):
        out[i] *= i / fade_in
    for i in range(fade_out):
        out[-1 - i] *= i / fade_out
    return out


def step(seed, pitch=1.0, length=0.12):
    """Один крок: короткий шум (хрускіт) + низький 'тук' з падінням тону."""
    rnd = random.Random(seed)
    n = int(RATE * length)
    attack = int(RATE * 0.002)  # 2 мс нарощування — без клацання на шві петлі
    out = []
    lp = 0.0
    phase = 0.0
    for i in range(n):
        t = i / RATE
        noise = rnd.uniform(-1, 1)
        lp += 0.22 * (noise - lp)  # одно-полюсний low-pass
        crunch = lp * math.exp(-t * 60.0)
        f = (110 - 60 * min(t / 0.05, 1.0)) * pitch  # падіння 110 → 50 Гц
        phase += f / RATE
        thud = (1.0 if (phase % 1.0) < 0.5 else -1.0) * math.exp(-t * 35.0) * 0.6
        s = (crunch * 1.4 + thud) * 0.9
        if i < attack:
            s *= i / attack
        out.append(s)
    return out


def footsteps_loop():
    # Петля 1.0 с: два кроки (ліва/права нога), вони повністю вкладаються
    # у петлю і закінчуються тишею — шов чистий.
    total = int(RATE * 1.0)
    buf = [0.0] * total
    left = step(seed=1, pitch=1.00)
    right = step(seed=2, pitch=1.08)
    for offset, data in ((0.0, left), (0.5, right)):
        start = int(RATE * offset)
        for i, s in enumerate(data):
            buf[start + i] += s
    peak = max(1e-9, max(abs(x) for x in buf))
    return [x / peak for x in buf]


if __name__ == "__main__":
    write_wav("key_pickup.wav", key_pickup())
    write_wav("footsteps_loop.wav", footsteps_loop())
