#!/usr/bin/env python3
"""TML production queue (production/README.md). Standard library + git. One claim per content ID, so two agents never
produce the same video. Devices are never assumed online: packages wait in the queue until an eligible agent claims them.

  python3 tools/prodqueue.py list   [--agent claude-code|opencode] [--device mac|windows]
  python3 tools/prodqueue.py show   <contentId>
  python3 tools/prodqueue.py claim  <contentId> --agent A --device D --rules-read
  python3 tools/prodqueue.py update <contentId> --state S [--platform P --url U] [--note TEXT] --agent A --device D
  python3 tools/prodqueue.py heartbeat <contentId> --agent A --device D
  python3 tools/prodqueue.py collect [--push]     # import packages that routines pushed to claude/* branches
States: claimed -> rendering -> rendered -> qc_passed | qc_failed -> approved -> published (per platform) | manual_pending
        | rejected | released (back to the queue). claim and approved/published/manual_pending first pass the mandatory
        playlist register validation (tools/playlists.py gate; ops/YOUTUBE_PLAYLISTS.md); claim and qc_passed/approved/published/
        manual_pending also pass the branding gate (tools/brand_check.py; brand/VIDEO_ENDING_STANDARD.md: no retired tagline, the
        narration ends with "This is Two Market Ledger."). Every change is a git commit pushed to origin/main; a lost push race
        means another agent got there first, and this agent backs off. PRODQUEUE_NO_GIT=1 disables git (tests only).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(os.environ.get("PRODQUEUE_ROOT", Path(__file__).resolve().parent.parent))
QUEUE, CLAIMS = ROOT / "production/queue", ROOT / "production/claims"
AGENTS = ROOT / "production/agents.json"
RULES = ["brand/LOGO_USAGE.md", "ops/MEDIA_STRATEGY_V3.md", "ops/MEDIA_STUDIO_HANDOFF.md", "ops/templates/video_script.md",
         "ops/MODEL_EXPLAINER.md", "production/README.md", "ops/YOUTUBE_PLAYLISTS.md", "brand/VIDEO_ENDING_STANDARD.md"]
NO_GIT = os.environ.get("PRODQUEUE_NO_GIT") == "1"
DONE = {"published", "rejected", "manual_pending"}
PUBLISHING_STATES = {"approved", "published", "manual_pending"}
BRAND_STATES = PUBLISHING_STATES | {"qc_passed"}


def playlist_gate(package_id, content_id):
    """Mandatory playlist register validation (ops/YOUTUBE_PLAYLISTS.md) before production and publishing."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("tml_playlists", Path(__file__).resolve().parent / "playlists.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    manifests = sorted((QUEUE / package_id).glob(f"manifest-{content_id}*.json"))
    problems = mod.gate(ROOT, manifests)
    if problems:
        sys.exit("playlist register validation failed (python3 tools/playlists.py check); pull main and fix before "
                 "producing or publishing:\n  " + "\n  ".join(problems))


