# Claude instructions: tml-social-media

**Mandatory:** before any social media work in this repository, including every scheduled run, read and follow `.claude/skills/tml-social-media/SKILL.md`. It is the owner's permanent social media operating policy (v1.0, 27 Nov 2026).

Then follow `ops/RUNBOOK.md` and the series file. The founding principles (`policy/FOUNDING_PRINCIPLES.md`) and the financial content rules (`policy/FINANCIAL_CONTENT_RULES.md`) override any template. Where the skill proposes something that needs owner approval (for example the new schedule, new platforms, VPS workers or public video release), the existing approved setup stays in force until the owner approves it.

## Architecture clarification (owner, 28 Nov 2026)
TML has two services: the public website (twomarketledger.com: media, news, authorised market feeds, education, calculators; no registration for public content) and private My Ledger, intended eventually for all registered users (not only the founder family), offering organisation tools, not advice. Public registration stays disabled until authentication, isolation, privacy and security are tested. Social posts and videos must not describe My Ledger as live or open for sign-up, or make privacy claims beyond what is implemented. Full record: private repo docs/handover/ARCHITECTURE_CLARIFICATION_2026-11-28.md.

## Publishing policy (owner, 28 Nov 2026)
Read `ops/PUBLISHING_POLICY.md` first: it is the single authoritative daily publishing policy (content ladder, no HOLD for lack of news, explainers authorised for automatic publishing, low-credit workflow, verified completion).

## Professional language and branding (owner, 28 Nov 2026, permanent)
No automatic disclaimers on ordinary content; standing disclosures in profiles/About and on the website; mainstream-publication voice; content labels; richer graphics. Compliance and verification unchanged. See `ops/PUBLISHING_POLICY.md` §6A and `brand/PLATFORM_DISCLOSURES.md`.

## Owner decision, 2 December 2026: Master Workflow Revision v3.0 (effective 3 Dec 2026; supersedes earlier daily news and technology schedules where they conflict)
`ops/MEDIA_STRATEGY_V3.md` governs. Quality-first, video-first.
- **One consolidated TML Daily Brief at 6:30 PM** Melbourne (research 4:30 PM, verification and production from 5:00 PM, one run) on Instagram, Facebook and X: 3–5 stories, fewer when news is thin. `ops/series/brief.md`. It replaces the 9:30 AM Morning, 1:00 PM Tech Update Daily and 7:30 PM Evening editions (disabled, not deleted) and takes over the daily operational report and the Sunday weekly report.
- **Tech Update video, Mon/Wed/Fri 7:30 PM:** Output A vertical 60–90 s (TikTok, Reels, Shorts, X) and Output B 4–7 min YouTube, from one verified package. `ops/series/techvideo.md`. Owner approval of the exact file still applies; a video counts as published only when the platform confirms it; manual-upload packages where no authorised automation exists.
- **Lapaas Tech** is a permanent discovery source (`ops/LAPAAS_MONITORING.md`, `tools/lapaas_monitor.py`): leads only, independently verified, original English content, attribution where meaningful, no copying, no fabricated transcripts.
- **Unchanged:** 3:15 PM education edition; book summaries, Price of Our Choices, documentaries, phone/consumer tech, car and household finance; Everyday AI stays a separate series (one video a week target). English-first; Hindi production stays paused unless the founder approves.
- 14-day trial 3–16 Dec 2026, review 17 Dec (`ops/TRIAL_2026-12-03_EVALUATION.md`). No new spend.

