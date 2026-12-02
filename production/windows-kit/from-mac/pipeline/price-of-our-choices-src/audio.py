"""Narration, captions and mix for either cut.  run: python audio.py long|short"""
import json, re, subprocess, sys, wave, importlib
from pathlib import Path
import numpy as np
import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / "tools/narration")]
from kokoro_tts import Kokoro, SR as KSR
from narrate_profile import PROFILES, speed_for
VOICE, SPEED, SR = "bf_emma", {"long": 0.90, "short": 0.95, "short1": 0.95, "short2": 0.95, "short3": 0.95, "short4": 0.95}, 48000
# 2 Dec 2026: approved profile C-emma-humanised is the default (tools/narration/voice_profiles.json). PC_VOICE=legacy keeps the old settings.
PROFILE_ID = os.environ.get("PC_VOICE", PROFILES["approved_profile"])
PROF = PROFILES["profiles"].get(PROFILE_ID)
FIGURES = ("per cent", "percent", "dollars", "thousand", "million", "billion", "hundred")


def line_speed(st, line):
    """shared speed_for, plus Australian 'per cent' and large-number words counted as figures"""
    if not line.endswith("?") and any(w in line.lower() for w in FIGURES):
        return st.get("figure_speed", st["speed"])
    return speed_for(st, line)
MARK = re.compile(r"\{([^|{}]*)\|([^{}]*)\}")
shown = lambda t: MARK.sub(r"\1", t)
spoken = lambda t: MARK.sub(r"\2", t)

def sentences(text):
    # split on sentence ends that are outside {a|b} markup
    return [s for s in re.split(r"(?<=[.?!])\s+(?=[A-Z{“\"])", text) if s]

def run(*a): return subprocess.run([str(x) for x in a], check=True, capture_output=True)

def wav_write(path, x, sr=SR):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else x.shape[1]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype("<i2").tobytes())

def wav_read(path):
    with wave.open(str(path)) as w:
        d = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        return d.reshape(-1, w.getnchannels())

def resample(x, sr, to=SR):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-ar", str(to), "-f", "f32le", "-"],
                       input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, "<f4").copy()

def loudnorm(src, dst, i=-14, tp=-1.5, pre=""):
    base = f"{pre}loudnorm=I={i}:TP={tp}:LRA=11"
    log = run("ffmpeg", "-hide_banner", "-i", src, "-af", base + ":print_format=json", "-f", "null", "-").stderr.decode()
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    run("ffmpeg", "-y", "-i", src, "-af", f"{base}:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
        f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}", "-ar", SR, "-c:a", "pcm_s16le", dst)

def narrate(kind, mod, out):
    if PROF:
        return narrate_profile_c(kind, mod, out)
    k = Kokoro(VOICE)
    parts, cues, beats, t = [], [], [], 0.0
    def silence(s):
        nonlocal t
        n = int(s * SR); parts.append(np.zeros(n, np.float32)); t += n / SR
    silence(0.35 if not TALL(kind) else 0.12)
    bi = 0
    for ci, ch in enumerate(mod.CHAPTERS):
        if ci: silence(0.9 if not TALL(kind) else 0)
        for b in ch["beats"]:
            sents = sentences(b["text"]); b0 = t
            for si, s in enumerate(sents):
                x = k.say(spoken(s), SPEED['short' if TALL(kind) else 'long'])
                loud = np.where(np.abs(x) > .008)[0]
                x = x[max(loud[0] - int(.03 * KSR), 0): loud[-1] + int(.10 * KSR)]
                x = resample(x, KSR)
                n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
                cues.append(dict(beat=bi, chapter=ci, text=shown(s), start=round(t, 3), end=round(t + len(x) / SR, 3)))
                parts.append(x); t += len(x) / SR
                if si < len(sents) - 1: silence(0.26 if not TALL(kind) else 0.14)
            silence(b["pause"])
            beats.append(dict(index=bi, chapter=ci, start=b0, end=t))
            bi += 1
        print("chapter", ci, ch["title"], f"{t:.1f}s", flush=True)
    wav_write(out / "narration_raw.wav", np.concatenate(parts))
    loudnorm(out / "narration_raw.wav", out / "narration_master.wav", -15,
             pre="highpass=f=70,acompressor=threshold=0.125:ratio=2.5:attack=10:release=180,")
    # beat windows tile the whole timeline; picture leads the voice by 80 ms
    for i, b in enumerate(beats):
        b["start"] = 0 if i == 0 else max(b["start"] - .08, 0)
    for i, b in enumerate(beats):
        b["end"] = beats[i + 1]["start"] if i + 1 < len(beats) else t
    return dict(total=t, cues=cues, beats=beats, voice=VOICE, speed=SPEED['short' if TALL(kind) else 'long'])

