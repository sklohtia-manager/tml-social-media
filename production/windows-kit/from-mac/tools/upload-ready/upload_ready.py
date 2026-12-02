#!/usr/bin/env python3
"""TML UPLOAD-READY packages: one clean folder per production holding only the current selected deliverables.
Shared by Claude Code, Codex and OpenCode. Standard library only. Never uploads or publishes anything.

  upload_ready.py build SPEC.json            copy the selected files into <root>/UPLOAD-READY (originals untouched)
  upload_ready.py approve FOLDER --by NAME   FOUNDER ONLY: record approval of one video folder
  upload_ready.py ready UPLOAD-READY...      JSON list of approved, unchanged packages (the only thing n8n may process)

SPEC: {"root": "project folder" (or "dir": a folder inside UPLOAD-QUEUE-*), "videos": [{"folder": "01-LONG-VIDEO", "project_id": "...", "kind": "long|short",
       "video": "path", "thumbnail": "path", "subtitles": "path", "title": "...", "description": "...", "tags": [..],
       "playlist": "...", "publish_at": "ISO-8601 with offset", "publish_basis": "...", "settings": {..},
       "checks": {..}, "outstanding": [..], "hold": "reason automation must never upload this (optional)"}]}
"""
import argparse, datetime as dt, hashlib, json, os, shutil, sys
from pathlib import Path

MAN, TXT, MARK = "publishing-manifest.json", "YOUTUBE-UPLOAD.txt", "AWAITING-OWNER-APPROVAL.txt"
ROLES = ("video", "thumbnail", "subtitles")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def text(v, status):
    s = v["settings"]
    lines = [f"STATUS: {status}", ""] + ([f"HOLD: {v['hold']}", ""] if v.get("hold") else []) + [f"PROJECT: {v['project_id']} ({v['kind']})", "",
             "FILES (this folder)", f"  Video:     {Path(v['video']).name}", f"  Thumbnail: {Path(v['thumbnail']).name}",
             f"  Subtitles: {Path(v['subtitles']).name}", "", "TITLE", v["title"], "", "DESCRIPTION", v["description"], "",
             "TAGS", ", ".join(v["tags"]), "", "PLAYLIST", v["playlist"], "",
             "RECOMMENDED PUBLICATION (a proposal; nothing is scheduled)", f"  {v['publish_at'] or 'No new date proposed'}", f"  {v['publish_basis']}", "",
             "UPLOAD SETTINGS"] + [f"  {k}: {val}" for k, val in s.items()]
    lines += ["", "BEFORE APPROVING"] + [f"  [ ] {o}" for o in v["outstanding"]]
    return "\n".join(lines) + "\n"


def quality_v5(video):
    """Standard V5 (3 Dec 2026): the post-render quality record written by editorial_qa.py beside the video. A video is
    READY_TO_PUBLISH only when technical and editorial checks (automated + signed per-shot review) all passed for this exact file."""
    v = Path(video).resolve()
    q = v.parent / f"{v.stem}.v5_quality.json"
    if not q.exists():
        return dict(overall="NOT_READY", reason="no V5 quality record (run editorial_qa.py)")
    r = json.loads(q.read_text())
    if r.get("sha256") != sha(v):
        return dict(overall="NOT_READY", reason="V5 quality record is for a different version of this file (re-run editorial_qa.py)")
    return {k: r.get(k) for k in ("overall", "technical", "editorial_automated", "editorial_review", "reviewer", "sha256")}


