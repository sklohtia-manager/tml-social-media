"""TML Global Media Production Standard V5, PRE-RENDER gate: storyboard and visual-coverage check (3 Dec 2026).
Runs before any frame is rendered (gate_render.sh), from the same timeline render.py uses. Read-only apart from its reports.
usage: TML_PROJECT=../episodes/ID python storyboard.py KIND PROJECT [--no-sheet]      exit 1 on any FAIL

Checks (each finding is FAIL, WARN or OK; FAIL blocks the render):
  T  TIMESTAMPS   script words matched to recogniser word timestamps (FAIL < 75 %); a cue or reveal anchored on an
                  interpolated (unmatched) word is a WARN (the cut may land off the word).
  C  COVERAGE     every sentence of narration lies under a planned visual; every footage/archival shot states what it shows
                  (Pixabay pick reason + slot line, or the archival sidecar 'subject'); a graphic states its purpose (docstring).
  E  ESSENTIAL    a beat that tells a dated real-world event (a year plus announce/said/signed/declared...) needs real imagery:
                  at least one footage/archival shot whose description names a person, place or body from that beat and does
                  not describe itself as generic/illustrative/stand-in footage.
                  A script may also list ESSENTIAL = ['phrase', ...]: beats containing a phrase need footage/archival.
  M  MISPLACED    a clip picked for one narration line (its Pixabay slot) used under a different line that appears elsewhere
                  in the script and never under its own: WARN that the per-shot editorial review must clear (or the shot states a 'why').
                  Relevance is a judgement, so the binding check is the signed review in editorial_qa.py.
  F  FIGURES      a graphic shown while two or more sentences with figures are spoken has no spoken reveal marks = FAIL
                  (V5: progressive financial graphics); a beat with two or more sentences of figures and no graphic = FAIL.
  H  HOLDS        from pacing_check.py (V4 limits: long warn > 6 s / fail > 9 s; Shorts warn > 3 s / fail > 4.5 s),
                  justified holds ({'hold': 'reason'}) are allowed; SPAN of 4+ sentences without marks = FAIL (crossing).
  X  CROSSING     a single visual whose description matches the first sentence it covers but none of the later ones = WARN.
Writes output/<ID>_storyboard_<KIND>.md/.json and build/storyboard_<KIND>.jpg (one frame per shot, narration underneath),
the sheet the editorial reviewer signs off in output/<ID>_editorial_review_<VERSION>.md (see editorial_qa.py)."""
import importlib, json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render, v4

P = Path(os.environ["TML_PROJECT"]).resolve()
kind, project = sys.argv[1], sys.argv[2]
tall = kind.endswith("s")
mod = importlib.import_module(f"script_{kind}")
T = json.loads((P / f"audio/{kind}/timings.json").read_text())
words = v4.load_words(P, kind)
cues = T["cues"]
BRAND = re.compile(r"\bTwo Market Ledger\b|\bTwo Nations\b", re.I)          # the channel name is not a figure
NUM = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|"
                 r"ninety|hundred|thousand|million|billion|per cent|percent)\b", re.I)
EVENT = re.compile(r"\b(announce[sd]?|announcing|declared?s?|signed|signs|said|introduced?s?|ordered|passed|launched)\b", re.I)
YEAR = re.compile(r"\b(1[89]\d\d|20\d\d)\b|\b(nineteen|twenty) (ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
                  r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|o \w+|oh \w+)\b|\btwenty (twenty|thirty)( \w+)?\b", re.I)
STOP = set("the a an and or but of to in on at for from by with this that these those it its is was are were be been being as into over "
           "your you our we they their his her he she them there here what when where which who why how not no yes one can will would".split())
stem = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())[:5]
toks = lambda s: {stem(w) for w in re.findall(r"[A-Za-z][A-Za-z'-]+|\d+", s or "") if w.lower() not in STOP and len(stem(w)) >= 3}


def proper(text):
    """capitalised words that are not sentence-initial: people, places, bodies (India, Melbourne, Premier, ASIC ...)"""
    out = set()
    for sent in re.split(r"(?<=[.!?:;])\s+", text):
        ws = re.findall(r"[A-Za-z][A-Za-z'-]+", sent)
        out |= {stem(w) for w in ws[1:] if w[0].isupper() and w.lower() not in STOP}
        if ws and ws[0][0].isupper() and re.match(r"^[A-Z][a-z]+,", sent.strip()):      # 'India, twenty sixteen:' style openers
            out.add(stem(ws[0]))
    return out


# ------------------------------------------------------------------ descriptions of every shot
slots = json.loads((P / "pixabay_slots.json").read_text()).get("slots", {}) if (P / "pixabay_slots.json").exists() else {}
picks = json.loads((P / "footage_picks.json").read_text()).get("picks", {}) if (P / "footage_picks.json").exists() else {}
import graphics


