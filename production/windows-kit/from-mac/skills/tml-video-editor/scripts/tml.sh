#!/bin/bash
# tml.sh transcribe|cut|render|preview|captions [args]  : picks the existing venv for each step; offline.
set -eu
H="$(cd -P "$(dirname "$0")" && pwd)"; . "$H/../../common/ffmpeg-env.sh"
cmd="${1:?usage: tml.sh transcribe|cut|render|preview|captions ...}"; shift
case "$cmd" in
  transcribe) exec "$TML_ROOT/.tools/asr-venv/bin/python" -B "$H/transcribe.py" "$@" ;;
  cut|render|preview|captions) exec "$TML_ROOT/.tools/venv/bin/python" -B "$H/$cmd.py" "$@" ;;
  *) echo "unknown command $cmd" >&2; exit 2 ;;
esac
