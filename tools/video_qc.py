#!/usr/bin/env python3
"""Automated technical QC for a rendered TML video (ffprobe/ffmpeg only). It is the first gate, not the only one:
a person (or the production agent) still watches the file for visual, caption, pronunciation and brand errors.

  python3 tools/video_qc.py VIDEO --format short|long [--sheet contact.jpg]
Exit 0 = PASS (warnings allowed), 5 = FAIL. Prints JSON. --sheet writes a 10-frame contact sheet with the vertical
safe-area lines drawn (top 250 px, bottom 380 px of 1920) for the visual check.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

# File-size ceilings (founder decision 3 Dec 2026): 500 MB for Shorts, up to 2 GB for long-form masters where necessary.
# Platform upload limits are checked separately per platform; never inflate bitrate to fill the ceiling.
SPEC = {"short": {"size": (1080, 1920), "minS": 15, "targetS": (60, 90), "maxS": 180, "videoMbps": (10, 16), "maxMB": 500},
        "long": {"size": (1920, 1080), "minS": 60, "targetS": (240, 420), "maxS": 900, "videoMbps": (12, 20), "maxMB": 2048}}
AAC_MIN_KBPS = 192  # proposed output profile (Video Production Engine V1): AAC 192-320 kbps


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def faststart(path):
    """True if the moov atom comes before mdat (web playback starts before the whole file downloads)."""
    with open(path, "rb") as f:
        pos = 0
        while True:
            f.seek(pos)
            head = f.read(16)
            if len(head) < 8:
                return False
            size, kind = int.from_bytes(head[:4], "big"), head[4:8]
            if size == 1:
                size = int.from_bytes(head[8:16], "big")
            if kind == b"moov":
                return True
            if kind == b"mdat" or size < 8:
                return False
            pos += size


def audio_scan(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                          "ebur128=peak=true,silencedetect=noise=-50dB:d=3", "-vf", "blackdetect=d=1.0:pix_th=0.05",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    return {"lufs": float(lufs[-1]) if lufs else None, "truePeak": float(peak[-1]) if peak else None,
            "silences": len(re.findall(r"silence_start", err)), "blackSegments": len(re.findall(r"black_start", err))}


def sheet(path, duration, out, vertical):
    frames = 10
    times = [duration * (i + 0.5) / frames for i in range(frames)]
    tmp = Path(out).with_suffix("")
    tmp.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(times):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", str(tmp / f"{i:02d}.png")], check=True)
    from PIL import Image, ImageDraw
    imgs = [Image.open(p).convert("RGB") for p in sorted(tmp.glob("*.png"))]
    w, h = imgs[0].size
    scale = 0.25
    tw, th = int(w * scale), int(h * scale)
    canvas = Image.new("RGB", (tw * 5, th * 2), "white")
    for i, im in enumerate(imgs):
        im = im.resize((tw, th))
        if vertical:
            d = ImageDraw.Draw(im)
            for y in (int(250 * scale), th - int(380 * scale)):
                d.line([(0, y), (tw, y)], fill="#FF3B30", width=2)
        canvas.paste(im, ((i % 5) * tw, (i // 5) * th))
    canvas.save(out, quality=88)
    shutil_rm(tmp)


def shutil_rm(p):
    import shutil
    shutil.rmtree(p, ignore_errors=True)


def main(argv):
    if not argv or "--format" not in argv:
        print(__doc__)
        return 2
    path, fmt = argv[0], argv[argv.index("--format") + 1]
    spec, fails, warns = SPEC[fmt], [], []
    info = probe(path)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"].get("duration", 0))
    size_mb = int(info["format"].get("size", 0)) / 1e6
    if not v:
        fails.append("no video stream")
    else:
        if v.get("codec_name") != "h264":
            fails.append(f"video codec {v.get('codec_name')} (need h264)")
        if v.get("pix_fmt") != "yuv420p":
            fails.append(f"pixel format {v.get('pix_fmt')} (need yuv420p)")
        wh = (v.get("width"), v.get("height"))
        if fmt == "short" and wh != spec["size"]:
            fails.append(f"resolution {wh[0]}x{wh[1]} (need 1080x1920)")
        if fmt == "long" and (wh[0] < 1920 or wh[1] < 1080 or abs(wh[0] / wh[1] - 16 / 9) > 0.01):
            fails.append(f"resolution {wh[0]}x{wh[1]} (need at least 1920x1080, 16:9)")
        num, den = (v.get("avg_frame_rate") or "0/1").split("/")
        fps = float(num) / float(den or 1)
        if abs(fps - 30) > 0.05:
            fails.append(f"frame rate {fps:.2f} (need constant 30)")
    if not a:
        fails.append("no audio stream (narration required)")
    else:
        if a.get("codec_name") != "aac":
            fails.append(f"audio codec {a.get('codec_name')} (need aac)")
        if a.get("sample_rate") != "48000":
            warns.append(f"audio sample rate {a.get('sample_rate')} (48000 preferred)")
    if dur < spec["minS"] or dur > spec["maxS"]:
        fails.append(f"duration {dur:.1f}s outside {spec['minS']}-{spec['maxS']}s")
    elif not spec["targetS"][0] <= dur <= spec["targetS"][1]:
        warns.append(f"duration {dur:.1f}s outside target {spec['targetS'][0]}-{spec['targetS'][1]}s")
    vbps = int((v or {}).get("bit_rate") or 0) or (int(info["format"].get("bit_rate", 0)) - int((a or {}).get("bit_rate") or 0))
    abps = int((a or {}).get("bit_rate") or 0)
    lo, hi = spec["videoMbps"]
    if vbps and not lo <= vbps / 1e6 <= hi:
        warns.append(f"video bitrate {vbps / 1e6:.1f} Mbps outside the profile's {lo}-{hi} Mbps (check quality; never pad bitrate)")
    if abps and abps / 1000 < AAC_MIN_KBPS:
        warns.append(f"audio bitrate {abps / 1000:.0f} kbps below {AAC_MIN_KBPS} kbps")
    if size_mb > spec["maxMB"]:
        fails.append(f"file {size_mb:.0f} MB (max {spec['maxMB']} MB for {fmt})")
    if not faststart(path):
        fails.append("moov atom not at the start (encode with -movflags +faststart)")
    scan = audio_scan(path) if a else {}
    if scan.get("lufs") is not None and not -17 <= scan["lufs"] <= -11:
        fails.append(f"loudness {scan['lufs']} LUFS (target -14, accepted -17 to -11)")
    if scan.get("truePeak") is not None and scan["truePeak"] > -1.0:
        warns.append(f"true peak {scan['truePeak']} dBFS (keep at or below -1)")
    if scan.get("silences"):
        warns.append(f"{scan['silences']} silence(s) of 3 s or more: check narration gaps")
    if scan.get("blackSegments"):
        warns.append(f"{scan['blackSegments']} black segment(s) of 1 s or more")
    if "--sheet" in argv and v:
        sheet(path, dur, argv[argv.index("--sheet") + 1], fmt == "short")
    result = {"file": path, "format": fmt, "qc": "FAIL" if fails else "PASS", "fails": fails, "warnings": warns,
              "durationS": round(dur, 2), "sizeMB": round(size_mb, 1), "videoMbps": round(vbps / 1e6, 2) if vbps else None,
              "audioKbps": round(abps / 1000) if abps else None, "audio": scan,
              "manualChecks": ["brand colours, logo on warm-white only, Inter typography", "captions accurate and in sync",
                               "pronunciation of names and terms", "text inside safe areas", "visuals relevant, not a generic slideshow",
                               "no third-party footage, thumbnails or logos", "sources shown where figures appear"]}
    print(json.dumps(result, indent=1))
    return 5 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
