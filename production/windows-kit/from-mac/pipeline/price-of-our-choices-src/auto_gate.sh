#!/bin/bash
# usage: auto_gate.sh KIND PROJECT VERSION SPECIALS...   prerender; on BLOCKED drop those clips, rebuild, re-voice, retry (max 3); then render+postrender
K=$1; P=$2; V=$3; shift 3; SPEC=("$@")
cd "$(dirname "$0")"
for try in 1 2 3; do
  TML_PROJECT=../episodes/$P ../../.tools/venv/bin/python manifest.py $K $P ../episodes/$P > /dev/null
  OUT=$(cd ../.. && .tools/venv/bin/python tools/visual-registry/registry.py prerender $P price-of-our-choices/episodes/$P/visual_manifest.json 2>&1)
  echo "$OUT" | tail -1
  echo "$OUT" | grep -q "PASS" && break
  DROPS=$(echo "$OUT" | grep -oE "BLOCKED S[0-9]+" | awk '{print $2}' | while read sid; do python3 -c "
import json;m={s['id']:s for s in json.load(open('../episodes/$P/visual_manifest.json'))['shots']};s=m['$sid'];print(s['key']+':'+s.get('provider_key','x:0').split(':')[1])"; done)
  echo "dropping: $DROPS"
  bash drop_clips.sh $P $K "${SPEC[@]}" -- $DROPS
  export TML_PROJECT=../episodes/$P
  ../../.tools/venv/bin/python audio.py $K > ../episodes/$P/audio.log 2>&1 && ../../.tools/asr-venv/bin/python asr_check.py $K >> ../episodes/$P/audio.log 2>&1 && ../../.tools/asr-venv/bin/python word_times.py $K >> ../episodes/$P/audio.log 2>&1 && ../../.tools/venv/bin/python mix.py $K >/dev/null 2>&1
  grep total ../episodes/$P/audio.log
done
bash gate_render.sh $K $P $V 2>&1 | tail -5
