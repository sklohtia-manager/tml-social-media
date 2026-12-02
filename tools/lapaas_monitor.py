#!/usr/bin/env python3
"""Lapaas Tech discovery monitor (TML media strategy v3.0, ops/LAPAAS_MONITORING.md). Standard library only.

Reads the channel's public YouTube RSS/Atom feed (the documented, permitted feed; no API key, no scraping of watch
pages, no transcript endpoints) and prints JSON: one record per video with ID, title, URL, publication date,
public description and any chapter timestamps found in that description. Videos already in the register or
older than the window are listed under "seen" or "old", not "new".

  python3 tools/lapaas_monitor.py                      # fetch the live feed (needs youtube.com / www.youtube.com allowed)
  python3 tools/lapaas_monitor.py --update-register    # daily collector: verify channel if needed, merge videos, stamp times
  python3 tools/lapaas_monitor.py --file feed.xml      # parse a saved copy
  options: --hours 48 (window, default 48)  --register content/research/lapaas-register.json  --now ISO8601
           --handle-file page.html (tests: saved copy of the channel page)

Channel verification (founder, 2 Dec 2026): the channel ID is never taken on trust. It is read from the original handle page
https://youtube.com/@lapaastech (canonical channel link), then the feed for that ID must carry the same channel title. Only
then is it stored as verifiedChannelId in the register and used. Until verified, the feed is not read.

Exit codes: 0 feed read (even with no new videos), 4 feed blocked or unreadable (record "blocked", never retry
in the same run, never work around the block). The output never contains transcript text: transcripts are only
used where an authorised, supported route exists (none is configured; see ops/LAPAAS_MONITORING.md).
"""
import json
import re
import ssl
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

HANDLE_URLS = ["https://youtube.com/@lapaastech", "https://www.youtube.com/@lapaastech"]
CANDIDATE_ID = "UCfhDCkEAONCjFI_cNzacAmw"   # supplied by the founder; unverified until the handle page confirms it
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
ROOT = Path(__file__).resolve().parent.parent
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}
CHAPTER = re.compile(r"^\s*\(?((?:\d{1,2}:)?\d{1,2}:\d{2})\)?\s*[-–—:|]?\s*(.+?)\s*$")


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")) if text else None


def chapters(description):
    """Chapter lines such as '00:00 Intro' or '1:02:03 - Topic'. YouTube chapters start at 0:00."""
    found = []
    for line in (description or "").splitlines():
        m = CHAPTER.match(line)
        if m:
            found.append({"t": m.group(1), "title": m.group(2)})
    return found


