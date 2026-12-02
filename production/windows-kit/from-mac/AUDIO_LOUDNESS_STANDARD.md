# Audio loudness standard (owner instruction, 3 December 2026; supersedes the kit 1.1.1 ZIP note)

| Stage | Target | Where it is set |
|---|---|---|
| **Narration-only master** (`audio/<kind>/narration_master.wav`) | **-16 LUFS integrated**, high-pass 70 Hz, one gain change, no compressor or limiter | `audio.py` (`narrate_profile_c`, `target_lufs=-16.0`) and `tools/narration/narrate_profile.py`. Fixed; not affected by any setting. |
| **Final video master** (`mix_master.wav`, the MP4's audio) | **-14 LUFS integrated on Windows**, true peak ≤ -1.5 dBTP | `mix_ambience.py` reads `TML_FINAL_LUFS` (default -16) and passes it to `tools/editing-toolkit/mixer.build`, two-pass loudnorm. `setup-studio-1.1.1.ps1` sets `TML_FINAL_LUFS=-14` for the Windows user. |

Verified on the Mac, 3 Dec 2026, on a copy of the acceptance-test episode with `TML_FINAL_LUFS=-14`: final mix **-14.4 LUFS**, narration stem **-16.2 LUFS** (ffmpeg ebur128).

Check any file: `ffmpeg -nostats -i FILE -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:"`
- narration stem: -16.0 ± 0.5
- final MP4 (Windows): -14.0 ± 0.5. `qa_report.py` prints the target it was run with.

**Open point for the owner:** the Mac pipeline still masters final videos at -16 (its default, V3 section 21.9), so every Mac video up to PC-16 is -16. Setting `TML_FINAL_LUFS=-14` on the Mac too would make the library consistent; that has not been changed without your word.

Legacy -14 paths (`PC_VOICE=legacy` score mix, `tml-stream-clips/clips.py`, faceless-shorts `mix.py --lufs -14`) are older code: they master the whole mix, narration included, and are not used for new videos.
