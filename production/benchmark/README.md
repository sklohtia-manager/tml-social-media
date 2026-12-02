# Narration benchmark (Video Production Engine Improvement V1)

`narration_test_script.txt` is an original, **test-only** script (about 45 seconds; hypothetical people and figures; never published). It deliberately includes financial terms (mortgage, consumer price index, superannuation, GST, ASX 200, cash rate, "per cent", "2026–27"), Australian place names (Parramatta, Wagga Wagga, Toowoomba, Geelong), Indian names and places (Priya Sharma, Arjun Venkataraman, Bengaluru) and technology terms (AI agents, large language models, automation), plus a written pause ("...") and the TML closing line.

Run on the production machine (never in a cloud session), one engine at a time, with no other heavy render running:
```
python3 tools/narration_bench.py --script production/benchmark/narration_test_script.txt --out bench-out \
  --engine current-kokoro "<command that reads {text_file} and writes {out_wav}>" \
  --engine candidate "<command for the candidate engine>"
```
It records generation time, peak RAM (psutil if installed), peak VRAM (nvidia-smi if present), sample rate, duration, loudness, true peak and long silences, and writes `results.json`, `results.md` and a blind listening sheet (`listening-sheet.md`, with the A/B key in `listening-key.json`, opened only after scoring).

Listening score (1–5, two listeners where possible, headphones and phone speaker): naturalness · pronunciation of each name, place and term · emotional expression · pauses · sentence rhythm · consistency across sentences. A new engine is adopted only with a clearly audible or measurable improvement and a cleared commercial licence.
