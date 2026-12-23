"""Szene 2, Keller, nah: Links ist das Blut fest wie Stein und läuft nicht, rechts wachsen schwarze Fäden aus dem Blut."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_keller import *  # noqa: F401,F403

reset()
world((0.02, 0.025, 0.04), 0.15)
box((0, 0, -0.03), (2.4, 0.96, 0.06), mat(tuple(c * 0.85 for c in WOOD), 0.42, bump=0.25, var=0.4, scale=7))
box((0, 1.6, 0.6), (5, 0.1, 2.4), mauer())

# Linkes Schälchen: schräg gekippt, das Blut bleibt stehen
R0 = 0.048
KIPP = Matrix.Rotation(math.radians(52), 3, "X") @ Matrix.Rotation(math.radians(-14), 3, "Y")
C1 = V((-0.078, 0.020, 0.058))
A1 = schaelchen(C1, R0, 0.017, KIPP, (0.105, 0.0025, 0.005), 0.62, wellig=0.0007, glanz=0.38)
# Haarrisse in der festen Oberfläche
rng = random.Random(8)
for w0 in (0.4, 2.3, 4.2):
    x, y, w = 0.004 * math.cos(w0), 0.004 * math.sin(w0), w0
    pts = [A1(x, y, 0.0125)]
    while math.hypot(x, y) < R0 - 0.008:
        w += rng.uniform(-0.55, 0.55)
        x, y = x + math.cos(w) * 0.006, y + math.sin(w) * 0.006
        pts.append(A1(x, y, 0.0125))
    path(pts, 0.0006, mat((0.004, 0, 0), 0.8))

# Hand kippt das Schälchen: Daumen vorn am Rand, Finger dahinter
rand = lambda w, z=0.010, r=R0: A1(math.cos(math.radians(w)) * r, math.sin(math.radians(w)) * r, z)
sk = haut()
N, T = KIPP @ V((0, 0, 1)), V((0, 0.62, 0.79))
W = C1 + V((-0.160, 0, 0)) + N * -0.0135 + T * -0.014
h = hand(W, V((1, 0.02, 0.05)), N + V((0.10, 0, 0)), "l", skin=sk, voxel=0.0011, weich=True, arm=W + V((-0.20, 0.05, 0.03)),
         finger=((3, 10, 6, 4), (3, 8, 5, 1), (4, 10, 6, -3), (6, 14, 8, -8)), daumen_ziel=rand(168, 0.0245, R0 - 0.010))
aermel([W + V((-0.022, 0.006, 0.003)), W + V((-0.30, 0.075, 0.045))], C_LILITH)

# Rechtes Schälchen: schwarze Fäden kriechen über den Rand
C2 = V((0.078, -0.004, 0.0))
A2 = schaelchen(C2, R0, 0.017, None, (0.13, 0.002, 0.005), 0.50)
sw = mat((0.003, 0.002, 0.004), 0.30)
rng = random.Random(11)


def faden(w, weit, dick, tief=0):
    """Ein Faden: vom Blut über den Rand, außen hinunter und auf dem Tisch weiter."""
    pts, r, drift = [], rng.uniform(0.004, 0.018), 0.0
    while r < R0 - 0.004:
        pts.append(A2(math.cos(w) * r, math.sin(w) * r, 0.0098 + 0.0012 * math.sin(r * 700 + w)))
        drift = drift * 0.6 + rng.uniform(-0.05, 0.05)
        w += drift
        r += 0.003
    for q, z in ((R0 - 0.0032, 0.012), (R0 - 0.0028, 0.0155), (R0 - 0.001, 0.0186), (R0 + 0.0012, 0.0165), (R0 + 0.0014, 0.011), (R0 + 0.0014, 0.005), (R0 + 0.004, 0.0012)):
        w += rng.uniform(-0.035, 0.035)
        pts.append(A2(math.cos(w) * q, math.sin(w) * q, z))
    r, ri = R0 + 0.006, w
    x, y = math.cos(w) * r, math.sin(w) * r
    while r < R0 + weit:
        ri += rng.uniform(-0.40, 0.40)
        x, y = x + math.cos(ri) * 0.004, y + math.sin(ri) * 0.004
        r += 0.004
        pts.append(A2(x, y, 0.0009))
        if rng.random() < 0.28 and weit > 0.02:
            g, u, v = ri + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9), x, y
            zw = [A2(u, v, 0.0009)]
            for _ in range(rng.randint(3, 8)):
                g += rng.uniform(-0.35, 0.35)
                u, v = u + math.cos(g) * 0.003, v + math.sin(g) * 0.003
                zw.append(A2(u, v, 0.0007))
            blob([(zw[i], zw[i + 1], dick * 0.5 * (1 - i / len(zw)), dick * 0.5 * (1 - (i + 1) / len(zw)) + 1e-4) for i in range(len(zw) - 1)], sw, voxel=0)
    n = len(pts)
    blob([(pts[i], pts[i + 1], dick * (1 - 0.75 * i / n), dick * (1 - 0.75 * (i + 1) / n)) for i in range(n - 1)], sw, voxel=0)


for i in range(26):
    vorn = abs(((i / 26 * 360 - 270) + 180) % 360 - 180) < 95
    faden(2 * math.pi * i / 26 + rng.uniform(-0.1, 0.1), rng.uniform(0.02, 0.055) if vorn else rng.uniform(0.008, 0.03), rng.uniform(0.0009, 0.0018))
for i in range(16):   # Geflecht auf dem Blut
    w, r = rng.uniform(0, 6.28), rng.uniform(0, 0.02)
    x, y = math.cos(w) * r, math.sin(w) * r
    pts = []
    for _ in range(12):
        w += rng.uniform(-0.6, 0.6)
        x, y = x + math.cos(w) * 0.003, y + math.sin(w) * 0.003
        if math.hypot(x, y) < R0 - 0.006:
            pts.append(A2(x, y, 0.0102))
    if len(pts) > 2:
        path(pts, 0.0007, sw)

spritze((0.128, 0.115, 0.0115), (-1, 0.22, 0), 0.85, "0,8", glow=1.0, s=1.25, blick=(0.02, -0.47, 0.215))
# Hintergrund, unscharf
mikroskop((0.52, 0.42, 0), 205)
flasche((-0.34, 0.46, 0), 0.034, 0.13)
flasche((-0.23, 0.50, 0), 0.028, 0.10, (0.25, 0.27, 0.25))
papa_tasse((0.17, 0.44, 0), 30)

spot((0.30, 0.55, 0.75), (0.0, 0.0, 0.02), 17, WARM, angle=60, blend=0.8, r=0.05)
area((-0.55, -0.55, 0.60), (0.0, 0.0, 0.03), 2.8, (1.0, 0.80, 0.62), 0.4)
spot((0.2, 0.9, 1.5), (0.0, 1.6, 0.35), 9, WARM, angle=80, blend=1.0, r=0.1)
kamera((0.02, -0.47, 0.215), (-0.012, 0.012, 0.044), lens=39, fstop=5.6, focus=(0.0, -0.01, 0.03))
render("szene_02b", exposure=0.45)
