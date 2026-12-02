#!/usr/bin/env python3
"""TML central visual asset registry (zero visual reuse). Shared by Claude Code, Codex and OpenCode.

Rule: VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md section 18. Run with .tools/venv/bin/python (numpy, Pillow).

  registry.py backfill [--roots DIR ...] [--workers 4]   index historical assets (idempotent)
  registry.py claimed KEY...                             is a provider id / file already taken?
  registry.py reserve PROJECT KEY...                     atomic claim; all or nothing
  registry.py release PROJECT KEY...                     drop own claims that were never used
  registry.py prerender PROJECT MANIFEST.json            gate before rendering (exit 1 = blocked)
  registry.py postrender PROJECT VIDEO MANIFEST.json     inspect the finished MP4, write the report
  registry.py finalise PROJECT MANIFEST.json             mark a passed production's assets as used
  registry.py status | export                            summary / CSV copy of the registry

KEY is "pixabay:12345", "pexels:..", "wikimedia:..", or a file path (claimed by SHA-256).

MANIFEST.json (one entry per shot, in screen order):
  {"shots": [{"id": "S01", "type": "footage|photo|graphic|animation|screen|thumbnail",
              "file": "relative/or/absolute path to the source asset (omit for code-drawn graphics)",
              "provider_key": "pixabay:123", "licence": "...", "source_url": "...",
              "start": 0.0, "end": 4.2}]}
"""
import argparse, csv, datetime as dt, hashlib, json, os, re, sqlite3, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DB = Path(os.environ.get("TML_REGISTRY_DB", ROOT / "registry/visual_assets.sqlite"))
DEFAULT_ROOTS = [ROOT, ROOT.parent / "AI-Local-Test"]
VIDEO = {".mp4", ".mov", ".webm", ".mkv", ".m4v", ".replaced", ".unused"}
IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
SKIP_DIRS = {".git", ".tools", "node_modules", "__pycache__", "footage_review", "build", "visual-registry", ".venv", "venv"}
BRAND = re.compile(r"(^|/)assets/brand/|tml-logo|(^|/)brand/")   # exempt: logos, fonts, standard branding
SIZE = 128                    # decode size; hashes are taken from this square
P_MAX, D_MAX = 8, 12          # Hamming limits (of 64 bits): BOTH must pass for two frames to match
MIN_STD = 14.0                # flatter frames (black, plain cards) carry no identity


# ------------------------------------------------------------------ database
def db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=60)
    c.executescript("""
    PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS assets(
      asset_id TEXT PRIMARY KEY, path TEXT UNIQUE, filename TEXT, kind TEXT, source_url TEXT, provider TEXT,
      provider_id TEXT, sha256 TEXT, bytes INTEGER, mtime REAL, duration REAL, licence TEXT, project_id TEXT,
      usage TEXT, status TEXT, added TEXT);
    CREATE INDEX IF NOT EXISTS a_sha ON assets(sha256);
    CREATE INDEX IF NOT EXISTS a_prov ON assets(provider, provider_id);
    CREATE TABLE IF NOT EXISTS frames(asset_id TEXT, t REAL, phash INTEGER, dhash INTEGER);
    CREATE INDEX IF NOT EXISTS f_asset ON frames(asset_id);
    CREATE TABLE IF NOT EXISTS claims(key TEXT PRIMARY KEY, project_id TEXT, status TEXT, ts TEXT, note TEXT);
    CREATE TABLE IF NOT EXISTS checks(project_id TEXT, video_sha TEXT, verdict TEXT, ts TEXT);
    CREATE TABLE IF NOT EXISTS errors(path TEXT PRIMARY KEY, error TEXT, ts TEXT);
    """)
    return c


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ perceptual hashes
_n = np.arange(32)
_DCT = np.cos(np.pi * (2 * _n[None, :] + 1) * _n[:, None] / 64)


def _int(bits):
    v = int.from_bytes(np.packbits(bits).tobytes(), "big")
    return v - (1 << 64) if v >= 1 << 63 else v     # SQLite integers are signed


def hashes(gray):
    """(phash, dhash) of a 2-D uint8 array, or None if the frame is too flat to identify."""
    if gray.std() < MIN_STD:
        return None
    im = Image.fromarray(gray)
    a = np.asarray(im.resize((32, 32), Image.BOX), float)
    low = (_DCT @ a @ _DCT.T)[:8, :8].ravel()
    p = low > np.median(low[1:])
    d = np.asarray(im.resize((9, 8), Image.BOX), float)
    return _int(p), _int((d[:, 1:] > d[:, :-1]).ravel())