def describe(s):
    k = s["key"]
    if s["kind"] == "c":
        try:
            f = render.clip_path(k)
        except SystemExit:
            return None, "missing clip file"
        if "_archival-" in f.name:
            side = f.with_suffix(".json")
            if not side.exists():
                return None, "archival clip without licence sidecar"
            d = json.loads(side.read_text())
            return (d.get("subject") or d.get("provider_key", "")), None
        sl, pk = slots.get(k, {}), picks.get(k, {})
        text = " ".join(x for x in (sl.get("wanted"), pk.get("reason")) if x)    # what the clip SHOWS (not the line it was picked for)
        return (text or None), (None if text else "footage has no recorded slot or pick reason")
    if s["kind"] == "v":
        return f"screen recording {k}", None
    fn = graphics.G.get(k)
    if fn is None:
        return None, "graphic not found"
    return (fn.__doc__ or "").strip() or None, (None if fn.__doc__ else "graphic has no stated purpose (docstring)")


# ------------------------------------------------------------------ build the plan
rows = []
def add(level, code, s, msg):
    rows.append(dict(level=level, code=code, shot=(f"{s['kind']}:{s['key']}" if s else "-"),
                     time=(f"{s['t0']:.1f}-{s['t1']:.1f}" if s else "-"), finding=msg))

try:
    shots = render.build_shots(mod, T, words)
except (ValueError, SystemExit) as e:
    add("FAIL", "T", None, f"timeline cannot be built: {e}")
    shots = []

# T: timestamps
if words:
    matched = sum(1 for ws in words for w in ws if w[1] is not None)
    total = sum(len(ws) for ws in words)
    ratio = matched / max(total, 1)
    add("FAIL" if ratio < .75 else "OK", "T", None, f"{matched}/{total} script words have recogniser timestamps ({ratio:.0%})")
    # anchors on interpolated words
    for bi_, ch_b in enumerate([b for ch in mod.CHAPTERS for b in ch["beats"]]):
        cis = [ci for ci, c in enumerate(cues) if c["beat"] == bi_]
        raw = [(v4.norm(w), a) for ci in cis for (w, a, e) in (words[ci] if ci < len(words) else [])]
        for sh, ov in ch_b["shots"]:
            for ph in ([ov.get("at")] if ov.get("at") else []) + list(ov.get("marks", []) if isinstance(ov.get("marks"), list) and ov.get("marks") and isinstance(ov["marks"][0], str) else []):
                p = [v4.norm(x) for x in ph.split() if v4.norm(x)]
                hit = next((i for i in range(len(raw) - len(p) + 1) if [w for w, _ in raw[i:i + len(p)]] == p), None)
                if hit is not None and raw[hit][1] is None:
                    add("WARN", "T", None, f"anchor '{ph}' ({sh}) sits on an interpolated word time")
else:
    add("FAIL", "T", None, "no word timestamps (word_times.json missing)")

# C: coverage and descriptions
desc = {}
for s in shots:
    d, err = describe(s)
    desc[id(s)] = d or ""
    if err and not s["key"].startswith("end_card"):
        add("FAIL" if s["kind"] in "cv" else "WARN", "C", s, err)
for c in cues:
    mid = (c["start"] + c["end"]) / 2
    if not any(s["t0"] <= mid < s["t1"] for s in shots):
        add("FAIL", "C", None, f"no visual planned under “{c['text'][:60]}”")

# E: essential imagery
ESS = [x.lower() for x in getattr(mod, "ESSENTIAL", [])]
beats = [b for ch in mod.CHAPTERS for b in ch["beats"]]
for bi_, b in enumerate(beats):
    text = b["text"]
    event = bool(YEAR.search(text) and EVENT.search(text)) or any(x in text.lower() for x in ESS)
    if not event:
        continue
    names = proper(text)
    real = [s for s in shots if s["beat"] == bi_ and s["kind"] in "cv"]
    GENERIC = re.compile(r"\b(generic|illustrative|not a specific|stand-?in|representative|any city|stock)\b", re.I)
    ok = [s for s in real if names & toks(desc[id(s)]) and not GENERIC.search(desc[id(s)])]   # must be specific, not a stand-in
    if not ok:
        s0 = next((s for s in shots if s["beat"] == bi_), None)
        why = "no footage or archival at all" if not real else f"footage does not show anything named in the beat ({', '.join(sorted(names)) or 'no names'})"
        add("FAIL", "E", s0, f"ESSENTIAL IMAGERY missing for a dated real event: “{text[:70]}”: {why}")
    else:
        add("OK", "E", ok[0], f"real imagery for “{text[:50]}”")

