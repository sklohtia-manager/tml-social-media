"""Write the visual asset manifest (Standard V3 section 18) for a cut, from the same timeline render.py uses.
usage: manifest.py KIND [PROJECT_ID] [FOLDER] [THUMB]  -> FOLDER/visual_manifest.json"""
import importlib, json, sys
from pathlib import Path
import render

import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
kind = sys.argv[1]
mod = importlib.import_module(f"script_{kind}")
T = json.loads((P / f"audio/{kind}/timings.json").read_text())
shots = render.build_shots(mod, T)
out = []
for i, s in enumerate(shots, 1):
    e = {"id": f"S{i:02d}", "start": round(s["t0"], 2), "end": round(s["t1"], 2), "key": s["key"], "chapter": s["chapter"]}
    if s["ov"].get("marks"):
        e["marks"] = [round(s["t0"] + x, 2) for x in s["ov"]["marks"]]      # V4 reveal moments (absolute seconds)
    e["beat"] = s["beat"]
    if s["kind"] == "v":
        e.update(type="screen", file=f"demos/rec/{s['key']}.mp4", licence="Original TML screen recording (own work, 2 Dec 2026)",
                 source_url="local: " + {"market": "demos/model/market_output.txt", "market_b": "demos/model/market_output.txt",
                                         "questions": "demos/model/questions_output.txt", "themes": "demos/model/themes_output.txt",
                                         "proto_v1": "demos/app/lesson_board.html?v=1", "proto_v2": "demos/app/lesson_board.html?v=2",
                                         "reminders": "demos/workflow/reminders.py"}.get(s["key"], "demos/"))
    elif s["kind"] == "c":
        f = render.clip_path(s["key"])
        if "_archival-" in f.name:          # 3 Dec 2026: licensed archival clip; its licence sidecar is mandatory
            side = json.loads(f.with_suffix(".json").read_text())
            e.update(type="footage", file=str(f.resolve()), provider_key=side["provider_key"], licence=side["licence"],
                     source_url=side["source_url"], attribution=side["attribution"])
        else:
            pid = f.stem.rsplit("pixabay-", 1)[1]
            e.update(type="footage", file=str(f.resolve()), provider_key=f"pixabay:{pid}", licence="Pixabay Content License",
                     source_url=f"https://pixabay.com/videos/id-{pid}/")
    elif s["key"].startswith("end_card") or s["key"] in ("s1_end", "s2_end"):
        e.update(type="brand", licence="TML branding (exempt)")
    else:
        e.update(type="animation", licence="Original code-drawn animation (src/graphics*.py), made for this production")
    out.append(e)
end = out[-1]["end"]
pid = sys.argv[2] if len(sys.argv) > 2 else "AI-C09"
folder = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else P
thumb = Path(sys.argv[4]).resolve() if len(sys.argv) > 4 else P / "output" / "AI-C09_thumbnail_SELECTED_1280x720.jpg"
for e in out:
    if e.get("file"):
        e["file"] = str((P / e["file"]).resolve())
if thumb.exists():
    out.append({"id": "THUMB", "type": "thumbnail", "file": str(thumb), "licence": "Original (drawn for this production)",
                "start": end + 1, "end": end + 2})
name = "visual_manifest.json"
(folder / name).write_text(json.dumps({"project": pid, "kind": kind, "shots": out}, indent=1))
print(f"{name}: {len(out)} entries, {sum(1 for x in out if x['type'] == 'screen')} screen, "
      f"{sum(1 for x in out if x['type'] == 'animation')} animation, ends {end:.1f}s")
