"""Technical QA of the two finished MP4s. Writes build/qa.json and frame contact sheets from the final files."""
import sys, io, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
OUT, B = P / "output", P / "build"


def sh(*a):
    return subprocess.run([str(x) for x in a], capture_output=True, text=True)


def check(mp4, srt, kind):
    info = json.loads(sh("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    dec = sh("ffmpeg", "-v", "error", "-xerror", "-i", mp4, "-f", "null", "-")
    loud = sh("ffmpeg", "-hide_banner", "-i", mp4, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    loud = loud[loud.rindex("Summary:"):]
    det = sh("ffmpeg", "-hide_banner", "-i", mp4, "-an", "-vf", "blackdetect=d=0.5:pix_th=0.06,freezedetect=n=-60dB:d=6", "-f", "null", "-").stderr
    sil = sh("ffmpeg", "-hide_banner", "-i", mp4, "-vn", "-af", "silencedetect=n=-50dB:d=2.5", "-f", "null", "-").stderr
    cues = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})\n((?:.+\n)+)", srt.read_text() + "\n")
    t = lambda g: int(g[0]) * 3600 + int(g[1]) * 60 + int(g[2]) + int(g[3]) / 1000
    spans = [(t(c[0:4]), t(c[4:8]), c[8].strip().split("\n")) for c in cues]
    dur = float(info["format"]["duration"])
    cps = [len(" ".join(l)) / max(e - s, .01) for s, e, l in spans]
    res = dict(
        file=mp4.name, bytes=mp4.stat().st_size, duration=round(dur, 2),
        video=f"{v['codec_name']} {v['profile']} {v['width']}x{v['height']} {v['r_frame_rate']} {v['pix_fmt']}",
        audio=f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']}ch",
        decode="pass" if dec.returncode == 0 and not dec.stderr.strip() else "FAIL " + dec.stderr[:300],
        lufs=re.search(r"I:\s+(-?[\d.]+) LUFS", loud)[1], true_peak=re.search(r"Peak:\s+(-?[\d.]+) dBFS", loud)[1],
        black=re.findall(r"black_start:[\d.]+ black_end:[\d.]+", det), frozen=re.findall(r"freeze_start: [\d.]+", det),
        long_silences=re.findall(r"silence_start: [\d.]+", sil),
        subtitle_cues=len(spans), overlaps=sum(spans[i][1] > spans[i + 1][0] for i in range(len(spans) - 1)),
        max_lines=max(len(l) for _, _, l in spans), max_line_chars=max(len(x) for _, _, l in spans for x in l),
        median_cps=round(sorted(cps)[len(cps) // 2], 1), cues_over_22cps=sum(c > 22 for c in cps),
        last_cue_end=round(spans[-1][1], 2))
    # frames taken from the delivered file, evenly spaced
    n, cols = (48, 6) if not TALL(kind) else (16, 8)
    w, h = (400, 225) if not TALL(kind) else (270, 480)
    sheet = Image.new("RGB", (cols * (w + 4), ((n + cols - 1) // cols) * (h + 18)), (90, 0, 90))
    d = ImageDraw.Draw(sheet)
    for i in range(n):
        at = dur * (i + .5) / n
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                              "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        x, y = (i % cols) * (w + 4), (i // cols) * (h + 18)
        sheet.paste(Image.open(io.BytesIO(raw)), (x, y + 16))
        d.text((x + 3, y + 3), f"{int(at // 60)}:{at % 60:04.1f}", fill="yellow")
    sheet.save(B / f"final_frames_{kind}.jpg", quality=85)
    return res


if __name__ == "__main__":
    ID = sys.argv[1] if len(sys.argv) > 1 else "FWL-01"
    res = {"long": check(OUT / f"{ID}_long_1920x1080_v4.mp4", OUT / f"{ID}_long_subtitles_en.srt", "long")}
    (B / "qa.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
