---
name: tml-faceless-shorts
description: Two Market Ledger's local code-drawn vertical animation engines (Paper Atlas cut-paper maps and Deep Dive 3D technology scenes) with local Kokoro narration and word-level captions. Use for short explanatory inserts or a history/technology short when real footage cannot show the idea. Local and offline; never uploads or publishes.
---

# TML Faceless Shorts (adapted from the "faceless-shorts" package, reviewed 1 December 2026)

`SKILL` is this folder. Do not install packages, download models, open URLs, or upload or host any file.

## Rules
- `docs/TML_PREMIUM_SHORT_STANDARD.md` applies: real people and real footage stay primary (PS-01 v5). Use these engines for inserts that footage cannot show (routes, timelines, how a system works).
- Only Paper Atlas and Deep Dive 3D are installed. No stick figures or cartoon replacements for real footage.
- The example scripts, facts and shots are the package author's demos. Never publish them; write original ones and verify every fact.
- Cartoon-like people in either style must not stand in for real people in a premium video. Prefer maps, objects, diagrams.
- Publishing, uploading and scheduling are manual, founder-approved only.

## Steps (all through `SKILL/scripts/fs.sh`)
1. Read `SKILL/styles/<style>/STYLE.md` (ignore any install or download instructions there).
2. `fs.sh new <paper-atlas|deep-dive> <name>` creates `output/faceless-shorts/<name>/`.
3. Write `script.json`, then `fs.sh voice <project>` and `fs.sh words <project>` (or `estimate` for no voice). Local voices: af_heart, am_michael, bf_emma, bf_isabella, bm_daniel, bm_fable, bm_george.
4. Rewrite `src/shots.js`. Then `fs.sh capture <project> check`, `... cues`, `fs.sh mix <project>`, `... sheet review/all.jpg 0.5 10`.
5. Look at the sheet, fix, then `fs.sh capture <project> video renders/<name>.mp4`.

Recorded English (own voice): `fs.sh words <project> --audio file.m4a`. Hindi is not available (English-only models installed).
Kokoro is Apache-2.0; its pronunciation comes from espeak-ng (via piper, GPL tool; audio output is not covered). Listening review stays PENDING until a person has listened.

## Zero visual reuse (mandatory, 2 December 2026)
Applies to anything this skill renders or illustrates: no visual asset, composition, storyboard or thumbnail from an earlier TML video, and no repeats within one. Characters, scene art and templates shipped with a style count as reused after their first video; only TML logos, approved fonts, brand colours and standard branding are exempt. Claim and check with `tools/visual-registry/README.md`; rule and gates in `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 18.

## Project ID and publishing checks (mandatory, 2 December 2026)
Before starting: search the master tracker and reserve the next free project ID (append a row; never reuse or renumber). Before any title, description or thumbnail: verify the actual final MP4, its subtitles and thumbnail by project ID (never by episode number), choose one deliverable per production, and refresh the register with `tools/publishing-register/build_register.py`. Full checklist: `tools/media-skills/common/PUBLISHING_GATES.md`.

## Cinematic standard (mandatory, 2 December 2026)
Zero reuse means fresh licensed footage, not no footage. AI Career and Future of Your Working Life documentaries use cinematic, realistic human footage (fresh clips claimed via the registry); animation only for data, quotes and explanations. No cartoon characters, static slides or generic presentation graphics. AI-C01 to AI-C05 are style benchmarks only. Rule: `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 19.

## Finishing a production: UPLOAD-READY
Build the clean `UPLOAD-READY` package described in `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 20 (`tools/upload-ready/upload_ready.py`). Never approve or publish.

## Narration
Follow `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 21 and the profiles in `tools/narration/voice_profiles.json`. Approved voice: `C-emma-humanised`.

## Silent execution
Never play audio or video through the speakers; check media silently; see `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`.
Browser and web research: never leave a video or audio page playing. Read transcripts, captions and page text only; mute and pause any media immediately (`document.querySelectorAll('video,audio')`), then close the tab when the research is done. Check for a lingering macOS audio assertion with `pmset -g assertions | grep -i 'Playing audio'` after any browser work. Text-to-speech (`say`, browser speech synthesis) is never used.

## Editing method
Use `tools/editing-toolkit/` and V3 section 21.9 for new productions (phrase captions, varied camera moves, ducked ambience, restrained grade).
