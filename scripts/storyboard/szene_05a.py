"""Szene 5: Labor bei Nacht. Richard schreibt zwei Namen auf ein leeres Blatt, Kessler lehnt daneben und schaut zu."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
labor_v5(licht=20)
nachtlicht(key=1.0)
HEMD = (0.62, 0.66, 0.70)

# Das Blatt liegt mitten auf dem leeren Tisch
B = V((-0.50, -0.02, TISCH_H + 0.0015))
box(B, (0.21, 0.297, 0.0016), mat((0.86, 0.87, 0.86), 0.8), (0, 0, 6))

# Richard hinter dem Tisch, schwer auf die linke Hand gestützt
r = person(richard, k=1.02, top=HEMD, pelvis=(-0.52, 0.72, 0.93), yaw=180, lean=40, look=B + V((0.02, -0.02, 0)),
           foot_l=(-0.36, 0.86, 0), foot_r=(-0.68, 0.98, 0),
           hand_r=(-0.545, 0.085, 0.965), elbow_r=(-0.9, 0.5, 0.1), hand_l=(-0.25, 0.13, 0.925), elbow_l=(0.8, 0.4, 0.2),
           rechts=dict(d=(0.35, -0.75, -0.42), pn=(0.75, 0.25, -0.55), finger=((46, 40, 18, 4), (54, 48, 22, 0), (64, 62, 30, -2), (70, 68, 34, -5)), daumen=((0.55, 0.45, 0.70), (0.90, 0.05, 0.42), (0.95, -0.15, 0.25))),
           links=dict(d=(0.10, -0.95, -0.12), pn=(0, 0, -1), finger=((4, 10, 6, 8), (4, 10, 6, 2), (6, 12, 6, -5), (8, 14, 8, -12))))
saum(r, HEMD, 1.02)
H = r["Hr"]
spitze = B + V((-0.005, -0.045, 0.002))
griff = (H["finger"][0][3] + H["daumen"][3]) / 2
a = (griff - spitze).normalized()
tube(spitze + a * 0.004, spitze + a * 0.135, 0.0042, mat((0.012, 0.014, 0.03), 0.3))
tube(spitze, spitze + a * 0.008, 0.001, mat(STEEL, 0.2, 1), 0.0036)
hemd(r, HEMD, 1.02)
hustenblut(r, r["chest"] + r["f"] * 0.10 + V((-0.01, 0, 0.02)), (0, 1, 0.25), 0.052, 5)

# Kessler lehnt mit dem Hintern an der Tischkante, beide Hände locker auf dem Metall, und liest mit
k = mit_haenden(kessler, k=1.03, top=ANZUG, pelvis=(0.36, -0.425, 0.90), yaw=152, lean=-7, twist=14, look=B + V((0.05, 0.10, 0.05)), tilt=-4,
                foot_l=(0.32, -0.86, 0), foot_r=(0.08, -0.78, 0),
                hand_l=(0.645, -0.215, 0.955), hand_r=(0.02, -0.20, 0.925), elbow_l=(0.7, 0.2, -0.1), elbow_r=(-0.6, 0.5, 0.1),
                links=dict(griff="locker", d=(-0.1, 0.8, -0.35), innen=(0, 0, -1)), rechts=dict(griff="flach", d=(-0.55, 0.75, -0.12), innen=(0, 0, -1)))
hemd_krawatte(k, 1.03)

# Susan sortiert hinten Pens auf der Anrichte
s = mit_haenden(susan, pelvis=(-1.36, 1.38, 0.95), yaw=-42, look=(-0.55, 0.9, 1.35),
                hand_l=(-1.08, 1.74, 1.06), hand_r=(-0.92, 1.56, 1.08), links=dict(griff="zange", innen=(0.6, 0, -0.4)), rechts=dict(griff="zange", innen=(-0.6, 0.3, -0.5)))
kittelkoerper(s)
schachtel_offen((-0.82, 1.92, 0.906), 0, glow=1.6)
pen((-0.90, 1.66, 1.10), (0.2, 0.1, 1), 0.15, 1.8)
dunst((0, 0, 1.35), (5.9, 4.5, 2.6), 0.018)

kamera((-0.22, -2.42, 1.42), (-0.17, 0.4, 1.195), lens=33, fstop=2.8, focus=(-0.5, 0.2, 1.1))
render("szene_05a", exposure=0.35)
