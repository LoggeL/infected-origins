"""Szene 14: Klaras Straße bei Nacht. Zwei Wachen steigen aus dem Bus, oben schließt Klara das einzige helle Fenster."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_draussen import *  # noqa: F401,F403

reset()
himmel((0.005, 0.010, 0.030), (0.012, 0.024, 0.060), (0.030, 0.052, 0.10), 0.8, V((0.6, 0.7, 0.5)), (0.08, 0.14, 0.28), 0.5, 5, sterne=6)
YH = 7.8
strasse(YH)
FX, FZ, FB, FH = -0.9, 3.35, 1.35, 1.30
hp = wohnhaus((3.6, YH, 0), 0, breite=8.4, hoehe=4.7, putz=(0.42, 0.42, 0.42), dachhoehe=2.6, tuer=(0.6, 1.0, 2.1),
              fenster=((FX, FZ, FB, FH, 90), (-3.0, FZ, 1.1, 1.2, 0), (1.2, FZ, 1.1, 1.2, 0), (3.1, FZ, 1.1, 1.2, 0), (-3.0, 1.35, 1.1, 1.2, 0), (-1.0, 1.35, 1.1, 1.2, 0), (2.7, 1.35, 1.3, 1.2, 0)))
kl, kr = fensterfluegel(hp, FX, FZ, FB, FH, 50)
for x, w_ in ((-7.2, (0.30, 0.30, 0.31)), (14.0, (0.36, 0.33, 0.30))):
    wohnhaus((x, YH + 1.0, 0), 0, breite=8.0, hoehe=4.4, putz=w_, dachhoehe=2.4, fenster=tuple((q, z, 1.1, 1.2, 0) for q in (-2.6, 0.0, 2.6) for z in (1.35, 3.2)))

# Klara zieht beide Fensterflügel zu, die Perlenkette glänzt
K0 = hp(FX, 0.90, 3.02)
K = puppe(klara, pelvis=K0, yaw=180, lean=5, look=(1.6, 3.0, 1.0), hand_l=kr + V((0.02, 0.05, -0.02)), hand_r=kl + V((-0.02, 0.05, -0.02)),
          elbow_l=(1, 0, -0.7), elbow_r=(-1, 0, -0.7), foot_l=(K0.x + 0.1, K0.y, K0.z - 0.9), foot_r=(K0.x - 0.1, K0.y, K0.z - 0.9))
for s, n in (("l", (-1, 0, 0)), ("r", (1, 0, 0))):
    hand(K, s, n, curl=(0.6, 0.8, 0.5), k=0.96, skin=SKIN_PALE)
for i in range(24):
    w = 2 * math.pi * i / 24
    fr = 0.5 + 0.5 * math.sin(w)
    ball(K["neck"] - K["u"] * 0.055 * fr + K["r"] * math.cos(w) * 0.075 + K["f"] * (math.sin(w) * 0.078 + 0.034 * fr), 0.0115, mat((0.95, 0.92, 0.85), 0.2, emit=0.8))
point(hp(FX - 0.35, 0.45, FZ + 0.60), 9, (1.0, 0.76, 0.46), 0.08)

# Bus vorn links, Schiebetür offen
BP, BY = (-1.80, 3.15, 0), -4
kleinbus(BP, yaw=BY, tuer_offen=True, ruecklicht=2.2, color=(0.30, 0.32, 0.34))
bus_seite(BP, BY)
i = lokal(BP, BY)
for sx in (-1, 1):
    point(i(sx * 0.84, -3.05, 0.95), 16, (1.0, 0.03, 0.02), 0.06)

# Daniel ist schon draußen und geht auf das Haus zu
D0 = V((0.42, 1.65, 0))
q = lokal(D0, -20)
D = puppe(lambda **k: wache("daniel", **k), pelvis=(D0.x, D0.y, 0.965), yaw=-20, lean=6, look=(FX + 3.6, YH, 3.2),
          foot_l=q(-0.10, 0.34, 0.0), foot_r=q(0.10, -0.34, 0.05), hand_l=q(-0.30, -0.12, 0.72), hand_r=q(0.30, 0.20, 0.74))
hand(D, "l", q(1, 0, 0) - D0, curl=(0.8, 0.9, 0.6), k=1.05)
hand(D, "r", D0 - q(1, 0, 0), curl=(0.8, 0.9, 0.6), k=1.05)
# Monica tritt gerade von der Kante
M0 = i(1.18, 0.02)
e = lokal((M0.x, M0.y, 0), -80)
M = puppe(lambda **k: wache("monica", **k), pelvis=(M0.x, M0.y, 1.04), yaw=-72, lean=10, look=D0 + V((0.6, 2, 1.7)),
          foot_l=e(-0.10, 0.30, 0.0), foot_r=e(0.10, -0.22, 0.43), hand_l=e(-0.34, 0.12, 0.86), hand_r=i(0.98, 0.42, 1.34), elbow_r=(0, 0.6, -0.8))
hand(M, "l", (0, 0, -1), curl=(0.6, 0.8, 0.5), k=0.98)
hand(M, "r", (0, 1, 0), curl=(0.7, 0.9, 0.6), k=0.98)

laterne((11.5, 4.0, 0), 1100, arm=(-0.9, 0, 0))
spot((5.5, 5.0, 7.5), (0.0, 2.4, 0.6), 1700, (0.42, 0.58, 1.0), angle=46, blend=0.7, r=0.25)
area((1.6, -2.8, 3.2), (0.0, 2.8, 0.8), 30, (0.45, 0.60, 1.0), 1.6).visible_glossy = False
dunst((0, 6, 3), (60, 34, 6.2), 0.012, (0.72, 0.84, 1.0))
KAM = V((0.72, -1.55, 0.32))
kamera(KAM, KAM + V((-0.10, 5.0, 0.80)), lens=22, fstop=5.6, focus=(0.3, 4.2, 1.0))
render("szene_14b", exposure=1.1)
