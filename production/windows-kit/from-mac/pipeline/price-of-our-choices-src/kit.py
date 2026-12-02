"""AI-C09 drawing kit: an original "paper and ink" identity made for this film (cream paper, navy ink, coral and teal accents).
Logical pixels, 2x supersampled. Brand colours (forest, gold) are used only for TML branding elements."""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KP = Path(__file__).resolve().parents[1]
BRAND = KP / "assets/brand"
# brand (exempt) + this film's palette
FOREST, DEEP, GOLD = (21, 61, 46), (10, 31, 24), (214, 171, 79)
PAPER = (248, 247, 242)          # used by render.py overlays (white-ish text)
CREAM, SAND, INK, NAVY = (246, 240, 227), (228, 216, 190), (30, 36, 48), (38, 58, 90)
CORAL, TEAL, SKY, MUTE, LEAF = (224, 112, 86), (46, 128, 124), (132, 172, 204), (128, 120, 104), (120, 160, 96)
NIGHT, PLUM, BUTTER = (26, 34, 56), (112, 78, 120), (246, 206, 120)
RED, MINT, GREY, CARD = CORAL, (150, 200, 170), MUTE, (255, 252, 245)
SKIN = [(236, 196, 164), (198, 146, 108), (150, 104, 74), (240, 208, 180), (120, 84, 60)]
HAIR = [(46, 36, 32), (120, 78, 42), (196, 150, 84), (30, 28, 30), (150, 150, 150)]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def A(t, at, dur=.45):
    """Reveal timing. Compressed (2 Dec): every element is on screen within about 1.2 s, so no frame is near-empty."""
    return .45 + .55 * ease((t - min(at * .35, 1.0)) / (dur * .6))


@lru_cache(maxsize=256)
def font(face, size, weight):
    f = ImageFont.truetype(str(BRAND / f"{face}.ttf"), size)
    f.set_variation_by_name(weight)
    return f


@lru_cache(maxsize=8)
def paper(w, h, tone=0):
    """Cream paper with fibre grain and a faint dot grid; tone 1 = night navy, 2 = warm sand."""
    rng = np.random.default_rng(11 + tone)
    base = {0: CREAM, 1: NIGHT, 2: (238, 226, 200), 3: (14, 38, 30)}[tone]
    a = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - 0.07 * (((x - w / 2) / w) ** 2 + ((y - h / 2) / h) ** 2) * 4
    a *= v[..., None]
    a += rng.normal(0, 2.2 if tone not in (1, 3) else 1.6, (h, w, 1))
    step = 68
    gy, gx = (y % step < 3) & (x % step < 3), None
    a[gy] -= 14 if tone not in (1, 3) else -6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


