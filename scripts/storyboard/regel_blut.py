"""Drei Glasschälchen für die eine Regel: jeden Tag wenig, zu viel, aufgehört. Aufruf mit -- taeglich|zuviel|aufhoeren [--preview]."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kit
from kit import *  # noqa: F401,F403

art = next(a for a in ("taeglich", "zuviel", "aufhoeren") if a in sys.argv)
kit.W, kit.H = 900, 1100
R, H = 0.052, 0.020
reset()
world((0.03, 0.035, 0.045), 0.3)
box((0, 0, -0.02), (3, 3, 0.04), mat(WOOD, 0.4, var=0.3, scale=9))
box((0, 1.1, 0.5), (4, 0.05, 2), mat((0.05, 0.05, 0.055), 0.9, bump=0.2, scale=8))


def dreh(profil, material, M, seg=72):
    vs = [M @ V((math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r, z)) for r, z in profil for i in range(seg)]
    fs = [(a * seg + i, a * seg + (i + 1) % seg, (a + 1) * seg + (i + 1) % seg, (a + 1) * seg + i) for a in range(len(profil) - 1) for i in range(seg)]
    return _o(vs, fs, material)


def _o(vs, fs, material):
    return kit._obj("teil", vs, fs, material)


def schaelchen(M, blutfarbe=(0.16, 0.002, 0.004), rauh=0.06, fuell=0.45, fest=False):
    dreh(((0.0001, 0.0015), (R - 0.002, 0.0015), (R, 0.004), (R, H), (R - 0.0022, H), (R - 0.0025, 0.005), (0.0001, 0.0035)), glasmat((0.85, 0.93, 0.93), 0.08), M)
    m = mat(blutfarbe, rauh, bump=0.5 if fest else 0.0, scale=30, var=0.3 if fest else 0.0)
    dreh(((0.0001, 0.0045), (R - 0.004, 0.0045), (R - 0.003, H * fuell), (R - 0.010, H * fuell + (0.0015 if fest else 0)), (0.0001, H * fuell + (0.002 if fest else 0))), m, M)


if art == "taeglich":
    schaelchen(Matrix.Identity(4), (0.30, 0.004, 0.007), 0.04)
    for i, x in enumerate((-0.075, -0.045, -0.015, 0.015, 0.045, 0.075)):
        pen((x, 0.125, 0.0095), (0.02, -1, 0), 0.125, glow=1.1 if i else 0.0)
    pen((0.022, -0.02, 0.085), (-0.24, 0.12, 1), 0.13, glow=1.4)
    ball((0.004, -0.030, 0.0150), 0.0042, mat(GREEN, 0.15, emit=1.2))
    area((-0.6, -0.5, 0.7), (0, 0, 0.03), 8, WARM, 0.35)
    area((0.6, 0.6, 0.5), (0, 0, 0.03), 5, (1.0, 0.8, 0.6), 0.3)
elif art == "zuviel":
    M = Matrix.Translation((0, 0.012, R + 0.001)) @ Matrix.Rotation(math.radians(74), 4, "X") @ Matrix.Rotation(math.radians(20), 4, "Z")
    schaelchen(M, (0.060, 0.002, 0.004), 0.55, 0.62, fest=True)
    cyl((0.0, 0.052, 0.045), 0.027, 0.09, mat((0.16, 0.06, 0.02), 0.15))
    cyl((0.0, 0.052, 0.098), 0.012, 0.018, mat((0.02, 0.02, 0.02), 0.5))
    spritze((-0.012, -0.085, 0.010), (1, 0.14, 0), 0.0, "0,8", s=1.05)
    area((-0.6, -0.6, 0.6), (0, 0, 0.05), 10, (0.85, 0.93, 1.0), 0.25)
    area((0.6, 0.4, 0.5), (0, 0, 0.05), 6, (0.5, 0.8, 1.0), 0.3)
else:
    schaelchen(Matrix.Identity(4), (0.10, 0.002, 0.005), 0.08)
    rng = random.Random(11)
    m = mat((0.004, 0.003, 0.006), 0.3)

    def hoehe(r):
        if r < R - 0.004:
            return H * 0.45 + 0.0008
        if r < R + 0.004:
            return H + 0.0012
        return max(H - (r - R - 0.004) * 1.6, 0.0012)

    def faden(r, w, laenge, d, tiefe):
        pts, s = [], rng.uniform(-0.4, 0.4)
        for i in range(int(laenge / 0.004)):
            pts.append(V((math.cos(w) * r, math.sin(w) * r, hoehe(r))))
            s = s * 0.8 + rng.uniform(-0.5, 0.5)
            w += s * 0.004 / max(r, 0.012) * 1.1
            r += 0.0036
            if tiefe < 3 and rng.random() < 0.15:
                faden(r, w + rng.choice((-1, 1)) * 0.09, laenge * 0.45, d * 0.65, tiefe + 1)
        for i in range(len(pts) - 1):
            q = d * (1 - 0.75 * i / len(pts))
            tube(pts[i], pts[i + 1], q, m, q * 0.95)

    for i in range(20):
        faden(0.006, 2 * math.pi * i / 20 + rng.uniform(-0.1, 0.1), rng.uniform(0.060, 0.125), rng.uniform(0.0011, 0.0019), 0)
    area((-0.6, -0.5, 0.7), (0, 0, 0.03), 10, (0.75, 0.85, 1.0), 0.25)
    area((0.6, 0.6, 0.5), (0, 0, 0.03), 9, (0.6, 0.75, 1.0), 0.25)
kamera((0.0, -0.36, 0.30), (0.0, 0.012, 0.028), lens=62, fstop=4, focus=(0, -0.01, 0.02))
render("regel_" + art, exposure=0.3)
