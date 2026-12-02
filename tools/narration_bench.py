#!/usr/bin/env python3
"""Narration engine benchmark (production/benchmark/README.md). Run on the production machine, one engine at a time.

  python3 tools/narration_bench.py --script FILE --out DIR --engine NAME "CMD" [--engine NAME2 "CMD2"] [--runs 1]
CMD is a shell command template containing {text_file} and {out_wav}. The harness measures wall-clock generation time,
peak RAM of the engine process tree (needs psutil; otherwise "unavailable"), peak GPU memory above baseline (needs
nvidia-smi; otherwise "unavailable"), and analyses each WAV with ffprobe/ffmpeg (sample rate, channels, duration,
integrated loudness, true peak, silences of 1 s or more). Writes results.json, results.md, listening-sheet.md (blind
labels) and listening-key.json. It never downloads anything and never edits the engines.
"""
import json
import random
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

try:
    import psutil  # optional
except ImportError:  # pragma: no cover
    psutil = None


def gpu_used_mib():
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=5).stdout
        return sum(int(x) for x in out.split() if x.strip().isdigit())
    except Exception:  # noqa: BLE001
        return None


def run_engine(cmd):
    """Run the command; sample RAM and VRAM every 0.25 s. Returns (seconds, peak_ram_mib, peak_vram_mib, returncode)."""
    base_gpu = gpu_used_mib()
    peak = {"ram": None, "gpu": None}
    start = time.perf_counter()
    proc = subprocess.Popen(cmd, shell=True)
    done = threading.Event()

    def sample():
        while not done.is_set():
            if psutil:
                try:
                    p = psutil.Process(proc.pid)
                    rss = sum(c.memory_info().rss for c in [p] + p.children(recursive=True)) / 2**20
                    peak["ram"] = max(peak["ram"] or 0, rss)
                except Exception:  # noqa: BLE001
                    pass
            g = gpu_used_mib()
            if g is not None and base_gpu is not None:
                peak["gpu"] = max(peak["gpu"] or 0, g - base_gpu)
            time.sleep(0.25)

    t = threading.Thread(target=sample, daemon=True)
    t.start()
    code = proc.wait()
    seconds = time.perf_counter() - start
    done.set()
    t.join()
    return seconds, peak["ram"], peak["gpu"], code


def analyse(wav):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(wav)],
                                     capture_output=True, text=True, check=True).stdout)
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
                          "ebur128=peak=true,silencedetect=noise=-45dB:d=1", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    return {"sampleRate": int(a.get("sample_rate", 0)), "channels": a.get("channels"), "codec": a.get("codec_name"),
            "durationS": round(float(info["format"].get("duration", 0)), 2),
            "lufs": float(lufs[-1]) if lufs else None, "truePeakDbfs": float(peak[-1]) if peak else None,
            "silences1s": len(re.findall(r"silence_start", err)), "sizeKB": round(Path(wav).stat().st_size / 1024, 1)}


def main(argv):
    if "--script" not in argv or "--engine" not in argv:
        print(__doc__)
        return 2
    script = Path(argv[argv.index("--script") + 1]).resolve()
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else "bench-out").resolve()
    runs = int(argv[argv.index("--runs") + 1]) if "--runs" in argv else 1
    engines = [(argv[i + 1], argv[i + 2]) for i, a in enumerate(argv) if a == "--engine"]
    out.mkdir(parents=True, exist_ok=True)
    words = len(script.read_text().split())
    results = []
    for name, template in engines:
        for r in range(1, runs + 1):
            wav = out / f"{name}-run{r}.wav"
            seconds, ram, gpu, code = run_engine(template.format(text_file=f'"{script}"', out_wav=f'"{wav}"'))
            row = {"engine": name, "run": r, "exitCode": code, "generationS": round(seconds, 2),
                   "peakRamMiB": round(ram) if ram else "unavailable", "peakVramMiB": round(gpu) if gpu is not None else "unavailable",
                   "wav": str(wav)}
            if code == 0 and wav.is_file():
                row.update(analyse(wav))
                row["wordsPerMinute"] = round(words / (row["durationS"] / 60), 1) if row["durationS"] else None
                row["realTimeFactor"] = round(seconds / row["durationS"], 2) if row["durationS"] else None
            results.append(row)
    (out / "results.json").write_text(json.dumps(results, indent=1))
    cols = ["engine", "run", "generationS", "realTimeFactor", "peakRamMiB", "peakVramMiB", "sampleRate", "durationS",
            "wordsPerMinute", "lufs", "truePeakDbfs", "silences1s"]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in results]
    (out / "results.md").write_text("\n".join(lines) + "\n")
    firsts = [r for r in results if r["run"] == 1 and r["exitCode"] == 0]
    labels = random.sample("ABCDEFGH"[:len(firsts)], len(firsts))
    key = {lab: r["engine"] for lab, r in zip(labels, firsts)}
    (out / "listening-key.json").write_text(json.dumps(key, indent=1))
    sheet = ["# Blind listening sheet (score 1-5; open listening-key.json only after scoring)", "",
             "| Sample | Naturalness | Pronunciation (names, places, terms) | Emotion | Pauses | Rhythm | Consistency | Notes |",
             "|---|---|---|---|---|---|---|---|"]
    for lab, r in sorted(zip(labels, firsts)):
        link = out / f"sample-{lab}.wav"
        shutil.copyfile(r["wav"], link)
        sheet.append(f"| {lab} (`{link.name}`) | | | | | | | |")
    (out / "listening-sheet.md").write_text("\n".join(sheet) + "\n")
    print((out / "results.md").read_text())
    return 0 if all(r["exitCode"] == 0 for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
