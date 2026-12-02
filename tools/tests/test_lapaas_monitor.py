"""Parser test for tools/lapaas_monitor.py using a SYNTHETIC feed in YouTube's Atom format (not real channel data)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
 <title>Synthetic Channel</title>
 <entry>
  <id>yt:video:AAAAAAAAAAA</id><yt:videoId>AAAAAAAAAAA</yt:videoId><title>Fresh video</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=AAAAAAAAAAA"/>
  <published>2026-12-02T05:00:00+00:00</published><updated>2026-12-02T06:00:00+00:00</updated>
  <media:group><media:title>Fresh video</media:title>
   <media:description>Intro line
00:00 Intro
01:15 - First topic
1:02:03 Long chapter</media:description>
   <media:community><media:statistics views="1234"/></media:community></media:group>
 </entry>
 <entry>
  <id>yt:video:BBBBBBBBBBB</id><yt:videoId>BBBBBBBBBBB</yt:videoId><title>Old video</title>
  <link rel="alternate" href="https://www.youtube.com/shorts/BBBBBBBBBBB"/>
  <published>2026-11-20T05:00:00+00:00</published><updated>2026-11-20T06:00:00+00:00</updated>
  <media:group><media:description>No chapters here</media:description></media:group>
 </entry>
</feed>"""


HANDLE = """<html><head><link rel="canonical" href="https://www.youtube.com/channel/UCaaaaaaaaaaaaaaaaaaaaaa">
<meta property="og:title" content="Synthetic Channel"></head></html>"""


def run(*args):
    proc = subprocess.run([sys.executable, str(ROOT / "tools/lapaas_monitor.py"), *args], capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


def test_verify_then_collect():
    with tempfile.TemporaryDirectory() as tmp:
        feed = Path(tmp, "feed.xml"); feed.write_text(FEED)
        page = Path(tmp, "page.html"); page.write_text(HANDLE)
        reg = Path(tmp, "reg.json"); reg.write_text(json.dumps({"videos": []}))
        now = "2026-12-02T08:00:00+00:00"
        code, out = run("--file", str(feed), "--handle-file", str(page), "--register", str(reg), "--now", now, "--update-register")
        assert code == 0 and out["channelId"] == "UCaaaaaaaaaaaaaaaaaaaaaa" and out["verification"]["matchesFounderSuppliedId"] is False
        data = json.loads(reg.read_text())
        assert data["channel"]["verifiedChannelId"] == "UCaaaaaaaaaaaaaaaaaaaaaa" and data["lastRefresh"] == now
        assert {v["videoId"] for v in data["videos"]} == {"AAAAAAAAAAA", "BBBBBBBBBBB"} and data["videos"][0]["collectedAt"] == now
        assert [v["videoId"] for v in out["new"]] == ["AAAAAAAAAAA"] and [c["t"] for c in out["new"][0]["chapters"]] == ["00:00", "01:15", "1:02:03"]
        code, out = run("--file", str(feed), "--register", str(reg), "--now", now)
        assert code == 0 and out["new"] == [] and set(out["seen"]) == {"AAAAAAAAAAA", "BBBBBBBBBBB"}, "verified ID reused, no handle fetch"


def test_title_mismatch_is_not_verified():
    with tempfile.TemporaryDirectory() as tmp:
        feed = Path(tmp, "feed.xml"); feed.write_text(FEED)
        page = Path(tmp, "page.html"); page.write_text(HANDLE.replace("Synthetic Channel", "Someone Else"))
        reg = Path(tmp, "reg.json"); reg.write_text(json.dumps({"videos": []}))
        code, out = run("--file", str(feed), "--handle-file", str(page), "--register", str(reg), "--update-register")
        assert code == 4 and "does not match" in out["error"] and "channel" not in json.loads(reg.read_text())


def test_blocked_is_recorded_without_refreshing():
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp, "bad.html"); bad.write_text("<html>no channel here")
        reg = Path(tmp, "reg.json"); reg.write_text(json.dumps({"videos": [], "lastRefresh": "2026-12-01T00:00:00+00:00"}))
        code, out = run("--handle-file", str(bad), "--register", str(reg), "--update-register")
        data = json.loads(reg.read_text())
        assert code == 4 and out["access"] == "blocked" and data["access"] == "blocked"
        assert data["lastRefresh"] == "2026-12-01T00:00:00+00:00", "a failed attempt never makes old leads look fresh"


if __name__ == "__main__":
    test_verify_then_collect(); test_title_mismatch_is_not_verified(); test_blocked_is_recorded_without_refreshing(); print("ok")
