"""Szene 14: Im Kleinbus. Lilith auf dem Beifahrersitz, das umgedrehte Handy im Schoß, Daniel am Steuer, Monica dahinter. Alle schauen hoch zum Haus."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_draussen import *  # noqa: F401,F403

reset()
himmel((0.006, 0.012, 0.034), (0.014, 0.026, 0.065), (0.03, 0.05, 0.10), 0.7)
box((0, 0, -0.05), (40, 40, 0.1), nasser_asphalt())
SCHEIBE = bus_cockpit()
tropfen(SCHEIBE, n=230, gross=(0.002, 0.006), laeufer=12, aussen=(0, 0.83, 0.56))
HAUS_OBEN = V((-6.0, 6.0, 5.6))

# Lilith
LP = V((0.42, 0.0, 0.80))
L = puppe(lilith, hair="dutt_tief", pelvis=LP, yaw=8, lean=-6, twist=6, look=HAUS_OBEN, tilt=0,
          foot_l=(0.34, 0.66, 0.42), foot_r=(0.52, 0.66, 0.42), hand_l=(0.30, 0.30, 0.965), hand_r=(0.57, 0.24, 0.965), elbow_l=(-0.8, -0.3, -0.8), elbow_r=(0.8, -0.3, -0.8))
hand(L, "l", (0, 0, -1), curl=(0.30, 0.40, 0.3), k=0.98)
hand(L, "r", (-0.3, 0, -1), curl=(0.30, 0.45, 0.3), k=0.98)
H = V((0.42, 0.365, 0.955))
handy(H, rot=(-84, 0, 14), glow=9)
hr = box(H - V((0, 0, 0.006)), (0.082, 0.158, 0.003), mat((0.45, 0.68, 1.0), 0.4, emit=16), (6, 0, 14), bevel=0.001)
point(H + V((-0.02, 0.10, 0.03)), 0.16, (0.5, 0.72, 1.0), 0.03)

# Daniel am Steuer
LR = lenkrad((-0.42, 0.42, 1.08), neigung=48, r=0.20)
D = puppe(lambda **k: wache("daniel", **k), pelvis=(-0.42, -0.02, 0.80), yaw=0, lean=-4, look=HAUS_OBEN,
          foot_l=(-0.54, 0.66, 0.42), foot_r=(-0.32, 0.70, 0.42), hand_l=(-0.60, 0.36, 1.12), hand_r=(-0.25, 0.34, 1.10), elbow_l=(-0.7, -0.2, -0.9), elbow_r=(0.7, -0.2, -0.9))
hand(D, "l", (0.5, 0.5, -0.5), curl=(0.7, 0.9, 0.6), k=1.05)
hand(D, "r", (-0.5, 0.5, -0.5), curl=(0.7, 0.9, 0.6), k=1.05)

# Monica dahinter in der Mitte, vorgebeugt
M = puppe(lambda **k: wache("monica", **k), pelvis=(0.03, -0.86, 0.80), yaw=0, lean=16, look=HAUS_OBEN,
          foot_l=(-0.10, -0.30, 0.42), foot_r=(0.16, -0.30, 0.42), hand_l=(-0.20, -0.42, 1.20), hand_r=(0.24, -0.42, 1.20))
hand(M, "l", (0, 0, -1), curl=(0.4, 0.6, 0.4), k=0.98)
hand(M, "r", (0, 0, -1), curl=(0.4, 0.6, 0.4), k=0.98)

# Daniels Pistole liegt auf dem Armaturenbrett
pistole((-0.535, 0.715, 1.094), (1, 0.12, 0), up=(-0.12, 1, 0), s=1.15)
spot((-0.9, 1.5, 1.75), (-0.44, 0.72, 1.09), 16, (0.68, 0.84, 1.0), angle=16, blend=0.8, r=0.05)

# Kaltes Straßenlicht von schräg oben, dazu blaue Kante von hinten
spot((-3.2, 5.6, 3.1), (0.0, -0.1, 1.60), 900, (0.68, 0.84, 1.0), angle=13, blend=0.9, r=0.15)
area((2.2, -0.2, 1.9), (0.3, -0.1, 1.3), 16, (0.35, 0.52, 1.0), 0.7)
area((-2.2, -0.4, 1.9), (-0.3, -0.1, 1.3), 16, (0.35, 0.52, 1.0), 0.7)
point((0.0, -1.7, 1.75), 3.0, (0.40, 0.58, 1.0), 0.1)
for x, y, w_ in ((-6.6, -8, 200), (6.6, -8, 160)):
    wohnhaus((x, y, 0), w_, breite=7.5, hoehe=4.2, putz=(0.30, 0.31, 0.33), fenster=tuple((q, z, 1.1, 1.2, 0) for q in (-2.2, 0.0, 2.2) for z in (1.35, 3.1)))
dunst((0, -14, 3), (50, 24, 6.2), 0.012, (0.72, 0.84, 1.0))
spot((0.5, -4.5, 5.0), (0.5, -9.0, 0.5), 900, (0.6, 0.8, 1.0), angle=130, blend=0.8, r=0.2)
kamera((0.10, 3.05, 1.80), (0.02, 0.0, 1.205), lens=44, fstop=4, focus=(0.3, 0.1, 1.4))
render("szene_14a", exposure=0.65)
