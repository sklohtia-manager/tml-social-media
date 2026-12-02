# Implementation: tml-video-editing-agent

Reuse, in this order: `tools/premium-short/`, `tml-video-editor`, `tml-stream-clips`, `tml-faceless-shorts`, `tools/pixabay/`. FFmpeg and faster-whisper (base.en) are installed.

| Candidate | Finding (1 December 2026) | Decision |
|---|---|---|
| video-use | MIT, but requires an ElevenLabs API key; sends audio to hosted transcription | **Do not adopt**: paid service and cloud upload |
| HyperFrames | Apache-2.0, local rendering free; needs Node 22.19+ (installed: 22.11) and Headless Chrome; local checkout incomplete | Hold; review a clean release first |
| Remotion | Free for individuals and companies up to 3 people; not installed | Hold; no need shown yet |
| Three.js | Already vendored in the faceless styles | Use only inside that engine |
| DaVinci Resolve | Not installed. Free edition exists; external scripting is gated to Studio (US$295) from 21.1 | Manual finishing tool only if the founder wants it |
| davinci-resolve-mcp | MIT; broad control; needs Studio on current versions | Do not install |
| Premiere Pro / Final Cut | Not installed, paid | Not proposed |

Not available: Hindi transcription (needs a model of about 1.6 GB, approval required). Real-recording test of the editor is still outstanding.

## Status
Activated 1 December 2026. The example in `examples/` has **not yet been run**: on first use, run it and compare with `examples/expected_output.md`.
