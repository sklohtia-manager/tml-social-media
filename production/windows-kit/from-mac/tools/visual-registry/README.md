# Visual asset registry (Claude Code, Codex, OpenCode)

Rule: `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md` section 18. Database: `registry/visual_assets.sqlite` (local, not in Git; `export` writes a CSV copy). Run from the studio root with `.tools/venv/bin/python`.

```
.tools/venv/bin/python tools/visual-registry/registry.py status
.tools/venv/bin/python tools/visual-registry/registry.py backfill                 # index new/changed media; safe to repeat
.tools/venv/bin/python tools/visual-registry/registry.py claimed pixabay:123      # exit 1 if taken
.tools/venv/bin/python tools/visual-registry/registry.py reserve AI-C06 pixabay:123 path/to/original.png
.tools/venv/bin/python tools/visual-registry/registry.py prerender AI-C06 <project>/visual_manifest.json
.tools/venv/bin/python tools/visual-registry/registry.py postrender AI-C06 <video.mp4> <project>/visual_manifest.json
.tools/venv/bin/python tools/visual-registry/registry.py finalise AI-C06 <project>/visual_manifest.json
.tools/venv/bin/python tools/visual-registry/test_registry.py                    # self-test, throw-away database
```

Project ID: the tracker ID (`AI-C06`, and `AI-C06-S1` for a Short, which may not share assets with its long video). Keep the production in a folder named with that ID.

Manifest, one entry per shot in screen order:
```json
{"shots": [{"id": "S01", "type": "footage", "file": "assets/footage/x_pixabay-1.mp4",
            "provider_key": "pixabay:1", "licence": "Pixabay Content License", "source_url": "https://...",
            "start": 0.0, "end": 4.2},
           {"id": "S02", "type": "animation", "start": 4.2, "end": 9.0}]}
```
`type`: footage, photo, graphic, animation, screen, thumbnail, brand. Footage and photos must name their source file. Every shot needs `start` and `end` or the post-render check reports INCOMPLETE. List the thumbnail too (give it times beyond the end of the video).

## What the check can and cannot do
Two stages: a 64-bit fingerprint finds candidates, then a pixel correlation of picture and edges confirms them (threshold `CONFIRM = 0.50`). The second stage was added on 2 December 2026 after the first real render: all 12 fingerprint hits were visibly different pictures (sparse layouts), scoring at most 0.49, while disguised copies scored 0.53 to 0.99. Two text-only cards sharing one layout can still score about 0.54 and be blocked: change the layout. Do not change the threshold to get a particular video through.
Self-tested on real clips (2 December 2026): re-encode, mirror, recolour, 85% zoom, 9:16 crop, 1.7x speed and a later portion of a clip were all blocked; unrelated clips passed. It can miss crops tighter than about 75% or off-centre, footage hidden under large overlays, and reused composition or storyboard ideas: those need a person. It only knows files on this Mac. Videos already on YouTube whose files are not here are unverified. A match on a plain title card can be a false positive: redesign the card rather than override the gate.
