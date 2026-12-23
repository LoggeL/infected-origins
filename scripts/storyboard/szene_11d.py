"""Szene 11: Nach dem Schuss. Kessler sitzt tot an den Fliesen, alle sehen Lilith an."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
raum_szene11(kuehltuer=0, licht=22)
gaeste_tisch(umgekippt=True)
tote_vorstaendin()
toter_vorstand()

# Kessler an der Wand zwischen Kühlschrank und Tür, darüber die Spur
X = KESSLER_TOT.x
vor_k = set(bpy.data.objects)
k = mit_haenden(kessler, mantel=False, k=1.03, pelvis=KESSLER_TOT, yaw=184, lean=-7, side=5, look=(X - 0.75, 1.35, 0.42), tilt=10,
                foot_l=(X + 0.22, 1.32, 0), foot_r=(X - 0.10, 1.29, 0), knee_l=(0.4, -0.3, 0.6), knee_r=(-0.3, -0.3, 0.5),
                hand_l=(X + 0.36, 1.86, 0.06), hand_r=(X - 0.34, 1.90, 0.06), elbow_l=(0.8, 0.3, 0.2), elbow_r=(-0.8, 0.3, 0.2),
                links=dict(griff="locker", d=(0.3, -0.9, -0.05), innen=(0, 0, 1)), rechts=dict(griff="locker", d=(-0.3, -0.9, -0.05), innen=(0, 0, 1)))
anzug(k, 1.03)
koerper = [o for o in bpy.data.objects if o not in vor_k]
kopf = [k["haut"][0]]
streifen_auf(kopf, k["head"] - k["hr"] * 0.060 + k["hf"] * 0.040 - k["hu"] * 0.028, (k["hr"] * 0.92 - k["hf"] * 0.40).normalized(), k["hu"] * 0.95 - k["hf"] * 0.35, laenge=0.092, abstand=0.0185, dick=0.0056)
adern(kopf, k["neck"] - k["u"] * 0.03, k["neck"] + k["u"] * 0.10, radius=0.12, n=15, seed=9, dick=0.0027)
W = 2.297
vor = set(bpy.data.objects)
blut((X - 0.02, W, 1.40), 0.115, 5, "xz", 34, BLUTROT)
for o in bpy.data.objects:  # an der Wand matt, sonst spiegelt sich die Lampe darin
    if o not in vor:
        o.data.materials.clear()
        o.data.materials.append(mat((0.20, 0.003, 0.006), 0.5))
wischspur(X, 1.42, 0.62, 0.25)
fleck_auf(koerper, k["chest"] + V((-0.022, -0.1, 0.045)), (0, 1, -0.1), 0.036, 6, 10, 3, color=(0.30, 0.004, 0.008))
lache((X - 0.18, 1.98, 0.001), 0.16, 9, "blut", 8)

# Lilith in der Mitte: links noch der Handschuh, rechts die nackte Hand, aus der das Schwarze weicht
HN = V((0.30, -0.95, 0.05)).normalized()
wl, dl = V((0.62, 1.12, 1.23)), V((0.10, -0.10, 1.0)).normalized()
HY = wl + dl * 0.115 + HN * 0.034
wr = V((0.03, 1.24, 0.50))
haut_r = schwarze_haut(wr + V((0, 0, -0.18)), wr + V((0, 0, -0.03)), von=0.05, bis=0.60)
l = person(lilith, kittel=True, k=0.98, pelvis=(0.30, 1.38, 0.93), yaw=190, look=(1.72, 0.9, 1.66),
           foot_l=(0.44, 1.32, 0), foot_r=(0.16, 1.36, 0),
           hand_l=wl, elbow_l=(0.7, 0.3, -0.9), hand_r=wr,
           links=dict(skin=handschuh(), naegel=False, d=dl, pn=HN, finger=((2, 5, 3, 4), (1, 5, 3, 1), (2, 5, 3, -3), (3, 6, 4, -8)), daumen_ziel=HY - V((0.95, 0.30, 0)).normalized() * 0.050 + HN * 0.012 - V((0, 0, 0.02))),
           rechts=dict(skin=haut_r))
kittelkoerper(l, 0.98)
stulpe(l, "l", 0.98)
adern([l["Hr"]["obj"]], wr + V((0, 0, -0.09)), wr + V((0, 0, 0.02)), radius=0.06, n=8, seed=3, dick=0.0018)
handy_video(HY, HN, dl, glow=0.95, s=1.2, quer=False)
warm = area(HY + HN * 0.05, HY + HN * 0.05 + V((-0.45, 0.25, 0.10)), 1.6, WARM, 0.10)
warm.visible_camera = False

# Daniel mit gesenkter Pistole, Monica hinter ihm, Susan auf der anderen Seite: alle schauen zu ihr
KOPF = l["head"]
g = V((1.56, 1.16, 0.70))
d = mit_haenden(wache, wer="daniel", k=1.05, pelvis=(1.68, 1.42, 0.985), yaw=104, look=KOPF, foot_l=(1.62, 1.24, 0), foot_r=(1.74, 1.58, 0),
                hand_l=g + V((0.012, 0.0, 0.085)), elbow_l=(0.6, -0.5, -0.2), hand_r=(1.60, 1.70, 0.56),
                links=dict(griff="faust", d=(-0.25, -0.15, -1), innen=(-0.2, 1, 0)))
pistole(d["haende"]["l"]["griff"] + V((0, 0, 0.005)), (-0.35, -0.10, -1), up=(-1, 0, 0.3))
mit_haenden(wache, wer="monica", k=0.98, pelvis=(2.22, 1.78, 0.93), yaw=108, look=KOPF, hand_l=(2.02, 1.66, 0.95), hand_r=(2.03, 1.80, 0.92),
            links=dict(griff="faust", innen=(0, 1, 0)), rechts=dict(innen=(0, -1, 0)))
s = mit_haenden(susan, pelvis=(-0.62, 1.30, 0.95), yaw=-94, look=KOPF, hand_l=(-0.36, 1.42, 1.10), hand_r=(-0.35, 1.20, 1.08), elbow_l=(-0.4, 0.6, -0.7), elbow_r=(-0.4, -0.6, -0.7),
                links=dict(griff="greifen", innen=(0, -1, 0)), rechts=dict(griff="greifen", innen=(0, 1, 0)))
kittelkoerper(s)

spot((0.55, -0.5, 2.5), l["chest"] + V((0, 0, 0.1)), 75, (0.78, 0.97, 1.0), angle=24, blend=0.9, r=0.12)
spot((1.5, 0.4, 2.5), (X, 2.2, 0.9), 45, (0.75, 0.96, 1.0), angle=38, blend=0.9, r=0.12)
kamera((0.75, -2.35, 1.35), (0.44, 1.38, 1.06), lens=32, fstop=3.2, focus=l["chest"])
render("szene_11d", exposure=0.35)
