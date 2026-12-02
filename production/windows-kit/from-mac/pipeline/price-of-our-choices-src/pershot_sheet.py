"""Whole-video by-eye check: one frame from the middle of every shot, labelled with time and slot.
usage: pershot_sheet.py PROJECT KIND VERSION [MARK_KEY ...]   -> episodes/PROJECT/build/final_frames_pershot_VERSION.jpg"""
import io, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
P, kind, ver, mark = sys.argv[1], sys.argv[2], sys.argv[3], set(sys.argv[4:])
ep = Path(__file__).resolve().parents[1] / "episodes" / P
tall = kind.endswith("s")
mp4 = ep / "output" / f"{P}_{'short_1080x1920' if tall else 'long_1920x1080'}_{ver}.mp4"
S = json.loads((ep / f"build/{kind}/shots.json").read_text())
w, h, cols = (180, 320, 10) if tall else (320, 180, 8)
rows = (len(S) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (w + 4), rows * (h + 20)), (40, 40, 40)); d = ImageDraw.Draw(sheet)
for i, s in enumerate(S):
    t = (s["t0"] + s["t1"]) / 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    x, y = (i % cols) * (w + 4), (i // cols) * (h + 20)
    sheet.paste(Image.open(io.BytesIO(raw)), (x, y + 18))
    d.text((x + 3, y + 3), f"{int(t // 60)}:{t % 60:04.1f} {s['key']}" + ("  FIXED" if s["key"] in mark else ""), fill="red" if s["key"] in mark else "yellow")
out = ep / f"build/final_frames_pershot_{ver}.jpg"; sheet.save(out, quality=85); print(out, len(S), "shots")
