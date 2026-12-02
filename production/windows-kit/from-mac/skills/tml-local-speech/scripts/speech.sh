#!/bin/bash
# speech.sh say "text|@file" out.wav [--voice v] [--speed n]  |  speech.sh transcribe file [--json out.json]
set -eu
H="$(cd -P "$(dirname "$0")" && pwd)"; . "$H/../../common/ffmpeg-env.sh"
cmd="${1:-}"; shift || true
case "$cmd" in
  say)        exec "$TML_ROOT/.tools/venv/bin/python" -B "$H/say.py" "$@" ;;
  transcribe) exec "$TML_ROOT/.tools/asr-venv/bin/python" -B "$H/transcribe.py" "$@" ;;
  *) echo "usage: speech.sh say TEXT OUT.wav | transcribe FILE" >&2; exit 2 ;;
esac
