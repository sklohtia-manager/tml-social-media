#!/bin/bash
# fs.sh new <style> <name> | voice|estimate|words|mix <project> | capture <project> <mode ...>
# Picks the existing venv for each step. Offline: no installs, downloads or uploads.
set -eu
H="$(cd -P "$(dirname "$0")" && pwd)"; . "$H/../../common/ffmpeg-env.sh"
cmd="${1:?usage: fs.sh new|voice|estimate|words|mix|capture ...}"; shift
case "$cmd" in
  new)
    style="${1:?style: paper-atlas or deep-dive}"; name="${2:?name}"
    [[ "$name" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "name: letters, digits, . _ - only" >&2; exit 2; }
    src="$H/../styles/$style/example"; [ -d "$src" ] || { echo "no style $style" >&2; exit 2; }
    dst="${FS_PROJECTS:-$TML_ROOT/output/faceless-shorts}/$name"; [ -e "$dst" ] && { echo "$dst exists" >&2; exit 2; }
    mkdir -p "$(dirname "$dst")"; cp -R "$src" "$dst"; mkdir -p "$dst/renders" "$dst/review"; echo "$dst" ;;
  voice)    exec "$TML_ROOT/.tools/venv/bin/python" -B "$H/voice.py" "$@" ;;
  estimate) exec "$TML_ROOT/.tools/venv/bin/python" -B "$H/estimate.py" "$@" ;;
  words)    exec "$TML_ROOT/.tools/asr-venv/bin/python" -B "$H/words.py" "$@" ;;
  mix)      p="$(cd "${1:?project}" && pwd)"; cd "$p"; exec "$TML_ROOT/.tools/mfm-venv/bin/python" -B tools/mix.py . ;;
  capture)  p="$(cd "${1:?project}" && pwd)"; shift; cd "$p"; exec node tools/capture.mjs "$@" ;;
  *) echo "unknown command $cmd" >&2; exit 2 ;;
esac
