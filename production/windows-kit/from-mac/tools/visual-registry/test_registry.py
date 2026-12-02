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


def synthetic_clips(n=28):
    """28 moving test clips (10 s, 1280x720) from FFmpeg's built-in generators: 20 detailed reference clips and 8 unrelated ones.
    Used only when the historical footage is absent (Windows kit 1.1.1, 3 Dec 2026); same disguise cases, same thresholds."""
    out = tmp / "synthetic"
    out.mkdir(exist_ok=True)
    pts = [(-0.743643887037151, 0.131825904205330), (-0.75, 0.1), (-0.16, 1.0405), (-0.1011, 0.9563)]
    # the first six are the disguise subjects: high-detail patterns (smooth gradients are too plain for a fair caption-band test)
    ref = ([f"mandelbrot=s=1280x720:r=25:start_x={x}:start_y={y}:start_scale=0.05" for x, y in pts]
           + [f"sierpinski=s=1280x720:r=25:seed={s}:jump=50" for s in (3, 13, 23, 33)]
           + [f"gradients=s=1280x720:r=25:n=4:speed=0.02:seed={s}:type=radial" for s in (5, 17, 29, 41)]
           + [f"gradients=s=1280x720:r=25:n=6:speed=0.03:seed={s}" for s in (9, 21, 33, 45)]
           + [f"zoneplate=s=1280x720:r=25:kt2={a}:kx2={b}:ky2={c}" for a, b, c in ((2, 40, 60), (3, 70, 20), (1, 25, 90), (4, 55, 55))])
    unrelated = (["testsrc2=s=1280x720:r=25", "testsrc=s=1280x720:r=25"]
                 + [f"life=s=320x180:r=25:seed={s}:ratio=0.3:mold=10,scale=1280:720:flags=neighbor" for s in (9, 19, 29)]
                 + [f"cellauto=s=320x180:r=25:rule={r}:seed={s}:scroll=1,scale=1280:720:flags=neighbor" for r, s in ((30, 11), (110, 12), (90, 13))])
    order = [g for pair in zip(ref, unrelated) for g in pair] + ref[len(unrelated):]   # old = even positions, fresh = odd
    files = []
    for k, g in enumerate(order[:n]):
        f = out / f"synthetic_{k:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", g, "-t", "10", "-pix_fmt", "yuv420p", str(f)], check=True)
        files.append(f)
    return files


def main():
    clips = {}
    for f in sorted(R.ROOT.glob("ai-career-series/AI-C0[1-5]*/assets/footage/*.mp4")):
        clips.setdefault(f.name.rsplit("_", 1)[-1], f)
    clips = list(clips.values())
    if len(clips) < 28:  # a machine without the Mac's AI-C footage (Windows kit): use generated, mutually unrelated clips
        clips = synthetic_clips(28)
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
