#!/usr/bin/env python3
"""TML shared Pixabay video client (official API, stdlib only).

Used by Claude Code, Codex and OpenCode. The API key is NEVER stored in this
repository, printed or logged. Lookup order:
  1. env PIXABAY_API_KEY
  2. macOS Keychain item, service "tml-pixabay"        (recommended)
  3. ~/.config/tml/pixabay.key                          (chmod 600)
  4. <repo>/.tools/pixabay.key                          (git-ignored)

Commands:
  pixabay.py check                          verify a key is found (never prints it)
  pixabay.py search "query" [--n 10]        list video candidates
  pixabay.py review SLOTS.json              gate by meaning, write thumbnail sheets
  pixabay.py fetch-slots SLOTS.json         download only visually approved picks

API terms honoured: requests cached 24 h, <=100 requests/min, files downloaded
(no hotlinking), creator + page URL recorded in the asset licence register.
"""
import argparse, csv, datetime as dt, hashlib, json, os, re, subprocess, sys, time
import urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".tools/pixabay-cache"
API = "https://pixabay.com/api/videos/"
UA = "TML-Media-Studio/1.0"
LICENCE = "Pixabay Content License (https://pixabay.com/service/license-summary/)"
_key = None
_last = [0.0]


class PixabayError(Exception):
    pass


def _redact(msg):
    return msg.replace(_key, "***") if _key else msg


def api_key():
    global _key
    if _key:
        return _key
    k = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not k and sys.platform == "darwin":
        r = subprocess.run(["security", "find-generic-password", "-s", "tml-pixabay", "-w"],
                           capture_output=True, text=True)
        k = r.stdout.strip() if r.returncode == 0 else ""
    for f in (Path.home() / ".config/tml/pixabay.key", ROOT / ".tools/pixabay.key"):
        if not k and f.is_file():
            k = f.read_text().strip()
            if f.stat().st_mode & 0o077:
                os.chmod(f, 0o600)
    if not k:
        raise PixabayError("No Pixabay key found. Add it once with:\n"
                           "  security add-generic-password -a \"$USER\" -s tml-pixabay -w\n"
                           "(macOS prompts for the key; it is not saved in shell history or Git).")
    _key = k
    return k


def _get(url, timeout=60):
    wait = 0.7 - (time.time() - _last[0])  # stay well under 100 req/min
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except Exception as e:  # never surface a URL that contains the key
        raise PixabayError(_redact(f"{type(e).__name__}: {e}")) from None


def search(q, per_page=30, page=1, **params):
    params = {"q": q[:100], "per_page": per_page, "page": page, "safesearch": "true",
              "video_type": "film", **params}
    ck = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:20]
    cf = CACHE / f"{ck}.json"
    if cf.exists() and time.time() - cf.stat().st_mtime < 86400:
        return json.loads(cf.read_text())
    url = API + "?" + urllib.parse.urlencode({"key": api_key(), **params})
    with _get(url) as r:
        data = json.loads(r.read().decode())
    CACHE.mkdir(parents=True, exist_ok=True)
    cf.write_text(json.dumps(data))
    return data


def best_rendition(hit):
    """Smallest rendition whose short side is >= 1080, else the largest available."""
    vids = [(n, v) for n, v in hit.get("videos", {}).items() if v.get("url")]
    vids.sort(key=lambda nv: nv[1]["width"] * nv[1]["height"])
    for n, v in vids:
        if min(v["width"], v["height"]) >= 1080:
            return n, v
    return vids[-1] if vids else (None, None)


# Place names that make footage visibly non-Australian. Applied when a spec sets "region": "au-neutral".
FOREIGN = set("""iran tehran bangladesh chittagong dhaka italy italian liguria camogli japan osaka tokyo china chinese
 beijing shanghai india delhi mumbai pakistan greece greek france paris spain germany berlin london england britain
 uk usa america york turkey istanbul dubai russia moscow brazil mexico vietnam hanoi thailand bangkok indonesia
 egypt morocco nepal korea seoul singapore malaysia philippines switzerland austria netherlands amsterdam portugal
 mediterranean europe european canada ontario toronto ireland scotland edinburgh ukraine poland""".split())


