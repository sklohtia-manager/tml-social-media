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
| Daily 3:15 PM | Financial education edition (unchanged, "Financial awareness" programme) | `ops/series/ready.md` | Existing routine, unchanged |
| **Mon, Wed, Fri 7:30 PM** | **TML Tech Update video**: Output A (60–90 s vertical) and Output B (4–7 min YouTube) | `ops/series/techvideo.md` | Cloud routine prepares the verified research + script package (10:37 AM); rendering and approval on the production machine; distribution per §6 |
| 17 Dec 2026 | 14-day trial review | `ops/TRIAL_2026-12-03_EVALUATION.md` | One-off cloud task |

**Superseded on 3 Dec 2026** (routines disabled after the replacement passed its dry run; not deleted; their series files are kept for history): The Ledger Morning 9:30 AM; Tech Update Daily 1:00 PM; The Ledger Evening Recap 7:30 PM; and the two legacy draft-only "Ledger Daily Morning/Evening Edition" package routines (8:34 AM / 6:34 PM). No separate morning, afternoon and evening versions of the same news.

## 3. Content programmes (kept separate; review existing playlists before creating any; no duplicate playlists)
- **TML Daily Brief**: what happened today that matters (economy, households, international, India when relevant, one major technology development).
- **Tech Update** (video, Mon/Wed/Fri): what is happening in technology, for non-technical audiences.
- **Everyday AI** (separate series, never merged with Tech Update): how ordinary people can use existing AI tools. Target one useful video a week; a second only when capacity allows. Production slot to be confirmed by the founder (proposed Sunday 7:30 PM, see `ops/EDITORIAL_CALENDAR.md`).
- Continue: financial awareness (3:15 PM), book summaries, Price of Our Choices, documentaries and long-form, phone and consumer technology, car and household financial education.
- **English-first.** Hindi video production stays paused; never restart it without founder approval.

## 4. Audience and editorial direction
Ordinary working Australians, Indian-origin migrant families, people born before 2000 without a technology background, parents and busy professionals, small business owners, workers concerned about AI and jobs, people wanting practical AI skills. Every significant technology story answers: (1) what happened; (2) what it means in simple language; (3) why an ordinary person should care; (4) does it affect jobs, businesses, productivity or household life; (5) is there a practical way to learn or adapt. Explain jargon with ordinary examples. Not a developer conference. No fear about AI or jobs; no exaggerated hooks.

## 5. Research policy
- International: Australia, India, US, Europe, China, Japan, Middle East and other relevant regions. Topics in `ops/PUBLISHING_POLICY.md` §1 plus: semiconductors, EVs and batteries, robotics and emerging technologies, important consumer technology announcements.
- Prioritise developments with a real connection to households, businesses, jobs, productivity, education or the cost of living.
- Authoritative sources: ABS, RBA, EIA, Reuters, central banks, official government publications, company announcements, credible technology publications. Verify **both publication date and event date**; never present historical developments as fresh news.
- **Lapaas Tech** (YouTube channel `UCfhDCkEAONCjFI_cNzacAmw`, associated site lapaasvoice.com) is a permanent **discovery** source, not a news provider: `ops/LAPAAS_MONITORING.md`.
- AUD and USD where appropriate; millions and billions (never lakh or crore) in English content; name the original currency; verify any conversion and label it "our calculation".
- One verified research package per day is reused by the Daily Brief, the Tech Update short and the extended video. Never repeat the same research per platform.

## 6. Distribution and publishing status
| Platform | Daily Brief | Tech Update video (A vertical / B long) |
|---|---|---|
| Instagram | Buffer, automatic (carousel of TML Daily Brief cards; a Reel when a verified news video with a public file URL exists) | Reel via Buffer once an approved, publicly hosted file exists; otherwise manual-upload package |
| Facebook | Buffer, automatic | Reel via Buffer as above; otherwise manual package |
| X | Buffer, automatic (thread or single post) | Native video via Buffer as above; otherwise manual package |
| YouTube / Shorts | — | VPS worker (official API, private first, `publishAt`) once the founder approves public activation; until then manual package for YouTube Studio's scheduler. Playlist: the existing approved TML Tech Update playlist (ID to be confirmed by the founder; never create a duplicate) |
| TikTok | — | Manual package (no compliant audited integration) |

- **Never claim a video was published unless the platform confirms it** (Buffer `get_post` status `sent`, the worker's verified record, or the founder's link). Track status separately per platform with a unique content ID (`TML-EN-YYYYMMDD-NN`, `ops/MEDIA_STUDIO_HANDOFF.md`) plus platform as the idempotency key; `Ref: <contentId>` in Buffer post text prevents duplicate uploads.
- **Manual-upload package** (every video): final video file; title; platform-specific caption; hashtags; thumbnail where required; YouTube playlist; suggested publishing time.
- The video release gate in `SKILL.md` (owner approval of the exact file, rights, captions, playback checks) still applies.

## 7. Visual and video production standards (all agents, Mac and Windows alike)
Read `brand/LOGO_USAGE.md`, `ops/MODEL_EXPLAINER.md` and `ops/MEDIA_STUDIO_HANDOFF.md` before any render. Mandatory: approved colours (forest #153D2E, charcoal #202622, muted gold #B89A55, warm white #F8F7F2), approved logo and Inter typography, consistent identity, high-resolution sources (PNG/vector masters; no low-resolution JPEG sources), accurate captions and pronunciation, proper pacing, transitions and appropriate movement, safe text margins for vertical platforms (keep top 250 px and bottom 380 px of 1920 clear of key text), natural narration, clean audio, relevant visuals. No distorted imagery, unreadable graphics or repetitive generic slideshow templates; no new visual branding without approval. **Inspect every rendered file (visual, audio, technical) before publishing; reject failed outputs rather than publishing them.**

## 8. Financial and editorial responsibility
Independent financial education, economic news and technology education; no personalised advice, investment recommendations or trading signals. Standing disclosures in profiles and channel descriptions; the small footer disclaimer only where relevant (`ops/PUBLISHING_POLICY.md` §6A); no repeated spoken disclaimers. Distinguish verified facts, company claims, forecasts, research and speculation. Never present rumours as fact.

## 9. Resource and credit management
| Layer | Role |
|---|---|
| Python (`tools/lapaas_monitor.py`, `tools/preflight.py`) | Feed monitoring, structured collection, linting |
| Ollama (production machine) | First-pass classification and duplicate detection where the machine runs it |
| OpenCode / Codex Media Studio (production machine) | Routine production, rendering, file processing |
| Claude (Sonnet for routines) | Editorial verification, script quality, storytelling, final production supervision |
Claude may directly produce important videos when capacity permits. No subscriptions, API credits or new services without approval. One consolidated daily research run replaces three separate runs.

## 10. Trial and review
14-day trial 3–16 Dec 2026 inclusive; review on 17 Dec: `ops/TRIAL_2026-12-03_EVALUATION.md`. Use real analytics only; never assume video beats static.

## 11. Implementation record (2 Dec 2026)
See `ops/OWNER_ACTIONS.md` for what still needs the founder, and the session report of 2 Dec 2026 for task IDs and test evidence.
