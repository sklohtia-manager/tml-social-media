# Agent instructions: tml-social-media (Codex, OpenCode and any agent that reads AGENTS.md)

This repository's rules are in `CLAUDE.md`; they apply to every agent and device, not only Claude. Read `CLAUDE.md` first, then `production/README.md` before any video work.

## Permanent branding rule (founder, 3 Dec 2026)
Full rule: `brand/VIDEO_ENDING_STANDARD.md`.
- **Tagline retired:** the former tagline "Two Nations. One Financial Future." is permanently retired from all future video production:
  - narration, closing sequences, outros and end cards;
  - subtitles;
  - templates, thumbnails and reusable assets;
  - publishing descriptions.
- **Logo:** use the logo without the tagline: `brand/tml-logo-primary-no-tagline.png`, or `brand/tml-logo-white-no-tagline-1200.png` on dark backgrounds.
- **Ending:** every English and Hindi video ends with the spoken sentence **"This is Two Market Ledger."**, then a clean, premium, cinematic logo animation of about 2–3 seconds. Nothing is spoken after it.
- **No replacement tagline** until the founder approves one.
- **No automatic re-renders:** published or scheduled videos are not re-rendered for this rule.
- **Check:** `python3 tools/brand_check.py check <package dir|script|srt>` must pass. `tools/prodqueue.py` enforces it.
