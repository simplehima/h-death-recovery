"""Map v2 splash: hexagon draws itself, H strokes in, then a highlight orbits the hex (loop from frame 25)."""
import math, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "theme", "bootable", "recovery", "gui", "theme", "portrait_hdeath", "images")
S = 3; N = 500; CX = CY = 250; R = 190
BRIGHT = (180, 140, 255, 255); WHITE = (255, 255, 255, 255)
hexv = [(CX + R * math.cos(math.radians(-90 + 60 * k)), CY + R * math.sin(math.radians(-90 + 60 * k))) for k in range(6)]
hexv.append(hexv[0])
segs = [(hexv[i], hexv[i + 1]) for i in range(6)]
SL = math.dist(*segs[0]); TOT = SL * 6
def pt(t):
    t = t % TOT; i = int(t // SL); f = (t - i * SL) / SL; (a, b) = segs[min(i, 5)]
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
def trail(d, t0, t1, col, w):
    n = max(2, int((t1 - t0) / 4))
    P = [pt(t0 + (t1 - t0) * k / n) for k in range(n + 1)]
    P = [(x * S, y * S) for x, y in P]
    d.line(P, fill=col, width=int(w * S), joint="curve")
    for q in (P[0], P[-1]): d.ellipse((q[0] - w * S / 2, q[1] - w * S / 2, q[0] + w * S / 2, q[1] + w * S / 2), fill=col)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
for f in range(48):
    im = Image.new("RGBA", (N * S, N * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hp = ease(f / 18.0)
    if hp > 0: trail(d, 0, TOT * hp, BRIGHT, 9)
    hh = ease((f - 8) / 14.0)
    if hh > 0:
        for (x0, y0, x1, y1) in ((CX - 62, CY - 78, CX - 62, CY + 78), (CX + 62, CY - 78, CX + 62, CY + 78)):
            d.line((x0 * S, y0 * S, x1 * S, (y0 + (y1 - y0) * hh) * S), fill=WHITE, width=14 * S)
        hb = ease((f - 14) / 8.0)
        if hb > 0: d.line(((CX - 62) * S, CY * S, (CX - 62 + 124 * hb) * S, CY * S), fill=WHITE, width=14 * S)
    if f >= 25:
        ph = ((f - 25) / 23.0) * TOT
        trail(d, ph, ph + SL * 0.9, WHITE, 9)
    im.resize((N, N), Image.LANCZOS).save(os.path.join(OUT, "hdsplash%03d.png" % (f + 1)))
print("48 frames")
