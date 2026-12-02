# Lapaas Tech monitoring (permanent technology news discovery source; founder approval 2 Dec 2026)

**Verification status:** channel ID, feed URL and transcript availability are **not yet verified live**. Every cloud environment that has tried so far blocks `www.youtube.com`, and web search returned nothing for the channel ID. The first run after the founder allows `www.youtube.com` in the "Two Market Ledger" environment verifies them (the monitor prints the feed's channel title; it must read "Lapaas Tech"). Until then the source is configured but unused, and nothing is relied on.

- **Channel:** https://www.youtube.com/@lapaastech, channel ID `UCfhDCkEAONCjFI_cNzacAmw` (Hindi and mixed Hindi-English technology coverage the founder follows).
- **Associated business news site:** https://lapaasvoice.com/
- **Role:** discovery and research only. Not our news provider and never the evidence for a claim.

## Method (low cost, permitted access only; founder decisions 2 Dec 2026)
1. **Channel verification from the original URL.** `tools/lapaas_monitor.py` opens https://youtube.com/@lapaastech (then www.youtube.com), reads the canonical channel ID on that page, fetches the public feed for that ID and requires the feed's channel title to match the page title. Only then is the ID stored as `channel.verifiedChannelId` (with the feed URL, method, time and whether it matches the founder-supplied `UCfhDCkEAONCjFI_cNzacAmw`) in `content/research/lapaas-register.json`. **An unverified ID is never used**: until verification succeeds, no feed is read.
2. **Daily collection, weekends included (lightweight).** The package routine ("TML Tech Update package + daily Lapaas refresh") runs every day at 10:37 AM Melbourne in the "Two Market Ledger" environment. On Tue, Thu, Sat and Sun it is a light run: it only runs `python3 tools/lapaas_monitor.py --update-register --hours 72`, commits the register and pushes it to `main` (no research, writing or publishing). On Mon, Wed and Fri the full package run does the same refresh. (A separate collector routine was tried on 3 Dec but could not push to the repository, so it was removed.)
3. **Register fields:** `channel` (verification record), `lastAttempt`, `lastRefresh` (only set when the feed was actually read), `access`, `error`, and up to 60 `videos` (videoId, title, url, published, updated, public description, chapters, views, `collectedAt`, `leadsUsed`).
4. **Freshness rule for the Daily Brief (4:30 PM):** it clones the repository fresh and uses Lapaas leads only if `lastRefresh` is within the last 26 hours, and only videos published in the last 30 hours. Otherwise it records "Lapaas leads stale/unavailable" and continues without them. Leads are never used from an old register.
5. **Transcripts:** use only where an authorised, supported route exists; **none is configured** (the YouTube Data API's caption download works only for the channel owner's own videos; no unofficial transcript endpoints or scrapers). **This never blocks technology news production:** editors use titles, descriptions and chapters as leads and verify every story against independent primary sources. Never fabricate a transcript or describe a video as watched.
6. **From lead to story:** identify the original announcement or reporting behind each lead, verify it, write original English TML content, and add the story headline to that video's `leadsUsed`. Hindi and Hinglish terms are translated into plain English.
7. **Attribution:** where the lead was meaningful, the Facebook source line says "Story lead: Lapaas Tech (YouTube)". Never copy scripts, footage, graphics, thumbnails, voice, music, opinions or presentation. lapaasvoice.com may be read as a lead source under the same rules, never as sole evidence.

## Test results (2 Dec 2026, interactive cloud session)
| Test | Result |
|---|---|
| Feed URL via Python (`tools/lapaas_monitor.py`) | **Blocked**: the session's network policy refused `www.youtube.com` (proxy 403). Exit 4, recorded as blocked; no workaround attempted. |
| Feed URL via WebFetch | **Blocked**: `www.youtube.com` not resolvable in this session (same network policy). |
| lapaasvoice.com | **Blocked** (proxy 403). |
| Parser | Passed on a synthetic Atom fixture in YouTube's format (`tools/tests/test_lapaas_monitor.py`): IDs, titles, URLs, dates, chapters, views, 48 h window, register de-duplication, blocked-feed handling. Not a substitute for a live test. |
| Scheduled run, TML Daily Brief (2 Dec, 19:21) | **Blocked**: Python got proxy 403; WebFetch refused the feed with `robots_disallowed`. No leads used, nothing fabricated. |
| Scheduled run, Tech Update package (2 Dec, 19:22) | **Blocked**: proxy 403 (environment "Two Market Ledger"). |
| Scheduled run, Tech Update package test (2 Dec, 19:43) | **Blocked** again; the same run also could not reach news or official sources, so it wrote a "blocked" test record instead of padding (`production/test/PKG-techvideo-20261204/`). Repository push to `main` from the routine: **works** (commit 305ea83). |

Note on WebFetch: YouTube's robots rules disallow the feed path for that fetcher, so WebFetch is not a usable route even with the host allowed; the Python monitor (direct HTTP to the documented feed) is the route once `www.youtube.com` is allowed.

**To unblock permanently:** allow `youtube.com`, `www.youtube.com` and `lapaasvoice.com` in the cloud environment's network settings (environment menu → Edit → Network access → Allowed domains, keeping "Allow package managers" ticked). No cost.
