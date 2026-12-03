# TML Media: Master Workflow Revision v3.0 (governing media strategy)

**Founder instruction received 2 Dec 2026; effective 3 Dec 2026.** Timezone Australia/Melbourne (IANA; AEDT/AEST handled by `CRON_TZ`). This file governs **daily news and technology publishing schedules**. Where an older schedule in `SKILL.md`, `CLAUDE.md`, `ops/PUBLISHING_POLICY.md`, `ops/RUNBOOK.md` or `ops/series/*.md` conflicts with it, **this file wins**. The editorial, evidence, compliance and language rules in `ops/PUBLISHING_POLICY.md` (v3.1), `policy/FOUNDING_PRINCIPLES.md` and `policy/FINANCIAL_CONTENT_RULES.md` still apply in full. Additional spending and material changes still need founder approval.

## 1. Objective
Quality-first, video-first. Fewer repetitive daily posts, better video quality and retention, long-term YouTube subscribers, original and independently verified content, lower Claude credit use, one consistent evening publishing schedule.

## 2. Schedule (Melbourne local time)
| When | What | Series file | Mechanism |
|---|---|---|---|
| Daily 4:30 PM | Research and news collection (previous 24 h, including overnight international developments) | `ops/series/brief.md` | Cloud routine "TML Daily Brief" starts |
| Daily from ~5:00 PM | Editorial verification, story selection, captions, graphics, quality checks | `ops/series/brief.md` | Same run (one session; no hand-off cost) |
| **Daily 6:30 PM** | **TML Daily Brief**: one consolidated edition, 3–5 stories (fewer if news is thin) on Instagram, Facebook, X | `ops/series/brief.md` | Buffer `customScheduled` 18:30 |
| Sunday 7:30 PM | **Everyday AI** video (separate practical series; first episode Sun 6 Dec) | `ops/series/everydayai.md` | Package prepared by the Wednesday package run (Episode 1 prepared 2 Dec); rendered locally; distribution per §6 |
| **Mon, Wed, Fri 7:30 PM** (subject to existing scheduled content) | **TML Tech Update video**: Output A (60–90 s vertical) and Output B (4–7 min YouTube) | `ops/series/techvideo.md` | Cloud routine prepares the verified package at 10:37 AM and saves it to `production/queue/`; local rendering and QC (`production/README.md`); distribution per §6 |
| 17 Dec 2026 | 14-day trial review | `ops/TRIAL_2026-12-03_EVALUATION.md` | One-off cloud task |

**Retired on 3 Dec 2026** (routines disabled or repurposed, never deleted; series files kept for history): The Ledger Morning 9:30 AM; Tech Update Daily 1:00 PM; The Ledger Evening Recap 7:30 PM; the 3:15 PM financial education edition (and its daily WhatsApp status image), discontinued by the founder on 2 Dec 2026; and the two legacy draft-only "Ledger Daily Morning/Evening Edition" routines. **The TML Daily Brief at 6:30 PM is the only routine daily edition.** No additional static posts.

## 3. Content programmes (kept separate; review existing playlists before creating any; no duplicate playlists)
- **TML Daily Brief**: what happened today that matters (economy, households, international, India when relevant, one major technology development).
- **Tech Update** (video, Mon/Wed/Fri): what is happening in technology, for non-technical audiences.
- **Everyday AI** (separate series, never merged with Tech Update): how ordinary people can use existing AI tools. One useful video a week, **Sunday 7:30 PM** (approved 2 Dec 2026); a second only when capacity allows. `ops/series/everydayai.md`.
- Continue (existing approved videos are never deleted, rescheduled or remade unnecessarily): financial awareness videos, book summaries, Price of Our Choices, documentaries and long-form, phone and consumer technology, car and household financial education.
- **English-first.** Hindi video production stays paused; never restart it without founder approval. Hindi-language sources may still be used for research.

## 4. Audience and editorial direction
Ordinary working Australians, Indian-origin migrant families, people born before 2000 without a technology background, parents and busy professionals, small business owners, workers concerned about AI and jobs, people wanting practical AI skills. Every significant technology story answers: (1) what happened; (2) what it means in simple language; (3) why an ordinary person should care; (4) does it affect jobs, businesses, productivity or household life; (5) is there a practical way to learn or adapt. Explain jargon with ordinary examples. Not a developer conference. No fear about AI or jobs; no exaggerated hooks.

