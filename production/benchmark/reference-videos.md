# WO-02 Reference video review (Claude Code, Mac, 3 Dec 2026)

Method: text only. YouTube oEmbed plus the public page's embedded metadata (title, channel, date, description, chapters, caption-track list), read with a plain HTTP request. **Nothing was played.** Tool claims were cross-checked against the projects' own pages. Spoken content was **not reviewed**: neither video has a creator-uploaded transcript, only YouTube auto-captions, which were not used as an authorised transcript.

## 1. "Faceless Youtube Shorts with Claude Code" (okXuDPHjzGg)
- Channel: Hrishikesh Roy. Published 7 Nov 2026. 13:29. About 76,000 views (3 Dec). Captions: English and Hindi auto only.
- Workflow, per the description: pick a faceless style → set up the Claude desktop app with HyperFrames → own idea → script and fact check (every number re-verified on the web) → AI voice → build a 9:16 "2D explainer" in HyperFrames → before/after fixes by prompt (v1 had real mistakes; v3 needed after a removed number came back) → check and upload. It also covers YouTube's inauthentic-content and AI-label rules, and a "1 Feb 2027" Shorts monetisation change (linked support page; not verified here).
- Software and models:
  - Claude desktop app (paid plan; the free plan was not tested).
  - HyperFrames: **verified**. GitHub `heygen-com/hyperframes` is Apache-2.0; it describes itself as an "Open-source AI video editor … with Claude Code, Codex … Write HTML, render MP4"; last push 2 Dec 2026. Per the description it needs Node.js, FFmpeg, Chrome and Whisper for captions.
  - ElevenLabs: paid; a voice clone of the creator's own voice was used.
- Fix prompts given: no text outside the frame, no collisions, something new moves on every line, no empty frame, captions word by word. **TML already enforces the same rules** (V3 §18 post-render sparse-frame check, defect gate, word-timed captions).
- Cost points: a paid Claude plan; ElevenLabs paid (tier not stated). No hardware stated.
- Relevance to TML: HyperFrames is a candidate motion-graphics renderer (Apache-2.0, free). Adopting it would be a **new install**, so it needs owner approval. Our current PIL/ffmpeg pipeline already meets the same quality rules.

## 2. "ElevenLabs is a Scam. Use This FREE Tool Instead." (I-u-A-oisIU)
- Channel: Nafay 3D. Published 25 Oct 2026. 13:54. About 120,500 views. Captions: Hindi auto only. The description itself disclaims the title ("not claiming that ElevenLabs is a scam").
- Topic: VoiceStudio (voicestudio.sh) versus ElevenLabs, side by side.
- VoiceStudio, **checked on its own site (3 Dec)**:
  - The free desktop app is open source under **AGPL-3.0**. "Pro and Lifetime are a separate build with a paid Commercial License."
  - Runs locally on macOS and Windows; about 8 GB RAM to start, with a GPU optional.
  - Voice cloning from about three seconds of audio.
  - The free app goes online for update checks and model downloads; Pro sends licence and usage data.
- Licensing note for TML: AGPL-3.0 and the separately sold commercial licence need legal reading before any commercial channel use. Voice cloning is outside TML's current rules. The founder has **postponed VoiceStudio and VoxCPM2 until after 19 Dec 2026**; nothing was installed.
- Cost points: the free (AGPL) build; Pro/Lifetime prices are not stated on the page text read. The Zapier template link is unrelated to voice.

## Inaccessible or not verified
- Spoken content of both videos (auto-captions only; not used).
- The "1 Feb 2027" Shorts monetisation change and the vidIQ and Kapwing studies (linked, not read).
- VoiceStudio Pro pricing and the model list behind "Models".


## REF (owner link, 3 Dec 2026): https://youtu.be/3zZ4nfL6QHU (page metadata only, no playback)
- "AI Will Take Your Job | AI LayOff Trap", Sahil Khanna, published 2 Dec 2026, 24:09, Hindi, auto-captions only (spoken content not reviewed).
- Structure from the chapters: a cold-open question ("If AI takes our jobs, who will buy the products?"), one fictional town (four businesses each automating) used as a running model, research paper, counter-arguments (ATMs and bank jobs), the creator's own automation experiment, three possible futures, then a 20-point self-score framework (Savings, Alternatives, Friction, Earning) and a worked case study of one worker.
- **Useful technique for TML (no reuse of content):** a single fictional place carried through an economic argument, and ending with a practical self-assessment the viewer can score. Both fit the Price of Our Choices and Future of Your Working Life style.
- **Overlap:** the theme (AI layoffs, entry-level hiring) overlaps FWL-01/FWL-02 and AI-C03/C04; no new ID proposed. Claims (Block layoffs, the "AI layoff trap" paper, Klarna) not verified here and not usable without primary sources.