# M: misplaced clips
beat_text = [v4.norm(b["text"]) for b in beats]
for s in shots:
    if s["kind"] != "c" or s["key"] not in slots:
        continue
    line = v4.norm(slots[s["key"]].get("narration", ""))
    if len(line) < 12:
        continue
    here = line in beat_text[s["beat"]]
    elsewhere = [i for i, t in enumerate(beat_text) if line in t and i != s["beat"]]
    if not here and elsewhere:
        own = any(x["key"] == s["key"] and x["beat"] in elsewhere for x in shots)
        if own:      # also shown under its own line: a deliberate callback or continuation
            add("WARN", "M", s, f"clip for “{slots[s['key']]['narration'][:40]}” (beat {elsewhere[0] + 1}) reused under beat {s['beat'] + 1}: check it still fits")
        elif s["ov"].get("why"):     # the editor states why the clip fits its new line
            add("OK", "M", s, f"clip moved from beat {elsewhere[0] + 1}: {s['ov']['why']}")
        else:                        # relevance is a judgement: flagged for the mandatory per-shot editorial review
            add("WARN", "M", s, f"REVIEW: clip picked for “{slots[s['key']]['narration'][:45]}” (beat {elsewhere[0] + 1}) is used under beat "
                                f"{s['beat'] + 1} and never under its own line; confirm it shows what is said here, or give the shot a 'why'")

# F: progressive figures
for bi_, b in enumerate(beats):
    bc = [c for c in cues if c["beat"] == bi_]
    fig = [c for c in bc if NUM.search(BRAND.sub("", c["text"])) and not YEAR.search(c["text"])]
    bs = [s for s in shots if s["beat"] == bi_]
    if len(fig) >= 2 and not any(s["kind"] == "g" and not s["key"].startswith("end_card") for s in bs):
        add("FAIL", "F", bs[0] if bs else None, f"{len(fig)} sentences of figures with no graphic")
for s in shots:
    if s["kind"] != "g" or s["key"].startswith("end_card") or s["ov"].get("hold"):
        continue
    inside = [c for c in cues if c["start"] < s["t1"] - .3 and c["end"] > s["t0"] + .3 and NUM.search(BRAND.sub("", c["text"])) and not YEAR.search(c["text"])]
    if len(inside) >= 2 and not s["ov"].get("marks"):
        add("FAIL", "F", s, f"graphic under {len(inside)} sentences of figures has no spoken reveal marks (not progressive)")

# H: holds and spans (pacing_check.py, the V4 engine check)
subprocess.run([sys.executable, str(Path(__file__).parent / "pacing_check.py"), kind, project], check=True, capture_output=True)
pj = json.loads((P / "output" / f"{project}_pacing_{kind}.json").read_text())
for lv, tm, sh, msg in pj["rows"]:
    if msg.startswith("HOLD") and lv in ("FAIL", "WARN"):
        rows.append(dict(level=lv, code="H", shot=sh, time=tm.replace("s", "").replace(" ", ""), finding=msg))
    elif msg.startswith("SPAN"):
        n = int(re.search(r"over (\d+)", msg).group(1))
        rows.append(dict(level="FAIL" if n >= 4 else "WARN", code="H", shot=sh, time=tm.replace("s", "").replace(" ", ""),
                         finding=msg + (" (crosses unrelated narration)" if n >= 4 else "")))
    elif msg.startswith(("MIDWORD", "NUMBER")):
        rows.append(dict(level="WARN", code="H", shot=sh, time=tm.replace("s", "").replace(" ", ""), finding=msg))

# X: crossing (description matches the first sentence only)
for s in shots:
    if s["ov"].get("hold") or s["ov"].get("marks") or s["key"].startswith("end_card"):
        continue
    inside = [c for c in cues if c["start"] < s["t1"] - .3 and c["end"] > s["t0"] + .3]
    if len(inside) >= 2:
        dt = toks(desc[id(s)])
        hits = [bool(dt & toks(c["text"])) for c in inside]
        if hits[0] and not any(hits[1:]):
            add("WARN", "X", s, f"visual matches “{inside[0]['text'][:40]}” but carries on under {len(inside) - 1} later sentence(s)")

