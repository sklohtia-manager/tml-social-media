#!/usr/bin/env python3
"""Shared narration by profile (Claude Code, Codex, OpenCode).   narrate_profile.py PROFILE_ID script.txt out.wav
Script: one sentence per line; a blank line starts a new paragraph. Writes out.wav and out.json (the record to copy
into the production manifest). Needs the local models in .tools/. Tested on the Mac only."""
import hashlib, json, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILES = json.loads((HERE / "voice_profiles.json").read_text(encoding="utf-8"))
SR = 48000


def ff(args, data=None):
    return subprocess.run(["ffmpeg", "-nostdin" if data is None else "-hide_banner", "-v", "error", *args], input=data, capture_output=True, check=True).stdout


def to48(x, sr):
    return np.frombuffer(ff(["-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-ar", str(SR), "-f", "f32le", "-"], x.astype("<f4").tobytes()), "<f4").copy()


def piper_voice(p):
    sys.path.insert(0, str(ROOT / "scripts"))
    import narration
    from piper import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(narration.TOOLS / p["model"])
    cfg = SynthesisConfig(length_scale=p["settings"]["length_scale"], volume=p["settings"]["volume"])

    def say(text, speed=None):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            name = f.name
        with wave.open(name, "wb") as w:
            voice.synthesize_wav(text.replace("’", "'"), w, cfg)
        with wave.open(name, "rb") as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
            sr = w.getframerate()
        Path(name).unlink()
        return to48(x, sr)
    return say, ROOT / ".tools"


def kokoro_voice(p):
    sys.path.insert(0, str(HERE))
    from kokoro_tts import Kokoro, SR as KSR
    k = Kokoro(p["voice_id"], p["phonemiser"])

    def say(text, speed):
        x = k.say(text, speed)
        loud = np.where(np.abs(x) > .008)[0]
        return to48(x[max(loud[0] - int(.03 * KSR), 0): loud[-1] + int(.10 * KSR)], KSR)
    return say, ROOT / ".tools/kokoro"


def speed_for(s, text):
    if text.endswith("?"):
        return s.get("question_speed", s.get("speed"))
    if any(w in text.lower() for w in ("percent", "dollars", "thousand")):
        return s.get("figure_speed", s.get("speed"))
    if len(text.split()) <= 5:
        return s.get("short_line_speed", s.get("speed"))
    return s.get("speed")


def synthesize(profile_id, script, out, target=None):
    p = PROFILES["profiles"][profile_id]
    say, _ = (piper_voice if p["provider"].startswith("Piper") else kokoro_voice)(p)
    gap = p["pauses_s"]
    parts = [np.zeros(int(gap["lead"] * SR), np.float32)]
    paras = [[l.strip() for l in block.splitlines() if l.strip()] for block in script.strip().split("\n\n")]
    for pi, lines in enumerate(paras):
        for i, line in enumerate(lines):
            parts.append(say(line, speed_for(p["settings"], line)))
            if i < len(lines) - 1:
                parts.append(np.zeros(int((gap.get("after_question", gap["sentence"]) if line.endswith("?") else gap["sentence"]) * SR), np.float32))
        if pi < len(paras) - 1:
            parts.append(np.zeros(int(gap["paragraph"] * SR), np.float32))
    parts.append(np.zeros(int(.4 * SR), np.float32))
    x = np.concatenate(parts)
    chain = {"B-emma-current": "highpass=f=70,acompressor=threshold=0.125:ratio=2.5:attack=10:release=180", "C-emma-humanised": "highpass=f=70"}.get(profile_id, "anull")
    y = np.frombuffer(ff(["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", chain, "-f", "f32le", "-"], x.astype("<f4").tobytes()), "<f4").copy()
    gain = None
    if target is not None:      # one gain change only, so dynamics are untouched
        log = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=y.astype("<f4").tobytes(), capture_output=True).stderr.decode()
        measured = float(log[log.rindex("Summary:"):].split("I:")[1].split("LUFS")[0])
        gain = target - measured
        y = y * 10 ** (gain / 20)
        peak = np.abs(y).max()
        if peak > .89:
            y = np.frombuffer(ff(["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "alimiter=limit=0.89:level=false", "-f", "f32le", "-"], y.astype("<f4").tobytes()), "<f4").copy()
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    record = dict(profile=profile_id, provider=p["provider"], voice_id=p["voice_id"], model=p["model"], settings=p["settings"], pauses_s=gap, processing=p["processing"],
                  gain_db=None if gain is None else round(gain, 2), target_lufs=target, duration_s=round(len(y) / SR, 2), approved=PROFILES["approved_profile"] == profile_id)
    Path(out).with_suffix(".json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


if __name__ == "__main__":
    synthesize(sys.argv[1], Path(sys.argv[2]).read_text(encoding="utf-8"), Path(sys.argv[3]), target=-16.0)