def fetch(url):
    ctx = ssl.create_default_context()  # honours SSL_CERT_FILE / the proxy CA bundle when set
    req = urllib.request.Request(url, headers={"User-Agent": "tml-feed-monitor/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return resp.read()


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    title = root.findtext("a:title", default="", namespaces=NS)
    videos = []
    for entry in root.findall("a:entry", NS):
        vid = entry.findtext("yt:videoId", default="", namespaces=NS)
        group = entry.find("media:group", NS)
        desc = group.findtext("media:description", default="", namespaces=NS) if group is not None else ""
        stats = group.find("media:community/media:statistics", NS) if group is not None else None
        link = entry.find("a:link[@rel='alternate']", NS)
        videos.append({
            "videoId": vid,
            "title": entry.findtext("a:title", default="", namespaces=NS),
            "url": link.get("href") if link is not None else f"https://www.youtube.com/watch?v={vid}",
            "published": entry.findtext("a:published", default="", namespaces=NS),
            "updated": entry.findtext("a:updated", default="", namespaces=NS),
            "isShort": bool(link is not None and "/shorts/" in (link.get("href") or "")),
            "description": desc,
            "chapters": chapters(desc),
            "views": int(stats.get("views")) if stats is not None and stats.get("views", "").isdigit() else None,
        })
    return title, videos


def verify_channel(opts):
    """Return (channel_id, title, details) from the handle page, confirmed against the feed's own title."""
    if opts.get("--handle-file"):
        html, source = Path(opts["--handle-file"]).read_text(errors="replace"), "file"
    else:
        html, source, last = None, None, None
        for url in HANDLE_URLS:
            try:
                html, source = fetch(url).decode("utf-8", "replace"), url
                break
            except Exception as error:  # noqa: BLE001
                last = error
        if html is None:
            raise last
    m = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"', html) or \
        re.search(r'"externalId":"(UC[\w-]{22})"', html)
    t = re.search(r'<meta property="og:title" content="([^"]+)"', html)
    if not m:
        raise ValueError("channel ID not found on the handle page")
    channel_id, page_title = m.group(1), (t.group(1) if t else "")
    raw = Path(opts["--file"]).read_bytes() if opts.get("--file") else fetch(FEED.format(channel_id))
    feed_title, _ = parse(raw)
    if page_title and feed_title.strip().lower() != page_title.strip().lower():
        raise ValueError(f"feed title {feed_title!r} does not match channel page title {page_title!r}")
    return channel_id, feed_title, {"handleSource": source, "pageTitle": page_title, "feedUrl": FEED.format(channel_id),
                                    "matchesFounderSuppliedId": channel_id == CANDIDATE_ID}, raw


def main(argv):
    opts = {"--hours": "48", "--register": str(ROOT / "content/research/lapaas-register.json")}
    i = 0
    while i < len(argv):
        if argv[i] == "--update-register":
            opts["--update-register"] = "1"
            i += 1
            continue
        opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
        i += 2
    now = parse_time(opts["--now"]) if opts.get("--now") else datetime.now(timezone.utc)
    register = Path(opts["--register"])
    reg = json.loads(register.read_text()) if register.is_file() else {"videos": []}
    reg.setdefault("videos", [])
    channel = reg.get("channel") or {}
    out = {"handle": HANDLE_URLS[0], "checkedAt": now.isoformat()}
    try:
        if channel.get("verifiedChannelId"):
            channel_id = channel["verifiedChannelId"]
            raw = Path(opts["--file"]).read_bytes() if opts.get("--file") else fetch(FEED.format(channel_id))
        else:
            channel_id, title, details, raw = verify_channel(opts)
            channel = {"verifiedChannelId": channel_id, "verifiedTitle": title, "verifiedAt": now.isoformat(),
                       "method": "canonical channel link on the handle page, confirmed by the feed title", **details}
            reg["channel"] = channel
        channel_title, videos = parse(raw)
    except Exception as error:  # noqa: BLE001  (network block, HTTP error, mismatch or malformed page)
        out.update({"access": "blocked", "verified": bool(channel.get("verifiedChannelId")),
                    "error": f"{type(error).__name__}: {error}"[:300]})
        if opts.get("--update-register"):
            reg.update({"lastAttempt": now.isoformat(), "access": "blocked", "error": out["error"]})
            register.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 4
    seen = {row["videoId"] for row in reg["videos"]}
    cutoff = now - timedelta(hours=float(opts["--hours"]))
    new, old, already = [], [], []
    for v in videos:
        published = parse_time(v["published"])
        (already if v["videoId"] in seen else new if published and published >= cutoff else old).append(v)
    out.update({"access": "ok", "channelId": channel_id, "channelTitle": channel_title, "feed": FEED.format(channel_id),
                "verification": channel, "entries": len(videos), "windowHours": float(opts["--hours"]),
                "new": new, "seen": [v["videoId"] for v in already],
                "old": [{"videoId": v["videoId"], "published": v["published"], "title": v["title"]} for v in old]})
    if opts.get("--update-register"):
        for v in videos:  # every feed entry is stored with its collection time; leads are verified later by editors
            if v["videoId"] not in seen:
                reg["videos"].append({**v, "collectedAt": now.isoformat(), "leadsUsed": []})
        reg["videos"] = sorted(reg["videos"], key=lambda r: r.get("published", ""), reverse=True)[:60]
        reg.update({"lastAttempt": now.isoformat(), "lastRefresh": now.isoformat(), "access": "ok", "error": None})
        register.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
        out["registerUpdated"] = str(register)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
