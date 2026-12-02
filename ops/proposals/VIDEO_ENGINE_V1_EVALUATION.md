# Video Production Engine Improvement V1: evaluation and proposal (for approval)

Prepared 3 Dec 2026 by the cloud session. **Nothing has been installed, replaced or rendered for publication.** The Media Strategy V3 schedule is unchanged. The current narration engine (Voice C, Humanised Emma, Kokoro `bf_emma`) stays in use until a tested alternative is approved.

**Evidence base and limits.** This cloud session has no computer attached and cannot reach YouTube, voicestudio.sh or Hugging Face. VoiceStudio was assessed from its official repository (github.com/debpalash/VoiceStudio, commit `a28e421`, 1 Dec 2026): README, `LICENSE`, `LICENSE-NOTICE.md`, `backend/config/model_licenses.json`, `docs/install/windows.md`, `docs/engines/*`, `docs/mcp.md`, `docs/expressive-speech.md`, `docs/audio-quality.md`. The canonical TML production rulebook, shared skills, narration configuration and previous technical test results live in TML Media Studio on the Mac and were **not readable** from here.

## 1. Reference videos
| Video | Status |
|---|---|
| https://youtu.be/okXuDPHjzGg | **Inaccessible** (YouTube blocked in this environment; web search returned nothing for the ID). Title, description, chapters and transcript not retrieved. |
| https://youtu.be/I-u-A-oisIU | **Inaccessible** (same). |
No software, technique, model, hardware or licensing claim is attributed to either video. To complete Task 1: Claude Code on the Mac or Windows (normal internet) records each video's title, description and chapters, plus an authorised transcript if YouTube offers one, in `production/benchmark/reference-videos.md`, then cross-checks every claim against official project documentation.

## 2. Windows hardware assessment
**Not performed: the laptop is not connected to this session.** I'm not guessing its specs. Use the read-only audit (it installs and changes nothing):
```
powershell -ExecutionPolicy Bypass -File tools\hw_audit.ps1 > hw-audit-windows.json
```
It reports CPU, RAM, GPU and driver, real VRAM (nvidia-smi), CUDA version, free disk per drive, Python and key packages (kokoro, torch, onnxruntime, faster-whisper…), FFmpeg, Git, Ollama, OpenCode, Claude Code, any existing VoiceStudio, and whether Media Studio is present. (The PowerShell script could not be test-run in this Linux environment; the macOS/Linux twin `tools/hw_audit.sh` was tested.) Commit the JSON to `production/benchmark/` (it holds no secrets).

