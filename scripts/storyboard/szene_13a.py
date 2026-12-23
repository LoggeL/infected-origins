"""Szene 13: Gefliester Flur bei Nacht. Frank liegt benommen auf der Bank und streckt die Hand aus, Lilith sitzt ihm gegenüber und nimmt sie nicht."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
world((0.10, 0.30, 0.36), 0.04)
flur(kittel=False)   # der Haken ist leer, Lilith trägt den Kittel noch
x_, y_, z_ = HAKEN
box((x_, y_ - 0.006, z_ + 0.05), (0.05, 0.012, 0.11), mat(STEEL, 0.25, 1), bevel=0.004)
path([(x_, y_ - 0.01, z_ + 0.07), (x_, y_ - 0.06, z_ + 0.045), (x_, y_ - 0.085, z_ + 0.06), (x_, y_ - 0.088, z_ + 0.09)], 0.007, mat(STEEL, 0.25, 1))
mat((0.10, 0.20, 0.44), emit=0.55).node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.22
for o in list(bpy.data.objects):  # Bäume vor dem Ausgang weg, dort bleibt nur die blaue Nacht
    if o.name.startswith(("tube", "cyl")) and max((o.matrix_basis @ v.co).x for v in o.data.vertices) > AUSGANG + 0.6:
        bpy.data.objects.remove(o)
WAND = -1.75  # gegenüberliegende Wand
wand((-4.2, WAND - 0.12), (AUSGANG + 0.12, WAND - 0.12))
heizung(0.35, 1.35, WAND + 0.10)
bank(-1.62, 0.05, 0.74)

# Frank liegt auf der rechten Seite, Kopf zur Kamera, der linke Arm hängt weit in den Flur
BH = 0.46
f = mit_haenden(frank, k=1.03, gown=True, barfuss=False, pelvis=(-0.72, 0.76, BH + 0.165), yaw=180, up=(-1, 0, 0.09), look=(-1.35, -1.6, 0.62), tilt=8,
                foot_l=(-0.05, 0.72, BH + 0.13), foot_r=(-0.02, 0.80, BH + 0.05), knee_l=(0.1, -1, 0.05), knee_r=(0.1, -1, -0.05),
                hand_l=(-1.17, 0.23, 0.73), hand_r=(-1.30, 0.50, BH + 0.05), elbow_l=(0.3, 0, -1), elbow_r=(0.2, -1, -0.2),
                links=dict(griff="offen", innen=(-0.25, 0.1, 1.0), d=(-0.05, -1, -0.12)), rechts=dict(griff="locker", innen=(0, 0, -1), d=(-0.8, 0.5, 0)))
blob([(V((-1.42, y, BH + 0.055)), V((-1.42, y + 0.02, BH + 0.055)), 0.055, 0.055) for y in (0.60, 0.68, 0.76, 0.84)], mat((0.50, 0.55, 0.55), 0.95, bump=0.4, scale=60), voxel=0.012)

# Lilith am Boden gegenüber, Knie angezogen, zieht den Ärmel über die schwarze Hand
LX = -1.02
haut = set(bpy.data.objects)
l = mit_haenden(lilith, k=0.98, kittel=True, pelvis=(LX, WAND + 0.17, 0.13), yaw=2, lean=3, look=(-1.25, 0.6, 0.66), tilt=6,
                foot_l=(LX - 0.13, WAND + 0.64, 0), foot_r=(LX + 0.13, WAND + 0.70, 0), knee_l=(-0.15, 0.2, 1), knee_r=(0.15, 0.2, 1),
                hand_l=(LX - 0.16, WAND + 0.56, 0.62), hand_r=(LX + 0.00, WAND + 0.535, 0.70), elbow_l=(-1, 0.1, -0.28), elbow_r=(1, 0.3, 0.1),
                links=dict(griff="locker", innen=(0.1, 0, -1)), rechts=dict(griff="zange", innen=(0.1, 0.5, -1), d=(-0.86, 0.30, -0.42)))
h = l["haende"]["l"]
neu = [o for o in bpy.data.objects if o not in haut and o.name.startswith("blob")]
hand_l = min(neu, key=lambda o: min((v.co - h["spitzen"][1]).length for v in o.data.vertices))
adern([hand_l], h["w"] + h["d"] * 0.03, h["w"] + h["d"] * 0.17, radius=0.07, n=20, seed=3, dick=0.0032)
tube(h["w"] - h["d"] * 0.06, h["w"] + h["d"] * 0.055, 0.036, mat(WHITE, 0.8, bump=0.2, scale=50, var=0.08), 0.042)

# Licht: kalte Röhre in der Mitte, Mond vom Ausgang
neonlampe((-0.9, -0.35, 2.62), 1.2, farbe=(0.55, 0.98, 1.0), staerke=10)
spot((-0.9, -0.3, 2.55), (-1.0, 0.5, 0.6), 150, (0.50, 0.94, 1.0), angle=58, blend=0.9, r=0.25)
spot((-0.9, -0.4, 2.55), (LX, WAND + 0.3, 0.4), 130, (0.45, 0.85, 1.0), angle=46, blend=0.9, r=0.25)
spot((2.7, -0.40, 2.0), (-1.0, -0.40, 0.2), 200, (0.42, 0.60, 1.0), angle=70, blend=0.6, r=0.12)
spot((0.9, -0.3, 2.5), (1.29, 0.9, 1.3), 45, (0.65, 0.92, 1.0), angle=44, blend=0.9, r=0.1)
dunst((-0.6, -0.4, 1.35), (7.0, 2.6, 2.6), 0.025)

kamera((-4.05, -0.42, 1.10), (-1.0, -0.38, 0.755), lens=32.5, fstop=4, focus=(-1.1, 0.2, 0.7))
render("szene_13a", exposure=0.55)
