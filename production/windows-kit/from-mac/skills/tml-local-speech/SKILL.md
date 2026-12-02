---
name: tml-local-speech
description: Local English narration (Kokoro) and transcription (Faster Whisper base.en) for approved TML media work. Use whenever an agent needs a voice track or a transcript. Offline; no uploads, downloads or voice cloning.
---

Work in the TML-Media-Studio folder. `SKILL` is this folder.

- Narrate: `SKILL/scripts/speech.sh say "Text." out.wav --voice bf_emma` (or `@script.txt`). Voices: af_heart, am_michael, bf_emma, bf_isabella, bm_daniel, bm_fable, bm_george, bm_lewis. None is Australian.
- Transcribe: `SKILL/scripts/speech.sh transcribe file.mp4 --json words.json`.
- Check every name and figure in a transcript by eye; listen to narration before approval.

Rules: never install, upgrade or download models without founder approval; never write into `.tools/`; no cloned or imitated real voices; nothing is uploaded or published.
Hindi is not available. Licences and security checks: `docs/SPEECH_TOOLS_CHECK.md`.

## Zero visual reuse (mandatory, 2 December 2026)
Applies to anything this skill renders or illustrates: no visual asset, composition, storyboard or thumbnail from an earlier TML video, and no repeats within one. Characters, scene art and templates shipped with a style count as reused after their first video; only TML logos, approved fonts, brand colours and standard branding are exempt. Claim and check with `tools/visual-registry/README.md`; rule and gates in `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 18.

## Project ID and publishing checks (mandatory, 2 December 2026)
Before starting: search the master tracker and reserve the next free project ID (append a row; never reuse or renumber). Before any title, description or thumbnail: verify the actual final MP4, its subtitles and thumbnail by project ID (never by episode number), choose one deliverable per production, and refresh the register with `tools/publishing-register/build_register.py`. Full checklist: `tools/media-skills/common/PUBLISHING_GATES.md`.

## Cinematic standard (mandatory, 2 December 2026)
Zero reuse means fresh licensed footage, not no footage. AI Career and Future of Your Working Life documentaries use cinematic, realistic human footage (fresh clips claimed via the registry); animation only for data, quotes and explanations. No cartoon characters, static slides or generic presentation graphics. AI-C01 to AI-C05 are style benchmarks only. Rule: `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 19.

## Real-life stories and founder privacy (mandatory, 2 December 2026)
Never identify or repeatedly reference the founder; no business, lender, family or account details. Say "draws on real-life experiences" only when the owner has confirmed and approved it; never present invented experiences as genuine; label composites and hypothetical figures on screen. Founder-attributed stories are WhatsApp-only and never enter the public publishing queue. Mature, constructive tone; no motivational speeches or guaranteed recovery. Rule: `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 20.

## Narration
Follow `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 21 and the profiles in `tools/narration/voice_profiles.json`. Approved voice: `C-emma-humanised`.

## Silent execution
Never play audio or video through the speakers; check media silently; see `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`.
Browser and web research: never leave a video or audio page playing. Read transcripts, captions and page text only; mute and pause any media immediately (`document.querySelectorAll('video,audio')`), then close the tab when the research is done. Check for a lingering macOS audio assertion with `pmset -g assertions | grep -i 'Playing audio'` after any browser work. Text-to-speech (`say`, browser speech synthesis) is never used.
