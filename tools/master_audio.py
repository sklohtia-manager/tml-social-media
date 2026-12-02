#!/usr/bin/env python3
"""Reference narration mastering (proposed standard, Video Production Engine V1; not yet mandatory).

  python3 tools/master_audio.py NARRATION.wav OUT.wav [--music BED.wav --music-db -22] [--lufs -14] [--tp -1]
Two-pass EBU R128 loudness normalisation (ffmpeg loudnorm, linear mode) to about -14 LUFS integrated with a -1 dBTP
true-peak ceiling, 48 kHz 24-bit WAV output (a lossless intermediate; encode to AAC 192-320 kbps only at final render).
Gentle by design: a 70 Hz high-pass for rumble and no noise reduction or heavy compression. An optional music bed is
mixed at a fixed level well below the narration (default -22 dB) before normalisation; use licensed or original music
only. Prints the measured before and after values.
"""
import json
import re
import subprocess
import sys


def measure(path, lufs, tp, pre):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                          f"{pre}loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)[-1])


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    src, dst = argv[0], argv[1]
    opt = lambda n, d: argv[argv.index(n) + 1] if n in argv else d  # noqa: E731
    lufs, tp = float(opt("--lufs", -14)), float(opt("--tp", -1))
    music = opt("--music", None)
    inputs = ["-i", src] + (["-i", music] if music else [])
    if music:
        mix = (f"[0:a]aresample=48000,highpass=f=70[n];[1:a]aresample=48000,volume={opt('--music-db', -22)}dB[m];"
               "[n][m]amix=inputs=2:duration=first:normalize=0[x]")
        tmp = dst + ".premix.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", mix, "-map", "[x]", "-c:a", "pcm_s24le", tmp], check=True)
        src, pre = tmp, ""
    else:
        pre = "aresample=48000,highpass=f=70,"
    m = measure(src, lufs, tp, pre)
    second = (f"{pre}loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
              "aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", second, "-ar", "48000", "-c:a", "pcm_s24le", dst], check=True)
    after = measure(dst, lufs, tp, "")
    print(json.dumps({"before": {"lufs": m["input_i"], "truePeak": m["input_tp"]},
                      "after": {"lufs": after["input_i"], "truePeak": after["input_tp"]}, "output": dst}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