## Owner decisions, 2 December 2026 (second round; implementation of strategy v3.0)
- **One routine daily edition:** the TML Daily Brief at 6:30 PM (automated research, preparation and Instagram/Facebook/X publishing). The 3:15 PM education edition is **discontinued** (routine disabled; its WhatsApp image stops). The 9:30 AM, 1:00 PM and 7:30 PM routines are retired. No additional static posts.
- **Videos:** Tech Update Mon/Wed/Fri ~7:30 PM (subject to existing scheduled content); **Everyday AI Sunday 7:30 PM** (separate series; Episode 1: using ChatGPT in everyday life). Hindi production stays paused; Hindi sources may be used for research.
- **Production:** Claude Code is the primary technology video production agent (credits and machine availability permitting); OpenCode is the backup; the Windows laptop takes routine short-form after passing the qualification test; the Mac stays for higher-quality long-form. Cloud routines prepare complete packages in `production/queue/`; local agents claim through `tools/prodqueue.py` (one claim per content ID; no computer assumed online). Protocol: `production/README.md`.
- **Publishing:** Buffer supports native video but needs a public file URL; with no approved host (no media in the public repo, no new hosting), Reels, X video and TikTok are manual from the package. YouTube is manual in Studio until the founder approves the VPS worker's public activation. Never claim a video is published unless the platform confirms it.
- **Playlists:** use the existing Tech Update playlist (`ops/YOUTUBE_PLAYLISTS.md`); never create a duplicate.
- The three 7:22 PM posts of 2 Dec stay published. Existing approved videos are never deleted, rescheduled or remade unnecessarily. No new expenditure.

## YouTube playlist register (owner, 3 Dec 2026; all agents: Claude Cloud, Windows and Mac Claude Code, OpenCode)
`ops/YOUTUBE_PLAYLISTS.md` on `main` (data `ops/youtube_playlists.json`, tool `tools/playlists.py`) is the single canonical playlist register. **Mandatory:** `python3 tools/playlists.py check` must pass before any new video production or publishing task (`tools/prodqueue.py` enforces it on `claim` and on `approved`/`published`/`manual_pending`). Use the exact verified names in upload packages, manifests, titles, descriptions and publishing inventories (`python3 tools/playlists.py resolve <series>`). The 20 public playlists were verified with their IDs on 3 Dec 2026. Unverified: the founder's five new names, which are not on the channel yet (TML Originals — Documentary Series; Financial Awareness — English; Digital Safety & AI Scam Awareness; Everyday AI Tools — AI Made Simple; Future of Work & AI), plus Phone Series, Car Series and Start Here. They may be private; WO-12 checks with the VPS listing. Never create a playlist automatically or a duplicate; never rename, delete or move anything; never upload or publish automatically; scheduled videos and publishing schedules are unchanged.

## Permanent branding update (founder, 3 Dec 2026; all agents: Claude Cloud, Mac and Windows Claude Code, Codex, OpenCode)
`brand/VIDEO_ENDING_STANDARD.md` governs every video ending (an addendum to Production Standard V5).
- **Tagline retired:** "Two Nations. One Financial Future." is permanently retired from all future video production:
  - narration, closing sequences, outro animations and end cards;
  - subtitles;
  - video and thumbnail templates and reusable assets;
  - publishing descriptions.
- **Logo files without the tagline:** `brand/tml-logo-primary-no-tagline.png` (light backgrounds) and `brand/tml-logo-white-no-tagline-1200.png` (dark backgrounds). The masters with the tagline are kept only as the historical record.
- **Mandatory spoken ending, every English and Hindi video, Short, documentary and series:** "This is Two Market Ledger."
  - It is followed by a clean, premium, cinematic logo animation of about 2–3 seconds.
  - No other spoken tagline after it.
- **No replacement tagline** until the founder approves one.
- **No automatic re-renders** of published or scheduled videos. Historical records and archives are preserved.
- **PC-21-S V5** stays the visual quality benchmark, but its old ending is no longer the approved branding standard.
- **Gate:** `python3 tools/brand_check.py check <package|srt|script>` (also run by `tools/prodqueue.py`); `python3 tools/brand_check.py scan` keeps active files clean.
- **Mac pipeline and Windows kit:** updated from their source by work order WO-13 (`production/WORK_ORDERS.md`).