n_fail = sum(r["level"] == "FAIL" for r in rows)
n_warn = sum(r["level"] == "WARN" for r in rows)
verdict = "FAIL" if n_fail else ("WARN" if n_warn else "PASS")
out = P / "output"; out.mkdir(exist_ok=True)
(out / f"{project}_storyboard_{kind}.json").write_text(json.dumps(dict(standard="V5", result=verdict, fail=n_fail, warn=n_warn, rows=rows,
    shots=[dict(id=f"S{i:02d}", key=s["key"], kind=s["kind"], t0=round(s["t0"], 2), t1=round(s["t1"], 2), beat=s["beat"],
                hold=s["ov"].get("hold"), marks=[round(x, 2) for x in s["ov"].get("marks", [])] if isinstance(s["ov"].get("marks"), list) else [],
                description=desc[id(s)][:200]) for i, s in enumerate(shots, 1)]), indent=1))
md = [f"# {project} storyboard and visual-coverage check ({kind}), Standard V5 pre-render", "",
      f"**Result: {verdict}**  ·  {len(shots)} shots  ·  {n_fail} FAIL, {n_warn} WARN  ·  sheet: `build/storyboard_{kind}.jpg`", "",
      "| Level | Check | Time | Shot | Finding |", "|---|---|---|---|---|"]
md += [f"| {r['level']} | {r['code']} | {r['time']} | `{r['shot']}` | {r['finding']} |" for r in rows if r["level"] != "OK"]
md += ["", "Passed checks:", ""] + [f"- {r['code']}: {r['finding']}" for r in rows if r["level"] == "OK"]
(out / f"{project}_storyboard_{kind}.md").write_text("\n".join(md) + "\n")


# ------------------------------------------------------------------ storyboard sheet
def sheet():
    from PIL import Image, ImageDraw, ImageFont
    import kit
    W, H = (1080, 1920) if tall else (1920, 1080)
    tw, th = (216, 384) if tall else (384, 216)
    cols = 8 if tall else 5
    cell_h = th + 120
    rows_n = (len(shots) + cols - 1) // cols
    im = Image.new("RGB", (cols * tw, rows_n * cell_h), (14, 14, 14))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "assets/fonts/Inter.ttf"), 13)
    bad = {r["shot"]: r["level"] for r in rows if r["level"] in ("FAIL", "WARN") and r["shot"] != "-"}
    for i, s in enumerate(shots):
        x, y = (i % cols) * tw, (i // cols) * cell_h
        mid = (s["t1"] - s["t0"]) / 2
        try:
            if s["kind"] == "g":
                graphics.PARAM.clear()
                if isinstance(s["ov"].get("marks"), list):
                    graphics.PARAM["marks"] = s["ov"]["marks"]
                c = kit.C(W, H, 3); graphics.G[s["key"]](c, max(mid, s["t1"] - s["t0"] - .4), s["t1"] - s["t0"]); fr = c.done()
                fr = fr if isinstance(fr, Image.Image) else Image.fromarray(fr)
            elif s["kind"] == "c":
                p = render.clip_path(s["key"])
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s.get('offset', 0) + mid:.2f}", "-i", str(p), "-frames:v", "1",
                                      "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}", "-f", "rawvideo",
                                      "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                fr = Image.frombytes("RGB", (tw, th), raw) if len(raw) == tw * th * 3 else Image.new("RGB", (tw, th), (60, 0, 0))
            else:
                fr = Image.new("RGB", (tw, th), (30, 30, 60))
        except Exception as e:                         # a sheet frame that cannot be drawn is itself a finding
            fr = Image.new("RGB", (tw, th), (90, 0, 0)); add("WARN", "C", s, f"storyboard frame not drawable: {e}")
        im.paste(fr.convert("RGB").resize((tw, th)), (x, y))
        tag = bad.get(f"{s['kind']}:{s['key']}")
        if tag:
            d.rectangle((x, y, x + tw - 1, y + th - 1), outline=(230, 40, 40) if tag == "FAIL" else (240, 180, 40), width=4)
        said = " ".join(c["text"] for c in cues if c["start"] < s["t1"] - .2 and c["end"] > s["t0"] + .2)
        d.text((x + 4, y + th + 3), f"S{i + 1:02d} {s['t0']:.1f}-{s['t1']:.1f}s {s['kind']}:{s['key']}", fill=(255, 220, 0), font=f)
        lines, cur = [], ""
        for w in said.split():
            if len(cur) + len(w) > (30 if tall else 54):
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        for j, l in enumerate(lines[:6]):
            d.text((x + 4, y + th + 20 + j * 16), l, fill=(225, 225, 225), font=f)
    (P / "build").mkdir(exist_ok=True)
    im.save(P / f"build/storyboard_{kind}.jpg", quality=82)


if "--no-sheet" not in sys.argv and shots:
    sheet()
print(f"storyboard {project} {kind}: {verdict} · {len(shots)} shots · {n_fail} FAIL, {n_warn} WARN")
sys.exit(1 if n_fail else 0)
