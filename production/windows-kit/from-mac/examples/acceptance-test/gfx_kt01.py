"""Windows-kit acceptance test graphics (not for publication)."""
from kit import *
from graphics import graphic


@graphic
def kt01_g01(c, t, d):
    """acceptance test card (landscape)"""
    c.text(960, 440, "Acceptance test", 80, (250, 248, 240), "SourceSerif4", "SemiBold", a=A(t, .2))
    c.text(960, 560, "TML Media Studio, Windows kit 1.1.0", 40, GOLD, weight="SemiBold", a=A(t, .6))
    w = 80 + 400 * min(t / max(d, 1), 1)
    c.box(960 - w, 640, 960 + w, 646, GOLD + (255,), 3)


@graphic
def kt01s_g01(c, t, d):
    """acceptance test card (vertical)"""
    c.text(540, 820, "Acceptance test", 80, (250, 248, 240), "SourceSerif4", "SemiBold", a=A(t, .2))
    c.text(540, 940, "Windows kit 1.1.0", 48, GOLD, weight="SemiBold", a=A(t, .6))
    w = 60 + 300 * min(t / max(d, 1), 1)
    c.box(540 - w, 1020, 540 + w, 1026, GOLD + (255,), 3)