**Decision thresholds** (from VoiceStudio's own documentation): Windows 10/11 x64, about 10 GB free for the app, its Python environment and default weights; NVIDIA GPU + driver optional for CUDA (VoxCPM2 recommends CUDA 12 or newer; CPU works but slowly); each sidecar engine environment can add several GB (a Windows CUDA torch wheel is about 3.2 GiB).

## 3. VoiceStudio compatibility assessment
| Question | Finding (source: official repository) |
|---|---|
| Licence of the app | **AGPL-3.0-only.** Commercial and internal business use of the app is free. Obligation only if we **modify** it and offer it to others over a network. The paid "Pro" commercial licence is **not needed** for internal use and is not authorised. |
| Licence of the voices | **The default engine's weights (k2-fsa/OmniVoice) are non-commercial (CC-BY-NC)**, with further Higgs Audio 2 and Meta Llama terms in its tokenizer. **Not usable for TML videos.** VoiceStudio's own licence registry marks **no** model as commercially cleared ("false" means review unresolved, not prohibited). Every engine's weights must be checked on its own model card. |
| Natural English, neutral or Australian voice | Engine-dependent. Accent follows the reference or designed voice. No Australian preset is documented. |
| Reusable narrator profile | Yes: saved voice profiles; MCP `generate_speech` accepts a `profile_id`. |
| Batch narration | Yes: queued jobs, long-form, audiobook, watch folders. |
| Sentence-level generation and pauses | Yes: `[pause 500ms]`, paragraph gaps, `[slow]`, `[fast]`, `[emphasis]`, `[spell]` on every engine; optional room-tone fill for pauses. |
| Pronunciation control | A pronunciation dictionary exists in Settings; `[spell]` for letter-by-letter. No phoneme or SSML-level control is documented. |
| Local API, CLI, MCP | Yes: local backend API, `voicestudio` CLI (installed on PATH), and an MCP server at `/mcp` (generate, transcribe, list voices, health). |
| Transcription and subtitles | Yes: local transcription with SRT export (faster-whisper and others; faster-whisper code is MIT). |
| Hindi (future) | Supported by VoxCPM2 (listed among its 30 languages) and others. Hindi production stays paused. |
| Kokoro on Windows | Only as a converted sherpa-onnx int8 model (its record lists "apache-2.0; gpl-3.0"). The MLX Kokoro build is Apple-only. Our current Kokoro pipeline runs **outside** VoiceStudio. |
| Voice cloning | Available, but **never** clone another person's voice. TML doesn't need cloning. |
| Install source | Official GitHub Releases installer (`VoiceStudio-<version>-win-x64.exe`) checked against `SHA256SUMS.txt`. The piped `irm https://voicestudio.sh/install.ps1 | iex` route is **not** recommended. |
| Footprint | App + runtime about 10 GB, plus engines and weights (see §5). Electron desktop app with a background Python backend. |

**Verdict:** VoiceStudio is a capable local toolkit (batch, MCP/API, pause tags, transcription), but **not a drop-in replacement**. Its default voice is non-commercial and it adds about 10 GB+ and a background service. Value exists only if one **commercially cleared** engine inside it sounds clearly better than Kokoro, or if its batch and transcription tools save real time. The same engine can often be run standalone with a smaller footprint.

## 4. Recommended single voice engine for testing
**VoxCPM2 (OpenBMB)**, as the only candidate. Reasons, per the VoiceStudio docs: native 48 kHz output (Kokoro and OmniVoice are 24 kHz), English and Hindi among its 30 languages, and Apache-2.0 in its model metadata. **Gates before installing:**
1. **Licence:** confirm on the official model card that the *weights* and *generated audio* may be used commercially, and record the URL and date. If unclear, stop.
2. **Voice:** use a text-designed voice or the founder's own consented recording only. Never another person's voice.
3. **Hardware:** the audit shows an NVIDIA GPU with CUDA 12+ and enough VRAM, otherwise run the test on the Mac (Apple Silicon MPS). Record the actual VRAM used.
4. **Storage and founder approval:** VoiceStudio's Model Catalogue shows the exact download and install size before installing. Report it and get approval first.
If any gate fails, the pilot runs Arm A only (current Kokoro, improved pipeline).

## 5. Estimated storage (to be confirmed by the catalogue's pre-install breakdown)
| Item | Estimate | Source |
|---|---|---|
| VoiceStudio app + Python runtime + default weights | about 10 GB | VoiceStudio Windows requirements |
| VoxCPM2 sidecar environment (CUDA torch) | up to about 3–4 GB if it can't share the main torch | disk-usage doc (Windows CUDA torch wheel about 3.2 GiB) |
| VoxCPM2 checkpoint | "multi-GB" (exact size unknown) | VoxCPM2 engine doc |
| faster-whisper model for subtitle checks (optional) | about 1–3 GB depending on size | to confirm |
| Benchmark outputs | under 50 MB | 45 s WAVs |
**Plan for about 20 GB free on a non-system drive** (set `OMNIVOICE_ENGINES_DIR` and `OMNIVOICE_DATA_DIR` there). Do **not** install the default OmniVoice weights (non-commercial). No model file is committed to GitHub.

## 6. Current versus proposed narration (benchmark design; results pending a machine)
| | Current (approved) | Arm A: current engine, improved pipeline | Arm B: VoxCPM2 (if gates pass) |
|---|---|---|---|
| Engine | Kokoro `bf_emma` (Voice C) | Kokoro `bf_emma`, unchanged settings | VoxCPM2, designed voice |
| Generation | Per approved configuration | **Sentence by sentence**, written pauses as `[pause]` silences, cached by sentence hash | Same sentence-level method |
| Sample rate | 24 kHz native (to confirm) | Resampled to 48 kHz at mastering | Native 48 kHz |
| Mastering | Per Media Studio | `tools/master_audio.py`: two-pass loudnorm, −14 LUFS, −1 dBTP, 48 kHz 24-bit WAV | Same |
| Licence | Apache-2.0 (to reconfirm on model card) | Same | To confirm (gate 1) |
| Install | None | **None** | About 15–20 GB, founder approval |
Run `tools/narration_bench.py` with `production/benchmark/narration_test_script.txt` (original, about 45 s; financial terms, Australian places, Indian names, technology terms). It measures generation time, peak RAM and VRAM, loudness, true peak, pace and silences, and produces a **blind** A/B listening sheet. Adopt Arm B only with a clearly audible or measurable improvement. Newness is not a reason.

## 7. Proposed production standards (for the canonical rulebook; not yet applied)
**Audio:** lossless WAV intermediates (48 kHz, 24-bit); integrated loudness about −14 LUFS (accept −17 to −11); true peak ≤ −1 dBTP; final AAC 192–320 kbps at 48 kHz (measure the actual output); natural pace (about 140–160 words a minute); consistent level between scenes (master the full narration, not per scene); a 40–80 ms fade on sentence joins (no clipped endings); no silence over about 1.2 s unless scripted; music only licensed or original, at least about 20 dB below the narration and lower under speech; no aggressive noise reduction or heavy compression (a 70 Hz high-pass only).
**Video:** a scene-level storyboard for every video (scene, narration sentence(s), duration, visual asset, motion, transition, on-screen text, source); every scene supports the narrative; high-resolution sources only (PNG/SVG graphics; photos at or above the output resolution; never stretch small images or low-resolution JPEGs; never upscale to claim HD); animated charts and timelines from verified data; purposeful camera movement (slow push or pan, no random motion); one transition family per video; text animations brief and readable; captions accurate, two lines max, synced from sentence timings; vertical safe margins (top 250 px, bottom 380 px of 1920, sides 60 px); a hook in the first 3 s; a complete conclusion. TML colours, Inter typography and the logo exactly as in `brand/LOGO_USAGE.md`.
**Output profiles** (H.264 High, yuv420p, constant 30 fps, `+faststart`; encode by quality, then verify the actual bitrate):
| Profile | Size | Video | Audio | Reference encode |
|---|---|---|---|---|
| Vertical short | 1080×1920, 9:16 | 10–16 Mbps | AAC 48 kHz, 192–320 kbps | `-c:v libx264 -preset slow -crf 18 -maxrate 16M -bufsize 32M -profile:v high -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart` |
| Landscape long | 1920×1080, 16:9 | 12–20 Mbps | same | same with `-maxrate 20M -bufsize 40M` |
Verified here: that encode gave 10.1 Mbps on a 1080×1920 test pattern; requested 256 kbps AAC measured 152 kbps on a pure tone (simple audio uses fewer bits), which is why output is measured, not assumed. `tools/video_qc.py` now reports bitrates and warns outside these ranges (warnings only).
**Conflict to resolve:** the current 500 MB file limit (`ops/MEDIA_STUDIO_HANDOFF.md`, `tools/video_qc.py`) is below a 7-minute long-form at 20 Mbps (about 1.05 GB). Proposal: keep 500 MB for Shorts; allow 2 GB for long-form (YouTube accepts far larger).

## 8. Technical pilot plan (short; no full-length renders; outside the 19 Dec production sprint where possible)
1. **Audit (15 min, Windows and Mac):** run `tools/hw_audit.ps1` / `tools/hw_audit.sh`; commit the JSON.
2. **Reference videos (30 min, Mac):** complete §1 from accessible material only.
3. **Arm A (1 h, no installs):** current Kokoro `bf_emma` on the test script, one-shot vs sentence-level with pauses plus `master_audio.py`; run `narration_bench.py`; blind-score.
4. **Arm B gate check (30 min):** VoxCPM2 licence, voice and hardware gates; report the exact install size. **Stop for founder approval.**
5. **Arm B (2 h, after approval):** install VoiceStudio from GitHub Releases (checksum verified) onto the data drive; add VoxCPM2 only; same script and benchmark; uninstall afterwards if not adopted.
6. **Decision:** founder listens blind; adopt only on a clear improvement; update the canonical rules (§9) in one approved change.
7. **60-second pilot Short** (unpublished) through storyboard → sentence narration → mastering → render → `video_qc.py`, to prove the pipeline end to end.
Recommended timing: steps 1–3 now (no installs, low risk); steps 4–7 after 19 Dec, so the accelerated production plan isn't disrupted.

## 9. Reusable architecture and exact files to update
| Component | Today | Proposal (AI used only where marked) |
|---|---|---|
| 1 Research | Cloud routines → `production/queue/` | Unchanged (AI) |
| 2 Script | Cloud routines | Unchanged (AI) |
| 3 Scene planning | Visual plan in `script-<id>.md` | Add a machine-readable `storyboard.json` to each package (AI, once, in the cloud) |
| 4 Voice | Approved Kokoro configuration (Mac) | Sentence-level generation from `storyboard.json`, cached by sentence hash, fixed narrator profile file (script) |
| 5 Visual assets | Media Studio + originality registry | Unchanged; storyboard names each asset and its licence |
| 6 Composition | Media Studio / `tools/render_video.py` | Deterministic render from the storyboard (script) |
| 7 Subtitles | SRT drafts in packages | Generated from sentence timings; optional faster-whisper check (script) |
| 8 Audio mastering | Media Studio | `tools/master_audio.py` (script) |
| 9 Rendering | Media Studio settings | The fixed profiles in §7 (script) |
| 10 QC | `tools/video_qc.py` + a full watch | Unchanged, plus bitrate checks (done) |
| 11 Package | Official UPLOAD-READY tool + `upload-<id>.md` | Unchanged |
AI reasoning happens once per package in the cloud (1–3) and at the human review; components 4–11 are deterministic scripts, so re-renders cost no tokens. The current pipeline keeps running until each new component passes the pilot.

**Files to update after approval (one change, no competing master files):**
- **Canonical (Mac, Media Studio):** the master production rulebook, the relevant shared production skills (audio, rendering, QC) and the approved narration configuration. Claude Desktop identifies the exact filenames there; they are not visible from the cloud.
- **This repository:** `production/README.md` (quality gate: audio standards, output profiles, storyboard); `ops/MEDIA_STRATEGY_V3.md` §7 (pointer to the standards); `ops/MEDIA_STUDIO_HANDOFF.md` (spec table: AAC 192–320 kbps, 48 kHz, bitrate ranges, long-form size limit); `tools/video_qc.py` (size limit by format, if approved); `ops/series/techvideo.md` and `ops/series/everydayai.md` (packages include `storyboard.json`).
- **Rule for every agent** (Claude Code, Codex, OpenCode, Mac, Windows, Ollama-assisted): read the canonical rules first; **never** change brand colours, typography, logo, narration profile or output settings independently. Changes go through one founder-approved update of the canonical files.

Already added (tools and test material only; no rule changes): `tools/narration_bench.py`, `tools/master_audio.py`, `tools/hw_audit.ps1`, `tools/hw_audit.sh`, `production/benchmark/`, bitrate warnings in `tools/video_qc.py`.

## 10. Risks, blockers and rollback
| Risk or blocker | Mitigation |
|---|---|
| Reference videos and the laptop not reachable from the cloud | Tasks 1, 2 and 4 run on the machines (§8 steps 1–3) |
| Non-commercial voice weights (OmniVoice default) | Never install or use them; licence gate for every engine |
| No model cleared by VoiceStudio's own registry | Our own model-card check with URL and date before any use |
| AGPL obligations | Use unmodified and internally; no network service to others |
| Disk (10–20 GB) and GPU limits | Pre-install size report; data drive; founder approval |
| Windows Smart App Control blocking downloaded runtime files | VoiceStudio troubleshooting doc; otherwise test on the Mac |
| Voice consistency across a series | Keep Voice C for existing series; a new engine applies only to new series after approval |
| Mid-sprint disruption before 19 Dec | Steps 4–7 after 19 Dec |
| Remote install script | Releases installer + SHA256 only |
**Rollback:** nothing current is changed until approval. To undo a pilot: VoiceStudio uninstaller with "delete downloads" (voices and projects are kept by default; delete the pilot folder manually); remove the data-drive folders; the Kokoro configuration and Media Studio pipeline are untouched throughout. Repository tools are additive and can be removed in one commit.
