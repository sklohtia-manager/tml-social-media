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

    def test_founder_playlists_are_reported_not_active(self):
        reg = self.reg()
        for key in ("tml-originals", "financial-awareness-en", "digital-safety", "everyday-ai", "future-of-work"):
            self.assertEqual(reg[key]["status"], "reported")
            self.assertNotIn("id", reg[key])
        out = self.run_tool("resolve", "everydayai").stdout
        self.assertIn("Everyday AI Tools — AI Made Simple (playlist ID not yet verified", out)

    def test_existing_playlists_preserved(self):
        reg = self.reg()
        for key in ("price-of-our-choices-en", "price-of-our-choices-hi", "book-summaries", "tech-update", "tech-update-2", "phone", "car"):
            self.assertIn(key, reg)

    def test_import_verifies_matches_withholds_private_and_flags_missing(self):
        listing = [
            {"id": "PLaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "title": "Everyday AI Tools - AI Made Simple", "privacy": "public", "videos": 0},
            {"id": "PLbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", "title": "Digital Safety and AI Scam Awareness", "privacy": "private", "videos": 0},
            {"id": "PLcccccccccccccccccccccccccccccccc", "title": "Something Unregistered", "privacy": "public", "videos": 2},
        ]
        f = self.root / "listing.json"
        f.write_text(json.dumps(listing))
        dry = self.run_tool("import", str(f), "--by", "test", "--date", "2026-12-04", "--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(self.reg()["everyday-ai"]["status"], "reported", "dry run writes nothing")
        r = self.run_tool("import", str(f), "--by", "test", "--date", "2026-12-04")
        self.assertEqual(r.returncode, 0, r.stderr)
        reg = self.reg()
        ai = reg["everyday-ai"]
        self.assertEqual((ai["status"], ai["title"], ai["id"]), ("verified", "Everyday AI Tools - AI Made Simple", listing[0]["id"]))
        self.assertEqual(ai["reportedTitle"], "Everyday AI Tools — AI Made Simple")
        ds = reg["digital-safety"]
        self.assertTrue(ds["idWithheld"])
        self.assertNotIn("id", ds)
        self.assertEqual(reg["book-summaries"]["status"], "not_found")
        self.assertEqual(reg["tech-update-2"]["status"], "reported", "entries without a known title are left for the founder")
        added = [p for p in reg.values() if p["title"] == "Something Unregistered"]
        self.assertEqual(len(added), 1)
        self.assertEqual(self.run_tool("resolve", "everydayai").stdout.strip(), "Everyday AI Tools - AI Made Simple")
        self.assertNotIn("Book Summaries", self.run_tool("resolve", "book-summaries").stdout)
        # Re-importing the same listing adds nothing twice.
        self.run_tool("import", str(f), "--by", "test", "--date", "2026-12-05")
        self.assertEqual(len([p for p in self.reg().values() if p["title"] == "Something Unregistered"]), 1)
        self.assertEqual(self.run_tool("check").returncode, 0, self.run_tool("check").stdout)

    def test_record_from_studio_and_duplicate_guard(self):
        url = "https://www.youtube.com/playlist?list=PLdddddddddddddddddddddddddddddddd"
        r = self.run_tool("record", "tech-update", "--url", url, "--title", "Tech Update", "--by", "founder", "--date", "2026-12-04")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.reg()["tech-update"]["id"], "PLdddddddddddddddddddddddddddddddd")
        dup = self.run_tool("record", "tech-update-2", "--url", url, "--title", "Tech Update 2", "--by", "founder")
        self.assertNotEqual(dup.returncode, 0)
        bad = self.run_tool("record", "car", "--url", "https://example.com/x", "--title", "Car Series", "--by", "founder")
        self.assertNotEqual(bad.returncode, 0)

    def test_error_listing_records_nothing(self):
        f = self.root / "err.json"
        f.write_text(json.dumps({"error": "no YouTube credentials on this host"}))
        r = self.run_tool("import", str(f), "--by", "test")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.reg()["everyday-ai"]["status"], "reported")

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
