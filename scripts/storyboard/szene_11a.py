"""Szene 11: Der gedeckte Tisch. Kessler zeigt den Gästen das Video von Eva. Vorn zieht Nora eine Spritze auf, bis nichts mehr hineinpasst."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
raum_szene11(kuehltuer=62)
gaeste_tisch()

HANDY, HN = V((-0.30, 0.62, 1.34)), V((-0.62, -0.78, 0.06))
handy_video(HANDY, HN, glow=1.0, s=1.35)

# Kessler zwischen den Gästen und dem Kühlschrank, das Handy in der ausgestreckten Hand
k = person(kessler, mantel=False, k=1.03, pelvis=(0.10, 0.84, 0.98), yaw=100, look=(-0.75, 0.66, 1.45),
           hand_l=(-0.115, 0.525, 1.295), elbow_l=(0.5, -0.4, -0.8), hand_r=(-0.02, 1.16, 0.62),
           links=dict(d=(-0.93, 0.22, 0.25), pn=(0.25, 0.95, 0.1), finger=((34, 30, 14, 3), (36, 32, 16, 0), (38, 34, 18, -2), (40, 36, 20, -5)), daumen=((0.55, 0.60, 0.55), (0.90, 0.20, 0.35), (0.98, 0.05, 0.15))))
anzug(k, 1.03)

# Die Gäste schauen auf das Video
v = mit_haenden(vorstaendin, k=0.94, skin=SKIN_PALE, pelvis=(-0.74, 0.70, 0.89), yaw=-118, lean=7, look=HANDY + V((0, 0, 0.02)), tilt=5,
                hand_l=(-0.50, 0.62, 1.03), hand_r=(-0.52, 0.52, 1.00), elbow_l=(0.2, 0.6, -0.8), elbow_r=(-0.4, -0.5, -0.8),
                links=dict(griff="greifen", innen=(-0.2, -1, 0)), rechts=dict(griff="greifen", innen=(0, 1, 0)))
kittelkoerper(v, 0.94, (0.42, 0.29, 0.17))
kopftuch(v, 0.94)
m = mit_haenden(vorstand, k=1.04, top=ANZUG, pelvis=(-1.18, 0.80, 0.985), yaw=-112, lean=8, look=HANDY + V((0, 0, 0.05)),
                hand_r=(-0.98, 0.40, 1.16), elbow_r=(-0.5, -0.4, -0.8), hand_l=(-0.98, 1.05, 0.64),
                rechts=dict(griff="glas", d=(0.75, 0.10, 0.35), innen=(0.1, 0.9, 0)))
hemd_krawatte(m, 1.04, (0.20, 0.03, 0.03))
gl = m["haende"]["r"]["griff"]
sektglas(gl + V((0.012, 0.016, -0.075)), 0.8)

# Nora ganz vorn: Kittel, Dutt, weiße Handschuhe, die Spritze senkrecht im Licht
S, z0, sp = V((0.40, -0.38, 0)), 1.415, 1.4
weiss = handschuh()
C1, C2 = V((S.x, S.y, z0 + 0.150)), V((S.x, S.y, z0 - 0.158))
dr, pr = V((-0.98, -0.12, 0.12)).normalized(), V((0.10, -1, 0.05))
dl, pl = V((-0.93, 0.18, 0.30)).normalized(), V((0.16, 1, -0.10))
n = person(lilith, kittel=True, k=0.98, pelvis=(0.76, -0.20, 0.93), yaw=52, look=HANDY + V((0, 0, 0.12)), tilt=0,
           hand_r=C1 - dr * 0.083 - pr.normalized() * 0.034, elbow_r=(0.5, 0.6, -0.9), hand_l=C2 - dl * 0.088 - pl.normalized() * 0.030, elbow_l=(0.3, -0.7, -0.9),
           rechts=dict(skin=weiss, d=dr, pn=pr, zylinder=(C1, (0, 0, 1), 0.0215), daumen_ziel=C1 + V((0.010, -0.024, 0.040)), naegel=False),
           links=dict(skin=weiss, d=dl, pn=pl, zylinder=(C2, (0, 0, 1), 0.010), daumen_ziel=C2 + V((0.004, 0.014, 0.020)), naegel=False))
kittelkoerper(n, 0.98)
for s in ("l", "r"):
    stulpe(n, s, 0.98)
spritze((S.x, S.y, z0), (0, 0, 1), 1.0, glow=1.5, s=sp)
for i in range(11):  # Striche auf dem Zylinder
    tube((S.x - 0.0060, S.y - 0.0113, z0 - 0.052 + i * 0.0104), (S.x + (0.0062 if i % 5 == 0 else 0.0), S.y - 0.0113, z0 - 0.052 + i * 0.0104), 0.0005, mat((0.02, 0.03, 0.03), 0.6))
flaeschchen((S.x, S.y, z0 + 0.060 * sp + 0.112), (0, 0, -1), 0.55, glow=1.2, s=1.35)

# Der Bildschirm wirft warmes Licht auf die Gesichter
a = area(HANDY + HN * 0.03, V((-0.86, 0.66, 1.52)), 1.5, WARM, 0.12)
a.visible_camera = False
spot((0.05, -1.5, 2.3), (S.x, S.y, 1.42), 22, (0.80, 0.97, 1.0), angle=26, blend=0.8, r=0.12)

kamera((0.35, -1.22, 1.46), (0.235, -0.13, 1.385), lens=24.5, fstop=3.5, focus=(S.x, S.y, z0))
render("szene_11a", exposure=0.35)
