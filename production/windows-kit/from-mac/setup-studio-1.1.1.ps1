# TML Media Studio: Windows setup from Git (kit 1.1.1, WO-06). Run from this folder:
#   powershell -ExecutionPolicy Bypass -File setup-studio-1.1.1.ps1 -Root D:\TML-Media-Studio
# It does not install Python, Git or FFmpeg; it stops if they are missing. Only the pip packages in the requirement files are downloaded.
param([Parameter(Mandatory=$true)][string]$Root)
$ErrorActionPreference = "Stop"
$Here = $PSScriptRoot
foreach ($cmd in "python", "git", "ffmpeg", "bash") {
  if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "$cmd not found on PATH. Install it (with approval) and run again." }
}

# 1. verify this folder against SHA256SUMS.txt (git checks out text with LF; .gitattributes keeps it that way)
$bad = 0
Get-Content (Join-Path $Here "SHA256SUMS.txt") | ForEach-Object {
  $h, $p = $_ -split "  ", 2
  $f = Join-Path $Here ($p -replace "/", "\")
  if (-not (Test-Path $f)) { Write-Host "MISSING $p"; $bad++ }
  elseif ((Get-FileHash $f -Algorithm SHA256).Hash.ToLower() -ne $h) { Write-Host "CHANGED $p"; $bad++ }
}
if ($bad) { throw "$bad file(s) missing or changed (check core.autocrlf is false for this repo). Do not continue." }
Write-Host "All files match SHA256SUMS.txt"

# 2. copy into the studio layout the scripts expect (same relative paths as the Mac)
New-Item -ItemType Directory -Force -Path (Join-Path $Root "tools"), (Join-Path $Root "price-of-our-choices\src"), (Join-Path $Root "price-of-our-choices\assets\brand"), (Join-Path $Root "tools\media-skills") | Out-Null
Copy-Item -Recurse -Force (Join-Path $Here "tools\*") (Join-Path $Root "tools")
Copy-Item -Recurse -Force (Join-Path $Here "skills\*") (Join-Path $Root "tools\media-skills")
Copy-Item -Recurse -Force (Join-Path $Here "pipeline\price-of-our-choices-src\*") (Join-Path $Root "price-of-our-choices\src")
Copy-Item -Force (Join-Path $Here "brand\*") (Join-Path $Root "price-of-our-choices\assets\brand")

# 3. environment: registry database and the Windows final-mix loudness (-14 LUFS; narration stays -16)
[Environment]::SetEnvironmentVariable("TML_ROOT", $Root, "User")
[Environment]::SetEnvironmentVariable("TML_REGISTRY_DB", (Join-Path $Root "registry\visual_assets.sqlite"), "User")
[Environment]::SetEnvironmentVariable("TML_FINAL_LUFS", "-14", "User")
$env:TML_FINAL_LUFS = "-14"

# 4. virtual environments and Git Bash shims (scripts call .tools/venv/bin/python)
$T = Join-Path $Root ".tools"
foreach ($v in @(@("venv", "requirements-studio.txt"), @("asr-venv", "requirements-asr.txt"))) {
  $py = Join-Path $T "$($v[0])\Scripts\python.exe"
  if (-not (Test-Path $py)) { python -m venv (Join-Path $T $v[0]) }
  & $py -m pip install -r (Join-Path $Here $v[1])
  $bin = Join-Path $T "$($v[0])\bin"
  New-Item -ItemType Directory -Force -Path $bin | Out-Null
  [IO.File]::WriteAllText((Join-Path $bin "python"), "#!/bin/sh`nexec `"`$(dirname `"`$0`")/../Scripts/python.exe`" `"`$@`"`n")
}

# 5. files that are NOT in Git (private ZIP or download): report, do not fake
$prof = Get-Content (Join-Path $Here "..\narration-profile.json") -Raw | ConvertFrom-Json
foreach ($p in $prof.modelFilesSha256.PSObject.Properties) {
  $f = Join-Path $T ("kokoro\" + $p.Name)
  if (-not (Test-Path $f)) { Write-Host "MISSING Kokoro $($p.Name): see WINDOWS_SETUP_1.1.1.md step 2" }
  elseif ((Get-FileHash $f -Algorithm SHA256).Hash.ToLower() -ne $p.Value) { throw "Kokoro $($p.Name) hash differs from the Mac. Do not narrate with it." }
  else { Write-Host "ok Kokoro $($p.Name)" }
}
if (-not (Test-Path (Join-Path $Root "registry\visual_assets.sqlite"))) { Write-Host "MISSING registry\visual_assets.sqlite: see WINDOWS_SETUP_1.1.1.md step 2. Do not render without it." }
Write-Host "Setup done. Open a new terminal (for TML_FINAL_LUFS), then run the acceptance test in WINDOWS_SETUP_1.1.1.md."
