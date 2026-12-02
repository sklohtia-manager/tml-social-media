"""Graphic registry for The Price of Our Choices. Each episode's drawings live in gfx_pcNN.py and are drawn over that
episode's own footage (C(W, H, -1) = transparent canvas). No drawing is shared between episodes."""
import importlib, pkgutil
from pathlib import Path
G, PARAM = {}, {}


def graphic(f):
    G[f.__name__] = f
    return f


for m in sorted(p.name for p in pkgutil.iter_modules([str(Path(__file__).parent)]) if p.name.startswith("gfx_")):
    importlib.import_module(m)
