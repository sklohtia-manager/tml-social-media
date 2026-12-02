# Pixabay integration (shared by Claude Code, Codex, OpenCode)

Official Pixabay **video** API client, standard-library Python only: `tools/pixabay/pixabay.py`.

## One-time key setup (founder, on the Mac)
```
security add-generic-password -a "$USER" -s tml-pixabay -w
```
macOS prompts for the key and stores it in the login Keychain: not in Git, shell history, logs or source code. To replace it, add `-U`. Alternatives for non-interactive agents: `export PIXABAY_API_KEY=…` in the session only, or `~/.config/tml/pixabay.key` (chmod 600). Never put the key in a tracked file.

## Use
```
python3 tools/pixabay/pixabay.py check
python3 tools/pixabay/pixabay.py search "family kitchen table" --n 10
.tools/venv/bin/python tools/pixabay/pixabay.py review premium-shorts/<project>/pixabay_slots.json   # needs Pillow
python3 tools/pixabay/pixabay.py fetch-slots premium-shorts/<project>/pixabay_slots.json [--dry-run] [--replace S05 S10]
```
Selection is two-stage (`review`, then `fetch-slots`); see the standard below. Downloads are local (no hotlinking) and recorded in `asset_licence_register.csv`.

## Rules
- Pixabay Content License: free commercial use, no attribution required (we credit anyway in the register). Do not imply endorsement by people shown, do not portray them negatively, do not resell clips unaltered.
- Responses are cached 24 h in `.tools/pixabay-cache/` (git-ignored) and requests are throttled, as the API terms require.
- Errors are redacted so the key never appears in output.
- Every picked clip still needs a visual check before publishing.

## Footage selection standard (all TML productions, all agents) — 2026-12-01
Relevance decides; resolution and popularity never rescue an off-topic clip.

1. **Write each slot from the narration** in the project's `pixabay_slots.json`: `narration`, `wanted` (the human action), `queries` (best first, later ones are fallbacks), `must` (every group needs one matching whole-word tag), `reject`, `prefer`, `people`. For Australian stories set top-level `"region": "au-neutral"` (rejects tags naming other countries or cities; `allow` overrides).
2. `review SPEC [--slots S05 S10]` gates and ranks candidates and writes thumbnail sheets to `<project>/footage_review/`. No video is downloaded.
3. **Open the sheets and look.** Tags lie. Reject anything that does not show the meaning of the line, looks identifiably non-Australian (architecture, currency, signs, road side), or portrays a person unsuitably.
4. If nothing fits, add fallback queries and review again. If still nothing, record the compromise in the pick reason and tell the founder; never take the "best scoring" clip.
5. Record picks in `<project>/footage_picks.json`:
   `{"picks": {"S05": {"id": 123, "reason": "what is seen and why it fits", "x": 0.4, "start": 2}}, "vetoed": [456]}`
6. `fetch-slots SPEC --replace S05` downloads only reviewed picks. Old files are renamed `.replaced` and old register rows are kept.
7. **Check framing after rendering.** A thumbnail is one frame: sample the clip over time and set `x`/`start` so the subject survives the vertical crop.

Example specification: `premium-shorts/PS-01-study-hard-what-changed/pixabay_slots.json`. This replaces the earlier automatic "best score" pick. Search results are cached 24 h and thumbnails are cached in `.tools/pixabay-cache/`.

### Added after the founder's PS-01 review (2026-12-01)
- Ranking compares **meaning first**; resolution and orientation only break exact ties; popularity is ignored.
- Animals, holiday/scenery, food, fashion, bedroom and cartoon clips are rejected by default. List a word in a slot's `allow` only when the script is about it.
- Never use a location that misleads (for example overseas apartments or coastlines for Australian housing).
- Check several frames across the part of the clip actually used, before and after rendering.
- The founder rejected PS-01 v1 for off-topic footage: a render is not ready for review until every scene has been matched to its spoken line by eye.

## Zero visual reuse (2 December 2026)
Never copy a clip from another project's `assets/footage`. `search` and `review` hide clips already claimed in `tools/visual-registry`; `fetch-slots` claims each pick atomically before downloading and stops if another production holds it. Needs `.tools/venv/bin/python`. Rule: V3 section 18.
- Fresh footage is expected, not avoided: AI Career and FWL documentaries are cinematic (V3 section 19). A new Pixabay ID can still be the same footage as an earlier clip: `registry.py prerender` compares the frames, so always run it after `fetch-slots`.
