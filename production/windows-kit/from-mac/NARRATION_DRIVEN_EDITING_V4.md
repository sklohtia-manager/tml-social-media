# Narration-driven editing V4 (owner P0, 3 December 2026): how to use it

Rule: `rulebook/VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 22. Reference: `examples/v4-sample/` (PC-06, same narration, original vs V4).

## In a script (`price-of-our-choices/src/script_<kind>.py`)
```python
B("Two hundred and forty dollars. Except it didn't feel like two hundred and forty dollars.",
  [('c:pc06_f01', {'label': 'Illustrative story'}),                         # starts with the beat
   ('g:v4s_tag', {'at': 'Two hundred and forty dollars',                    # cut ON these spoken words
                  'marks': ["didn't feel like"]})])                         # reveal moments inside the shot
```
- `'at'`: the shot starts 0.12 s before the phrase is spoken (word timestamps from Faster Whisper). Unanchored shots share the time to the next anchor.
- `'marks'`: phrases inside the shot; the graphic receives their times (seconds from shot start).
- `'hold': 'reason'`: a deliberate long hold (helpline card); reported, not failed.
- Beats without `at`/`marks` behave exactly as before (every older video re-times identically; verified on 26 episodes).

## In a graphic (`gfx_<kind>.py`)
```python
k = SAY(t, 0, 2.7)          # 0 -> 1 as mark 0 is spoken (fallback 2.7 s if no mark)
ghost = .22 + .78 * k        # unrevealed items stay as faint placeholders: no near-empty frames
c.box(..., a=ghost)
```
`M(i, fallback)` returns the raw mark time. Show final figures; do not count numbers up.

## Checks
- `TML_PROJECT=../episodes/<P> python pacing_check.py <kind> <P>` (also runs inside `gate_render.sh`). Writes `output/<P>_pacing_<kind>.md`.
- Targets: long 3-6 s per visual change (warn > 6 s, fail > 9 s); Shorts 1.5-3 s (warn > 3 s, fail > 4.5 s). Also SPAN, NUMBER and MIDWORD findings.
- From 4 Dec 2026 a FAIL must be fixed before packaging. Each clip once per production (the registry blocks repeats), so plan more fresh clips or more synced graphics.
