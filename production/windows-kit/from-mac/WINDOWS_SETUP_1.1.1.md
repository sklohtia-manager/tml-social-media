# Windows setup from Git, kit 1.1.1 (WO-06). Supersedes WINDOWS_SETUP.md (1.1.0)

Nothing here is paid. Python packages from `requirements-*.txt` are the only download.

## Prerequisites (check; install only with approval)
Python 3.9–3.11 (Mac 3.9.6), Git for Windows (Git Bash runs the `.sh` scripts), FFmpeg on PATH (Mac 9.1).

## 1. Get the code (this repository)
`git pull` to the commit given in the WO-06 hand-over, then in PowerShell from `production\windows-kit\from-mac`:
`powershell -ExecutionPolicy Bypass -File setup-studio-1.1.1.ps1 -Root D:\TML-Media-Studio`

It verifies every file here against `SHA256SUMS.txt`, copies them into the Mac layout (`tools\`, `tools\media-skills\`, `price-of-our-choices\src\`, `price-of-our-choices\assets\brand\`), creates `.tools\venv` and `.tools\asr-venv` with Git Bash `bin/python` shims, and sets `TML_ROOT`, `TML_REGISTRY_DB` and **`TML_FINAL_LUFS=-14`** for your Windows user. A `CHANGED` line usually means Git converted line endings: run `git config core.autocrlf false`, delete and re-checkout `production/windows-kit`, and run again.

## 2. Files that are not in Git (the script lists any that are missing)
Kept out of this public repository by the standing rule (no models, no private records):
| File | Where it comes from | Check |
|---|---|---|
| `.tools\kokoro\model.onnx`, `voices\bf_emma.bin`, `tokenizer.json`, `config.json` | The private `TML-Windows-Kit-1.1.1.zip` (byte-identical to the Mac). Alternative: the public Hugging Face repository `onnx-community/Kokoro-82M-ONNX` (Apache-2.0) | SHA-256s in `..\narration-profile.json`; the setup script refuses a mismatch |
| `registry\visual_assets.sqlite` (originality registry, 5,463 assets) | The private ZIP, `registry\` | needed by prerender/postrender; do not render without it |
| Rulebook (`CLAUDE.md`, `AGENTS.md`, V3 standard, founder decisions) | The private ZIP, `rulebook\` | owner's private operating brief |

Unzip the private ZIP into `D:\TML-Media-Studio` **first**, then run step 1 (Git's code is newer and overwrites the ZIP's code).

## 3. Acceptance test (from Git Bash in `$TML_ROOT/price-of-our-choices/src`)
Copy the test skeletons once: `mkdir -p ../episodes && cp -r <repo>/production/windows-kit/from-mac/examples/acceptance-test/episodes/* ../episodes/`
1. Registry: `../../.tools/venv/bin/python ../../tools/visual-registry/test_registry.py` → all pass.
2. Renders: `bash revoice.sh kt01 KIT-TEST v1` and `bash revoice.sh kt01s KIT-TEST-S v1`. Each must show word match ≥ 0.90, `prerender ... PASS`, pacing `KIT-TEST: PASS` / `KIT-TEST-S: WARN · 0 FAIL, 1 WARN` (the 4.3 s opening test card), `postrender ... PASS`, defects `"result": "PASS"`. Compare frames with `examples/acceptance-reference/*_mac.mp4`.
3. V4 timing: the checklist cuts in at about 4.3 s on "If you can read"; rows brighten at about 7.0, 8.0, 8.7 s.
4. Loudness: `ffmpeg -nostats -i ../episodes/KIT-TEST/audio/kt01/narration_master.wav -af ebur128 -f null -` → -16 ± 0.5 LUFS; the same on `mix_master.wav` → **-14 ± 0.5 LUFS** (see `AUDIO_LOUDNESS_STANDARD.md`).
5. Package: defects PASS, a test thumbnail (`ffmpeg -v error -ss 9 -i …KIT-TEST_long_1920x1080_v1.mp4 -frames:v 1 …KIT-TEST_thumbnail.jpg`), then from `$TML_ROOT`: `.tools/venv/bin/python tools/upload-ready/upload_ready.py build <repo>/production/windows-kit/from-mac/kit-test-upload-spec.json` → `UPLOAD-READY` with `AWAITING-OWNER-APPROVAL.txt`. Never run `approve`.
6. Record the result in the tracker, then follow `WINDOWS_FIRST_PRODUCTION.md` (Everyday AI: Windows only).

Silent execution applies: check media with ffmpeg/ebur128 and frame grabs; never play audio or video.
