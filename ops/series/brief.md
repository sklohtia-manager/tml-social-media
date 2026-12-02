# TML Daily Brief: 6:30 PM (run 4:30 PM; strategy v3.0, effective 3 Dec 2026)

**The only routine daily edition** (founder decision 2 Dec 2026). Replaces The Ledger Morning (9:30 AM), Tech Update Daily (1:00 PM), The Ledger Evening Recap (7:30 PM) and the 3:15 PM education edition (all retired 3 Dec 2026). No additional static posts. Governing files: `ops/MEDIA_STRATEGY_V3.md`, then `ops/PUBLISHING_POLICY.md` v3.1 (evidence, ladder, language, compliance) and `ops/RUNBOOK.md` (procedure, with `series = brief`). Channels: Instagram, Facebook, X only (Buffer).

## Timeline of one run
- **4:30 PM, research:** developments from the previous 24 hours, including international news that happened overnight in Australia. Read the shared research record first. Run the Lapaas Tech check (below). Look at what the last two Daily Briefs and recent videos covered (Buffer `list_posts`, 14 days), so nothing is repeated.
- **From about 5:00 PM, verification and production:** verify each candidate (event date and publication date), choose the stories, write the captions, choose the cards, lint once, schedule.
- **6:30 PM, publish:** `customScheduled` for 18:30 today. Between 18:30 and 19:15 use `shareNow`. After 19:15 tier A/B news is not published late; a tier C/D late edition is allowed.

## Research budget (one consolidated run replaces three)
At most **10 page fetches and 4 web searches**. No parallel agents, no deep research. One bounded retry per failed operation. A blocked source is recorded `blocked` and never retried in the same run.

## Lapaas Tech discovery step (`ops/LAPAAS_MONITORING.md`)
1. Read `content/research/lapaas-register.json` from the fresh clone (refreshed daily at 3:52 PM by the Lapaas collector, `ops/LAPAAS_MONITORING.md`). Use it only if `lastRefresh` is within 26 hours, and only videos published within 30 hours; otherwise record "Lapaas leads stale/unavailable" and carry on. Don't fetch the feed with WebFetch (YouTube's robots rules refuse it). Transcripts are not available: work from titles, descriptions and chapters, and verify every lead independently. Never invent a video, a title or a transcript.
2. For each new video relevant to TML topics: note the video ID, title, URL and published date, plus any description or chapter leads. Find the **original** announcement or reporting behind each lead and verify it independently (counts toward the fetch budget). Only verified items may be used, written in our own English words. Lapaas is a lead source, never the evidence.
3. If a published story came from a Lapaas lead, add "Story lead: Lapaas Tech (YouTube)" to the Facebook source line when the contribution was meaningful. Never copy its script, footage, thumbnails, graphics, voice, music, opinions or presentation.

## Choosing the stories
- **Normally 3–5 stories**; publish fewer rather than pad with old or irrelevant news. One story is a valid edition. If nothing fresh verifies, go down the `PUBLISHING_POLICY.md` §2 ladder (B dated, C weekly, D labelled Education). Never hold for lack of news.
- Suggested order (not every slot every day; relevance first): (1) Australian economic or household development; (2) important international development; (3) India-related development when relevant; (4) **one major technology development** (the daily tech slot now lives here); (5) practical context on why it matters.
- Prioritise effects on households, businesses, jobs, productivity, education and cost of living. Positive and negative stories both. Separate confirmed effects from possible effects; never invent a local link.
- Each story carries its event date and its publication date. **Never infer an event date** the source doesn't state: write "<publisher> reported on <publication date>" instead. Only tier A says new, latest or today.
- Money: AUD and USD where appropriate; millions and billions, never lakh or crore; name the original currency; a conversion is verified and labelled "our calculation".
- Technology stories answer the five audience questions in `ops/MEDIA_STRATEGY_V3.md` §4 in plain language.

