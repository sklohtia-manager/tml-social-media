#!/usr/bin/env python3
"""Replace individual narration sentences inside their existing time slots, then remix with the saved score and effects.
Picture timing is unchanged. Run with .tools/venv/bin/python.
usage: patch.py SRC_AUDIO_DIR OUT_AUDIO_DIR PATCHES.json
PATCHES.json: [{"cue": 147, "spoken": "text sent to the voice", "text": "optional new caption text"}]"""
import json, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from kokoro_tts import Kokoro, SR as KSR
SR = 48000


def read(p):
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32).reshape(-1, w.getnchannels()) / 32768


def write(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def ff(x, sr, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", af, "-ar", str(SR),
                        "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").copy()


def speech_rms(x):
    loud = x[np.abs(x) > .02]
    return float(np.sqrt(np.mean(loud ** 2)))


def main(src, out, patches):
    src, out = Path(src), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    T = json.loads((src / "timings.json").read_text())
    voice = read(src / "narration_master.wav")[:, 0].copy()
    k = Kokoro(T["voice"])
    for p in json.loads(Path(patches).read_text()):
        i = p["cue"]
        c = T["cues"][i]
        room = (T["cues"][i + 1]["start"] if i + 1 < len(T["cues"]) else T["total"]) - c["start"] - .12
        speed = T["speed"]
        while True:
            x = k.say(p["spoken"], speed)
            loud = np.where(np.abs(x) > .008)[0]
            x = x[max(loud[0] - int(.03 * KSR), 0): loud[-1] + int(.10 * KSR)]
            x = ff(x, KSR, "highpass=f=70,acompressor=threshold=0.125:ratio=2.5:attack=10:release=180")
            if len(x) / SR <= room or speed > T["speed"] + .15:
                break
            speed = round(speed + .03, 3)
        if len(x) / SR > room:
            sys.exit(f"cue {i}: replacement is {len(x) / SR:.2f}s but only {room:.2f}s is free")
        a = int(c["start"] * SR)
        b = int(max(c["end"], c["start"] + len(x) / SR) * SR)
        x *= speech_rms(voice[a:int(c["end"] * SR)]) / speech_rms(x)
        n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        voice[a:b] = 0
        voice[a:a + len(x)] = x
        print(f"cue {i}: slot {c['end'] - c['start']:.2f}s -> speech {len(x) / SR:.2f}s at speed {speed}")
        c["end"] = round(c["start"] + len(x) / SR, 3)
        c["text"] = p.get("text", c["text"])
    write(out / "narration_master.wav", voice)
    (out / "timings.json").write_text(json.dumps(T, indent=1))
    for f in ("music_bed.wav", "sound_effects.wav"):
        if src.resolve() != out.resolve():
            shutil.copy(src / f, out / f)
    music, sfx = read(out / "music_bed.wav")[:, 0], read(out / "sound_effects.wav")[:, 0]
    v = voice[:len(music)]
    shift = int(.011 * SR)
    L = v + sfx + music * .9
    R = v + sfx + np.concatenate([np.zeros(shift, np.float32), music[:-shift]]) * .9
    write(out / "mix_raw.wav", np.stack([L, R], 1) * .9)
    base = "loudnorm=I=-14:TP=-1.5:LRA=11"
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out / "mix_raw.wav"), "-af", base + ":print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "mix_raw.wav"), "-af",
                    f"{base}:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                    f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}", "-ar", str(SR), "-c:a", "pcm_s16le",
                    str(out / "mix_master.wav")], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
