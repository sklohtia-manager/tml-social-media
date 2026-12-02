"""Synthetic test for tools/upload_register.py (no real media; never uploads)."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def pkg(root, cid, **m):
    d = root / ("UPLOAD-READY" if m.pop("ready", True) else "work") / cid
    d.mkdir(parents=True)
    if m.pop("mp4", True):
        (d / "video.mp4").write_bytes(b"x")
    if m.pop("thumb", True):
        (d / "thumbnail.jpg").write_bytes(b"x")
    base = {"contentId": cid, "title": cid + " title", "format": "long", "durationSeconds": 300, "description": "desc", "playlist": "AI Career",
            "status": "ready_for_review", "series": "AI Career"}
    base.update(m)
    (d / "manifest.json").write_text(json.dumps(base))


def test_register():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        pkg(root, "AI-C10")
        pkg(root, "AI-C10-S1", format="short", durationSeconds=55)
        pkg(root, "AI-C07")
        pkg(root, "BOOK-01", status="draft", series="Book Summaries")
        pkg(root, "WAGES-EN", title="Why a Pay Rise Can Still Leave You With Less Buying Power", durationSeconds=195.1, series="Financial Awareness")
        pkg(root, "FA-02", title="Scheduled thing", series="Financial Awareness")
        pkg(root, "FA-03", description="", series="Financial Awareness")
        pkg(root, "PC-01", series="The Price of Our Choices", playlist="The Price of Our Choices")
        pkg(root, "POM-S1", format="short", durationSeconds=50, series="Psychology of Money", playlist="Book Summaries")
        yt = [{"id": "SCHED1", "title": "Scheduled thing", "privacy": "private", "publishAt": "2026-12-20T08:30:00Z", "duration": "PT5M"},
              {"id": "ORPHAN", "title": "Something only on YouTube", "privacy": "public", "duration": "PT1M"}]
        (root / "uploads.json").write_text(json.dumps(yt))
        out = root / "REG"
        p = subprocess.run([sys.executable, str(REPO / "tools/upload_register.py"), "--packages", str(root), "--out", str(out),
                            "--youtube", str(root / "uploads.json"), "--seed", str(REPO / "production/upload_register_seed.json"),
                            "--start", "2026-12-15", "--now", "2026-12-03T22:00:00+11:00"], capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        rows = {r["contentId"]: r for r in csv.DictReader(open(out.with_suffix(".csv")))}
        cat = {k: v["category"] for k, v in rows.items()}
        assert cat == {"AI-C10": "A", "AI-C10-S1": "A", "AI-C07": "E", "BOOK-01": "E", "WAGES-EN": "C", "FA-02": "B",
                       "FA-03": "D", "PC-01": "A", "POM-S1": "D"}, cat
        assert rows["AI-C10"]["proposedDate"] == "2026-12-16", "15 Dec already holds AI-C03 Long"
        assert rows["AI-C10-S1"]["proposedDate"] == "2026-12-15"
        assert rows["PC-01"]["proposedDate"].startswith("2027-01-20"), "Price of Our Choices keeps its campaign window"
        assert "do not modify" in rows["AI-C10"]["notes"] and rows["WAGES-EN"]["youtubeId"] == "dldwN1ELwIE"
        md = out.with_suffix(".md").read_text()
        assert "ORPHAN" in md and "## First 10" in md


if __name__ == "__main__":
    test_register(); print("ok")