def build(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    root = Path(spec["dir"]).resolve() if spec.get("dir") else Path(spec["root"]).resolve() / "UPLOAD-READY"
    queue = bool(spec.get("dir"))
    if queue and not any(x.name.startswith("UPLOAD-QUEUE-") for x in root.parents):
        sys.exit("dir must sit inside an UPLOAD-QUEUE- folder")
    for v in spec["videos"]:          # check everything before touching the package
        for r in ROLES:
            if not Path(v[r]).is_file():
                sys.exit(f"missing {r}: {v[r]}")
        assert v["title"] and len(v["title"]) <= 100, "title"
        assert len(v["description"]) <= 5000 and not set("<>") & set(v["description"]), "description"
        assert len(",".join(v["tags"])) <= 500, "tags over 500 characters"
    root.mkdir(parents=True, exist_ok=True)
    for v in spec["videos"]:
        d = root / v["folder"]
        d.mkdir(exist_ok=True)
        old = json.loads((d / MAN).read_text()) if (d / MAN).exists() else None
        names = {Path(v[r]).name for r in ROLES} | {MAN, TXT}
        for f in d.iterdir():
            if f.name in names or f.name == ".DS_Store":
                continue
            rec = next((x for x in (old or {}).get("files", {}).values() if x["name"] == f.name), None)
            if not rec or not Path(rec["source"]).is_file() or sha(rec["source"]) != sha(f):
                sys.exit(f"{f} is not a copy this tool made of a surviving original; move it out by hand")
            f.unlink()                # superseded copy only; the original stays where it was
        files = {}
        for r in ROLES:
            src, dst = Path(v[r]).resolve(), d / Path(v[r]).name
            if dst.exists():
                dst.unlink()
            shutil.copy2(src, dst)
            digest = sha(dst)
            assert digest == sha(src)
            files[r] = dict(name=dst.name, source=str(src), sha256=digest, bytes=dst.stat().st_size)
        q5 = quality_v5(v["video"])
        (d / TXT).write_text(text(v, "AWAITING OWNER APPROVAL. Do not upload yet. V5 quality: " + (
            "READY_TO_PUBLISH (technical and editorial checks passed)" if q5["overall"] == "READY_TO_PUBLISH" else
            f"NOT READY ({q5.get('reason') or 'technical ' + str(q5.get('technical')) + ', editorial ' + str(q5.get('editorial_automated')) + ', review ' + str(q5.get('editorial_review'))})")))
        man = dict(schema="tml.upload-ready/1", project_id=v["project_id"], kind=v["kind"], status="awaiting_owner_approval",
                   approval=dict(status="pending", approved_by=None, approved_at=None, approved_sha256=None),
                   built_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"), files=files,
                   youtube=dict(title=v["title"], description=v["description"], tags=v["tags"], playlist=v["playlist"], settings=v["settings"]),
                   schedule=dict(recommended_publish_at=v["publish_at"], basis=v["publish_basis"], scheduled=False),
                   checks=v["checks"], outstanding=v["outstanding"], hold=v.get("hold"), narration=v.get("narration", "not recorded"),
                   quality_v5=q5)
        (d / MAN).write_text(json.dumps(man, indent=2) + "\n")
        print("packaged", v["project_id"], "->", d)
    if not queue:      # a queue carries one status note at its top level instead
        (root / MARK).write_text("These packages are AWAITING OWNER APPROVAL.\nNothing here has been uploaded or scheduled. n8n must ignore any folder whose manifest is not approved.\n")


def fingerprint(d, man):
    """Everything approval covers: the three media files and the publishing text and settings."""
    now = {r: sha(d / man["files"][r]["name"]) for r in ROLES}
    now["metadata"] = hashlib.sha256(json.dumps([man["youtube"], man["schedule"]], sort_keys=True).encode()).hexdigest()
    return now


def approve(folder, by):
    d = Path(folder).resolve()
    man = json.loads((d / MAN).read_text())
    now = fingerprint(d, man)
    if any(now[r] != man["files"][r]["sha256"] for r in ROLES):
        sys.exit("files differ from the manifest; rebuild the package first")
    q5 = quality_v5(man["files"]["video"]["source"])        # Standard V5: never approve a video that is not READY_TO_PUBLISH
    if q5["overall"] != "READY_TO_PUBLISH" or q5.get("sha256") != man["files"]["video"]["sha256"]:
        sys.exit(f"not READY_TO_PUBLISH under Standard V5: {q5.get('reason') or q5}. Finish the technical and editorial checks first.")
    if not sys.stdin.isatty():
        sys.exit("approval must be typed by the owner in a terminal")
    if input(f"Type {man['project_id']} to approve it for publishing: ").strip() != man["project_id"]:
        sys.exit("not approved")
    man.update(status="approved", approval=dict(status="approved", approved_by=by, approved_sha256=now,
               approved_at=dt.datetime.now().astimezone().isoformat(timespec="seconds")))
    (d / MAN).write_text(json.dumps(man, indent=2) + "\n")
    t = (d / TXT).read_text().split("\n", 1)[1]
    (d / TXT).write_text(f"STATUS: APPROVED by {by} on {man['approval']['approved_at']}\n" + t)
    print("approved", man["project_id"])


def ready(roots):
    out = []
    for root in roots:
        root = Path(root).resolve()
        if root.name != "UPLOAD-READY" and not any(x.name.startswith("UPLOAD-QUEUE-") for x in (root, *root.parents)):
            sys.exit(f"{root} is not an UPLOAD-READY folder")
        for m in sorted(root.glob(f"*/{MAN}")):
            d, man = m.parent, json.loads(m.read_text())
            try:
                ok = man["status"] == "approved" and man["approval"]["status"] == "approved" and fingerprint(d, man) == man["approval"]["approved_sha256"]
            except (OSError, KeyError):
                ok = False
            if ok and not man.get("hold"):
                out.append(dict(folder=str(d), manifest=str(m), project_id=man["project_id"]))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build").add_argument("spec")
    a_ = sub.add_parser("approve"); a_.add_argument("folder"); a_.add_argument("--by", required=True)
    sub.add_parser("ready").add_argument("roots", nargs="+")
    a = ap.parse_args()
    build(a.spec) if a.cmd == "build" else approve(a.folder, a.by) if a.cmd == "approve" else ready(a.roots)
