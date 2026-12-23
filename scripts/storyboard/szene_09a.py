"""Szene 9: Nora sitzt nachts auf dem Metalltisch, Kesslers Mantel um die Schultern. Susan setzt den Pen, Kessler schließt den Kühlschrank ab."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
schloss = labor_v5(licht=24, glow=2.6, schluessel=True)
nachtlicht(key=0.9, fuell=0.9)

# Nora auf der vorderen Tischkante, der rechte Unterarm liegt frei
P = V((-0.76, -0.13, TISCH_H + 0.115))
n = person(nora, trauer=True, freie_arme=True, k=0.98, pelvis=P, yaw=170, lean=11, look=(-1.12, -0.95, 1.15), tilt=4,
           foot_l=(-0.64, -0.52, 0.20), foot_r=(-0.90, -0.50, 0.22), knee_l=(0.1, -1, 0.3), knee_r=(-0.1, -1, 0.3),
           hand_r=(-1.16, -0.60, 1.10), elbow_r=(-0.5, 0.5, -0.8), hand_l=(-0.56, -0.49, 1.05), elbow_l=(0.6, 0.5, -0.7),
           rechts=dict(pn=(0.15, -0.35, 1)), links=dict(pn=(0, 0, -1)))
umhang(n, 0.98, laenge=0.70, tisch_z=TISCH_H)
w, e = n["hand_r"], n["elbow_r"]
adern(n, w - (e - w).normalized() * 0.05, w + (e - w) * 0.98, radius=0.07, n=12, seed=4, dick=0.0032)
fleck_auf(n["haut"], n["neck"] + n["u"] * 0.050 - n["r"] * 0.012, (-0.25, 1, 0.05), 0.024, 7, 12, 3, lauf_laenge=0.06, color=(0.34, 0.004, 0.008))

# Susan beugt sich über den Arm
g = w + (e - w) * 0.55
s = person(susan, pelvis=(-1.60, -0.50, 0.93), yaw=-88, lean=20, look=g, tilt=0,
           hand_r=g + V((-0.125, -0.075, 0.190)), elbow_r=(-0.4, -0.8, -0.5), hand_l=w + V((-0.10, 0.02, -0.045)), elbow_l=(-0.4, 0.6, -0.7),
           rechts=dict(d=(0.85, 0.40, -0.15), pn=(0.1, 0.55, -0.8), finger=((46, 46, 22, 3), (52, 52, 26, 0), (60, 62, 30, -2), (66, 66, 34, -5)), daumen=((0.55, 0.45, 0.70), (0.90, 0.05, 0.42), (0.95, -0.15, 0.25))),
           links=dict(d=(1, 0.05, 0.05), pn=(0, 0.1, 1)))
kittelkoerper(s)
H = s["Hr"]
griff = (H["finger"][0][3] + H["daumen"][3]) / 2
nadel = g + V((0, -0.01, 0.040))
a = (griff - nadel).normalized()
pen(nadel + a * 0.120, a, 0.180, glow=2.6)

# Kessler am Kühlschrank, den Schlüssel im Schloss, Blick über die Schulter
k = mit_haenden(kessler, mantel=False, k=1.03, pelvis=(-0.66, 1.26, 0.98), yaw=-62, look=(-0.95, -0.6, 1.30),
                hand_r=schloss + V((-0.108, -0.050, 0.010)), elbow_r=(-0.2, -0.7, -0.8), hand_l=(-0.52, 1.60, 0.70),
                rechts=dict(griff="zange", d=(0.95, 0.35, -0.12), innen=(-0.35, 0.9, -0.2)))
anzug(k, 1.03)
schluesselbund(schloss + V((0.0, -0.045, -0.016)), 1.6)
dunst((0, 0, 1.35), (5.9, 4.5, 2.6), 0.018)

kamera((0.15, -2.95, 1.36), (-0.52, 0.2, 1.20), lens=37, fstop=2.8, focus=(-0.95, -0.35, 1.2))
render("szene_09a", exposure=0.35)
