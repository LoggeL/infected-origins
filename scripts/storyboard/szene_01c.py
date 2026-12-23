"""Szene 1, Flur: Frank nimmt Nora in den Arm, länger als geplant. Eva sieht es vom Küchentisch aus."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_kueche import *  # noqa: F401,F403
from set_fliesen import saum

reset()
world((0.04, 0.06, 0.12), 0.10)
raum(fenster_glow=(0.10, 0.17, 0.36), fenster_staerke=0.5, flur="haustuer", keller="zu", notiz=False, magnet=False, sessel_pos=None,
     tisch_pos=(-1.32, 0.10), stuehle=((-2.02, -0.44, 0),))

# Umarmung im Flur: Nora halb von hinten, Franks Gesicht über ihrer Schulter, seine Hände auf ihrem Rücken
f = frank(pelvis=(-2.115, 2.70, 0.985), yaw=130, lean=7, side=-7, look=(-2.62, 1.75, 1.05), tilt=-8, coat=(0.10, 0.115, 0.16), coat_len=0.21,
          hand_l=(-2.365, 2.345, 1.17), hand_r=(-2.475, 2.50, 1.33), elbow_l=(0.7, -1.0, -0.1), elbow_r=(-1.0, 0.5, 0.2),
          foot_l=(-2.03, 2.62, 0), foot_r=(-2.20, 2.80, 0))
n = nora(pelvis=(-2.325, 2.52, 0.925), yaw=-50, lean=5, side=-6, look=(-1.90, 3.4, 1.50), tilt=-10,
         hand_r=(-1.98, 2.73, 1.10), hand_l=(-2.12, 2.86, 1.16), elbow_r=(0.6, -1.0, -0.6), elbow_l=(-0.6, 0.8, -0.8),
         foot_l=(-2.40, 2.62, 0), foot_r=(-2.27, 2.42, 0))
saum(n, (0.36, 0.47, 0.56), 0.98)

# Eva vorn am Tisch, dunkel und unscharf, Gesicht zur Tür
e = eva(pelvis=(-2.02, -0.40, 0.55), yaw=2, lean=3, look=(-2.20, 2.4, 1.40), tilt=0,
        hand_l=(-1.98, 0.02, 0.80), hand_r=(-1.72, -0.02, 0.79), elbow_l=(-0.7, -0.2, -0.6), elbow_r=(0.6, -0.4, -0.6),
        foot_l=(-2.12, 0.0, 0), foot_r=(-1.92, 0.0, 0))
tasse((-1.62, 0.12, 0.75))

# Licht: warme Flurlampe über den beiden, Mondblau von draußen, die Küche fast dunkel
ball((-2.75, 2.30, 2.50), 0.09, mat((1.0, 0.76, 0.46), emit=6))
point((-2.65, 2.20, 2.25), 30, WARM, r=0.09)
spot((-0.9, 7.0, 2.6), (-2.1, 2.7, 1.2), 420, MOND, angle=26, blend=0.6, r=0.2)
spot((-2.25, 2.0, 2.0), (-1.95, -0.4, 1.05), 90, WARM, angle=40, blend=0.8, r=0.1)
area((0.9, -0.4, 2.3), (-1.2, 0.8, 0.8), 5, WARM, 0.5)
dunst((-1.0, 0.6, 1.3), (6, 6.0, 2.6), 0.014)
kamera((-2.78, -2.10, 1.34), (-1.86, 1.5, 1.27), lens=42, fstop=2.0, focus=(-2.3, 2.6, 1.4))
render("szene_01c", exposure=0.5)
