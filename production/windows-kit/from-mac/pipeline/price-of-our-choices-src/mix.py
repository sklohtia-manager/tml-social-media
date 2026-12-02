"""Original synthesised score and effects (no third-party audio), ducked under narration.  mix.py long|short"""
import importlib, json, sys
from pathlib import Path
import numpy as np
import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
sys.path.insert(0, str(Path(__file__).parent))
from audio import SR, wav_read, wav_write, loudnorm
from render import build_shots

rng = np.random.default_rng(5)
hz = lambda semis: 220.0 * 2 ** (semis / 12)

def env(n, a, r):
    e = np.ones(n, np.float32); na, nr = min(int(a * SR), n), min(int(r * SR), n)
    e[:na] *= np.linspace(0, 1, na) ** 2; e[n - nr:] *= np.linspace(1, 0, nr) ** 2
    return e

def pad(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    y = sum(np.sin(2 * np.pi * freq * d * t + p) for d, p in ((1, 0), (1.0035, 1.7), (.9965, 4.1))) / 3
    y += .22 * np.sin(2 * np.pi * freq * 2 * t) + .06 * np.sin(2 * np.pi * freq * 3 * t)
    return (y * (1 + .08 * np.sin(2 * np.pi * .19 * t)) * env(len(t), dur * .3, dur * .4)).astype(np.float32)

def pluck(freq, dur=2.2, decay=.55):
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * freq * k * t) * np.exp(-t / (decay / k ** .8)) for k, a in ((1, 1), (2, .35), (3, .14), (4.2, .05)))
    return (y * env(len(t), .006, .3)).astype(np.float32)

def thump(f=62, dur=.7):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * (f * t + 22 * np.exp(-t * 30) / 30)) * np.exp(-t / .17) * env(len(t), .003, .1)).astype(np.float32)

def whoosh(dur=.8):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    k = np.hanning(64); x = np.convolve(x, k / k.sum(), "same")
    x -= np.convolve(x, np.ones(400) / 400, "same")
    return (x * np.sin(np.pi * np.linspace(0, 1, n)) ** 3 * 3).astype(np.float32)

def click():
    n = int(.018 * SR); x = rng.standard_normal(n) * np.exp(-np.arange(n) / (.0022 * SR))
    return x.astype(np.float32)

def modem(dur):
    t = np.arange(int(dur * SR)) / SR; y = np.zeros(len(t))
    steps = [(0, .5, 350, 440), (.55, .8, 941, 1336), (.85, 1.1, 770, 1209), (1.15, 1.4, 852, 1477)]
    for a, b, f1, f2 in steps:
        m = (t >= a) & (t < b); y[m] = .5 * (np.sin(2 * np.pi * f1 * t[m]) + np.sin(2 * np.pi * f2 * t[m]))
    m = (t >= 1.5) & (t < 2.4); y[m] = np.sin(2 * np.pi * 2100 * t[m])
    m = t >= 2.4
    y[m] = .5 * np.sin(2 * np.pi * (1500 * t[m] + 90 * np.sin(2 * np.pi * 7 * t[m]))) + .35 * rng.standard_normal(m.sum()) * (.6 + .4 * np.sin(2 * np.pi * 3 * t[m]))
    return (y * env(len(t), .05, 1.0)).astype(np.float32)

