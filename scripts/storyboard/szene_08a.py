"""Szene 8, Keller: Nora hat das Licht angemacht. Richard sitzt an der Wand, die schwarzen Adern sind schon im Gesicht."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_keller import *  # noqa: F401,F403

reset()
world((0.03, 0.04, 0.06), 0.10)
KUEHL = (0.62, 0.80, 1.0)
keller(tuerlicht=(0.35, 0.5, 1.0), staerke=2.2)

# Nora am Fuß der Treppe, die linke Hand hinter sich am Schalter
SCH = V((-0.97, WANDY, 1.24))
lichtschalter(SCH)
nk = dict(trauer=True, pelvis=(-1.42, 1.90, 0.93), yaw=146, lean=4, side=-4, look=(-2.55, 0.7, 0.8),
          foot_l=(-1.33, 1.82, 0), foot_r=(-1.62, 1.92, 0), elbow_l=(0.7, 0.2, -0.9), elbow_r=(-0.6, 0.5, -0.4))
n = puppe(nora, k=0.98, hand_l=SCH + V((-0.065, -0.150, -0.030)), hand_r=(-1.70, 1.66, 1.12), **nk,
          links=dict(d=V((0.45, 0.88, 0.22)), pn=V((0.35, 0.45, -0.4)), finger=((10, 22, 14, 3), (16, 30, 18, 0), (24, 36, 20, -3), (30, 40, 22, -7))),
          rechts=dict(d=V((-0.5, -0.4, 0.75)), pn=V((-0.6, -0.6, -0.3)), finger=OFFEN, daumen=D_OFFEN))
print("Abstand Schalter", (n["hand_l"] - SCH - V((-0.065, -0.150, -0.030))).length)

# Richard sitzt an der linken Wand
P = V((-2.80, 0.62, 0.13))
KNIE = V((-2.40, 0.46, 0.50))
r = puppe(richard, k=1.02, top=HEMD, sleeves=False, pelvis=P, yaw=-98, lean=-7, look=(-1.10, 0.0, 0.88), tilt=8,
          foot_r=(-2.32, 0.38, 0.0), knee_r=(0.25, -0.1, 1), foot_l=(-1.99, 0.92, 0.0), knee_l=(0.1, 0.4, 0.9),
          hand_r=(-2.27, 0.36, 0.585), hand_l=(-2.42, 1.10, 0.035), elbow_r=(-0.1, -0.5, -1.0), elbow_l=(-0.4, 0.8, 0.2),
          rechts=dict(naegel=False, d=V((0.93, -0.10, -0.42)), pn=V((-0.35, 0.0, -1)), finger=((14, 26, 16, 5), (18, 30, 18, 1), (22, 34, 20, -4), (26, 38, 22, -9)), daumen=D_OFFEN),
          links=dict(naegel=False, d=V((0.8, 0.3, -0.06)), pn=V((0, 0, -1)), finger=OFFEN))
for s in "lr":
    krempel(r, s, HEMD, 1.02)
    schwarz_werden(r["haut_" + s][0], r["hand_" + s].lerp(r["elbow_" + s], -0.15), r["hand_" + s].lerp(r["elbow_" + s], 0.75))
    adern({"haut": r["haut_" + s]}, r["hand_" + s].lerp(r["elbow_" + s], 0.05), r["elbow_" + s], n=12, seed=3, dick=0.0034)
k_ = {"haut": r["haut_kopf"]}
adern(k_, r["neck"] - r["u"] * 0.03, r["head"] + r["hu"] * 0.055, radius=0.13, n=20, seed=12, dick=0.0036)

# Am Boden: Flaschen, Pfütze, Kassetten
for (x, y), a, rr, h, c in (((-1.78, 0.98), 25, 0.036, 0.15, (0.16, 0.06, 0.02)), ((-1.58, 0.62), 118, 0.034, 0.13, (0.10, 0.16, 0.10)), ((-2.12, 1.42), 200, 0.036, 0.15, (0.16, 0.06, 0.02)),
                            ((-1.98, 0.42), 65, 0.034, 0.14, (0.25, 0.27, 0.25)), ((-2.20, 1.86), 300, 0.036, 0.15, (0.10, 0.16, 0.10)),
                            ((-1.36, 1.22), 40, 0.040, 0.18, (0.16, 0.06, 0.02)), ((-1.98, 1.72), 80, 0.040, 0.18, (0.16, 0.06, 0.02)), ((-1.22, 0.98), 150, 0.034, 0.13, (0.25, 0.27, 0.25))):
    bau(flasche, (0, 0, 0), rr, h, c, pos=(x, y, rr + 0.001), rot=(90, 0, a))

# Niedriger Werktisch an der Wand: zwei Pens und die Spritze, die er für sich aufgezogen hat
HZ = mat(tuple(c * 0.85 for c in WOOD), 0.45, bump=0.25, var=0.4, scale=7)
box((-2.72, 1.72, 0.50), (0.46, 0.92, 0.045), HZ, bevel=0.005)
for sx in (-0.18, 0.18):
    for sy in (-0.41, 0.41):
        box((-2.72 + sx, 1.72 + sy, 0.24), (0.05, 0.05, 0.48), HZ)
KAM = V((-0.80, -1.45, 1.30))
spritze((-2.62, 1.55, 0.5405), (0.80, 0.60, 0), 0.9, "0,8", glow=1.6, s=1.9, blick=KAM)
for y, w in ((1.86, 25), (1.99, 48)):
    pen((-2.62, y, 0.5325), (math.cos(math.radians(w)), math.sin(math.radians(w)), 0), 0.19, glow=1.4)
flasche((-2.84, 1.98, 0.5225), 0.034, 0.13, (0.16, 0.06, 0.02))
spot((-1.9, 0.9, 2.2), (-2.66, 1.72, 0.5), 45, KUEHL, angle=30, blend=0.9, r=0.10)
blut((-1.70, 0.84, 0.001), 0.12, seed=5, spritzer=5, color=(0.035, 0.022, 0.010))
for x, y, a in ((-1.92, 1.22, 30), (-1.42, 1.02, 100), (-2.28, 1.30, 160)):
    bau(kassette_fein, pos=(x, y, 0.001), rot=(0, 0, a))

scherben((-1.75, 1.28, 0), 0.30, 22, mat((0.62, 0.78, 0.80), 0.06, alpha=0.75), seed=3, groesse=(0.010, 0.04))

# Kalte Röhre an der Decke, eben erst angegangen
neonroehre((-1.95, 0.55, 2.36), 1.2, 90, KUEHL, 14, 17, ziel=(-2.15, 0.85, 0))
spot((-1.62, 0.30, 2.28), (-2.55, 0.68, 0.50), 190, KUEHL, angle=46, blend=0.9, r=0.12)
area((-0.9, -0.9, 1.5), (-2.6, 0.6, 0.7), 9, KUEHL, 0.5)
spot((-0.7, 0.2, 2.1), n["head"] - V((0, 0, 0.25)), 60, KUEHL, angle=40, blend=1.0, r=0.15)
sx = sum(TREPPE) / 2
area((sx, WANDY + 2.4, 3.0), (sx, WANDY + 0.4, 0.8), 55, (0.40, 0.55, 1.0), 0.7)
dunst((0, 1.5, 1.5), (6, 7.9, 3.0), 0.02)
kamera((-0.80, -1.45, 1.30), (-1.99, 1.10, 0.885), lens=26.5, fstop=4, focus=r["head"])
render("szene_08a", exposure=0.75)
