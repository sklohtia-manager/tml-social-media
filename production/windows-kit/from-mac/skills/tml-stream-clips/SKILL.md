---
name: tml-stream-clips
description: Turn a local long-form TML documentary or recording (MP4) into standalone vertical Shorts with accurate captions, a hook and chosen framing. Use when asked to make Shorts or clips from an existing local video. Local files only; no downloads, browser cookies, third-party video discovery, uploads or publishing.
---

# TML Stream Clips (rebuilt from the "stream-clips" package's design, reviewed 1 December 2026)

`SKILL` is this folder. Only process videos TML made or has the rights to. Never download, never post.

1. `SKILL/scripts/clips.sh scan VIDEO.mp4 --out output/clips/<name>`
2. Read `transcript.txt` yourself and choose moments (do not call another AI CLI). Each clip must make sense with no context, open on its hook, end on its payoff, and run 8-59.5 s.
3. Look at the source frames in each range (`ffmpeg -ss T -i VIDEO -frames:v 1 f.jpg`) and write `picks.json` (format in `scripts/clips.py`). `framing: fit` for charts, slides and text; `crop` for people; set `focus` so nothing important is lost. If the source already has burned-in captions, set `"captions": false` on the pick so there is only one set. Use `fix` to correct misheard words after checking them against the script or subtitles.
4. `SKILL/scripts/clips.sh render output/clips/<name>`; open every `*.jpg` sheet and fix.
5. Check every figure and name in the captions against the source script. Listening and founder review stay PENDING. Sources and "General information only" notes from the long video must still appear where a figure is shown.

Style follows `docs/TML_PREMIUM_SHORT_STANDARD.md`. A clip of a low-quality source stays low quality: this tool does not make it premium.

## Zero visual reuse (mandatory, 2 December 2026)
Applies to anything this skill renders or illustrates: no visual asset, composition, storyboard or thumbnail from an earlier TML video, and no repeats within one. Characters, scene art and templates shipped with a style count as reused after their first video; only TML logos, approved fonts, brand colours and standard branding are exempt. Claim and check with `tools/visual-registry/README.md`; rule and gates in `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 18.

## Project ID and publishing checks (mandatory, 2 December 2026)
Before starting: search the master tracker and reserve the next free project ID (append a row; never reuse or renumber). Before any title, description or thumbnail: verify the actual final MP4, its subtitles and thumbnail by project ID (never by episode number), choose one deliverable per production, and refresh the register with `tools/publishing-register/build_register.py`. Full checklist: `tools/media-skills/common/PUBLISHING_GATES.md`.

## Cinematic standard (mandatory, 2 December 2026)
Zero reuse means fresh licensed footage, not no footage. AI Career and Future of Your Working Life documentaries use cinematic, realistic human footage (fresh clips claimed via the registry); animation only for data, quotes and explanations. No cartoon characters, static slides or generic presentation graphics. AI-C01 to AI-C05 are style benchmarks only. Rule: `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 19.

## Finishing a production: UPLOAD-READY
Build the clean `UPLOAD-READY` package described in `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 20 (`tools/upload-ready/upload_ready.py`). Never approve or publish.

## Silent execution
Never play audio or video through the speakers; check media silently; see `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`.
Browser and web research: never leave a video or audio page playing. Read transcripts, captions and page text only; mute and pause any media immediately (`document.querySelectorAll('video,audio')`), then close the tab when the research is done. Check for a lingering macOS audio assertion with `pmset -g assertions | grep -i 'Playing audio'` after any browser work. Text-to-speech (`say`, browser speech synthesis) is never used.
