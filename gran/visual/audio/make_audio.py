"""Звук тестової сцени: дві репліки з еталона голосу Лазаря + синтезований ембієнт.

python audio/make_audio.py  ->  audio/track.wav та audio/mouth.json (рух губ по кадрах)
Потрібні numpy, soundfile, soxr. Нічого не завантажується з мережі.
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr

HERE = Path(__file__).resolve().parent
SR, FPS, DUR = 48000, 30, 12.6
rng = np.random.default_rng(7)
N = int(DUR * SR)
T = np.arange(N) / SR
mix = np.zeros((N, 2))


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    sig = sig[: max(0, N - i)]
    mix[i : i + len(sig), 0] += sig * gain * min(1, 1 - pan)
    mix[i : i + len(sig), 1] += sig * gain * min(1, 1 + pan)


def lowpass(x, hz):
    f = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f / (1 + (freq / hz) ** 4), len(x))


def bandpass(x, lo, hi):
    f = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    return np.fft.irfft(f / (1 + (freq / hi) ** 4) / (1 + (lo / freq) ** 4), len(x))


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay)


def noise(sec):
    return rng.standard_normal(int(sec * SR))


# фон: гул генераторів, повітря у вентиляції, лопаті вентилятора
drone = np.sin(2 * np.pi * 49 * T) + 0.6 * np.sin(2 * np.pi * 73.6 * T + 1) + 0.25 * np.sin(2 * np.pi * 147 * T)
add(drone * (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * T)), 0, 0.030)
air = bandpass(noise(DUR), 120, 900)
air /= np.abs(air).max()
add(air * (0.8 + 0.2 * np.sin(2 * np.pi * 1.5 * T)), 0, 0.075)

# далека сирена
for k, at in enumerate(np.arange(0.4, DUR - 1, 1.9)):
    t = np.arange(int(0.7 * SR)) / SR
    tone = np.sin(2 * np.pi * (392 if k % 2 == 0 else 330) * t) * np.sin(np.pi * t / 0.7) ** 2
    add(lowpass(tone, 700), at, 0.022, 0.5)


def click(at, gain=0.5, pan=-0.3):
    n = int(0.09 * SR)
    add(bandpass(noise(0.09), 1500, 7000) * env(n, 0.001, 0.008), at, gain * 0.5, pan)
    add(np.sin(2 * np.pi * 130 * np.arange(n) / SR) * env(n, 0.002, 0.025), at, gain, pan)


def beep(at, hz=1180, gain=0.08, length=0.09, pan=-0.2):
    t = np.arange(int(length * SR)) / SR
    add(np.sign(np.sin(2 * np.pi * hz * t)) * 0.4 * np.sin(np.pi * t / length) ** 0.4, at, gain, pan)


# план A: кнопка і перемикання камери
click(2.05)
add(bandpass(noise(0.35), 2000, 9000) * env(int(0.35 * SR), 0.005, 0.09), 2.12, 0.10, -0.4)
beep(2.2, 880)
beep(2.34, 1320)
# план B: тривога
for i in range(3):
    beep(5.05 + i * 0.23, 960, 0.13)
beep(6.9, 960, 0.06)
beep(7.13, 960, 0.06)


def groan(at, length, gain, pan):
    """Скрегіт важких дверей."""
    n = int(length * SR)
    t = np.arange(n) / SR
    wob = 1 + 0.06 * np.sin(2 * np.pi * 2.3 * t) + 0.04 * np.cumsum(rng.standard_normal(n)) / np.sqrt(n)
    phase = np.cumsum(2 * np.pi * (88 + 34 * t / length) * wob / SR)
    saw = ((phase / (2 * np.pi)) % 1) * 2 - 1
    scrape = bandpass(noise(length), 600, 2600) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t) ** 2)
    sig = bandpass(saw, 180, 1400) + 0.5 * scrape
    add(sig * np.sin(np.pi * np.minimum(1, t / length)) ** 0.6, at, gain, pan)


groan(5.45, 1.9, 0.05, -0.1)                     # ледь чути з динаміка камери
click(8.55, 0.9, 0.5)                            # засув за спиною
groan(8.65, 2.5, 0.16, 0.45)
add(bandpass(noise(0.4), 300, 2500) * np.sin(np.pi * np.arange(int(0.4 * SR)) / (0.4 * SR)) ** 2, 9.6, 0.05)  # куртка при повороті

# поява постаті: низький удар
n = int(1.8 * SR)
t = np.arange(n) / SR
add(np.sin(2 * np.pi * np.cumsum(34 + 40 * np.exp(-t * 6)) / SR) * env(n, 0.004, 0.55), 10.9, 0.5)

# голос: фрагменти еталона gran/lazar/reference.wav (час у записі -> час у сцені)
wav, sr = sf.read(HERE.parent.parent / "lazar" / "reference.wav", dtype="float64")
wav = soxr.resample(wav, sr, SR)
wav *= 0.55 / np.abs(wav).max()
ir = lowpass(noise(0.35), 3500) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.08)
ir /= np.abs(ir).sum() / 6
speech = np.zeros(N)
for src0, src1, at in [(2.28, 3.98, 3.25), (4.14, 5.52, 11.05)]:
    cut = wav[int(src0 * SR) : int(src1 * SR)].copy()
    fade = int(0.03 * SR)
    cut[:fade] *= np.linspace(0, 1, fade)
    cut[-fade:] *= np.linspace(1, 0, fade)
    i = int(at * SR)
    speech[i : i + len(cut)] += cut
wet = np.fft.irfft(np.fft.rfft(speech, N + len(ir)) * np.fft.rfft(ir, N + len(ir)))[:N]
add(speech + 0.10 * wet, 0)

# рух губ: гучність мовлення по кадрах
hop = SR // FPS
rms = np.array([np.sqrt(np.mean(speech[i * hop : (i + 1) * hop] ** 2)) for i in range(int(DUR * FPS))])
ref = np.percentile(rms[rms > 0.01], 85)
op = np.clip(rms / ref, 0, 1) ** 0.8 * 0.85
op = np.where(op < 0.12, 0, op)
op = np.convolve(op, [0.2, 0.6, 0.2], mode="same")
(HERE / "mouth.json").write_text(json.dumps([round(float(v), 3) for v in op]))

fade = np.minimum(1, np.minimum(T / 0.3, (DUR - T) / 0.3))
mix *= fade[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.95)
sf.write(HERE / "track.wav", mix, SR)
print("OK", HERE / "track.wav", "peak", round(float(np.abs(mix).max()), 2))
