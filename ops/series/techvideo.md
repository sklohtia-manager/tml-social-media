# TML Tech Update video: Mon, Wed, Fri 7:30 PM (strategy v3.0, effective 3 Dec 2026)

Video-first technology series for non-technical audiences. Replaces the daily static Tech Update (1:00 PM). Governing files: `ops/MEDIA_STRATEGY_V3.md`, `ops/PUBLISHING_POLICY.md` v3.1, `ops/MEDIA_STUDIO_HANDOFF.md` (export contract), `ops/templates/video_script.md`, and the video release gate in `.claude/skills/tml-social-media/SKILL.md`. Not merged with Everyday AI.

## Pipeline (one verified research package, two outputs)
| Step | Time (Mon/Wed/Fri, Melbourne) | Who | Output |
|---|---|---|---|
| 1. Research + verification + scripts | 10:37 AM | Cloud routine "TML Tech Update video package" | Package saved to `production/queue/PKG-techvideo-<YYYYMMDD>/` (and sent to the founder); nothing published |
| 2. Render A and B | Afternoon | **Claude Code** (primary) or **OpenCode** (backup after 3:00 PM) claiming through `tools/prodqueue.py`; Mac for B, Mac or (once qualified) Windows for A; Ollama for first-pass checks | Rendered files stay on the device (never in this public repository) |
| 3. Quality inspection | Before approval | Production agent, then the founder | Rendered file inspected for visual, audio and technical errors; failures rejected, never published |
| 4. Approval | Before 7:00 PM | Founder ("approve <contentId> for <time>") | Approval record |
| 5. Distribution | 7:30 PM | See `ops/MEDIA_STRATEGY_V3.md` §6 | Per-platform status, confirmed by the platform |

If there are not enough significant developments, make a shorter video or skip Output B for that day. Never manufacture content to reach a duration. A day without an approved video is reported, not padded.

## Research (step 1)
- Start from the shared research record and the **last two TML Daily Briefs** in Buffer history (their verified stories and sources): reuse, don't redo. Run the Lapaas Tech step (`ops/LAPAAS_MONITORING.md`, window 72 h). Budget: at most 8 page fetches and 3 web searches.
- Pick 3–5 useful technology developments (fewer when appropriate) from the last 72 hours (Mon covers Fri evening to Mon morning). Topics: AI and automation, cybersecurity and major outages, semiconductors, EVs and batteries, robotics, important consumer technology, workplace and jobs. Verify the event date and publication date; separate verified facts, company claims, forecasts, research and speculation.
- No repeat of a subject covered by a Tech Update video in the last 14 days (unless materially new).

## Output A: vertical social edition
1080×1920, 9:16, about 60–90 s, H.264/AAC, 30 fps. English narration, clear accurate burned-in subtitles. Strong but honest opening hook (first 3 s), then the 3–5 developments, a natural closing (no hard sell), and the mandatory ending: the spoken sentence "This is Two Market Ledger." with a 2–3 s no-tagline logo animation, nothing after it (`brand/VIDEO_ENDING_STANDARD.md`; Output B ends the same way). Platforms: TikTok, Instagram Reels, Facebook Reels, YouTube Shorts, X where supported. Original visual storytelling with TML brand assets; safe margins (top 250 px, bottom 380 px clear of key text). Content ID `TML-EN-<YYYYMMDD>-01`.

## Output B: extended YouTube edition
1920×1080 minimum, 16:9, 4–7 min target. The same verified package, but with **added educational value**: plain-language explanation of each development, practical examples, why it matters to ordinary people, any practical way to learn or adapt. Not the short stretched out. Thumbnail 1280×720. Playlist: the existing approved TML Tech Update playlist (ID to be confirmed by the founder; never create a duplicate). Content ID `TML-EN-<YYYYMMDD>-02`.

## The production package (what the 10:37 AM routine delivers)
Written to `production/queue/PKG-techvideo-<YYYYMMDD>/` in the layout of `production/README.md` (`package.json` with `expiresAt` = release day + 48 h and `backupAfter` = 3:00 PM Melbourne on release day, `package.md`, `script-<id>.md`, `<id>.srt`, `manifest-<id>.json`, `upload-<id>.md`), committed and pushed (to `main`; if refused, to the session's own branch, from which `prodqueue.py collect` imports it). Also zipped and sent to the founder with SendUserFile (`status: proactive`) as a backup. Contents:
1. **Research package:** each development with headline, event date, publication date, original source URLs, verified facts, claim type (fact / company claim / forecast / research / speculation), the five audience answers, and Lapaas lead (video ID, title, URL) if one was used.
2. **Script A** (timed, ~150–220 spoken words) and **Script B** (timed sections, ~600–1,000 words), English, with pronunciation notes for names and jargon and on-screen text per beat.
3. **Subtitles:** `TML-EN-<date>-01.srt` and `-02.srt` drafts (UTF-8) aligned to the scripts' timing estimate; the production agent re-times them to the final narration.
4. **Visual plan:** per beat, which TML brand assets, simple diagrams or our own charts to use; no third-party footage, thumbnails, logos as endorsement, or AI imagery of real people.
5. **Manifests:** `manifest.json` drafts per `ops/MEDIA_STUDIO_HANDOFF.md` (status `draft`, sources filled).
6. **Manual-upload package** for each platform: title; platform-specific caption (YouTube description with sources and chapters for B; Reels/TikTok captions; X text ≤ 280); hashtags (5–8; #TechUpdate #TwoMarketLedger plus topic tags); thumbnail brief; playlist (the exact lines from `python3 tools/playlists.py resolve techvideo`: today the two verified Tech Update playlists, founder picks one; `ops/YOUTUBE_PLAYLISTS.md`); suggested publishing time (7:30 PM Melbourne today); the `Ref: <contentId>` line.
Lint the scripts and captions once (`tools/preflight.py --lint`).

## Device for 4 Dec and until Windows qualifies
Packages set `preferredDevice: "mac"` on both outputs (Claude Code on the Mac). Vertical and landscape versions come from the same verified package.

## Wednesday: also the Everyday AI package
The Wednesday run also writes the following Sunday's Everyday AI package (`ops/series/everydayai.md`) to `production/queue/PKG-everydayai-<YYYYMMDD>/` (evergreen, `expiresAt` null, release Sunday 7:30 PM, `backupAfter` Sunday 3:00 PM), after checking the queue, `content/history.json` and Buffer history for repeats. Episode 1 (6 Dec) already exists.

## Distribution rules (step 5)
- **YouTube / Shorts:** VPS worker (official API, private first with `publishAt`) once the founder approves public activation (`ops/VIDEO_PUBLISHING_WORKFLOW_PROPOSAL.md`); until then the founder schedules it in YouTube Studio from the manual package.
- **Instagram Reels, Facebook Reels, X video:** Buffer once a publicly downloadable URL for the approved file exists at publish time, scheduled once per platform with `Ref: <contentId>`; otherwise manual package.
- **TikTok:** manual package.
- Status is tracked per platform. **A video counts as published only when the platform confirms it.** The Daily Brief's daily report lists video status from Buffer history; anything it can't see is "unknown from this run".

## Never
Advice, product rankings, stock tips or price targets; exaggerated or fear-driven hooks about AI and jobs; guarantees of job outcomes; copied scripts, footage, thumbnails, music or voices from any channel (including Lapaas Tech); unverified rumours presented as fact; publishing a file that failed inspection.
