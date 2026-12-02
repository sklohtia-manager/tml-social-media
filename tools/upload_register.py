#!/usr/bin/env python3
"""Owner-review and upload register (read-only; renders nothing, uploads nothing, changes nothing on YouTube).

Run on the Mac in a quiet slot (production/WORK_ORDERS.md WO-08):
  python3 tools/upload_register.py --packages DIR [DIR ...] --out REGISTER_BASENAME
      [--youtube uploads.json] [--playlists playlists.json] [--seed production/upload_register_seed.json]
      [--start 2026-12-04] [--probe]
DIR: Media Studio folders holding finished videos; every manifest.json found below them is read (MEDIA_STUDIO_HANDOFF
contract or the older Media Studio field names). uploads.json / playlists.json: output of the VPS worker's read-only
`tmlpub.cli uploads` and `tmlpub.cli playlists --items`. --probe reads duration and size with ffprobe (no decoding).
Writes REGISTER_BASENAME.md and .csv with categories A-E, the first 10 to review, YouTube items without a local
package, and the rows whose upload status needs manual verification. Proposed dates avoid days already holding a
scheduled video of the same type, cap pre-holiday publishing at one long and one Short a day, and keep the
January-February reserve. Every proposal needs the owner's approval.
"""
import csv
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

DONE_BAD = {"rejected", "superseded", "incomplete", "draft", "failed", "withdrawn"}
NEEDS_FIX = {"needs_correction", "corrections", "qc_failed_minor", "needs_review_fix"}
COLS = ["category", "contentId", "title", "series", "format", "language", "durationS", "version", "mp4", "thumbnail",
        "playlist", "qc", "defects", "youtubeId", "uploadStatus", "proposedDate", "notes", "description"]


def iso_seconds(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return None
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def norm(t):
    return re.sub(r"[^\w]+", " ", (t or "").lower()).strip()


def probe(mp4):
    try:
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=width,height",
                                          "-of", "json", str(mp4)], capture_output=True, text=True, timeout=30).stdout)
        v = next((s for s in info.get("streams", []) if s.get("width")), {})
        return float(info["format"]["duration"]), v.get("width"), v.get("height")
    except Exception:  # noqa: BLE001
        return None, None, None


