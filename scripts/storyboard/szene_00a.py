"""Prolog, Keller: Richard setzt sich den ersten grünen Pen in den eigenen Arm. Der Rekorder läuft, die Zigarette glimmt."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_keller import *  # noqa: F401,F403

reset()
world((0.02, 0.025, 0.04), 0.10)
keller(tuerlicht=(0.35, 0.5, 1.0), staerke=0.25)
werktisch()
regal(schachteln=False)
kaefig((0.62, WANDY - 0.15, 1.316), 0)
for x, h in ((1.02, 0.13), (1.14, 0.10), (1.27, 0.15)):
    flasche((x, WANDY - 0.14, 1.316), 0.034, h)
for i in range(5):
    kassette((1.36 + 0.001 * i, WANDY - 0.15, 1.737 + i * 0.0125), (0, 0, 88 + i * 2))
geraete()

# Richard am linken Tischende, rechter Unterarm auf dem Tisch, Innenseite oben
hocker(-0.50, 0.04)
ARM_W = V((0.120, -0.225, TZ + 0.030))
koerper = dict(sleeves=False, pelvis=(-0.50, 0.04, 0.60), yaw=-90, lean=20, look=(0.06, -0.17, 0.90), tilt=4,
               foot_l=(-0.12, 0.16, 0), foot_r=(-0.18, -0.10, 0), hand_r=ARM_W, elbow_r=(-0.3, -0.6, -0.9), elbow_l=(-0.1, 0.9, -0.3))
E = vorab(richard, **koerper)["elbow_r"]
PD = V((-0.16, 0.12, 1)).normalized()
STICH = E.lerp(ARM_W, 0.64) + V((0, 0.004, 0.034))           # Einstichstelle auf dem Unterarm
P = STICH + PD * (0.17 / 2 + 0.022)
R = puppe(richard, k=1.02, hand_l=P + V((-0.105, 0.035, -0.002)), **koerper,
          rechts=dict(d=V((1, 0.12, 0.03)), pn=V((0, -0.12, 1)), finger=((32, 48, 28, 3), (36, 52, 30, 0), (42, 56, 32, -3), (46, 58, 34, -7))),
          links=dict(spitzen={0: P + PD * 0.026 + V((0.011, 0.007, 0)), 1: P + PD * 0.006 + V((0.012, 0.006, 0)), 2: P - PD * 0.014 + V((0.013, 0.005, 0)), 3: P - PD * 0.032 + V((0.010, 0.010, 0))},
                     daumen_ziel=P + PD * 0.018 + V((-0.006, -0.015, 0)), pn=V((0.1, -1.0, 0.1)), d=V((1, -0.1, 0.10))))
for s in "lr":
    krempel(R, s, (0.17, 0.105, 0.06), 1.02)
pen(P, PD, 0.17, glow=1.8)

# Rekorder, Mikrofon, Aschenbecher
rekorder((0.58, -0.15, TZ), 14)
mikrofon((0.44, 0.10, TZ), (-0.2, 0.0, 1.12), 0.17, kabel=(0.56, 0.02, TZ + 0.03))
GLUT = aschenbecher((0.31, -0.27, TZ), 35)
rauch(GLUT + V((0, 0, 0.004)), 0.62, seed=4)
heft((0.98, -0.16, TZ), -12)

lampe((1.02, 0.24, TZ), (0.62, 0.12, 1.36), (0.02, -0.08, 0.96), energie=38, winkel=125)
area((0.16, -0.12, 0.84), (-0.14, 0.0, 1.22), 1.1, WARM, 0.16)
spot((0.9, 0.9, 2.2), (0.95, 2.1, 1.35), 24, WARM, angle=55, blend=1.0, r=0.1)
area((-1.5, 1.4, 1.9), (-0.4, 0, 1.0), 7, MOND, 0.8)
dunst((0, 1.5, 1.5), (6, 7.9, 3.0), 0.02)

kamera((0.34, -1.95, 1.26), (0.17, 0.1, 1.035), lens=42, fstop=2.8, focus=P)
render("szene_00a", exposure=0.5)