def variants(gray):
    """The frame and its likely disguises: mirror, zoom/crop, vertical slice. Recolour is neutralised by greyscale."""
    h, w = gray.shape
    crops = [gray]
    for fw, fh in ((.85, .85), (.7, .7), (.316, 1.0)):
        cw, ch = int(w * fw), int(h * fh)
        x, y = (w - cw) // 2, (h - ch) // 2
        crops.append(gray[y:y + ch, x:x + cw])
    out = []
    for c in crops:
        for v in (c, c[:, ::-1]):
            hv = hashes(np.ascontiguousarray(v))
            if hv:
                out.append(hv)
    return out


def indexed(gray):
    """Hashes stored for a historical frame: the whole frame, then crops a later video might zoom into.
    (A zoomed or vertically cropped re-use only matches if the same crop of the original is on file.)"""
    h, w = gray.shape
    out = []
    for fw, fh in ((1, 1), (.92, .92), (.84, .84), (.75, .75), (.316, 1)):
        cw, ch = int(w * fw), int(h * fh)
        x, y = (w - cw) // 2, (h - ch) // 2
        if hv := hashes(np.ascontiguousarray(gray[y:y + ch, x:x + cw])):
            out.append(hv)
    return out


def duration_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def frames_of(path, fps=1.0):
    """Yield (time, SIZExSIZE grey array)."""
    path = Path(path)
    if path.suffix.lower() in IMAGE:
        im = Image.open(path)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            bg.alpha_composite(im)
            im = bg
        yield 0.0, np.asarray(im.convert("L").resize((SIZE, SIZE), Image.BOX))
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", str(path), "-an", "-vf",
                          f"fps={fps},scale={SIZE}:{SIZE}:flags=area,format=gray", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    i = 0
    while len(buf := p.stdout.read(SIZE * SIZE)) == SIZE * SIZE:
        yield (i + 0.5) / fps, np.frombuffer(buf, np.uint8).reshape(SIZE, SIZE)
        i += 1
    err = p.stderr.read().decode(errors="replace")
    p.wait()
    if p.returncode or not i:
        raise RuntimeError(f"cannot decode: {err[:200]}")


# ------------------------------------------------------------------ backfill
def media_files(roots):
    for root in roots:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith("qa_frames")]
            if Path(d) == DB.parent:
                continue
            for f in files:
                p = Path(d) / f
                suf = p.suffix.lower()
                if suf in (".replaced", ".unused") and not re.search(r"\.(mp4|mov|webm)\.", f):
                    continue
                if (suf in VIDEO or suf in IMAGE) and not BRAND.search(str(p)) and not p.is_symlink():
                    yield p


def project_of(path):
    s = str(path)
    for pat in (r"(AI-C\d+(?:-S\d+)?)", r"(FWL-S\d|FWL-\d+|FWL-SHORTS)", r"(PS-\d+)", r"((?:BL|bl)-\d+)", r"(mms-\d+)",
                r"((?:au-flagship|mfm-au)-\d+)", r"(tt-\d+)", r"(STORY-\d+)", r"(tech-update-ep\d+)"):
        if m := re.search(pat, s):
            return m.group(1).upper()
    try:
        rel = path.relative_to(ROOT)
        return "/".join(rel.parts[:2]) if len(rel.parts) > 2 else rel.parts[0]
    except ValueError:
        return path.parent.name


def licence_rows(roots):
    """Provider metadata gathered from every asset licence register, keyed by Pixabay id."""
    info = {}
    for root in roots:
        for f in Path(root).rglob("*licence_register*.csv"):
            try:
                with open(f, newline="", errors="replace") as fh:
                    for r in csv.DictReader(fh):
                        text = " ".join(str(v) for v in r.values())
                        for pid in re.findall(r"pixabay\.com/videos/id-(\d+)|Pixabay id (\d+)|pixabay_id=(\d+)", text):
                            pid = next(x for x in pid if x)
                            info.setdefault(pid, {"licence": "Pixabay Content License", "url": f"https://pixabay.com/videos/id-{pid}/", "registers": set()})
                            info[pid]["registers"].add(project_of(f))
                        if r.get("pixabay_id", "").isdigit():
                            pid = r["pixabay_id"]
                            info.setdefault(pid, {"licence": "Pixabay Content License", "url": f"https://pixabay.com/videos/id-{pid}/", "registers": set()})
                            info[pid]["registers"].add(project_of(f))
            except OSError:
                pass
    return info


