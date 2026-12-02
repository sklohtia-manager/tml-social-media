"""Picture render.  python render.py long|short [--chapters 0 3] [--stills]

Writes build/<kind>/segNN.mp4 per chapter (parallel), concatenates, muxes audio/<kind>/mix_master.wav,
and saves a mid-shot still of every shot to build/<kind>/stills for visual QA.
"""
import argparse, importlib, json, math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import os
ROOT = Path(__file__).resolve().parents[2]
P = Path(os.environ["TML_PROJECT"]).resolve()
TALL = lambda k: k.endswith("s")
sys.path.insert(0, str(Path(__file__).parent))
from kit import *
from graphics import G

FPS = 30
SIZE = {"long": (1920, 1080), "short": (1080, 1920), "short1": (1080, 1920), "short2": (1080, 1920), "short3": (1080, 1920), "short4": (1080, 1920)}
_FR = json.loads((P / "framing.json").read_text()) if (P / "framing.json").exists() else {}
START, SHORT_X, LIFT = _FR.get("start", {}), _FR.get("x", {}), _FR.get("lift", {})
REC = P / "demos/rec"
import graphics


# ---------------------------------------------------------------- timeline
def build_shots(mod, T, words=None):
    import v4
    if words is None:
        words = v4.load_words(P, mod.__name__[len("script_"):])
    shots, bi = [], 0
    for ci, ch in enumerate(mod.CHAPTERS):
        for b in ch["beats"]:
            w = T["beats"][bi]
            if v4.uses_v4(b):                      # narration-driven editing V4: cuts and reveals on spoken words
                ws = v4.beat_words(T, words, bi)
                for (s, ov), (t, e) in zip(b["shots"], v4.anchored(b, w, ws)):
                    kind, key = s.split(":")
                    ov = dict(ov)
                    if "marks" in ov:
                        ov["marks"] = v4.marks(ov, t, ws)
                    shots.append(dict(kind=kind, key=key, ov=ov, t0=t, t1=e, chapter=ci, beat=bi, title=ch["title"]))
                bi += 1
                continue
            weights = [1.35 if s.startswith("g:") else 1.0 for s, _ in b["shots"]]
            t = w["start"]
            for (s, ov), k in zip(b["shots"], weights):
                e = t + (w["end"] - w["start"]) * k / sum(weights)
                kind, key = s.split(":")
                shots.append(dict(kind=kind, key=key, ov=ov, t0=t, t1=e, chapter=ci, beat=bi, title=ch["title"]))
                t = e
            bi += 1
    used = {}
    for s in shots:  # a clip used twice carries on from where it stopped
        s["f0"], s["f1"] = round(s["t0"] * FPS), round(s["t1"] * FPS)
        if s["kind"] == "c":
            key = s["key"]
            s["clip"] = key
            s["offset"] = used.get(key, START.get(key, 0.4))
            used[key] = s["offset"] + (s["t1"] - s["t0"]) + 1.0
    for s in shots:
        if s["kind"] == "v":
            s["span"] = s["ov"].get("span", [0.0, 1.0])
    return shots


def video_frames(s, W, H, count):
    """A demonstration recording, played over its span at 0.6x to 1.8x, then holding the last frame."""
    path = REC / f"{s['key']}.mp4"
    total = duration(path)
    a, b = s["span"]
    portion = (b - a) * total
    rate = min(max(portion / (count / FPS * .94), .6), 1.8)
    vf = (f"setpts=(PTS-STARTPTS)/{rate:.4f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,"
          f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:0x0c261c,tpad=stop_mode=clone:stop_duration=60,setsar=1")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a * total:.2f}", "-t", f"{portion:.2f}", "-i", str(path), "-an",
                          "-vf", vf, "-frames:v", str(count), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(count):
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), buf)
        yield last
    p.stdout.close()
    p.wait()


def clip_path(key):
    import os
    d = Path(os.environ.get("TML_FOOTAGE_DIR", P / "assets/footage"))
    # 3 Dec 2026: licensed archival clips (built by archival_os01.py from Wikimedia Commons sources with recorded licences)
    hits = sorted(d.glob(f"{key}_pixabay-*.mp4")) + sorted(d.glob(f"{key}_archival-*.mp4"))
    if not hits:
        raise SystemExit(f"missing footage: {key}")
    return hits[0]


@lru_cache(maxsize=None)
def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True, check=True).stdout)


