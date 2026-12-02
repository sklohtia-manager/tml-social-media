"""Turn an approved episodes/PC-NN/SCRIPT.md into: src/script_pcNN.py (long), src/script_pcNNs.py (Short),
episodes/PC-NN/pixabay_slots.json and episodes/PC-NN-S/pixabay_slots.json.
Storyboard tags: [F] footage slot · [G] graphic drawn over a footage slot · [T] text overlay · [S] source line.
usage: build_episode.py PC-01"""
import json, re, sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
SER = SRC.parent
ep = sys.argv[1]
n = ep.split("-")[1]
md = (SER / "episodes" / ep / "SCRIPT.md").read_text()
long_md, short_md = md.split("## Short", 1)
long_md = long_md.split("## Long documentary", 1)[1]
short_title = re.search(r'"([^"]+)"', short_md.split("\n", 1)[0])[1]
short_md = short_md.split("\n", 1)[1]

CH = {"Cold open": None, "The choice": "The choice", "The cost": "The cost", "Why it happens": "The cost", "The consequence": "The consequence",
      "What the evidence says": "What the evidence says", "A better next decision": "A better next decision", "Warning signs": "A better next decision",
      "Close": "What it really cost"}
STOP = set("a an the of in on at to and or with from for by is it its into over under beside his her their our your one two three four five six "
           "close slow soft from behind no visible details generic unreadable text only faces face partly out frame showing shown".split())
REJ = ["lake", "forest", "bird", "beach", "sea", "mountain", "flower", "cartoon", "animation", "christmas", "baby", "3d", "render", "illustration",
       "robot", "neon", "hologram", "dollar", "dollars", "usd", "euro", "rupee", "mask", "covid-19", "coronavirus", "nurse", "doctor"]


def queries(desc):
    words = [w for w in re.findall(r"[a-z]+", desc.lower()) if w not in STOP and len(w) > 2]
    q = [" ".join(words[:4]), " ".join(words[:3]), " ".join(words[1:4]) if len(words) > 3 else " ".join(words[:2])]
    return list(dict.fromkeys(x for x in q if x)), words[:6]