def brand_gate(package_id, content_id):
    """Mandatory branding gate (brand/VIDEO_ENDING_STANDARD.md, founder 3 Dec 2026) on the package's script, subtitles and upload text."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("tml_brand_check", Path(__file__).resolve().parent / "brand_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    problems = mod.package_gate(QUEUE / package_id, content_id)
    if problems:
        sys.exit("branding gate failed (python3 tools/brand_check.py check <package>; brand/VIDEO_ENDING_STANDARD.md):\n  "
                 + "\n  ".join(problems))


def now():
    return datetime.fromisoformat(os.environ["PRODQUEUE_NOW"]) if os.environ.get("PRODQUEUE_NOW") else datetime.now(timezone.utc)


def git(*args, check=True):
    if NO_GIT:
        return subprocess.CompletedProcess(args, 0, "", "")
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=check)


def sync():
    git("pull", "--rebase", "--quiet", "origin", "main", check=False)


def publish(paths, message):
    """Commit and push; on a lost race, rebase once. A conflict means someone else changed the same claim: back off."""
    if NO_GIT:
        return True
    git("add", *[str(p) for p in paths])
    git("commit", "-q", "-m", message)
    for _ in range(2):
        if git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            return True
        if git("pull", "--rebase", "--quiet", "origin", "main", check=False).returncode != 0:
            git("rebase", "--abort", check=False)
            git("reset", "--hard", "-q", "origin/main", check=False)
            return False
    return False


def outputs():
    for pkg in sorted(QUEUE.glob("*/package.json")):
        data = json.loads(pkg.read_text())
        for out in data["outputs"]:
            yield data, out


def find(content_id):
    for data, out in outputs():
        if out["contentId"] == content_id:
            return data, out
    sys.exit(f"unknown content ID {content_id}")


def claim_of(content_id):
    path = CLAIMS / f"{content_id}.json"
    return json.loads(path.read_text()) if path.is_file() else None


def stale(claim, hours):
    beat = datetime.fromisoformat(claim.get("heartbeat") or claim["claimedAt"])
    return claim["state"] in ("claimed", "rendering") and now() - beat > timedelta(hours=hours)


def eligible(data, out, agent, device, agents):
    """(ok, reason). Device format limits, qualification, backup timing, expiry, existing claims."""
    dev = agents["devices"].get(device)
    ag = agents["agents"].get(agent)
    if not dev or not ag:
        return False, f"unknown agent/device {agent}/{device}"
    owner = agents.get("seriesOwnership", {}).get(data.get("series"))
    if owner and owner != device:
        return False, f"series {data.get('series')} is owned by {owner}; {device} must not duplicate it"
    if out["format"] not in dev["formats"] and not out.get("qualificationTest") and owner != device:
        return False, f"{device} is not qualified for {out['format']} ({dev['status']})"
    if data.get("expiresAt") and now() > datetime.fromisoformat(data["expiresAt"]):
        return False, "package expired (news no longer fresh)"
    if ag["role"] == "backup" and out.get("backupAfter") and now() < datetime.fromisoformat(out["backupAfter"]):
        return False, f"backup agent may claim only after {out['backupAfter']}"
    claim = claim_of(out["contentId"])
    if claim and not stale(claim, agents["staleClaimHours"]):
        if claim["agent"] == agent and claim["device"] == device:
            return True, "already yours"
        return False, f"claimed by {claim['agent']} on {claim['device']} ({claim['state']})"
    if claim and claim["state"] in DONE:
        return False, f"finished ({claim['state']})"
    return True, "available" + (" (stale claim can be taken over)" if claim else "")


def opt(args, name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    agents = json.loads(AGENTS.read_text())
    if cmd != "collect":
        sync()
    if cmd == "list":
        agent, device = opt(args, "--agent"), opt(args, "--device")
        rows = []
        for data, out in outputs():
            claim = claim_of(out["contentId"])
            row = {"contentId": out["contentId"], "package": data["packageId"], "series": data["series"], "format": out["format"],
                   "release": out.get("releaseAt"), "state": claim["state"] if claim else data.get("status", "ready")}
            if agent and device:
                row["eligible"], row["why"] = eligible(data, out, agent, device, agents)
            if row["state"] not in DONE:
                rows.append(row)
        print(json.dumps(sorted(rows, key=lambda r: r["release"] or ""), indent=1))
        return 0
    if cmd == "show":
        data, out = find(args[0])
        print(json.dumps({"package": data, "output": out, "claim": claim_of(args[0])}, indent=1, ensure_ascii=False))
        return 0
    if cmd == "collect":
        git("fetch", "-q", "origin", "+refs/heads/claude/*:refs/remotes/origin/claude/*", check=False)
        branches = [b.strip() for b in git("branch", "-r", "--list", "origin/claude/*", check=False).stdout.split()] if not NO_GIT else []
        added = []
        for br in branches:
            names = git("ls-tree", "-d", "--name-only", f"{br}:production/queue", check=False).stdout.split()
            for name in names:
                if not (QUEUE / name).exists():
                    QUEUE.mkdir(parents=True, exist_ok=True)
                    subprocess.run(f"git -C '{ROOT}' archive {br} production/queue/{name} | tar -x -C '{ROOT}'", shell=True, check=True)
                    added.append(name)
        if added and "--push" in args:
            publish([QUEUE / n for n in added], f"Production queue: import {', '.join(added)} from routine branches")
        print(json.dumps({"imported": added}))
        return 0
    content_id = args[0]
    agent, device = opt(args, "--agent"), opt(args, "--device")
    if not agent or not device:
        sys.exit("--agent and --device are required")
    data, out = find(content_id)
    path = CLAIMS / f"{content_id}.json"
    CLAIMS.mkdir(parents=True, exist_ok=True)
    if cmd == "claim":
        if "--rules-read" not in args:
            sys.exit("read the required rules first (production/README.md), then pass --rules-read")
        playlist_gate(data["packageId"], content_id)
        brand_gate(data["packageId"], content_id)
        ok, why = eligible(data, out, agent, device, agents)
        if not ok:
            print(json.dumps({"claimed": False, "reason": why}))
            return 3
        previous = claim_of(content_id)
        claim = {"contentId": content_id, "package": data["packageId"], "agent": agent, "device": device, "state": "claimed",
                 "claimedAt": now().isoformat(), "heartbeat": now().isoformat(),
                 "rulesRead": {r: hashlib.sha256((ROOT / r).read_bytes()).hexdigest()[:12] for r in RULES if (ROOT / r).is_file()},
                 "history": (previous or {}).get("history", []) + [{"at": now().isoformat(), "state": "claimed", "by": f"{agent}@{device}",
                                                                     "note": "takeover of stale claim" if previous else ""}]}
        path.write_text(json.dumps(claim, indent=1) + "\n")
        if not publish([path], f"Production queue: {agent}@{device} claims {content_id}"):
            print(json.dumps({"claimed": False, "reason": "lost the race: another agent claimed it first"}))
            return 3
        print(json.dumps({"claimed": True, "contentId": content_id, "packageDir": str(QUEUE / data["packageId"])}))
        return 0
    claim = claim_of(content_id)
    if not claim or (claim["agent"], claim["device"]) != (agent, device):
        sys.exit(f"{content_id} is not claimed by {agent}@{device}")
    if cmd == "heartbeat":
        claim["heartbeat"] = now().isoformat()
    elif cmd == "update":
        state = opt(args, "--state")
        allowed = {"rendering", "rendered", "qc_passed", "qc_failed", "approved", "published", "manual_pending", "rejected", "released"}
        if state not in allowed:
            sys.exit(f"--state must be one of {sorted(allowed)}")
        if state in PUBLISHING_STATES:
            playlist_gate(claim["package"], content_id)
        if state in BRAND_STATES:
            brand_gate(claim["package"], content_id)
        if state == "published" and not opt(args, "--url"):
            sys.exit("published needs --platform and --url confirmed on the platform")
        entry = {"at": now().isoformat(), "state": state, "by": f"{agent}@{device}", "note": opt(args, "--note", "")}
        if opt(args, "--platform"):
            entry.update({"platform": opt(args, "--platform"), "url": opt(args, "--url")})
            claim.setdefault("platforms", {})[opt(args, "--platform")] = {"state": state, "url": opt(args, "--url"), "at": entry["at"]}
        claim["history"].append(entry)
        claim["state"] = state
        claim["heartbeat"] = now().isoformat()
    else:
        sys.exit(__doc__)
    path.write_text(json.dumps(claim, indent=1) + "\n")
    publish([path], f"Production queue: {content_id} {claim['state']} ({agent}@{device})")
    print(json.dumps({"contentId": content_id, "state": claim["state"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
