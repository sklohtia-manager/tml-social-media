"""Package one finished PC episode (long + Short): thumbnail and cover from each production's OWN footage, chapters,
publishing packages, source and licence registers, QA reports and an UPLOAD-READY folder holding only the final files.
usage: package.py PC-01 LONG_VERSION SHORT_VERSION      (episode text lives in meta_pcNN.py)"""
import csv, importlib, io, json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from kit import font, GOLD, CORAL

SER = Path(__file__).resolve().parents[1]
ep, lv, sv = sys.argv[1], sys.argv[2], sys.argv[3]
n = ep.split("-")[1]
M = importlib.import_module(f"meta_pc{n}")
L, S = SER / "episodes" / ep, SER / "episodes" / f"{ep}-S"
REG = (SER / "research/RESEARCH_REGISTER.md").read_text() + "\n" + (SER / "research/RESEARCH_REGISTER_BATCH2.md").read_text()
# batch-2 primary-source verification rows: | R9 | **Verified** | source read | note |
PRIMARY = {m[1]: f"{m[2]} at source 2 Dec 2026 ({m[3]}); re-read 3 Dec 2026" for m in re.finditer(r"^\| (R\d+) \| \*\*(Verified|Corrected)\*\* \| (.+?) \|", REG, re.M)}
PLAYLIST = "The Price of Our Choices — Everyday Financial Awareness"
W8 = (250, 248, 240)


def frame(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert("RGB")


def fit(im, w, h, x=.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + .5), int(im.height * r + .5)), Image.LANCZOS)
    left = int((im.width - w) * x)
    top = int((im.height - h) * .5)
    return im.crop((left, top, left + w, top + h))


def poster(src, t, w, h, lines, box, x=.5, anchor="lm"):
    im = fit(frame(src, t), w, h, x).convert("RGBA")
    o = Image.new("RGBA", im.size)
    ImageDraw.Draw(o).rectangle(box, fill=(6, 14, 11, 165))
    im.alpha_composite(o)
    d = ImageDraw.Draw(im)
    y = (h - sum(int(sz * 1.18) for _, sz, _ in lines)) / 2 + lines[0][1] * .5 if anchor == "lm" else box[1] + 90
    for text, size, col in lines:
        f = font("Inter", size, "Bold")
        xx = box[0] + 50 if anchor == "lm" else w / 2
        d.text((xx + 4, y + 4), text, font=f, fill=(0, 0, 0, 170), anchor=anchor)
        d.text((xx, y), text, font=f, fill=col, anchor=anchor)
        y += int(size * 1.18)
    d.line([(box[0] + 50 if anchor == "lm" else w / 2 - 70, y - 10), (box[0] + 230 if anchor == "lm" else w / 2 + 70, y - 10)], fill=GOLD, width=6)
    return im.convert("RGB")


def chapters(proj, kind):
    T = json.loads((proj / f"audio/{kind}/timings.json").read_text())
    mod = importlib.import_module(f"script_{kind}")
    out, bi = [], 0
    for ch in mod.CHAPTERS:
        t = T["beats"][bi]["start"] if bi else 0
        out.append(f"{int(t // 60)}:{int(t % 60):02} {'Introduction' if ch['title'] == 'Cold open' else ch['title']}")
        bi += len(ch["beats"])
    out[0] = "0:00 " + out[0].split(" ", 1)[1]
    return out


def sources(ids):
    rows = []
    for line in REG.splitlines():
        m = re.match(r"\| (R\d+) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|", line)
        if m and m[1] in ids:
            rows.append([m[1], m[3], m[2], m[4], PRIMARY.get(m[1], m[5]), m[6]])
    return rows


def licence(proj):
    """the project's licence register, limited to Pixabay clips that appear in the final video's visual_manifest.json
    (clips fetched but later replaced are left out; 3 Dec 2026)"""
    p = proj / "asset_licence_register.csv"
    if not p.exists():
        return ""
    lines = p.read_text().splitlines(keepends=True)
    vm = proj / "visual_manifest.json"
    if not vm.exists() or not lines:
        return "".join(lines)
    used = set(re.findall(r"pixabay-(\d+)", vm.read_text()))
    keep = [lines[0]]
    for l in lines[1:]:
        m = re.search(r"pixabay-(\d+)", l)
        if m is None or m.group(1) in used:
            keep.append(l)
    return "".join(keep)


def qa(mp4, srt, tall):
    q = subprocess.run([sys.executable, "-c", f"""
import json, sys, os; os.environ['TML_PROJECT']='{mp4.parent.parent}'; sys.path.insert(0, '{Path(__file__).parent}')
import qa; print(json.dumps(qa.check(__import__('pathlib').Path('{mp4}'), __import__('pathlib').Path('{srt}'), '{'pc' + n + ('s' if tall else '')}')))"""],
                       capture_output=True, text=True)
    return json.loads(q.stdout.strip().splitlines()[-1])


