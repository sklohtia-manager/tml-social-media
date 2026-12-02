# Source this. Sets TML_ROOT from this file's own location (works on macOS, Linux and WSL) and puts an FFmpeg
# that can burn captions (libass) first on PATH. The system install is not changed.
if [ -z "${TML_ROOT:-}" ]; then
  _self="${BASH_SOURCE[0]:-$0}"
  TML_ROOT="$(cd -P "$(dirname "$_self")/../../.." && pwd)"
fi
_has_ass() { "$1" -hide_banner -filters 2>/dev/null | grep -q ' ass '; }
if command -v ffmpeg >/dev/null 2>&1 && _has_ass "$(command -v ffmpeg)"; then
  :   # system FFmpeg already has libass (usual on Ubuntu / WSL)
else
  _ff="$(ls "$TML_ROOT"/.tools/venv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg-* 2>/dev/null | head -1)"
  [ -x "$_ff" ] || { echo "No FFmpeg with libass: install ffmpeg with libass, or imageio-ffmpeg in .tools/venv" >&2; return 1 2>/dev/null || exit 1; }
  mkdir -p "$TML_ROOT/.tools/media-bin" && ln -sfn "$_ff" "$TML_ROOT/.tools/media-bin/ffmpeg"
  PATH="$TML_ROOT/.tools/media-bin:$PATH"
fi
export PATH TML_ROOT HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
