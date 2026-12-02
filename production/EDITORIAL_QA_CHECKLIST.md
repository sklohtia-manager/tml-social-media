# Shared editorial QA checklist (V5.0): every agent, every video

Record each line as `PASS`, `FAIL`, `NOT_INSPECTED` or `N/A` with evidence (timestamps, frame references). `NOT_INSPECTED` on a critical item blocks READY_TO_PUBLISH. Technical QA (`tools/video_qc.py`) is separate and never substitutes for this list. Reviewer is a separate agent/context where practical; record which.

## A. Pre-render (producer, before step 12 of `EDITORIAL_STANDARD_V5.md` §3)
| ID | Check | Critical |
|---|---|---|
| A1 | Topic checked against content inventory; no duplicate | yes |
| A2 | Facts and calculations verified; sources in source register | yes |
| A3 | Final narration generated; timestamps taken from final audio | yes |
| A4 | Every beat has text, start/end, visual description, meaning, asset ID, action, transition, on-screen text | yes |
| A5 | Every asset exists; no placeholder, no missing image, no unresolved historical footage | yes |
| A6 | Storyboard inspected; each beat's visual matches its spoken text (F02, F03, F06) | yes |
| A7 | Pacing within thresholds or justified (F01, F10); no whole-paragraph single clips | yes |
| A8 | Intro, logo and ending checked (F14, F15, F16) | yes |
| A9 | Rights and attribution recorded for every asset | yes |
| A10 | Pronunciation list checked: names, places, finance and tech terms, numbers, currencies (F11) | yes |
| A11 | Educational demonstrations present where required (F05); fictional data where private | yes |
| A12 | Historical elements covered by authentic or lawful alternative; illustrative labelled (F04) | yes |
| A13 | Financial graphics animate calculation, highlight numbers, correct arithmetic/date/currency/units (F07) | yes |
| A14 | Text-card share reasonable; documentary, not presentation, structure (F08, F09) | no |

## B. Post-render (independent reviewer)
| ID | Check | Critical |
|---|---|---|
| B1 | `tools/video_qc.py` PASS (technical, informational only here) | yes |
| B2 | Start, middle and end watched/inspected | yes |
| B3 | Frames inspected at every beat boundary and every interval over the pacing threshold | yes |
| B4 | Every narration topic visually represented; no stale visual after a topic change | yes |
| B5 | Rendered output matches script, narration audio and timestamp manifest | yes |
| B6 | Subtitles match narration (F13) | yes |
| B7 | Narration quality: pauses, rhythm, no clipped endings, pronunciation (F11, F12) | yes |
| B8 | Music below narration; narration-only vs final mixed loudness per Mac config | yes |
| B9 | Source register and licensing register reconciled with what is on screen | yes |
| B10 | AI/synthetic disclosures and branding per policy | yes |
| B11 | Suspicious intervals examined in detail | no |

## C. Verdict
`READY_TO_PUBLISH` only if every critical item is PASS. Otherwise `NEEDS_CORRECTION` (correct, re-run only the affected checks, max 2 attempts per defect) or `BLOCKED` (record blocker, continue another authorised task). Write the result as an editorial quality report (`production/schemas/editorial_quality_report.schema.json`).