## Format per channel (adapted, never identical)
- **Labels:** first line `TML DAILY BRIEF | <content label>` (News, Markets, Global Economy, Technology, Energy, Education, Insights). Hashtags include `#TwoMarketLedger #TMLDailyBrief`.
- **Instagram:** a carousel of 1–5 TML Daily Brief cards (`card-brief-<topic><variant>-feed.jpg`), one per story in story order, each the topic that accurately describes that story, with no topic repeated within the carousel. Caption: hook line, numbered stories (1–2 lines each, dated, attributed), a short "why it matters" line, sources named (no links), 5–8 hashtags.
- **Facebook:** 150–300 words (count in code): headline sentence, numbered stories with dates and attribution, "Why it matters", source lines with links, 3–5 hashtags. Lead card image.
- **X:** preferred: a thread through `metadata.twitter.thread` (first post ≤ 280 characters lists the stories; one reply per story with its source link, each ≤ 280 counting the real link length, checked in code). If thread creation fails once, fall back to a single post ≤ 280 characters. Lead card `-x.jpg` on the first post: put the image in **both** the top-level `assets` and `metadata.twitter.thread[0].assets` (the 2 Dec dry run saved a thread whose first post had no image when only the top-level asset was set); confirm with `get_post` that the first post carries the image, otherwise recreate once as a single post with the image.
- **Video first when available:** if an owner-approved news video for today exists with a public, directly downloadable file URL and a content ID (none exists yet), post it as an Instagram Reel, a Facebook Reel and an X native video with `Ref: <contentId>` instead of the cards. Otherwise use the cards. Never render or upload a video in this run.
- Alt text: "Two Market Ledger TML Daily Brief card: <topic title>." The variant (forest, `-v2` charcoal, `-v3` warm) is the one not used for longest; no topic+variant reused within 7 days.
- Optional closing line "Learn. Understand. Stay Informed."; no automatic disclaimer (§6A). A specific note only where warranted (hypothetical example, our calculation, attributed forecast, tax/super/loan content).

## Dry runs (lesson of 2 Dec 2026)
A `MODE: DRY RUN` instruction sent as the extra text of a manual "run now" arrives as a **second turn after** the scheduled prompt, so the first turn runs live. On 2 Dec this published an unplanned education edition at 7:22 PM. A test therefore uses a first-line flag **inside the routine prompt itself**: temporarily make the prompt's first line exactly `DRYRUN=1`, run it, then remove the line. Never rely on run-now text alone.

## Duplicates and verification
A Daily Brief already exists on a channel if a post is scheduled or sent within 45 minutes of 18:30 today or carries `TML DAILY BRIEF` today (ignore `TEST DRAFT`). Then create nothing on that channel. Leftover drafts of today's edition are converted or deleted. `get_post` every post (status `scheduled` or `sent`, no error); one bounded recovery.

## Daily operational report (inherits the former Evening report; one short message)
After verifying its own posts: (1) today's Daily Brief per channel with status and IDs, (2) failed, missed or delayed posts; (3) video status on Mon/Wed/Fri/Sun: read `production/claims/` in the fresh clone (state per platform with confirmed links) and Buffer history; anything else is "not confirmed" (never guess; the Mac, Windows, YouTube Studio and TikTok are unknown unless recorded); (4) Lapaas feed access (ok/blocked) and how many leads were used; (5) needs your attention (genuine items only, otherwise "Nothing needs you today."); (6) run start and end time (for the trial's production-time record). Under about 15 lines. **Sundays:** add the weekly performance report from `ops/series/evening.md` (real Buffer metrics only; unavailable metrics marked unavailable), split by format (static vs video) and by platform.

## Log
One row per date in the series log (`claude/ledger-daily/log.md` if the Projects tool exists; otherwise the Buffer history is the record): outcome, tier, stories (headline, category, event date, publication date, source), Lapaas leads used, cards, post IDs and statuses, run duration.
