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


def run(*args):
    proc = subprocess.run([sys.executable, str(ROOT / "tools/lapaas_monitor.py"), *args], capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


def test_parse_window_and_register():
    with tempfile.TemporaryDirectory() as tmp:
        feed = Path(tmp, "feed.xml"); feed.write_text(FEED)
        reg = Path(tmp, "reg.json"); reg.write_text(json.dumps({"videos": []}))
        code, out = run("--file", str(feed), "--register", str(reg), "--now", "2026-12-02T08:00:00+00:00")
        assert code == 0 and out["access"] == "ok" and out["entries"] == 2
        assert [v["videoId"] for v in out["new"]] == ["AAAAAAAAAAA"]
        v = out["new"][0]
        assert v["views"] == 1234 and [c["t"] for c in v["chapters"]] == ["00:00", "01:15", "1:02:03"]
        assert out["old"][0]["videoId"] == "BBBBBBBBBBB"
        reg.write_text(json.dumps({"videos": [{"videoId": "AAAAAAAAAAA"}]}))
        code, out = run("--file", str(feed), "--register", str(reg), "--now", "2026-12-02T08:00:00+00:00")
        assert out["new"] == [] and out["seen"] == ["AAAAAAAAAAA"]


def test_unreadable_feed_is_blocked():
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp, "bad.xml"); bad.write_text("<html>not a feed")
        code, out = run("--file", str(bad))
        assert code == 4 and out["access"] == "blocked"


if __name__ == "__main__":
    test_parse_window_and_register(); test_unreadable_feed_is_blocked(); print("ok")