## 5. Research policy
- International: Australia, India, US, Europe, China, Japan, Middle East and other relevant regions. Topics in `ops/PUBLISHING_POLICY.md` §1 plus: semiconductors, EVs and batteries, robotics and emerging technologies, important consumer technology announcements.
- Prioritise developments with a real connection to households, businesses, jobs, productivity, education or the cost of living.
- Authoritative sources: ABS, RBA, EIA, Reuters, central banks, official government publications, company announcements, credible technology publications. Verify **both publication date and event date**; never present historical developments as fresh news.
- **Lapaas Tech** (YouTube channel `UCfhDCkEAONCjFI_cNzacAmw`, associated site lapaasvoice.com) is a permanent **discovery** source, not a news provider: `ops/LAPAAS_MONITORING.md`.
- AUD and USD where appropriate; millions and billions (never lakh or crore) in English content; name the original currency; verify any conversion and label it "our calculation".
- One verified research package per day is reused by the Daily Brief, the Tech Update short and the extended video. Never repeat the same research per platform.

## 6. What is automated and what is not (checked 2 Dec 2026)
| Stage | Daily Brief | Tech Update video / Everyday AI |
|---|---|---|
| Research | **Automated** (cloud routine, 4:30 PM) | **Automated** (cloud routine, Mon/Wed/Fri 10:37 AM) |
| Content preparation | **Automated** (captions, cards, X thread) | **Automated** (verified package, scripts, narration notes, visual plan, subtitles, manifests, upload packages saved to `production/queue/`) |
| Rendering | not needed (branded cards) | **Local**: Claude Code (primary) or OpenCode (backup) on the Mac or, once qualified, the Windows laptop. Needs a machine to be on |
| Quality check | automated lint + duplicate check | `tools/video_qc.py` (automated technical check) **plus** a person watching the file; founder approves the exact file |
| Publishing: Instagram, Facebook, X | **Automated** via Buffer at 6:30 PM | **Manual**: Buffer supports native video (Reels, X video) but needs a public, directly downloadable file URL; no approved free host exists (no media in the public repo, no new hosting), so these are uploaded by hand from the package |
| Publishing: YouTube / Shorts | — | **Manual** in YouTube Studio for now. Automatable through the existing VPS worker (official API, private first with `publishAt`) once the founder approves public activation after the private test. Playlist placement is always manual (token scope) |
| Publishing: TikTok | — | **Manual** (no audited integration) |

- **Never claim a video was published unless the platform confirms it**; record each platform separately (`tools/prodqueue.py update --platform ... --url ...`). The unique key is content ID + platform; `Ref: <contentId>` prevents duplicates.
- **Manual-upload package** (every video): final video file; title; platform-specific captions; hashtags; thumbnail where required; YouTube playlist; suggested time (`production/queue/<package>/upload-<contentId>.md`).
- The video release gate in `SKILL.md` (owner approval of the exact file, rights, captions, playback checks) still applies.
- Playlists: `ops/YOUTUBE_PLAYLISTS.md`, the canonical register (data `ops/youtube_playlists.json`; exact names from `python3 tools/playlists.py resolve <series>`). Use the existing Tech Update playlist; never create a duplicate.