def narrate_profile_c(kind, mod, out):
    """Profile C: per-line speeds (question, figure, short line), humane pauses, highpass only, one gain change to -16 LUFS."""
    k = Kokoro(PROF["voice_id"], PROF["phonemiser"])
    st, gap = PROF["settings"], PROF["pauses_s"]
    parts, cues, beats, t = [], [], [], 0.0
    def silence(s):
        nonlocal t
        n = int(s * SR); parts.append(np.zeros(n, np.float32)); t += n / SR
    silence(gap["lead"])
    bi = 0
    for ci, ch in enumerate(mod.CHAPTERS):
        if ci: silence(gap["paragraph"] * .55)          # chapter change: paragraph pause plus about half again
        for b in ch["beats"]:
            sents = sentences(b["text"]); b0 = t
            for si, s in enumerate(sents):
                line = spoken(s)
                x = k.say(line, line_speed(st, line.strip()))
                loud = np.where(np.abs(x) > .008)[0]
                x = x[max(loud[0] - int(.03 * KSR), 0): loud[-1] + int(.10 * KSR)]
                x = resample(x, KSR)
                n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
                cues.append(dict(beat=bi, chapter=ci, text=shown(s), start=round(t, 3), end=round(t + len(x) / SR, 3)))
                parts.append(x); t += len(x) / SR
                if si < len(sents) - 1:
                    silence(gap["after_question"] if line.rstrip().endswith("?") else gap["sentence"])
            silence(max(b["pause"], gap["paragraph"]))
            beats.append(dict(index=bi, chapter=ci, start=b0, end=t))
            bi += 1
        print("chapter", ci, ch["title"], f"{t:.1f}s", flush=True)
    silence(getattr(mod, "END_HOLD", 1.5))   # calm ending (default 1.5 s); a script may set END_HOLD (OS-01 V3: logo about 2 s, owner)
    wav_write(out / "narration_raw.wav", np.concatenate(parts))
    # highpass only, then one gain change to -16 LUFS (no compressor, no loudnorm dynamics)
    run("ffmpeg", "-y", "-i", out / "narration_raw.wav", "-af", "highpass=f=70", "-c:a", "pcm_s16le", out / "narration_hp.wav")
    log = run("ffmpeg", "-hide_banner", "-i", out / "narration_hp.wav", "-af", "ebur128", "-f", "null", "-").stderr.decode()
    gain = -16.0 - float(log[log.rindex("Summary:"):].split("I:")[1].split("LUFS")[0])
    run("ffmpeg", "-y", "-i", out / "narration_hp.wav", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:level=false", "-c:a", "pcm_s16le", out / "narration_master.wav")
    for i, b in enumerate(beats):
        b["start"] = 0 if i == 0 else max(b["start"] - .08, 0)
    for i, b in enumerate(beats):
        b["end"] = beats[i + 1]["start"] if i + 1 < len(beats) else t
    record = dict(profile=PROFILE_ID, provider=PROF["provider"], voice_id=PROF["voice_id"], model=PROF["model"], settings=st, pauses_s=gap,
                  processing=PROF["processing"], gain_db=round(gain, 2), target_lufs=-16.0, approved=PROFILES["approved_profile"] == PROFILE_ID)
    return dict(total=t, cues=cues, beats=beats, voice=PROF["voice_id"], speed=st["speed"], narration=record)


if __name__ == "__main__":
    kind = sys.argv[1]
    mod = importlib.import_module(f"script_{kind}")
    out = P / "audio" / kind; out.mkdir(parents=True, exist_ok=True)
    T = narrate(kind, mod, out)
    (out / "timings.json").write_text(json.dumps(T, indent=1))
    print(f"total {T['total']:.1f}s  ({T['total']/60:.2f} min), {len(T['cues'])} cues")
