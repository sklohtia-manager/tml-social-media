"""Faster Whisper word timestamps of the narration, aligned to the script words. Run with .tools/asr-venv/bin/python."""
import difflib, json, re, sys
from pathlib import Path
from faster_whisper import WhisperModel
import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
kind = sys.argv[1]
T = json.loads((P / f"audio/{kind}/timings.json").read_text())
m = WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True, download_root=str(ROOT / ".tools/whisper-models"))
segs, _ = m.transcribe(str(P / f"audio/{kind}/narration_master.wav"), language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
heard = [(w.word, w.start, w.end) for s in segs for w in s.words or []]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
script = [(ci, w) for ci, c in enumerate(T["cues"]) for w in c["text"].split()]
sm = difflib.SequenceMatcher(a=[norm(w) for _, w in script], b=[norm(w) for w, _, _ in heard], autojunk=False)
times = [None] * len(script)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        times[a + k] = heard[b + k][1:]
matched = sum(x is not None for x in times)
out = [[] for _ in T["cues"]]
for (ci, w), t in zip(script, times):
    c = T["cues"][ci]
    ok = t and c["start"] - .4 <= t[0] <= c["end"] + .4
    out[ci].append([w, round(t[0], 3) if ok else None, round(t[1], 3) if ok else None])
(P / f"audio/{kind}/word_times.json").write_text(json.dumps(out))
print(f"{kind}: {matched}/{len(script)} script words matched to Whisper word timestamps ({matched / len(script):.1%})")