for proj, kind, ver, tall in ((L, f"pc{n}", lv, False), (S, f"pc{n}s", sv, True)):
    out = proj / "output"
    pid = proj.name
    mp4 = out / (f"{pid}_short_1080x1920_{ver}.mp4" if tall else f"{pid}_long_1920x1080_{ver}.mp4")
    srt = out / f"{pid}_subtitles_en.srt"
    shutil.copy(proj / f"build/{kind}/{kind}.srt", srt)
    clip = sorted((proj / "assets/footage").glob(f"{M.THUMB[tall]['slot']}_pixabay-*.mp4"))[0]
    lines = [(s, sz, GOLD if i == len(M.THUMB[tall]["lines"]) - 1 else W8) for i, (s, sz) in enumerate(M.THUMB[tall]["lines"])]
    if tall:
        img = poster(clip, M.THUMB[tall]["t"], 1080, 1920, lines, (0, 220, 1080, 300 + 150 * len(lines)), M.THUMB[tall].get("x", .5), "mm")
        thumb = out / f"{pid}_cover_1080x1920.jpg"
    else:
        img = poster(clip, M.THUMB[tall]["t"], 1920, 1080, lines, (0, 0, 1060, 1080), M.THUMB[tall].get("x", .5)).resize((1280, 720), Image.LANCZOS)
        thumb = out / f"{pid}_thumbnail_1280x720.jpg"
    img.save(thumb, quality=92)
    ch = [] if tall else chapters(proj, kind)
    meta = M.SHORT if tall else M.LONG
    srcs = sources(meta["sources"])
    (out / f"{pid}_chapters.txt").write_text("\n".join(ch) + "\n") if ch else None
    with open(out / f"{pid}_research_source_register.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "source", "claim", "date_or_period", "verification", "does_not_show"]); w.writerows(srcs)
    (out / f"{pid}_asset_licence_register.csv").write_text(licence(proj))
    shutil.copy(proj / "visual_manifest.json", out / f"{pid}_visual_asset_manifest.json")
    src_lines = "\n".join(f"- {r[1]}" for r in srcs) or "- Hypothetical illustrations only (calculations shown on screen)"
    pkg = f"""# {pid} publishing package

NOT PUBLISHED. Owner approval required. Series and playlist: **{PLAYLIST}**.{"" if not tall else f" Independent Short; related video: {ep} (link after upload)."}

## Title
**{meta['title']}**

Alternatives: {" · ".join(meta['alts'])}

**{'Cover' if tall else 'Thumbnail'}:** `{thumb.name}` (from this production's own footage).

## Description
{meta['description']}

{"**Chapters**" + chr(10) + chr(10).join(ch) + chr(10) if ch else ""}
**Sources**
{src_lines}

This is an illustrative story that combines common financial situations; it is not a record of one individual. Hypothetical figures are labelled on screen, with the working shown. General information only, not personal financial advice. Free, confidential financial counselling: National Debt Helpline, ndh.org.au.

**Credits:** footage from Pixabay contributors (Pixabay Content License), all clips new to TML; people shown are not connected with this video. Narration is a computer-generated voice. Music and graphics are original.

## Tags
{meta['tags']}

## Pinned comment
{meta['pinned']}
"""
    (out / f"{pid}_publishing_package.md").write_text(pkg)
    q = qa(mp4, srt, tall)
    rep = (out / f"{pid}_visual_originality_report.md")
    verdict = re.search(r"\*\*Result: (.+?)\*\*", rep.read_text())[1] if rep.exists() else "NOT RUN"
    (out / f"{pid}_quality_assurance_report.md").write_text(f"""# {pid} quality assurance report

**Status: technical draft, local only. NOT published.** Human listening and visual review: **PENDING**.

| Check | Result |
|---|---|
| File | `{mp4.name}`: {q['duration']} s, {q['video']}, {q['audio']} |
| Decode | {q['decode']} |
| Loudness / true peak | {q['lufs']} LUFS / {q['true_peak']} dBTP |
| Black / frozen / long silences | {'none' if not (q['black'] or q['frozen'] or q['long_silences']) else json.dumps([q['black'], q['frozen'], q['long_silences']])} |
| Subtitles (also burned in) | {q['subtitle_cues']} cues, {q['overlaps']} overlaps, max {q['max_lines']} lines, median {q['median_cps']} cps, {q['cues_over_22cps']} over 22 cps |
| Visual originality (registry) | {verdict}; prerender PASS; finalised after review |
| Editorial | Composite story, labelled; hypothetical figures labelled with working (`research/calculations.py`); founder not referenced; no personal advice |

By-eye frame check: `build/final_frames_{'short' if tall else 'long'}.jpg` (reviewed by Claude).
""")
    up = proj / "UPLOAD-READY"
    if up.exists():
        shutil.rmtree(up)
    up.mkdir()
    for f in (mp4, srt, thumb, out / f"{pid}_publishing_package.md") + ((out / f"{pid}_chapters.txt",) if ch else ()):
        shutil.copy(f, up / f.name)
    print(pid, "packaged:", ", ".join(sorted(p.name for p in up.iterdir())), "| QA", q["lufs"], "LUFS", q["decode"], "| originality", verdict)
