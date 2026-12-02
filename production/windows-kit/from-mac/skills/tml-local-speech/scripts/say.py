"""say.py "text or @file.txt" out.wav [--voice bf_emma] [--speed 1.0]  : local Kokoro narration, no network."""
import argparse, re, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "narration"))
from kokoro_tts import K, Kokoro, SR

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("text"); ap.add_argument("out"); ap.add_argument("--voice", default="bf_emma"); ap.add_argument("--speed", type=float, default=1.0)
a = ap.parse_args()
have = sorted(p.stem for p in (K / "voices").glob("*.bin"))
if a.voice not in have:
    sys.exit(f"voice {a.voice} not installed; available: {', '.join(have)}")
if not 0.7 <= a.speed <= 1.3:
    sys.exit("speed must be 0.7 to 1.3")
if Path(a.out).exists():
    sys.exit(f"{a.out} exists; choose a new name")
text = Path(a.text[1:]).read_text() if a.text.startswith("@") else a.text
k = Kokoro(a.voice, "en-gb-x-rp" if a.voice[0] == "b" else "en-us")
parts = []
for sentence in [s for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s]:
    parts += [k.say(sentence, a.speed), np.zeros(int(0.25 * SR), np.float32)]
x = np.clip(np.concatenate(parts), -1, 1)
with wave.open(a.out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
print(f"{a.out}  {len(x) / SR:.1f}s  {a.voice}")
