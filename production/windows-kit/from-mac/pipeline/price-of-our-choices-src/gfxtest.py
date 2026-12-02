"""Render each graphic at t=6 over a neutral dark gradient for layout checks. usage: gfxtest.py OUT.jpg key[:tall] ..."""
import sys
from PIL import Image
import numpy as np
from kit import C
import graphics
ims = []
for arg in sys.argv[2:]:
    key, *f = arg.split(":")
    W, H = (1080, 1920) if f else (1920, 1080)
    y = np.linspace(70, 30, H)[:, None, None] * np.ones((H, W, 3))
    bg = Image.fromarray(y.astype("uint8")).convert("RGBA")
    c = C(W, H, -1); graphics.PARAM = {}; graphics.G[key](c, 6.0, 7.0)
    bg.alpha_composite(c.done()); ims.append(bg.convert("RGB").resize((W // 3, H // 3)))
w = sum(i.width for i in ims[:4]); rows = [ims[i:i + 4] for i in range(0, len(ims), 4)]
sheet = Image.new("RGB", (max(sum(i.width for i in r) for r in rows), sum(max(i.height for i in r) for r in rows)), "white")
y = 0
for r in rows:
    x = 0
    for i in r:
        sheet.paste(i, (x, y)); x += i.width
    y += max(i.height for i in r)
sheet.save(sys.argv[1], quality=85)
