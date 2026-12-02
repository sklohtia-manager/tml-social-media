# Production work orders (shared coordination for all agents)

Agents coordinate here and through `production/queue/` + `production/claims/` (`production/README.md`). The canonical rulebook, skills, master tracker and publishing register stay in TML Media Studio on the Mac; this file only routes approved work so no one duplicates it. Mark an order DONE with the date, agent and a link to the result.

**Priority (founder, 3 Dec 2026):** finishing existing videos and building the 100-video reserve comes first. The orders below are small, need **no installs**, and must not disrupt the sprint: run them in a quiet slot, never alongside a heavy render on the same machine. No expenditure, website changes or schedule changes.

## Founder decisions, 3 Dec 2026 (Video Production Engine V1, no-install improvements approved)
- Emma (Voice C, Kokoro `bf_emma`) stays the English narrator.
- Approved: hardware audit, reference-video review, narration comparison (current Emma vs sentence-by-sentence with improved pauses + mastering).
- Audio mastering standard approved **subject to an actual listening test**; no excessive compression, no unnatural pauses.
- File size: **500 MB maximum for Shorts; up to 2 GB for long-form masters where necessary** (applied in `tools/video_qc.py` and `ops/MEDIA_STUDIO_HANDOFF.md`); don't inflate file sizes; check each platform's upload limits separately.
- VoiceStudio / VoxCPM2: **postponed until after 19 Dec 2026**; installing needs separate approval after licence, hardware and storage checks.
- After validation, the mastering and QC tools are integrated into the canonical TML production instructions so Claude Code, Codex and OpenCode use the same standards on Mac and Windows.

## Open orders
| ID | Owner | Task | Output | Status |
|---|---|---|---|---|
| WO-01 | Claude Code (Mac), and on Windows when it is on | Read-only hardware audit: `bash tools/hw_audit.sh` (Mac), `powershell -ExecutionPolicy Bypass -File tools\hw_audit.ps1` (Windows). About 15 min each | `production/benchmark/hw-audit-<mac|windows>-<date>.json` (no secrets) | OPEN |
| WO-02 | Claude Code (Mac) | Review https://youtu.be/okXuDPHjzGg and https://youtu.be/I-u-A-oisIU: title, description, chapters, authorised transcript if YouTube provides one; software, techniques, models, hardware, licensing, cost points; cross-check claims with official project docs; mark anything inaccessible as inaccessible (never invent) | `production/benchmark/reference-videos.md` | OPEN |
| WO-03 | Claude Code (Mac) | Narration comparison, current engine only: Emma one-shot vs Emma sentence-by-sentence with `[pause]`-style scripted pauses + `tools/master_audio.py`, on `production/benchmark/narration_test_script.txt`, measured with `tools/narration_bench.py` (see `production/benchmark/README.md`). Founder blind listening test | `production/benchmark/results-<date>.md` + listening scores; WAVs stay on the Mac | OPEN |
| WO-04 | Claude Code (Mac), after WO-03 passes and the founder approves | Integrate the validated mastering settings and QC checks into the canonical Media Studio rulebook, shared production skills and narration configuration (one change, same rules for Mac and Windows); then update `production/README.md` "Audio standard" from provisional to final | Commit references here | WAITING for WO-03 |
| WO-05 | Claude Code (Mac) → cloud session | **AI-C10 status handover (text only):** commit what exists for AI-C10, AI-C10-S1 "Chat vs Agent" and AI-C10-S2 "Hidden Instructions" (script, research notes, storyboard or scene list, subtitles, manifest, QC and approval records, UPLOAD-READY status and folder path). **No MP4s, audio or images.** Don't start new AI-C10 work | `production/ai-c10/` | OPEN |

## Assignments (to prevent duplication)
- **AI-C10 (long documentary + S1 + S2): cloud session** (founder, 3 Dec 2026). Cloud work: verify the research, complete or correct scripts, storyboard, subtitles, manifests and upload packages from the handed-over text; final rendering is queued through `production/queue/` and claimed by whichever eligible machine is free (`prodqueue.py`), so it never runs twice. No other agent edits AI-C10 without the founder's say-so.
- **Other AI Career projects (including AI-C06): Claude Code (Mac).**
- The Price of Our Choices: Terminal Claude. Website and publishing automation: Codex. Tech Update and Everyday AI packages: cloud routines; rendering per `production/README.md`.