OFF_TOPIC = set("""animal animals dog dogs cat cats pet pets bird birds duck ducks horse wildlife holiday vacation travel
 tourism tourist beach sea ocean mountain mountains waterfall food picnic drink wine fashion model pose posing beauty
 makeup glamour bed bedroom wedding christmas cartoon animation chromakey greenscreen""".split())


def words(hit):
    """Whole words only, so "man" never matches "woman" and "key" never matches "turkey"."""
    return set(re.findall(r"[a-z]+", hit.get("tags", "").lower()))


def rejection(hit, rule, region=""):
    """Why a clip cannot illustrate this narration line, or None. Quality never overrides this."""
    w = words(hit)
    for group in rule.get("must", []):          # every group needs at least one match
        if not w & set(group):
            return "missing " + "/".join(group[:3])
    bad = set(rule.get("reject", [])) | (OFF_TOPIC - set(rule.get("allow", [])))
    if region == "au-neutral":
        bad |= FOREIGN - set(rule.get("allow", []))
    if w & bad:
        return "rejected tag: " + ", ".join(sorted(w & bad))
    v = best_rendition(hit)[1]
    if not v or min(v["width"], v["height"]) < 720 or hit.get("duration", 0) < 4:
        return "too small or too short"
    return None


def relevance(hit, rule, query_rank):
    """(meaning, format): format is compared only when meaning is exactly equal. Popularity is ignored."""
    w = words(hit)
    v = best_rendition(hit)[1]
    s = 10.0 * len(w & set(rule.get("prefer", rule.get("tags", []))))
    s += 8 * sum(bool(w & set(g)) for g in rule.get("must", []))
    if rule.get("people"):
        s += 12 * bool(w & {"people", "man", "woman", "family", "person", "couple", "student", "worker", "hands", "hand"})
    s -= 2 * query_rank
    return s, 2 * (v["height"] > v["width"]) + (min(v["width"], v["height"]) >= 1080)


def candidates(queries, rule=None, region="", exclude=()):
    """All queries are run, so later ones act as fallbacks. Returns (ranked, rejected_count)."""
    rule = rule or {}
    seen, out, rejected = set(exclude), [], 0
    for rank, q in enumerate(queries):
        for hit in search(q, per_page=50).get("hits", []):
            if hit["id"] in seen:
                continue
            seen.add(hit["id"])
            if rejection(hit, rule, region):
                rejected += 1
                continue
            out.append((relevance(hit, rule, rank), q, hit))
    return sorted(out, key=lambda x: x[0], reverse=True), rejected


def thumbnail(hit):
    """Cached copy of the API's representative frame."""
    dest = CACHE / "thumbs" / f"{hit['id']}.jpg"
    if not dest.exists():
        url = next((v.get("thumbnail") for v in (hit["videos"].get(k, {}) for k in ("tiny", "small", "medium")) if v.get("thumbnail")), None)
        if not url:
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        with _get(url) as r:
            dest.write_bytes(r.read())
    return dest


def visual_registry():
    """The zero-reuse registry (V3 section 18). Fails closed: no registry, no footage."""
    sys.path.insert(0, str(ROOT / "tools/visual-registry"))
    try:
        import registry
    except ImportError as e:
        raise PixabayError(f"visual registry unavailable ({e}); run with .tools/venv/bin/python") from None
    if not registry.db().execute("SELECT count(*) FROM claims").fetchone()[0]:
        raise PixabayError("visual registry is empty: run tools/visual-registry/registry.py backfill first")
    return registry


def project_id(spec, proj):
    return spec.get("project") or visual_registry().project_of(proj / "pixabay_slots.json")


def taken_ids(project):
    """Pixabay ids held by any other production."""
    rows = visual_registry().db().execute("SELECT key FROM claims WHERE key LIKE 'pixabay:%' AND project_id != ?", (project,))
    return {int(k.split(":")[1]) for k, in rows}


def has_clip(foot, slot):
    return [p for p in foot.glob(slot + "*") if p.suffix.lower() in (".mp4", ".mov", ".webm")
            and (p.stem == slot or p.stem.startswith(slot + "_"))]