def parse(body, short):
    chapters, cur, beats, slots, gfx = [], None, [], {}, []
    fi = gi = 0
    blocks = re.split(r"\n(?=### )", body) if not short else [body]
    for blk in blocks:
        if not short:
            head = blk.split("\n", 1)[0].lstrip("# ").strip()
            name = re.sub(r"^\d+b? · ", "", head)
            title = CH.get(name, name)
            if title is None:
                title = "Cold open"
            if not chapters or chapters[-1][0] != title:
                chapters.append([title, []])
        else:
            chapters = chapters or [["Short", []]]
        for para, board in re.findall(r"^(?!>|\*|#|\|)(\S[^\n]+)\n> ([^\n]+)", blk, re.M):
            shots, label, title_ov, src, lower = [], None, None, None, None
            items = [x.strip() for x in board.split(" · ")]
            pending_g = None
            for it in items:
                if it.startswith("[F]"):
                    fi += 1
                    key = f"pc{n}{'s' if short else ''}_f{fi:02d}"
                    q, must = queries(it[3:])
                    slots[key] = {"narration": para[:90], "wanted": it[3:].strip(), "queries": q, "must": [must], "reject": REJ, "prefer": [], "people": True}
                    ov = {}
                    if pending_g:
                        ov["gfx"] = pending_g; pending_g = None
                    shots.append([f"c:{key}", ov])
                elif it.startswith("[G]"):
                    gi += 1
                    gkey = f"pc{n}{'s' if short else ''}_g{gi:02d}"
                    gfx.append((gkey, it[3:].strip(), para))
                    if shots and not shots[-1][1].get("gfx"):
                        shots[-1][1]["gfx"] = gkey
                    else:
                        pending_g = gkey
                elif it.startswith("[T]"):
                    t = it[3:].strip()
                    if t.startswith('"Illustrative') or t.startswith('"Hypothetical') or t.startswith('"Illustration') or t.startswith('"Example'):
                        label = t.strip('"').split("·")[0].strip() if "story" in t else t.strip('"')
                    elif t.startswith("title"):
                        title_ov = re.search(r"\*(.+)\*", t)[1]
                    elif t.startswith('"National Debt Helpline'):
                        lower = ("National Debt Helpline", "ndh.org.au · free and confidential")
                    elif "closing line" in t or "question card" in t:
                        title_ov = para
                    else:
                        label = t.strip('"')
                elif it.startswith("[S]"):
                    src = "Source: " + it[3:].strip()
                elif it.startswith("brand"):
                    shots.append(["g:end_card_s" if short else "g:end_card", {}])
            if pending_g:  # graphic with no footage in this beat: give it its own background slot
                fi += 1
                key = f"pc{n}{'s' if short else ''}_f{fi:02d}"
                q, must = queries(para)
                slots[key] = {"narration": para[:90], "wanted": "background for a graphic: " + para[:60], "queries": q, "must": [must], "reject": REJ,
                              "prefer": [], "people": False}
                shots.append([f"c:{key}", {"gfx": pending_g}])
            if not shots:  # text-only beat (title, question, closing line): footage from the storyboard description
                fi += 1
                key = f"pc{n}{'s' if short else ''}_f{fi:02d}"
                desc = re.sub(r"\*.+?\*|\[T\]|title|closing line|question card|over footage|over", " ", board)
                q, must = queries(desc if len(desc.split()) > 2 else para)
                slots[key] = {"narration": para[:90], "wanted": desc.strip() or para[:60], "queries": q, "must": [must], "reject": REJ, "prefer": [], "people": True}
                shots.append([f"c:{key}", {}])
            first = shots[0][1]
            if label: first["label"] = label
            if title_ov: first["title"] = title_ov
            if lower: first["lower"] = lower
            if src:
                for s in shots:
                    s[1]["src"] = src
            chapters[-1][1].append({"text": para, "shots": shots})
    return [c for c in chapters if c[1]], slots, gfx


def write(kind, chapters, slots, proj):
    out = [f'"""{ep}{" Short" if kind.endswith("s") else ""}: generated by build_episode.py from episodes/{ep}/SCRIPT.md (do not edit by hand)."""',
           "def B(text, shots, pause=0.42):", "    return dict(text=text, shots=[s if isinstance(s, tuple) else (s, {}) for s in shots], pause=pause)", "",
           "CHAPTERS = ["]
    for title, beats in chapters:
        out.append(f"    dict(title={title!r}, beats=[")
        for i, b in enumerate(beats):
            pause = 4.0 if any("end_card" in s for s, _ in b["shots"]) else (0.9 if i == len(beats) - 1 else 0.42)
            shots = ", ".join(f"({s!r}, {o!r})" for s, o in b["shots"])
            out.append(f"        B({b['text']!r}, [{shots}], {pause}),")
        out.append("    ]),")
    out.append("]")
    (SRC / f"script_{kind}.py").write_text("\n".join(out) + "\n")
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "pixabay_slots.json").write_text(json.dumps({"project": proj.name, "footage_dir": "assets/footage", "register": "asset_licence_register.csv",
                                                          "region": "au-neutral", "slots": slots}, indent=1))


lc, ls, lg = parse(long_md, False)
sc, ss, sg = parse(short_md, True)
write(f"pc{n}", lc, ls, SER / "episodes" / ep)
write(f"pc{n}s", sc, ss, SER / "episodes" / f"{ep}-S")
json.dump({"long": lg, "short": sg, "short_title": short_title}, open(SER / "episodes" / ep / "graphics_todo.json", "w"), indent=1)
words = lambda ch: sum(len(b["text"].split()) for _, bs in ch for b in bs)
print(f"{ep}: {len(lc)} chapters, {sum(len(b) for _, b in lc)} beats, {len(ls)} footage slots, {len(lg)} graphics, {words(lc)} words · "
      f"Short: {sum(len(b) for _, b in sc)} beats, {len(ss)} slots, {len(sg)} graphics, {words(sc)} words")
