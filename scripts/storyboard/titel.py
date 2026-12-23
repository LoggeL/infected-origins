"""Titelbild: Lilith im weißen Kittel sieht auf ihre schwarz geäderte Hand mit Kesslers Schlüsselbund. Links bleibt Platz für die Überschrift."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
world((0.10, 0.30, 0.36), 0.03)
wand((-4.0, 1.5), (3.2, 1.5), h=2.9, fliesen_h=2.9)
box((0, 0, -0.02), (9, 6, 0.04), fliesen("xy", (0.24, 0.27, 0.27), 0.30, 0.18, (0.09, 0.10, 0.10)))

l = mit_haenden(lilith, k=0.98, kittel=True, sleeves=False, freie_arme=True, pelvis=(0.80, 0.45, 0.93), yaw=112, lean=2, look=(0.34, 0.10, 1.10), tilt=0,
                hand_l=(0.40, 0.14, 1.19), hand_r=(0.72, 0.68, 0.62), elbow_l=(0.5, -0.3, -1), elbow_r=(0.5, 0.3, -0.5),
                links=dict(griff="locker", d=(-0.42, 0.0, 0.90), innen=(0.75, 0.55, 0.35)), rechts=dict(griff="locker"))
kittelrock(l, 0.98)
h = l["haende"]["l"]
ua = (l["hand_l"] - l["elbow_l"]).normalized()
adern(l, l["hand_l"] - ua * 0.20, l["hand_l"] + ua * 0.02, 0.07, 1.0, n=13, seed=5)
adern(l, l["hand_l"] - ua * 0.01, l["hand_l"] + V((-0.42, 0.0, 0.90)).normalized() * 0.19, 0.075, 1.0, n=14, seed=9, dick=0.0018)

spot((1.9, -1.9, 2.5), (0.6, 0.3, 1.25), 150, (0.75, 0.92, 1.0), angle=26, blend=0.8, r=0.12)
spot((-0.9, 1.1, 2.6), (0.75, 0.5, 1.45), 170, (0.30, 0.85, 0.95), angle=34, blend=0.8, r=0.15)
area((0.05, -0.35, 0.75), (0.45, 0.15, 1.2), 1.6, (0.20, 1.0, 0.45), 0.2)
area((-3.0, 0.4, 2.4), (-2.4, 1.5, 1.2), 8, (0.25, 0.75, 0.85), 0.8)
dunst((0, 0, 1.4), (7.6, 2.9, 2.8), 0.025)
kamera((0.05, -2.0, 1.30), (0.10, 0.5, 1.33), lens=42, fstop=2.4, focus=l["hand_l"])
render("titel", exposure=0.35)
