"""Lifelike motion with no motion capture: layered, never-repeating signals. Every value depends only on time, so a render
that stops and resumes draws exactly the same frames.   noise = fast wander, held = settle, hold, shift, like a person."""
import math, random
from mathutils import Vector, noise as _n

_KEYS = {}


def minjerk(u):
    """The speed profile of a human reach: starts and lands softly."""
    u = max(0.0, min(1.0, u))
    return u * u * u * (10 + u * (-15 + 6 * u))


def noise(t, seed, rate):
    p = Vector((t * rate, seed * 7.31, seed * 1.77))
    return max(-1.0, min(1.0, 1.5 * _n.noise(p) + 0.5 * _n.noise(p * 2.3)))


def _keys(seed, every):
    k = _KEYS.get((seed, every))
    if k is None:
        r = random.Random(1000 + seed); t = -r.uniform(0, every); value = r.uniform(-1, 1); k = [(t, value, value)]
        while t < 240:
            t += every * r.uniform(0.55, 1.45)
            new = r.uniform(-1, 1)
            if abs(new - value) < 0.5: new = -value + r.uniform(-0.2, 0.2)    # a shift must be a real shift
            k.append((t, value, new)); value = new
        _KEYS[(seed, every)] = k
    return k


def held(t, seed, every, move):
    """-1..1: stays put, then moves over `move` seconds to somewhere else."""
    value = 0.0
    for start, old, new in _keys(seed, every):
        if start > t: break
        value = old + (new - old) * minjerk((t - start) / move)
    return value


def blink(t, seed=3):
    """Eyelids: irregular, quick to close, slower to open, now and then twice."""
    r = random.Random(seed); at = r.uniform(0.6, 2.0)
    while at < t + 1:
        u = t - at
        if 0 <= u < 0.26:
            return u / 0.07 if u < 0.07 else (1.0 if u < 0.12 else max(0.0, 1 - (u - 0.12) / 0.14))
        at += 0.34 if r.random() < 0.14 else r.uniform(1.8, 4.6)
    return 0.0
