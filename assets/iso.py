"""Rounded isometric slabs."""
import math
from kit import *
# ---- isometric slabs -------------------------------------------------------------
class Iso:
    def __init__(s, ox, oy, k): s.ox, s.oy, s.k = ox, oy, k
    def p(s, x, y, z): return s.ox + (x - y) * .866 * s.k, s.oy + (x + y) * .5 * s.k - z * s.k
    def ring(s, x, y, z, w, d, r):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180), (x + w - r, y + r, 270)):
            for i in range(9): a = math.radians(a0 + i * 11.25); pts.append(s.p(cx + r * math.cos(a), cy + r * math.sin(a), z))
        return pts
    def slab(s, x, y, z, w, d, h, r, top, left, right, rim=None, op=1):
        t, b = s.ring(x, y, z + h, w, d, r), s.ring(x, y, z, w, d, r); H = hull(t + b)
        x0, x1 = min(p[0] for p in H), max(p[0] for p in H); f = (s.p(x + w, y + d, z)[0] - x0) / (x1 - x0)
        gid = 's' + format(abs(hash((round(x0), round(x1), left, right, round(f, 2)))) % 10 ** 8, 'd')
        GRADS[gid] = f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" x2="{x1:.1f}" y1="0" y2="0"><stop offset="0" stop-color="{left}"/><stop offset="{f - .06:.2f}" stop-color="{left}"/><stop offset="{f + .06:.2f}" stop-color="{right}"/><stop offset="1" stop-color="{right}"/></linearGradient>'
        return poly(H, f'url(#{gid})') + poly(t, top, rim)
GRADS = {}
def hull(P):
    P = sorted(set((round(a, 1), round(b, 1)) for a, b in P)); out = []
    for seq in (P, P[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return out
def poly(P, fill, stroke=None): return '<path d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in P) + f'Z" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="1"' if stroke else '') + '/>'

