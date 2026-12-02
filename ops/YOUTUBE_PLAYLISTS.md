# YouTube playlist register (Two Market Ledger channel, https://www.youtube.com/@TwoMarketLedger)

**Rule:** use existing playlists; never create a duplicate. A playlist is used by ID only after its ID is recorded here from a verified source (YouTube Studio, or `python3 -m tmlpub.cli playlists` on the VPS, which lists the confirmed channel's playlists with the existing read-only token).

## What the records show (checked 2 Dec 2026)
| Source | Finding |
|---|---|
| `tml-social-media` (all files) | No playlist IDs or names recorded. |
| Private repo `two-market-ledger` (main and `claude/public-site-release-2026-12-01`) | `web/public/site.js` lists the channel's series: Awareness (English), Awareness (Hindi), **Tech Update**, AI Skills: Side Income & Your Second Career, Book Summaries, Phone Series, Car Series. `YOUTUBE.playlists` is empty: "filled after each playlist is verified". |
| Issue #17 (Codex, 27–28 Nov) | Codex's public reconciliation found **nine playlists** on the channel; one is named "Start Here: Everyday Money Explained". The other names and all IDs were not recorded. Playlist URLs are listed as "unverified" (30 Nov). |
| Upload records (`queue/manual/`, `content/history.json`) | No playlist placement recorded for TML-YT-001/002 or the English wages episode (`dldwN1ELwIE`). |
| Live check from cloud sessions | Not possible: `www.youtube.com` is blocked by the cloud network policy. |

## Owner information (3 Dec 2026)
The owner's screenshots show **18 distinct playlists**, including **two overlapping Tech Update playlists**; The Price of Our Choices has an English and a Hindi playlist (new documentaries use the English one). Record every playlist from the listing; recommend a consolidated structure; delete nothing, move nothing, change no visibility without approval. Until the owner chooses between the two Tech Update playlists, upload packages name both and the owner picks at upload.

## Register
| Series | Playlist name | Playlist ID / URL | Verified | Notes |
|---|---|---|---|---|
| Tech Update | Tech Update (name from site.js) | **unknown** | no | **Blocker**: ID not recorded anywhere. Use this playlist only; do not create another |
| Everyday AI | none known | — | — | New series approved 2 Dec 2026. Create once in Studio when Episode 1 publishes **only if** the playlist list shows no Everyday AI playlist |
| Start Here | Start Here: Everyday Money Explained | unknown | name only (Codex, 27 Nov) | |

## Request to Claude Code (posted on issue #17, 3 Dec 2026)
Claude Code on the VPS (the worker's repository checkout pulls `main` automatically; nothing is installed or restarted):
```
sudo -u tmlsocial git -C /var/lib/tml-social/repo pull --ff-only --quiet
sudo -u tmlsocial env TMLPUB_SECRETS=/etc/tml-social PYTHONPATH=/var/lib/tml-social/repo/worker \
  python3 -B -m tmlpub.cli playlists
```
Read-only (`playlists.list`, mine=true, `youtube.readonly`); it first checks the token belongs to the confirmed TML channel. Then record **every** playlist's title, ID and URL in the register table above (mark the Tech Update row Verified = yes, with the date), commit and push. Create nothing, change nothing on YouTube.

## How to fill it (either is enough)
1. **Founder, 1 minute:** YouTube Studio → Content → Playlists → open "Tech Update" → copy the link (`https://www.youtube.com/playlist?list=PL…`) and send it, or paste it into this table.
2. **Claude Code on the VPS:** update the worker checkout to this commit, then run `sudo -u tml-social python3 -m tmlpub.cli playlists` (read-only; no uploads, no changes) and record every playlist's title and URL here.

## Why playlist placement is manual
The worker's token has `youtube.upload` and `youtube.readonly` only. Adding a video to a playlist needs `youtube` or `youtube.force-ssl`, which would mean re-authorising. So placement is done in YouTube Studio after upload, from the manual package. Re-authorising for a wider scope is optional and not planned.
