# Media QC: defect gate (all agents, from 2 December 2026)

`defects.py` checks a video silently (no playback) and exits 1 on any defect:
unintended black frames (>= 0.3 s; short fades at the very start or end allowed), un-keyed green screen (>= 6% of a frame saturated chroma green),
frozen picture (>= 6 s), mid-video silence (>= 2.5 s), truncated ending, subtitle overlaps. Tight endings (0.5–1.5 s after the last line) are warnings.

    .tools/venv/bin/python tools/media-qc/defects.py FINAL.mp4 --srt SUBS.srt [--json OUT.json]
    .tools/venv/bin/python tools/media-qc/defects.py CLIP.mp4 --clip        # raw stock clip, before rendering

Calibrated on PC-05 (2 Dec 2026): it fails the dark-start clip 114728 and the green-screen clip 173479 and passes their replacements.
It cannot judge relevance (a Bitcoin clip under a credit-card line is technically clean): that is the by-eye frame-sheet check in
`tools/media-skills/common/PUBLISHING_GATES.md`.
