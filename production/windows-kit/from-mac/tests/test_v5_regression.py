"""Standard V5 regression benchmarks (3 Dec 2026). The owner named PC-06 and OS-01 as the editorial failures V5 must catch.
Runs the pre-render storyboard gate and the post-render editorial QA on frozen fixtures (tests/v5_benchmarks/<case>: copies of the
script and narration timings of that exact version, links to its footage) and the real rendered MP4s. Read-only for episodes.
usage: ../../.tools/venv/bin/python tests/test_v5_regression.py         exit 1 if any expectation fails

  PC-06 v1 (long, pre-V4)            must FAIL  (picture held 10-18 s; owner: slow, unrelated stock)
  PC-06 V4 sample (same narration)   must not FAIL
  OS-01 v4 (owner rejected)          must FAIL  (dated real events told with cards: essential imagery missing)
  OS-01 v7 (owner corrections V3)    must not FAIL"""
import json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
PY = HERE.parents[1] / ".tools/venv/bin/python"
EP = HERE.parent / "episodes"
CASES = [  # name, kind, project label, mp4, storyboard must fail?, editorial (automated) must fail?
    ("PC-06-v1", "pc06v1b", "PC-06-v1", EP / "PC-06/output/PC-06_long_1920x1080_v1.mp4", True, True),
    ("PC-06-V4-sample", "pc06v4b", "PC-06-V4", EP / "PC-06/V4-SAMPLE/PC-06_V4_sample_84s.mp4", False, False),
    ("OS-01-v4", "os01v4bs", "OS-01-v4", EP / "OS-01/output/OS-01_short_1080x1920_v4.mp4", True, None),
    ("OS-01-v7", "os01v7bs", "OS-01-v7", EP / "OS-01/output/OS-01_short_1080x1920_v7.mp4", False, False),
]
env = dict(os.environ, PYTHONPATH=str(HERE / "v5_benchmarks/scripts"))
bad = 0
for name, kind, label, mp4, sb_fail, ed_fail in CASES:
    d = HERE / "v5_benchmarks" / name
    e = dict(env, TML_PROJECT=str(d))
    sb = subprocess.run([str(PY), str(SRC / "storyboard.py"), kind, label], cwd=SRC, env=e, capture_output=True, text=True)
    sj = json.loads((d / "output" / f"{label}_storyboard_{kind}.json").read_text())
    ed = subprocess.run([str(PY), str(SRC / "editorial_qa.py"), kind, label, "bench", "--mp4", str(mp4)], cwd=SRC, env=e, capture_output=True, text=True)
    q = json.loads((d / "output" / f"{mp4.stem}.v5_quality.json").read_text())       # --mp4 runs write into the fixture folder
    ok_sb = (sj["result"] == "FAIL") == sb_fail
    ok_ed = ed_fail is None or ((q["editorial_automated"] == "FAIL") == ed_fail)
    fails = [r for r in sj["rows"] if r["level"] == "FAIL"]
    efails = [r for r in q["rows"] if r["level"] == "FAIL"]
    print(f"{'PASS' if ok_sb and ok_ed else 'FAIL'}  {name:16s} storyboard {sj['result']:4s} ({sj['fail']} FAIL)  "
          f"editorial-auto {q['editorial_automated']:4s} ({len(efails)} FAIL, change every {q['seconds_per_change']}s)  overall {q['overall']}")
    for r in (fails[:3] + efails[:2]):
        print(f"        {r['level']} {r['code']} {r.get('time', '')}: {r['finding'][:110]}")
    bad += not (ok_sb and ok_ed)
print("V5 regression:", "ALL EXPECTATIONS MET" if not bad else f"{bad} case(s) wrong")
sys.exit(1 if bad else 0)
