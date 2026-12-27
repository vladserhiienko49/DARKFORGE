"""Акторська гра: ключові кадри, моргання, дрібні рухи очей і голови."""
import numpy as np

from fx import ease_io

# моменти мимовільного моргання (с); там, де очі заплющені за сценою, не діють
BLINKS = (6.45, 7.62, 8.42, 9.38, 10.2, 11.55, 13.75, 14.6, 15.33, 16.02, 16.62, 17.5, 20.05, 21.2,
          24.72, 27.25, 27.95, 28.45, 29.0)


def K(t, *keys):
    """Плавна крива за ключами (час, значення); значення — число або пара."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            k = ease_io((t - t0) / max(t1 - t0, 1e-6))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * k for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * k
    return keys[-1][1]


def pulse(t, at, rise=.08, fall=.25):
    """Короткий сплеск 0→1→0 (кивок, здригання)."""
    d = t - at
    if d < 0 or d > rise + fall:
        return 0.0
    return float(ease_io(d / rise) if d < rise else 1 - ease_io((d - rise) / fall))


def blink_at(t):
    return max((pulse(t, b - .06, .06, .11) for b in BLINKS), default=0.0)


def _wave(t, f, ph):
    return np.sin(t * f + ph) * .65 + np.sin(t * f * 2.37 + ph * 1.7) * .35


def alive(t, face):
    """Додає до гри сцени те, що робить живе обличчя: моргання, погляд, що не завмирає, подих."""
    f = dict(face)
    bl = f.get('blink', 0.0)
    if not isinstance(bl, (tuple, list)):
        f['blink'] = max(bl, blink_at(t))
    # саккади: погляд перескакує дрібними кроками
    step = int(t / .43)
    rng = np.random.default_rng(1000 + step)
    prev = np.random.default_rng(999 + step)
    k = min(1.0, (t - step * .43) / .07)
    jit = prev.uniform(-1, 1, 2) * (1 - k) + rng.uniform(-1, 1, 2) * k
    gx, gy = f.get('gaze', (0.0, 0.0))
    f['gaze'] = (gx + jit[0] * .07, gy + jit[1] * .04)
    f['yaw'] = f.get('yaw', 0.0) + _wave(t, 1.7, .3) * 1.8
    f['pitch'] = f.get('pitch', 0.0) + _wave(t, 1.3, 2.1) * 1.3
    f['roll'] = f.get('roll', 0.0) + _wave(t, 1.1, 4.0) * .9
    f['breathe'] = f.get('breathe', 0.0) + np.sin(t * 2.5) * .7
    f['brow_l'] = f.get('brow_l', 0.0) + max(0.0, _wave(t, 2.2, 1.0)) * .1
    f['brow_r'] = f.get('brow_r', 0.0) + max(0.0, _wave(t, 1.9, 3.0)) * .1
    return f
