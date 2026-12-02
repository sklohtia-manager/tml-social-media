#!/usr/bin/env python3
"""Self-test on real historical clips: disguised reuse must be blocked, unrelated clips must pass.
Run: .tools/venv/bin/python tools/visual-registry/test_registry.py   (uses a throw-away database)"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

tmp = Path(tempfile.mkdtemp())
os.environ["TML_REGISTRY_DB"] = str(tmp / "db/test.sqlite")
sys.path.insert(0, str(Path(__file__).parent))
import registry as R

def ff(src, name, *args):
    out = tmp / "new" / name
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args[:args.index("--")], "-i", str(src), *args[args.index("--") + 1:],
                    "-an", "-t", "6", str(out)], check=True)
    return out


def gate(path, project):
    (tmp / "new").mkdir(exist_ok=True)
    m = tmp / "new" / f"{project}.json"
    m.write_text(json.dumps({"shots": [{"id": "S01", "type": "footage", "file": str(path), "licence": "test"}]}))
    return R.prerender(project, m)


def main():
    clips = {}
    for f in sorted(R.ROOT.glob("ai-career-series/AI-C0[1-5]*/assets/footage/*.mp4")):
        clips.setdefault(f.name.rsplit("_", 1)[-1], f)
    clips = list(clips.values())
    old, fresh = clips[::2][:20], clips[1::2][:8]
    (tmp / "old").mkdir()
    for f in old:
        subprocess.run(["cp", str(f), str(tmp / "old" / f.name)], check=True)
    R.backfill([tmp / "old"], 4)


    cases = {
        "re-encode": ["--", "-crf", "32"],
        "mirror": ["--", "-vf", "hflip"],
        "recolour": ["--", "-vf", "hue=h=90:s=1.5,eq=brightness=0.08"],
        "zoom 85%": ["--", "-vf", "crop=iw*0.85:ih*0.85,scale=1280:720"],
        "speed x1.7": ["--", "-vf", "setpts=PTS/1.7"],
        "later portion": ["-ss", "3", "--"],
        "vertical crop": ["--", "-vf", "crop=ih*9/16:ih,scale=608:1080"],
        "caption band": ["--", "-vf", "drawbox=x=0:y=ih*0.78:w=iw:h=ih*0.2:color=black@0.7:t=fill"],
    }
    fails = 0
    for i, (name, args) in enumerate(cases.items()):
        caught = sum(not gate(ff(src, f"{i}_{j}.mp4", *args), f"T{i}-{j}") for j, src in enumerate(old[:6]))
        print(f"== {name}: blocked {caught}/6")
        fails += caught < 6
    passed = sum(gate(src, f"N{j}") for j, src in enumerate(fresh))
    print(f"== unrelated clips accepted {passed}/{len(fresh)}")
    # two different title cards on the same plain background must not count as copies
    from PIL import Image, ImageDraw
    import numpy as np
    def card(text, y):
        im = Image.new("L", (1920, 1080), 240)
        d = ImageDraw.Draw(im)
        for i, line in enumerate(text):
            d.text((120, y + i * 90), line, fill=20, font_size=70)
        return np.asarray(im.resize((R.SIZE, R.SIZE), Image.BOX))
    title = card(["A product", "solves a repeated problem"], 120)
    same = R.similarity(title, [card(["Preparing the run sheet", "by hand"], 160)])
    other = R.similarity(title, [card(["13.8% exit rate"], 800)])
    print(f"== title cards: different layout {other:.2f} (must be under {R.CONFIRM}); same layout {same:.2f} (may be flagged: redesign)")
    fails += other >= R.CONFIRM

    R.reserve("A", ["pixabay:999999999"])
    try:
        R.reserve("B", ["pixabay:999999999"]); fails += 1; print("== second reservation: ALLOWED (wrong)")
    except SystemExit:
        print("== second reservation: blocked")
    print("RESULT", "FAIL" if fails or passed < len(fresh) else "PASS", f"(disguise cases missed: {fails})")
    assert fails == 0 and passed == len(fresh), "self-test failed"


if __name__ == "__main__":
    main()
