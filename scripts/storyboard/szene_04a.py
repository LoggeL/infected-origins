"""Szene 4: Der einzige sonnige Moment. Eva dreht sich unter Richards Arm durch die Küche, Nora filmt."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_kueche import *  # noqa: F401,F403
from set_fliesen import saum

reset()
world((0.80, 0.84, 0.95), 0.42)
raum(fenster_glow=(1.0, 0.93, 0.80), fenster_staerke=5.0, keller="zu", notiz=False, magnet=False, sessel_pos=None, pfanne=True,
     tisch_pos=(2.85, -0.30), stuehle=((2.30, -0.98, 150),))
haengelampe((2.85, -0.30), z=1.95, an=False)
h = mat((0.75, 0.72, 0.65), 0.25)
cyl((2.52, -0.42, 0.754), 0.085, 0.008, h, r2=0.105)
brotscheibe((2.52, -0.42, 0.768), oben=(0.4, 1, 0), s=1.1, biss=False)
tasse((2.78, -0.52, 0.75))

# Eva dreht sich unter dem erhobenen Arm, Kopf im Nacken, ein Fuß in der Luft
H = V((0.86, -0.02, 1.75))
e = eva(pelvis=(0.56, -0.05, 0.90), yaw=206, lean=-5, side=-6, look=(0.75, -1.3, 1.85), tilt=-10,
        hand_l=H, hand_r=(0.08, -0.36, 1.13), elbow_l=(0.2, -0.3, 0.6), elbow_r=(-0.3, 0.2, -0.9),
        shoes=(0.42, 0.10, 0.08), foot_l=(0.62, -0.08, 0), foot_r=(0.34, 0.26, 0.12), knee_r=(-0.3, -0.9, 0.2))
saum(e, (0.30, 0.17, 0.20), 0.94)
r = richard(pelvis=(1.32, 0.02, 0.965), yaw=112, lean=4, side=4, look=(0.62, -0.12, 1.45), tilt=4,
            hand_r=H + V((0.045, 0.02, 0.02)), hand_l=(1.60, -0.42, 1.08), elbow_r=(0.2, 0.3, -1.0), elbow_l=(0.7, 0.3, -0.7),
            foot_l=(1.42, -0.10, 0), foot_r=(1.16, 0.16, 0))
saum(r, (0.17, 0.105, 0.06), 1.02)

# Nora links am Kühlschrank, hält das Handy mit beiden Händen hoch
P = V((-0.60, -1.02, 1.46))
n = ohne_hand(nora, "lr", pelvis=(-1.04, -1.26, 0.93), yaw=-62, lean=2, look=P + V((0.6, 0.35, -0.05)),
              hand_r=P + V((-0.085, -0.105, -0.085)), hand_l=P + V((-0.135, 0.050, -0.075)), elbow_r=(0.2, -0.6, -1.0), elbow_l=(-0.2, 0.8, -1.0),
              foot_l=(-1.06, -1.12, 0), foot_r=(-0.98, -1.40, 0))
saum(n, (0.36, 0.47, 0.56), 0.98)
handy(P, rot=(0, 90, 150), glow=1.6)
hand_fein(n["hand_r"], (0.55, 0.35, 0.75), (0.2, 0.9, 0.0), "r", beuge=(0.5, 0.7, 0.5), daumen=(0.6, 0.3), s=0.98, arm_richtung=n["elbow_r"] - n["hand_r"])
hand_fein(n["hand_l"], (0.75, 0.10, 0.65), (0.3, -0.9, 0.0), "l", beuge=(0.5, 0.7, 0.5), daumen=(0.6, 0.3), s=0.98, arm_richtung=n["elbow_l"] - n["hand_l"])

# Licht: Morgensonne durchs Fenster, viel weiches Himmelslicht von vorn
sun((-0.24, -1, -0.93), 70.0, (1.0, 0.78, 0.48), 0.7)
g = area((1.15, 1.42, 1.62), (0.75, -1.0, 0.9), 30, (1.0, 0.80, 0.52), 0.9)  # Gegenlicht aus dem Fenster
g.visible_camera = False
g = area((0.65, -0.2, 0.04), (0.65, -0.2, 2.0), 10, (1.0, 0.74, 0.42), 1.0)  # Widerschein vom sonnigen Boden
g.visible_camera = False
area((0.2, -4.6, 2.4), (0.4, -0.2, 0.9), 85, (1.0, 0.93, 0.85), 2.4)
dunst((0.3, -0.8, 1.3), (7, 4.6, 2.6), 0.018, (1.0, 0.93, 0.84))
kamera((-0.10, -4.35, 1.46), (0.28, 0.1, 0.93), lens=31, fstop=4, focus=(0.9, -0.1, 1.2))
render("szene_04a", exposure=0.85)
