"""Tests for tools/brand_check.py and its production-queue gate (brand/VIDEO_ENDING_STANDARD.md)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import brand_check  # noqa: E402

OLD = "Two Nations. " + "One Financial Future."  # split so the line itself is not a hit


def srt(*cues):
    return "\n\n".join(f"{i}\n00:00:0{i},000 --> 00:00:0{i},900\n{c}" for i, c in enumerate(cues, 1)) + "\n"


def test_subtitles_and_scripts():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "ok.srt").write_text(srt("Start small this week.", "This is Two\nMarket Ledger."))
        (t / "after.srt").write_text(srt("This is Two Market Ledger.", "Learn. Understand. Stay Informed."))
        (t / "old.srt").write_text(srt(OLD, "This is Two Market Ledger."))
        (t / "script-A.md").write_text("| 1:10 | You decide. This is Two Market Ledger. | Logo animation |\n")
        (t / "script-B.md").write_text("| 1:10 | This is Two Market Ledger. Learn. Understand. | Logo |\n")
        (t / "upload-A.md").write_text("Description. " + OLD)
        assert brand_check.gate([t / "ok.srt", t / "script-A.md"]) == []
        assert "with nothing after it" in brand_check.gate([t / "after.srt"])[0]
        assert "retired tagline" in brand_check.gate([t / "old.srt"])[0]
        assert "nothing may be spoken after" in brand_check.gate([t / "script-B.md"])[0]
        assert "retired tagline" in brand_check.gate([t / "upload-A.md"])[0]


def test_queue_refuses_old_ending():
    from test_prodqueue import run, setup
    with tempfile.TemporaryDirectory() as tmp:
        root = setup(tmp)
        pkg = root / "production/queue/PKG-techvideo-20261204"
        (pkg / "TML-EN-20261204-01.srt").write_text(srt("That's all.", OLD))
        args = ("claim", "TML-EN-20261204-01", "--agent", "claude-code", "--device", "mac", "--rules-read")
        code, out = run(root, *args)
        assert code != 0 and "branding gate" in out, out
        (pkg / "TML-EN-20261204-01.srt").write_text(srt("That's all.", "This is Two Market Ledger."))
        code, out = run(root, *args)
        assert code == 0 and out["claimed"], out


def test_repository_scan_is_clean():
    p = subprocess.run([sys.executable, str(REPO / "tools/brand_check.py"), "scan"], capture_output=True, text=True)
    assert p.returncode == 0, p.stdout
