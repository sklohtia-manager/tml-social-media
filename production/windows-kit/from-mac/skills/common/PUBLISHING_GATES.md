# Project ID and publishing gates (mandatory for every agent, from 2 December 2026)

Why: Tech Update EP05 ("Learn AI for Free Using Your Smartphone") was uploaded with another topic's title, the same Ultralearning video was scheduled twice (landscape and vertical copies of one production), and two agents produced the same brief under different IDs (FWL vs AI-C07/C08). Episode numbers and memory are not evidence; files are.

## Before starting any video
1. Read `TML_MASTER_MEDIA_TRACKER_DECEMBER_2026.md` (section 15 register and the reservation sections) and search it for the topic and title.
2. If the topic or a close variant exists, stop and report; do not produce a second version under a new ID.
3. Reserve the next free project ID by **appending** a row to the tracker (ID, title, folder, agent, time, "Reserved") before writing any script. Never edit another agent's rows.
4. Name the folder with the ID. One production = one ID; an independent Short has its own ID.

## Before writing any upload metadata (title, description, thumbnail, playlist)
1. Work from the **project ID and the final MP4 path**, never from an episode number or a plan list.
2. Verify the MP4 itself: transcribe or watch the opening and check it matches the title; check the subtitle file belongs to the same version; check the thumbnail shows the same topic.
3. Pick exactly one deliverable per production: landscape **or** vertical. A `vertical.mp4` of a long video is the same production, not a second video.
4. Run `python3 tools/publishing-register/build_register.py` (add the row in that script first) so section 15 shows the measured duration and existing paths; fix any **MISSING** before handing over.
5. YouTube IDs and schedule dates come only from the owner or the public channel. Unknown = "OWNER TO CONFIRM". Never upload, schedule or edit YouTube.

## Before rendering and before calling anything READY
Visual registry gates: `prerender` → render → `postrender` PASS → look at sampled frames → `finalise` (`tools/visual-registry/README.md`; Standard V3 section 18).

## Permanent defect and quality checks (owner, 2 December 2026; every production, every agent)
Why: PC-05 v1 passed automated QA with a 1.2 s black gap, an off-topic Bitcoin clip and an un-keyed green-screen phone; the QA had *detected* the black frames but nothing failed on it. Detection without a gate is not a check.

A video is not READY, and its UPLOAD-READY package carries a HOLD, unless every line below is done:
1. **Unintended black frames, un-keyed green screens, frozen picture, mid-video silences, truncated ending, subtitle overlaps:** `.tools/venv/bin/python tools/media-qc/defects.py FINAL.mp4 --srt SUBS.srt` must say PASS (exit 0). Warnings (for example a tight ending) are looked at and noted. Run `defects.py CLIP --clip` on **every new stock clip before rendering** (catches dark lead-ins and green or blank screens at the source).
2. **Incorrect or irrelevant footage:** every shot is matched to its spoken line by eye on a whole-video frame sheet (at least one frame per shot, not one frame per 10 s). Reject crypto, casino, currency-close-up, green/blank-screen mock-ups, tracking markers, AI-generated people (unless disclosed and approved) and identifiably non-Australian settings for Australian stories. Record the reason in `footage_picks.json`.
3. **Repeated visual assets:** registry `prerender` → render → `postrender` PASS → `finalise`. A new Pixabay ID can be the same footage as an earlier clip; only `prerender` proves it is not.
4. **Narration quality:** the approved profile (`C-emma-humanised`) recorded in the manifest; Whisper word match >= 95% with every mismatch read (names and figures especially); loudness about -16 LUFS, peak <= -1 dBTP; pauses measured. Older narration is labelled as such in the package, never presented as the approved voice.
5. **Subtitle synchronisation:** captions generated from recogniser word timings; no overlaps; median <= 17 cps, none over 22 cps; numbers never split; last cue ends before the end card.
6. **Financial calculation accuracy:** every figure spoken or shown is produced by the project's calculations script, re-run before render; on-screen and spoken figures compared line by line with its output; hypothetical figures tagged "Hypothetical illustration" with the working shown; official figures carry a dated source line.
7. **Complete endings:** closing line, question card and brand end card all present; at least 1.5 s of picture after the last spoken word; no cut-off audio (checked with `defects.py` and the last frames of the sheet).
8. **Correct publishing packages:** built only with `tools/upload-ready/upload_ready.py` (manifest, `YOUTUBE-UPLOAD.txt`, `AWAITING-OWNER-APPROVAL.txt`); the video, thumbnail and subtitles are the same version; the manifest records narration, checks and outstanding owner items; status stays `awaiting_owner_approval`. Agents never approve.