def review(spec_path, slots=(), n=8):
    """Stage 1: gate and rank candidates, write thumbnail sheets for visual review. Downloads no video."""
    from PIL import Image, ImageDraw
    spec_path = Path(spec_path).resolve()
    spec = json.loads(spec_path.read_text())
    proj = spec_path.parent
    out = proj / "footage_review"
    out.mkdir(exist_ok=True)
    cf = out / "candidates.json"
    listing = json.loads(cf.read_text()) if cf.exists() else {}
    pf = proj / "footage_picks.json"
    vetoed = set(json.loads(pf.read_text()).get("vetoed", [])) if pf.exists() else set()
    vetoed |= taken_ids(project_id(spec, proj))   # zero reuse: never offer a clip another production holds
    rows = []
    for slot, rule in spec["slots"].items():
        if slots and slot not in slots:
            continue
        ranked, rejected = candidates(rule["queries"], rule, spec.get("region", ""), vetoed)
        top = ranked[:n]
        listing[slot] = {"narration": rule.get("narration", ""), "wanted": rule.get("wanted", ""), "gated_out": rejected,
                         "candidates": [{"id": h["id"], "score": round(sc[0], 1), "query": q, "tags": h["tags"],
                                         "page": h.get("pageURL", ""), "creator": h.get("user", "")} for sc, q, h in top]}
        print(f"{slot}: {len(ranked)} relevant, {rejected} rejected" + ("" if top else "  -> add fallback queries"))
        for c in listing[slot]["candidates"]:
            print(f"    {c['id']:>9} {c['tags'][:90]}")
        rows.append((slot, top))
    cf.write_text(json.dumps(listing, indent=1))
    cw, ch = 240, 190
    for page in range(0, len(rows), 5):
        part = rows[page:page + 5]
        sheet = Image.new("RGB", (cw * n, ch * len(part)), "black")
        d = ImageDraw.Draw(sheet)
        for y, (slot, top) in enumerate(part):
            for x, (_, _, hit) in enumerate(top):
                t = thumbnail(hit)
                if t:
                    im = Image.open(t).convert("RGB")
                    im.thumbnail((cw - 4, ch - 24))
                    sheet.paste(im, (x * cw + 2, y * ch + 22))
                d.text((x * cw + 4, y * ch + 5), f"{slot}  #{hit['id']}", fill="yellow")
        name = out / f"sheet_{part[0][0]}-{part[-1][0]}.jpg"
        sheet.save(name, quality=88)
        print("review sheet:", name)


def download(hit, dest):
    n, v = best_rendition(hit)
    tmp = dest.with_suffix(".part")
    with _get(v["url"], timeout=300) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.rename(dest)
    return n, v


def _register_update(reg, slot, row):
    rows, header = [], ["file", "source_url", "creator", "licence", "date_checked", "notes"]
    if reg.exists():
        with open(reg, newline="") as f:
            rows = list(csv.DictReader(f))
    for r in rows:
        if r.get("file") == slot:
            r["file"] = f"{slot} (replaced {dt.date.today().isoformat()})"
    rows.append(row)
    with open(reg, "w", newline="") as f:
        w = csv.DictWriter(f, header, extrasaction="ignore")
        w.writeheader(); w.writerows(sorted(rows, key=lambda r: r["file"]))


