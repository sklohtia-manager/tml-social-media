"""Write an upload_ready.py spec for one PC production from its own finished files, then build the package.
usage: upload_specs.py PC-01 [PC-01-S ...]       (reads output/, the QA report, audio.log and the defect gate)
Earlier flat UPLOAD-READY copies made by package.py are moved (never deleted) to _superseded/ first.
The package stays AWAITING OWNER APPROVAL; nothing is uploaded or scheduled."""
import json, re, shutil, subprocess, sys
from pathlib import Path

SER = Path(__file__).resolve().parents[1]
ROOT = SER.parent
PY = ROOT / ".tools/venv/bin/python"
PLAYLIST = "The Price of Our Choices — Everyday Financial Awareness (existing playlist)"
NARR_OLD = ("Pre-approval Emma settings (NOT the approved C-emma-humanised profile): Kokoro-82M (local, Apache-2.0), voice bf_emma, "
            "speed {speed}, sentence pause {sp} s, chapter pause {cp} s, compressor + loudnorm -15, mixed to -14 LUFS. Owner to review.")


EXTRA = {}   # per-episode owner-review notes stay in the workspace copy, not in Git


def section(md, head):
    m = re.search(rf"^## {head}\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m[1].strip() if m else ""


def spec(pid):
    d = SER / "episodes" / pid
    out = d / "output"
    tall = pid.endswith("-S")
    mp4 = sorted(out.glob(f"{pid}_{'short_1080x1920' if tall else 'long_1920x1080'}_v*.mp4"), key=lambda p: int(p.stem.rsplit("_v", 1)[1]))[-1]
    thumb = out / (f"{pid}_cover_1080x1920.jpg" if tall else f"{pid}_thumbnail_1280x720.jpg")
    srt = out / f"{pid}_subtitles_en.srt"
    pkg = (out / f"{pid}_publishing_package.md").read_text()
    title = re.search(r"^## Title\n\*\*(.+?)\*\*", pkg, re.M)[1]
    desc = section(pkg, "Description").replace("**", "")
    tags = [t.strip() for t in section(pkg, "Tags").split(",") if t.strip()]
    pinned = section(pkg, "Pinned comment")
    qa = (out / f"{pid}_quality_assurance_report.md").read_text()
    lufs = re.search(r"\| Loudness / true peak \| (-?[\d.]+) LUFS", qa)[1]
    subs = re.search(r"\| Subtitles \(also burned in\) \| (.+?) \|", qa)[1]
    orig = re.search(r"\*\*Result: (.+?)\*\*", (out / f"{pid}_visual_originality_report.md").read_text())[1]
    asr = re.findall(r"(\d+/\d+ script words matched[^\n]*)", (d / "audio.log").read_text())
    gate = json.loads(subprocess.run([str(PY), str(ROOT / "tools/media-qc/defects.py"), str(mp4), "--srt", str(srt)],
                                     capture_output=True, text=True).stdout.strip().splitlines()[-1])
    kind_dir = pid.lower().replace("-", "")            # PC-01-S -> pc01s (never the _legacy copy)
    t = json.loads((d / "audio" / kind_dir / "timings.json").read_text())
    rec = t.get("narration")
    if rec:
        narr = (f"{rec['profile']}{' (approved)' if rec.get('approved') else ''}: {rec['provider']}, voice {rec['voice_id']}, settings {json.dumps(rec['settings'])}, "
                f"pauses {json.dumps(rec['pauses_s'])}, processing: {rec['processing']}; ambience bed, no score; mix -16 LUFS")
    else:
        narr = NARR_OLD.format(speed=t["speed"], sp=0.14 if tall else 0.26, cp=0 if tall else 0.9)
    outstanding = ["Watch and listen to the whole video (human review is PENDING; automated checks are not a listening check)",
                   "Confirm the composite story and every factual claim and hypothetical figure (approval covered the composite approach only)",
                   "Answer YouTube's altered or synthetic content question in Studio (computer-generated narration)"]
    if not rec:
        outstanding.insert(1, "Decide on narration: this video uses the older Emma settings, not the approved C-emma-humanised profile")
    else:
        outstanding.insert(1, "Listen to the approved Voice C narration (first PC release with it; check names and figures)")
    outstanding += EXTRA.get(pid, [])
    for w in gate.get("warnings", []):
        outstanding.insert(0, "Look at: " + w["detail"])
    if gate["result"] != "PASS":
        outstanding.insert(0, "DEFECT GATE FAILED: " + "; ".join(f"{i['type']} {i.get('start', '')}{('-' + str(i['end'])) if 'end' in i else ''}{i.get('detail', '')}" for i in gate["issues"]))
    v = dict(folder="01-SHORT" if tall else "01-LONG-VIDEO", project_id=pid, kind="short" if tall else "long",
             video=str(mp4), thumbnail=str(thumb), subtitles=str(srt), title=title, description=desc, tags=tags, playlist=PLAYLIST,
             publish_at=None, publish_basis="Series window 20 Jan to 28 Feb 2027 (proposal only); no date proposed, nothing scheduled.",
             settings={"Visibility": "Private until you approve", "Audience": "Not made for kids", "Category": "Education (recommended)",
                       "Video language": "English (Australia)",
                       "Altered or synthetic content": "You answer this in YouTube Studio; the narration is a computer-generated voice; the story is a labelled composite and the people shown are stock footage, not the characters",
                       "Licence": "Standard YouTube Licence", "Thumbnail": "Use the image in this folder", "Pinned comment": pinned,
                       "Related video": f"Link to {pid[:-2]} after upload" if tall else "Set on the independent Short after upload",
                       "Subtitles": "Upload the SRT as English"},
             checks={"technical": f"decodes; {lufs} LUFS; subtitles {subs}",
                     "shot_review": "one frame per shot checked by eye (build/final_frames_pershot_<version>.jpg)",
                     "defect_gate": f"{gate['result']} (black frames, green screen, frozen picture, silences, ending, subtitle overlaps; tools/media-qc/defects.py)",
                     "originality": f"registry {orig}; pre-render PASS",
                     "speech": (asr[-1] + " (not a listening check)") if asr else "not recorded",
                     "human_review": "pending"},
             outstanding=outstanding, narration=narr, hold=None if gate["result"] == "PASS" else "defect gate failed; fix before approval")
    s = dict(root=str(d), videos=[v])
    (d / "upload_ready_spec.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
    return d, gate["result"]


if __name__ == "__main__":
    for pid in sys.argv[1:]:
        d, res = spec(pid)
        up = d / "UPLOAD-READY"
        flat = [f for f in up.iterdir() if f.is_file() and f.name not in ("AWAITING-OWNER-APPROVAL.txt", ".DS_Store")] if up.exists() else []
        if flat:
            keep = d / "_superseded/UPLOAD-READY_package-py_2026-12-02"
            keep.mkdir(parents=True, exist_ok=True)
            for f in flat:
                shutil.move(str(f), keep / f.name)
        r = subprocess.run([str(PY), str(ROOT / "tools/upload-ready/upload_ready.py"), "build", str(d / "upload_ready_spec.json")], capture_output=True, text=True)
        print(pid, "| gate", res, "|", (r.stdout or r.stderr).strip().splitlines()[-1])
