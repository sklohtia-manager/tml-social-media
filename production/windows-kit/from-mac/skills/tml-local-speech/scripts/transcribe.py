"""transcribe.py media_file [--json out.json]  : local English transcription (faster-whisper base.en), no network."""
import argparse, json, os, sys
from pathlib import Path
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("media"); ap.add_argument("--json")
a = ap.parse_args()
if "://" in a.media or not Path(a.media).is_file():
    sys.exit("give an existing local file; URLs are not accepted")
model = WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True,
                     download_root=str(Path(os.environ["TML_ROOT"]) / ".tools/whisper-models"))
segments, _ = model.transcribe(a.media, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
words = []
for s in segments:
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}")
    words += [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in s.words or []]
if a.json:
    Path(a.json).write_text(json.dumps(words))
