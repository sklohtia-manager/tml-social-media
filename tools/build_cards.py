#!/usr/bin/env python3
"""Rebuild the pre-rendered branded topic cards from ops/topic-cards.json (owner template rules, 27 Nov 2026).

Cards carry the actual topic as the headline and one plain takeaway. No statistics (so they never go stale), no
signature question. Usage: python3 tools/build_cards.py [--only <topic>] [--edition <edition>]
(overwrites images/cards/card-*.jpg). The "brief" edition (TML Daily Brief, strategy v3.0) covers every topic,
including the tech-* topics, so the Daily Brief can use the card that fits its lead story.
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import render  # noqa: E402

VARIANTS = {"": "forest", "-v2": "charcoal", "-v3": "warm"}


def main(only=None, only_edition=None):
    cfg = json.loads((ROOT / "ops/topic-cards.json").read_text())
    out = ROOT / "images" / "cards"
    written = 0
    for topic, entry in cfg["topics"].items():
        if only and topic != only:
            continue
        title, line = entry[0], entry[1]
        kicker = entry[2] if len(entry) > 2 else None
        editions = ("tech", "brief") if topic.startswith("tech-") else ("morning", "ready", "evening", "brief")
        for edition in editions:
            if only_edition and edition != only_edition:
                continue
            for suffix, theme in VARIANTS.items():
                spec = {"edition": edition, "date": "card", "dateLabel": "", "slug": topic, "headline": title, "takeaway": line,
                        "theme": theme}
                if kicker and edition in ("ready", "tech"):
                    spec["kicker"] = kicker
                with tempfile.TemporaryDirectory() as tmp:
                    Path(tmp, "s.json").write_text(json.dumps(spec))
                    render.main(str(Path(tmp, "s.json")), tmp)
                    for f in Path(tmp).glob("card-*.jpg"):
                        kind = f.stem.rsplit("-", 1)[1]
                        dest = out / f"card-{edition}-{topic}{suffix}-{kind}.jpg"
                        dest.write_bytes(f.read_bytes())
                        written += 1
    print(json.dumps({"written": written}))


if __name__ == "__main__":
    args = sys.argv[1:]
    opt = lambda name: args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None  # noqa: E731
    main(opt("--only"), opt("--edition"))
