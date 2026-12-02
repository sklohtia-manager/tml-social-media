"""Subtle camera movement on a decoded frame, with easing.  Different moves per shot; no repeated push-ins."""
import hashlib
from PIL import Image


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


MOVES = ("push", "pull", "pan_left", "pan_right", "drift", "hold")


def pick(seed, previous=None):
    """Deterministic choice that never repeats the previous move."""
    options = [m for m in MOVES if m != previous]
    return options[int(hashlib.sha256(str(seed).encode()).hexdigest()[:6], 16) % len(options)]


def apply(im, move, k, out_size, margin=1.12):
    """im is decoded at `margin` times the output size; k runs 0..1 over the shot."""
    W, H = out_size
    w0, h0 = im.size
    e = smooth(k)
    z = {"push": 1 + .08 * e, "pull": 1.08 - .08 * e, "pan_left": 1.08, "pan_right": 1.08, "drift": 1.06, "hold": 1.0}[move]
    cw, ch = w0 / (margin * z), h0 / (margin * z)     # z=1 shows the exact output framing; the margin is room to move
    cx, cy = w0 / 2, h0 / 2
    span_x, span_y = max(w0 - cw, 0) / 2, max(h0 - ch, 0) / 2
    if move == "pan_left":
        cx = w0 / 2 + span_x * (.8 - 1.6 * e)
    elif move == "pan_right":
        cx = w0 / 2 + span_x * (-.8 + 1.6 * e)
    elif move == "drift":
        cx, cy = w0 / 2 + span_x * (-.5 + e), h0 / 2 + span_y * (.5 - e)
    x0, y0 = min(max(cx - cw / 2, 0), w0 - cw), min(max(cy - ch / 2, 0), h0 - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
