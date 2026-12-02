# Lapaas Tech monitoring (permanent discovery source; strategy v3.0, 2 Dec 2026)

- **Channel:** https://www.youtube.com/@lapaastech, channel ID `UCfhDCkEAONCjFI_cNzacAmw` (Hindi and mixed Hindi-English technology coverage the founder follows).
- **Associated business news site:** https://lapaasvoice.com/
- **Role:** discovery and research only. Not our news provider and never the evidence for a claim.

## Method (low cost, permitted access only)
1. **Feed:** the public channel feed `https://www.youtube.com/feeds/videos.xml?channel_id=UCfhDCkEAONCjFI_cNzacAmw`, read by `tools/lapaas_monitor.py` (Python standard library; no API key, no watch-page scraping). It returns the latest videos (normally about 15) with video ID, title, URL, publication and update dates, the public description, chapter timestamps found in the description, and the public view count.
2. **Window:** Daily Brief 30 h, Tech Update package 72 h. Already-registered video IDs are skipped (`content/research/lapaas-register.json`, updated by interactive sessions because scheduled runs cannot push to GitHub; routines also skip leads already used in Buffer history).
3. **Understanding the content:** use the title, description and chapters. Hindi and Hinglish technology terms are translated into plain English; product and company names are kept exactly.
4. **Transcripts:** use only where an authorised, supported route exists. **None is configured.** The YouTube Data API's caption download works only for videos the API user owns, and we will not use unofficial transcript endpoints or scrapers. So: no transcript. Never fabricate one, never summarise a video as if watched, never claim to have watched an inaccessible video.
5. **From lead to story:** identify the original reporting or announcement behind each lead (company release, regulator, research paper, credible outlet), verify it against authoritative sources, write original English TML content, record it in the research record with "lead: Lapaas Tech <videoId>", and check Buffer history so it isn't covered twice.
6. **Attribution:** where the lead was meaningful, the Facebook source line says "Story lead: Lapaas Tech (YouTube)". Never copy scripts, footage, graphics, thumbnails, voice, music, personal opinions or editorial presentation.
7. **lapaasvoice.com:** may be read as a lead source (same rules) when reachable; never as sole evidence.

## Test results (2 Dec 2026, interactive cloud session)
| Test | Result |
|---|---|
| Feed URL via Python (`tools/lapaas_monitor.py`) | **Blocked**: the session's network policy refused `www.youtube.com` (proxy 403). Exit 4, recorded as blocked; no workaround attempted. |
| Feed URL via WebFetch | **Blocked**: `www.youtube.com` not resolvable in this session (same network policy). |
| lapaasvoice.com | **Blocked** (proxy 403). |
| Parser | Passed on a synthetic Atom fixture in YouTube's format (`tools/tests/test_lapaas_monitor.py`): IDs, titles, URLs, dates, chapters, views, 48 h window, register de-duplication, blocked-feed handling. Not a substitute for a live test. |
| Scheduled run, TML Daily Brief (2 Dec, 19:21) | **Blocked**: Python got proxy 403; WebFetch refused the feed with `robots_disallowed`. No leads used, nothing fabricated. |
| Scheduled run, Tech Update package (2 Dec, 19:22) | **Blocked**: proxy 403 (environment "Two Market Ledger"). |

Note on WebFetch: YouTube's robots rules disallow the feed path for that fetcher, so WebFetch is not a usable route even with the host allowed; the Python monitor (direct HTTP to the documented feed) is the route once `www.youtube.com` is allowed.

**To unblock permanently:** allow `www.youtube.com` (and optionally `lapaasvoice.com`) in the cloud environment's network settings (environment menu → Edit → Network access → Allowed domains, keeping "Allow package managers" ticked). No cost.
