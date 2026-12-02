"""Original synthesised ambience and foley (no third-party audio, so no licence or reuse problem).
All sounds are generated from noise and tones; levels are relative, set by the mixer."""
import numpy as np

SR = 48000
_rng = np.random.default_rng(11)


def _lp(x, hz):
    a = np.exp(-2 * np.pi * hz / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):         # one-pole low-pass; fine for short beds
        s = (1 - a) * x[i] + a * s; y[i] = s
    return y


def _fast_lp(x, hz):
    n = max(int(SR / hz), 1)
    k = np.ones(n) / n
    return np.convolve(x, k, "same")


def noise(seconds, colour="white"):
    x = _rng.standard_normal(int(seconds * SR)).astype(np.float32)
    if colour == "brown":
        x = np.cumsum(x); x -= np.convolve(x, np.ones(SR // 2) / (SR // 2), "same")
    elif colour == "pink":
        x = _fast_lp(x, 6000) + .5 * _fast_lp(x, 1200) + .25 * _fast_lp(x, 300)
    return x / (np.abs(x).max() + 1e-9)


def room(seconds):
    t = np.arange(int(seconds * SR)) / SR
    return (.7 * _fast_lp(noise(seconds, "brown"), 400) + .12 * np.sin(2 * np.pi * 50 * t) + .05 * np.sin(2 * np.pi * 100 * t)).astype(np.float32)


def rain(seconds):
    x = noise(seconds, "pink")
    drops = np.zeros_like(x)
    for _ in range(int(seconds * 55)):
        i = _rng.integers(0, len(x) - 400); n = _rng.integers(60, 360)
        drops[i:i + n] += _rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 4)) * _rng.uniform(.1, .6)
    return (_fast_lp(x, 7000) * .6 + _fast_lp(drops, 5000)).astype(np.float32)


def street(seconds):
    x = _fast_lp(noise(seconds, "pink"), 1800) * (.6 + .4 * np.sin(2 * np.pi * .13 * np.arange(int(seconds * SR)) / SR))
    return x.astype(np.float32)


def fridge(seconds):
    t = np.arange(int(seconds * SR)) / SR
    return (np.sin(2 * np.pi * 60 * t) * .3 + np.sin(2 * np.pi * 120 * t) * .15 + _fast_lp(noise(seconds, "brown"), 300) * .5).astype(np.float32)


def pen(seconds=1.4):
    x = np.zeros(int(seconds * SR), np.float32)
    n = noise(seconds)
    for s in np.arange(.1, seconds - .2, .22):
        i = int(s * SR); L = int(_rng.uniform(.06, .14) * SR)
        x[i:i + L] += (_fast_lp(n[i:i + L], 3500) - _fast_lp(n[i:i + L], 300)) * np.hanning(L) * _rng.uniform(.5, 1)
    return x


def coin(seconds=1.2):
    t = np.arange(int(seconds * SR)) / SR
    return (sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2600, 1, 7), (3900, .5, 9), (5200, .3, 11))) * np.minimum(t * 800, 1)).astype(np.float32)


def kettle_tick(seconds=3.0):
    x = np.zeros(int(seconds * SR), np.float32)
    for s in np.arange(.2, seconds, 1.0):
        i = int(s * SR); L = int(.02 * SR)
        x[i:i + L] += np.hanning(L) * np.sin(2 * np.pi * 1800 * np.arange(L) / SR) * .6
    return x


BEDS = {"room": room, "rain": rain, "street": street, "fridge": fridge}