def clip_frames(s, W, H, count):
    path = clip_path(s["clip"])
    need = count / FPS
    dur = duration(path)
    off = s["offset"]
    slow = ""
    if need > dur - .1:
        # 2 Dec 2026: a clip shorter than its shot is slowed to fit (max 1.4x), never looped (a loop is a visible repeat)
        k = min(need / max(dur - .1, .1), 1.4)
        slow, off = f"setpts=PTS*{k:.4f},", 0
    elif off + need > dur - .1:
        off = max(0, min(off % max(dur, .1), dur - need - .1))
    x = SHORT_X.get(s["clip"], .5) if H > W else .5
    vf = (f"{slow}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{x}:(ih-{H})*0.5,"
          f"fps={FPS},eq=contrast=1.05:saturation=0.88:gamma={LIFT.get(s['clip'], 1.0)},colorbalance=rs=0.045:gs=0.012:bs=-0.04:rm=0.02:bm=-0.025,vignette=PI/5,setsar=1")
    if "_archival-sa-" in path.name:      # CC BY-SA archival still: shown as published (no crop, grade or vignette)
        vf = f"{slow}scale={W}:{H},fps={FPS},setsar=1"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{off:.2f}", "-i", str(path), "-an",
                          "-vf", vf, "-frames:v", str(count), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(count):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), b)
        if last is None:
            raise SystemExit(f"cannot decode {path}")
        yield last
    p.stdout.close()
    p.wait()


def push(im, k, amount=.05, focus=(.5, .5), base=1.0):
    W, H = im.size
    z = base + amount * k
    w, h = W / z, H / z
    x = min(max(focus[0] * W - w / 2, 0), W - w)
    y = min(max(focus[1] * H - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))


# ---------------------------------------------------------------- overlays
def rr(d, box, r=14, a=215, col=(9, 28, 21)):
    d.rounded_rectangle(box, r, fill=col + (a,))


def draw_overlay(W, H, s, t, T_abs, cue, kind):
    """RGBA layer: chapter tag, archive/reconstruction label, source line, lower third, title, caption."""
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    tall = H > W
    ov = s["ov"]
    a = ease(t / .3)
    f = lambda n, w="Medium", face="Inter": font(face, n, w)
    if s.get("chapter_tag") and t < 4.0 and not TALL(kind):
        k = ease(t / .4) * (1 - smooth((t - 3.5) / .5))
        label = f"{s['chapter']}  ·  {s['title']}"
        wd = f(30, "SemiBold").getlength(label) + 56
        rr(d, (48, 40, 48 + wd, 100), a=int(225 * k))
        d.rectangle((48, 40, 56, 100), fill=GOLD + (int(255 * k),))
        d.text((82, 70), label, font=f(30, "SemiBold"), fill=PAPER + (int(255 * k),), anchor="lm")
    if ov.get("label"):
        n = 28 if tall else 25
        wd = f(n).getlength(ov["label"]) + 36
        top = 232 if tall else 40
        x1 = W - 96 if tall else W - 48
        x0 = max(x1 - wd, 90 if tall else 48)
        y = top + (0 if tall else (72 if s.get("chapter_tag") and t < 4 else 0))
        rr(d, (x0, y, x1, y + 50), 10, int(210 * a))
        d.text(((x0 + x1) / 2, y + 25), ov["label"], font=f(n), fill=PAPER + (int(255 * a),), anchor="mm")
    if ov.get("src"):
        src = ov["src"]
        n = 24 if tall else 22
        parts = src.split(" · ") if tall and f(n).getlength(src) > 840 else [src]
        wd = max(f(n).getlength(x) for x in parts) + 34
        y = (1352 if tall else 868) - (len(parts) - 1) * 32
        x = (W - wd) / 2 if tall else 48
        rr(d, (x, y, x + wd, y + 14 + 32 * len(parts)), 8, int(205 * a))
        for i, part in enumerate(parts):
            d.text((x + 17, y + 23 + 32 * i), part, font=f(n), fill=(222, 228, 224, int(255 * a)), anchor="lm")
    if ov.get("lower"):
        big, small = ov["lower"]
        x = 90 if tall else 90
        y = 1080 if tall else 620
        fb, fs = f(76 if len(big) < 10 else 52, "SemiBold", "SourceSerif4"), f(36)
        wd = max(fb.getlength(big), fs.getlength(small)) + 90
        k = ease((t - .25) / .45)
        if k > 0:
            xx = x - (1 - k) * 80
            rr(d, (xx, y, xx + wd, y + 170), 18, int(230 * k))
            d.rectangle((xx, y + 22, xx + 8, y + 148), fill=GOLD + (int(255 * k),))
            d.text((xx + 45, y + 62), big, font=fb, fill=GOLD + (int(255 * k),), anchor="lm")
            d.text((xx + 45, y + 126), small, font=fs, fill=PAPER + (int(255 * k),), anchor="lm")
    if ov.get("title"):
        d.rectangle((0, 0, W, H), fill=(4, 16, 12, int(105 * a)))
        size = 78 if tall else 82
        fnt = f(size, "SemiBold", "SourceSerif4")
        parts_ = ov["title"].split("|")
        words, lines = ov["title"].split(), [""]
        for w in words:
            trial = (lines[-1] + " " + w).strip()
            if lines[-1] and fnt.getlength(trial) > (W - 220 if tall else W * .72):
                lines.append(w)
            else:
                lines[-1] = trial
        if len(parts_) > 1 and not tall:
            lines = parts_
        else:
            lines = [l.replace("|", " ") for l in lines]
        y = H * (.66 if tall else .45) - (len(lines) - 1) * size * .62
        for i, ln in enumerate(lines):
            k = ease((t - .1 - i * .18) / .4)
            d.text((W / 2 + 2, y + i * size * 1.24 + 3), ln, font=fnt, fill=(0, 0, 0, int(170 * k)), anchor="mm")
            d.text((W / 2, y + i * size * 1.24), ln, font=fnt, fill=PAPER + (int(255 * k),), anchor="mm")
    if cue and not ov.get("title") and not ov.get("nocaption") and s["key"] != "end_card":
        n = 50 if tall else 40
        fnt = f(n, "SemiBold")
        lines = cue["lines"]
        wd = max(fnt.getlength(x) for x in lines) + (56 if tall else 52)
        lh = n * 1.32
        top = (1425 if tall else 945) if len(lines) == 2 else (1455 if tall else 975)
        rr(d, ((W - wd) / 2, top, (W + wd) / 2, top + len(lines) * lh + 22), 14, 200 if tall else 185, (8, 24, 18))
        for i, ln in enumerate(lines):
            d.text((W / 2, top + 11 + lh / 2 + i * lh), ln, font=fnt, fill=(255, 255, 255, 255), anchor="mm")
    return im


