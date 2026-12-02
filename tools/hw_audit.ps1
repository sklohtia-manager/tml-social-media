# TML production machine audit (Windows). READ-ONLY: installs, changes and downloads nothing.
# Run in PowerShell:  powershell -ExecutionPolicy Bypass -File tools\hw_audit.ps1 > hw-audit-windows.json
$ErrorActionPreference = 'SilentlyContinue'
function Ver($cmd, $arg) { $c = Get-Command $cmd -ErrorAction SilentlyContinue; if ($c) { (& $cmd $arg 2>&1 | Select-Object -First 1) -join '' } else { 'not found' } }
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$cs  = Get-CimInstance Win32_ComputerSystem
$os  = Get-CimInstance Win32_OperatingSystem
$gpus = Get-CimInstance Win32_VideoController | ForEach-Object { @{ name = $_.Name; driver = $_.DriverVersion; adapterRamMB_reported = [math]::Round($_.AdapterRAM/1MB) } }
$nvsmi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
$nv = if ($nvsmi) { (& nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version --format=csv,noheader 2>&1) -join '; ' } else { 'nvidia-smi not found (no NVIDIA GPU or driver)' }
$cuda = if ($nvsmi) { ((& nvidia-smi 2>&1) | Select-String 'CUDA Version' | Select-Object -First 1).ToString().Trim() } else { 'n/a' }
$disks = Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | ForEach-Object { @{ drive = $_.DeviceID; freeGB = [math]::Round($_.FreeSpace/1GB,1); sizeGB = [math]::Round($_.Size/1GB,1) } }
$py = @(); foreach ($p in 'python','python3','py') { $v = Ver $p '--version'; if ($v -ne 'not found') { $py += "$p -> $v" } }
$pip = if (Get-Command python -ErrorAction SilentlyContinue) { (& python -m pip list --format=freeze 2>$null | Select-String -Pattern '^(kokoro|misaki|torch|onnxruntime|onnxruntime-gpu|soundfile|numpy|faster-whisper|openai-whisper|moviepy|Pillow)==' ) -join ', ' } else { 'python not found' }
$result = [ordered]@{
  checkedAt = (Get-Date).ToString('s'); os = "$($os.Caption) $($os.Version)"; machine = $cs.Model
  cpu = "$($cpu.Name) ($($cpu.NumberOfCores) cores / $($cpu.NumberOfLogicalProcessors) threads)"
  ramGB = [math]::Round($cs.TotalPhysicalMemory/1GB,1); gpus = $gpus; nvidia = $nv; cuda = $cuda
  disks = $disks; python = $py; pythonPackages = $pip
  ffmpeg = Ver 'ffmpeg' '-version'; ffprobe = Ver 'ffprobe' '-version'; git = Ver 'git' '--version'
  ollama = Ver 'ollama' '--version'; opencode = Ver 'opencode' '--version'; claude = Ver 'claude' '--version'
  voicestudio = Ver 'voicestudio' '--version'
  tmlMediaStudio = (Test-Path "$HOME\Documents\Projects\TML-Media-Studio")
  tmlSocialMediaClone = (Test-Path "$HOME\tml-social-media") -or (Test-Path "$HOME\Documents\Projects\tml-social-media")
  note = 'adapterRamMB_reported from WMI caps at 4096 MB; use the nvidia-smi memory.total value for real VRAM.'
}
$result | ConvertTo-Json -Depth 4
