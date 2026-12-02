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
| WO-05 | Claude Code (Mac), only where necessary | **AI-C10 is already rendered, packaged and awaiting owner approval** (long video and both Shorts; confirmed 3 Dec 2026). If records are needed for review, commit a text-only copy of the existing production records (no MP4s, audio or images). Nothing is recreated, rewritten or re-rendered unless review finds a genuine defect | `production/ai-c10/` (optional) | LIMITED |

| WO-06 | Claude Code (Mac), **in a quiet production slot only; never interrupt an active render**. **Deadline: Windows independently production-ready before 21 Dec 2026** (kit 1.1.0 must include the exact approved Emma narration settings, canonical visual quality rules, originality registry, production skills, branding, licensed music with licences, templates and rendering instructions) | Windows kit export (`production/windows-kit/README.md`, "Still missing"): Emma narration values into `narration-profile.json`; the ten shared skills + scripts, master rulebook, VISUAL_QUALITY_GATE.md (if it exists), originality registry, Tech Update EP01–EP05 registry → `production/windows-kit/from-mac/` (text only, no secrets or founder-private files); music and sound effects with licences, templates, reference frames, example thumbnails and clips → a private ZIP for the founder | Kit 1.1.0 | OPEN |

| WO-07 | First idle machine with YouTube access (Windows preferred once operational; Mac only in a quiet slot). Never interrupt production | Review REF-006 (https://youtu.be/-wqf5UqCcP4) with the template in `content/research/REFERENCE_VIDEOS.md`: metadata, chapters, authorised transcript if available, concepts in three classes, claims verified as confirmed / prediction / opinion, topic proposals only after the overlap check. Future of AI proposals go to Mac Claude Code; Everyday AI proposals go to Windows Claude Code. Priority stays the quality-approved production batch before 21 Dec | Findings in the register; proposals for founder approval (no IDs reserved before the overlap check) | OPEN |

## Assignments (founder-approved 3 Dec 2026; no duplication across machines)
- **Windows Claude Code: the Everyday AI series**, including the **urgent batch of four Shorts and two long-form videos**. Once Windows is operational, this batch takes priority over optional technical experiments. The production queue blocks the Mac from claiming Everyday AI.
- **Mac Claude Code: The Price of Our Choices documentaries and existing AI Career production** (AI-C10 is already rendered and packaged, awaiting owner approval; no re-render unless review finds a genuine defect).
- Cloud routines: TML Daily Brief, daily Lapaas refresh, Tech Update and Everyday AI research packages (`production/queue/`).
- No expenditure.
