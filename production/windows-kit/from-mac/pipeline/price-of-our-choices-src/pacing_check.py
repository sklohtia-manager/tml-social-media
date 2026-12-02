"""Narration-driven editing V4 pacing check (owner P0, 3 Dec 2026). Read-only: writes a report, changes nothing.
usage: TML_PROJECT=../episodes/PC-NN python pacing_check.py KIND PROJECT [--strict]

Checks every shot of the cut against the narration's word timestamps:
  HOLD   a visual stays unchanged too long. A graphic changes at each spoken mark (V4 'marks'), so a progressive chart
         counts as several visual changes. Long: warn > 6 s, fail > 9 s. Short: warn > 3 s, fail > 4.5 s.
  SPAN   one visual is held across three or more sentences (the narration has moved on; the picture has not).
  NUMBER a number is spoken over footage with no graphic, or over a graphic that has no spoken marks (not synced).
  MIDWORD a cut lands inside a spoken word.
Exempt: end cards; shots marked {'hold': 'reason'} are reported as HOLD-OK with the reason (e.g. a helpline card that must stay readable).
Exit code 1 with --strict when any FAIL is found."""
import importlib, json, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render, v4

P = Path(os.environ["TML_PROJECT"]).resolve()
kind, project = sys.argv[1], sys.argv[2]
strict = "--strict" in sys.argv
tall = kind.endswith("s")
WARN, FAIL = (3.0, 4.5) if tall else (6.0, 9.0)
NUM = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|per cent|percent)\b", re.I)

mod = importlib.import_module(f"script_{kind}")
T = json.loads((P / f"audio/{kind}/timings.json").read_text())
words = v4.load_words(P, kind)
shots = render.build_shots(mod, T, words)
cues = T["cues"]
allw = [(w, s, e) for ci in range(len(cues)) for (w, s, e) in (words[ci] if words else []) if s is not None]

rows, n_fail, n_warn = [], 0, 0
def add(level, s, msg):
    global n_fail, n_warn
    n_fail += level == "FAIL"; n_warn += level == "WARN"
    rows.append((level, f"{s['t0']:6.1f}-{s['t1']:6.1f}s", f"{s['kind']}:{s['key']}", msg))

changes = 0
for s in shots:
    if s["key"].startswith("end_card"):
        continue
    dur = s["t1"] - s["t0"]
    m = [0.0] + [x for x in s["ov"].get("marks", []) if 0 < x < dur] + [dur]
    longest = max(b - a for a, b in zip(m, m[1:]))
    changes += len(m) - 1
    if s["ov"].get("hold"):
        rows.append(("HOLD-OK", f"{s['t0']:6.1f}-{s['t1']:6.1f}s", f"{s['kind']}:{s['key']}", f"held {longest:.1f}s: {s['ov']['hold']}"))
    elif longest > FAIL:
        add("FAIL", s, f"HOLD {longest:.1f}s unchanged (limit {FAIL:.1f}s)")
    elif longest > WARN:
        add("WARN", s, f"HOLD {longest:.1f}s unchanged (target ≤ {WARN:.1f}s)")
    inside = [c for c in cues if c["start"] < s["t1"] - .3 and c["end"] > s["t0"] + .3]
    if len(inside) >= 3 and not s["ov"].get("marks"):
        add("WARN", s, f"SPAN one visual over {len(inside)} sentences")
    spoken = [c["text"] for c in inside if NUM.search(c["text"])]
    if spoken:
        if s["kind"] == "c" and not s["ov"].get("gfx"):
            add("WARN", s, f"NUMBER spoken over footage: “{spoken[0][:60]}”")
        elif s["kind"] == "g" and not s["ov"].get("marks") and len(spoken) > 1:
            add("WARN", s, f"NUMBER {len(spoken)} sentences with figures but no spoken marks (reveal not synced)")
    beat_start = abs(s["t0"] - T["beats"][s["beat"]]["start"]) < 1e-6      # beat boundaries fall in a pause by construction
    for w, a, b in ([] if beat_start else allw):
        if a + .06 < s["t0"] < b - .06:
            add("WARN", s, f"MIDWORD cut inside “{w}”")
            break

total = shots[-1]["t1"]
rate = total / max(changes, 1)
verdict = "FAIL" if n_fail else ("WARN" if n_warn else "PASS")
lines = [f"# {project} pacing report ({kind}), narration-driven editing V4", "",
         f"**Result: {verdict}**  ·  {len(shots)} shots, {changes} visual changes in {total:.0f}s: one every {rate:.1f}s "
         f"(target {'1.5-3' if tall else '3-6'}s)  ·  {n_fail} FAIL, {n_warn} WARN", "",
         "| Level | Time | Shot | Finding |", "|---|---|---|---|"] + [f"| {a} | {b} | `{c}` | {d} |" for a, b, c, d in rows]
out = P / "output"; out.mkdir(exist_ok=True)
(out / f"{project}_pacing_{kind}.md").write_text("\n".join(lines) + "\n")
(out / f"{project}_pacing_{kind}.json").write_text(json.dumps({"result": verdict, "fail": n_fail, "warn": n_warn, "changes": changes,
                                                                "seconds_per_change": round(rate, 2), "rows": rows}, indent=1))
print(f"pacing {project} {kind}: {verdict} · one visual change every {rate:.1f}s · {n_fail} FAIL, {n_warn} WARN")
sys.exit(1 if strict and n_fail else 0)