# ---------------------------------------------------------------- captions
def wrap_chars(text, limit):
    words, lines = text.split(), [""]
    for w in words:
        if lines[-1] and len(lines[-1]) + len(w) + 1 > limit:
            lines.append(w)
        else:
            lines[-1] = (lines[-1] + " " + w).strip()
    return lines


def balance(text, limit):
    if len(text) <= (limit * .75):
        return [text]
    w = text.split()
    opts = [(" ".join(w[:i]), " ".join(w[i:])) for i in range(1, len(w))]
    opts = [o for o in opts if max(map(len, o)) <= limit]
    if not opts:
        return wrap_chars(text, limit)
    return list(min(opts, key=lambda o: abs(len(o[0]) - len(o[1])) - (8 if o[0].endswith((",", ".", ":", "?")) else 0)))


def chunks(text, cap, limit=None):
    """Split a sentence into caption-sized pieces, preferring punctuation near the middle.
    A piece that would need three lines at `limit` characters is split again."""
    if len(text) <= cap and (limit is None or len(balance(text, limit)) <= 2):
        return [text]
    w = text.split()
    mid_ = len(text) / 2
    def cost(i):
        left = " ".join(w[:i])
        bonus = 25 if left.endswith((",", ";", ":", ".", "?")) else (8 if w[i].lower() in ("and", "but", "that", "which", "to", "or", "so", "while", "when") else 0)
        return abs(len(left) - mid_) - bonus
    i = min(range(2, len(w) - 1), key=cost)
    return chunks(" ".join(w[:i]), cap, limit) + chunks(" ".join(w[i:]), cap, limit)


def caption_cues(cues, tall, words):
    """Caption chunks timed by the Whisper word timestamps; a chunk with no matched edge word falls back to character share."""
    limit = 30 if tall else 48
    out = []
    for c, wt in zip(cues, words):
        parts = chunks(c["text"], limit * 2 - 6, limit)
        total = sum(map(len, parts))
        t, k = c["start"], 0
        for n, p_ in enumerate(parts):
            share = (c["end"] - c["start"]) * len(p_) / total
            count = len(p_.split())
            first = wt[k] if k < len(wt) else [None, None, None]
            start = first[1] if n and first[1] is not None else t
            start = max(start, out[-1]["start"] + .3 if out else 0)
            k += count
            last = wt[k - 1] if k - 1 < len(wt) else [None, None, None]
            end = c["end"] if n == len(parts) - 1 else (last[2] if last[2] is not None else start + share)
            end = max(end, start + .5)
            out.append(dict(start=start, end=min(end, c["end"] + .05), lines=balance(p_, limit), beat=c["beat"]))
            t = start + share
    # readability: give fast cues more screen time from the neighbouring gaps (about 20 characters a second)
    for i, c in enumerate(out):
        need = len(" ".join(c["lines"])) / 20
        nxt = out[i + 1]["start"] if i + 1 < len(out) else c["end"] + 1
        c["end"] = max(c["end"], min(c["start"] + need, nxt - .02))
        if c["end"] - c["start"] < need:
            prev = out[i - 1]["end"] if i else 0
            c["start"] = max(prev + .02, c["end"] - need)
    return out


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def write_srt(caps, path):
    out = []
    for i, c in enumerate(caps):
        end = c["end"] + .15
        if i + 1 < len(caps):
            end = min(end, caps[i + 1]["start"] - .001)
        out.append(f"{i + 1}\n{stamp(c['start'])} --> {stamp(end)}\n" + "\n".join(c["lines"]) + "\n")
    path.write_text("\n".join(out))


