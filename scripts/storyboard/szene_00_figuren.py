"""Aufstellung aller Rollen: Kleidung, Haare und Größen auf einen Blick."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kit
from kit import *  # noqa: F401,F403

kit.W, kit.H = 1912, 520  # flacher Streifen

reset()
world((0.05, 0.07, 0.1), 0.35)
g = mat((0.05, 0.055, 0.06), 0.55, bump=0.05)
box((0, 0, -0.02), (34, 14, 0.04), g)
P = 0.95


def steh(fn, x, yaw=180, z=0.0, hoehe=0.62, l=(0.27, -0.03), r=(-0.27, -0.03), look=None, **kw):
    """Locker stehende Figur, Hände neben dem Körper."""
    return fn(pelvis=(x, 0.03, P + z), yaw=yaw, look=look or (x * 0.7, -3, 1.5), hand_l=(x + l[0], l[1], hoehe), hand_r=(x + r[0], r[1], hoehe), **kw)


# von links: Eva im Sessel, Richard, Nora, Frank, Klara | Lilith | Kessler, Vorständin, Vorstand, Susan, Lia, Daniel, Monica
sessel((-4.75, 0.05, 0), yaw=165)
eva(pelvis=(-4.75, 0.03, 0.50), yaw=165, lean=-6, look=(-3.4, -3, 1.0), foot_l=(-4.58, -0.5, 0), foot_r=(-4.82, -0.52, 0), hand_l=(-4.40, -0.22, 0.66), hand_r=(-5.13, -0.2, 0.66))
steh(richard, -3.95, 176, 0.02, look=(-4.6, -1.2, 1.1))
nora(pelvis=(-3.20, 0, P - 0.01), yaw=184, look=(-3.6, -2.4, 1.5), hand_l=(-3.32, -0.24, 1.0), hand_r=(-3.10, -0.24, 0.98))
steh(frank, -2.45, 178, 0.02, look=(-3.1, -1.0, 1.55))
klara(pelvis=(-1.72, 0, P - 0.03), yaw=184, look=(-1.4, -2, 1.5), hand_l=(-1.47, -0.12, 0.62), hand_r=(-1.90, -0.12, 0.95))
j = lilith(kittel=True, pelvis=(-0.55, -0.25, P - 0.01), yaw=180, look=(-0.4, -4, 1.5), hand_l=(-0.27, -0.30, 0.62), hand_r=(-0.83, -0.30, 0.62))
steh(kessler, 0.62, 184, 0.03)
steh(vorstaendin, 1.36, 180, -0.04, 0.60)
steh(vorstand, 2.12, 178, 0.03)
susan(pelvis=(2.92, 0, P), yaw=186, look=(2.4, -3, 1.5), hand_l=(3.0, -0.26, 1.08), hand_r=(2.70, -0.28, 1.12))
lia(pelvis=(3.62, 0.05, P - 0.03), yaw=178, look=(3.0, -3, 1.3), hand_l=(3.68, -0.22, 0.95), hand_r=(3.54, -0.22, 0.95))
wache("daniel", pelvis=(4.40, 0.0, P + 0.03), yaw=192, look=(3.3, -3, 1.6), hand_l=(4.68, -0.05, 0.66), hand_r=(4.14, -0.10, 0.66))
wache("monica", pelvis=(5.15, 0.08, P - 0.01), yaw=196, look=(4.3, -1.0, 1.65), hand_l=(5.38, -0.05, 0.6), hand_r=(4.90, -0.05, 0.6))
pen((2.66, -0.36, 1.20), (0.1, 0, 1))
area((-5.5, -4.5, 4.2), (-1.5, 0, 1.0), 560, (1.0, 0.86, 0.72), 2.0)
area((3.5, -5.0, 4.2), (1.5, 0, 1.0), 260, (0.75, 0.86, 1.0), 2.0)
area((6.5, 2.6, 3.4), (1.5, 0, 1.1), 620, (0.5, 0.72, 1.0), 1.2)
area((-6.5, 2.8, 3.2), (-1.5, 0, 1.1), 480, (0.5, 0.72, 1.0), 1.2)
dunst((0, 0, 3), (28, 20, 7), 0.006)
kamera((0.18, -9.2, 1.25), (0.18, 0, 0.93), lens=28.5, fstop=8)
render("figuren", exposure=0.3)
