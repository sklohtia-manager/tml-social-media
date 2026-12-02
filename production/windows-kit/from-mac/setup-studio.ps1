# TML Media Studio: Windows workspace setup (kit 1.1.0). Run by the founder. Creates venvs and copies the exported pipeline.
# It does not install Python, Git or FFmpeg; it stops if they are missing.
param([Parameter(Mandatory=$true)][string]$Root)
$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

foreach ($cmd in "python", "git", "ffmpeg", "bash") {
  if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "$cmd not found on PATH. Install it (with approval) and run again." }
}
New-Item -ItemType Directory -Force -Path $Root | Out-Null
[Environment]::SetEnvironmentVariable("TML_ROOT", $Root, "User")
[Environment]::SetEnvironmentVariable("TML_REGISTRY_DB", (Join-Path $Root "registry\visual_assets.sqlite"), "User")

# 1. copy exported code to the Mac-relative paths
Copy-Item -Recurse -Force (Join-Path $Here "tools\*") (Join-Path $Root "tools")
New-Item -ItemType Directory -Force -Path (Join-Path $Root "tools\media-skills") | Out-Null
Copy-Item -Recurse -Force (Join-Path $Here "skills\*") (Join-Path $Root "tools\media-skills")
New-Item -ItemType Directory -Force -Path (Join-Path $Root "price-of-our-choices\src") | Out-Null
Copy-Item -Recurse -Force (Join-Path $Here "pipeline\price-of-our-choices-src\*") (Join-Path $Root "price-of-our-choices\src")

# 2. virtual environments
$T = Join-Path $Root ".tools"
New-Item -ItemType Directory -Force -Path $T | Out-Null
python -m venv (Join-Path $T "venv")
& (Join-Path $T "venv\Scripts\python.exe") -m pip install -r (Join-Path $Here "requirements-studio.txt")
python -m venv (Join-Path $T "asr-venv")
& (Join-Path $T "asr-venv\Scripts\python.exe") -m pip install -r (Join-Path $Here "requirements-asr.txt")

# 3. Git Bash shims: the scripts call .tools/venv/bin/python and .tools/asr-venv/bin/python
foreach ($v in "venv", "asr-venv") {
  $bin = Join-Path $T "$v\bin"
  New-Item -ItemType Directory -Force -Path $bin | Out-Null
  $shim = "#!/bin/sh`nexec `"`$(dirname `"`$0`")/../Scripts/python.exe`" `"`$@`"`n"
  [IO.File]::WriteAllText((Join-Path $bin "python"), $shim)
}

# 4. verify the Kokoro model is byte-identical to the Mac
$prof = Get-Content (Join-Path $Here "..\narration-profile.json") -Raw | ConvertFrom-Json
$ok = $true
foreach ($p in $prof.modelFilesSha256.PSObject.Properties) {
  $f = Join-Path $T ("kokoro\" + $p.Name)
  if (-not (Test-Path $f)) { Write-Host "MISSING $f (unzip the private media ZIP first)"; $ok = $false; continue }
  $h = (Get-FileHash $f -Algorithm SHA256).Hash.ToLower()
  if ($h -ne $p.Value) { Write-Host "HASH MISMATCH $f"; $ok = $false } else { Write-Host "ok $($p.Name)" }
}
if (-not $ok) { throw "Kokoro model check failed. Do not narrate until it passes." }
Write-Host "Setup complete. Open a new terminal (environment variables), then run the acceptance test in WINDOWS_SETUP.md."