# ---------------------------------------------------------------- render
def frames_for(s, kind, caps, stills_only=False):
    W, H = ((1080, 1920) if TALL(kind) else (1920, 1080))
    count = s["f1"] - s["f0"]
    dur = count / FPS
    picks = [int(count * .75)] if stills_only else range(count)
    src = None
    if s["kind"] == "c":
        src = clip_frames(s, W, H, count)
    elif s["kind"] == "v":
        src = video_frames(s, W, H, count)
    n = 0
    for i in picks:
        t = i / FPS
        T_abs = (s["f0"] + i) / FPS
        if s["kind"] == "g":
            c = C(W, H, 3)
            graphics.PARAM = s["ov"]
            G[s["key"]](c, t, dur)
            im = c.done()
        else:
            while n <= i:
                im = next(src)
                n += 1
            if s["kind"] == "c":
                im = push(im, i / max(count - 1, 1))
                if s["ov"].get("gfx"):
                    c = C(W, H, -1)
                    graphics.PARAM = s["ov"]
                    G[s["ov"]["gfx"]](c, t, dur)
                    im = im.convert("RGBA")
                    im.alpha_composite(c.done())
        cue = next((c for c in caps if c["start"] - .04 <= T_abs < c["end"] + .14), None)
        im = im.convert("RGBA")
        im.alpha_composite(draw_overlay(W, H, s, t, T_abs, cue, kind))
        yield i, im.convert("RGB")
    if src is not None:
        for _ in src:
            pass


def render_segment(args):
    kind, ci, shots, caps, out, stills_only = args
    W, H = ((1080, 1920) if TALL(kind) else (1920, 1080))
    seg = out / f"seg{ci:02d}.mp4"
    enc = None
    if not stills_only:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                "-i", "-", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "19",
                                "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                                "-threads", "3", str(seg)], stdin=subprocess.PIPE)
    for j, s in enumerate(shots):
        count = s["f1"] - s["f0"]
        for i, im in frames_for(s, kind, caps, stills_only):
            if j == 0 and i < 8 and ci and not stills_only and not TALL(kind):
                im = Image.blend(Image.new("RGB", (W, H), (4, 14, 10)), im, (i + 1) / 9)
            if i == int(count * .75):
                k = .25 if not TALL(kind) else .2
                im.resize((int(W * k), int(H * k))).save(out / "stills" / f"{s['index']:03d}_{s['kind']}_{s['key']}.jpg", quality=85)
            if enc:
                enc.stdin.write(im.tobytes())
    if enc:
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(f"encode failed for chapter {ci}")
    print(f"segment {ci} done ({len(shots)} shots)", flush=True)
    return seg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind")
    ap.add_argument("--chapters", nargs="*", type=int)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    mod = importlib.import_module(f"script_{a.kind}")
    T = json.loads((P / f"audio/{a.kind}/timings.json").read_text())
    shots = build_shots(mod, T)
    seen = set()
    for i, s in enumerate(shots):
        s["index"] = i
        if s["chapter"] not in seen:
            seen.add(s["chapter"])
            s["chapter_tag"] = s["chapter"] > 0
    caps = caption_cues(T["cues"], TALL(a.kind), json.loads((P / f"audio/{a.kind}/word_times.json").read_text()))
    build = P / "build" / a.kind
    (build / "stills").mkdir(parents=True, exist_ok=True)
    if not a.chapters:
        for f in (build / "stills").glob("*.jpg"):
            f.unlink()
    (build / "shots.json").write_text(json.dumps([{k: s[k] for k in ("index", "chapter", "kind", "key", "t0", "t1")} for s in shots], indent=1))
    chs = sorted({s["chapter"] for s in shots})
    jobs = [(a.kind, ci, [s for s in shots if s["chapter"] == ci], caps, build, a.stills)
            for ci in chs if not a.chapters or ci in a.chapters]
    with ProcessPoolExecutor(max_workers=6) as ex:
        list(ex.map(render_segment, jobs))
    if a.stills:
        return
    write_srt(caps, build / f"{a.kind}.srt")
    lst = build / "concat.txt"
    lst.write_text("".join(f"file 'seg{ci:02d}.mp4'\n" for ci in chs))
    if a.out:
        total = shots[-1]["f1"] / FPS
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-i", str(P / f"audio/{a.kind}/mix_master.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "224k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True)
        print("wrote", a.out)


if __name__ == "__main__":
    main()
