"""Windows-kit acceptance test graphics (not for publication)."""
from kit import *
from graphics import graphic


@graphic
def kt01_g01(c, t, d):
    """acceptance test card (landscape)"""
    c.text(960, 440, "Acceptance test", 80, (250, 248, 240), "SourceSerif4", "SemiBold", a=A(t, .2))
    c.text(960, 560, "TML Media Studio, Windows kit 1.1.1", 40, GOLD, weight="SemiBold", a=A(t, .6))
    w = 80 + 400 * min(t / max(d, 1), 1)
    c.box(960 - w, 640, 960 + w, 646, GOLD + (255,), 3)


@graphic
def kt01s_g01(c, t, d):
    """acceptance test card (vertical)"""
    c.text(540, 820, "Acceptance test", 80, (250, 248, 240), "SourceSerif4", "SemiBold", a=A(t, .2))
    c.text(540, 940, "Windows kit 1.1.1", 48, GOLD, weight="SemiBold", a=A(t, .6))
    w = 60 + 300 * min(t / max(d, 1), 1)
    c.box(540 - w, 1020, 540 + w, 1026, GOLD + (255,), 3)


def _checks(c, t, W, H, s):
    """V4 acceptance: three items light up on their spoken words (marks)"""
    for i, lab in enumerate(("Narration", "Captions", "Rendering")):
        k = .22 + .78 * SAY(t, i, 1 + i)
        y = H * (.32 if W > H else .16) + i * 150 * s * (1 if W > H else 1.6)
        x0, x1 = (W * .2, W * .8) if W > H else (W * .08, W * .92)
        c.box(x0, y, x1, y + 110 * s * (1 if W > H else 2), (24, 60, 46, 255), 16, a=k)
        yy = y + 55 * s * (1 if W > H else 2)
        c.text(x0 + 50 * s, yy, "✓", 60 * s, (140, 210, 170), weight="Bold", anchor="lm", a=k)
        c.text(x0 + 130 * s, yy, lab, 52 * s, (246, 244, 238), anchor="lm", a=k)


@graphic
def kt01_g02(c, t, d):
    """graphic-only: V4 acceptance checklist (landscape)"""
    _checks(c, t, 1920, 1080, 1.0)


@graphic
def kt01s_g02(c, t, d):
    """graphic-only: V4 acceptance checklist (vertical)"""
    _checks(c, t, 1080, 1920, 1.5)
