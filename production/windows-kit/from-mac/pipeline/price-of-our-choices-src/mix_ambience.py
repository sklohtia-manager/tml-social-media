"""Voice C mix (V3 section 21.9): narration + scene-matched ambience (tools/editing-toolkit), ducked about 9 dB under speech,
J/L offsets at chapter changes, one loudness target of -16 LUFS. No score. Writes audio/<kind>/mix_master.wav (stereo)."""
import os
# final video master target. Mac default -16 (V3 section 21.9); the Windows kit sets TML_FINAL_LUFS=-14 (owner instruction, 3 Dec 2026). Narration stem stays -16 either way.
FINAL_LUFS = float(os.environ.get("TML_FINAL_LUFS", "-16"))

import importlib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / "tools/editing-toolkit")]
import mixer
from render import build_shots

BED_WORDS = (("street", r"street|city|traffic|commut|crowd|shop|mall|checkout|counter|cafe|café|market|airport|tram|train|platform|car park"),
             ("rain", r"\brain"), ("fridge", r"kitchen|fridge|bench|kettle|breakfast|dinner"))


def bed_for(wanted):
    for bed, pat in BED_WORDS:
        if re.search(pat, wanted or "", re.I):
            return bed
    return "room"


def build(kind):
    mod = importlib.import_module(f"script_{kind}")
    T = json.loads((P / f"audio/{kind}/timings.json").read_text())
    slots = json.loads((P / "pixabay_slots.json").read_text())["slots"]
    slots = {s.get("id", s.get("slot")): s for s in slots} if isinstance(slots, list) else slots
    shots = build_shots(mod, T)
    mix_shots, last_ch = [], None
    for s in shots:
        if s["kind"] != "c":
            continue           # graphics and cards sit on the room tone of their neighbours, no bed of their own
        change = s.get("chapter") != last_ch; last_ch = s.get("chapter")
        mix_shots.append(dict(t0=s["t0"], t1=s["t1"], bed=bed_for(slots.get(s["key"], {}).get("wanted")), j=.3 if change else 0, l=.6 if change else 0))
    voice = mixer.read_wav(P / f"audio/{kind}/narration_master.wav")
    spans = [(c["start"], c["end"]) for c in T["cues"]]
    out = P / f"audio/{kind}"
    mono = out / "mix_mono.wav"
    mixer.build(voice, spans, mix_shots, T["total"], mono, target_lufs=FINAL_LUFS, bed_db=-34, duck_db=-9)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mono), "-ac", "2", "-c:a", "pcm_s16le", str(out / "mix_master.wav")], check=True)
    beds = {}
    for m in mix_shots:
        beds[m["bed"]] = beds.get(m["bed"], 0) + 1
    print(f"ambience mix {FINAL_LUFS:g} LUFS; beds {beds}; no score")


if __name__ == "__main__":
    build(sys.argv[1])
