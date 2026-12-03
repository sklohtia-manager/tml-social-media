# TML production queue: how local agents pick up and produce videos

**Founder decisions, 2 Dec 2026.** Claude Code is the primary technology video production agent (subject to credits and machine availability). OpenCode is the backup. The Windows laptop takes over routine short-form technology videos once it passes the qualification test below; the Mac stays available for higher-quality long-form. Cloud routines prepare everything except the render. No computer is assumed to be online: packages wait here until an eligible agent claims them.

## Required reading before any work (every agent, every device)
1. `brand/LOGO_USAGE.md`: logo, colours, clear space.
2. `ops/MEDIA_STRATEGY_V3.md` §7: visual and video production standards.
3. `ops/MEDIA_STUDIO_HANDOFF.md`: export contract, manifest, content IDs.
4. `ops/templates/video_script.md`: voice, hook, labels, no automatic disclaimers.
5. `ops/MODEL_EXPLAINER.md`: the model graphic layout.
6. This file.
7. `ops/YOUTUBE_PLAYLISTS.md`: the canonical playlist register. **Mandatory:** `python3 tools/playlists.py check` passes before any production or publishing task (`prodqueue.py claim` and the `approved`/`published`/`manual_pending` updates refuse otherwise). Use exact register names (`python3 tools/playlists.py resolve <series>`); never create a playlist.
8. `brand/VIDEO_ENDING_STANDARD.md`: the mandatory branded ending (founder, 3 Dec 2026, permanent). The last spoken sentence is "This is Two Market Ledger.", then a 2–3 s cinematic animation of the no-tagline logo, and nothing after it. The former tagline is retired everywhere. `prodqueue.py` runs `tools/brand_check.py` on `claim` and before `qc_passed`/`approved`/`published`/`manual_pending`.
9. On the production machine: the TML Media Studio master rulebook, the shared production skills, the visual originality registry and the approved narration configuration.

**Mac and Windows use identical rules.** Both machines read the same files from this repository and identical copies of the Media Studio rules in item 8; a Windows agent never works from an older or edited copy. Quality control (`tools/video_qc.py` plus a full watch-through) is the same on both. `prodqueue.py claim` refuses to run without `--rules-read` and records which version of each repository file you read.

**Verification gate:** if a package has `verification-*.md` with any item not marked VERIFIED (with source URL and date), do not record narration until it is completed from the official sources it names.

## What the cloud prepares (one folder per package: `production/queue/<packageId>/`)
| File | Content |
|---|---|
| `package.json` | package ID, series, status, `expiresAt` (news packages go stale), outputs with content IDs, format, release time, `backupAfter` |
| `package.md` | verified research (sources, event and publication dates, claim types), why it matters, the audience answers |
| `script-<contentId>.md` | timed script, narration instructions (pace, tone, pronunciation), on-screen text per beat, visual plan |
| `<contentId>.srt` | subtitle draft; re-time it to the final narration |
| `manifest-<contentId>.json` | `ops/MEDIA_STUDIO_HANDOFF.md` manifest draft (status `draft`) |
| `upload-<contentId>.md` | manual publishing package: title, captions per platform, hashtags, thumbnail brief, playlist (exact register name, `tools/playlists.py resolve`), suggested time, `Ref:` line |
Research is never repeated locally. If a fact looks wrong, stop and flag it (`update --state rejected --note ...`); don't re-research silently.

## Claim, produce, record (git is the lock)
```
python3 tools/prodqueue.py list  --agent claude-code --device mac          # what you may take, soonest release first
python3 tools/prodqueue.py claim TML-EN-20261204-01 --agent claude-code --device mac --rules-read
python3 tools/prodqueue.py update TML-EN-20261204-01 --state rendering ...  # heartbeat at least every 6 h while working
python3 tools/video_qc.py out.mp4 --format short --sheet contact.jpg       # technical QC; then watch the whole file
python3 tools/prodqueue.py update ... --state qc_passed | qc_failed --note "..."
```
- A claim is a commit pushed to `main`. If your push loses the race, someone else claimed it: back off.
- **One claim per content ID.** Never render an output you have not claimed. A claim with no heartbeat for 6 hours may be taken over (recorded as a takeover).
- **OpenCode (backup)** may claim only after the output's `backupAfter` time (normally 3:00 PM Melbourne on release day) if Claude Code hasn't.
- **Expired packages** (stale news) can't be claimed. Never publish old news as fresh.
- Rendered media **never** goes into this repository (it is public). Keep it on the device; stage approved YouTube files to the VPS with `worker/tools/stage_video.sh`.

