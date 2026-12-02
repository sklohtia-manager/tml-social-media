"""TML Global Media Production Standard V5, POST-RENDER editorial QA (3 Dec 2026). Independent of the renderer: it measures the
finished MP4 itself and compares it with the narration and the storyboard plan. Read-only apart from its reports.
usage: TML_PROJECT=../episodes/ID python editorial_qa.py KIND PROJECT VERSION [--mp4 FILE]

Automated (measured from the decoded video at 6 fps):
  HOLD     longest stretch with no visible change (cuts, reveals and movement all count; a slow push-in does not),
           excluding the end card and shots the plan marks {'hold': 'reason'}. Long: WARN > 6 s, FAIL > 9 s; Shorts: 3 / 4.5 s.
  CUTS     every planned cut must be visible in the output (a picture change within 0.25 s of the planned time).
  END      end card length (Shorts WARN > 4 s, long WARN > 8 s).
  PLAN     the pre-render storyboard result (storyboard.py) for this kind must not be FAIL.
Human or independent-agent review (required for PASS):
  output/<ID>_editorial_review_<VERSION>.md holds one line per shot: 'S01: OK <note>' or 'S01: FIX <what is wrong>', and a
  'Reviewer:' line. It is created as a PENDING template, with the review sheet build/editorial_review_<VERSION>.jpg (one frame
  per narration sentence, the sentence under it). The renderer never fills it in.
Result: output/<mp4 stem>.v5_quality.json  {technical, editorial_automated, editorial_review, overall}.
overall is READY_TO_PUBLISH only when every part passes; upload_ready.py approve refuses anything else."""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(os.environ["TML_PROJECT"]).resolve()
kind, project, ver = sys.argv[1:4]
tall = kind.endswith("s")
mp4 = Path(sys.argv[sys.argv.index("--mp4") + 1]).resolve() if "--mp4" in sys.argv else \
      P / "output" / f"{project}_{'short_1080x1920' if tall else 'long_1920x1080'}_{ver}.mp4"
WARN, FAIL = (3.0, 4.5) if tall else (6.0, 9.0)
FPS, CHANGE, CUT = 6, 6.0, 5.0          # grey-level differences (0-255), frames 1/6 s apart: regional max (change), whole-frame mean (cut)
T = json.loads((P / f"audio/{kind}/timings.json").read_text())
cues = T["cues"]
plan = json.loads((P / "output" / f"{project}_storyboard_{kind}.json").read_text())
shots = plan["shots"]

