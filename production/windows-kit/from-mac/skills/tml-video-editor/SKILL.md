---
name: tml-video-editor
description: Two Market Ledger's local video editor. Transcribes a recording, cuts silences and retakes, and adds code-drawn motion graphics (Clean Tech, Data Story, Software Walkthrough, Warm Canvas) over it or as inserts for the faceless documentary workflow. Use for editing a founder recording or making a motion-graphics insert. Local and offline; never uploads or publishes.
---

# TML Video Editor (adapted from the "AI Video Editor" package, reviewed 1 December 2026)

Run everything from the TML workspace. `SKILL` is this folder. Do not install packages, download models or open URLs.

## Rules that override the style files
- `docs/TML_PREMIUM_SHORT_STANDARD.md` is the minimum. Real footage (PS-01 v5 level) stays the base picture; these graphics are inserts, not a replacement.
- **No counting animations through values.** Data Story and Clean Tech demos use count-ups; do not. Show final figures only, with label, period and source on the same frame. Bars may grow with their final labels already shown.
- Only verified, sourced figures. Placeholder demos must be labelled "ILLUSTRATIVE".
- Output is 16:9 only. For vertical work use `tools/premium-short/` or `tml-stream-clips`.

## Steps
1. `SKILL/scripts/tml.sh transcribe VIDEO --lang en --work WORK` (local `base.en`; check names and figures by eye). Hindi is NOT available yet: it needs `large-v3-turbo` (about 1.6 GB) and founder approval.
2. Read `WORK/transcript.txt`; write `WORK/edits.json`: `{"remove":[{"from":41,"to":58,"why":"retake"}]}`. Show mistake cuts to the founder before cutting.
3. `SKILL/scripts/tml.sh cut WORK --dry-run --style STYLE --captions yes|no`, then without `--dry-run` (`--no-silence`, `--pause 0.15` optional).
4. Read `SKILL/references/story-guide.md`, `SKILL/styles/STYLE/style.md` and the helpers in `base.js`; write `WORK/story.js` (`var EDIT = { D, SPANS, draw(ctx,t), score(k) }`).
5. `SKILL/scripts/tml.sh render WORK --check`, then `--stills auto`; open `WORK/stills/contact.png` and fix what is wrong.
6. `SKILL/scripts/tml.sh render WORK` writes `WORK/final.mp4`. Listening and founder review stay PENDING until done.

## Insert for the faceless documentary (no recording)
Make a plain `cut.mp4` of the length you need (a background colour or licensed footage), plus `WORK/edit.json` `{"style":"data-story"}` and `story.js`, then steps 5 and 6.

Styles: `styles/index.json`. Fonts in `assets/fonts` are Google Fonts families (SIL OFL); the package ships no licence texts, so confirm before publishing a new family.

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
