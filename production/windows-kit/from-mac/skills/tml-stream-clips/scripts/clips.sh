#!/bin/bash
# clips.sh scan VIDEO --out WORK | render WORK [--only N]   : offline, local files only.
set -eu
H="$(cd -P "$(dirname "$0")" && pwd)"; . "$H/../../common/ffmpeg-env.sh"
case "${1:-}" in
  scan)   exec "$TML_ROOT/.tools/asr-venv/bin/python" -B "$H/clips.py" "$@" ;;
  render) exec "$TML_ROOT/.tools/venv/bin/python" -B "$H/clips.py" "$@" ;;
  *) echo "usage: clips.sh scan VIDEO --out WORK | render WORK [--only N]" >&2; exit 2 ;;
esac
