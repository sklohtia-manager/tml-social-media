"""Colour grades as ffmpeg filter strings (free, portable).  Use one grade per production so the footage reads as one film."""
GRADES = {
    "documentary-warm": "eq=contrast=1.07:saturation=0.9,colorbalance=rs=0.03:bs=-0.04:rm=0.02:bm=-0.02:rh=0.02:bh=-0.03,curves=all='0/0.03 0.5/0.5 1/0.96',vignette=PI/6.5",
    "reflective-cool": "eq=contrast=1.06:saturation=0.86,colorbalance=rs=-0.02:bs=0.04:rm=-0.01:bm=0.02:bh=0.02,curves=all='0/0.03 0.5/0.5 1/0.96',vignette=PI/6",
    "plain": "null",
}
GRAIN = "noise=alls=4:allf=t"      # very light film grain; remove for flat graphics


def chain(name="documentary-warm", grain=True):
    g = GRADES[name]
    return ",".join(x for x in (g if g != "null" else "", GRAIN if grain else "") if x) or "null"
