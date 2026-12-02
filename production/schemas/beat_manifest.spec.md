# Beat manifest specification (V5.0; specification only)

One `beats.json` per video, stored with the production package (private on the Mac; cloud packages may carry a stub in `production/queue/<packageId>/`). **Check first whether the Mac's Narration-Driven Editing V4 tooling already defines this format; if so, adopt it and reconcile this file rather than creating a second format (WO-09).**

```json
{
  "contentId": "TML-XXX-000",
  "format": "long",
  "narrationFile": "narration_final.wav",
  "narrationSha256": "<64 hex>",
  "beats": [
    {
      "beatId": "B001",
      "text": "exact spoken text",
      "startS": 0.00, "endS": 3.80,
      "visualDescription": "what is on screen",
      "meaning": "what this teaches or narrates",
      "assetId": "ASSET-0001",
      "visualAction": "highlight | animate | reveal | pan | demo-step | cut-to | chart-build",
      "transitionInS": 0.2, "transitionOutS": 0.2,
      "onScreenText": null,
      "justificationIfLong": null,
      "status": "ok | blocked"
    }
  ]
}
```
Asset register entries (separate file) give per asset: `assetId`, path (private), type (archival | licensed | original | reconstruction | illustrative), licence, attribution, source URL, retrieval date, cleared (true/false).

## Planned automated pre-render checks (none implemented yet)
1. Beats are contiguous, ordered, cover the full narration duration; no gap or overlap over 0.1 s.
2. `text` of all beats concatenated matches the script (normalised).
3. Every `assetId` resolves to an existing file and to a cleared register entry.
4. No beat with `status: blocked`.
5. Beat duration over threshold (long 8 s, short 4 s) requires `justificationIfLong`.
6. Same `assetId` + same `visualAction` repeated in consecutive beats flagged (F10); asset reuse ratio reported.
7. Text-only beats share reported (F08); intro and logo beats' duration reported against Mac-config limits.
8. Financial beats list the figures shown; the verifier recomputes arithmetic.
Semantic match (does the visual show what the text says) cannot be automated: it needs the independent reviewer (EDITORIAL_STANDARD_V5.md section 10).
