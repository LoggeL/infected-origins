"""Szene 11: Schock. Die Vorständin liegt steif über dem Tisch, der Vorstand sackt gerade weg, Kessler weicht zurück. Lilith steht ruhig am Tischende."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
raum_szene11(kuehltuer=62)
gaeste_tisch(umgekippt=True)

# Vorständin: nach vorn gefallen, Oberkörper auf dem Metall, Kopf zur Kamera, ein Arm steif über die Kante
tote_vorstaendin()

# Vorstand: Knie geben nach, eine Hand rutscht über den Tisch, die andere am Arm
m = person(vorstand, k=1.04, top=ANZUG, pelvis=(VSTAND_X - 0.06, 0.92, 0.70), yaw=196, lean=30, side=-14, look=(VSTAND_X + 0.12, 0.10, 0.92), tilt=-14,
           foot_l=(VSTAND_X + 0.05, 1.12, 0), foot_r=(VSTAND_X - 0.26, 1.36, 0.05), knee_l=(0.1, -1, 0.1), knee_r=(-0.3, -1, 0),
           hand_l=(VSTAND_X + 0.20, 0.32, 0.93), elbow_l=(0.8, 0.3, 0.3), hand_r=(VSTAND_X + 0.02, 0.44, 1.06), elbow_r=(-0.8, -0.2, -0.3),
           links=dict(d=(0.15, -0.95, -0.05), pn=(0, 0, -1), finger=((20, 40, 25, 8), (20, 44, 26, 2), (24, 46, 28, -4), (28, 48, 30, -10))),
           rechts=dict(d=(0.85, -0.3, -0.1), pn=(0.1, -0.2, -1), finger=((40, 50, 30, 2),) * 4))
hemd_krawatte(m, 1.04, (0.20, 0.03, 0.03))

# Kessler taumelt rückwärts zum Kühlschrank, die Hände abwehrend
k = person(kessler, mantel=False, k=1.03, pelvis=(-0.16, 1.16, 0.94), yaw=190, lean=-13, look=(-0.80, 0.10, 1.0), tilt=6,
           foot_l=(0.10, 1.00, 0), foot_r=(-0.24, 1.44, 0.03),
           hand_l=(0.10, 0.80, 1.38), elbow_l=(0.8, 0.2, -0.6), hand_r=(-0.42, 0.80, 1.30), elbow_r=(-0.8, 0.2, -0.6),
           links=dict(d=(0.10, -0.25, 1), pn=(-0.1, -1, -0.2), finger=((6, 14, 8, 8), (6, 14, 8, 2), (9, 18, 10, -5), (12, 22, 12, -12))),
           rechts=dict(d=(-0.15, -0.35, 1), pn=(0.1, -1, -0.2), finger=((6, 14, 8, 8), (6, 14, 8, 2), (9, 18, 10, -5), (12, 22, 12, -12))))
anzug(k, 1.03)

# Lilith am rechten Tischende, ganz ruhig, die leere Spritze nach unten
weiss = handschuh()
l = person(lilith, kittel=True, k=0.98, pelvis=(0.84, 0.02, 0.93), yaw=98, look=(-0.86, 0.05, 0.98),
           hand_r=(0.80, 0.34, 0.48), elbow_r=(0.6, 0.6, -0.3), hand_l=(0.545, -0.205, 1.10), elbow_l=(0.7, -0.4, -0.8),
           links=dict(skin=weiss, d=(-0.86, -0.12, 0.10), pn=(0.05, 0.75, -0.6), finger=((44, 48, 24, 3), (52, 54, 28, 0), (62, 62, 32, -2), (68, 66, 34, -5)), daumen=((0.55, 0.45, 0.70), (0.90, 0.05, 0.42), (0.95, -0.15, 0.25)), naegel=False),
           rechts=dict(skin=weiss, pn=(-1, 0, 0), naegel=False))
kittelkoerper(l, 0.98)
for s in ("l", "r"):
    stulpe(l, s, 0.98)
H = l["Hl"]
g = (H["finger"][0][3] + H["daumen"][3]) / 2
spritze(g + V((-0.022, -0.012, -0.045)), (-0.42, -0.22, -0.88), 0.0, s=1.7)
tube(g + V((-0.022, -0.012, -0.045)) + V((-0.42, -0.22, -0.88)).normalized() * 0.060, g + V((-0.022, -0.012, -0.045)) + V((-0.42, -0.22, -0.88)).normalized() * 0.071, 0.0115, mat(GREEN, 0.25, emit=1.5))

# Susan drückt sich hinten an die Wand
s = mit_haenden(susan, pelvis=(1.28, 1.72, 0.95), yaw=150, look=(-0.7, 0.2, 1.0), hand_l=(1.32, 1.46, 1.10), hand_r=(1.16, 1.46, 1.12), links=dict(griff="faust", innen=(0, 1, 0)), rechts=dict(griff="faust", innen=(0, 1, 0)))
kittelkoerper(s)

kamera((-0.30, -2.30, 1.48), (-0.32, 0.4, 1.10), lens=31, fstop=3.2, focus=(-0.6, 0.0, 1.0))
render("szene_11b", exposure=0.35)
