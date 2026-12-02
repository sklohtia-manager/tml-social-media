# TML Global Media Production Standard V5.0 (canonical editorial quality standard)

Founder directive, effective 3 Dec 2026. Permanent. Supersedes conflicting **editing and editorial-quality** requirements in earlier instructions. It does not change branding, privacy, licensing, publishing, financial-content or expenditure rules (`policy/`, `brand/`, `ops/PUBLISHING_POLICY.md`, `CLAUDE.md`).

**Scope boundary.** This file governs editorial quality and the pre/post-render gates. **Technical settings** (Emma voice profile, mastering chain, codecs, resolution, file size) are owned by the Mac's verified production configuration and `tools/video_qc.py` until the Windows acceptance tests pass. Nothing here invents or changes a technical value. Where this file needs one, it says "per Mac verified configuration".

**One canonical document.** V5 is the only editorial standard. Narration-Driven Editing V4, `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`, the master rulebook and the visual quality gate remain in force **where they do not conflict**; on conflict V5 wins, except originality, branding, licensing and privacy rules, where the stricter rule wins. Mac Claude Code merges V5 into the Media Studio master rulebook in one change (WO-09) so there is not a second master file.

## 1. Principle
Every production agent creates, inspects, corrects and validates its own output **before** presenting it. The founder receives quality-checked final videos, not drafts. Quantity (the 100-video target) never overrides quality; a blocked video is recorded as blocked.

## 2. Permanent failure categories (each is a check, see `EDITORIAL_QA_CHECKLIST.md`)
F01 excessively long shots · F02 narration and visuals on different subjects · F03 previous visual persists after the topic changes · F04 missing essential historical imagery · F05 too few demonstrations in educational videos · F06 generic stock unrelated to the spoken content · F07 static financial charts · F08 excessive text cards · F09 presentation-style instead of documentary · F10 repetitive compositions · F11 poor pronunciation · F12 unnatural pauses · F13 incorrect subtitles · F14 long introduction · F15 excessive logo duration · F16 abrupt conclusion · F17 technical QA passing an editorially defective video · F18 full re-renders that pre-render inspection would have prevented.

PC-06 and both OS-01 versions are regression cases (`production/regression/REGRESSION_CASES.md`). Do not assume other videos share these defects.

## 3. Mandatory pre-render sequence (no step skipped; render only after step 11 passes)
1. Verify the topic against the content inventory (no duplicate).
2. Verify facts and sources (source register).
3. Complete the original script.
4. Generate final narration (approved Emma profile).
5. Obtain accurate narration timestamps (from the final audio, not estimates).
6. Divide the narration into meaningful visual beats.
7. Assign a relevant visual action to every beat.
8. Verify every required asset exists (no placeholders, no missing files, no unresolved historical footage).
9. Inspect the visual storyboard (contact sheet or beat table review).
10. Validate editorial pacing (section 5).
11. Verify asset rights (licensing register).
12. Render.

If an essential asset is unavailable, prepare a lawful, relevant alternative first. If none exists, mark that section **BLOCKED**; never silently substitute irrelevant footage.

## 4. Narration-driven beat manifest
The final narration controls the timeline. One manifest per video (`beats.json`, specification in `production/schemas/beat_manifest.spec.md`). Each beat carries: exact spoken text; start and end timestamps; visual description; intended educational or narrative meaning; asset ID; visual action; transition timing; on-screen text where applicable.

Beat boundaries follow meaningful narration changes. One stock clip must not cover a whole paragraph. A previous section's visual must not remain while the narrator explains another subject.

## 5. Pacing (default editorial thresholds, not random-cut timings)
| | Typical visual | Unchanged composition needing written justification |
|---|---|---|
| Long-form | 3–6 s | over 8 s |
| Shorts | 1.5–3 s | over 4 s |

Complex charts, interface demonstrations and emotional scenes may run longer **with a justification field in the manifest**. Meaningful visual progression is required: zoom or camera movement alone does not fix an irrelevant visual. Also checked: introduction length (F14), logo duration (F15) and a deliberate ending (F16); numeric limits for these come from the Mac verified configuration or the V4 standard, and are not set here.

## 6. Educational demonstrations (Everyday AI and all tutorials)
Show the real process: verified interface, or a clearly labelled accurate reconstruction; the example input; the highlighted action; the result; the practical benefit. No stretches of generic AI backgrounds, robots or unrelated stock. Fictional examples wherever private information could appear. Verify current product functionality from official sources; never show an unavailable or unverified feature as working.

## 7. Historical and documentary coverage
Before rendering list every essential story element. For historical stories: verify event, date, context; use authentic, licensed footage or photographs with attribution and relevant consequence imagery; label illustrative material distinctly from archival. Static text cards do not replace a historical story unless the founder approves. Never fabricate footage or statements; no synthetic impersonation of historical or political figures. If authentic media cannot be cleared, create a meaningful lawful visual alternative, or mark the section BLOCKED.

## 8. Financial visuals
Display and animate each calculation as it is spoken; highlight each number at the moment it is said; show comparisons visually; show relevant household expense categories; use relevant charts, timelines and illustrations for interest, repayments and inflation. Every financial graphic is independently checked for arithmetic, date, currency and units. Hypothetical examples are labelled. `policy/FINANCIAL_CONTENT_RULES.md` still overrides.

