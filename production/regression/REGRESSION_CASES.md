# Regression cases (V5.0): known defective renders

Status: **skeleton.** The documented PC-06 and OS-01 defect lists exist only in Mac records and were not available to the cloud session. Do **not** invent them. The Mac (WO-09) fills each `Documented defect` cell from its records (timestamps, description, founder feedback), text only, no media. Each case later becomes an automated test of the beat-manifest linter or a scripted reviewer check. Until then these are documented intentions, not implemented tests.

A V5-compliant pipeline must, given the defective input, produce `NEEDS_CORRECTION` or `BLOCKED` for the listed categories, and `READY_TO_PUBLISH` for the corrected version only after re-inspection.

| Case | Source | Documented defect (Mac to supply) | Categories (expected) | Expected V5 result on the defective version | Automated? |
|---|---|---|---|---|---|
| RC-PC06-A | PC-06 documentary, original render | _pending_ | F01–F10 as applicable | Fail at pre-render pacing / storyboard checks | No |
| RC-PC06-B | PC-06 comparison sample (narration-driven re-edit) | _pending_ | | Pass only if beat manifest and frame inspection pass | No |
| RC-OS01-A | OS-01, first version | _pending_ | | NEEDS_CORRECTION | No |
| RC-OS01-B | OS-01, second version | _pending_ | | NEEDS_CORRECTION | No |
| RC-SYN-01 | Synthetic manifest: one beat 20 s long, no justification | Checklist A7 / F01 | F01 | linter fails check 5 | No (spec only) |
| RC-SYN-02 | Synthetic manifest: beat text mentions topic X, asset described as topic Y | A6 / F02 | F02 | caught by reviewer, not linter | No |
| RC-SYN-03 | Synthetic manifest: beat with missing asset file | A5 | F04/F06 | linter fails check 3 | No (spec only) |
| RC-SYN-04 | Technically valid file (passes `video_qc.py`) with a failed critical editorial check | F17 | F17 | verdict never READY_TO_PUBLISH | No (spec only) |
