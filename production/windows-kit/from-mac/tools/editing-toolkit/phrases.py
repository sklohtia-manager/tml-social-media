"""Phrase-based subtitles: break where a person would pause, show 2-7 words at a time, time them to the spoken words.
words: [(word, start, end)] in seconds.  Returns cues [{start, end, lines}]."""
import re

BREAK_AFTER = (",", ";", ":", ".", "?", "!", "—")
SOFT = {"and", "but", "so", "that", "because", "which", "while", "when", "or"}


def phrase_cues(words, max_words=7, max_chars=38, gap=.28, min_dur=.7, tall=False):
    limit = 26 if tall else max_chars
    fixed = []                              # recogniser tokens like ",600" or "%" belong to the previous word ("$7" + ",600" -> "$7,600")
    for w, s, e in words:
        if fixed and re.match(r"^[,.%]\d|^%$|^\.\d", w) and re.search(r"\d$|\d%?$", fixed[-1][0]):
            fixed[-1] = (fixed[-1][0] + w, fixed[-1][1], e)
        else:
            fixed.append((w, s, e))
    words = fixed
    cues, cur = [], []
    def flush():
        nonlocal cur
        if cur:
            cues.append(dict(start=cur[0][1], end=cur[-1][2], words=[w[0] for w in cur])); cur = []
    for i, (w, s, e) in enumerate(words):
        if cur and (s - cur[-1][2] > gap):
            flush()
        cur.append((w, s, e))
        text = " ".join(x[0] for x in cur)
        nxt = words[i + 1][0] if i + 1 < len(words) else ""
        hard = w.endswith(BREAK_AFTER)
        soft = len(cur) >= 4 and nxt.lower().strip(",.") in SOFT
        if hard or soft or len(cur) >= max_words or len(text) >= limit:
            flush()
    flush()
    merged = []
    for c in cues:                         # avoid one-word flashes: join with the neighbour when that stays readable
        if merged and (len(c["words"]) == 1 or c["end"] - c["start"] < min_dur) and len(merged[-1]["words"]) + len(c["words"]) <= max_words + 1 and c["start"] - merged[-1]["end"] < .5:
            merged[-1]["words"] += c["words"]; merged[-1]["end"] = c["end"]
        else:
            merged.append(c)
    out = []
    for c in merged:
        text = " ".join(c["words"]); lines = [text]
        if len(text) > limit * .78:
            h = len(c["words"]) // 2
            lines = [" ".join(c["words"][:h]), " ".join(c["words"][h:])]
        out.append(dict(start=c["start"], end=max(c["end"], c["start"] + min_dur) + .12, lines=lines))
    for a, b in zip(out, out[1:]):
        a["end"] = min(a["end"], b["start"] - .02)
    return out