## Quality gate (no publishing on failure; no deadline justifies a weak video)
1. `tools/video_qc.py` PASS: H.264 yuv420p, constant 30 fps, AAC (48 kHz), short 1080×1920 (15–180 s, target 60–90 s), long ≥ 1920×1080 16:9 (target 4–7 min), faststart, loudness about −14 LUFS (−17 to −11 accepted), true peak ≤ −1 dBFS, no unexplained silences or black gaps.
2. Watch the whole file plus the contact sheet: brand colours, logo only on warm white, Inter typography, captions accurate and in sync, names and terms pronounced correctly, text inside the safe areas, relevant visuals (no generic slideshow), sources shown where figures appear, no third-party footage, thumbnails or logos.
3. **Branded ending** (`brand/VIDEO_ENDING_STANDARD.md`):
   - the last spoken words are "This is Two Market Ledger.", with nothing after them;
   - a 2–3 s cinematic animation of the no-tagline logo follows;
   - no retired tagline anywhere: narration, captions, end card, thumbnail or description;
   - `python3 tools/brand_check.py check <final .srt> <upload-*.md>` passes.
4. Narration: natural English. Synthetic narration is disclosed in the description ("This video uses AI-generated narration.") and with the platform's AI-content setting.
5. `update --state qc_passed`, then the founder approves the exact file ("approve <contentId> for <time>"), then `update --state approved`.

## Audio standard (approved 3 Dec 2026, provisional until the listening test in `production/WORK_ORDERS.md` WO-03)
Narrator: Emma (Voice C, Kokoro `bf_emma`), unchanged. Lossless WAV intermediates at 48 kHz/24-bit; integrated loudness about −14 LUFS (−17 to −11 accepted); true peak ≤ −1 dBTP; final AAC 192–320 kbps at 48 kHz (measure the actual output); natural pace; consistent level across scenes (master the whole narration); no clipped sentence endings; no unnecessary or unnatural pauses; music licensed or original only, well below the narration; no aggressive noise reduction or compression. Reference tool: `tools/master_audio.py` (two-pass loudness normalisation, 70 Hz high-pass only). File size: 500 MB maximum for Shorts, up to 2 GB for long-form masters where necessary, enforced by `tools/video_qc.py`.

## Publishing (record every platform separately; published only when the platform confirms it)
| Platform | Route today |
|---|---|
| YouTube / Shorts | VPS worker (official API, private first with `publishAt`) once the founder approves public activation; until then YouTube Studio from `upload-<contentId>.md`. Add to the playlist in Studio (the worker's token can't edit playlists; `ops/YOUTUBE_PLAYLISTS.md`) |
| Instagram Reels, Facebook Reels, X video | Buffer supports native video, but it needs a public, directly downloadable file URL. There is no approved host (no public-repo media, no new hosting), so these are **manual**: upload from the package in each app |
| TikTok | Manual |
After each platform: `update --state published --platform youtube --url <confirmed link>` (or `manual_pending` while waiting). The Daily Brief report reads these records.

## Windows qualification test (short-form)
Render the qualification package (an output marked `qualificationTest`) on Windows, run `video_qc.py`, and have the founder compare it side by side with a Mac render of the same script. Record the result in `production/qualification/windows-<date>.md` (QC JSON, contact sheet description, founder verdict). On a pass, set `devices.windows.formats` to `["short"]` and `status` to `qualified` in `agents.json` (founder-approved commit).
