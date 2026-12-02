#!/usr/bin/env bash
# TML production machine audit (macOS/Linux). READ-ONLY: installs, changes and downloads nothing.
#   bash tools/hw_audit.sh > hw-audit-mac.json
v() { command -v "$1" >/dev/null 2>&1 && "$@" 2>&1 | head -1 || echo "not found"; }
if [ "$(uname)" = "Darwin" ]; then
  cpu=$(sysctl -n machdep.cpu.brand_string); ram=$(( $(sysctl -n hw.memsize) / 1073741824 ))
  gpu=$(system_profiler SPDisplaysDataType 2>/dev/null | awk -F': ' '/Chipset Model|Total Number of Cores|Metal/ {printf "%s; ", $2}')
else
  cpu=$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2); ram=$(( $(grep MemTotal /proc/meminfo | awk '{print $2}') / 1048576 ))
  gpu=$(command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || echo "no nvidia-smi")
fi
pkgs=$(python3 -m pip list --format=freeze 2>/dev/null | grep -E -i '^(kokoro|misaki|torch|onnxruntime|soundfile|numpy|faster-whisper|openai-whisper|mlx|mlx-audio|moviepy|Pillow)==' | tr '\n' ' ')
cat <<JSON
{"checkedAt":"$(date -u +%FT%TZ)","os":"$(uname -sr) $(sw_vers -productVersion 2>/dev/null)","cpu":"${cpu# }","ramGB":$ram,
 "gpu":"$gpu","diskFree":"$(df -h "$HOME" | awk 'NR==2{print $4" free of "$2}')",
 "python":"$(v python3 --version)","pythonPackages":"$pkgs","ffmpeg":"$(v ffmpeg -version)","git":"$(v git --version)",
 "ollama":"$(v ollama --version)","opencode":"$(v opencode --version)","claude":"$(v claude --version)",
 "tmlMediaStudio":$([ -d "$HOME/Documents/Projects/TML-Media-Studio" ] && echo true || echo false)}
JSON
