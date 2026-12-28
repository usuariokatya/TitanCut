"""Efectos de sonido fabricados con matemáticas: sin licencias ni derechos de nadie."""
import functools
import numpy as np
from .medios import SR


def _banda(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f * np.exp(-((np.log(q + 1) - np.log((lo * hi) ** .5)) / np.log((hi / lo) ** .5)) ** 2), len(x))


@functools.lru_cache(None)
def efecto(n):
    r = np.random.default_rng(4); T = lambda d: np.arange(int(d * SR)) / SR
    if n == "barrido":
        t = T(.5); x = r.normal(size=len(t)); x = (_banda(x, 300, 1500) * (1 - t / .5) + _banda(x, 1500, 7000) * t / .5) * np.sin(np.pi * t / .5) ** 2
    elif n == "golpe":
        t = T(.45); x = np.sin(2 * np.pi * (55 * t + 2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11) + .35 * _banda(r.normal(size=len(t)), 500, 4000) * np.exp(-t * 60)
    else:
        t = T(.16); x = np.sin(2 * np.pi * (420 * t + 1500 * t * t)) * np.exp(-t * 28) * np.minimum(1, t * 600)
    return (x / np.abs(x).max() * .8).astype(np.float32)


def lista(clips, G, rotulos):
    """(sonido, segundo, volumen). Pocos y repartidos: que acompañen, no que cansen."""
    r = []; t = 0; ult = -9
    for c in clips:
        if c.get("z") == "lento" and t > 1 and t - ult > 4: r.append(("barrido", max(0, t - .2), .3)); ult = t
        t += c["e"] - c["s"]
    ult = -9
    for g in G:
        for p in g["p"]:
            if p.get("k") and p["a"] - ult > 2.5: r.append(("golpe" if p["k"] == "rojo" else "pop", p["a"], .35)); ult = p["a"]
    for q in rotulos: r += [("barrido", max(0, q["t"] - .15), .4), ("golpe", q["t"] + .3, .5)]
    return r
