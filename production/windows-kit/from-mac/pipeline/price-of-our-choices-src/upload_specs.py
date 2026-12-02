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


EXTRA = {
 "PC-01": ["Re-voiced with Voice C; shots corrected: 3:33 branded clock -> plain alarm clock; 4:00 engine -> card '$900 repair, no buffer, on the card'; 4:26 blue-lit dancer -> man at his car. Earlier versions kept, not for upload"],
 "PC-02": ["Re-voiced with Voice C; title now third person ('Buying Things to Look Successful'); 7 shots corrected (repair technician, woman speaking to camera (read as a real interview), cheerful studio portrait, TABAK kiosk, Mount Fuji, European street, horse carriage). Earlier versions kept, not for upload"],
 "PC-03": ["Re-voiced with Voice C; shots corrected: joggers in a forest -> gym training; hands in leaves -> card 'The extra income has no job'. Earlier versions kept, not for upload"],
 "PC-04": ["Re-voiced with Voice C; title now third person ('The Financial Plan to Have Before the Next Shock'); corrected: 2:40 lamp flicker, wheat field (now card 'Making any shock survivable'), chessboard, coffee beans, concert lights. Statue kept for 'she was optimistic' (no better fresh footage). Earlier versions kept, not for upload"],
 "PC-05": ["Listen for 'Moneysmart' (the recogniser heard one of three as 'monosmart')", "Re-voiced with Voice C; title now third person ('How Credit Cards Quietly Change Financial Lives'); 11 shots corrected (black lead-in, Bitcoin, green screen and eight loose metaphors). Graphic-only scenes kept for educational value: repayment set-up, 16.4 million, Cash vs Tap, steps 3 and 4, 'What the card is for', 'Warning signs'. Earlier versions kept, not for upload"],
 "PC-01-S": ["Re-voiced with Voice C; footage unchanged (shot review found no problems)"],
 "PC-02-S": ["Listen for 'or a smaller loan' at about 0:21 (the recogniser hears 'small alone'; old and new narration alike)", "Re-voiced with Voice C; OMEGA-branded watch and dark bokeh shot replaced"],
 "PC-03-S": ["Re-voiced with Voice C; footage unchanged (shot review found no problems)"],
 "PC-04-S": ["0:33 is a close, soft finger above a phone (vertical crop of a landscape clip): acceptable, or replace?", "Re-voiced with Voice C; grass close-up and near-blank wall replaced"],
 "PC-06": ["First render (v1), 3 Dec 2026, under the owner's production authorisation of 3 Dec; Batch 2 story, titles and the dated ASIC 2020 survey (labelled '2020', with the 2025 rule change stated) still need your approval",
           "Listen for 'ASIC' (said as a word), 'Moneysmart', 'hardship', 'splurge' and 'in our illustration' (machine transcription misheard these; check by ear)",
           "Known minor point: on the closing question card the caption repeats the card's own text. Two re-renders that removed it tripped the frozen-frame gate, so v1 is kept and the v2/v3 attempts sit in output/_superseded",
           "Fresh Pixabay footage was thin for several lines (receipts, calculator, supermarket tap); those lines use new PC-06 teaching cards instead of loosely matched clips"],
 "PC-06-S": ["First render (v1), 3 Dec 2026; independent character (Zoe), footage separate from PC-06"],
 "PC-07": ["Rendered 3 Dec 2026 under the owner's production authorisation of 3 Dec; Batch 2 story and titles still need your approval (long title: the tracker title; the approval-sheet title is offered as an alternative)",
           "Time-sensitive: the RBA cash rate chart runs to 4.85% (3 Nov 2026), re-read 3 Dec. If the RBA moves before publication, update the line and chart first",
           "The RBA 12% figure is an estimate (the speech's footnote calls it a projection); the narration says 'estimates'",
           "v1 failed the internal-repeat gate (two similar bar cards); the 'protected gap' card was redrawn for v2. v1 is in output/_superseded"],
 "PC-07-S": ["Rendered 3 Dec 2026; independent character (Marco), footage separate from PC-07", "The steering-wheel shot (0:30-0:38) shows a car maker's badge on the wheel; licensed stock, but swap it if you prefer no visible brands"],
 "PC-08": ["Rendered 3 Dec 2026 under the owner's production authorisation of 3 Dec; Batch 2 story and titles still need your approval",
           "Keep two weeks from MMS-001 (Two Salaries. Still No Savings?) when scheduling",
           "Four small wording changes from the approved script, made because the narration voice blurred 'room' at the end of a phrase (machine transcription heard 'rumour'): 'loss of room' -> 'loss of breathing space'; 'But it's room' -> 'But it's breathing space'; 'give that room a job' -> 'give that space a job'; 'Committed spending is designed' -> 'Commitments like these are designed'",
           "Listen for the reworded lines: 'breathing space' (twice), 'give that space a job', 'Commitments like these'",
           "v1 was not used: the bedside-alarm clip was almost black and the needs/choices card resembled an FWL-02 card; both replaced by new cards (phone overnight, tagged list); a clip already used in PC-04 was replaced by a payslip card. v1 is in output/_superseded",
           "The RBA 12% figure is an estimate (the speech's footnote calls it a projection); the narration says 'estimates'"],
 "PC-09": ["Rendered 3 Dec 2026 under the owner's production authorisation of 3 Dec; Batch 2 story and titles still need your approval",
           "All statistics are dated 2020 (JobKeeper first phase; APRA deferrals 30 June and 31 Dec 2020, the December figure re-read on the live APRA page 3 Dec 2026; ABS July 2020 first estimate, labelled as since revised to 7.4%)",
           "Release at least a week apart from PC-04 (both use COVID)",
           "Listen for 'Treasury' (transcription heard 'Treasurer's') and 'Pausing'",
           "A phone-scrolling clip was blocked by the registry (already used in AI-C09) and replaced with a new direct-debit list card",
           "v1 not used: a chart label overlapped its bars (fixed in v2, no other change)"],
 "PC-09-S": ["Rendered 3 Dec 2026; independent character (Kate), footage separate from PC-09; hypothetical figures only",
             "Listen for \"Kate's salon\" (transcription heard 'Kate Salon')",
             "v1 not used: its opening silhouette (a figure with a walking cane) did not read as Kate; replaced in v2 by a salon-door CLOSED card",
             "Cover: the park background includes a small non-English sign"],
 "PC-10": ["Rendered 3 Dec 2026 under the owner's production authorisation of 3 Dec; Batch 2 story and title still need your approval",
           "TIME-SENSITIVE: RBA 2026 decisions are stated to 3 Nov 2026 (verified 2 Dec 2026). If the RBA announces a decision before release (December meeting), the 2026 lines and the pinned comment must be updated and the film re-rendered",
           "ABS CPI 4.9% (12 months to October 2026, released 25 Nov 2026) will be superseded by the next monthly release; dated on screen",
           "Wording: 'leave space for' (was 'room'); 'three thousand and eighty dollars a month'",
           "v1 not used: a chart label overlapped its line, and a garden clip showed a young girl while the narration is about Rachel (49); v2 uses a new card. Steering-wheel clip shows a car badge",
           "Most beats are teaching cards: fresh footage could not honestly show a fixed-rate roll-off; an alarm-clock clip was blocked by the registry (same footage as FWL-01) and replaced by an hourglass card",
           "Listen for (machine transcription differed): 'thirty four hundred and ninety' (heard '$3,400'), 'Five times.' (heard 'Five times it'), 'telling yourself' (heard 'itself'), 'is comforting' (heard 'as'), 'four point nine per cent'"],
 "PC-10-S": ["Rendered 3 Dec 2026; independent character (Hannah); hypothetical figures only; no external source",
             "v1 blocked by the registry (phone clip from the same shoot as AI-C06 footage); v2 opened on a hallway clip of a man mopping, not Hannah; v3 uses two new cards; v4 moves the notes card above the captions"],
 "PC-11": ["Produced 3 Dec 2026 from the PC-11 outline under the owner's instruction of 3 Dec; story and title still need your approval",
           "Statistics dated on screen: ABS Employee Living Cost Index +5.1% (year to Sept qtr 2026, read on the live ABS page 3 Dec 2026); CPI 4.9% (12 months to Oct 2026). The outline's '9.6% peak' was not used (the live table did not match it)",
           "Length about 4 minutes: the story is complete; not padded (owner rule 2 Dec)",
           "v1 not used: 'Same list. Same brands.' was garbled in narration; v2 rewords it as one sentence", "v2 not used: the question card repeated the warning-signs layout (registry repeat check); v3 redesigns both", "0:44 family-at-table shot (and thumbnail) includes an older man; no character is named over it, but swap if you prefer it to match Liam and Priya exactly"],
 "PC-11-S": ["Independent character (Mia); hypothetical figures only; no external source", "The cover and closing market shot show a beer-brand umbrella (HINANO) in the crowd; licensed stock, but swap if you prefer no visible brands",
             "v1 blocked by the registry (espresso-machine clip matched AI-C01 footage); replaced by a café card; 'barista' reworded to 'works in a café' (heard as 'barrister')", "Listen at about 0:20: 'She didn't change. The prices did.' (transcription heard 'She didn't change her')"],
 "PC-12": ["Produced 3 Dec 2026 from the PC-12 outline under the owner's instruction of 3 Dec; story and title still need your approval",
           "Names the researchers Mullainathan and Shafir and the 'tunnelling' concept (Scarcity, 2013); no statistics are attributed to them",
           "Listen for the names 'Mullainathan' and 'Shafir'",
           "No male-teacher footage was suitable: the teacher beat is a chalkboard card", "v1 not used: the corridor card (originally concentric rings) resembled an AI-C03 frame; redesigned. 'Pay on the card, or have no car' reworded", "Listen for 'tunnelling' (transcription heard 'tunnelings')"],
 "PC-12-S": ["Independent character (Ana); hypothetical figures only; no external source; mostly cards (no suitable fresh night-phone footage)", "v1 blocked by the registry: the canal sunset was a sibling clip of PC-03 footage; replaced by a sunrise over a pond"],
 "PC-13": ["v3 is current: v2 had the g12 heading overlapping the bars and a payslip layout issue (fixed). Made before the V4 editing standard: pacing FAIL (legacy cut), noted for review", "Produced 3 Dec 2026 from the PC-13 outline under the owner's instruction of 3 Dec; story and title still need your approval",
           "Landscaping business (not transport); no vehicles shown as business assets (outline safeguard)",
           "Changed from the outline: two full-time staff and a casual instead of four staff, so the hypothetical cost breakdown is realistic",
           "ABS business counts 2025-26 are dated on screen; the next ABS release is due 18 Dec 2026 (figures will then be superseded, not wrong)", "v1 not used: the owner-wage card repeated the opening ledger layout (repeat check); redesigned as a payslip. Three lines reworded after the transcript showed 'Tom smiled it' and 'success, eh?'"],
 "PC-13-S": ["v3 is current: the shrinking bar moved above the captions. Made before the V4 editing standard: pacing FAIL (one visual change every 7.0 s)", "Independent character (Jade); hypothetical figures only; no external source", "v1 not used: the $410 card repeated the $3,000 card layout; redesigned as a shrinking bar. Listen for 'Jade's twenty eight' and 'wax and scents'"],
 "PC-14": ["Produced 3 Dec 2026 from the PC-14 outline under the owner's instruction of 3 Dec; story and title still need your approval",
           "Household story only (outline safeguard): no business vehicles, fleets or brands named",
           "No external statistic: all figures hypothetical (an AAA transport-cost page could not be read automatically, so it is not cited)",
           "The parked SUV (pc14_f05) is licensed stock; check that no maker's badge is legible", "Thumbnail street shows a café name and a marathon sign; licensed stock, swap if you prefer", "Listen for 'Nguyen-Clarke' (transcription heard 'new young clerk')", "v1 not used: two near-empty opening frames matched (repeat check); count-up card redesigned", "Made before the V4 editing standard (3 Dec): longer holds than V4 allows; re-cut on request"],
 "PC-14-S": ["Independent character (Sean); hypothetical figures only; no external source; no hire price quoted (not verified)", "The 4WD shows a readable maker badge (Land Cruiser) and a number plate on the cover and opening shot; licensed stock, swap if you prefer no brands"],
 "PC-15": ["Produced 3 Dec 2026 from the PC-15 outline under the owner's instruction of 3 Dec; story and title still need your approval",
           "Commercial cleaning business (not transport); no vehicles as business assets (outline safeguard)",
           "No external statistic: the outline's optional ASBFEO guidance was not verified, so it is not cited; no helpline card (business story)",
           "Little suitable cleaning footage: most beats are cards", "v1 not used: the revenue bar card resembled an AI-C03 frame (redesigned as columns); 'an office park' reworded after the transcript heard a repeated word", "Made before the V4 editing standard (3 Dec): longer holds than V4 allows; re-cut on request"],
 "PC-15-S": ["Independent character (Kai, written as a woman to match the footage); hypothetical figures only; no external source"],
 "PC-16": ["Produced 3 Dec 2026 from the PC-16 outline under the owner's instruction of 3 Dec; story and title still need your approval",
           "FIRST FILM WITH NARRATION-DRIVEN EDITING V4: a visual change every 3.4 s (legacy films 7-11 s); pacing 0 FAIL, 11 WARN (report in output/PC-16_pacing_pc16.md)",
           "External statistic verified at source: ASIC Corporate Insolvency Update, Issue 40, June 2026 (12,819 companies, 1 Jul 2025 to 31 May 2026). The outline's '14,153' could not be confirmed and is NOT used",
           "Bakery stock footage is scarce on Pixabay (most of it is already used by earlier productions): 16 clips plus 22 synced graphics. Look at 3:32: the keys-and-contract clip includes a gavel; replace it if it suggests court action to you",
           "Listening: 'twenty twenty five to twenty six financial year', 'fit-out', 'thirty eight and a half thousand'. v1 not used: one 9.9 s hold over the ASIC sentence (V4 pacing FAIL), fixed in v2"],
 "PC-16-S": ["Independent character (Ollie); hypothetical figures only; V4 editing (a visual change every 3.0 s, 0 FAIL)",
             "Listening: the recogniser heard 'Ollie's' as 'Oll is' and 'site' as 'sight'; check the name sounds right. v1 not used: a clip cropped to a ceiling light in vertical, replaced by a synced graphic"],
 "PC-08-S": ["Rendered 3 Dec 2026; independent character (Aisha), footage separate from PC-08; no external source (hypothetical figures only)", "Listen for 'Aisha' (transcription heard 'Asha') and 'Add up' (first word soft)", "The opening train (0:00-0:07) carries a UK rail operator's livery; licensed stock, but swap it if you prefer no visible brands"],
 "PC-05-S": ["Re-voiced with Voice C; aerial farmland and aerial structure replaced"]}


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
