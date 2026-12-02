# V4 addendum: techniques from reference video 3zZ4nfL6QHU (text-only handover for Windows and Claude Cloud, 3 Dec 2026)

**Source of findings:** `production/benchmark/reference-videos.md` (recorded 3 Dec 2026 from the public page metadata only: title, chapters, description; the video was not played and its spoken content was not reviewed). No new research was done for this note. Nothing from the video (words, visuals, structure wording, claims) may be reused; only general techniques.

**Video:** "AI Will Take Your Job | AI LayOff Trap", Sahil Khanna, published 2 Dec 2026, 24:09, Hindi, auto-captions only.
**Verified from the page:** chaptered structure: cold-open question, one fictional town with four businesses carried through the argument, a research paper, counter-arguments, the creator's own automation experiment, three possible futures, a 20-point self-score framework, a worked case study of one worker.
**Not verified, not usable:** the factual claims (company layoffs, the "AI layoff trap" paper, Klarna). Use none without primary sources.

## Comparison with Narration-Driven Editing V4 (standard section 22)
| Technique seen (structure only) | Already in V4? | Use for TML |
|---|---|---|
| Cold-open question | Yes: hook within 3 s, text on screen from the first frame | No change |
| One running fictional model (a town) carried through the whole argument | Partly: PC stories carry one character | **Add:** give each long video one recurring visual "model" graphic (same layout, updated on the spoken words with `marks`) so the viewer tracks change, not a new chart each time. It counts as a visual change only when its content changes (pacing check unchanged) |
| Creator's own experiment | No (TML uses labelled composites) | Everyday AI only: show a real, privacy-safe screen-recorded test as evidence; never imply a person's experience that did not happen |
| Three possible futures | Partly (better-decision chapter) | Optional chapter shape for Future of Your Working Life; label it as scenarios |
| Self-score framework at the end | No | **Add:** end long videos with a short self-check card (3-5 items, each revealed on its spoken words with `marks`, ghost placeholders before), and ask the comment question about the score. Shorts: one yes/no self-check line before the CTA |
| Worked case study of one person | Yes (composite characters, labelled) | No change |

## Validated improvements (each maps onto engine features that already exist and are tested)
1. **Running model graphic** (long videos): one `gfx` function reused within one video with different `marks`; the registry allows a graphic's layout to recur inside a production only if its content changes on screen. Test it: `postrender` "Sustained repeats within this video" must stay 0.
2. **Self-check card** (long videos and Shorts): `marks` per item, `SAY()` reveal, items stay as faint placeholders before they are spoken. Hold reason not needed (items change every 1-3 s).
3. **Everyday AI evidence segments** (Windows): real screen recordings of a test the narrator describes, cut on the spoken step names (`at`), with any personal data blurred; label "TML test, <date>".

## Is V4 in the engine or only documented? (verified on the Mac, 3 Dec 2026)
Implemented and in use: `pipeline/price-of-our-choices-src/v4.py` (anchors `at`, `marks`, `hold`), `render.py` (applies them), `pacing_check.py` (runs inside `gate_render.sh` on every render), `kit.py` `SAY()`/`M()`. Tested on: the acceptance test (KIT-TEST, KIT-TEST-S), PC-16 and PC-16-S (a visual change every 3.4 s and 3.0 s, 0 FAIL), OS-01 (every 2.0 s) and OS-01-Q (every 2.8 s). Missing anchors stop the render with `V4 anchor not found` (fix by matching the recogniser's spelling, e.g. "3" for "Three").

## Production instructions (Windows and Cloud)
- Everyday AI stays Windows-only. Use V4 from the first script: write `at`/`marks` while scripting, not after rendering.
- Final mix -14 LUFS, narration -16 LUFS, true peak ≤ -1 dBTP (`TML_FINAL_LUFS=-14`, set by `setup-studio-1.1.1.ps1`).
- A pacing FAIL must be fixed before packaging; WARNs are listed in the QA notes.
- No archival media of real public figures without established reuse rights; dated cards and verified words as text instead (pattern used by OS-01).
