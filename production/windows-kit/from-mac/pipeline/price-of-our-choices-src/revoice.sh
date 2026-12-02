#!/bin/bash
# usage: revoice.sh KIND PROJECT VERSION   Voice C (C-emma-humanised) re-voice + ambience mix + gated render. Old audio kept.
set -e
K=$1; P=$2; V=$3
cd "$(dirname "$0")"
E=../episodes/$P
[ -d $E/audio/$K ] && [ ! -d $E/audio/${K}_legacy_2026-12-02 ] && cp -R $E/audio/$K $E/audio/${K}_legacy_2026-12-02
[ -f $E/audio.log ] && [ ! -f $E/audio_legacy_2026-12-02.log ] && cp $E/audio.log $E/audio_legacy_2026-12-02.log; true
export TML_PROJECT=$E
../../.tools/venv/bin/python audio.py $K > $E/audio.log 2>&1
../../.tools/asr-venv/bin/python asr_check.py $K >> $E/audio.log 2>&1
../../.tools/asr-venv/bin/python word_times.py $K >> $E/audio.log 2>&1
../../.tools/venv/bin/python mix.py $K >> $E/audio.log 2>&1
grep -E "^total|word match|matched to Whisper|ambience mix" $E/audio.log
bash gate_render.sh $K $P $V 2>&1 | tail -6