def add(buf, x, at, gain):
    i = int(max(at, 0) * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * gain

# semitones from A3. Each mood: chords, seconds per chord, pulse?
MINOR = [(-12, 0, 3, 7), (-16, -4, 0, 3), (-9, -2, 3, 7), (-14, -2, 2, 5)]
WARM = [(-9, 3, 7, 10), (-16, -4, 0, 3), (-14, -2, 2, 5), (-12, 0, 3, 7)]
BRIGHT = [(-9, -2, 3, 7), (-14, -2, 2, 5), (-9, 3, 7, 10), (-16, 0, 3, 8)]
MOOD = {"long": [(MINOR, 5, False), (MINOR, 6, False), (WARM, 5.5, False), (BRIGHT, 4, True), (WARM, 5, True), (BRIGHT, 4.4, True),
                 (WARM, 4, True), (MINOR, 5, True), (BRIGHT, 4.4, True), (WARM, 4.4, True), (BRIGHT, 5.5, False), (WARM, 6, False)],
        "short": [(WARM, 3.2, True)], "short1": [(MINOR, 3.2, True)], "short2": [(MINOR, 3.4, True)], "short3": [(WARM, 3.2, True)], "short4": [(BRIGHT, 3.2, True)]}

MOOD_PC = {'long': [(MINOR, 6, False), (MINOR, 6.5, False), (WARM, 6, False), (MINOR, 5.5, False), (WARM, 5.5, False), (WARM, 6, False), (BRIGHT, 5.5, False), (WARM, 6.5, False)],
           'short': [(MINOR, 3.6, False)]}


def build(kind):
    mod = importlib.import_module(f"script_{kind}")
    T = json.loads((P / f"audio/{kind}/timings.json").read_text())
    shots = build_shots(mod, T)
    total = T["total"]; n = int(total * SR) + SR
    music, sfx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    spans = {}
    for s in shots:
        a, b = spans.get(s["chapter"], (s["t0"], s["t1"])); spans[s["chapter"]] = (min(a, s["t0"]), max(b, s["t1"]))
    for ci, (a, b) in spans.items():
        mood = MOOD_PC['short' if TALL(kind) else 'long']
        chords, step, pulse = mood[ci % len(mood)]
        t, i = a, 0
        while t < b - .5:
            c = chords[i % len(chords)]
            for s in c:
                add(music, pad(hz(s), min(step * 1.45, b - t + 1.0)), t, .045 if s > -10 else .06)
            for k, s in enumerate((c[1], c[3], c[2])):
                add(music, pluck(hz(s + 12)), t + step * (.16 + .27 * k), .05)
            if pulse:
                beat = step / 8
                for k in range(8):
                    if t + k * beat < b:
                        add(music, pluck(hz(c[0] + 12), .5, .09), t + k * beat, .035 if k % 2 else .055)
            t += step; i += 1
    for ci, (a, b) in spans.items():
        if ci:
            add(sfx, whoosh(.9), a - .5, .09); add(sfx, thump(55, 1.0), a, .16)
    for s in shots:
        a, d, key = s["t0"], s["t1"] - s["t0"], s["key"]
        if s["kind"] == "c":
            continue
        add(sfx, whoosh(.45), a - .12, .03)
        if key in ("end_card",):
            add(sfx, pluck(hz(12), 3, 1.1), a + .15, .11); add(sfx, pluck(hz(19), 3, 1.1), a + .35, .07)
        if key in ("market", "proto_v1", "proto_v2"):
            t = a + .8
            while t < a + min(d * .6, 4):
                add(sfx, click(), t, .02 * rng.uniform(.5, 1)); t += rng.uniform(.09, .2)
        if key in ("abs_count", "abs_flow", "assumption", "day_ninety"):
            add(sfx, thump(70, .6), a + .25, .14)
        if key in ("help_build", "three_needs", "price_chat", "price_agents", "rm_one", "rm_two", "rm_three", "human_four"):
            for k in range(3):
                add(sfx, pluck(hz(24 + k * 3), .5, .08), a + .4 + k * min(d * .18, .9), .035)
    voice = wav_read(P / f"audio/{kind}/narration_master.wav").mean(1)
    voice = np.pad(voice, (0, max(n - len(voice), 0)))[:n]
    duck = np.ones(n, np.float32)
    for c in T["cues"]:
        duck[int(max(c["start"] - .15, 0) * SR):int((c["end"] + .25) * SR)] = .42
    k = int(.3 * SR); cs = np.cumsum(np.concatenate([np.full(k // 2, duck[0]), duck, np.full(k - k // 2, duck[-1])]), dtype=np.float64)
    duck = ((cs[k:] - cs[:-k]) / k).astype(np.float32)[:n]
    music *= duck
    fade_in, fade_out = int(.4 * SR), int(3.0 * SR)
    music[:fade_in] *= np.linspace(0, 1, fade_in)
    end = int(total * SR)
    music[end - fade_out:end] *= np.linspace(1, 0, fade_out); music[end:] = 0
    music, sfx, voice = music[:end], sfx[:end], voice[:end]
    # slight stereo width on the score only; voice and effects stay centred
    shift = int(.011 * SR)
    L = voice + sfx + music * .9
    R = voice + sfx + np.concatenate([np.zeros(shift, np.float32), music[:-shift]]) * .9
    out = P / f"audio/{kind}"
    wav_write(out / "music_bed.wav", music); wav_write(out / "sound_effects.wav", sfx)
    wav_write(out / "mix_raw.wav", np.stack([L, R], 1) * .9)
    loudnorm(out / "mix_raw.wav", out / "mix_master.wav", -14, -1.5)
    on = duck[:end] < .5
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    print(f"voice vs score while speaking: {db(voice[on]):.1f} dB vs {db(music[on] * .9):.1f} dB")

if __name__ == "__main__":
    from audio import PROF
    if PROF:                      # Voice C productions: ambience mix, no score (V3 section 21.9)
        import mix_ambience
        mix_ambience.build(sys.argv[1])
    else:
        build(sys.argv[1])