## 9. Audio and narration
Retain the approved Emma profile; do not replace the engine or install voice models without approval. Verify names and place names, financial and technology terms, numbers and currencies, pauses, sentence rhythm, consistency, no abrupt endings, music below narration. **Two loudness values are never confused:** narration-only mastering (`tools/master_audio.py`, provisional until WO-03) and final mixed-video loudness (`tools/video_qc.py`: currently -14 LUFS target, -17 to -11 accepted, true peak ≤ -1 dBTP). The Mac verified configuration is authoritative for both; the "-16" figure reported in the Windows handover is not in this repository and is unresolved until the Mac names its source (WO-09 item 6).

## 10. Independent editorial QA (after rendering; separate from technical QA)
Performed by a separate review agent or fresh model context where practical, never the producing agent's own assertion. Compare the actual render with the script, narration audio, timestamp manifest, subtitles, storyboard, source register and licensing register. Inspect the start, middle and end of every video and frames at timestamps throughout (at minimum every beat boundary plus every interval over the pacing threshold); examine suspicious intervals in detail; confirm every narration topic is visually represented. Scene-detection output alone does not establish semantic accuracy. **Never claim to have watched or heard what could not be inspected**; record "not inspected" instead.

## 11. Fail-closed gate
A video is **not** `READY_TO_PUBLISH` if any of: essential visual missing; major narration-visual mismatch; unverified facts or calculations; unresolved rights; captions materially misrepresent narration; required demonstration missing; audio or video incomplete; any critical editorial check not performed. Correct affected sections where practical and re-run the relevant checks. Limit correction attempts to **2 per defect**; then record the blocker and move to another authorised task. Never hide errors to meet a count. Verdicts: `READY_TO_PUBLISH`, `NEEDS_CORRECTION`, `BLOCKED`. Publication approval and the founder's exact-file approval still apply after READY_TO_PUBLISH (`CLAUDE.md`, `ops/series/techvideo.md`).

## 12. Owner approval
Routine decisions (footage selection, transitions, minor layout) are made autonomously within this standard. Ask the founder only for: an unresolved significant creative decision; unavailable essential historical footage; uncertain licensing; a sensitive factual issue; any expenditure; publication approval.

## 13. Distribution to every agent
Same rules for Mac Claude Code, Windows Claude Code, Claude Desktop, cloud production packages, Codex, OpenCode and Ollama-assisted workflows. Entry points: `CLAUDE.md` (Claude), the Media Studio `AGENTS.md` on the Mac (Codex/OpenCode; **not present in this repository**, WO-09 adds the pointer), and `production/README.md` "Required reading". Cloud packages in `production/queue/` must include a `beats.json` stub and the pre-render checklist status. Private production materials, licensed assets and rendered media never go in this public repository.

## 14. Existing library
No bulk regeneration. Classify each existing video (WO-11): `QA_PASSED`, `TARGETED_CORRECTION`, `SUBSTANTIAL_REEDIT`, `BLOCKED` (missing evidence or assets). Prioritise those due for immediate publication. Preserve existing renders and scheduled content unless the founder approves a change. The classification table is stored on the Mac (private IDs); only counts and public IDs reach Git.

## 15. Documented rules vs implemented checks (as of 3 Dec 2026)
| Item | Status |
|---|---|
| Technical QA (codec, resolution, fps, duration, size, faststart, loudness) | **Implemented**: `tools/video_qc.py` |
| Narration mastering | **Implemented, provisional**: `tools/master_audio.py` |
| Everything in sections 3–12 above | **Documented only.** No automated check exists in this repository |
| Beat-manifest linter (pacing, missing assets, timestamp gaps, repeated composition, rights fields) | **Not built.** Specified in `production/schemas/beat_manifest.spec.md`; Mac checks whether V4 tooling already covers it before building (no duplication) |
| Quality report writer and validator | **Not built.** Specified in `production/schemas/editorial_quality_report.schema.json` |
| Regression tests PC-06 / OS-01 | **Not built.** Case definitions in `production/regression/`, to be completed from Mac records |

## 16. References needing update
| File | Change | Owner |
|---|---|---|
| `CLAUDE.md` | Pointer to V5 (done in this commit) | cloud |
| `production/README.md` | Required reading + quality gate point to V5 (done) | cloud |
| `ops/MEDIA_STRATEGY_V3.md` §7 | State that V5 supersedes conflicting editing rules (done) | cloud |
| `production/WORK_ORDERS.md` | WO-09 to WO-11 (done) | cloud |
| `production/windows-kit/README.md` | 1.1.1 requirements (done) | cloud |
| Media Studio master rulebook, shared skills, `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`, V4 standard, visual quality gate, Media Studio `AGENTS.md`, per-series checklists | Merge V5, remove contradictions, add beat-manifest and report steps | **Mac (WO-09)** |
| `ops/series/techvideo.md`, `ops/series/everydayai.md` | Add V5 demonstration and pre-render requirements | cloud, after founder confirms V5 text |
| `production/windows-kit/MANIFEST.json`, `VERSION` | Add V5 files at 1.1.1 | Mac (kit owner) |

## 17. Genuine blockers
1. Mac-only files (Emma profile values, V4 standard and tools, master rulebook, registries, QC and upload-ready tools, music licences) are inaccessible from the cloud; handled by WO-06/WO-09, not recreated.
2. Documented PC-06 and OS-01 defect details are not in Git; regression cases cannot be completed until the Mac supplies them.
3. -14 versus -16 LUFS source unresolved (section 9).
4. Windows acceptance tests not yet passed; Windows technical settings remain provisional.
5. Authentic historical footage availability and licences are decided per video and may block sections.