class C:
    S = 2

    def __init__(self, W, H, tone=0):
        self.W, self.H, self.tall = W, H, H > W
        s = self.S
        self.im = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0)) if tone == -1 else paper(W * s, H * s, tone).copy()
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.zoom = 0.0
        self.focus = (.5, .5)

    def done(self):
        im = self.im
        if self.zoom:
            w, h = im.size
            k = 1 + self.zoom
            cw, ch = w / k, h / k
            fx, fy = self.focus
            x0, y0 = (w - cw) * fx, (h - ch) * fy
            im = im.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        return im.reduce(self.S)

    def _p(self, v):
        return [int(round(a * self.S)) for a in v]

    @staticmethod
    def _c(fill, a=1.0):
        if fill is None:
            return None
        if len(fill) == 4:
            return fill[:3] + (int(fill[3] * a),)
        return tuple(fill) + (int(255 * max(0, min(1, a))),)

    # primitives
    def box(self, x0, y0, x1, y1, fill=None, r=14, outline=None, width=3, a=1.0):
        if a <= 0:
            return
        self.d.rounded_rectangle(self._p((x0, y0, x1, y1)), radius=r * self.S, fill=self._c(fill, a),
                                 outline=self._c(outline, a), width=int(width * self.S))

    def line(self, pts, fill=INK, width=4, a=1.0):
        if a > 0:
            self.d.line([tuple(self._p(p)) for p in pts], fill=self._c(fill, a), width=int(width * self.S), joint="curve")

    def dot(self, x, y, r, fill=INK, outline=None, width=3, a=1.0):
        if a > 0:
            self.d.ellipse(self._p((x - r, y - r, x + r, y + r)), fill=self._c(fill, a), outline=self._c(outline, a), width=int(width * self.S))

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, width=3, a=1.0):
        if a > 0:
            self.d.ellipse(self._p((x0, y0, x1, y1)), fill=self._c(fill, a), outline=self._c(outline, a), width=int(width * self.S))

    def arc(self, x, y, r, a0, a1, fill=INK, width=4, a=1.0):
        if a > 0:
            self.d.arc(self._p((x - r, y - r, x + r, y + r)), a0, a1, fill=self._c(fill, a), width=int(width * self.S))

    def pie(self, x, y, r, a0, a1, fill, a=1.0):
        if a > 0:
            self.d.pieslice(self._p((x - r, y - r, x + r, y + r)), a0, a1, fill=self._c(fill, a))

    def poly(self, pts, fill, a=1.0, outline=None):
        if a > 0:
            self.d.polygon([tuple(self._p(p)) for p in pts], fill=self._c(fill, a), outline=self._c(outline, a))

    def width_of(self, s, size, face="Inter", weight="Medium"):
        return font(face, size * self.S, weight).getlength(s) / self.S

    def text(self, x, y, s, size, fill=INK, face="Inter", weight="Medium", anchor="mm", a=1.0):
        if a <= 0:
            return
        col = self._c(fill, a)
        f, xy = font(face, int(size * self.S), weight), tuple(self._p((x, y)))
        if col[3] >= 255:
            self.d.text(xy, s, font=f, fill=col, anchor=anchor)
            return
        # 3 Dec 2026: Pillow 11 draws text opaque whatever the fill alpha, so faint placeholders (gh) and fades showed at full
        # strength. Draw the glyphs into a mask scaled by the alpha and paste the colour through it.
        x0, y0, x1, y1 = self.d.textbbox(xy, s, font=f, anchor=anchor)
        x0, y0 = max(int(x0) - 2, 0), max(int(y0) - 2, 0)
        x1, y1 = min(int(x1) + 2, self.im.width), min(int(y1) + 2, self.im.height)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).text((xy[0] - x0, xy[1] - y0), s, font=f, fill=col[3], anchor=anchor)
        solid = Image.new(self.im.mode, m.size, col[:3] + ((255,) if self.im.mode == "RGBA" else ()))
        self.im.paste(solid, (x0, y0), m)

    def serif(self, x, y, s, size, fill=INK, weight="SemiBold", anchor="mm", a=1.0):
        self.text(x, y, s, size, fill, "SourceSerif4", weight, anchor, a)

    def wrap(self, s, size, maxw, face="Inter", weight="Medium"):
        out, cur = [], ""
        for w in s.split():
            t = (cur + " " + w).strip()
            if cur and self.width_of(t, size, face, weight) > maxw:
                out.append(cur)
                cur = w
            else:
                cur = t
        return out + [cur] if cur else out

    def para(self, x, y, s, size, maxw, fill=INK, face="Inter", weight="Medium", anchor="lm", lead=1.32, a=1.0):
        lines = self.wrap(s, size, maxw, face, weight)
        for i, ln in enumerate(lines):
            self.text(x, y + i * size * lead, ln, size, fill, face, weight, anchor, a)
        return len(lines)

    def image(self, img, x, y, w, h, a=1.0):
        im = img.convert("RGBA").resize((int(w * self.S), int(h * self.S)), Image.LANCZOS)
        if a < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        self.im.paste(im, tuple(self._p((x, y))), im)

    # ink-style helpers
    def arrow(self, x0, y0, x1, y1, fill=INK, width=5, head=18, a=1.0):
        self.line([(x0, y0), (x1, y1)], fill, width, a)
        ang = math.atan2(y1 - y0, x1 - x0)
        pts = [(x1, y1), (x1 - head * math.cos(ang - .45), y1 - head * math.sin(ang - .45)),
               (x1 - head * math.cos(ang + .45), y1 - head * math.sin(ang + .45))]
        self.poly(pts, fill, a)

    def tick(self, x, y, r, fill=TEAL, a=1.0):
        self.line([(x - r * .55, y), (x - r * .12, y + r * .45), (x + r * .6, y - r * .5)], fill, max(3, r * .2), a)

    def cross(self, x, y, r, fill=CORAL, a=1.0):
        self.line([(x - r * .5, y - r * .5), (x + r * .5, y + r * .5)], fill, max(3, r * .2), a)
        self.line([(x - r * .5, y + r * .5), (x + r * .5, y - r * .5)], fill, max(3, r * .2), a)

    def note(self, x, y, w, h, s, size=30, fill=BUTTER, ink=INK, rot=0, a=1.0):
        """Sticky note (drawn upright; rot is ignored to keep text crisp)."""
        self.box(x + 6, y + 8, x + w + 6, y + h + 8, (60, 48, 20, 50), 4, a=a)
        self.box(x, y, x + w, y + h, fill, 4, a=a)
        self.para(x + 24, y + 26 + size * .5, s, size, w - 48, ink, weight="SemiBold", a=a)

    def card(self, x0, y0, x1, y1, a=1.0, fill=CARD, edge=SAND):
        self.box(x0 + 5, y0 + 8, x1 + 5, y1 + 8, (60, 48, 20, 40), 16, a=a)
        self.box(x0, y0, x1, y1, fill, 16, outline=edge, width=2, a=a)

    def heading(self, s, t, y=None, size=None, fill=INK, under=CORAL):
        y = y or (300 if self.tall else 108)
        size = size or (58 if self.tall else 54)
        lines = self.wrap(s, size, self.W * .84, "SourceSerif4", "SemiBold")
        for i, ln in enumerate(lines):
            self.serif(self.W / 2, y + i * size * 1.16, ln, size, fill, a=A(t, .05 + i * .1))
        yy = y + len(lines) * size * 1.16 - 14
        k = A(t, .25, .6)
        self.line([(self.W / 2 - 70 * k, yy), (self.W / 2 + 70 * k, yy)], under, 5, a=k)
        return yy

    def source(self, s, a=1.0):
        pass  # sources are drawn by render.py from the shot's "src"

    # figures
    def person(self, x, y, h, shirt=NAVY, skin=0, hair=0, style=0, a=1.0, arm=0.0):
        """Standing figure, feet at y, height h. style: 0 short hair, 1 bob, 2 long, 3 bun, 4 cap."""
        r = h * .11
        hx, hy = x, y - h + r
        sk, hc = SKIN[skin % 5], HAIR[hair % 5]
        self.box(x - h * .17, y - h * .74, x + h * .17, y - h * .26, shirt, int(h * .07), a=a)        # body
        self.box(x - h * .13, y - h * .3, x - h * .02, y, INK, int(h * .03), a=a)                        # legs
        self.box(x + h * .02, y - h * .3, x + h * .13, y, INK, int(h * .03), a=a)
        self.line([(x - h * .17, y - h * .66), (x - h * .24, y - h * .42 - arm * h * .25)], shirt, h * .06, a)
        self.line([(x + h * .17, y - h * .66), (x + h * .24, y - h * .42 - arm * h * .3)], shirt, h * .06, a)
        self.dot(hx, hy + r * .2, r * .45, sk, a=a)                                                       # neck
        if style in (2,):
            self.box(hx - r * 1.12, hy - r * .9, hx + r * 1.12, hy + r * 1.5, hc, int(r * .6), a=a)
        self.dot(hx, hy - r * .15, r, sk, a=a)
        if style == 0:
            self.pie(hx, hy - r * .2, r * 1.04, 180, 360, hc, a)
        elif style == 1:
            self.pie(hx, hy - r * .15, r * 1.12, 160, 380, hc, a)
            self.box(hx - r * 1.12, hy - r * .4, hx - r * .7, hy + r * .7, hc, int(r * .3), a=a)
            self.box(hx + r * .7, hy - r * .4, hx + r * 1.12, hy + r * .7, hc, int(r * .3), a=a)
        elif style == 2:
            self.pie(hx, hy - r * .2, r * 1.1, 170, 370, hc, a)
        elif style == 3:
            self.pie(hx, hy - r * .2, r * 1.04, 180, 360, hc, a)
            self.dot(hx, hy - r * 1.2, r * .45, hc, a=a)
        elif style == 4:
            self.pie(hx, hy - r * .25, r * 1.06, 180, 360, CORAL, a)
            self.box(hx, hy - r * .45, hx + r * 1.5, hy - r * .2, CORAL, 3, a=a)

    def jo(self, x, y, h, a=1.0, arm=0.0, glow=False):
        """Jo (fictional): dark bob, round glasses, teal cardigan."""
        self.person(x, y, h, TEAL, skin=0, hair=0, style=1, a=a, arm=arm)
        r = h * .11
        hx, hy = x, y - h + r - r * .1
        for dx in (-.42, .42):
            self.dot(hx + dx * r, hy, r * .3, None, INK, max(2, r * .09), a=a)
        self.line([(hx - r * .12, hy), (hx + r * .12, hy)], INK, max(2, r * .08), a)
        self.box(x - h * .04, y - h * .73, x + h * .04, y - h * .3, (220, 236, 230), 3, a=a)  # shirt under cardigan

    def seated(self, x, y, h, a=1.0, who="jo", shirt=NAVY, skin=1, hair=1, style=0):
        """Seated at a desk edge (desk top at y): upper body only."""
        r = h * .2
        col = TEAL if who == "jo" else shirt
        self.box(x - h * .3, y - h * .62, x + h * .3, y + 4, col, int(h * .12), a=a)
        sk = SKIN[0] if who == "jo" else SKIN[skin % 5]
        hc = HAIR[0] if who == "jo" else HAIR[hair % 5]
        hx, hy = x, y - h * .62 - r * .9
        if who == "jo":
            self.pie(hx, hy, r * 1.12, 160, 380, hc, a)
            self.box(hx - r * 1.12, hy - r * .3, hx - r * .7, hy + r * .8, hc, int(r * .3), a=a)
            self.box(hx + r * .7, hy - r * .3, hx + r * 1.12, hy + r * .8, hc, int(r * .3), a=a)
        self.dot(hx, hy, r, sk, a=a)
        if who == "jo":
            self.pie(hx, hy - r * .05, r * 1.12, 180, 360, hc, a)
            for dx in (-.42, .42):
                self.dot(hx + dx * r, hy + r * .05, r * .3, None, INK, max(2, r * .09), a=a)
        else:
            self.pie(hx, hy - r * .05, r * 1.04, 180, 360, hc, a)

    def laptop(self, x, y, w, a=1.0, screen=(52, 70, 104), glow=None):
        """Laptop open on a desk, base centred at (x, y)."""
        h = w * .62
        if glow:
            for i in range(6, 0, -1):
                self.dot(x, y - h * .5, w * .35 * i, glow + (int(9 * i),), a=a)
        self.box(x - w / 2, y - h, x + w / 2, y - 6, INK, 10, a=a)
        self.box(x - w / 2 + 10, y - h + 10, x + w / 2 - 10, y - 16, screen, 6, a=a)
        self.poly([(x - w * .6, y - 6), (x + w * .6, y - 6), (x + w * .66, y + 12), (x - w * .66, y + 12)], (70, 76, 90), a)

    def phone(self, x, y, h, a=1.0, fill=INK, screen=CARD):
        w = h * .5
        self.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill, int(w * .16), a=a)
        self.box(x - w / 2 + 8, y - h / 2 + 18, x + w / 2 - 8, y + h / 2 - 18, screen, int(w * .08), a=a)

    def bubble(self, x, y, w, h, fill=CARD, a=1.0, tail="l", s="", size=24, ink=INK):
        self.box(x, y, x + w, y + h, fill, 18, outline=SAND, width=2, a=a)
        tx = x + 26 if tail == "l" else x + w - 26
        self.poly([(tx - 10, y + h - 2), (tx + 10, y + h - 2), (tx - 14 if tail == "l" else tx + 14, y + h + 16)], fill, a)
        if s:
            self.para(x + 20, y + h / 2 - (len(self.wrap(s, size, w - 40)) - 1) * size * .66, s, size, w - 40, ink, a=a)

    def icon(self, kind, x, y, s, col=INK, a=1.0):
        """Simple ink icons, s = half-size."""
        w = max(3, s * .13)
        if kind == "search":
            self.dot(x - s * .15, y - s * .15, s * .5, None, col, w, a=a)
            self.line([(x + s * .2, y + s * .2), (x + s * .65, y + s * .65)], col, w * 1.3, a)
        elif kind == "doc":
            self.box(x - s * .55, y - s * .7, x + s * .55, y + s * .7, None, 6, col, w, a)
            for i in range(3):
                self.line([(x - s * .32, y - s * .3 + i * s * .3), (x + s * .32, y - s * .3 + i * s * .3)], col, w * .7, a)
        elif kind == "globe":
            self.dot(x, y, s * .65, None, col, w, a=a)
            self.ellipse(x - s * .3, y - s * .65, x + s * .3, y + s * .65, None, col, w * .8, a)
            self.line([(x - s * .65, y), (x + s * .65, y)], col, w * .8, a)
        elif kind == "box":
            self.poly([(x, y - s * .7), (x + s * .65, y - s * .35), (x, y), (x - s * .65, y - s * .35)], col + (60,) if len(col) == 3 else col, a)
            self.line([(x - s * .65, y - s * .35), (x - s * .65, y + s * .4), (x, y + s * .75), (x + s * .65, y + s * .4), (x + s * .65, y - s * .35)], col, w, a)
            self.line([(x, y), (x, y + s * .75)], col, w, a)
        elif kind == "pen":
            self.line([(x - s * .5, y + s * .5), (x + s * .45, y - s * .45)], col, w * 2.2, a)
            self.poly([(x - s * .5, y + s * .5), (x - s * .62, y + s * .64), (x - s * .38, y + s * .58)], col, a)
        elif kind == "mega":
            self.poly([(x - s * .6, y - s * .2), (x + s * .4, y - s * .6), (x + s * .4, y + s * .6), (x - s * .6, y + s * .2)], None, a, outline=col)
            self.line([(x - s * .6, y - s * .2), (x + s * .4, y - s * .6), (x + s * .4, y + s * .6), (x - s * .6, y + s * .2), (x - s * .6, y - s * .2)], col, w, a)
            self.line([(x - s * .35, y + s * .25), (x - s * .25, y + s * .65)], col, w, a)
        elif kind == "gear":
            for i in range(8):
                ang = i * math.pi / 4
                self.line([(x + math.cos(ang) * s * .45, y + math.sin(ang) * s * .45), (x + math.cos(ang) * s * .7, y + math.sin(ang) * s * .7)], col, w * 1.6, a)
            self.dot(x, y, s * .45, None, col, w, a=a)
            self.dot(x, y, s * .15, col, a=a)
        elif kind == "headset":
            self.arc(x, y, s * .55, 180, 360, col, w, a)
            self.box(x - s * .7, y - s * .1, x - s * .4, y + s * .35, col, 5, a=a)
            self.box(x + s * .4, y - s * .1, x + s * .7, y + s * .35, col, 5, a=a)
            self.line([(x + s * .55, y + s * .35), (x + s * .1, y + s * .62)], col, w * .8, a)
        elif kind == "coin":
            self.dot(x, y, s * .6, None, col, w, a=a)
            self.text(x, y, "$", s * .7, col, weight="Bold", a=a)
        elif kind == "clock":
            self.dot(x, y, s * .65, None, col, w, a=a)
            self.line([(x, y), (x, y - s * .4)], col, w, a)
            self.line([(x, y), (x + s * .3, y + s * .1)], col, w, a)
        elif kind == "lock":
            self.arc(x, y - s * .2, s * .35, 180, 360, col, w, a)
            self.line([(x - s * .35, y - s * .2), (x - s * .35, y)], col, w, a)
            self.line([(x + s * .35, y - s * .2), (x + s * .35, y)], col, w, a)
            self.box(x - s * .55, y - s * .02, x + s * .55, y + s * .6, col, 6, a=a)
        elif kind == "cal":
            self.box(x - s * .65, y - s * .55, x + s * .65, y + s * .65, None, 6, col, w, a)
            self.line([(x - s * .65, y - s * .2), (x + s * .65, y - s * .2)], col, w, a)
            for i in range(3):
                for j in range(2):
                    self.dot(x - s * .35 + i * s * .35, y + s * .1 + j * s * .3, s * .07, col, a=a)
        elif kind == "people":
            for dx, k in ((-.35, .8), (.35, .8), (0, 1)):
                self.dot(x + dx * s, y - s * .25 * k, s * .22 * k, col, a=a)
                self.pie(x + dx * s, y + s * .5, s * .4 * k, 180, 360, col, a)
        elif kind == "chat":
            self.box(x - s * .65, y - s * .5, x + s * .65, y + s * .35, None, 10, col, w, a)
            self.poly([(x - s * .3, y + s * .33), (x - s * .1, y + s * .33), (x - s * .4, y + s * .65)], col, a)
        elif kind == "code":
            self.line([(x - s * .25, y - s * .45), (x - s * .65, y), (x - s * .25, y + s * .45)], col, w, a)
            self.line([(x + s * .25, y - s * .45), (x + s * .65, y), (x + s * .25, y + s * .45)], col, w, a)
            self.line([(x + s * .1, y - s * .55), (x - s * .1, y + s * .55)], col, w, a)
        elif kind == "flow":
            for i, (dx, dy) in enumerate(((-.55, -.4), (.55, -.4), (0, .45))):
                self.box(x + dx * s - s * .22, y + dy * s - s * .18, x + dx * s + s * .22, y + dy * s + s * .18, col, 5, a=a)
            self.line([(x - s * .33, y - s * .4), (x + s * .33, y - s * .4)], col, w, a)
            self.line([(x + s * .55, y - s * .22), (x + s * .1, y + s * .3)], col, w, a)
        elif kind == "book":
            self.poly([(x, y - s * .45), (x - s * .7, y - s * .6), (x - s * .7, y + s * .5), (x, y + s * .65)], None, a, outline=col)
            self.line([(x, y - s * .45), (x - s * .7, y - s * .6), (x - s * .7, y + s * .5), (x, y + s * .65), (x + s * .7, y + s * .5), (x + s * .7, y - s * .6), (x, y - s * .45), (x, y + s * .65)], col, w, a)
        elif kind == "bars":
            for i, hh in enumerate((.5, .8, .35, 1.0)):
                self.box(x - s * .65 + i * s * .35, y + s * .6 - s * 1.1 * hh, x - s * .4 + i * s * .35, y + s * .6, col, 3, a=a)
        elif kind == "repeat":
            self.arc(x, y, s * .55, 200, 520, col, w, a)
            self.poly([(x + s * .5, y - s * .45), (x + s * .75, y - s * .15), (x + s * .3, y - s * .1)], col, a)
        elif kind == "shield":
            self.poly([(x, y - s * .7), (x + s * .6, y - s * .45), (x + s * .5, y + s * .25), (x, y + s * .7), (x - s * .5, y + s * .25), (x - s * .6, y - s * .45)], col, a)
        elif kind == "branch":
            self.line([(x - s * .3, y - s * .6), (x - s * .3, y + s * .6)], col, w, a)
            self.line([(x - s * .3, y + s * .1), (x + s * .35, y - s * .3)], col, w, a)
            for px, py in ((-.3, -.6), (-.3, .6), (.35, -.3)):
                self.dot(x + px * s, y + py * s, s * .14, col, a=a)

    def logo(self, x, y, w, a=1.0):
        from PIL import Image as _I
        lg = _I.open(BRAND / "tml-logo-primary-white-1200.png")
        h = w * lg.height / lg.width
        self.image(lg, x - w / 2, y - h / 2, w, h, a)


def M(i, fallback):
    """V4: time (s from shot start) of the i-th spoken mark for this shot, else the fallback. Use as A(t, M(0, .4)) or smooth((t - M(1, 2)) / .6)."""
    import graphics
    m = graphics.PARAM.get("marks") or []
    return m[i] if i < len(m) else fallback


def SAY(t, i, fallback, dur=.35):
    """V4: 0 -> 1 as the narrator says mark i (exact time, no compression). Use for progressive bars, numbers and labels."""
    return ease((t - M(i, fallback)) / dur)