def _index_one(path):
    p = Path(path)
    is_image = p.suffix.lower() in IMAGE
    fr = []
    for t, g in frames_of(p):
        fr.extend((t, *h) for h in indexed(g))
    return str(p), sha256(p), p.stat().st_size, p.stat().st_mtime, 0.0 if is_image else duration_of(p), fr


def backfill(roots, workers):
    c = db()
    roots = [Path(r).resolve() for r in roots if Path(r).exists()]
    known = {r[0]: (r[1], r[2]) for r in c.execute("SELECT path,bytes,mtime FROM assets")}
    # a clip a live production has reserved is not history yet: `finalise` records it after a passing check
    reserved = {k.split(":", 1)[1] for k, in c.execute("SELECT key FROM claims WHERE status='reserved' AND key LIKE 'pixabay:%'")}
    todo = []
    for p in media_files(roots):
        if (m := re.search(r"pixabay-(\d+)", p.name)) and m.group(1) in reserved:
            continue
        st = p.stat()
        if known.get(str(p)) != (st.st_size, st.st_mtime):
            todo.append(str(p))
    info = licence_rows(roots)
    print(f"backfill: {len(todo)} files to index, {len(known)} already indexed", flush=True)
    done = 0
    with ProcessPoolExecutor(workers) as ex:
        jobs = {ex.submit(_index_one, p): p for p in todo}
        for j in as_completed(jobs):
            path = jobs[j]
            done += 1
            try:
                _, digest, size, mtime, dur, fr = j.result()
            except Exception as e:
                c.execute("INSERT OR REPLACE INTO errors VALUES(?,?,?)", (path, str(e)[:300], now()))
                c.commit()
                continue
            p = Path(path)
            m = re.search(r"pixabay-(\d+)", p.name)
            pid = m.group(1) if m else None
            meta = info.get(pid, {})
            kind = "stock" if pid else ("image" if p.suffix.lower() in IMAGE else ("render" if "output" in p.parts else "video"))
            aid = "VA-" + hashlib.sha256(path.encode()).hexdigest()[:12]
            c.execute("DELETE FROM frames WHERE asset_id=?", (aid,))
            c.execute("INSERT OR REPLACE INTO assets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (aid, path, p.name, kind, meta.get("url") or (f"https://pixabay.com/videos/id-{pid}/" if pid else None),
                       "pixabay" if pid else None, pid, digest, size, mtime, dur,
                       meta.get("licence") or ("Pixabay Content License" if pid else "not recorded"), project_of(p),
                       None, "historical-used", now()))
            c.executemany("INSERT INTO frames VALUES(?,?,?,?)", [(aid, *f) for f in fr])
            for key in [f"sha256:{digest}"] + ([f"pixabay:{pid}"] if pid else []):
                c.execute("INSERT OR IGNORE INTO claims VALUES(?,?,?,?,?)", (key, project_of(p), "historical-used", now(), path))
            c.commit()
            if done % 200 == 0:
                print(f"  {done}/{len(todo)}", flush=True)
    for pid, meta in info.items():      # listed in a register even if the file is gone
        c.execute("INSERT OR IGNORE INTO claims VALUES(?,?,?,?,?)",
                  (f"pixabay:{pid}", ",".join(sorted(meta["registers"])), "historical-used", now(), "licence register"))
    c.commit()
    status(c)


def status(c=None):
    c = c or db()
    q = lambda s: c.execute(s).fetchone()[0]
    PIX = "SELECT count(*) FROM claims WHERE key LIKE 'pixabay:%'"
    print(f"assets {q('SELECT count(*) FROM assets')}  frames {q('SELECT count(*) FROM frames')}  "
          f"claims {q('SELECT count(*) FROM claims')}  pixabay ids {q(PIX)}  "
          f"unreadable {q('SELECT count(*) FROM errors')}")
    for r in c.execute("SELECT kind,count(*) FROM assets GROUP BY kind"):
        print("  ", r[0], r[1])


# ------------------------------------------------------------------ claims
def key_of(k):
    if re.match(r"^(pixabay|pexels|wikimedia|sha256):", k):
        return k
    return "sha256:" + sha256(k)


