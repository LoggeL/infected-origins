"""Szene 7: Morgen. Nora steht in der Schlafzimmertür, die Brötchentüte rutscht ihr aus der Hand. Vorn hängt Evas Hand aus dem Bett."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_kueche import *  # noqa: F401,F403
from set_fliesen import saum

reset()
world((0.55, 0.66, 0.95), 0.22)
schlafzimmer(fenster_glow=(0.75, 0.82, 0.95), fenster_staerke=1.6, tuer="offen", vorn=True, nachttisch=False)
bett(koerper=(((-0.7, 0.40, 0.60), (0.55, 0.45, 0.57), 0.10),), von=-0.95, ueberhang=0.24)

# Evas Hand hängt über die Bettkante, ganz nah und unscharf
G = V((-0.02, -0.135, 0.385))
hand_fein(G, (0.16, -0.10, -1), (0.35, 1.0, 0.1), "r", beuge=(0.30, 0.38, 0.28), daumen=(0.35, 0.30), skin=SKIN_PALE, s=0.96,
          aermel=(0.30, 0.17, 0.20), arm_laenge=0.36, arm_richtung=(-0.42, 0.62, 0.62))

# Die leere Spritze auf den Dielen
spritze((0.70, -0.44, 0.0195), (0.35, -0.94, 0), 0.05, "0,8", glow=0.5, s=2.1, blick=(-0.78, -0.52, 0.235))

# Nora im Türrahmen, erstarrt
n = ohne_hand(nora, "lr", pelvis=(2.96, -0.76, 0.93), yaw=88, lean=2, look=(0.1, -0.05, 0.55), tilt=3,
              hand_r=(2.60, -0.49, 1.00), hand_l=(2.80, -0.98, 1.20), elbow_r=(0.5, 0.6, -0.8), elbow_l=(0.5, -0.5, -0.8),
              foot_l=(2.92, -0.87, 0), foot_r=(2.86, -0.64, 0))
saum(n, (0.36, 0.47, 0.56), 0.98)
hand_fein(n["hand_r"], (-0.92, 0.10, 0.10), (0.1, -0.3, -1), "r", beuge=(0.10, 0.18, 0.15), daumen=(0.9, 0.1), spreiz=0.18, s=0.98, arm_richtung=n["elbow_r"] - n["hand_r"])
hand_fein(n["hand_l"], (-0.30, 0.55, 0.75), (1, 0.3, 0.2), "l", beuge=(0.3, 0.4, 0.3), daumen=(0.5, 0.3), s=0.98, arm_richtung=n["elbow_l"] - n["hand_l"])

# Tüte im Fall, Brötchen in der Luft und auf dem Boden
papiertuete((2.44, -0.20, 0.66), achse=(-0.35, -0.55, -0.35), dreh=20, h=0.28, b=0.21, t=0.12, farbe=(0.72, 0.54, 0.33))
broetchen((2.28, -0.50, 0.33), yaw=62, kipp=-75, s=1.2)
broetchen((2.10, -0.38, 0.040), yaw=110, kipp=-48, s=1.2)
broetchen((1.72, -0.72, 0.040), yaw=74, kipp=-52, s=1.2)
broetchen((2.35, -0.90, 0.040), yaw=98, kipp=-60, s=1.2)

# Licht: tiefe Morgensonne durch das Fenster rechts hinter der Kamera, helle Haustür hinter Nora
sun((1.63, 2.01, -0.68), 26.0, (1.0, 0.74, 0.45), 0.7)
spot((4.9, -0.95, 2.2), (0.9, -0.5, 0.0), 260, (1.0, 0.82, 0.58), angle=46, blend=0.5, r=0.08)
spot((1.0, -2.3, 1.7), (0.70, -0.44, 0.0), 26, (1.0, 0.76, 0.48), angle=20, blend=0.7, r=0.03)
area((0.2, -1.9, 2.1), (0.1, -0.1, 0.3), 13, (0.70, 0.82, 1.0), 1.0)
spot((1.0, -1.6, 0.9), (2.35, -0.45, 0.35), 30, (1.0, 0.86, 0.70), angle=42, blend=1.0, r=0.3)
dunst((1.9, -0.4, 1.28), (6.2, 4.5, 2.5), 0.022, (1.0, 0.94, 0.86))
kamera((-0.78, -0.52, 0.235), (1.2, -0.36, 0.45), lens=24.5, fstop=5.0, focus=(2.6, -0.7, 0.9))
render("szene_07a", exposure=0.4)
