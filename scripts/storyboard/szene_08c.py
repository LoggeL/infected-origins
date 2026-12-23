"""Szene 8, Keller, danach: Nora hält ihren toten Vater im Arm. Auf ihrem Unterarm erscheint der schwarze Abdruck seiner Hand."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_keller import *  # noqa: F401,F403

reset()
world((0.02, 0.028, 0.045), 0.16)
keller(tuerlicht=KALT, staerke=1.0)
werktisch()

Y = -0.90
R = standregal((3.17, Y, 0), 90, breite=1.5, tiefe=0.32, bretter=(0.10, 0.50, 0.90, 1.30, 1.70, 2.06), h=2.10, kipp=2.5)

# Richard liegt schräg über ihrem Schoß, der Kopf an ihrer Schulter
AX = V((0.67, 0.26, 0.60)).normalized()
rk = dict(top=HEMD, sleeves=False, pelvis=(2.15, -1.24, 0.15), yaw=math.degrees(math.atan2(AX.x, -AX.y)), up=AX, look=(1.9, -1.9, 1.6), tilt=-18,
          foot_l=(1.42, -1.72, 0.06), foot_r=(1.36, -1.38, 0.06), knee_l=(0, -0.4, 1), knee_r=(0, 0.2, 1))
r = puppe(richard, k=1.02, hand_l=(2.02, -1.66, 0.035), hand_r=(2.13, -0.93, 0.30), elbow_l=(0.3, -0.8, -0.2), elbow_r=(0, 1, -0.2), **rk,
          links=dict(naegel=False, d=V((-0.8, -0.35, -0.05)), pn=V((0.05, -0.1, 1)), finger=((26, 40, 24, 4), (30, 44, 26, 0), (34, 48, 28, -3), (38, 52, 30, -7))),
          rechts=dict(naegel=False, pn=V((-0.3, 0.2, -1))))
for s in "lr":
    krempel(r, s, HEMD, 1.02)
    schwarz_werden(r["haut_" + s][0], r["hand_" + s].lerp(r["elbow_" + s], -0.1), r["elbow_" + s])
    adern({"haut": r["haut_" + s]}, r["hand_" + s].lerp(r["elbow_" + s], 0.2), r["elbow_" + s], n=10, seed=3, dick=0.0030)
adern({"haut": r["haut_kopf"]}, r["neck"] - r["u"] * 0.02, r["head"] + r["hu"] * 0.04, radius=0.13, n=15, seed=5, dick=0.0030)
BRUST = r["pelvis"] + r["u"] * 0.36 + r["f"] * 0.11

# Nora sitzt am Regal und hält ihn
nk = dict(trauer=True, pelvis=(2.84, -0.86, 0.12), yaw=112, lean=15, look=r["head"] + V((-0.05, -0.05, 0)), tilt=-6,
          foot_l=(2.02, -0.72, 0.0), foot_r=(2.10, -0.48, 0.0), knee_l=(0, 0.2, 1), knee_r=(0, 0.2, 1))
HL = BRUST + V((0.02, -0.02, 0.045))
n = puppe(nora, k=0.98, hand_l=HL, hand_r=r["head"] + V((0.03, 0.135, 0.055)), elbow_l=(0.1, -1.0, 0.35), elbow_r=(-0.5, 0.7, -0.5), **nk,
          links=dict(pn=-r["f"], finger=((8, 16, 10, 6), (8, 16, 10, 1), (10, 20, 12, -4), (12, 24, 14, -10)), daumen=D_OFFEN),
          rechts=dict(d=V((-0.75, -0.45, 0.25)), pn=V((0.0, -0.75, -0.6)), finger=((20, 30, 20, 4), (22, 32, 20, 0), (26, 36, 20, -4), (30, 40, 22, -8))))
print("Abstand Hand", (n["hand_l"] - HL).length, n["elbow_l"], n["hand_l"])
KAM = V((1.30, -2.45, 2.12))
krempel(n, "l", (0.013, 0.013, 0.016), 0.98, weg=0.02)
handabdruck(n["haut_l"], n["elbow_l"], n["hand_l"], KAM - n["hand_l"], weg=0.50, s=0.88, dreh=-52, seite=1)

# Scherben, Kassetten, Tasse, leere Spritze, wenig Blut
weg = lambda p: not (1.35 < p.x < 2.75 and -1.62 < p.y < -0.45) and (p - V((2.755, -1.385, 0))).length > 0.11
SP = mat((0.62, 0.78, 0.80), 0.06, alpha=0.75)
scherben((2.45, -1.55, 0), 0.75, 70, SP, seed=4, groesse=(0.010, 0.045), frei=weg)
scherben((1.9, -0.75, 0), 0.5, 26, SP, seed=6, groesse=(0.010, 0.04), frei=weg)
for x, y, rot, w1, h in ((2.78, -1.62, (80, 0, 20), 120, False), (2.90, -1.50, (95, 10, 100), 80, True), (2.66, -1.74, (90, -10, 200), 70, False), (2.92, -1.70, (85, 0, 300), 60, False)):
    tassenscherbe((x, y, 0.022), rot, 0, w1, 0, 0.07, h, mat(TASSE_GELB, 0.22), seed=int(x * 100))
for x, y, a in ((3.00, -1.50, 30), (2.00, -0.62, 80), (3.02, -1.88, 110), (1.25, -1.05, 60), (1.55, -0.72, 10), (2.28, -1.80, 75)):
    bau(kassette_fein, pos=(x, y, 0.001), rot=(0, 0, a))
bau(einmachglas, (0, 0, 0), 0.042, 0.13, (0.06, 0.36, 0.14), 0.6, pos=(1.22, -1.36, 0.044), rot=(90, 0, 70))
spritze((2.50, -1.84, 0.012), (0.8, -0.35, 0), 0.0, s=1.3)
blut((2.755, -1.385, 0.001), 0.070, seed=3, spritzer=16)
for x, z, c in ((-0.66, 0.913, (0.24, 0.09, 0.02)), (0.50, 0.513, (0.06, 0.36, 0.14)), (-0.55, 0.113, (0.06, 0.14, 0.24))):
    einmachglas(R(x, -0.02, z), 0.042, 0.13, c, 0.7)

# Sein Handy ist herausgerutscht und leuchtet neben ihm am Boden
HP = V((2.885, -1.265, 0.0055))
handy(HP, (90, 0, 28), glow=0.8)
mat((0.35, 0.55, 0.9), 0.3, emit=0.8).node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)   # nur leuchten, sonst brennt es weiß aus
point(HP + V((-0.03, -0.02, 0.11)), 0.40, (0.45, 0.65, 1.0), 0.04).visible_glossy = False

# Licht: warme Lampe vom Tisch, kalte Röhre schwach
spot((1.35, -0.45, 1.65), (2.45, -1.10, 0.45), 85, WARM, angle=62, blend=0.9, r=0.07)
area((2.9, -2.6, 2.1), (2.5, -1.0, 0.5), 10, KALT, 0.6).visible_glossy = False   # sonst spiegelt sie sich weiß im Blut
spot((2.75, 0.45, 2.2), n["head"], 60, KALT, angle=30, blend=1.0, r=0.1)
dunst((0.5, 0.0, 1.3), (5.6, 5.6, 2.6), 0.012)
kamera(KAM, (2.48, -1.08, 0.48), lens=41, fstop=4, focus=n["hand_l"], roll=0)
render("szene_08c", exposure=0.5)
