# Windows setup for the TML Media Studio pipeline (kit 1.1.0)

Run once, on the Windows laptop, by the founder (it creates Python environments and downloads Python packages; nothing is paid). Nothing here touches the Mac.

## Prerequisites (check, do not install without approval)
- Python 3.9–3.11 (the Mac uses 3.9.6), Git for Windows (provides **Git Bash**, needed for the `.sh` pipeline scripts), FFmpeg on PATH (the Mac uses 9.1).

## Steps
1. Choose the workspace, e.g. `D:\TML-Media-Studio`, and set it once:
   `setx TML_ROOT D:\TML-Media-Studio`
2. Copy this folder's `tools\`, `skills\` and `pipeline\price-of-our-choices-src\` into the workspace at their Mac paths:
   `tools\...`, `tools\media-skills\...`, `price-of-our-choices\src\...`. The setup script does this.
3. Unzip the private `TML-Windows-Kit-1.1.0-media.zip` into the workspace (rulebook, registry database, Kokoro model to `.tools\kokoro\`, fonts and binaries).
4. In PowerShell:
   `powershell -ExecutionPolicy Bypass -File setup-studio.ps1 -Root D:\TML-Media-Studio`
   It creates `.tools\venv` and `.tools\asr-venv` from the requirement files, adds a Git Bash shim so the scripts' `.tools/venv/bin/python` path works, sets `TML_REGISTRY_DB`, and verifies the Kokoro model SHA-256s against `narration-profile.json`.
5. Pixabay key (only if fetching new footage): set the user environment variable `PIXABAY_API_KEY` (never in Git, never in a file in the workspace). On the Mac the key lives in the Keychain; the tool falls back to the environment variable.

## Acceptance test (the migration is not complete until these pass on the laptop)
From Git Bash in `$TML_ROOT/price-of-our-choices/src`:
1. `python ../../tools/visual-registry/test_registry.py` (throw-away database).
2. Narration: render one sentence with profile C and compare loudness and duration with the Mac sample in the private ZIP (`examples/narration-check.wav`).
3. A small Short and a small landscape render: `bash revoice.sh <kind> <PROJECT> v1` on a two-beat test script (see `examples/acceptance-test/`).
4. `python ../../tools/media-qc/defects.py <file>`, thumbnail via `package.py`, package via `upload_specs.py`.
5. Update the tracker and resume a queued task with `python tools\prodqueue.py list --device windows` (coordination repository).

Known risks to check first: `piper-tts` (espeak phonemiser) wheels on Windows, path separators in any script that builds paths as strings, and Git Bash line endings (`.gitattributes` keeps `*.sh` as LF).
