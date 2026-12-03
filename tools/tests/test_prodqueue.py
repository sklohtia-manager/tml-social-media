"""Tests for tools/prodqueue.py (no git) and tools/video_qc.py (ffmpeg-generated clips)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def run(root, *args, now="2026-12-04T03:00:00+00:00"):
    env = dict(os.environ, PRODQUEUE_ROOT=str(root), PRODQUEUE_NO_GIT="1", PRODQUEUE_NOW=now)
    p = subprocess.run([sys.executable, str(REPO / "tools/prodqueue.py"), *args], capture_output=True, text=True, env=env)
    return p.returncode, (json.loads(p.stdout) if p.stdout.strip().startswith(("{", "[")) else p.stdout + p.stderr)


def setup(tmp):
    root = Path(tmp)
    (root / "production/queue/PKG-techvideo-20261204").mkdir(parents=True)
    shutil.copy(REPO / "production/agents.json", root / "production/agents.json")
    for r in ("brand/LOGO_USAGE.md", "production/README.md"):
        (root / r).parent.mkdir(parents=True, exist_ok=True)
        (root / r).write_text("rules")
    pkg = {"packageId": "PKG-techvideo-20261204", "series": "techvideo", "status": "ready", "expiresAt": "2026-12-05T13:00:00+00:00",
           "outputs": [{"contentId": "TML-EN-20261204-01", "format": "short", "releaseAt": "2026-12-04T08:30:00+00:00",
                        "backupAfter": "2026-12-04T04:00:00+00:00"},
                       {"contentId": "TML-EN-20261204-02", "format": "long", "releaseAt": "2026-12-04T08:30:00+00:00"}]}
    (root / "production/queue/PKG-techvideo-20261204/package.json").write_text(json.dumps(pkg))
    (root / "ops").mkdir(exist_ok=True)
    for r in ("ops/youtube_playlists.json", "ops/YOUTUBE_PLAYLISTS.md"):
        shutil.copy(REPO / r, root / r)
    return root


def test_playlist_gate_is_mandatory():
    with tempfile.TemporaryDirectory() as tmp:
        root = setup(tmp)
        args = ("claim", "TML-EN-20261204-01", "--agent", "claude-code", "--device", "mac", "--rules-read")
        (root / "ops/youtube_playlists.json").rename(root / "ops/register.bak")
        code, out = run(root, *args)
        assert code != 0 and "playlist register" in out, out
        (root / "ops/register.bak").rename(root / "ops/youtube_playlists.json")
        manifest = root / "production/queue/PKG-techvideo-20261204/manifest-TML-EN-20261204-01.json"
        manifest.write_text(json.dumps({"playlist": "A Brand New Playlist"}))
        code, out = run(root, *args)
        assert code != 0 and "not in the register" in out, out
        manifest.write_text(json.dumps({"playlist": "Tech Update | AI & Future of Work"}))
        code, out = run(root, *args)
        assert code == 0 and out["claimed"], out


def test_queue():
    with tempfile.TemporaryDirectory() as tmp:
        root = setup(tmp)
        code, out = run(root, "claim", "TML-EN-20261204-01", "--agent", "claude-code", "--device", "mac")
        assert code != 0 and "rules" in out, "claim needs --rules-read"
        code, out = run(root, "claim", "TML-EN-20261204-02", "--agent", "claude-code", "--device", "windows", "--rules-read")
        assert code == 3 and "not qualified" in out["reason"]
        code, out = run(root, "claim", "TML-EN-20261204-01", "--agent", "opencode", "--device", "mac", "--rules-read")
        assert code == 3 and "backup agent" in out["reason"]
        code, out = run(root, "claim", "TML-EN-20261204-01", "--agent", "claude-code", "--device", "mac", "--rules-read")
        assert code == 0 and out["claimed"]
        code, out = run(root, "claim", "TML-EN-20261204-01", "--agent", "opencode", "--device", "mac", "--rules-read",
                        now="2026-12-04T05:00:00+00:00")
        assert code == 3 and "claimed by claude-code" in out["reason"], "no double production"
        code, out = run(root, "update", "TML-EN-20261204-01", "--state", "published", "--agent", "claude-code", "--device", "mac")
        assert code != 0, "published needs a confirmed URL"
        code, out = run(root, "claim", "TML-EN-20261204-01", "--agent", "opencode", "--device", "mac", "--rules-read",
                        now="2026-12-04T10:00:00+00:00")
        assert code == 0 and out["claimed"], "stale claim (no heartbeat for 6 h) can be taken over"
        claim = json.loads((root / "production/claims/TML-EN-20261204-01.json").read_text())
        assert claim["history"][-1]["note"] == "takeover of stale claim" and claim["rulesRead"]
        code, out = run(root, "claim", "TML-EN-20261204-02", "--agent", "claude-code", "--device", "mac", "--rules-read",
                        now="2026-12-06T00:00:00+00:00")
        assert code == 3 and "expired" in out["reason"]
        code, rows = run(root, "list", "--agent", "claude-code", "--device", "mac")
        assert {r["contentId"] for r in rows} == {"TML-EN-20261204-01", "TML-EN-20261204-02"}


def make_clip(path, size, seconds, fps=30):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate={fps}", "-f", "lavfi",
                    "-i", "sine=frequency=440:sample_rate=48000", "-t", str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-af", "volume=-12dB", "-movflags", "+faststart", path], check=True)


def test_video_qc():
    with tempfile.TemporaryDirectory() as tmp:
        good, bad = f"{tmp}/good.mp4", f"{tmp}/bad.mp4"
        make_clip(good, "1080x1920", 20)
        make_clip(bad, "640x480", 20, fps=25)
        p = subprocess.run([sys.executable, str(REPO / "tools/video_qc.py"), good, "--format", "short", "--sheet", f"{tmp}/s.jpg"],
                           capture_output=True, text=True)
        out = json.loads(p.stdout)
        assert out["fails"] == [] or all("loudness" in f for f in out["fails"]), out
        assert any("target" in w for w in out["warnings"]) and Path(f"{tmp}/s.jpg").is_file()
        p = subprocess.run([sys.executable, str(REPO / "tools/video_qc.py"), bad, "--format", "short"], capture_output=True, text=True)
        out = json.loads(p.stdout)
        assert p.returncode == 5 and any("resolution" in f for f in out["fails"]) and any("frame rate" in f for f in out["fails"])


def test_series_ownership():
    with tempfile.TemporaryDirectory() as tmp:
        root = setup(tmp)
        pkg = root / "production/queue/PKG-techvideo-20261204/package.json"
        data = json.loads(pkg.read_text()); data["series"] = "everydayai"; pkg.write_text(json.dumps(data))
        code, out = run(root, "claim", "TML-EN-20261204-02", "--agent", "claude-code", "--device", "mac", "--rules-read")
        assert code == 3 and "owned by windows" in out["reason"], "Mac never duplicates the Windows-owned series"
        code, out = run(root, "claim", "TML-EN-20261204-02", "--agent", "claude-code", "--device", "windows", "--rules-read")
        assert code == 0 and out["claimed"], "the owning device may claim even before general qualification"


if __name__ == "__main__":
    test_queue(); test_video_qc(); test_series_ownership(); print("ok")
