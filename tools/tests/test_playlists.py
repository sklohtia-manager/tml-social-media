"""Synthetic tests for tools/playlists.py (no network; never calls YouTube)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = REPO / "tools/playlists.py"


class PlaylistRegister(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "ops").mkdir()
        for f in ("ops/youtube_playlists.json", "ops/YOUTUBE_PLAYLISTS.md"):
            shutil.copy(REPO / f, self.root / f)
        shutil.copytree(REPO / "production/queue", self.root / "production/queue")

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_tool(self, *args):
        env = dict(os.environ, PLAYLISTS_ROOT=str(self.root))
        return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, env=env)

    def reg(self):
        return {p["key"]: p for p in json.loads((self.root / "ops/youtube_playlists.json").read_text())["playlists"]}

    def test_repository_register_is_consistent(self):
        r = self.run_tool("check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_verified_channel_playlists(self):
        reg = self.reg()
        verified = [p for p in reg.values() if p["status"] == "verified"]
        self.assertEqual(len(verified), 20)
        self.assertTrue(all(p["url"].endswith(p["id"]) and p["privacy"] == "public" for p in verified))
        self.assertEqual(reg["everyday-ai"]["id"], "PLV6xW5lNFWVU")
        self.assertEqual(reg["price-of-our-choices-en"]["title"], "The Price of Our Choices — Everyday Financial Awareness")

    def test_founder_planned_playlists_are_reported_not_active(self):
        reg = self.reg()
        for key in ("tml-originals-planned", "financial-awareness-en-planned", "digital-safety-planned", "everyday-ai-tools-planned",
                    "future-of-work-planned"):
            self.assertEqual(reg[key]["status"], "reported")
            self.assertNotIn("id", reg[key])
        self.assertEqual(self.run_tool("resolve", "everydayai").stdout.strip(), "Everyday AI | Practical Tools for Real Life")
        self.assertIn("not yet verified", self.run_tool("resolve", "documentary").stdout)
        self.assertEqual(self.run_tool("resolve", "techvideo").stdout.count("duplicate pair"), 2)

    def test_existing_playlists_preserved(self):
        reg = self.reg()
        for key in ("price-of-our-choices-en", "price-of-our-choices-hi", "book-insights-en", "tech-update-automation",
                    "tech-update-future-of-work", "phone", "car"):
            self.assertIn(key, reg)

    def page(self, channel, items):
        lockups = [{"lockupViewModel": {"contentId": i, "contentType": "LOCKUP_CONTENT_TYPE_PLAYLIST", "metadata": {
            "lockupMetadataViewModel": {"title": {"content": t}}}, "overlay": {"text": "3 videos"}}} for i, t in items]
        data = {"metadata": {"channelMetadataRenderer": {"externalId": channel}}, "contents": lockups}
        f = self.root / "page.html"
        f.write_text("<script>var ytInitialData = " + json.dumps(data, ensure_ascii=False) + ";</script>")
        return f

    def test_parse_page_checks_channel(self):
        f = self.page("UCP8tSrTIHsV9sGeuXlkJe2Q", [("PLV6xW5lNFWVU", "Everyday AI | Practical Tools for Real Life")])
        r = self.run_tool("parse-page", str(f))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [{"id": "PLV6xW5lNFWVU", "title": "Everyday AI | Practical Tools for Real Life",
                                                 "privacy": "public", "videos": 3}])
        other = self.run_tool("parse-page", str(self.page("UCsomeoneelse", [("PLxxxxxxxxxxx", "x")])))
        self.assertNotEqual(other.returncode, 0)

    def test_public_import_keeps_unseen_entries_and_adds_new(self):
        listing = [{"id": p["id"], "title": p["title"], "privacy": "public", "videos": p["videos"]}
                   for p in self.reg().values() if p["status"] == "verified" and p["key"] != "productivity"]
        listing.append({"id": "PLnewnewnewnew", "title": "Everyday AI Tools — AI Made Simple", "privacy": "public", "videos": 0})
        f = self.root / "listing.json"
        f.write_text(json.dumps(listing, ensure_ascii=False))
        r = self.run_tool("import", str(f), "--by", "test", "--public", "--date", "2026-12-04")
        self.assertEqual(r.returncode, 0, r.stderr)
        reg = self.reg()
        self.assertEqual(reg["everyday-ai-tools-planned"]["status"], "verified", "the founder's new playlist is picked up")
        self.assertEqual(reg["productivity"]["status"], "verified")
        self.assertEqual(reg["productivity"]["publicListing"], "absent 2026-12-04")
        self.assertEqual(reg["phone"]["status"], "reported", "a public page can't prove a playlist doesn't exist")
        self.assertEqual(self.run_tool("check").returncode, 0, self.run_tool("check").stdout)

    def test_full_import_flags_missing_and_withholds_private(self):
        listing = [{"id": "PLV6xW5lNFWVU", "title": "Everyday AI | Practical Tools for Real Life", "privacy": "public", "videos": 13},
                   {"id": "PLprivateprivate", "title": "Car Series", "privacy": "private", "videos": 2},
                   {"id": "PLunregistered1", "title": "Something Unregistered", "privacy": "public", "videos": 2}]
        f = self.root / "listing.json"
        f.write_text(json.dumps(listing))
        self.assertEqual(self.run_tool("import", str(f), "--by", "t", "--dry-run").returncode, 0)
        self.assertEqual(self.reg()["car"]["status"], "reported", "dry run writes nothing")
        self.assertEqual(self.run_tool("import", str(f), "--by", "t", "--date", "2026-12-04").returncode, 0)
        reg = self.reg()
        self.assertTrue(reg["car"]["idWithheld"])
        self.assertNotIn("id", reg["car"])
        self.assertEqual(reg["book-insights-en"]["status"], "not_found")
        self.run_tool("import", str(f), "--by", "t", "--date", "2026-12-05")
        self.assertEqual(len([p for p in self.reg().values() if p["title"] == "Something Unregistered"]), 1)
        self.assertEqual(self.run_tool("check").returncode, 0, self.run_tool("check").stdout)

    def test_record_from_studio_and_duplicate_guard(self):
        r = self.run_tool("record", "phone", "--url", "https://www.youtube.com/playlist?list=PLphonephone1", "--title", "Phone Series",
                          "--by", "founder", "--date", "2026-12-04")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.reg()["phone"]["id"], "PLphonephone1")
        dup = self.run_tool("record", "car", "--url", "PLV6xW5lNFWVU", "--title", "Car Series", "--by", "founder")
        self.assertNotEqual(dup.returncode, 0)
        bad = self.run_tool("record", "car", "--url", "https://example.com/x", "--title", "Car Series", "--by", "founder")
        self.assertNotEqual(bad.returncode, 0)

    def test_error_listing_records_nothing(self):
        f = self.root / "err.json"
        f.write_text(json.dumps({"error": "no YouTube credentials on this host"}))
        r = self.run_tool("import", str(f), "--by", "test")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.reg()["car"]["status"], "reported")

    def test_unregistered_manifest_playlist_fails_check(self):
        m = self.root / "production/queue/PKG-everydayai-20261206/manifest-TML-EN-20261206-01.json"
        data = json.loads(m.read_text())
        data["playlist"] = "Brand New Playlist"
        m.write_text(json.dumps(data))
        r = self.run_tool("check")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not in the register", r.stdout)


if __name__ == "__main__":
    unittest.main()
