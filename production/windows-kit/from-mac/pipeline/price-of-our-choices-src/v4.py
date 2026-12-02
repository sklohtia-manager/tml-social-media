"""Narration-driven editing V4 (owner P0, 3 Dec 2026). Shared by render.py, manifest.py and pacing_check.py.

A shot may carry, in its options dict:
  'at':    'phrase'            the shot starts when the narrator says this phrase (word-level Faster Whisper timestamps)
  'marks': ['phrase', ...]     moments inside the shot (seconds from shot start) handed to the graphic as PARAM['marks'];
                               graphics read them with M(i, fallback) so bars, numbers and labels appear as they are spoken
Beats with neither keep the legacy weighted split exactly (no change to any existing video)."""
import json, re
from pathlib import Path

LEAD = 0.12          # cut this many seconds before the anchor word starts (an editor's pre-lap)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def load_words(P, kind):
    f = Path(P) / f"audio/{kind}/word_times.json"
    return json.loads(f.read_text()) if f.exists() else None


def beat_words(T, words, bi):
    """[(norm_word, start, end)] for one beat, gaps filled by interpolation within each cue"""
    out = []
    for ci, c in enumerate(T["cues"]):
        if c["beat"] != bi:
            continue
        ws = words[ci] if words and ci < len(words) else [[w, None, None] for w in c["text"].split()]
        n = len(ws)
        for k, (w, s, e) in enumerate(ws):
            if s is None:
                s = c["start"] + (c["end"] - c["start"]) * k / max(n, 1)
                e = c["start"] + (c["end"] - c["start"]) * (k + 1) / max(n, 1)
            out.append((norm(w), s, e))
    return out


def find(ws, phrase, after=0.0):
    """start time of the first occurrence of phrase in ws at or after time 'after'"""
    p = [norm(x) for x in phrase.split() if norm(x)]
    for i in range(len(ws) - len(p) + 1):
        if ws[i][1] >= after - 1e-6 and [w for w, _, _ in ws[i:i + len(p)]] == p:
            return ws[i][1]
    raise ValueError(f"V4 anchor not found in narration: {phrase!r}")


def uses_v4(beat):
    return any(("at" in ov or "marks" in ov) for _, ov in beat["shots"])


def anchored(beat, w, ws):
    """[(t0, t1)] for each shot of a V4 beat. Unanchored shots share the time to the next anchor equally."""
    n = len(beat["shots"])
    starts = [None] * n
    starts[0] = w["start"]
    last = w["start"]
    for i, (_, ov) in enumerate(beat["shots"]):
        if i and "at" in ov:
            starts[i] = max(find(ws, ov["at"], last) - LEAD, last + 0.5)
            last = starts[i] + LEAD
        elif i and "after_speech" in ov:          # 3 Dec 2026: a shot that follows the beat's last spoken word (e.g. a silent end card)
            ends = [x[2] for x in ws if x[2] is not None]
            starts[i] = max((ends[-1] if ends else w["end"]) + float(ov["after_speech"]), last + 0.5)
            last = starts[i]
    i = 0
    while i < n:                                   # fill unanchored shots between anchors
        j = i + 1
        while j < n and starts[j] is None:
            j += 1
        end = starts[j] if j < n else w["end"]
        for k in range(i + 1, j):
            starts[k] = starts[i] + (end - starts[i]) * (k - i) / (j - i)
        i = j
    return [(starts[i], starts[i + 1] if i + 1 < n else w["end"]) for i in range(n)]


def marks(ov, t0, ws):
    out, last = [], t0
    for ph in ov.get("marks", []):
        t = find(ws, ph, last)
        out.append(round(t - t0, 3))
        last = t
    return out