def fetch_slots(spec_path, dry_run=False, replace=()):
    """Stage 2: download only clips named in footage_picks.json, each with a recorded visual-review reason."""
    spec_path = Path(spec_path).resolve()
    spec = json.loads(spec_path.read_text())
    proj = spec_path.parent
    pf = proj / "footage_picks.json"
    chosen = [p["id"] for p in json.loads(pf.read_text()).get("picks", {}).values()] if pf.exists() else []
    if twice := sorted({i for i in chosen if chosen.count(i) > 1}):
        raise PixabayError(f"zero reuse: the same clip is picked for two slots: {twice}")
    if not pf.exists():
        raise PixabayError("No footage_picks.json. Run `review`, look at the sheets, then record picks (see README).")
    picks = json.loads(pf.read_text()).get("picks", {})
    listing = json.loads((proj / "footage_review/candidates.json").read_text())
    foot = proj / spec.get("footage_dir", "assets/footage")
    foot.mkdir(parents=True, exist_ok=True)
    reg = proj / spec.get("register", "asset_licence_register.csv")
    cropf = foot / "crop.json"
    crop = json.loads(cropf.read_text()) if cropf.exists() else {}
    for slot, pick in picks.items():
        if any(p.stem == f"{slot}_pixabay-{pick['id']}" for p in has_clip(proj / spec.get("footage_dir", "assets/footage"), slot)):
            continue  # already downloaded after an earlier review
        if pick["id"] not in {c["id"] for c in listing.get(slot, {}).get("candidates", [])} or not pick.get("reason"):
            raise PixabayError(f"{slot}: pick must come from this slot's reviewed candidates and state a reason")
    report = []
    for slot in spec["slots"]:
        have, pick = has_clip(foot, slot), picks.get(slot)
        if not pick:
            report.append(f"{slot}: " + (f"kept {have[0].name}" if have else "NO APPROVED PICK")); continue
        if any(p.stem == f"{slot}_pixabay-{pick['id']}" for p in have):
            framing = {k: pick[k] for k in ("x", "y", "start") if k in pick}
            if framing:
                crop[slot] = framing
            report.append(f"{slot}: already {pick['id']}"); continue
        if have and slot not in replace:
            report.append(f"{slot}: kept {have[0].name} (pass --replace {slot} to swap)"); continue
        q = next(c["query"] for c in listing[slot]["candidates"] if c["id"] == pick["id"])
        hit = next((h for h in search(q, per_page=50).get("hits", []) if h["id"] == pick["id"]), None)
        if not hit:
            raise PixabayError(f"{slot}: {pick['id']} no longer returned; run review again")
        n, v = best_rendition(hit)
        report.append(f"{slot}: pixabay {hit['id']} {v['width']}x{v['height']} — {pick['reason']}")
        if dry_run:
            continue
        dest = foot / f"{slot}_pixabay-{hit['id']}.mp4"
        try:    # atomic claim before the download; refuses a clip another production holds
            visual_registry().reserve(project_id(spec, proj), [f"pixabay:{hit['id']}"], note=str(dest))
        except SystemExit as e:
            raise PixabayError(f"{slot}: {e}") from None
        download(hit, dest)
        for old in have:  # keep the superseded file
            old.rename(old.with_name(old.name + ".replaced"))
        crop.pop(slot, None)
        framing = {k: pick[k] for k in ("x", "y", "start") if k in pick}
        if framing:
            crop[slot] = framing
        _register_update(reg, slot, {
            "file": slot, "source_url": hit.get("pageURL", ""), "creator": hit.get("user", ""),
            "licence": LICENCE, "date_checked": dt.date.today().isoformat(),
            "notes": f"Pixabay id {hit['id']}; {n} {v['width']}x{v['height']}; {dest.name}; "
                     f"visual review: {pick['reason']}; tags: {hit.get('tags')}"})
    out = "\n".join(report)
    if not dry_run:
        cropf.write_text(json.dumps(crop, indent=2))
        with open(proj / "pixabay_fetch_log.md", "a") as f:
            f.write(f"\n# Pixabay fetch — {dt.datetime.now():%Y-%m-%d %H:%M}\n\n```\n{out}\n```\n")
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--n", type=int, default=10)
    r = sub.add_parser("review"); r.add_argument("spec"); r.add_argument("--slots", nargs="*", default=[])
    f = sub.add_parser("fetch-slots"); f.add_argument("spec"); f.add_argument("--dry-run", action="store_true")
    f.add_argument("--replace", nargs="*", default=[], help="slot IDs to re-pick even if a file exists")
    a = ap.parse_args()
    try:
        if a.cmd == "check":
            api_key(); search("house", per_page=3); print("Pixabay key found and API reachable.")
        elif a.cmd == "search":
            for sc, q, hit in candidates([a.query])[0][:a.n]:
                n, v = best_rendition(hit)
                print(f"{hit['id']:>9}  {v['width']}x{v['height']}  {hit['duration']:>3}s  score {sc[0]:5.1f}  {hit['user']}  | {hit['tags']}  {hit['pageURL']}")
        elif a.cmd == "review":
            review(a.spec, set(a.slots))
        else:
            fetch_slots(a.spec, a.dry_run, set(a.replace))
    except PixabayError as e:
        sys.exit(f"Pixabay: {e}")


if __name__ == "__main__":
    main()
