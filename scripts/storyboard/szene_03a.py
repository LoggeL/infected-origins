"""Szene 3: Im parkenden Auto bei Regen. Kessler hält Richard die Karte hin, hinter der nassen Scheibe steht Eva am hellen Fenster."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_draussen import *  # noqa: F401,F403

reset()
himmel((0.36, 0.42, 0.50), (0.46, 0.51, 0.57), (0.55, 0.58, 0.61), 0.52)
nass = mat((0.10, 0.105, 0.11), 0.12, bump=0.15, scale=3)
box((0, 14, -0.05), (60, 40, 0.1), nass)
SCHEIBE = autocockpit()
tropfen(SCHEIBE, n=1150, laeufer=60, aussen=(0, 1, 0.6))
regen(-7, 7, 2.2, 7.4)

# Das Haus mit Eva am Küchenfenster
HP = (1.38, 8.3, 0.0)
hp = wohnhaus(HP, 0, breite=9.5, hoehe=3.6, fenster=((-0.55, 1.95, 1.5, 1.25, 120), (-3.4, 1.95, 1.3, 1.2, 0), (2.9, 1.95, 1.3, 1.2, 0)), tuer=(1.25, 1.0, 2.1), dachhoehe=2.6)
E = hp(-0.62, 0.55, 0)
eva(pelvis=(E.x, E.y, 1.50), yaw=180, look=(-0.3, 0, 1.3), hand_r=(E.x - 0.40, E.y - 0.16, 2.22), elbow_r=(-0.8, 0, -1), hand_l=(E.x + 0.16, E.y - 0.24, 1.60))
for x, y, s_ in ((-6.5, 12, 1.0), (7.8, 13.5, 1.1)):
    for o in laubbaum(6.5 * s_, seed=int(9 + x)):
        o.location = (x, y, 0)
box((0, 6.5, 0.42), (22, 0.5, 0.84), mat((0.045, 0.075, 0.035), 0.95, bump=1.0, scale=18, var=0.5), bevel=0.12)

# Richard am Steuer, Brief auf dem Lenkrad
RP = V((-0.37, 0.0, 0.52))
LR = lenkrad((-0.37, 0.415, 0.86))
R = puppe(richard, pelvis=RP, yaw=0, lean=-7, twist=-14, look=(0.10, 0.35, 0.98), top=(0.62, 0.66, 0.70),
          foot_l=(-0.46, 0.72, 0.26), foot_r=(-0.28, 0.76, 0.26), hand_l=(-0.545, 0.33, 0.93), hand_r=(-0.215, 0.29, 0.90), elbow_l=(-0.6, -0.4, -0.9), elbow_r=(0.7, -0.4, -0.9))
hand(R, "l", (0.4, 0.6, -0.4), curl=(0.5, 0.7, 0.4), k=1.02)
hand(R, "r", (-0.5, 0.6, -0.3), curl=(0.4, 0.6, 0.4), k=1.02)
B = LR @ Matrix.Translation((0.03, 0.02, 0.026)) @ Matrix.Rotation(math.radians(-5), 4, "Z")
blatt = box((0, 0, 0), (0.21, 0.297, 0.0012), mat((0.84, 0.84, 0.82), 0.85))
blatt.matrix_world = B
for i in range(9):
    z = box((0, 0, 0), (0.15 if i not in (0, 4) else 0.08, 0.0035, 0.0004), mat((0.12, 0.12, 0.13), 0.8))
    z.matrix_world = B @ Matrix.Translation((0 if i not in (0, 4) else -0.035, 0.10 - i * 0.017 - (0.03 if i > 3 else 0), 0.001))

# Kessler dreht sich zu ihm und hält ihm die Karte hin
KP = V((0.37, 0.02, 0.52))
K = puppe(kessler, pelvis=KP, yaw=38, lean=2, look=(-0.40, 0.02, 1.20), foot_l=(0.20, 0.66, 0.26), foot_r=(0.42, 0.72, 0.26),
          hand_l=(0.10, 0.20, 0.95), hand_r=(0.42, 0.42, 0.74), elbow_l=(0.1, 0.3, -1), elbow_r=(0.9, 0.2, -0.5))
hand(K, "l", (0.1, 0.9, -0.2), finger=(-0.9, 0.0, 0.35), curl=(0.35, 0.5, 0.3), daumen=(0.5, 0.8, 0.5), k=1.03)
hand(K, "r", (0, 0, -1), curl=(0.4, 0.5, 0.4), k=1.03)
C = V((-0.03, 0.20, 1.02))
Q = Matrix.Translation(C) @ Matrix.Rotation(math.radians(-8), 4, "Z") @ Matrix.Rotation(math.radians(80), 4, "X")
karte = box((0, 0, 0), (0.105, 0.064, 0.0012), mat((0.88, 0.88, 0.86), 0.6))
karte.matrix_world = Q
t = text("GENETIX", (0, 0, 0), 0.024, mat((0.01, 0.10, 0.06), 0.6), (0, 0, 0))
t.data.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
t.data.size = 0.0195
t.matrix_world = Q @ Matrix.Translation((0, -0.004, 0.0012))
linie = box((0, 0, 0), (0.08, 0.0022, 0.0004), mat((0.05, 0.55, 0.22), 0.5))
linie.matrix_world = Q @ Matrix.Translation((0, -0.013, 0.0012))

area((-1.5, 0.3, 1.5), (-0.2, 0.2, 0.9), 14, (0.80, 0.88, 1.0), 0.8)
area((1.5, 0.2, 1.5), (0.2, 0.2, 0.9), 14, (0.80, 0.88, 1.0), 0.8)
area((0.0, -0.95, 1.36), (0.0, 0.3, 1.0), 2.2, (0.85, 0.90, 1.0), 0.4)
kamera((0.06, -0.86, 1.13), (-0.01, 0.6, 1.075), lens=26, fstop=3.2, focus=C)
render("szene_03a", exposure=0.45)