# ------------------------------------------------------------------ measure the video
w, h = (54, 96) if tall else (96, 54)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"fps={FPS},scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
ad = np.abs(np.diff(fr, axis=0))
gy, gx = (8, 6) if tall else (6, 8)                            # grid of regions: a revealed word or number changes one region strongly
cell = ad[:, : h // gy * gy, : w // gx * gx].reshape(len(ad), gy, h // gy, gx, w // gx).mean(axis=(2, 4))
diff = cell.max(axis=(1, 2))                                   # diff[i]: strongest regional change from frame i to i+1
glob = ad.mean(axis=(1, 2))                                    # whole-frame change (cuts)
t_of = lambda i: (i + 1) / FPS
dur = len(fr) / FPS
end_card = next((s["t0"] for s in shots if s["key"].startswith("end_card")), dur)
held_ok = [(s["t0"], s["t1"], s["hold"]) for s in shots if s.get("hold")]

rows = []
def add(level, code, t, msg):
    rows.append(dict(level=level, code=code, time=t, finding=msg))

# HOLD
changes = [t_of(i) for i, d in enumerate(diff) if d > CHANGE]
edges = [0.0] + changes + [min(end_card, dur)]
for a, b in zip(edges, edges[1:]):
    if b > end_card:
        b = end_card
    gap = b - a
    if gap <= WARN:
        continue
    just = next((r for (x0, x1, r) in held_ok if x0 - .3 <= a and b <= x1 + .3), None)
    if just:
        add("OK", "HOLD", f"{a:.1f}-{b:.1f}", f"held {gap:.1f}s, justified in the plan: {just}")
    else:
        said = " ".join(c["text"] for c in cues if c["start"] < b and c["end"] > a)[:80]
        add("FAIL" if gap > FAIL else "WARN", "HOLD", f"{a:.1f}-{b:.1f}", f"picture unchanged {gap:.1f}s under “{said}”")
n_changes = len([1 for i in range(1, len(changes)) if changes[i] - changes[i - 1] > .5]) + 1
# CUTS
missing = []
for s in shots[1:]:
    i0, i1 = max(int((s["t0"] - .25) * FPS) - 1, 0), min(int((s["t0"] + .25) * FPS) + 1, len(diff))
    if i1 > i0 and glob[i0:i1].max() < CUT and diff[i0:i1].max() < 3 * CHANGE:
        missing.append(s)
for s in missing:
    add("WARN", "CUTS", f"{s['t0']:.1f}", f"planned cut to {s['kind']}:{s['key']} is not clearly visible (similar frames either side?)")
if len(missing) >= max(3, len(shots) // 5):
    add("FAIL", "CUTS", "-", f"{len(missing)} of {len(shots) - 1} planned cuts not visible: output does not match the plan")
# END
ec = dur - end_card
lim = 4.0 if tall else 8.0
add("WARN" if ec > lim else "OK", "END", f"{end_card:.1f}", f"end card {ec:.1f}s (guide ≤ {lim:.0f}s)")
# PLAN
add("FAIL" if plan["result"] == "FAIL" else "OK", "PLAN", "-", f"pre-render storyboard {plan['result']} ({plan['fail']} FAIL, {plan['warn']} WARN)")

auto = "FAIL" if any(r["level"] == "FAIL" for r in rows) else ("WARN" if any(r["level"] == "WARN" for r in rows) else "PASS")

# ------------------------------------------------------------------ review sheet + review file
out = P / "output"
sheet = P / f"build/editorial_review_{ver}.jpg"
try:
    from PIL import Image, ImageDraw, ImageFont
    tw, th = (180, 320) if tall else (320, 180)
    cols = 10 if tall else 6
    n = len(cues); ch = th + 70
    im = Image.new("RGB", (cols * tw, ((n + cols - 1) // cols) * ch), (12, 12, 12))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "assets/fonts/Inter.ttf"), 12)
    for k, c in enumerate(cues):
        t = (c["start"] + c["end"]) / 2
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        x, y = (k % cols) * tw, (k // cols) * ch
        if len(b) == tw * th * 3:
            im.paste(Image.frombytes("RGB", (tw, th), b), (x, y))
        sid = next((i for i, s in enumerate(shots, 1) if s["t0"] <= t < s["t1"]), 0)
        d.text((x + 3, y + th + 2), f"{t:.1f}s S{sid:02d}", fill=(255, 220, 0), font=f)
        txt, line, ln = c["text"], "", []
        for wd in txt.split():
            if len(line) + len(wd) > (26 if tall else 46):
                ln.append(line); line = wd
            else:
                line = (line + " " + wd).strip()
        ln.append(line)
        for j, l in enumerate(ln[:3]):
            d.text((x + 3, y + th + 17 + j * 15), l, fill=(230, 230, 230), font=f)
    sheet.parent.mkdir(exist_ok=True)
    im.save(sheet, quality=82)
except Exception as e:
    add("WARN", "SHEET", "-", f"review sheet not made: {e}")

rev = out / f"{project}_editorial_review_{ver}.md"
if not rev.exists():
    lines = [f"# {project} {ver} editorial review (Standard V5)", "",
             "Fill in every line after looking at the storyboard (`build/storyboard_" + kind + ".jpg`), the review sheet",
             f"(`build/{sheet.name}`) and, where needed, the video. Write OK or FIX and a short note. Is each visual relevant to what is",
             "being said, is essential imagery present, are figures revealed as they are spoken, is anything held too long?", "",
             "Reviewer: PENDING", ""]
    for i, s in enumerate(shots, 1):
        said = " ".join(c["text"] for c in cues if c["start"] < s["t1"] - .2 and c["end"] > s["t0"] + .2)
        lines.append(f"S{i:02d}: PENDING  {s['kind']}:{s['key']} {s['t0']:.1f}-{s['t1']:.1f}s  “{said[:90]}”")
        for r in plan["rows"]:          # every pre-render warning on this shot must be looked at by the reviewer
            if r["level"] in ("WARN", "FAIL") and r["shot"] == f"{s['kind']}:{s['key']}" and r["time"].split("-")[0] == f"{s['t0']:.1f}":
                lines.append(f"     ! {r['code']} {r['finding'][:150]}")
    rev.write_text("\n".join(lines) + "\n")
txt = rev.read_text()
verdicts = dict(re.findall(r"^(S\d\d):\s*(OK|FIX|PENDING)\b", txt, re.M))
reviewer = (re.search(r"^Reviewer:\s*(.+)$", txt, re.M) or [None, "PENDING"])[1].strip()
need = [f"S{i:02d}" for i in range(1, len(shots) + 1)]
if any(v == "FIX" for v in verdicts.values()):
    review = "FAIL"
elif reviewer.upper().startswith("PENDING") or any(verdicts.get(s) != "OK" for s in need):
    review = "PENDING"
else:
    review = "PASS"

# technical: defect gate and registry postrender for this file
tech_parts = {}
dj = out / f"{project}_defects_{ver}.json"
tech_parts["defects"] = json.loads(dj.read_text())["result"] if dj.exists() else "NOT RUN"
vo = out / f"{project}_visual_originality_report.md"
vt = vo.read_text() if vo.exists() else ""
same = re.search(r"- Video: `([^`]+)`", vt)
res_ = re.search(r"\*\*Result: (\w+)", vt)
tech_parts["registry_postrender"] = (res_.group(1) if same and Path(same.group(1)).resolve() == mp4 and res_ else "NOT RUN for this file")
technical = "PASS" if all(v == "PASS" for v in tech_parts.values()) else "FAIL"
overall = "READY_TO_PUBLISH" if technical == "PASS" and auto in ("PASS", "WARN") and review == "PASS" else "NOT_READY"
import hashlib
sha = hashlib.sha256(mp4.read_bytes()).hexdigest()
res = dict(standard="V5", file=str(mp4), sha256=sha, technical=technical, technical_parts=tech_parts, editorial_automated=auto,
           editorial_review=review, reviewer=reviewer, overall=overall, visual_changes=n_changes,
           seconds_per_change=round(min(end_card, dur) / max(n_changes, 1), 2), rows=rows,
           note="READY_TO_PUBLISH means the quality gates passed; publishing still needs the founder's approval.")
qdir = out if "--mp4" in sys.argv else mp4.parent        # benchmark/explicit runs never write beside someone else's video
(qdir / f"{mp4.stem}.v5_quality.json").write_text(json.dumps(res, indent=1))
md = [f"# {project} {ver} post-render editorial QA (Standard V5)", "", f"**Overall: {overall}** · technical {technical} · automated editorial {auto} · "
      f"editorial review {review} (reviewer: {reviewer})", "", f"Measured: a visible change every {res['seconds_per_change']}s; review sheet `build/{sheet.name}`.", "",
      "| Level | Check | Time | Finding |", "|---|---|---|---|"] + [f"| {r['level']} | {r['code']} | {r['time']} | {r['finding']} |" for r in rows]
(out / f"{project}_editorial_qa_{ver}.md").write_text("\n".join(md) + "\n")
print(f"editorial QA {project} {ver}: {overall} · technical {technical} · automated {auto} · review {review} · change every {res['seconds_per_change']}s")
sys.exit(0)
