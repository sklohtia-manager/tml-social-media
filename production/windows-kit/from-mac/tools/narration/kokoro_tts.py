#!/usr/bin/env python3
"""Local Kokoro-82M (Apache-2.0) narration on onnxruntime, phonemised with Piper's bundled espeak-ng.
Run with .tools/venv/bin/python. Model files live in .tools/kokoro (git-ignored)."""
import json, re
from pathlib import Path
import numpy as np
import onnxruntime as ort
from piper.phonemize_espeak import EspeakPhonemizer

K = Path(__file__).resolve().parents[2] / ".tools/kokoro"
SR = 24000
# espeak IPA -> Kokoro symbol set (order matters), following the mapping used by misaki's espeak fallback
SUBS = [("a^ɪ", "I"), ("a^ʊ", "W"), ("d^ʒ", "ʤ"), ("e^ɪ", "A"), ("t^ʃ", "ʧ"), ("ɔ^ɪ", "Y"), ("aɪ", "I"), ("aʊ", "W"),
        ("dʒ", "ʤ"), ("eɪ", "A"), ("tʃ", "ʧ"), ("ɔɪ", "Y"), ("əʊ", "Q"), ("oʊ", "O"), ("^", ""), ("ʲ", ""), ("r", "ɹ"),
        ("x", "k"), ("ɬ", "l"), ("ɚ", "əɹ"), ("̩", "")]


class Kokoro:
    def __init__(self, voice="bm_george", lang="en-gb-x-rp"):
        self.vocab = json.loads((K / "tokenizer.json").read_text())["model"]["vocab"]
        self.style = np.fromfile(K / "voices" / f"{voice}.bin", np.float32).reshape(-1, 1, 256)
        so = ort.SessionOptions(); so.intra_op_num_threads = 8
        self.sess = ort.InferenceSession(str(K / "model.onnx"), so, providers=["CPUExecutionProvider"])
        self.ph, self.lang = EspeakPhonemizer(), lang

    def phonemes(self, text):
        # Dotted initialisms make espeak say "dot", sometimes at the start of the NEXT sentence. Strip the dots.
        text = re.sub(r"\b((?:[A-Za-z]\.){2,})(?=\s+[A-Z“\"]|$)", lambda m: m[1].replace(".", "") + ".", text)
        text = re.sub(r"\b(?:[A-Za-z]\.){2,}", lambda m: m[0].replace(".", ""), text)
        s = " ".join("".join(x) for x in self.ph.phonemize(self.lang, text))
        for a, b in SUBS:
            s = s.replace(a, b)
        return "".join(c for c in s if c in self.vocab)

    def say(self, text, speed=1.0):
        ids = [self.vocab[c] for c in self.phonemes(text)]
        if len(ids) > 505:
            raise ValueError("chunk too long, split it: " + text[:60])
        out = self.sess.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64),
                                   "style": self.style[len(ids)], "speed": np.array([speed], np.float32)})[0]
        return np.asarray(out, np.float32).reshape(-1)
