# TML Visual Production Standard: branded video ending

**Founder decision, 3 December 2026. Permanent; effective immediately.** This addendum to the TML Global Media Production Standard V5 (`production/windows-kit/from-mac/PRODUCTION_STANDARD_V5.md`; Mac master rulebook `VIDEO_ORIGINALITY_AND_QUALITY_STANDARD_V3.md`) governs how every video ends. All other V5 gates still apply.

**Applies to:** every English and Hindi video, Short, documentary and educational series, and every agent and device: Mac Claude Code, Windows Claude Code, Claude Cloud routines, Codex (TML Media Studio) and OpenCode.

## 1. Retired tagline
The former brand tagline **"Two Nations. One Financial Future."** is permanently retired from all future video production. It must not appear in:
- spoken narration;
- closing sequences, outro animations or end cards;
- subtitles or captions;
- video templates, thumbnail templates or reusable production assets (logo files included);
- publishing descriptions, titles, tags or captions.

## 2. Mandatory spoken ending
- The **last spoken sentence of every video** is exactly: **"This is Two Market Ledger."**
- It is spoken in English in every video, Hindi videos included. A Hindi wording is used only if the founder approves one.
- **Nothing is spoken after it:** no tagline, no "Learn. Understand. Stay Informed.", no subscribe call, no signature line.
- Closing content (takeaway, optional signature line, question card) comes **before** it.
- The final subtitle cue is the same sentence, and nothing follows it.

## 3. Logo animation
- On or right after the sentence comes a **clean, premium, cinematic logo animation of about 2–3 seconds**, and then the video ends.
- **Motion:** restrained and elegant. Examples: a soft fade and slight scale-in, the gold arc drawing across, or a gentle light sweep.
- **Do not use:** flashy effects, glitches, spins or third-party stings. Music or sound is original or licensed only, and sits low under or after the voice.
- **What is on screen:** the logo alone. No tagline, slogan or other text. A series name or "Full episode on YouTube" belongs before the ending, not on it.
- **Logo files**, without the tagline. Never use a variant that includes the tagline.

  | Background | File |
  |---|---|
  | Warm white or white | `brand/tml-logo-primary-no-tagline.png` (2400 × 886) |
  | Forest green or charcoal | `brand/tml-logo-white-no-tagline-1200.png` (1200 × 443) |

- **Where these files come from:** they are the approved masters (`brand/tml-logo-primary.png` and the kit's `tml-logo-primary-white-1200.png`), cropped only to remove the tagline line and its two gold rules. Nothing was redrawn, recoloured or rescaled. The bottom clear space equals the top.
- **Official kit versions:** the official brand kit (`brand-kit/`, the horizontal logo without tagline) may be used instead. Where the two differ, the official kit file wins.
- **Usage rules unchanged:** `brand/LOGO_USAGE.md` still applies (no stretching, recolouring or effects; clear space).
- **YouTube end-screen elements** (Subscribe, next video) are added in YouTube Studio over the last seconds. They are platform overlays, not narration and not part of the render.
- **Timing:** about 2–3 s of picture after the last spoken word. This also meets the PUBLISHING_GATES minimum of 1.5 s. Shorts and long videos follow the same rule.

## 4. Benchmark
- **PC-21-S V5** stays the TML visual quality benchmark: pacing, imagery, graphics and the V5 gates.
- **Its old ending is no longer the approved branding standard.** When a production is compared with PC-21-S, its ending is judged against this file.

## 5. What is not changed
- **No automatic re-renders.** Videos already published, scheduled, rendered or packaged keep their existing ending; they are not re-rendered or re-cut automatically.
- **Re-cuts:** a re-cut happens only at the founder's request, or when a V5 re-cut is made for another reason. A package that still has the old ending is noted as "pre-3 Dec 2026 ending" for the founder.
- **Historical records and archived productions** are preserved as they are: logs, history, reports, manual-posting records and archives.
- **No replacement tagline.** A new, broader brand tagline is under consideration. Do not introduce any replacement tagline (spoken, on screen, in descriptions, thumbnails or assets) until the founder approves it. When it is approved, this file is updated first.

## 6. Enforcement
- **Branding gate:** `python3 tools/brand_check.py check <script|srt|upload|package dir>`. It fails on the retired tagline, on a script or subtitle file whose narration does not end with the sentence, and on anything spoken after it.
- **Repository scan:** `python3 tools/brand_check.py scan` checks active files; historical records are exempt.
- **Production queue:** `tools/prodqueue.py` runs the gate on `claim` and before `qc_passed`, `approved`, `published` and `manual_pending`.
- **Watch-through** (`production/README.md` quality gate): the reviewer confirms the following by eye and ear:
  - the last spoken words;
  - the 2–3 s logo animation;
  - the no-tagline logo;
  - no tagline anywhere, thumbnails included.
- **Mac pipeline:** the Mac pipeline and the Windows kit get the same change from their source in work order WO-13 (`production/WORK_ORDERS.md`).
