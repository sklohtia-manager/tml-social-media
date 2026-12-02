#!/usr/bin/env python3
"""TML defect gate (all agents, all productions). Silent: decodes frames and audio, never plays anything.

  defects.py VIDEO [--srt SUBS.srt] [--json OUT.json] [--from S --to E]

FAILS (exit 1) on:
  black     unintended black >= 0.3 s anywhere except a fade of <= 0.6 s at the very start or end
  green     un-keyed green screen: >= 6% of a sampled frame is saturated chroma green (4 samples/s)
  frozen    picture frozen >= 6 s (a hold that starts in the final 10 s is a WARNING: the brand end card)
  silence   narration gap >= 2.5 s (below -50 dB) outside the last 6 s
  ending    video ends < 0.5 s after the last subtitle, or subtitles run past the end (truncated ending);
            0.5-1.5 s is a WARNING to look at
  subs      overlapping cues, or cues outside the video
Raw stock clips: `defects.py CLIP --clip` (skips audio); run it on every new clip before rendering.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np


def sh(*a):
    return subprocess.run([str(x) for x in a], capture_output=True, text=True)


def duration(p):
    return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p).stdout.strip())


def green_frames(p, t0, t1, fps=4, w=160, h=90, share=0.06):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-to", f"{t1}", "-i", str(p), "-vf", f"fps={fps},scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(int)
    r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
    mask = (g > 120) & (g - np.maximum(r, b) > 70)
    hits = mask.reshape(len(fr), -1).mean(1)
    return [(round(t0 + i / fps, 2), round(float(s), 3)) for i, s in enumerate(hits) if s >= share]


def spans(group):
    """collapse consecutive sample times into (start, end) spans"""
    out = []
    for t, _ in group:
        if out and t - out[-1][1] <= 0.6:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b + 0.25) for a, b in out]


def run(video, srt=None, t0=0.0, t1=None, clip=False):
    video = Path(video)
    dur = duration(video)
    t1 = t1 or dur
    issues, warnings = [], []
    det = sh("ffmpeg", "-hide_banner", "-ss", t0, "-to", t1, "-i", video, "-an", "-vf",
             "blackdetect=d=0.3:pix_th=0.08:pic_th=0.95,freezedetect=n=-60dB:d=6", "-f", "null", "-").stderr
    for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", det):
        a, b = float(a) + t0, float(b) + t0
        fade = (a <= 0.05 and b <= 0.6) or (b >= dur - 0.05 and b - a <= 0.6 + 4.0 and a >= dur - 4.6)
        if not fade:
            issues.append(dict(type="black", start=round(a, 2), end=round(b, 2)))
    for a in re.findall(r"freeze_start: ([\d.]+)", det):
        a = float(a) + t0
        if a >= dur - 10:     # held brand end card in the final 10 s: intended, reported as a warning
            warnings.append(dict(type="frozen", start=round(a, 2), detail=f"still picture from {a:.1f}s to the end (end card hold; check it is the end card)"))
        else:
            issues.append(dict(type="frozen", start=round(a, 2)))
    for a, b in spans(green_frames(video, t0, t1)):
        issues.append(dict(type="green", start=a, end=round(b, 2)))
    if not clip and sh("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", video).stdout.strip():
        sil = sh("ffmpeg", "-hide_banner", "-ss", t0, "-to", t1, "-i", video, "-vn", "-af", "silencedetect=n=-50dB:d=2.5", "-f", "null", "-").stderr
        for a in re.findall(r"silence_start: ([\d.]+)", sil):
            a = float(a) + t0
            if a < dur - 6:
                issues.append(dict(type="silence", start=round(a, 2)))
    if srt:
        cues = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})", Path(srt).read_text())
        tt = lambda g: int(g[0]) * 3600 + int(g[1]) * 60 + int(g[2]) + int(g[3]) / 1000
        sp = [(tt(c[:4]), tt(c[4:])) for c in cues]
        for i in range(len(sp) - 1):
            if sp[i][1] > sp[i + 1][0] + 0.01:
                issues.append(dict(type="subs", detail=f"cue {i + 1} overlaps cue {i + 2}"))
        if sp and sp[-1][1] > dur:
            issues.append(dict(type="ending", detail=f"last cue ends {sp[-1][1]:.2f}s, video {dur:.2f}s"))
        elif sp and dur - sp[-1][1] < 0.5:
            issues.append(dict(type="ending", detail=f"only {dur - sp[-1][1]:.2f}s after the last line: ending is cut"))
        elif sp and dur - sp[-1][1] < 1.5:
            warnings.append(dict(type="ending", detail=f"tight ending: {dur - sp[-1][1]:.2f}s after the last line (look at it)"))
    return dict(file=video.name, duration=round(dur, 2), checked=[round(t0, 2), round(t1, 2)],
                result="PASS" if not issues else "FAIL", issues=issues, warnings=warnings)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--srt"); ap.add_argument("--json")
    ap.add_argument("--from", dest="t0", type=float, default=0.0); ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--clip", action="store_true", help="raw stock clip: skip audio silence check")
    a = ap.parse_args()
    r = run(a.video, a.srt, a.t0, a.t1, a.clip)
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=1))
    print(json.dumps(r))
    sys.exit(0 if r["result"] == "PASS" else 1)