def claimed(keys, project=None):
    """{key: owning project} for keys held by anyone other than `project`."""
    c = db()
    out = {}
    for k in keys:
        r = c.execute("SELECT project_id FROM claims WHERE key=?", (key_of(k),)).fetchone()
        if r and r[0] != project:
            out[k] = r[0]
    return out


def reserve(project, keys, note=""):
    """Atomic: SQLite takes the write lock first, so two agents cannot both claim a key."""
    c = db()
    c.isolation_level = None
    c.execute("BEGIN IMMEDIATE")
    try:
        for k in keys:
            key = key_of(k)
            r = c.execute("SELECT project_id,status FROM claims WHERE key=?", (key,)).fetchone()
            if r and r[0] != project:
                raise SystemExit(f"BLOCKED: {k} already {r[1]} by {r[0]}")
            if not r:
                c.execute("INSERT INTO claims VALUES(?,?,?,?,?)", (key, project, "reserved", now(), note or str(k)))
        c.execute("COMMIT")
    except BaseException:
        c.execute("ROLLBACK")
        raise


def release(project, keys):
    c = db()
    for k in keys:
        c.execute("DELETE FROM claims WHERE key=? AND project_id=? AND status='reserved'", (key_of(k), project))
    c.commit()


# ------------------------------------------------------------------ matching
# Stage 2. A 64-bit fingerprint collides on sparse layouts (a title on a plain card), so every fingerprint hit is
# confirmed on pixels: correlation of both the greyscale picture and its edges. Calibrated 2 December 2026:
# visibly different pictures scored at most 0.49; disguised copies of real clips 0.53 to 0.99.
CONFIRM = 0.50
_CROPS = ((1, 1), (.92, .92), (.84, .84), (.75, .75), (.316, 1))


def _crops(g):
    h, w = g.shape
    for fw, fh in _CROPS:
        cw, ch = int(w * fw), int(h * fh)
        x, y = (w - cw) // 2, (h - ch) // 2
        yield g[y:y + ch, x:x + cw]


def _unit(g, edges):
    a = np.asarray(Image.fromarray(np.ascontiguousarray(g)).resize((64, 64), Image.BOX), float)
    if edges:
        a = np.abs(np.diff(a, axis=0))[:, :-1] + np.abs(np.diff(a, axis=1))[:-1, :]
    a = (a - a.mean()).ravel()
    n = np.linalg.norm(a)
    return a / n if n else a


def similarity(cand, others):
    """Best min(picture, edge) correlation between a frame (any crop, mirrored or not) and any of `others`."""
    c = [(_unit(v, False), _unit(v, True)) for crop in _crops(cand) for v in (crop, crop[:, ::-1])]
    best = 0.0
    for other in others:
        for crop in _crops(other):
            a, b = _unit(crop, False), _unit(crop, True)
            best = max(best, max(min(float(x @ a), float(y @ b)) for x, y in c))
    return best


_decoded = {}


def frames_near(path, t):
    """Frames of a historical file around time t; empty if it can no longer be read."""
    key = (path, round(t, 2))
    if key not in _decoded:
        if Path(path).suffix.lower() in IMAGE:
            try:
                _decoded[key] = [g for _, g in frames_of(path)]
            except OSError:
                _decoded[key] = []
        else:
            out = []
            for d in (-.5, -.25, 0, .25):
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t + d, 0):.2f}", "-i", path, "-frames:v", "1", "-vf",
                                      f"scale={SIZE}:{SIZE}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
                if len(raw) == SIZE * SIZE:
                    out.append(np.frombuffer(raw, np.uint8).reshape(SIZE, SIZE))
            _decoded[key] = out
    return _decoded[key]


