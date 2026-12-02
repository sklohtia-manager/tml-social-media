"""Transcribe a narration file with Faster Whisper and list word-level differences from the script."""
import difflib, json, re, sys
from pathlib import Path
from faster_whisper import WhisperModel
import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
kind = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else str(P / f"audio/{kind}/narration_master.wav")
T = json.loads((P / f"audio/{kind}/timings.json").read_text())
m = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=str(ROOT / ".tools/whisper-models"))
seg, _ = m.transcribe(src, beam_size=5, condition_on_previous_text=False)
heard = " ".join(s.text.strip() for s in seg)
(P / f"audio/{kind}/asr_transcript.txt").write_text(heard)
words = lambda t: re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*", t.lower().replace("’", "'").replace("'", ""))
a, b = words(" ".join(c["text"] for c in T["cues"])), words(heard)
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
n = 0
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != "equal":
        n += 1; print(f"{' '.join(a[max(i1-3,0):i1])} [{' '.join(a[i1:i2])} -> {' '.join(b[j1:j2])}] {' '.join(a[i2:i2+2])}")
print(f"word match ratio {sm.ratio():.4f}, {n} differences")
