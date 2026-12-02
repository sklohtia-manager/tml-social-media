# From the Mac: TML Media Studio export for Windows (kit 1.1.3, 3 December 2026)

**1.1.3 is the current export** (1.1.2 plus two pipeline fixes, below). Setup is unchanged: `WINDOWS_SETUP_1.1.1.md` and `setup-studio-1.1.1.ps1` (it copies the whole pipeline, so the V5 tools install with it). Every file below this folder is listed with its SHA-256 in `MANIFEST_1.1.3.csv` and `SHA256SUMS.txt` (`MANIFEST_1.1.1.csv` and `MANIFEST_1.1.2.csv` are kept as records).

## 1.1.3: two pipeline fixes (3 December 2026)
| File | What changed |
|---|---|
| `pipeline/price-of-our-choices-src/kit.py` | **Bug fix:** Pillow 11 drew text fully opaque whatever its alpha, so faint "not yet said" placeholders (`gh()`) and text fades showed at full strength and progressive reveals showed every item at once. Text with alpha below 1 is now drawn through a mask. Fully opaque text is unchanged. |
| `pipeline/price-of-our-choices-src/v4.py` | New optional shot option `'after_speech': seconds`: the shot starts that long after the beat's last spoken word (e.g. a silent end card). Existing scripts are unaffected. |

Verified on the Mac: text at alpha 0.2 now renders at 0.2 (RGB and RGBA canvases); OS-01 V8 rendered and passed every V5 gate with both changes. Videos rendered on Windows before 1.1.3 with `gh()` placeholders should be checked by eye.

## 1.1.2: Production Standard V5 (read `PRODUCTION_STANDARD_V5.md`)
| File | What changed |
|---|---|
| `pipeline/price-of-our-choices-src/storyboard.py` | **new**: pre-render storyboard and visual-coverage gate (essential imagery, progressive figures, holds, coverage, timestamps); blocks the render on FAIL |
| `pipeline/price-of-our-choices-src/editorial_qa.py` | **new**: independent post-render editorial QA measured on the MP4; per-shot signed review; writes the READY_TO_PUBLISH record |
| `pipeline/price-of-our-choices-src/gate_render.sh` | runs both V5 gates; `pipefail` so a failing step stops the gate |
| `pipeline/price-of-our-choices-src/render.py`, `manifest.py` | licensed archival clips (`*_archival-*.mp4` with a licence sidecar `.json`); CC BY-SA clips shown unaltered |
| `pipeline/price-of-our-choices-src/audio.py` | optional per-script `END_HOLD` (default unchanged, 1.5 s) |
| `tools/upload-ready/upload_ready.py` | `approve` refuses any video that is not READY_TO_PUBLISH under V5 (`ready` for n8n unchanged) |
| `tests/test_v5_regression.py` | the Mac regression benchmarks (PC-06, OS-01); needs Mac renders, reference only on Windows |

Tested on the Mac before export: regression ALL EXPECTATIONS MET (PC-06 v1 and OS-01 v4 FAIL; PC-06 V4 sample and OS-01 v7 pass); gate stops a failing plan before rendering; full gated render PASS (PC-17-S v3); approve refuses NOT_READY and tampered records; KIT-TEST-S storyboard 0 FAIL.

## Requested items: where each one is
| Item | Status | Path (under `production/windows-kit/`) |
|---|---|---|
| narration-profile.json (C-emma-humanised, model hashes) | transferred | `narration-profile.json` |
| voice_profiles.json (approved: `C-emma-humanised`; byte-identical to the Mac) | transferred | `from-mac/tools/narration/voice_profiles.json` |
| narrate_profile.py, kokoro_tts.py, patch.py | transferred | `from-mac/tools/narration/` |
| registry.py (+ test, README) | transferred | `from-mac/tools/visual-registry/` |
| Registry **data** (`visual_assets.sqlite`, 33.6 MB, 5,463 assets with Mac file paths) | **not in Git** (private record): private ZIP `TML-Windows-Kit-1.1.1.zip`, `registry/` | — |
| mixer.py (and ambience, grade, moves, phrases) | transferred | `from-mac/tools/editing-toolkit/` |
| defects.py | transferred | `from-mac/tools/media-qc/` |
| upload_ready.py | transferred | `from-mac/tools/upload-ready/` |
| **VISUAL_QUALITY_GATE.md** | **does not exist.** Searched the whole Mac (Documents, Desktop, Downloads) and this repository's history on 3 Dec 2026: no file by that name was ever created. The visual gates that exist are code: registry prerender/postrender, `defects.py`, `pacing_check.py` | — |
| Acceptance and qualification tests | transferred | `from-mac/tools/visual-registry/test_registry.py`; `from-mac/pipeline/price-of-our-choices-src/{script_kt01,script_kt01s,gfx_kt01}.py`; `from-mac/examples/acceptance-test/episodes/`; Mac reference renders and pacing reports in `from-mac/examples/acceptance-reference/`; `from-mac/kit-test-upload-spec.json` |
| Render/edit pipeline incl. V4 (`v4.py`, `pacing_check.py`) | transferred (live Mac versions, 3 Dec) | `from-mac/pipeline/price-of-our-choices-src/` |
| Brand fonts (Inter, Source Serif 4: SIL Open Font License) and logo | transferred (new in 1.1.1) | `from-mac/brand/` |
| Ten production skills | transferred (unchanged since 1.1.0; identical to the Mac) | `from-mac/skills/` |
| Dependencies | transferred | `from-mac/requirements-studio.txt`, `from-mac/requirements-asr.txt` |
| Kokoro model files (325 MB) | **not in Git** (model): private ZIP, or `onnx-community/Kokoro-82M-ONNX`; hashes enforced | — |
| Loudness | -16 LUFS narration stem; **-14 LUFS final mix on Windows** via `TML_FINAL_LUFS` | `from-mac/AUDIO_LOUDNESS_STANDARD.md` |

Known issue, unchanged from 1.1.0: `pipeline/price-of-our-choices-src/precheck.py` has a syntax error on the Mac too (line 29) and no script calls it; ignore it.
`test_registry.py` now generates its own test clips when the Mac's AI-C footage is absent (Windows); verified 3 Dec: PASS without footage (twice) and PASS on the Mac with real footage.

`setup-studio.ps1` and `WINDOWS_SETUP.md` are the 1.1.0 versions, kept for the record; do not use them.

---

## Kit 1.1.0 notes (superseded)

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
