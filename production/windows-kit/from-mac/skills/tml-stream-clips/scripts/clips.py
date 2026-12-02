#!/usr/bin/env python3
"""Cut standalone vertical Shorts from a LOCAL long-form video. Written for TML; the stream-clips package was
used only as a design reference. No discovery, no downloads, no browser cookies, no uploads, no nested AI calls:
the agent running this skill reads the transcript and writes picks.json itself.

  clips.sh scan   VIDEO --out WORK          local Whisper -> WORK/words.json + WORK/transcript.txt
  clips.sh render WORK [--only N]           WORK/picks.json -> WORK/clips/*.mp4 + *.jpg check sheets

picks.json:
  [{"start": 12.0, "end": 41.5, "hook": "The bubble burst. The internet didn't.",
    "framing": "fit", "focus": [0.0, 0.0, 1.0, 1.0], "why": "...",
    "fix": {"Nasdack": "Nasdaq"}}]
  Add "captions": false when the source already has burned-in captions.
framing: "fit"  the focus region (fractions x,y,w,h of the source) at full width on a forest background
         "crop" a 9:16 window taken from the focus region (for real footage of people)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("TML_ROOT") or Path(__file__).resolve().parents[4])
FONTS = ROOT / "assets/fonts"
W, H = 1080, 1920
FOREST, PAPER, GOLD = (21, 61, 46), (248, 247, 242), (201, 162, 74)


def sh(*cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, capture_output=True, **kw)


def local_video(text):
    if "://" in text:
        sys.exit("only local files are allowed: URLs and downloads are disabled")
    p = Path(text).expanduser().resolve()
    if not p.is_file():
        sys.exit(f"no such file: {p}")
    return p


def duration(path):
    return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path).stdout)


def scan(a):
    from faster_whisper import WhisperModel
    video, work = local_video(a.video), Path(a.out).resolve()
    work.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True,
                         download_root=str(ROOT / ".tools/whisper-models"))
    segs, _ = model.transcribe(str(video), language="en", word_timestamps=True, vad_filter=True, beam_size=5,
                               condition_on_previous_text=False)
    words, lines = [], []
    for s in segs:
        got = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in s.words or [] if w.word.strip()]
        words += got
        if got:
            lines.append(f"[{got[0]['s']:7.2f}-{got[-1]['e']:7.2f}] " + " ".join(w["w"] for w in got))
    (work / "words.json").write_text(json.dumps({"video": str(video), "words": words}))
    (work / "transcript.txt").write_text("\n".join(lines) + "\n")
    print(f"{len(words)} words -> {work / 'transcript.txt'}")


def snap(words, start, end):
    """Move the picked times onto word boundaries, preferring a pause before and a sentence end after."""
    def gap_before(i):
        return words[i]["s"] - words[i - 1]["e"] if i else 9
    near = [i for i, w in enumerate(words) if abs(w["s"] - start) <= 2.0]
    tail = [i for i, w in enumerate(words) if abs(w["e"] - end) <= 3.0]
    if not near or not tail:
        sys.exit(f"no speech near {start}-{end}")
    i = min(near, key=lambda i: abs(words[i]["s"] - start) - (0.8 if gap_before(i) > 0.35 else 0))
    j = min(tail, key=lambda j: abs(words[j]["e"] - end) - (1.5 if words[j]["w"][-1] in ".?!" else 0))
    if j <= i:
        sys.exit(f"empty pick {start}-{end}")
    return i, j


def tidy_words(words):
    """Rejoin Whisper's split numbers ("15" ".6"), drop an immediately repeated word, capitalise the opening."""
    out = []
    for w in words:
        key = re.sub(r"\W", "", w["w"].lower())
        if out and re.match(r"^([.,]\d|%|-\w)", w["w"]):
            out[-1] = {**out[-1], "w": out[-1]["w"] + w["w"], "e": w["e"]}
        elif out and key and not key.isdigit() and key == re.sub(r"\W", "", out[-1]["w"].lower()) and w["s"] - out[-1]["e"] < 0.05:
            out[-1] = {**out[-1], "e": w["e"]}
        else:
            out.append(dict(w))
    if out:
        out[0]["w"] = out[0]["w"][:1].upper() + out[0]["w"][1:]
    return out


def lines_for(words, limit=32):
    """Groups of at most two balanced lines of <= limit characters, broken at sentence ends and pauses."""
    groups, cur = [], []
    for k, w in enumerate(words):
        if cur and len(" ".join(x["w"] for x in cur + [w])) > limit * 2 - 8:
            groups.append(cur)
            cur = []
        cur.append(w)
        gap = words[k + 1]["s"] - w["e"] if k + 1 < len(words) else 9
        if w["w"][-1] in ".?!" or gap > 0.6:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        text = [x["w"] for x in g]
        full = " ".join(text)
        if len(full) > limit and len(text) > 1:
            k = min(range(1, len(text)), key=lambda k: max(len(" ".join(text[:k])), len(" ".join(text[k:]))))
            full = " ".join(text[:k]) + "\\N" + " ".join(text[k:])
        out.append((g[0]["s"], g[-1]["e"], full.replace("{", "(").replace("}", ")")))
    return out


