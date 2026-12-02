"""Fast originality pre-check (before a full render), using the shared registry's own functions (read-only).
Renders sample frames of every shot with captions/overlays, then: (1) History.match against earlier productions,
(2) within-production repeats between different shots (same rule as postrender). usage: precheck.py KIND PROJECT"""
import importlib, importlib.util, io, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
import render, graphics
from kit import C

import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
spec = importlib.util.spec_from_file_location("registry", ROOT / "tools/visual-registry/registry.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
kind, project = sys.argv[1], sys.argv[2]
against = [a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--against=")]
folder = next((Path(a.split("=", 1)[1]).resolve() for a in sys.argv[3:] if a.startswith("--folder=")), P)
only = {a for a in sys.argv[3:] if not a.startswith("--")}
hist = R.History([folder], project)


def sample(kind, only=()):
  mod = importlib.import_module(f"script_{kind}")
  T = json.loads((P / f"audio/{kind}/timings.json").read_text())
  shots = render.build_shots(mod, T)
  caps = render.caption_cues(T["cues"], TALL(kind), json.loads((P / f"audio/{kind}/word_times.json").read_text()))
  W, H = render.((1080, 1920) if TALL(kind) else (1920, 1080))
  samples = []
  for i, s in enumerate(shots):
      if only and s["key"] not in only:
          continue
      dur = s["t1"] - s["t0"]
      for t in sorted({.2, .7, *[x + .5 for x in range(int(dur))], max(dur - .3, .1)}):
          if s["kind"] == "g":
              c = C(W, H); graphics.PARAM = s["ov"]; graphics.G[s["key"]](c, t, dur); im = c.done()
          else:
              path = render.REC / f"{s['key']}.mp4"
              at = render.duration(path) * min(t / dur, .98)
              raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.2f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={W}:{H}",
                                    "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
              im = Image.open(io.BytesIO(raw)).convert("RGB")
          Ta = s["t0"] + t
          cue = next((c for c in caps if c["start"] - .04 <= Ta < c["end"] + .14), None)
          im = im.convert("RGBA"); im.alpha_composite(render.draw_overlay(W, H, s, t, Ta, cue, kind))
          g = np.asarray(im.convert("L").resize((R.SIZE, R.SIZE), Image.BOX))
          samples.append((s["key"], round(t, 1), g, R.hashes(g)))
  return samples


samples = sample(kind, only)
other = [x for k in against for x in sample(k)]
bad = set()
for key, t, g, h in samples:
    if s_ := hist.match(g):
        print(f"HISTORY  {key} @{t}s ~ {s_['project']} {Path(s_['path']).name} {s_['t']:.0f}s sim={s_['similarity']}")
        bad.add(key)
for i, (k1, t1, g1, h1) in enumerate(samples):
    for k2, t2, g2, h2 in samples[i + 1:]:
        if k1 != k2 and h1 and h2 and R.near(h1, h2) and R.similarity(g1, [g2]) >= R.CONFIRM:
            print(f"REPEAT   {k1} @{t1}s ~ {k2} @{t2}s")
            bad.update((k1, k2))
for k1, t1, g1, h1 in samples:
    for k2, t2, g2, h2 in other:
        if h1 and h2 and R.near(h1, h2) and R.similarity(g1, [g2]) >= R.CONFIRM:
            print(f"CROSS    {k1} @{t1}s ~ {'/'.join(against)}:{k2} @{t2}s")
            bad.add(k1)
            break
print(f"precheck {kind}: {len(samples)} frames from {len({x[0] for x in samples})} shots; flagged: {sorted(bad) or 'none'}")
