# TML Windows Production Kit 1.0.0 (3 Dec 2026): partial, read first

A **transfer** of existing TML production files to the Windows laptop, not a redesign. Two parts:
1. **Repository part** (this folder + the files in `MANIFEST.json`, with SHA-256), in `sklohtia-manager/tml-social-media`.
2. **Assets ZIP** `TML-Windows-Kit-1.0.0-assets.zip` (4.5 MB, 82 files, SHA-256 in `VERSION`), sent to the founder in the Claude app. It is not committed, because the brand-kit sources come from the private repository.
Excluded: credentials, API keys, confidential founder files, private financial records, rendered videos, AI models.

## Branding update (founder, 3 Dec 2026, permanent): read before any render
The former tagline is retired. Every video ends with the spoken "This is Two Market Ledger." and a 2–3 s cinematic animation of the logo without the tagline. Nothing is spoken after it. Full rule: `brand/VIDEO_ENDING_STANDARD.md`.
- **Until kit 1.1.4 arrives:** kit 1.1.3's `kit.py` end cards still load `from-mac/brand/tml-logo-primary-white-1200.png`, which contains the tagline. Do not use those end cards as they are.
- **Use these logo files instead:** `brand/tml-logo-white-no-tagline-1200.png` (dark backgrounds) or `brand/tml-logo-primary-no-tagline.png` (light backgrounds).
- **Kit 1.1.4:** the Mac updates its live pipeline and re-exports the kit with new hashes (WO-13). Don't edit `from-mac/` files by hand.

## Ownership (founder, 3 Dec 2026)
- **Windows Claude Code owns the Everyday AI Sunday series.** The production queue enforces it (`production/agents.json` `seriesOwnership`): the Mac cannot claim Everyday AI outputs. Episode 1 (`production/queue/PKG-everydayai-20261206/`) is ready for Windows. Its OpenAI facts must be verified first (`verification-openai.md`), then QC and founder approval of the exact file.
- **The Mac remains the primary workstation until 20 Dec 2026.** Both computers produce independent assignments in parallel; Windows never interrupts or duplicates active Mac production.

## Install on Windows (no software is installed by the kit)
1. Clone or update the repository: `git clone https://github.com/sklohtia-manager/tml-social-media %USERPROFILE%\tml-social-media` (or `git -C %USERPROFILE%\tml-social-media pull`).
2. Save the ZIP from the Claude app to `%USERPROFILE%\Downloads`.
3. In PowerShell: `powershell -ExecutionPolicy Bypass -File %USERPROFILE%\tml-social-media\production\windows-kit\install.ps1`. It verifies the ZIP's SHA-256, extracts it to `%USERPROFILE%\TML\kit-1.0.0\`, checks (does not install) Python, FFmpeg and Git, runs the read-only hardware audit, and runs the repository tool tests.
4. Read, in this order: `CLAUDE.md`, `policy/FOUNDING_PRINCIPLES.md`, `policy/FINANCIAL_CONTENT_RULES.md`, `brand/LOGO_USAGE.md`, `ops/MEDIA_STRATEGY_V3.md`, `ops/MEDIA_STUDIO_HANDOFF.md`, `production/README.md`, `ops/series/everydayai.md`, `production/windows-kit/AGENTS_MEDIA_EXTRACT.md`. Then the Mac-only rules once they arrive (below).
5. Work only through `python tools\prodqueue.py list/claim/update --device windows`.

## The twelve requested items
| # | Item | Status in this kit |
|---|---|---|
| 1 | Emma settings (Kokoro version, backend, lang_code, speed, splitting, pauses, pronunciation, mastering) | **Missing: Mac only.** `narration-profile.TEMPLATE.json` lists every field; the Mac copies the approved values into `narration-profile.json` (WO-06). Only `voice = bf_emma` is known from the records; don't guess the rest. Mastering: the approved Media Studio chain applies; `tools/master_audio.py` is provisional until WO-03 |
| 2 | Ten shared production skills + scripts | **Missing: Mac only.** The only skill in Git is `.claude/skills/tml-social-media/SKILL.md` (social media policy) |
| 3 | Central visual originality registry | **Missing: Mac only** |
| 4 | Media Studio master rulebook | **Missing: Mac only** |
| 5 | VISUAL_QUALITY_GATE.md | **Missing: not in either repository** (main and media-related branches checked). Section 7 of `ops/MEDIA_STRATEGY_V3.md` **does not supersede it**: §7 is a summary written on 2 Dec and tells agents to read the existing TML master branding and production rules first. Where they differ, follow the stricter rule and ask the founder |
| 6 | Layout templates, thumbnail templates, reference frames | **Partial.** Included: the branded graphic layout system (`tools/render.py`, `tools/render_video.py`, `tools/build_cards.py`), topic-card samples, the model explainer (`ops/MODEL_EXPLAINER.md` + example), approved example graphics (ZIP). **Missing (Mac):** video layout templates, thumbnail templates, reference frames |
| 7 | Logo assets: SVG, single-colour, icon, tagline versions | **Included** (ZIP `brand-kit/`): primary logo SVG light, dark and white (single-colour); horizontal header logo with tagline and compact without; standalone symbol; app and maskable icons; favicons; social profiles; JPEG variants; transparent PNGs; the approved source artwork; brand README |
| 8 | Tech Update episode registry EP01–EP05 | **Missing: Mac only** (not in any repository) |
| 9 | Approved music and sound effects + licences | **Missing: Mac only.** Never use unlicensed music; none is in Git |
| 10 | Media instructions from AGENTS.md | **Included:** `AGENTS_MEDIA_EXTRACT.md` (AGENTS.md holds no video rules) |
| 11 | Representative approved thumbnails and video examples | **Partial:** approved static graphics in the ZIP. **Missing (Mac):** video thumbnails and video examples (rendered media is never in Git) |
| 12 | All master MD files and creative instructions | **Included** from Git (`MANIFEST.json`); Media Studio master files missing (items 2–4, 6) |

## Mac export (WO-06): delivered 3 Dec 2026 in 1.1.0 (see `from-mac/README.md`)
_Original request kept below for reference._
Claude Code on the Mac exports items 1–4, 5 (if it exists), 6, 8, 9 and 11 **between renders only (about 15 minutes, no rendering, no interruption to active production)**:
- **Text, skills and scripts** (no secrets, no founder-private files): commit to `production/windows-kit/from-mac/` in this repository, plus `narration-profile.json`.
- **Media** (music and sound effects with licence files, templates, reference frames, example thumbnails and short example clips): a second ZIP `TML-Windows-Kit-1.1.0-media.zip`, delivered to the founder privately (not to the public repository). List each file's licence.
Then bump `VERSION` to 1.1.0 and update `MANIFEST.json`.

## Rules that don't change
Brand colours, typography, logo, narration profile and output settings are never changed independently on either machine. Quality gate: `tools/video_qc.py` + a full watch-through + founder approval of the exact file. No paid software, no model downloads beyond the approved narration engine, no rendered media or models in Git.
