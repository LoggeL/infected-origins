"""Szene 6: Nacht im Schlafzimmer. Eva legt Richards Hand auf die Spritze mit der 0,8. Er kann sie nicht ansehen."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_kueche import *  # noqa: F401,F403
from set_fliesen import saum

reset()
world((0.04, 0.05, 0.10), 0.10)
schlafzimmer(fenster_glow=(0.10, 0.17, 0.36), fenster_staerke=0.5)
N = NACHTTISCH
tischlampe((N[0] - 0.13, N[1] + 0.12, N[2]), energie=20)

# Eva aufrecht an den Kissen, die rechte Hand auf seiner Hand
S = V((-0.875, -0.285, N[2] + 0.018))  # Spritze
Rw = V((-0.585, -0.165, 0.640))       # Handgelenk Richard
Ew = V((-0.705, -0.115, 0.690))       # Handgelenk Eva
kissen((-1.045, 0.42, 0.82), (0.74, 0.56, 0.19), rot=(74, 0, 90), seed=1)
kissen((-0.945, 0.40, 0.74), (0.66, 0.46, 0.17), rot=(60, 0, 87), seed=3)
ej = ohne_hand(eva, "r", pelvis=(-0.66, 0.33, 0.63), yaw=-92, lean=-22, side=2, look=(-0.30, -0.10, 1.10), tilt=0,
               hand_r=Ew, hand_l=(-0.36, 0.52, 0.70), elbow_r=(0.2, -0.3, -0.9), elbow_l=(-0.1, 0.8, -0.5),
               foot_l=(0.16, 0.62, 0.49), foot_r=(0.16, 0.44, 0.49), knee_l=(0, 0, 1), knee_r=(0, 0, 1))
print("DBG Eva", (ej["hand_r"] - Ew).length)
KL, KR = ej["knee_l"], ej["knee_r"]
bett(koerper=(((-0.62, 0.43, 0.60), KL, 0.115), (KL, (0.18, 0.62, 0.60), 0.10), ((-0.62, 0.26, 0.60), KR, 0.115), (KR, (0.18, 0.44, 0.60), 0.10)), von=-0.58)

# Richard auf der Bettkante, Kopf gesenkt
rj = ohne_hand(richard, "r", pelvis=(-0.10, 0.06, 0.65), yaw=154, lean=33, look=(-0.34, -0.52, 0.10), tilt=4,
               hand_r=Rw, hand_l=(-0.10, -0.36, 0.68), elbow_r=(0.2, 0.5, -0.6), elbow_l=(0.8, 0.2, -0.4),
               foot_l=(-0.02, -0.46, 0), foot_r=(-0.24, -0.46, 0))
print("DBG Richard", (rj["hand_r"] - Rw).length)
saum(rj, (0.17, 0.105, 0.06), 1.02)
hand_fein(rj["hand_r"], (-0.88, -0.42, -0.16), (0, 0, -1), "r", beuge=(0.16, 0.28, 0.22), daumen=(0.5, 0.2), s=1.02, arm_richtung=rj["elbow_r"] - rj["hand_r"])
hand_fein(ej["hand_r"], (0.55, -0.74, -0.24), (-0.1, 0, -1), "r", beuge=(0.18, 0.32, 0.25), daumen=(0.6, 0.25), skin=SKIN_PALE, s=0.96, arm_richtung=ej["elbow_r"] - ej["hand_r"])

spritze(S, (-1, 0, 0), fuellung=0.85, s=1.75, glow=1.4)
etikett(S + V((0, -0.014, 0.013)), "0,8", b=0.088, h=0.050, groesse=0.050)
glas((-1.09, -0.36, N[2]), 0.030, 0.10, 0.4)
eimer((-0.52, -0.24, 0), h=0.29, farbe=(0.20, 0.34, 0.50))

# Licht: nur die Nachttischlampe, dazu ein blauer Hauch vom Fenster
spot((-0.5, -1.5, 1.9), S + V((0.08, 0.04, 0)), 9, WARM, angle=22, blend=1.0, r=0.1)
area((1.5, -0.6, 2.2), (-0.1, 0.1, 0.9), 9, (0.40, 0.52, 1.0), 0.8)
area((-0.2, -2.7, 1.9), (-0.4, 0.0, 0.8), 5, WARM, 1.0)
dunst((0.5, -0.4, 1.3), (4.2, 4.6, 2.5), 0.014)
kamera((-0.16, -2.66, 1.08), (-0.44, -0.1, 0.768), lens=32, fstop=2.8, focus=(-0.6, -0.1, 0.8))
render("szene_06a", exposure=0.55)
