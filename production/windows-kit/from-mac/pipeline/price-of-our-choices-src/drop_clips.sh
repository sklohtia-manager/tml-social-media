#!/bin/bash
# usage: drop_clips.sh PROJECT KIND SPECIALS... -- SLOT:ID ...   remove duplicate picks, release claims, rebuild script from generated copy
P=$1; K=$2; shift 2; SPEC=(); while [[ $1 != -- ]]; do SPEC+=("$1"); shift; done; shift
cd "$(dirname "$0")"
for x in "$@"; do slot=${x%%:*}; id=${x##*:}
  python3 -c "import json;p='../episodes/$P/footage_picks.json';d=json.load(open(p));d['picks'].pop('$slot',None);d['vetoed'].append($id);json.dump(d,open(p,'w'),indent=1)"
  (cd ../.. && .tools/venv/bin/python tools/visual-registry/registry.py release $P pixabay:$id >/dev/null)
  for f in ../episodes/$P/assets/footage/${slot}_pixabay-$id.mp4; do [ -f "$f" ] && mv "$f" "$f.replaced"; done
done
cp ../episodes/$P/script_${K}_generated.py script_$K.py
python3 apply_picks.py $K ../episodes/$P "${SPEC[@]}"
python3 - <<PY
import re
s=open("script_$K.py").read(); s=re.sub(r"(\('g:end_card(?:_s)?', \{\}\)\], )[0-9.]+\)", r"\g<1>4.0)", s); open("script_$K.py","w").write(s)
PY