def ass_time(t):
    cs = int(round(max(0, t) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def captions(words, length, path):
    forest = "&H002E3D15"  # ASS colour order is AABBGGRR
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,68,&H00FFFFFF,&H00FFFFFF,{forest},{forest},-1,0,0,0,100,100,0,0,3,14,0,2,90,90,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    groups = lines_for(words)
    rows = []
    for k, (s, e, text) in enumerate(groups):
        nxt = groups[k + 1][0] if k + 1 < len(groups) else length
        rows.append(f"Dialogue: 0,{ass_time(s)},{ass_time(min(nxt, e + 0.8))},Cap,,0,0,0,,{text}")
    path.write_text(head + "\n".join(rows) + "\n")


def hook_png(text, path):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(FONTS / "SourceSerif4.ttf"), 76)
    try:
        font.set_variation_by_name("Bold")
    except (OSError, ValueError):
        pass
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if cur and font.getlength(t) > 820:
            lines.append(cur)
            cur = word
        else:
            cur = t
    lines.append(cur)
    height = 60 + 96 * len(lines)
    img = Image.new("RGBA", (900, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 899, height - 1), 22, fill=FOREST + (240,), outline=GOLD + (255,), width=3)
    for k, line in enumerate(lines):
        d.text((450, 78 + 96 * k), line, font=font, fill=PAPER, anchor="mm")
    img.save(path)


def framing(pick, sw, sh_):
    x, y, w, h = pick.get("focus", [0, 0, 1, 1])
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 - x + 1e-6 and 0 < h <= 1 - y + 1e-6):
        sys.exit("focus must be fractions x,y,w,h inside the frame")
    cw, ch = int(w * sw) // 2 * 2, int(h * sh_) // 2 * 2
    region = f"crop={cw}:{ch}:{int(x * sw)}:{int(y * sh_)}"
    if pick.get("framing", "fit") == "crop":
        return f"[0:v]{region},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v]"
    forest = "0x{:02x}{:02x}{:02x}".format(*FOREST)
    return (f"[0:v]{region},scale={W}:-2:flags=lanczos,setsar=1,"
            f"pad={W}:{H}:0:'max(0,min(oh-ih,(oh-ih)*0.45))':{forest}[v]")


def render(a):
    work = Path(a.work).resolve()
    data = json.loads((work / "words.json").read_text())
    video, words = local_video(data["video"]), data["words"]
    picks = json.loads((work / "picks.json").read_text())
    info = json.loads(sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "json", video).stdout)["streams"][0]
    out = work / "clips"
    out.mkdir(exist_ok=True)
    for n, pick in enumerate(picks, 1):
        if a.only and n != a.only:
            continue
        i, j = snap(words, float(pick["start"]), float(pick["end"]))
        t0 = max(0.0, words[i]["s"] - 0.2)
        length = min(words[j]["e"] + 0.4, duration(video)) - t0
        if not 8 <= length <= 59.5:
            sys.exit(f"pick {n} is {length:.1f}s; Shorts here must be 8-59.5 s")
        fix = pick.get("fix", {})
        clip_words = []
        for w in words[i:j + 1]:
            text = w["w"]
            for wrong, right in fix.items():
                text = re.sub(rf"\b{re.escape(wrong)}\b", lambda _m: right, text)
            clip_words.append({"w": text, "s": w["s"] - t0, "e": w["e"] - t0})
        name = f"{n:02d}_" + re.sub(r"[^a-z0-9]+", "-", pick["hook"].lower()).strip("-")[:40]
        captions(tidy_words(clip_words), length, out / f"{name}.ass")
        hook_png(pick["hook"], out / f"{name}.hook.png")
        graph = framing(pick, info["width"], info["height"])
        fonts = out / "fonts"
        fonts.mkdir(exist_ok=True)
        if not (fonts / "Inter.ttf").exists():
            (fonts / "Inter.ttf").write_bytes((FONTS / "Inter.ttf").read_bytes())
        # "captions": false for a source that already has burned-in captions (avoids two sets)
        burn = f"ass={name}.ass:fontsdir=fonts," if pick.get("captions", True) else ""
        graph += (f";[v][1:v]overlay=(W-w)/2:230[h];[h]{burn}format=yuv420p[out];"
                  f"[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
        sh("ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{length:.3f}", "-i", video,
           "-i", f"{name}.hook.png", "-filter_complex", graph, "-map", "[out]", "-map", "[a]", "-r", "30",
           "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", f"{name}.mp4", cwd=out)
        sh("ffmpeg", "-y", "-v", "error", "-i", f"{name}.mp4", "-vf",
           f"fps=6/{length:.3f},scale=270:480,tile=6x1", "-frames:v", "1", f"{name}.jpg", cwd=out)
        print(f"{out / (name + '.mp4')}  {length:.1f}s  (source {t0:.2f}-{t0 + length:.2f})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("video")
    s.add_argument("--out", required=True)
    r = sub.add_parser("render")
    r.add_argument("work")
    r.add_argument("--only", type=int)
    a = ap.parse_args()
    (scan if a.cmd == "scan" else render)(a)


if __name__ == "__main__":
    main()
