#!/bin/bash
# usage: finalise.sh KIND PROJECT THUMB_FILE_NAME   (manifest with thumbnail → prerender (reserve) → finalise)
set -e
cd "$(dirname "$0")"
TML_PROJECT=../episodes/$2 ../../.tools/venv/bin/python manifest.py $1 $2 ../episodes/$2 ../episodes/$2/output/$3 | tail -1
cd ../..
.tools/venv/bin/python tools/visual-registry/registry.py prerender $2 price-of-our-choices/episodes/$2/visual_manifest.json 2>&1 | tail -1
.tools/venv/bin/python tools/visual-registry/registry.py finalise $2 price-of-our-choices/episodes/$2/visual_manifest.json 2>&1 | tail -1