class History:
    def __init__(self, exclude_paths=(), exclude_project=None):
        c = db()
        names = {r[0]: (r[1], r[2]) for r in c.execute("SELECT asset_id,path,project_id FROM assets")}
        # a production's own folder is skipped; never the studio root or anything above it
        ex_dirs = tuple(str(r) + os.sep for p in exclude_paths if (r := Path(p).resolve()) not in (ROOT, *ROOT.parents))
        skip = {a for a, (p, pr) in names.items() if pr == exclude_project or (ex_dirs and p.startswith(ex_dirs))}
        rows = [r for r in c.execute("SELECT asset_id,t,phash,dhash FROM frames") if r[0] not in skip]
        self.ids = [r[0] for r in rows]
        self.t = [r[1] for r in rows]
        self.p = np.array([r[2] for r in rows], np.int64).view(np.uint64)
        self.d = np.array([r[3] for r in rows], np.int64).view(np.uint64)
        self.names = names
        self.count = len(rows)

    def match(self, gray):
        """The historical frame this one copies, or None: fingerprint hit first, then pixel confirmation."""
        hv = variants(gray)
        if not self.count or not hv:
            return None
        found = {}
        for p, d in hv:
            dp = _pop(self.p ^ np.array(p, np.int64).view(np.uint64))
            near = np.nonzero(dp <= P_MAX)[0]
            if not near.size:
                continue
            dd = _pop(self.d[near] ^ np.array(d, np.int64).view(np.uint64))
            for i, score in zip(near[dd <= D_MAX], (dp[near].astype(int) + dd)[dd <= D_MAX]):
                key = (self.ids[i], self.t[i])
                found[key] = min(int(score), found.get(key, 999))
        tried = {}
        for (aid, t), score in sorted(found.items(), key=lambda kv: kv[1]):
            if tried.get(aid, 0) >= 2 or len(tried) >= 8:      # closest two frames of the closest eight files
                continue
            tried[aid] = tried.get(aid, 0) + 1
            path, project = self.names[aid]
            old = frames_near(path, t)
            sim = similarity(gray, old) if old else None
            if sim is None or sim >= CONFIRM:                  # unreadable history cannot clear a hit
                return {"score": score, "similarity": sim, "path": path, "project": project, "t": t}
        return None


_POP16 = np.array([bin(i).count("1") for i in range(65536)], np.uint8)


def _pop(x):
    return _POP16[x.view(np.uint16)].reshape(-1, 4).sum(1, dtype=np.uint8)


def near(a, b):
    m = (1 << 64) - 1
    return bin((a[0] ^ b[0]) & m).count("1") <= P_MAX and bin((a[1] ^ b[1]) & m).count("1") <= D_MAX


# ------------------------------------------------------------------ gates
def load_manifest(path):
    path = Path(path).resolve()
    shots = json.loads(path.read_text())["shots"]
    for s in shots:
        if s.get("file"):
            f = Path(s["file"])
            s["_path"] = f if f.is_absolute() else (path.parent / f).resolve()
    return path, shots


def project_dir(manifest):
    return manifest.parent


