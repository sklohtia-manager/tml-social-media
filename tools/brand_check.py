#!/usr/bin/env python3
"""TML video branding gate (brand/VIDEO_ENDING_STANDARD.md; founder, 3 Dec 2026, permanent).

The former tagline is retired from all future video production, and every English and Hindi video ends with the
spoken sentence "This is Two Market Ledger." (in English, also in Hindi videos) followed only by the 2-3 s logo animation (no other spoken tagline).

  python3 tools/brand_check.py check <file|dir> ...   # scripts, SRT/VTT subtitles, upload packages, manifests
  python3 tools/brand_check.py scan                   # active repository files; historical records are exempt
Exit 0 = PASS, 2 = FAIL. tools/prodqueue.py runs the same gate on claim and before qc_passed/approved/published.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENDING = "This is Two Market Ledger."
RETIRED = re.compile(r"two\s+nations[\s.,:;\-–—·|]*one\s+financial\s+future", re.I)
TEXT = {".md", ".srt", ".vtt", ".txt", ".json", ".py", ".ps1", ".sh", ".csv", ".html", ".yml", ".yaml"}
# Files that may name the retired tagline: the standard that retires it, this gate and its test, the instructions that
# point to it, and historical records. Everything else in the repository is checked by `scan`.
EXEMPT = {
    "brand/VIDEO_ENDING_STANDARD.md", "brand/LOGO_USAGE.md", "CLAUDE.md", "AGENTS.md", "tools/brand_check.py",
    "tools/tests/test_brand_check.py", "production/WORK_ORDERS.md",
    # Mac-owned pipeline export (hashed byte for byte): the pattern only stops the figure checker reading the name as
    # a number; it never puts the words in a video. Mac Claude Code removes it in kit 1.1.4 (WO-13).
    "production/windows-kit/from-mac/pipeline/price-of-our-choices-src/storyboard.py",
}
EXEMPT_DIRS = ("content/history", "queue/manual/", "ops/archive/", "production/reports/")


def spoken_text(path, raw):
    """Narration text of a subtitle file (cue text only), else None."""
    if path.suffix.lower() not in (".srt", ".vtt"):
        return None
    lines = [ln.strip() for ln in raw.splitlines()]
    keep = [ln for ln in lines if ln and not ln.isdigit() and "-->" not in ln and ln != "WEBVTT"]
    return re.sub(r"\s+", " ", " ".join(keep)).strip()


def check_file(path):
    problems = []
    raw = path.read_text(encoding="utf-8", errors="replace")
    if RETIRED.search(raw):
        problems.append(f"{path}: contains the retired tagline (brand/VIDEO_ENDING_STANDARD.md)")
    spoken = spoken_text(path, raw)
    if spoken is not None:
        if not spoken.endswith(ENDING):
            problems.append(f"{path}: the last spoken words must be '{ENDING}' with nothing after it (found: ...{spoken[-60:]!r})")
    elif path.name.startswith("script-") and path.suffix == ".md":
        hits = [ln for ln in raw.splitlines() if ENDING in ln]
        if not hits:
            problems.append(f"{path}: the narration must end with '{ENDING}'")
        else:
            last = hits[-1]
            after = last[last.rindex(ENDING) + len(ENDING):].split("|")[0].strip()
            if after:
                problems.append(f"{path}: nothing may be spoken after '{ENDING}' (found {after!r})")
    return problems


def files_in(target):
    target = Path(target)
    if target.is_dir():
        return sorted(p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in TEXT)
    return [target]


def gate(paths):
    problems = []
    for t in paths:
        for f in files_in(t):
            problems += check_file(f)
    return problems


def package_gate(package_dir, content_id):
    """Production queue gate: the package's script, subtitles, upload package and manifest for one content ID."""
    package_dir = Path(package_dir)
    files = [p for p in sorted(package_dir.glob(f"*{content_id}*")) if p.suffix.lower() in TEXT]
    files += [p for p in (package_dir / "package.md", package_dir / "package.json") if p.is_file()]
    return gate(files)


def scan():
    problems = []
    for f in files_in(ROOT):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(".git/") or rel in EXEMPT or rel.startswith(EXEMPT_DIRS):
            continue
        if RETIRED.search(f.read_text(encoding="utf-8", errors="replace")):
            problems.append(f"{rel}: contains the retired tagline")
    return problems


def main(argv):
    if not argv or argv[0] not in ("check", "scan") or (argv[0] == "check" and len(argv) < 2):
        print(__doc__)
        return 2
    problems = scan() if argv[0] == "scan" else gate(argv[1:])
    print(json.dumps({"brand_check": "FAIL" if problems else "PASS", "problems": problems}, indent=1, ensure_ascii=False))
    return 2 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
