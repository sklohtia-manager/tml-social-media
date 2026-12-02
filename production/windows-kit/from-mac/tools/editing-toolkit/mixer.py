"""Dialogue-first mix: voice, per-shot ambience with J/L offsets, ducking under the voice, one loudness target.
Everything is numpy + ffmpeg, so it runs on Mac and Windows."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import ambience as A

SR = A.SR


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())


def read_wav(path):
    with wave.open(str(path)) as w:
        d = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        return d.reshape(-1, w.getnchannels()).mean(1)


def envelope(n, spans, floor, pre=.18, post=.35, smooth=.25):
    """1 where the voice is quiet, `floor` while it speaks (smoothed)."""
    e = np.ones(n, np.float32)
    for a, b in spans:
        e[int(max(a - pre, 0) * SR):int((b + post) * SR)] = floor
    k = int(smooth * SR)
    cs = np.cumsum(np.concatenate([np.full(k // 2, e[0]), e, np.full(k - k // 2, e[-1])]), dtype=np.float64)
    return ((cs[k:] - cs[:-k]) / k).astype(np.float32)[:n]


def fade(x, a=.35, b=.35):
    n = len(x); fa, fb = min(int(a * SR), n // 2), min(int(b * SR), n // 2)
    y = x.copy(); y[:fa] *= (1 - np.cos(np.linspace(0, np.pi, fa))) / 2; y[n - fb:] *= (1 + np.cos(np.linspace(0, np.pi, fb))) / 2
    return y


def build(voice, spans, shots, total, out, target_lufs=-16.0, bed_db=-34, duck_db=-9, events=()):
    """voice: mono array; spans: [(start,end)] of speech; shots: [{t0,t1,bed,j,l}] (bed = ambience name, j/l = seconds of
    audio lead before / carry after the picture cut); events: [(time, sound_array, db)]."""
    n = int(total * SR)
    amb = np.zeros(n, np.float32)
    for s in shots:
        if not s.get("bed"):
            continue
        a, b = max(s["t0"] - s.get("j", 0), 0), min(s["t1"] + s.get("l", 0), total)
        seg = A.BEDS[s["bed"]](b - a + .1)[:int((b - a) * SR)]
        seg = fade(seg, .45, .6)
        i = int(a * SR); amb[i:i + len(seg)] += seg * 10 ** (s.get("db", 0) / 20)
    amb = amb / (np.abs(amb).max() + 1e-9) * 10 ** (bed_db / 20)
    env = envelope(n, spans, 10 ** (duck_db / 20))
    mix = np.zeros(n, np.float32)
    mix[:len(voice)] = voice[:n]
    mix += amb * env
    for t, snd, db in events:
        i = int(t * SR); seg = snd[: n - i]; mix[i:i + len(seg)] += seg * 10 ** (db / 20) * (.6 + .4 * env[i])
    raw = Path(out).with_suffix(".raw.wav"); write_wav(raw, mix)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}", "-ar", str(SR), "-c:a", "pcm_s16le", str(out)], check=True)
    raw.unlink()
    return out
