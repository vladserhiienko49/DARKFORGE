#!/usr/bin/env python3
"""PREVIEW зі звуком на всі 30 с (лише для перевірки синхрону, не для публікації).

    python preview_audio.py уривок.wav video.mp4 out.mp4 [мінус.wav]

Якщо уривок коротший за відео, після 19.1 с повторюється приспів з того самого уривка
(16 долей, склейка по долі), а наприкінці звук плавно затихає. Коли буде повний звук,
передайте його: тоді він береться як є.
"""
import subprocess
import sys

import numpy as np
import soundfile as sf

DUR = 30.0


def B(k):
    return .144 + k * (60 / 101.25)


def load(path):
    y, sr = sf.read(path, always_2d=True, dtype='float32')
    return (y if y.shape[1] == 2 else np.repeat(y[:, :1], 2, 1)), sr


def join(a, b, sr, fade=.03):
    """Склейка з коротким перехресним загасанням: b починається на fade раніше за кінець a."""
    n = int(fade * sr)
    k = np.linspace(0, np.pi / 2, n, dtype=np.float32)[:, None]
    return np.concatenate([a[:-n], a[-n:] * np.cos(k) + b[:n] * np.sin(k), b[n:]])


def build(src, tail=None):
    y, sr = load(src)
    n = int(round(DUR * sr))
    loud = np.nonzero(np.abs(y).max(1) > .02)[0]
    if loud[-1] / sr >= DUR - .5:
        out = y[:n].copy()
    else:
        i = lambda t: int(round((t - .02) * sr))  # удари в уривку на ~10 мс раніше сітки
        pad = int(.03 * sr)
        chorus = y[i(B(16)):i(B(32)) + pad]
        out = join(y[:i(B(32)) + pad], chorus, sr)
        end = load(tail)[0] if tail else y
        left = n - len(out) + pad
        out = join(out, end[i(B(16)):i(B(16)) + left], sr)
    out = out[:n]
    out = np.pad(out, ((0, n - len(out)), (0, 0)))
    f = int(.9 * sr)
    out[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None] ** 1.5
    return out, sr


if __name__ == '__main__':
    src, video, dst = sys.argv[1:4]
    out, sr = build(src, sys.argv[4] if len(sys.argv) > 4 else None)
    wav = dst + '.wav'
    sf.write(wav, out, sr, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', dst],
                   check=True)
    step = sr // 2
    print('RMS по пів секунди:', ' '.join(f'{np.sqrt(np.mean(out[i:i + step] ** 2)):.2f}' for i in range(0, len(out), step)))
