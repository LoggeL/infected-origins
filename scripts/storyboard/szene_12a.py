"""Szene 12: Hof am Waldrand. Frank kniet im Kies, Daniel hält ihm die Pistole an den Kopf, Lilith will es verhindern."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_draussen import *  # noqa: F401,F403

reset()
himmel((0.004, 0.009, 0.028), (0.010, 0.022, 0.055), (0.030, 0.055, 0.11), 0.8, V((0.5, 0.8, 0.45)), (0.08, 0.14, 0.28), 0.6, 5, sterne=6)
hof(ausfahrt=6.0)
kieselsteine(-3.8, 4.6, -3.6, 3.0, 50000, (0.006, 0.018))
kieselsteine(-7.0, 10.0, 2.6, 11.0, 48000, (0.010, 0.022), seed=6)

# Bus schräg hinten links: Scheinwerfer auf die Gruppe, offene Schiebetür zur Kamera
BP, BY = (-2.15, 5.1, 0), -134
kleinbus(BP, yaw=BY, tuer_offen=True, scheinwerfer=22)
bus_seite(BP, BY)
i = lokal(BP, BY)
bus_scheinwerfer(BP, BY, 420, winkel=95)
box(i(0.05, -0.5, 1.90), (0.7, 0.25, 0.02), mat((1.0, 0.85, 0.62), emit=14), (0, 0, BY))
area(i(0.05, -0.4, 1.86), i(0.2, -0.3, 0.4), 30, (1.0, 0.82, 0.58), 0.6)

# Frank kniet
FY = -118
F = lokal((0.05, 0, 0), FY)
r_ = lambda p, x, y, z=0: p(x, y, z) - p(0, 0, 0)
f, re = r_(F, 0, 1), r_(F, 1, 0)
kf = dict(pelvis=F(0, 0, 0.50), yaw=FY, lean=4, look=(1.6, -0.1, 1.35), foot_l=F(-0.12, -0.42, -0.02), foot_r=F(0.12, -0.42, -0.02),
          knee_l=f + V((0, 0, -1.2)) - re * 0.15, knee_r=f + V((0, 0, -1.2)) + re * 0.15,
          hand_l=F(-0.40, 0.20, 1.08), hand_r=F(0.42, 0.12, 1.05), elbow_l=-re * 0.5 - f * 0.1 + V((0, 0, -1)), elbow_r=re * 0.5 - f * 0.1 + V((0, 0, -1)))
FR = puppe(frank, **kf)
for s in "lr":
    hand(FR, s, f, curl=(0.10, 0.22, 0.18), spreiz=0.6, daumen=(0.85, 0.5, 0.15), k=1.03)

# Daniel steht hinter ihm, Mündung am Hinterkopf
kopf = FR["head"]
d = (f * 0.95 + re * 0.10 + V((0, 0, -0.26))).normalized()
muend = kopf - d * 0.128 + V((0, 0, 0.02))
w = pistole_in_hand(muend, d, -re, k=1.05)
DP = w - f * 0.44 - re * 0.175
DA = puppe(lambda **k: wache("daniel", **k), pelvis=(DP.x, DP.y, 0.98), yaw=FY, lean=3, twist=-4, look=kopf, hand_r=w, elbow_r=re * 0.5 + V((0, 0, -1)),
           hand_l=(DP + f * 0.10 - re * 0.30).to_tuple()[:2] + (0.72,), elbow_l=-f - re * 0.3,
           foot_l=(DP + f * 0.16 - re * 0.14).to_tuple()[:2] + (0,), foot_r=(DP - f * 0.16 + re * 0.13).to_tuple()[:2] + (0,))
g = hand(DA, "r", -re, finger=d, curl=(0.95, 1.1, 0.7), daumen=(0.25, 1.0, 0.45), k=1.05)
hand(DA, "l", re, curl=(0.8, 0.9, 0.6), k=1.05)
pistole(g, d)

# Lilith: Nicht!
LP = V((1.60, 0.30, 0))
L = puppe(lilith, kittel=True, pelvis=(LP.x, LP.y, 0.925), yaw=84, lean=12, look=(DP.x, DP.y, 1.5),
          hand_l=(LP.x - 0.66, LP.y - 0.22, 1.36), hand_r=(LP.x - 0.24, LP.y + 0.34, 1.10), elbow_l=(0.2, -0.5, -1), elbow_r=(0.6, 0.6, -0.8),
          foot_l=(LP.x - 0.17, LP.y - 0.12, 0), foot_r=(LP.x + 0.24, LP.y + 0.12, 0.02))
hand(L, "l", (-0.55, 0, -0.8), finger=(-0.85, 0.05, 0.45), curl=(0.06, 0.14, 0.12), spreiz=0.7, daumen=(0.9, 0.45, 0.1), k=0.98)
hand(L, "r", (-0.5, 0, -0.8), curl=(0.2, 0.35, 0.25), spreiz=0.5, k=0.98)
kittel_neu(L, wind=(-0.05, 0.0, 0.0), offen=0.16, weite=1.7)

# Monica an der offenen Tür
MP = i(1.50, 0.45)
M = puppe(lambda **k: wache("monica", **k), pelvis=(MP.x, MP.y, 0.94), yaw=-150, look=(0.0, 0.0, 1.2),
          hand_l=(MP.x + 0.20, MP.y - 0.12, 1.0), hand_r=(MP.x + 0.08, MP.y - 0.20, 0.98), elbow_l=(0.6, 0.6, -0.3), elbow_r=(-0.6, 0.2, -0.3))
hand(M, "l", (-0.6, 0.6, 0.4), curl=(0.5, 0.6, 0.4), k=0.98)
hand(M, "r", (-0.6, 0.6, 0.4), curl=(0.5, 0.6, 0.4), k=0.98)

# Fahrrad und Handy im Kies
fahrrad_liegend((-1.72, -0.62, 0.02), yaw=76, color=(0.10, 0.34, 0.38))
handy((0.80, -0.62, 0.035), rot=(118, 0, 20), glow=2.2)
point((0.78, -0.70, 0.17), 2.2, (0.5, 0.7, 1.0), 0.04)

area((3.6, 6.5, 5.0), (0.4, 0, 1.0), 260, (0.40, 0.56, 1.0), 2.5)
area((-2.6, -4.4, 3.4), (0.3, 0.2, 0.9), 120, (0.55, 0.70, 1.0), 2.0)
dunst((0, 8, 2.6), (40, 30, 5.4), 0.020, (0.75, 0.85, 1.0))
KAM, ZIEL = V((-0.75, -4.75, 0.98)), V((-0.02, 0.4, 0.88))
kamera(KAM, ZIEL, lens=32, fstop=3.2, focus=kopf)
render("szene_12a", exposure=0.68)
