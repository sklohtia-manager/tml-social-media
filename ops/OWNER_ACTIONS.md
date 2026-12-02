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

## Strategy v3.0 (added 2 Dec 2026)
A. **Allow `www.youtube.com`** (and optionally `lapaasvoice.com`) in the cloud environment's network settings so the Lapaas Tech feed can be read (environment menu → Edit → Network access → Allowed domains; keep "Allow package managers" ticked). No cost. Until then Lapaas monitoring records "blocked".
B. **Confirm the existing TML Tech Update YouTube playlist** (name or ID), so videos go into it and no duplicate is created.
C. **Production machine:** confirm who renders the Mon/Wed/Fri Tech Update videos (Codex Media Studio or OpenCode on the Mac/Windows laptop) and that it reads `ops/MEDIA_STRATEGY_V3.md` and `ops/series/techvideo.md`. The cloud routine delivers the script package at 10:37 AM on those days.
D. **Video distribution route (decision):** Instagram/Facebook Reels and X video through Buffer need a public file URL at publish time, but policy keeps unpublished videos out of the public repository. Choose: (1) manual upload from the package (current default), (2) commit the approved final file at release time, or (3) another free host you approve. YouTube public activation via the VPS worker also still needs your approval after the private test.
E. **3:15 PM education edition:** kept daily and unchanged. Say if you want it reduced in line with "fewer repetitive daily posts".
F. **Everyday AI:** confirm the weekly slot (proposed Sunday 7:30 PM) and the production owner.
