# Owner action list (only genuine outstanding decisions)

Updated 27 Nov 2026. Items are removed when done. Completed items are not repeated: YouTube sign-in, channel confirmation, the dry-run worker install, the 6:30 PM Hindi slot, the YouTube token transfer to the VPS (health check: channel match, 27 Nov), the server location (Singapore), the legal-page wording (final, publishable in PR #47) and the business mailbox contact@twomarketledger.com (created, DNS configured by the owner, and tested both ways on 27 Nov) are all done.

## Google verification (legal pages, Option B)
1. **Root SSH key `shadi-codex-windows-20261021`:** confirm it's yours, or have it removed. Optional: approve key-only SSH login.
2. **Approve Claude Code's Option B runbook** (#49), then the deployment.
3. **After the three pages are live** (and from about 5 AM on 28 Nov), follow the Google branding steps in `ops/google/GOOGLE_VERIFICATION_AND_SEO.md` §5 (PR #47) and submit verification.

## YouTube
4. **Review Codex's private test video** (`TML-TEST-20261128-01`, when posted on #17), then approve the single private upload test.
5. **After the test passes:** approve or change the English and Hindi publishing workflow (`ops/VIDEO_PUBLISHING_WORKFLOW_PROPOSAL.md`). Public automatic publishing stays off until then.

## Content decisions (each item individually)
6. **Articles:**
    - batch 1 (8, PDF of 27 Nov);
    - batch 2 (3: global financial crisis, emergency buffer, reading an official release);
    - batch 3 (3: Federal Reserve dual mandate, why Australia targets 2–3% inflation, how unemployment is measured).
7. **Evergreen Ready posts:** E01–E07.
8. **Nvidia correction** (separate PDF): approve, change, delete or leave. Edits to native posts are made by you in Meta Business Suite.

## Records
9. **Links for published videos not yet recorded:** TML-YT-001 (all platforms), TML-YT-002 on YouTube and TikTok. This is needed so they can never be reposted.

_Optional, no deadline:_ exception-email alerts from the VPS (the privacy wording already matches today's behaviour, so this isn't needed for Google).

## Strategy v3.0 (updated 3 Dec 2026; genuine open blockers only)
A. **Research domains in the "Two Market Ledger" cloud environment** (you are adding these). Full list, one per line under Network access → Allowed domains, "Allow package managers" ticked: `youtube.com`, `www.youtube.com`, `lapaasvoice.com`, `openai.com`, `help.openai.com`, `www.abc.net.au`, `www.bbc.com`, `www.cnbc.com`, `www.reuters.com`, `apnews.com`, `www.aljazeera.com`, `www.livemint.com`, `economictimes.indiatimes.com`, `www.sbs.com.au`. Until then: the Lapaas channel stays unverified and unused, and Friday's package cannot verify news (it will say so rather than pad).
B. **Playlists (verified 3 Dec 2026, 20 public playlists with IDs; `ops/YOUTUBE_PLAYLISTS.md`):** your five new names are **not on the channel yet**, and neither are Phone Series, Car Series or Start Here. If they are private, WO-12 (VPS listing) records them. If you are renaming existing playlists, the closest are:
   - "Everyday AI | Practical Tools for Real Life" → Everyday AI Tools — AI Made Simple;
   - "Financial Awareness & Education Shorts – English" → Financial Awareness — English;
   - either Tech Update playlist → Future of Work & AI.

   After you rename or create anything in Studio, any Claude session refreshes the register. Until then, packages use the verified current names (Everyday AI Ep 1 → "Everyday AI | Practical Tools for Real Life").
C. **Release-day production:** Claude Code on the Mac renders Friday's Tech Update (package from 10:37 AM Fri) and Sunday's Everyday AI Ep 1 (package ready; first complete `verification-openai.md` from official OpenAI pages). Each finished video needs your approval of the exact file and a manual upload from its `upload-<contentId>.md`.
D. **Holiday publishing route, decide before 19 Dec:** video uploads are manual today. Either schedule every approved holiday video in YouTube Studio before 19 Dec, or approve the VPS worker's private test and then scheduled public YouTube uploads. Without one of these, videos stop after 20 Dec (the Daily Brief continues automatically). See `production/plans/2026-12_ACCELERATED_PLAN.md` §7.
E. **Playlist consolidation (your decision; nothing is changed until then):**
   - which Tech Update playlist new episodes use: "Tech Update | AI, Automation & the Future of Work" (6 videos) or "Tech Update | AI & Future of Work" (12);
   - which of the overlapping English (and Hindi) financial Shorts playlists new Shorts use;
   - whether to standardise the title separators (— / – / |).

   Duplicates and inconsistencies are listed in `ops/YOUTUBE_PLAYLISTS.md` → Findings.
