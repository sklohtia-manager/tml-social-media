"""TML branded end cards (exempt branding, under 10 seconds)."""
from kit import *
from graphics import graphic

FOREST_BG = (16, 48, 36)


@graphic
def end_card(c, t, d):
    c.box(0, 0, c.W, c.H, FOREST_BG, 0)
    c.logo(c.W / 2, c.H * .44, 520, a=A(t, .2, .8))
    c.text(c.W / 2, c.H * .66, "The Price of Our Choices", 34, GOLD, "SourceSerif4", "SemiBold", a=A(t, .7))


@graphic
def end_card_s(c, t, d):
    c.box(0, 0, c.W, c.H, FOREST_BG, 0)
    c.logo(c.W / 2, 720, 640, a=A(t, .1, .6))
    c.text(c.W / 2, 1000, "Full documentary on our channel", 38, (248, 247, 242), weight="SemiBold", a=A(t, .4))
    c.text(c.W / 2, 1065, "The Price of Our Choices", 34, GOLD, "SourceSerif4", "SemiBold", a=A(t, .6))
