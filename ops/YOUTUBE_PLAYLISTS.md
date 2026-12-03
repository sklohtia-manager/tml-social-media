# YouTube playlist register (Two Market Ledger channel, https://www.youtube.com/@TwoMarketLedger, channel ID `UCP8tSrTIHsV9sGeuXlkJe2Q`)

**Canonical register for every agent** (Claude Cloud routines, Windows Claude Code, Mac Claude Code, OpenCode), read from `main`. The data lives in `ops/youtube_playlists.json`; the master table below is generated from it (`python3 tools/playlists.py render`). `python3 tools/playlists.py check` fails if they differ.

## Rules (founder, 3 Dec 2026)
1. **Mandatory validation.** `python3 tools/playlists.py check` must pass before any new video production or publishing task. `tools/prodqueue.py` enforces it: `claim` and the `approved`, `published` and `manual_pending` updates refuse to run if the register is missing or inconsistent, or if the output's manifest names a playlist that is not in the register. Agents working outside the queue (Mac Media Studio, OpenCode) run `check` themselves first.
2. **Use the exact verified name.** Upload packages (`upload-<contentId>.md`), manifests (`"playlist"`), YouTube titles and descriptions where a series or playlist is named, and publishing inventories (`tools/upload_register.py`) use the exact register title. Get it with `python3 tools/playlists.py resolve <series>`.
3. **Only VERIFIED entries are active.** NOT VERIFIED entries (`reported`) carry "(playlist ID not yet verified: confirm in YouTube Studio)" in packages and are never used by ID.
4. **Never create a playlist automatically, and never a duplicate.** A NOT VERIFIED playlist may exist privately. If a series has no verified playlist, the package says so and the founder decides.
5. **Preserve everything.** Nothing is deleted, renamed, merged, reordered or changed in visibility, and no video is moved, without the founder's approval. Scheduled videos and publishing schedules are not touched by this register.
6. **No automatic uploading or publishing.** Playlist placement is a manual YouTube Studio step by the founder (the worker's token has `youtube.upload` and `youtube.readonly` only).
7. IDs of **private** playlists are not committed (this repository is public); the entry records the privacy only.

## Verification (3 Dec 2026)
- **Public playlists: verified.** The channel's public playlists page (`/@TwoMarketLedger/playlists`) was read from a Claude Cloud session. The page belongs to the confirmed channel `UCP8tSrTIHsV9sGeuXlkJe2Q`. Three sort orders (newest, oldest, last added) gave the same **20 playlists**. Titles, IDs and video counts are recorded exactly as YouTube serves them. YouTube now issues 13-character playlist IDs, and the links use exactly these IDs.
- **Private and unlisted playlists: NOT verified.** Only the VPS worker's read-only token can list them (WO-12). The 8 NOT VERIFIED entries below were absent from the public page: they may be private or unlisted, not yet created, or planned renames.
- **WO-08 results were not available.** WO-08 is still OPEN, and its listing (if run) is kept on the Mac. No playlist listing was in any repository, Drive or mail.

## Findings (reported, nothing changed)
**Duplicates and overlaps**
- **Tech Update** has two playlists: "Tech Update | AI, Automation & the Future of Work" (`PLHbVmLDRtydA`, 6 videos) and "Tech Update | AI & Future of Work" (`PLImnRXbA829I`, 12 videos). The founder picks one for new episodes (OWNER_ACTIONS E). Until then, packages name both.
- **English financial Shorts** have two playlists: "Financial Awareness & Education Shorts – English" (`PLKXPnIyhdHEI`, 6) and "Financial Literacy Shorts — English" (`PLebIsCMFvKnU`, 5). The **Hindi** pair is the same: `PLHnWCnd1LUUw` (4) and `PLZZSwrrI3HDQ` (4).
- **General finance themes overlap:** "Money, Wealth & Financial Literacy | Understanding Your Money" (`PLLOjnzMOwVTE`), "Financial Education & Market Insights" (`PLCiGJUabIEYs`) and "Financial Literacy & Book Insights – English" (`PLKvCZ1k4ARhc`).

**Naming inconsistencies**
- Three different separators: em dash "—" (e.g. "The Price of Our Choices — Everyday Financial Awareness"), en dash "–" (e.g. "The Price of Our Choices – Hindi | …", "Financial Literacy & Book Insights – English") and "|". Even the two Price of Our Choices playlists differ.
- Language suffix is inconsistent: "— English" and "– English" on some, none on others ("Inflation, Economy & Purchasing Power"). Hindi titles add a Devanagari subtitle.
- Old records use other names: site.js has "AI Skills: Side Income & Your Second Career" (colon), but the channel title is "AI Skills — Side Income & Your Second Career". "Book Summaries", "Tech Update", "Awareness (English/Hindi)", "Inflation and Purchasing Power" and "Financial Education" are not channel titles. The register keeps them as `reportedTitle` only.

**Missing or not yet on the channel (NOT VERIFIED)**
- None of the founder's five names exists publicly:
  - **TML Originals — Documentary Series:** there is no documentary playlist at all.
  - **Digital Safety & AI Scam Awareness:** no existing playlist covers it.
  - **Everyday AI Tools — AI Made Simple:** the existing playlist is "Everyday AI | Practical Tools for Real Life", 13 videos.
  - **Financial Awareness — English:** closest is "Financial Awareness & Education Shorts – English".
  - **Future of Work & AI:** both Tech Update playlists carry "Future of Work".
- **Phone Series**, **Car Series** and **Start Here: Everyday Money Explained** are also not on the public page. Start Here was public on 27 Nov, according to Codex.
- **Series with no verified playlist:** AI and other TML documentaries (no playlist; the Australian flagship documentaries can use "Australian Economy Explained — English" until the founder decides), digital safety, phone, car.

## Series → playlist (what packages use; `resolve <series>`)
| Series | Exact playlist name (verified unless marked) | Playlist ID | Basis |
|---|---|---|---|
| The Price of Our Choices (English) | The Price of Our Choices — Everyday Financial Awareness | PLG3EyUxItGe0 | exact match with the Mac pipeline |
| The Price of Our Choices (Hindi; paused) | The Price of Our Choices – Hindi \| वित्तीय जागरूकता | PLW58xNcGnRvo | exact |
| Everyday AI (Sunday) | Everyday AI \| Practical Tools for Real Life | PLV6xW5lNFWVU | title; the founder's planned "Everyday AI Tools — AI Made Simple" is NOT VERIFIED |
| AI Tech & Updates (Tech Update video) | Tech Update \| AI, Automation & the Future of Work **or** Tech Update \| AI & Future of Work | PLHbVmLDRtydA / PLImnRXbA829I | title; duplicate pair, founder picks |
| Future of Work & AI | the same two Tech Update playlists | PLHbVmLDRtydA / PLImnRXbA829I | title; "Future of Work & AI" itself is NOT VERIFIED |
| AI Career (AI-C) | AI Skills — Side Income & Your Second Career | PLD6Yvukn9XEE | exact (site.js used a colon) |
| Book summaries | Financial Literacy & Book Insights – English | PLKvCZ1k4ARhc | title (no "Book Summaries" playlist) |
| Financial awareness (English) | Financial Awareness & Education Shorts – English | PLKXPnIyhdHEI | title; overlaps "Financial Literacy Shorts — English" |
| Inflation / Australian economy / Living in Australia | Inflation, Economy & Purchasing Power · Australian Economy Explained — English · Living in Australia \| Money, Economy & Future Readiness | PLawYLmEfIf1Y · PLI2w1tABMuXA · PLdVmZ8XSKO10 | title |
| AI and TML documentaries | TML Originals — Documentary Series | — | **NOT VERIFIED** |
| Digital safety and scams | Digital Safety & AI Scam Awareness | — | **NOT VERIFIED** |
| Phone / Car | Phone Series / Car Series | — | **NOT VERIFIED** |

## Refreshing the register (any agent; read-only; commit the result to `main`)
**Public playlists (any session that can reach www.youtube.com):**
```
curl -s -A "Mozilla/5.0" "https://www.youtube.com/@TwoMarketLedger/playlists?view=1&sort=dd" -o playlists.html
python3 tools/playlists.py parse-page playlists.html > listing.json
python3 tools/playlists.py import listing.json --public --by "<agent> via public playlists page" --dry-run
python3 tools/playlists.py import listing.json --public --by "<agent> via public playlists page"
python3 tools/playlists.py check
```
`parse-page` refuses a page from any other channel. With `--public`, playlists missing from the page keep their status, because a public page can't prove that a private playlist doesn't exist.

**Every playlist, including private and unlisted (WO-12, any Claude Code session with the VPS SSH access):**
```
ssh <vps> 'sudo -u tmlsocial git -C /var/lib/tml-social/repo pull --ff-only -q && sudo -u tmlsocial env TMLPUB_SECRETS=/etc/tml-social PYTHONPATH=/var/lib/tml-social/repo/worker python3 -B -m tmlpub.cli playlists' > youtube-playlists.json
python3 tools/playlists.py import youtube-playlists.json --by "Claude Code (<device>) via VPS listing"
python3 tools/playlists.py check
```
This is a complete listing, so register titles missing from it become `not_found`. Keep the listing files out of Git.

**Founder, from YouTube Studio:** `python3 tools/playlists.py record <key> --url "<playlist link>" --title "<exact title>" --by founder`, or paste the links to a Claude session.

## Master table
<!-- register:start (generated by tools/playlists.py render; edit ops/youtube_playlists.json) -->
| Series (mapping) | Exact YouTube playlist name | Playlist ID | URL | Status | Videos | Key | Notes |
|---|---|---|---|---|---|---|---|
| everydayai (title) | Everyday AI \| Practical Tools for Real Life | PLV6xW5lNFWVU | https://www.youtube.com/playlist?list=PLV6xW5lNFWVU | VERIFIED 2026-12-03 (public) | 13 | `everyday-ai` | Everyday AI series (Windows Claude Code). The founder's intended name 'Everyday AI Tools — AI Made Simple' is not on the channel yet (entry everyday-ai-tools-planned); until the founder renames this playlist in Studio, packages use this verified title. Never create a second Everyday AI playlist. |
| techvideo, future-of-work (title) | Tech Update \| AI, Automation & the Future of Work | PLHbVmLDRtydA | https://www.youtube.com/playlist?list=PLHbVmLDRtydA | VERIFIED 2026-12-03 (public) | 6 | `tech-update-automation` | DUPLICATE PAIR with tech-update-future-of-work (both Tech Update; 6 vs 12 videos). Founder chooses which one new episodes use (OWNER_ACTIONS E); packages name both until then. Nothing merged, renamed or moved. |
| techvideo, future-of-work (title) | Tech Update \| AI & Future of Work | PLImnRXbA829I | https://www.youtube.com/playlist?list=PLImnRXbA829I | VERIFIED 2026-12-03 (public) | 12 | `tech-update-future-of-work` | DUPLICATE PAIR with tech-update-automation. See that entry. |
| ai-career (exact) | AI Skills — Side Income & Your Second Career | PLD6Yvukn9XEE | https://www.youtube.com/playlist?list=PLD6Yvukn9XEE | VERIFIED 2026-12-03 (public) | 16 | `ai-skills` | AI Career (AI-C) episodes. site.js writes it with a colon; the channel uses an em dash: use the channel title. Scheduled AI-C uploads are not touched. |
| price-of-our-choices (exact) | The Price of Our Choices — Everyday Financial Awareness | PLG3EyUxItGe0 | https://www.youtube.com/playlist?list=PLG3EyUxItGe0 | VERIFIED 2026-12-03 (public) | 4 | `price-of-our-choices-en` | Preserved. New Price of Our Choices documentaries use this English playlist (founder, 3 Dec). |
| price-of-our-choices-hi (exact) | The Price of Our Choices – Hindi \| वित्तीय जागरूकता | PLW58xNcGnRvo | https://www.youtube.com/playlist?list=PLW58xNcGnRvo | VERIFIED 2026-12-03 (public) | 3 | `price-of-our-choices-hi` | Preserved. Hindi production paused. Note the en dash (–) here vs em dash (—) in the English title. |
| book-summaries (title) | Financial Literacy & Book Insights – English | PLKvCZ1k4ARhc | https://www.youtube.com/playlist?list=PLKvCZ1k4ARhc | VERIFIED 2026-12-03 (public) | 12 | `book-insights-en` | Book summaries (site.js 'Book Summaries'). No playlist titled 'Book Summaries' exists publicly. |
| book-summaries-hi (title) | Financial Literacy & Book Insights – Hindi \| वित्तीय शिक्षा | PLJ0KbWdueKJo | https://www.youtube.com/playlist?list=PLJ0KbWdueKJo | VERIFIED 2026-12-03 (public) | 2 | `book-insights-hi` | Hindi pair of book-insights-en. Hindi production paused. |
| financial-awareness (title) | Financial Awareness & Education Shorts – English | PLKXPnIyhdHEI | https://www.youtube.com/playlist?list=PLKXPnIyhdHEI | VERIFIED 2026-12-03 (public) | 6 | `fin-awareness-shorts-en` | Closest existing playlist to the founder's 'Financial Awareness — English' (entry financial-awareness-en-planned). OVERLAPS fin-literacy-shorts-en. |
| financial-awareness-hi (title) | Financial Awareness & Education Shorts – Hindi \| वित्तीय जागरूकता | PLHnWCnd1LUUw | https://www.youtube.com/playlist?list=PLHnWCnd1LUUw | VERIFIED 2026-12-03 (public) | 4 | `fin-awareness-shorts-hi` | Hindi pair. OVERLAPS fin-literacy-shorts-hi. Hindi production paused. |
| inflation (title) | Inflation, Economy & Purchasing Power | PLawYLmEfIf1Y | https://www.youtube.com/playlist?list=PLawYLmEfIf1Y | VERIFIED 2026-12-03 (public) | 4 | `inflation` | Preserved. |
| australian-economy (title) | Australian Economy Explained — English | PLI2w1tABMuXA | https://www.youtube.com/playlist?list=PLI2w1tABMuXA | VERIFIED 2026-12-03 (public) | 1 | `australian-economy-en` | Australian flagship documentaries until a documentary playlist exists (founder to confirm). |
| living-in-australia (title) | Living in Australia \| Money, Economy & Future Readiness | PLdVmZ8XSKO10 | https://www.youtube.com/playlist?list=PLdVmZ8XSKO10 | VERIFIED 2026-12-03 (public) | 3 | `living-in-australia` | Preserved. |
| — | Financial Literacy Shorts — English | PLebIsCMFvKnU | https://www.youtube.com/playlist?list=PLebIsCMFvKnU | VERIFIED 2026-12-03 (public) | 5 | `fin-literacy-shorts-en` | OVERLAPS fin-awareness-shorts-en (both English financial Shorts). Founder to say which one new Shorts use. |
| — | Financial Literacy Shorts — Hindi | PLZZSwrrI3HDQ | https://www.youtube.com/playlist?list=PLZZSwrrI3HDQ | VERIFIED 2026-12-03 (public) | 4 | `fin-literacy-shorts-hi` | OVERLAPS fin-awareness-shorts-hi. |
| — | Money, Wealth & Financial Literacy \| Understanding Your Money | PLLOjnzMOwVTE | https://www.youtube.com/playlist?list=PLLOjnzMOwVTE | VERIFIED 2026-12-03 (public) | 4 | `money-wealth` | Overlaps in theme with fin-education-market and book-insights-en. |
| — | Financial Education & Market Insights | PLCiGJUabIEYs | https://www.youtube.com/playlist?list=PLCiGJUabIEYs | VERIFIED 2026-12-03 (public) | 2 | `fin-education-market` | Overlaps in theme with money-wealth. |
| — | Self-Improvement & Personal Growth \| Build a Better Future | PLRzqNFSa6kNQ | https://www.youtube.com/playlist?list=PLRzqNFSa6kNQ | VERIFIED 2026-12-03 (public) | 3 | `self-improvement` | Preserved. |
| — | Skill Building & Lifelong Learning \| Prepare for the Future | PLLs7h1wh6Ges | https://www.youtube.com/playlist?list=PLLs7h1wh6Ges | VERIFIED 2026-12-03 (public) | 4 | `skill-building` | Preserved. |
| — | Productivity & Time Management \| Work Smarter, Live Better | PLM-4lVV5n0RA | https://www.youtube.com/playlist?list=PLM-4lVV5n0RA | VERIFIED 2026-12-03 (public) | 6 | `productivity` | Preserved. |
| documentary (founder) | TML Originals — Documentary Series | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `tml-originals-planned` | No documentary playlist exists publicly. Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| digital-safety (founder) | Digital Safety & AI Scam Awareness | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `digital-safety-planned` | No existing playlist covers it. Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| phone (founder) | Phone Series | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `phone` | Founder asked to preserve it. Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| car (founder) | Car Series | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `car` | Founder asked to preserve it. Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| start-here (founder) | Start Here: Everyday Money Explained | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `start-here` | Was public on 27 Nov (Codex). Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| — | Financial Awareness — English | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `financial-awareness-en-planned` | Probably the planned rename of 'Financial Awareness & Education Shorts – English'. Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| — | Everyday AI Tools — AI Made Simple | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `everyday-ai-tools-planned` | Probably the planned rename of 'Everyday AI \| Practical Tools for Real Life' (13 videos). Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
| — | Future of Work & AI | — | — | NOT VERIFIED: not on the public channel (2026-12-03) |  | `future-of-work-planned` | Both Tech Update playlists carry 'Future of Work' in their titles; may be a planned rename of one of them. Not on the channel's public playlists page on 3 Dec 2026: may be private or unlisted, not yet created, or the founder's planned rename of an existing playlist. Not active. Never create it automatically. |
<!-- register:end -->

## Why playlist placement is manual
The worker's token has `youtube.upload` and `youtube.readonly` only. Adding a video to a playlist needs `youtube` or `youtube.force-ssl`, which would mean re-authorising. So placement is done in YouTube Studio after upload, from the manual package. Re-authorising for a wider scope is optional and not planned.
