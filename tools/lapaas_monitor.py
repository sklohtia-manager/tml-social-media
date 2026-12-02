#!/usr/bin/env python3
"""Lapaas Tech discovery monitor (TML media strategy v3.0, ops/LAPAAS_MONITORING.md). Standard library only.

Reads the channel's public YouTube RSS/Atom feed (the documented, permitted feed; no API key, no scraping of watch
pages, no transcript endpoints) and prints JSON: one record per video with ID, title, URL, publication date,
public description and any chapter timestamps found in that description. Videos already in the register or
older than the window are listed under "seen" or "old", not "new".

  python3 tools/lapaas_monitor.py                      # fetch the live feed (needs www.youtube.com allowed)
  python3 tools/lapaas_monitor.py --file feed.xml      # parse a saved copy (e.g. from WebFetch)
  options: --hours 48 (window, default 48)  --register content/research/lapaas-register.json  --now ISO8601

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

CHANNEL_ID = "UCfhDCkEAONCjFI_cNzacAmw"
FEED_URL = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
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


def main(argv):
    opts = {"--hours": "48", "--register": str(ROOT / "content/research/lapaas-register.json")}
    i = 0
    while i < len(argv):
        opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
        i += 2
    now = parse_time(opts["--now"]) if opts.get("--now") else datetime.now(timezone.utc)
    out = {"channelId": CHANNEL_ID, "feed": FEED_URL, "checkedAt": now.isoformat()}
    try:
        raw = Path(opts["--file"]).read_bytes() if opts.get("--file") else fetch(FEED_URL)
        channel_title, videos = parse(raw)
    except Exception as error:  # noqa: BLE001  (network block, HTTP error or malformed XML)
        out.update({"access": "blocked", "error": f"{type(error).__name__}: {error}"[:300]})
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 4
    register = Path(opts["--register"])
    seen = set()
    if register.is_file():
        seen = {row["videoId"] for row in json.loads(register.read_text()).get("videos", [])}
    cutoff = now - timedelta(hours=float(opts["--hours"]))
    new, old, already = [], [], []
    for v in videos:
        published = parse_time(v["published"])
        (already if v["videoId"] in seen else new if published and published >= cutoff else old).append(v)
    out.update({"access": "ok", "channelTitle": channel_title, "entries": len(videos), "windowHours": float(opts["--hours"]),
                "new": new, "seen": [v["videoId"] for v in already], "old": [{"videoId": v["videoId"], "published": v["published"],
                "title": v["title"]} for v in old]})
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
