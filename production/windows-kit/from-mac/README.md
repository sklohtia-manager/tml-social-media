# From the Mac: TML Media Studio export for Windows (kit 1.1.0, WO-06)

Exported by Claude Code on the Mac, 3 December 2026, between renders. Text only: no secrets, no founder-private files, no rendered media, no models.

## What is here (public repository)
| Kit item | Where |
|---|---|
| 1 Emma narration settings | `../narration-profile.json` (exact approved values, model SHA-256s) |
| 2 Ten shared production skills + scripts | `skills/` (tml-ai-content-creator-agent, tml-digital-product-agent, tml-documentary-clipping-agent, tml-faceless-shorts, tml-local-speech, tml-money-made-simple, tml-stream-clips, tml-topic-research, tml-video-editing-agent, tml-video-editor, plus `common/`) |
| 3 Originality registry: code | `tools/visual-registry/` (the database is in the private ZIP; set `TML_REGISTRY_DB`) |
| Rendering and checks | `pipeline/price-of-our-choices-src/` (documentary + Short pipeline), `tools/media-qc/`, `tools/upload-ready/`, `tools/editing-toolkit/`, `tools/narration/`, `tools/pixabay/` |
| Dependencies | `requirements-studio.txt` (render/narration venv), `requirements-asr.txt` (transcription check venv) |
| Windows setup | `WINDOWS_SETUP.md`, `setup-studio.ps1` |

Binary files (fonts, style sheets, vendored JS over 300 KB) are not in Git; they are in the private ZIP at the same relative paths.

## In the private ZIP for the founder (not in this repository)
`TML-Windows-Kit-1.1.0-media.zip`, delivered to the founder privately, with `MEDIA_MANIFEST.csv` (path, bytes, SHA-256, licence for every file):
- **4 Master rulebook** (`rulebook/`): Media Studio `CLAUDE.md`, `AGENTS.md`, `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`, international and TikTok standards, visual design and disclaimer policy, model routing, editing checklist, founder decisions. Kept out of the public repository because they are the owner's private operating brief.
- **3 Originality registry database** (`registry/visual_assets.sqlite`, a consistent snapshot) and its CSV export.
- **8 Tech Update EP01–EP05 registry** (`registries/tech-update-PRODUCTION_TRACKER.md`).
- **Kokoro model files** (Apache-2.0), byte-identical to the Mac (hashes in `narration-profile.json`).
- **Brand fonts and graphics assets** used by the pipeline, skill binaries.
- **11 Representative examples**: approved-pending thumbnails and Short covers (PC-01 to PC-08), two short example clips.

## Item 5 and item 9
- **5 VISUAL_QUALITY_GATE.md** does not exist on the Mac either. The canonical visual rules are `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` sections 18–21 (in the private rulebook) and the automated gates: registry prerender/postrender and `tools/media-qc/defects.py`.
- **9 Music and sound effects**: there are no licensed music files to transfer. Approved Voice C productions use a code-synthesised ambience bed (room, street, fridge tones from `tools/editing-toolkit/mixer.py`) and no score (V3 section 21.9). Footage is Pixabay (Pixabay Content License), recorded per production in `asset_licence_register.csv`.

## Rules that do not change
Same narration values, brand, registry and gates on both machines. The registry must be one shared history: before 21 Dec the Mac's database is authoritative; after the handover only Windows writes to it. Never run two copies of the registry independently, or the zero-reuse check breaks.
