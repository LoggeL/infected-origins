"""Szene 1: Montagabend. Blut für Eva. Nora klebt Klara das Pflaster auf, Frank ist schlecht, Eva sieht zu. Unten im Keller brennt Licht."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_kueche import *  # noqa: F401,F403
from set_fliesen import saum

reset()
world((0.05, 0.06, 0.10), 0.10)
raum(fenster_glow=(0.10, 0.17, 0.36), fenster_staerke=0.6, flur="zu", keller="licht", notiz=False, magnet=False, sessel_pos=None,
     stuehle=((0.44, 0.44, 180), (1.06, 0.46, 176), (1.75, -0.18, 110)))
haengelampe(TISCH, z=1.60, energie=150)

# Klara sitzt hinter dem Tisch, der rechte Arm liegt ausgestreckt zu Nora
k = klara(pelvis=(0.44, 0.38, 0.55), yaw=170, lean=8, look=(1.15, -0.10, 1.30), tilt=-5, sleeves=False, necklace=False,
          hand_r=(0.00, -0.04, 0.795), hand_l=(0.62, -0.06, 0.79), elbow_r=(-0.3, 0.5, -0.6), elbow_l=(0.7, 0.3, -0.5),
          foot_l=(0.56, 0.02, 0), foot_r=(0.34, 0.0, 0))
pflaster(k["elbow_r"].lerp(k["hand_r"], 0.10), k["elbow_r"].lerp(k["hand_r"], 0.42), r=0.041)

# Nora steht am linken Tischende und beugt sich über den Arm
m = k["elbow_r"].lerp(k["hand_r"], 0.26)
n = nora(pelvis=(-0.52, -0.10, 0.90), yaw=-80, lean=36, look=m + V((0.02, 0, 0.02)),
     hand_l=m + V((-0.075, 0.060, 0.085)), hand_r=m + V((-0.055, -0.095, 0.075)), elbow_l=(-0.4, 0.7, -0.1), elbow_r=(-0.4, -0.7, -0.1),
     foot_l=(-0.36, 0.06, 0), foot_r=(-0.62, -0.20, 0))
saum(n, (0.36, 0.47, 0.56), 0.98)

# Frank sitzt daneben, blass, das Brot in der Hand
BLASS = (0.66, 0.53, 0.46)
f = frank(pelvis=(1.06, 0.42, 0.56), yaw=184, lean=9, look=(0.62, -0.42, 0.72), tilt=6, skin=BLASS,
          hand_r=(0.90, -0.02, 1.00), hand_l=(1.22, -0.02, 0.795), elbow_r=(-0.5, -0.2, -0.9), elbow_l=(0.8, 0.3, -0.5),
          foot_l=(1.18, 0.04, 0), foot_r=(0.98, 0.0, 0))
brotscheibe(f["hand_r"] + V((0.03, -0.05, 0.085)), normale=(0.15, -1, 0.35), oben=(0.2, 0, 1), s=1.15)

# Eva am rechten Tischende
e = eva(pelvis=(1.70, -0.20, 0.55), yaw=112, lean=5, look=(0.55, -0.55, 1.12), tilt=4,
        hand_l=(1.26, -0.52, 0.79), hand_r=(1.20, -0.24, 0.79), elbow_l=(0.5, -0.5, -0.7), elbow_r=(0.2, 0.7, -0.6),
        foot_l=(1.34, -0.42, 0), foot_r=(1.32, -0.18, 0))
N, u_, f_, r_ = e["neck"], e["u"], e["f"], e["r"]
perlenkette([N + r_ * math.cos(w) * 0.078 + f_ * (math.sin(w) * 0.080 + 0.022 * (0.5 + 0.5 * math.sin(w))) - u_ * (0.004 + 0.062 * (0.5 + 0.5 * math.sin(w)) ** 1.5) for w in [2 * math.pi * i / 60 for i in range(61)]], r=0.0088)

# Tisch: zwei volle Beutel, Teller mit Broten, Tasse
blutbeutel((0.36, -0.46, 0.75), yaw=-64, s=1.15)
blutbeutel((0.70, -0.50, 0.75), yaw=-104, s=1.15)
h = mat((0.75, 0.72, 0.65), 0.25)
cyl((0.98, -0.30, 0.754), 0.085, 0.008, h, r2=0.105)
brotscheibe((0.97, -0.31, 0.768), oben=(0.4, 1, 0), s=1.1, biss=False)
tasse((1.24, -0.58, 0.75))

# Licht: Hängelampe führt, warmer Keil aus dem Keller, blauer Hauch vom Fenster
area((-0.6, -3.6, 2.4), (0.6, 0.0, 0.9), 24, WARM, 1.4)
spot((2.70, 1.52, 1.5), (2.30, 0.2, 0.0), 70, (1.0, 0.55, 0.25), angle=60, blend=0.6, r=0.06)
spot((-2.2, -1.9, 1.5), (-0.25, -0.1, 1.25), 34, WARM, angle=26, blend=1.0, r=0.2)
area((2.9, -3.4, 2.0), (1.6, -0.2, 0.9), 12, (0.45, 0.55, 1.0), 1.0)
dunst((0.3, -0.8, 1.3), (7, 4.6, 2.6), 0.015)

kamera((0.72, -4.20, 1.30), (0.86, 0.1, 0.98), lens=38, fstop=2.8, focus=(0.7, 0.1, 1.0))
render("szene_01a", exposure=0.55)
