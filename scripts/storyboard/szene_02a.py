"""Szene 2, Keller: Nora streicht auf dem großen Zettel 0,8 durch und schreibt 0,6 darüber. Richard schaut ihr zu."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_keller import *  # noqa: F401,F403

reset()
world((0.02, 0.025, 0.04), 0.14)
keller(tuerlicht=(1.0, 0.70, 0.42), staerke=2.0)
werktisch()
regal(schachteln=True)
kaefig((0.62, WANDY - 0.15, 1.316), 0)
mikroskop((0.10, 0.20, TZ), 150)
reagenzglaeser((0.42, 0.28, TZ), 4)
flasche((0.62, 0.30, TZ))
flasche((0.71, 0.32, TZ), 0.026, 0.10, (0.25, 0.27, 0.25))

# Der Zettel liegt schräg auf einem dicken Ordner
ZM, ZN = V((0.74, -0.12, TZ + 0.040)), 13
box(ZM + V((0, 0.05, -0.010)), (0.38, 0.29, 0.045), mat((0.05, 0.09, 0.14), 0.6), (ZN, 0, -3), bevel=0.004)
M = Matrix.Rotation(math.radians(-3), 3, "Z") @ Matrix.Rotation(math.radians(ZN), 3, "X")
Z = lambda x, y, z=0.0: ZM + V((0, 0, 0.022)) + M @ V((x, y, z))
b = box((0, 0, 0), (0.56, 0.42, 0.0012), mat((0.88, 0.85, 0.76), 0.9))
b.matrix_world = Matrix.Translation(Z(0, 0.02)) @ M.to_4x4()
blau, rot = mat((0.012, 0.02, 0.09), 0.7), mat((0.50, 0.008, 0.012), 0.6)


ziffern("0,8", lambda x, y: Z(x + 0.045, y - 0.130, 0.002), 0.140, blau, normale=M @ V((0, 0, 1)))
strich([Z(x, y, 0.0018) for x, y in ((-0.10, -0.168), (0.03, -0.164), (0.19, -0.170))], M @ V((0, 0, 1)), 0.008, blau)
ziffern("0,6", lambda x, y: Z(x + 0.045, y + 0.060, 0.002), 0.135, rot, normale=M @ V((0, 0, 1)))
STRICH = [Z(x, y, 0.0028) for x, y in ((0.215, -0.035), (0.12, -0.048), (0.03, -0.062), (-0.06, -0.078), (-0.150, -0.098))]
strich(kurve(STRICH, 6), M @ V((0, 0, 1)), 0.0155, rot)

# Nora steht links und beugt sich über den Tisch
W, griff = stift_in_hand(STRICH[-1], (0.10, -0.50, 0.85), "r", von=(-0.075, -0.125, 0.060))
hocker(1.30, -0.68)
n = puppe(nora, k=0.98, pelvis=(0.14, -0.80, 0.88), yaw=-26, lean=37, twist=-6, look=(0.74, -0.16, 0.92),
          foot_l=(0.02, -0.80, 0), foot_r=(0.24, -0.98, 0), hand_r=W, hand_l=(0.16, -0.08, TZ + 0.030), elbow_r=(0.5, -0.7, -0.5), elbow_l=(-0.9, -0.3, 0.1),
          rechts=griff, links=dict(d=V((0.30, 1, -0.10)), pn=V((0, 0, -1)), finger=OFFEN))
print("Abstand Hand", (n["hand_r"] - W).length)
# Richard sitzt rechts vor seinem Teller und schaut ihr zu
r = puppe(richard, k=1.02, pelvis=(1.30, -0.68, 0.60), yaw=26, lean=13, look=(0.40, -0.28, 1.10),
          foot_l=(1.08, -0.42, 0), foot_r=(1.42, -0.40, 0), hand_l=(1.11, -0.22, TZ + 0.030), hand_r=(1.46, -0.22, TZ + 0.030), elbow_l=(-0.8, -0.5, -0.3), elbow_r=(0.9, -0.5, -0.2),
          links=dict(d=V((-0.1, 1, -0.06)), pn=V((0, 0, -1))), rechts=dict(d=V((-0.5, 1, -0.06)), pn=V((0, 0, -1))))
essen((1.24, 0.03, TZ), 10)
papa_tasse((1.04, 0.22, TZ), 20)

lampe((1.52, 0.27, TZ), (1.12, 0.24, 1.40), (0.62, -0.20, 0.90), energie=42, winkel=120)
spot((0.9, 0.9, 2.2), (0.75, 2.1, 1.35), 30, WARM, angle=60, blend=1.0, r=0.1)
area((-0.2, -2.3, 2.2), (0.7, -0.5, 1.0), 34, (1.0, 0.72, 0.5), 1.0)
sx = sum(TREPPE) / 2
area((sx, WANDY + 2.6, 2.9), (sx + 0.3, WANDY, 0.9), 30, (1.0, 0.72, 0.45), 0.7)
dunst((0, 1.5, 1.5), (6, 7.9, 3.0), 0.015)

kamera((0.90, -2.02, 2.00), (0.72, 0.0, 0.965), lens=36.5, fstop=4, focus=ZM)
render("szene_02a", exposure=0.5)
