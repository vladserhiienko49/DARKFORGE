import numpy as np, soundfile as sf, scipy.signal as ss, pyworld as pw, subprocess
def smooth_noise(n, rate, seed):
    r = np.random.default_rng(seed); k = max(2, int(n / rate)); v = r.normal(0, 1, k + 2)
    return np.interp(np.linspace(0, k, n), np.arange(k + 2), v)
def transform(x, sr, expr, st, fall, alpha=0.88, target=88.0):
    x = (x.mean(1) if x.ndim > 1 else x).astype(np.float64)
    f0, t = pw.harvest(x, sr, f0_floor=60, f0_ceil=320, frame_period=5.0); f0 = pw.stonemask(x, f0, t, sr)
    sp = pw.cheaptrick(x, f0, t, sr); ap = pw.d4c(x, f0, t, sr)
    v = f0 > 0; m = np.exp(np.mean(np.log(f0[v])))
    # loose declination + exaggerated deviation
    f = np.zeros_like(f0); f[v] = m * (f0[v] / m) ** expr
    idx = np.where(v)[0]; k = (idx - idx[0]) / max(1, idx[-1] - idx[0])
    f[idx] *= (1 + 0.04 * (1 - k)) * (1 - fall * np.clip((k - 0.72) / 0.28, 0, 1) ** 1.5)
    f *= (target / m) * 2 ** (st / 12)
    jit = 1 + 0.012 * smooth_noise(len(f), 28, 1) + 0.006 * smooth_noise(len(f), 6, 2); f[v] *= jit[v]
    # formants down: sp'(f) = sp(f / alpha)
    nb = sp.shape[1]; src = np.arange(nb) / alpha; i0 = np.clip(src.astype(int), 0, nb - 2); w = (src - i0)[None, :]
    sp2 = np.exp((1 - w) * np.log(sp[:, i0] + 1e-16) + w * np.log(sp[:, np.clip(i0 + 1, 0, nb - 1)] + 1e-16))
    ap2 = np.clip(ap ** 0.78, 0, 0.97)
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), sr, 5.0)
    return y.astype(np.float32), sr
def post(y, sr, tempo):
    sf.write("/tmp/_v4in.wav", y, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_v4in.wav", "-af", f"rubberband=tempo={min(1.06, tempo * 1.08):.3f}:pitch=1.0:formant=preserved:pitchq=quality,aresample=48000", "/tmp/_v4out.wav"], check=True)
    y, sr = sf.read("/tmp/_v4out.wav"); y = y.astype(np.float32)
    y = y + 0.30 * ss.sosfilt(ss.butter(2, [80, 240], "band", fs=sr, output="sos"), y)
    y = ss.sosfilt(ss.butter(2, 70, "high", fs=sr, output="sos"), y); y = ss.sosfilt(ss.butter(4, 9500, "low", fs=sr, output="sos"), y)
    n = int(sr * 1.1); tt = np.arange(n) / sr; rng = np.random.default_rng(2); ir = rng.normal(0, 1, n) * np.exp(-tt / 0.26); ir[:int(.01 * sr)] = 0
    wet = np.pad(ss.fftconvolve(y, ir.astype(np.float32)), (0, 1))[: len(y) + n]
    out = np.concatenate([y, np.zeros(n)]) + wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * 0.12
    return (out / np.abs(out).max() * 0.89).astype(np.float32)
