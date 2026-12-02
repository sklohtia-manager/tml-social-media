# 14-day trial: strategy v3.0 (3–16 Dec 2026 inclusive; review 17 Dec 2026)

## Question
Which formats and publishing frequencies should continue? Compare: **static graphics vs video**; **evening 6:30 PM Daily Brief vs the historical 9:30 AM / 1:00 PM / 7:30 PM editions**; **each platform on its own** (Instagram, Facebook, X, YouTube, TikTok). Never assume video wins; use real account analytics only.

## Metrics (per post and per platform; "unavailable (reason)" when not returned; never estimated)
Views/impressions, reach, average watch duration, audience retention, completion rate, shares/reposts, saves, comments, reactions, new followers and subscribers, link clicks; production time (run start/end from the routine reports; render time from the production machine if reported); AI usage and cost where measurable (Claude usage is not visible to the routines: unavailable unless the founder supplies it from the usage page).

## Sources
- Buffer: `get_aggregated_post_metrics` and `list_posts` with `includeMetrics` (free plan: data within the last 31 days, so 17 Dec still covers everything since the account opened on 25 Nov).
- YouTube: VPS worker report or YouTube Studio figures supplied by the founder. TikTok: founder-supplied. Otherwise unavailable.

## Baseline before the trial (Buffer, 25 Nov 00:00 – 2 Dec 19:00 AEDT, read 2 Dec 2026 19:15)
| Channel | Posts | Views / impressions | Reach | Reactions | Comments | Shares | Saves | Follows | Other |
|---|---|---|---|---|---|---|---|---|---|
| Instagram | 32 | 72 views | 52 | 6 | 2 | 0 | 0 | 0 | eng. rate 15.38%; Reels watch time 1.66 min total, 5.1 s average |
| Facebook | 34 | 226 impressions | 140 | 1 | 0 | 2 | n/a | n/a | eng. rate 1.33%; 0 clicks |
| X | 28 | 108 impressions | n/a | 0 | 0 | 0 reposts | n/a | n/a | eng. rate 0%; 0 clicks |
Metrics refreshed by Buffer at 04:56–07:27 UTC on 2 Dec (can lag up to 24 h). The baseline mixes Morning, 1:00 PM Tech, 3:15 PM and Evening image posts plus the TML-YT-002 Reel/video (26 Nov); the review splits it per edition and format from `list_posts`.

## Review on 17 Dec (one-off cloud task)
Per platform: static vs video (per-post medians and raw numbers), Daily Brief (6:30 PM) vs historical Morning (9:30 AM), Tech (1:00 PM) and Evening (7:30 PM) posts, Tech Update videos vs the former daily static tech posts, follower/subscriber change, production time. Then a recommendation: which formats and frequencies continue, change or stop. Small samples are stated as such. Nothing is changed automatically: the founder decides.