def load_packages(dirs, do_probe):
    found = {}
    for d in dirs:
        for mf in Path(d).expanduser().rglob("manifest.json"):
            try:
                m = json.loads(mf.read_text())
            except Exception:  # noqa: BLE001
                continue
            if not isinstance(m, dict):
                continue
            cid = m.get("contentId") or m.get("id") or mf.parent.name
            folder = mf.parent
            mp4 = folder / m["asset"] if m.get("asset") else next((p for n in ("video.mp4", "landscape.mp4", "vertical.mp4")
                                                                    for p in [folder / n] if p.is_file()), None)
            if mp4 is None:
                mp4s = sorted(folder.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
                mp4 = mp4s[0] if mp4s else None
            thumbs = sorted(folder.glob("*thumbnail*.jpg")) + sorted(folder.glob("*thumbnail*.png"))
            fmt = m.get("format") or (m.get("formats") or [None])[0]
            dur = m.get("durationSeconds") or m.get("duration_seconds")
            if do_probe and mp4 and mp4.is_file():
                pdur, w, h = probe(mp4)
                dur = dur or pdur
                if not fmt and w and h:
                    fmt = "short" if h > w else "long"
            if fmt in ("vertical", "shorts", "youtube_shorts"):
                fmt = "short"
            if fmt in ("landscape", "regular", "longform", "long-form"):
                fmt = "long"
            qc_files = sorted(folder.glob("*qc*.json"))
            qc = m.get("qc") or (json.loads(qc_files[-1].read_text()).get("qc") if qc_files else None) or "not recorded"
            row = {"contentId": cid, "title": m.get("title"), "series": m.get("series") or m.get("playlist") or "",
                   "format": fmt or "unknown", "language": m.get("language") or "", "durationS": round(float(dur), 1) if dur else "",
                   "version": m.get("version") or folder.name, "mp4": str(mp4) if mp4 and mp4.is_file() else "MISSING",
                   "thumbnail": str(thumbs[0]) if thumbs else "MISSING", "playlist": m.get("playlist") or "",
                   "qc": qc, "defects": "; ".join(m.get("defects") or []) if isinstance(m.get("defects"), list) else (m.get("defects") or ""),
                   "status": (m.get("status") or m.get("editorial_status") or "").lower(),
                   "approved": bool(m.get("approval")), "youtubeId": m.get("youtubeId") or m.get("remoteId") or "",
                   "description": (m.get("description") or "").replace("\n", " ")[:600], "uploadReady": "UPLOAD-READY" in str(folder).upper(),
                   "mtime": mf.stat().st_mtime, "manifest": str(mf)}
            prev = found.get(cid)
            if prev is None or (row["uploadReady"], row["mtime"]) > (prev["uploadReady"], prev["mtime"]):
                if prev:
                    row["otherVersions"] = prev.get("otherVersions", []) + [prev["manifest"]]
                found[cid] = row
            else:
                prev.setdefault("otherVersions", []).append(row["manifest"])
    return list(found.values())


def match(row, yt):
    if row["youtubeId"]:
        return next((v for v in yt if v["id"] == row["youtubeId"]), {"id": row["youtubeId"], "privacy": "unknown"}), "manifest ID"
    t = norm(row["title"])
    exact = [v for v in yt if t and norm(v.get("title")) == t]
    if exact:
        return exact[0], "exact title"
    if row["durationS"]:
        words = set(t.split())
        for v in yt:
            secs = iso_seconds(v.get("duration"))
            overlap = len(words & set(norm(v.get("title")).split())) / max(1, len(words))
            if secs and abs(secs - float(row["durationS"])) <= 1.5 and overlap >= 0.5:
                return v, "probable (duration + title): verify"
    return None, ""


def categorise(row, seed, now):
    cid = row["contentId"]
    holds = seed.get("holds", {})
    if cid in seed.get("doNotUpload", {}):
        return "E", seed["doNotUpload"][cid]
    if row["status"] in DONE_BAD or row["mp4"] == "MISSING" or str(row["qc"]).upper() == "FAIL":
        return "E", f"status {row['status'] or 'n/a'}; mp4 {'missing' if row['mp4'] == 'MISSING' else 'present'}; QC {row['qc']}"
    yt = row.get("_yt")
    if yt and yt.get("privacy") == "public":
        return "C", f"public on YouTube ({row['_how']})"
    if yt and yt.get("publishAt") and datetime.fromisoformat(yt["publishAt"].replace("Z", "+00:00")) > now:
        return "B", f"scheduled for {yt['publishAt']} ({row['_how']})"
    if yt and yt.get("privacy") in ("private", "unlisted"):
        return "D", f"already uploaded as {yt['privacy']} without a schedule ({row['_how']}): decide, don't re-upload"
    for key, why in holds.items():
        if key.lower() in (cid + " " + (row["title"] or "") + " " + row["series"]).lower():
            return "D", why
    missing = [n for n, ok in (("thumbnail", row["thumbnail"] != "MISSING" or row["format"] == "short"),
                               ("description", bool(row["description"])), ("playlist", bool(row["playlist"]))) if not ok]
    if row["status"] in NEEDS_FIX or row["defects"] or missing:
        return "D", "; ".join(filter(None, [row["defects"], ("missing " + ", ".join(missing)) if missing else ""]))
    notes = [why for key, why in seed.get("notes", {}).items() if key.lower() in (cid + " " + row["series"]).lower()]
    if row["language"] == "hi":
        notes.append("Hindi: production is paused; publishing this finished file is the owner's decision")
    return "A", "; ".join(notes)


def propose(rows, occupied, seed, start):
    order = seed.get("seriesPriority", [])
    rank = lambda r: (next((i for i, s in enumerate(order) if s.lower() in (r["series"] + " " + r["contentId"]).lower()), len(order)),  # noqa: E731
                      r["language"] == "hi", r["contentId"])
    cutoff, reserve_from = date(2026, 12, 19), date(2027, 1, 5)
    campaign = seed.get("campaigns", {})
    used = {(d, f) for d, f in occupied}
    for r in sorted([r for r in rows if r["category"] == "A"], key=rank):
        fmt = "long" if r["format"] == "long" else "short"
        camp = next((c for k, c in campaign.items() if k.lower() in (r["series"] + " " + r["contentId"]).lower()), None)
        d = date.fromisoformat(camp["from"]) if camp else start
        last = date.fromisoformat(camp["to"]) if camp else date(2027, 2, 28)
        while d <= last:
            if not camp and cutoff < d < reserve_from:
                d = reserve_from
                continue
            if (d, fmt) not in used:
                used.add((d, fmt))
                r["proposedDate"] = d.isoformat() + (" (Jan-Feb reserve)" if d >= reserve_from else "")
                break
            d += timedelta(days=1)
        r.setdefault("proposedDate", "no free slot: owner to decide")
    return sorted([r for r in rows if r["category"] == "A"], key=rank)


def main(argv):
    if "--packages" not in argv or "--out" not in argv:
        print(__doc__)
        return 2
    opt = lambda n: argv[argv.index(n) + 1] if n in argv else None  # noqa: E731
    i = argv.index("--packages") + 1
    dirs = []
    while i < len(argv) and not argv[i].startswith("--"):
        dirs.append(argv[i])
        i += 1
    seed = json.loads(Path(opt("--seed")).read_text()) if opt("--seed") else {}
    yt = json.loads(Path(opt("--youtube")).read_text()) if opt("--youtube") else []
    yt += [v for v in seed.get("youtubeKnown", []) if v["id"] not in {x["id"] for x in yt}]
    lists = json.loads(Path(opt("--playlists")).read_text()) if opt("--playlists") else []
    in_list = {vid: p["title"] for p in lists for vid in p.get("videoIds", [])}
    now = datetime.fromisoformat(opt("--now")) if opt("--now") else datetime.now().astimezone()
    start = date.fromisoformat(opt("--start")) if opt("--start") else now.date() + timedelta(days=1)
    rows = load_packages(dirs, "--probe" in argv)
    for r in rows:
        r["_yt"], r["_how"] = match(r, yt)
        if r["_yt"]:
            r["youtubeId"] = r["_yt"]["id"]
            r["playlist"] = r["playlist"] or in_list.get(r["_yt"]["id"], "")
        r["category"], r["notes"] = categorise(r, seed, now)
        r["uploadStatus"] = ({"A": "not uploaded" if opt("--youtube") else "not found in known records: VERIFY in YouTube Studio",
                              "B": "scheduled", "C": "published", "E": "do not upload"}.get(r["category"])
                             or ("uploaded, not scheduled" if r["_yt"] else "awaiting correction"))
    occupied = []
    for v in yt:
        when = v.get("publishAt") or ""
        if when:
            secs = iso_seconds(v.get("duration")) or 0
            occupied.append((datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(now.tzinfo).date(), "short" if secs and secs <= 180 else "long"))
    occupied += [(date.fromisoformat(s["date"]), s["format"]) for s in seed.get("ownerConfirmedSchedule", [])]
    top = propose(rows, occupied, seed, start)
    matched_ids = {r["youtubeId"] for r in rows if r["youtubeId"]}
    orphans = [v for v in yt if v["id"] not in matched_ids]
    out = Path(opt("--out"))
    with open(out.with_suffix(".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["category"], r.get("proposedDate", ""), r["contentId"])):
            w.writerow(r)
    names = {"A": "Ready for immediate owner review and upload", "B": "Already scheduled", "C": "Already published",
             "D": "Requires minor corrections or a decision", "E": "Incomplete or rejected: do not upload"}
    md = [f"# TML owner-review and upload register ({now.date().isoformat()})", "",
          f"Generated by `tools/upload_register.py` from {len(rows)} packaged videos (unique content IDs) in: {', '.join(dirs)}. "
          f"YouTube data: {'read-only worker listing' if opt('--youtube') else 'NOT CHECKED (known public IDs only); every upload status marked VERIFY needs checking in YouTube Studio'}. "
          "Nothing was uploaded, scheduled, deleted or rendered. Proposed dates need the owner's approval.", "",
          "## First 10 to review and upload", "", "| # | Content ID | Title | Type | Proposed date | MP4 | Notes |", "|---|---|---|---|---|---|---|"]
    md += [f"| {n} | {r['contentId']} | {r['title']} | {r['format']} | {r.get('proposedDate', '')} | `{r['mp4']}` | {r['notes']} |" for n, r in enumerate(top[:10], 1)]
    for cat in "ABCDE":
        sel = [r for r in rows if r["category"] == cat]
        md += ["", f"## {cat}. {names[cat]} ({len(sel)})", "",
               "| Content ID | Title | Series | Type | Duration (s) | Version | MP4 | Thumbnail | Playlist | QC | Defects / notes | YouTube ID | Upload status | Proposed date |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        md += [f"| {r['contentId']} | {r['title']} | {r['series']} | {r['format']} | {r['durationS']} | {r['version']} | `{r['mp4']}` | `{r['thumbnail']}` | "
               f"{r['playlist']} | {r['qc']} | {'; '.join(filter(None, [r['defects'], r['notes']]))} | {r['youtubeId']} | {r['uploadStatus']} | {r.get('proposedDate', '')} |"
               for r in sorted(sel, key=lambda r: (r.get("proposedDate", ""), r["contentId"]))]
    md += ["", f"## On YouTube with no matching local package ({len(orphans)}): never re-upload these", "",
           "| YouTube ID | Title | Privacy | Scheduled | Duration |", "|---|---|---|---|---|"]
    md += [f"| {v['id']} | {v.get('title')} | {v.get('privacy')} | {v.get('publishAt') or ''} | {v.get('duration') or ''} |" for v in orphans]
    md += ["", "Descriptions are in the CSV (column `description`) and in each package's manifest."]
    out.with_suffix(".md").write_text("\n".join(md) + "\n")
    print(json.dumps({"videos": len(rows), **{c: sum(r["category"] == c for r in rows) for c in "ABCDE"}, "youtubeOrphans": len(orphans),
                      "register": str(out.with_suffix(".md"))}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
