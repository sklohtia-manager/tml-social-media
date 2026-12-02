# TML Windows Production Kit 1.0.0 installer. Installs NO software: verifies and extracts the assets ZIP, checks tools, runs read-only checks.
# Usage: powershell -ExecutionPolicy Bypass -File production\windows-kit\install.ps1 [-Zip path\to\TML-Windows-Kit-1.0.0-assets.zip]
param([string]$Zip = "$HOME\Downloads\TML-Windows-Kit-1.0.0-assets.zip")
$Expected = '6a5696d6d8ac52b06aa0d7d0f482747464dadaf55476c965f384bf3fbc26c489'
$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Dest = "$HOME\TML\kit-1.0.0"
if (-not (Test-Path $Zip)) { Write-Error "ZIP not found: $Zip"; exit 1 }
$hash = (Get-FileHash -Algorithm SHA256 $Zip).Hash.ToLower()
if ($hash -ne $Expected) { Write-Error "SHA-256 mismatch ($hash). Do not use this file."; exit 1 }
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Expand-Archive -Path $Zip -DestinationPath $Dest -Force
Write-Host "Assets extracted to $Dest"
foreach ($t in 'python','ffmpeg','ffprobe','git') { if (Get-Command $t -ErrorAction SilentlyContinue) { Write-Host "OK   $t" } else { Write-Warning "MISSING $t (install separately only with approval)" } }
& powershell -ExecutionPolicy Bypass -File "$Repo\tools\hw_audit.ps1" | Out-File -Encoding utf8 "$Dest\hw-audit-windows.json"
Write-Host "Hardware audit written to $Dest\hw-audit-windows.json (commit a copy to production\benchmark\)"
Push-Location $Repo
python tools\tests\test_prodqueue.py; python tools\tests\test_lapaas_monitor.py
python tools\prodqueue.py list --agent claude-code --device windows
Pop-Location
Write-Host "Done. Read production\windows-kit\README.md next."
