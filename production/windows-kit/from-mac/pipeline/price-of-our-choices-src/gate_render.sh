#!/bin/bash
# usage: gate_render.sh KIND PROJECT VERSION   manifest → prerender → render → postrender (stops on prerender failure)
set -e
cd "$(dirname "$0")"
TALL=$([[ $1 == *s ]] && echo short_1080x1920 || echo long_1920x1080)
OUT=../episodes/$2/output/$2_${TALL}_$3.mp4
mkdir -p ../episodes/$2/output
TML_PROJECT=../episodes/$2 ../../.tools/venv/bin/python manifest.py $1 $2 ../episodes/$2 | tail -1
(cd ../.. && .tools/venv/bin/python tools/visual-registry/registry.py prerender $2 price-of-our-choices/episodes/$2/visual_manifest.json 2>&1 | tail -4) | tee /dev/stderr | grep -q PASS
TML_PROJECT=../episodes/$2 ../../.tools/venv/bin/python render.py $1 --out $OUT 2>&1 | tail -1
TML_PROJECT=../episodes/$2 ../../.tools/venv/bin/python pacing_check.py $1 $2 2>&1 | tail -1   # V4 pacing report (standard section 22)
cd ../.. && .tools/venv/bin/python tools/visual-registry/registry.py postrender $2 price-of-our-choices/episodes/$2/output/$(basename $OUT) price-of-our-choices/episodes/$2/visual_manifest.json 2>&1 | head -1
grep -E "Sustained|Single" price-of-our-choices/episodes/$2/output/$2_visual_originality_report.md
# permanent defect gate (2 Dec 2026): black frames, green screen, frozen picture, silences, ending, subtitle overlaps
.tools/venv/bin/python tools/media-qc/defects.py price-of-our-choices/episodes/$2/output/$(basename $OUT) --srt price-of-our-choices/episodes/$2/build/$1/$1.srt --json price-of-our-choices/episodes/$2/output/$2_defects_$3.json | cut -c1-400