def prerender(project, manifest):
    manifest, shots = load_manifest(manifest)
    errors, c = [], db()
    if not c.execute("SELECT count(*) FROM assets").fetchone()[0]:
        errors.append("registry is empty: run backfill first (unverified assets cannot be approved)")
    hist = History([project_dir(manifest)], project)
    seen_key, own = {}, []
    for s in shots:
        sid = s["id"]
        if s.get("type") in ("footage", "photo") and not s.get("_path"):
            errors.append(f"{sid}: {s['type']} shot has no source file, so it cannot be verified")
            continue
        keys = [s["provider_key"]] if s.get("provider_key") else []
        if s.get("_path"):
            if not s["_path"].exists():
                errors.append(f"{sid}: missing file {s['_path']}")
                continue
            if BRAND.search(str(s["_path"])):
                continue
            keys.append("sha256:" + sha256(s["_path"]))
            if (m := re.search(r"pixabay-(\d+)", s["_path"].name)) and f"pixabay:{m[1]}" not in keys:
                keys.append(f"pixabay:{m[1]}")
            if not s.get("licence"):
                errors.append(f"{sid}: no licence recorded")
        for k in keys:
            if k in seen_key and seen_key[k] != sid:
                errors.append(f"{sid}: repeats the asset of {seen_key[k]} within this production ({k[:24]})")
            seen_key[k] = sid
        for k, owner in claimed(keys, project).items():
            errors.append(f"{sid}: {k[:30]} already used by {owner}")
        if s.get("_path"):
            fr = [(t, g) for t, g in frames_of(s["_path"])]
            hits = [m for _, g in fr if (m := hist.match(g))]
            usable = sum(1 for _, g in fr if hashes(g))
            if hits and len(hits) >= max(1, int(.2 * usable)):
                h = min(hits, key=lambda m: m["score"])
                errors.append(f"{sid}: looks like {h['project']} ({h['path']} at {h['t']:.0f}s), {len(hits)}/{usable} frames")
            hs = [h for _, g in fr if (h := hashes(g))]
            vs = [v for _, g in fr[:: max(1, len(fr) // 12)] for v in variants(g)]
            for other, ohs in own:
                if sum(any(near(a, b) for b in vs) for a in ohs) > .2 * len(ohs):
                    errors.append(f"{sid}: visually repeats {other} within this production")
            own.append((sid, hs))
    if not errors:
        reserve(project, [k for k in seen_key], note="prerender")
    for e in errors:
        print("BLOCKED", e)
    print(f"prerender {project}: {len(shots)} shots checked against {hist.count} historical fingerprints: "
          + ("PASS (assets reserved)" if not errors else f"FAIL ({len(errors)})"))
    return not errors


def postrender(project, video, manifest, report=None, fps=2.0):
    manifest, shots = load_manifest(manifest)
    video = Path(video).resolve()
    hist = History([project_dir(manifest), video.parent], project)
    owner = lambda t: next((s["id"] for s in shots if s.get("start", -1) <= t < s.get("end", -1)), None)
    frames = [(t, g) for t, g in frames_of(video, fps)]
    old, mine, repeats, flat = [], [], [], 0
    for t, g in frames:
        h = hashes(g)
        if not h:
            flat += 1
            continue
        branding = any(s.get("type") == "brand" and s.get("start", -1) <= t < s.get("end", -1)
                       and s["end"] - s["start"] <= 10 for s in shots)     # standard end cards are exempt
        if not branding and (m := hist.match(g)):
            old.append((t, owner(t), m))
        sid = owner(t)
        for t2, sid2, h2 in mine:
            if sid and sid2 and sid != sid2 and t - t2 > 1.5 and near(h, h2[0]) and similarity(g, [h2[1]]) >= CONFIRM:
                repeats.append((t2, sid2, t, sid))
                break
        mine.append((t, sid, (h, g)))

    def runs(times):
        """Consecutive sampled frames: one isolated hit is a review item, two or more is a detection."""
        times, out = sorted(times), []
        for t in times:
            if out and t - out[-1][-1] <= 1.5 / fps:
                out[-1].append(t)
            else:
                out.append([t])
        return out

    old_runs = [r for r in runs([o[0] for o in old]) if len(r) >= 2]
    rep_runs = [r for r in runs([r[2] for r in repeats]) if len(r) >= 2]
    unmapped = sorted({s["id"] for s in shots if "start" not in s or "end" not in s})
    if unmapped:
        verdict = "FAIL (INCOMPLETE: shots without timestamps)"
    elif old_runs or rep_runs:
        verdict = "FAIL (duplicates detected)"
    else:
        verdict = "PASS (automated checks)"
    c = db()
    unreadable = c.execute("SELECT count(*) FROM errors").fetchone()[0]
    n_assets = c.execute("SELECT count(*) FROM assets").fetchone()[0]
    lines = [f"# {project} visual originality report", "",
             f"**Result: {verdict}**", "",
             f"- Checked: {now()}", f"- Video: `{video}`", f"- SHA-256: `{sha256(video)}`",
             f"- Frames sampled: {len(frames)} at {fps:g} per second ({flat} too flat to fingerprint)",
             f"- Compared with {hist.count} fingerprints from {n_assets} indexed historical files",
             f"- Shots in manifest: {len(shots)}",
             f"- Sustained matches with earlier productions: {len(old_runs)}",
             f"- Sustained repeats within this video: {len(rep_runs)}",
             f"- Single-frame matches (look at each): {len([r for r in runs([o[0] for o in old]) if len(r) == 1])}", "",
             "## Matches with earlier productions", ""]
    lines += [f"- {t:7.1f}s ({sid}) resembles {m['project']}: `{m['path']}` at {m['t']:.0f}s (distance {m['score']}, pixel similarity {m['similarity'] if m['similarity'] is None else round(m['similarity'], 2)})"
              for t, sid, m in old[:60]] or ["None."]
    lines += ["", "## Repeats within this video", ""]
    lines += [f"- {a:.1f}s ({sa}) and {b:.1f}s ({sb})" for a, sa, b, sb in repeats[:60]] or ["None."]
    lines += ["", "## Limits of this check", "",
              "Fingerprints catch copies, re-encodes, mirroring, moderate crops/zooms, recolouring and speed changes. "
              "They can miss heavy crops or a clip hidden under large overlays, and cannot judge similar composition "
              "or storyboard; that needs a person. Videos not stored on this Mac were not compared."
              + (f" {unreadable} historical file(s) could not be decoded." if unreadable else ""),
              "Narration, captions, scene relevance and continuity are checked separately in the QA report."]
    report = Path(report) if report else video.with_name(f"{project}_visual_originality_report.md")
    report.write_text("\n".join(lines) + "\n")
    c.execute("INSERT INTO checks VALUES(?,?,?,?)", (project, sha256(video), verdict, now()))
    c.commit()
    print(f"postrender {project}: {verdict}\n  report: {report}")
    return verdict.startswith("PASS")


def finalise(project, manifest):
    manifest, shots = load_manifest(manifest)
    c = db()
    r = c.execute("SELECT verdict FROM checks WHERE project_id=? ORDER BY ts DESC,rowid DESC LIMIT 1", (project,)).fetchone()
    if not r or not r[0].startswith("PASS"):
        raise SystemExit(f"BLOCKED: {project} has no passing post-render check; it cannot be marked READY")
    for s in shots:
        if not s.get("_path") or BRAND.search(str(s["_path"])):
            continue
        p = s["_path"]
        digest = sha256(p)
        pid = (s.get("provider_key") or "").partition(":")
        aid = "VA-" + hashlib.sha256(str(p).encode()).hexdigest()[:12]
        fr = [(aid, t, *h) for t, g in frames_of(p) for h in indexed(g)]
        c.execute("DELETE FROM frames WHERE asset_id=?", (aid,))
        c.execute("INSERT OR REPLACE INTO assets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (aid, str(p), p.name, s.get("type"), s.get("source_url"), pid[0] or "original", pid[2] or None, digest,
                   p.stat().st_size, p.stat().st_mtime, 0, s.get("licence"), project,
                   json.dumps([[s.get("start"), s.get("end")]]), "used", now()))
        c.executemany("INSERT INTO frames VALUES(?,?,?,?)", fr)
        for k in [f"sha256:{digest}"] + ([s["provider_key"]] if s.get("provider_key") else []):
            c.execute("INSERT OR REPLACE INTO claims VALUES(?,?,?,?,?)", (k, project, "used", now(), str(p)))
    c.commit()
    print(f"finalised {project}")


def export():
    c = db()
    out = DB.with_name("visual_assets_export.csv")
    cur = c.execute("SELECT asset_id,filename,path,kind,source_url,provider,provider_id,sha256,duration,licence,project_id,"
                    "usage,status,(SELECT group_concat(printf('%016x', phash), ' ') FROM (SELECT phash FROM frames f "
                    "WHERE f.asset_id=a.asset_id GROUP BY t LIMIT 8)) AS fingerprint FROM assets a ORDER BY project_id,path")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([d[0] for d in cur.description])
        w.writerows(cur)
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("backfill"); b.add_argument("--roots", nargs="*", default=DEFAULT_ROOTS); b.add_argument("--workers", type=int, default=4)
    x = sub.add_parser("claimed"); x.add_argument("keys", nargs="+")
    for name in ("reserve", "release"):
        s = sub.add_parser(name); s.add_argument("project"); s.add_argument("keys", nargs="+")
    for name in ("prerender", "finalise"):
        s = sub.add_parser(name); s.add_argument("project"); s.add_argument("manifest")
    s = sub.add_parser("postrender"); s.add_argument("project"); s.add_argument("video"); s.add_argument("manifest"); s.add_argument("--report")
    sub.add_parser("status"); sub.add_parser("export")
    a = ap.parse_args()
    if a.cmd == "backfill":
        backfill(a.roots, a.workers)
    elif a.cmd == "claimed":
        got = claimed(a.keys)
        for k in a.keys:
            print(k, "->", got.get(k, "free"))
        sys.exit(1 if got else 0)
    elif a.cmd == "reserve":
        reserve(a.project, a.keys); print("reserved")
    elif a.cmd == "release":
        release(a.project, a.keys); print("released")
    elif a.cmd == "prerender":
        sys.exit(0 if prerender(a.project, a.manifest) else 1)
    elif a.cmd == "postrender":
        sys.exit(0 if postrender(a.project, a.video, a.manifest, a.report) else 1)
    elif a.cmd == "finalise":
        finalise(a.project, a.manifest)
    elif a.cmd == "status":
        status()
    else:
        export()


if __name__ == "__main__":
    main()
