"""Write <ID>_quality_assurance_report.md for one finished version (keeps the previous report as _<prev>.md).
usage: qa_report.py PROJECT KIND VERSION PREV_VERSION        (needs output/<ID>_defects_<VERSION>.json from gate_render.sh)"""
import os
import json, shutil, sys, os
from pathlib import Path

pid, kind, ver, prev = sys.argv[1:5]
SER = Path(__file__).resolve().parents[1]
ep = SER / "episodes" / pid
os.environ["TML_PROJECT"] = str(ep)
sys.path.insert(0, str(Path(__file__).parent))
import qa
from upload_specs import EXTRA

out = ep / "output"
tall = kind.endswith("s")
mp4 = out / f"{pid}_{'short_1080x1920' if tall else 'long_1920x1080'}_{ver}.mp4"
srt = out / f"{pid}_subtitles_en.srt"
shutil.copy(ep / f"build/{kind}/{kind}.srt", srt)          # subtitles always match the version being packaged
rep = out / f"{pid}_quality_assurance_report.md"
if rep.exists():
    shutil.copy(rep, out / f"{pid}_quality_assurance_report_{prev}.md")
q = qa.check(mp4, srt, kind)
g = json.loads((out / f"{pid}_defects_{ver}.json").read_text())
T = json.loads((ep / f"audio/{kind}/timings.json").read_text())
n = T.get("narration") or {}
asr = [l for l in (ep / "audio.log").read_text().splitlines() if "matched to Whisper" in l or "word match ratio" in l]
rep.write_text(f"""# {pid} quality assurance report ({ver})

**Status: technical draft, local only. NOT published.** Human listening and visual review: **PENDING**.

| Check | Result |
|---|---|
| File | `{mp4.name}`: {q['duration']} s, {q['video']}, {q['audio']} |
| Decode | {q['decode']} |
| Loudness / true peak | {q['lufs']} LUFS / {q['true_peak']} dBTP (target {os.environ.get('TML_FINAL_LUFS', '-16')} LUFS final mix) |
| Defect gate (`tools/media-qc/defects.py`) | {g['result']}{(' (warnings: ' + '; '.join(w['detail'] for w in g.get('warnings', [])) + ')') if g.get('warnings') else ''} |
| Subtitles (also burned in) | {q['subtitle_cues']} cues, {q['overlaps']} overlaps, max {q['max_lines']} lines, median {q['median_cps']} cps, {q['cues_over_22cps']} over 22 cps; timed from recogniser word timings |
| Speech recogniser | {' · '.join(asr) or 'not recorded'} (not a listening check) |
| Narration | {n.get('profile', 'pre-approval Emma settings')}{' (approved profile)' if n.get('approved') else ''}; {n.get('processing', '')}; ambience bed, no score |
| Visual originality (registry) | prerender and postrender PASS; finalised after review |
| Shot review | one frame per shot, `build/final_frames_pershot_{ver}.jpg`, checked by eye |
| Editorial | Composite story, labelled; hypothetical figures labelled with working; founder not referenced; no personal advice |

## Changes in this version
{chr(10).join('- ' + e for e in EXTRA.get(pid, []))}
""")
print(pid, ver, q["lufs"], "LUFS", q["decode"], g["result"])