## 7. Visual and video production standards (all agents, Mac and Windows alike)
Read `brand/LOGO_USAGE.md`, `ops/MODEL_EXPLAINER.md` and `ops/MEDIA_STUDIO_HANDOFF.md` before any render. Mandatory: approved colours (forest #153D2E, charcoal #202622, muted gold #B89A55, warm white #F8F7F2), approved logo and Inter typography, consistent identity, high-resolution sources (PNG/vector masters; no low-resolution JPEG sources), accurate captions and pronunciation, proper pacing, transitions and appropriate movement, safe text margins for vertical platforms (keep top 250 px and bottom 380 px of 1920 clear of key text), natural narration, clean audio, relevant visuals. No distorted imagery, unreadable graphics or repetitive generic slideshow templates; no new visual branding without approval. **Inspect every rendered file (visual, audio, technical) before publishing; reject failed outputs rather than publishing them.** **Branded ending (founder, 3 Dec 2026, permanent; `brand/VIDEO_ENDING_STANDARD.md`):** every English and Hindi video ends with the spoken sentence "This is Two Market Ledger." and a clean 2–3 s cinematic animation of the no-tagline logo, with nothing spoken after it; the former tagline is retired from narration, end cards, subtitles, templates, thumbnails and descriptions; no replacement tagline until the founder approves one; published or scheduled videos are not re-rendered for this.

## 8. Financial and editorial responsibility
Independent financial education, economic news and technology education; no personalised advice, investment recommendations or trading signals. Standing disclosures in profiles and channel descriptions; the small footer disclaimer only where relevant (`ops/PUBLISHING_POLICY.md` §6A); no repeated spoken disclaimers. Distinguish verified facts, company claims, forecasts, research and speculation. Never present rumours as fact.

## 9. Resource and credit management
| Layer | Role |
|---|---|
| Python (`tools/lapaas_monitor.py`, `tools/preflight.py`) | Feed monitoring, structured collection, linting |
| Claude, cloud routines (Sonnet) | Research, verification, scripts, narration instructions, visual plans, packages, Daily Brief publishing |
| **Claude Code** (local, primary) | Technology and Everyday AI video production, subject to credits and machine availability |
| **OpenCode** (local, backup) | Takes a package only after its `backupAfter` time if Claude Code hasn't; routine file processing |
| Ollama (production machine) | First-pass classification and duplicate detection where the machine runs it |
| Codex Media Studio | Existing series it already produces (book summaries, documentaries, financial awareness); not duplicated |
| Windows laptop | **Owns the Everyday AI Sunday series** (founder, 3 Dec 2026); other routine short-form after passing the qualification test (`production/README.md`). Kit: `production/windows-kit/` |
| Mac | Higher-quality long-form production |
Every production agent reads the master branding, editing and media rules first (`production/README.md`, enforced by `prodqueue.py claim --rules-read`). No computer is assumed online; the queue holds packages until an eligible agent claims them, and one claim per content ID prevents double production. No subscriptions, API credits or new services without approval. One consolidated daily research run replaces three separate runs.

## 10. Trial and review
14-day trial 3–16 Dec 2026 inclusive; review on 17 Dec: `ops/TRIAL_2026-12-03_EVALUATION.md`. Use real analytics only; never assume video beats static.

## 11. Implementation record (2 Dec 2026)
| Routine | ID | State | Tested |
|---|---|---|---|
| TML Daily Brief, daily 4:30 PM → 6:30 PM (IG/FB/X) | `trig_01NY3TULwKV9BgRG91qhfqSe` | **Active**, first live run Thu 3 Dec | Dry run passed 2 Dec (3 stories, carousel, X thread; drafts deleted); X thread image fix applied. Lapaas blocked in its built-in environment |
| Tech Update / Everyday AI package Mon/Wed/Fri + daily Lapaas refresh, every day 10:37 AM | `trig_01WXGX4exDUfh5sMUSvGxisf` | **Active**: light Lapaas run Thu 3 Dec; first package Fri 4 Dec | Test 2 Dec: push to `main` works; research **blocked** by network until the founder allows the hosts (OWNER_ACTIONS A) |
| The Ledger Morning 9:30 AM | `trig_01CYJmXQrTzB7cJywAcnTps5` | Disabled | — |
| 3:15 PM financial education | `trig_01VbAYAKk19zNcHoFP9dT4yq` | Disabled (discontinued) | — |
| Ledger Daily Morning / Evening Edition (draft-only) | `trig_01R645GwFPoepsGoou6bnnQx`, `trig_017M5bmRUrGn82TvdSKcVH1s` | Disabled | — |
| Trial review | one-off, 17 Dec 10:23 AM | Scheduled | — |
| Verification checks | one-off, 3 Dec 6:45 PM and 4 Dec 11:45 AM | Scheduled | — |
Unchanged (not media): Master Personal & Business Financial Briefing, Product Builder training, beta trial reminders; "Daily bills and deadlines report" was already disabled. Rollback prompts: `ops/ROUTINE_ARCHIVE_2026-12-02.md`. Open founder items: `ops/OWNER_ACTIONS.md`. The test run left a branch `claude/happy-gates-of7g16` holding only a 2 KB test zip; it is unused and can be deleted in GitHub.
