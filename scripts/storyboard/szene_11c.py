"""Szene 11: Kessler hämmert an den verschlossenen Kühlschrank, vier schwarze Streifen auf der Wange. Lilith hält den Schlüssel in der schwarzen Hand."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
raum_szene11(kuehltuer=0, licht=20)
gaeste_tisch(umgekippt=True)
KAM = V((0.30, -0.62, 1.34))

# Kessler am Glas: die linke Faust schlägt zu, die rechte Hand liegt flach auf der Scheibe, das Gesicht dreht er zu Lilith
k = person(kessler, mantel=False, k=1.03, pelvis=(0.27, 1.24, 0.94), yaw=34, twist=22, lean=10, look=(-0.75, 0.93, 1.44), tilt=-4,
           foot_l=(0.10, 1.12, 0), foot_r=(0.44, 1.30, 0),
           hand_l=(-0.105, 1.545, 1.555), elbow_l=(-0.4, -0.6, -0.8), hand_r=(0.33, 1.60, 1.50), elbow_r=(0.9, -0.2, -0.5),
           links=dict(d=(-0.10, 0.52, 0.85), pn=(0.25, 0.85, -0.5), finger=((78, 88, 45, 0), (80, 90, 45, 0), (82, 92, 45, 0), (84, 92, 45, 0)), daumen=((0.70, 0.35, 0.60), (0.55, -0.45, 0.70), (0.10, -0.90, 0.40))),
           rechts=dict(d=(0.0, 0.15, 1), pn=(0, 1, 0)))
anzug(k, 1.03)
kopf = [k["haut"][0]]
wange = k["head"] - k["hr"] * 0.060 * 1.03 + k["hf"] * 0.040 - k["hu"] * 0.028
blick = (k["hr"] * 0.92 - k["hf"] * 0.40).normalized()
streifen_auf(kopf, wange, blick, k["hu"] * 0.95 - k["hf"] * 0.35, laenge=0.092, abstand=0.0185, dick=0.0056)
adern(kopf, k["neck"] - k["u"] * 0.03, k["neck"] + k["u"] * 0.10, radius=0.12, n=15, seed=9, dick=0.0027)

# Lilith vorn, halb von hinten. Er sieht den Schlüssel nicht, wir schon
wr, dr = V((0.075, 0.455, 1.275)), V((0.70, -0.60, -0.30)).normalized()
schwarz = schwarze_haut(wr + dr * 0.135, wr - dr * 0.070, von=0.16, bis=0.62, rauschen=0.30)
l = person(lilith, kittel=True, k=0.98, pelvis=(-0.27, 0.66, 0.93), yaw=-34, look=(0.20, 1.30, 1.56),
           hand_r=wr, elbow_r=(-0.1, 0.5, -1.0), hand_l=(-0.56, 0.72, 0.50),
           rechts=dict(skin=schwarz, d=dr, pn=(-0.55, -0.15, -0.8), finger=((30, 62, 34, 3), (34, 66, 36, 0), (44, 70, 38, -3), (52, 72, 40, -6)), daumen=((0.62, 0.60, 0.42), (0.90, 0.25, 0.42), (0.95, 0.05, 0.35)), voxel=0.0016, naegel=False),
           links=dict(skin=handschuh(), naegel=False))
kittelkoerper(l, 0.98)
stulpe(l, "l", 0.98)
H = l["Hr"]
adern([H["obj"]], wr + dr * 0.09, wr - dr * 0.05, radius=0.06, n=13, seed=3, dick=0.0024)
adern_hand(H, n=2, dick=0.0013)
ring = (H["finger"][0][1] + H["finger"][0][2]) / 2
schluesselbund(ring + V((0, 0, -0.020)), 1.35)

# Daniel im Hintergrund, die Pistole auf Kessler
ziel = V((0.27, 1.24, 1.40))
g = V((0.98, 1.60, 1.41))
d = mit_haenden(wache, wer="daniel", k=1.05, pelvis=(1.44, 1.84, 0.985), yaw=118, look=ziel,
                hand_r=g + V((0.085, 0.045, -0.02)), elbow_r=(0.2, 0.5, -0.8), hand_l=g + V((0.075, -0.045, -0.045)), elbow_l=(0.3, -0.6, -0.7),
                rechts=dict(griff="greifen", d=(-0.95, -0.30, 0.05), innen=(0.2, -0.9, 0)), links=dict(griff="greifen", d=(-0.9, 0.35, 0.15), innen=(0.2, 0.9, 0)))
pistole(g + V((-0.005, 0, 0)), ziel - g)

spot((0.55, -0.9, 2.35), wr + V((0, 0, -0.03)), 16, (0.80, 0.97, 1.0), angle=22, blend=0.9, r=0.10)
spot((-0.9, -0.1, 2.3), k["head"], 40, (0.70, 0.96, 1.0), angle=20, blend=0.9, r=0.10)
kamera(KAM, (0.36, 1.4, 1.288), lens=27, fstop=4, focus=(0.10, 0.70, 1.2))
render("szene_11c", exposure=0.35)
