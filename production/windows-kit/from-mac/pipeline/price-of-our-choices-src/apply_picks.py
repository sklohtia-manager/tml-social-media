"""Apply footage picks to a generated script: picked slots stay as footage; an unpicked slot that carries a graphic becomes
that graphic on the dark brand background; SPECIAL maps a slot to its own graphic; any other unpicked slot is dropped and its
narration joins the neighbouring beat (same chapter), so no scene repeats and nothing off-topic is used.
usage: apply_picks.py pc01 ../episodes/PC-01 [slot=graphic ...]"""
import ast, json, sys
from pathlib import Path
kind, proj = sys.argv[1], Path(sys.argv[2])
special = dict(a.split("=") for a in sys.argv[3:])
picks = json.loads((proj / "footage_picks.json").read_text())["picks"]
src = Path(__file__).parent / f"script_{kind}.py"
ns = {}
exec(src.read_text(), ns)
chapters = ns["CHAPTERS"]
for ch in chapters:
    keep = []
    for b in ch["beats"]:
        shots = []
        for s, ov in b["shots"]:
            if s.startswith("c:") and s[2:] not in picks:
                slot = s[2:]
                if slot in special:
                    shots.append((f"g:{special[slot]}", {k: v for k, v in ov.items() if k not in ("gfx", "lower")}))
                elif ov.get("gfx"):
                    shots.append((f"g:{ov['gfx']}", {k: v for k, v in ov.items() if k != "gfx"}))
                continue
            shots.append((s, ov))
        if shots:
            if b.get("_carry"):
                pass
            keep.append({"text": b["text"], "shots": shots, "pause": b["pause"], "lost": [o for s, o in b["shots"] if s.startswith("c:") and s[2:] not in picks]})
        elif keep:
            keep[-1]["text"] += " " + b["text"]
            keep[-1]["pause"] = b["pause"]
        else:
            b["_orphan"] = True
            keep.append({"text": b["text"], "shots": [], "pause": b["pause"]})
    # orphans at the start of a chapter join the next beat
    out = []
    pre = ""
    for b in keep:
        if not b["shots"]:
            pre += b["text"] + " "
            continue
        b["text"] = pre + b["text"]; pre = ""
        # carry title/label/src/lower from dropped shots onto the first remaining shot
        for o in b.pop("lost", []):
            for kk in ("title", "label", "src", "lower"):
                if kk == "lower" and b["shots"][0][0].endswith("_ndh"):
                    continue
                if kk in o and kk not in b["shots"][0][1]:
                    b["shots"][0] = (b["shots"][0][0], {**b["shots"][0][1], kk: o[kk]})
        out.append(b)
    if pre:
        out[-1]["text"] += " " + pre.strip()
    ch["beats"] = out
lines = [f'"""{kind}: generated script with footage picks applied (apply_picks.py)."""',
         "def B(text, shots, pause=0.42):", "    return dict(text=text, shots=[s if isinstance(s, tuple) else (s, {}) for s in shots], pause=pause)", "", "CHAPTERS = ["]
for ch in chapters:
    lines.append(f"    dict(title={ch['title']!r}, beats=[")
    for b in ch["beats"]:
        lines.append(f"        B({b['text']!r}, [{', '.join(f'({s!r}, {o!r})' for s, o in b['shots'])}], {b['pause']}),")
    lines.append("    ]),")
lines.append("]")
src.write_text("\n".join(lines) + "\n")
n = sum(len(ch["beats"]) for ch in chapters)
c = sum(1 for ch in chapters for b in ch["beats"] for s, _ in b["shots"] if s.startswith("c:"))
g = sum(1 for ch in chapters for b in ch["beats"] for s, _ in b["shots"] if s.startswith("g:"))
for ch in chapters:
    for b in ch["beats"]:
        if len(b["text"].split()) > 55:
            print(f"WARNING long hold ({len(b['text'].split())} words on {len(b['shots'])} shot(s)): {b['text'][:60]}")
print(f"{kind}: {n} beats, {c} footage shots, {g} graphic/brand shots")
