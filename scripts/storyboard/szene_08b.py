"""Szene 8, Keller: Richard drückt Nora gegen das Regal, den Unterarm im Ärmel quer vor ihr, die schwarze Hand um ihren Unterarm. Hinter ihm holt sie mit der Spritze aus."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import set_keller
from set_keller import *  # noqa: F401,F403

reset()
world((0.02, 0.028, 0.045), 0.16)
keller(tuerlicht=KALT, staerke=1.6)
werktisch()
mikroskop((0.10, 0.10, TZ), 205)
reagenzglaeser((0.62, 0.22, TZ), 4)

Y = -0.90
R = standregal((3.17, Y, 0), 90, breite=1.5, tiefe=0.32, bretter=(0.10, 0.50, 0.90, 1.30, 1.70, 2.06), h=2.10, kipp=2.5)

# ---------------------------------------------------------------- die beiden
nk = dict(trauer=True, pelvis=(2.86, Y - 0.01, 0.89), yaw=90, lean=-5, look=(2.40, Y - 0.09, 1.76), tilt=5,
          foot_l=(2.62, Y - 0.16, 0.0), foot_r=(2.90, Y + 0.16, 0.05), knee_l=(-1, -0.1, 0.4))
N0 = vorab(nora, **nk)
HALS, HAX = N0["neck"].lerp(N0["head"], 0.36) - N0["hf"] * 0.004, (N0["head"] - N0["neck"]).normalized()
rk = dict(top=HEMD, sleeves=False, pelvis=(2.15, Y + 0.01, 0.90), yaw=-90, lean=35, look=N0["head"] + V((0, 0, 0.03)), tilt=-6,
          foot_l=(1.62, Y + 0.20, 0.0), foot_r=(2.18, Y - 0.16, 0.0), knee_r=(1, -0.1, 0.3), knee_l=(1, 0.2, 0.3))
G = R(-0.46, 0.165, 1.300)   # Vorderkante des Regalbretts, dort hält sie sich fest
N1 = vorab(nora, hand_l=G + V((-0.070, -0.010, 0.020)), elbow_l=(-0.5, -0.9, -0.5), **nk)
UA, UX = N1["elbow_l"].lerp(N1["hand_l"], 0.52), (N1["hand_l"] - N1["elbow_l"]).normalized()
R0_ = vorab(richard, **rk)
GD = UA - (R0_["neck"] + V((0, -0.20, -0.10)))
GD = (GD - UX * GD.dot(UX)).normalized()
GN = GD.cross(UX)
GN = GN if GN.dot(V((0, 1, -0.6))) > 0 else -GN
WR = UA - GD * 0.074 - GN * 0.058                 # rechte Hand packt ihren Unterarm: davon kommt der Abdruck
WL = HALS + V((-0.085, -0.155, -0.120))           # linker Unterarm liegt quer vor dem Schlüsselbein
r = puppe(richard, k=1.04, hand_r=WR, hand_l=WL, elbow_r=(-0.3, -0.75, -1.0), elbow_l=(-0.2, 1.0, -0.4), **rk,
          rechts=dict(naegel=False, d=GD, pn=GN, zylinder=(UA, UX, 0.040)),
          links=dict(naegel=False, d=V((0.35, -1, -0.10)), pn=V((1, 0.3, -0.1)), finger=((14, 26, 16, 8), (16, 30, 18, 2), (20, 34, 20, -4), (24, 38, 22, -10))))
print("Abstand Hände", (r["hand_r"] - WR).length, (r["hand_l"] - WL).length)
EL, HL = r["elbow_l"], r["hand_l"]
blob([(EL, HL.lerp(EL, 0.14), 0.056, 0.044)], mat(HEMD, 0.92, bump=0.35, scale=220, var=0.05), voxel=0.004, smooth=4)
for s in "lr":
    if s == "r":
        krempel(r, s, HEMD, 1.02)
    schwarz_werden(r["haut_" + s][0], r["hand_" + s].lerp(r["elbow_" + s], -0.10), r["hand_" + s].lerp(r["elbow_" + s], 0.45), color=(0.020, 0.018, 0.026))
    adern({"haut": r["haut_" + s]}, r["hand_" + s].lerp(r["elbow_" + s], 0.05), r["elbow_" + s], n=11, seed=3, dick=0.0032)
kopf = {"haut": r["haut_kopf"]}
adern(kopf, r["neck"] - r["u"] * 0.02, r["head"] + r["hu"] * 0.03, radius=0.13, n=15, seed=5, dick=0.0032, bis=0.95)

# Noras rechte Hand hält die Spritze wie einen Dolch über seinem Nacken, die linke zerrt an seinem Arm
NACKEN = r["neck"] + V((0.0, 0.0, 0.05))
F = V((2.420, Y + 0.060, 1.705))
SD = (NACKEN - F).normalized()
n = puppe(nora, k=0.98, hand_r=F + V((0.082, 0.024, -0.030)), hand_l=G + V((-0.070, -0.010, 0.020)),
          elbow_r=(0.4, 0.9, 0.2), elbow_l=(-0.5, -0.9, -0.5), **nk,
          rechts=dict(d=V((-1, -0.10, 0.28)), pn=V((0.0, -1, 0.0)), zylinder=(F, SD, 0.013), daumen_ziel=F - SD * 0.058 + V((0.004, 0.002, 0))),
          links=dict(d=V((0.9, 0.0, 0.10)), pn=V((0.0, 0.05, -1)), finger=((30, 50, 30, 5), (34, 54, 30, 0), (36, 56, 32, -4), (38, 58, 34, -8))))
haare_wild(n, HAIR["lilith"], (0.75, 0.10, -0.55), 0.98, seed=3)
print("Abstand Spritze", (n["hand_r"] - F).length, "links", (n["hand_l"] - G).length, r["neck"], r["head"], n["head"])
spritze(F + SD * 0.036, SD, 0.92, "0,8", s=1.6, glow=2.2, blick=(1.32, -3.05, 1.16))

cam = kamera((1.32, -3.05, 1.16), (2.47, Y, 1.43), lens=34.5, fstop=4, focus=(2.6, Y - 0.1, 1.5), roll=11)
B = sucher(cam)

# ---------------------------------------------------------------- Regal und was herausfällt
rng = random.Random(5)
gruen, braun, blau, gelb = (0.06, 0.36, 0.14), (0.24, 0.09, 0.02), (0.06, 0.14, 0.24), (0.42, 0.27, 0.05)
for x, z, c in ((-0.66, 0.913, braun), (-0.54, 0.913, gruen), (-0.63, 1.313, blau), (-0.50, 1.313, gelb), (0.62, 1.313, braun), (0.50, 1.313, gruen), (-0.60, 1.713, gelb), (0.60, 1.713, blau), (0.46, 1.713, braun)):
    einmachglas(R(x, -0.02, z), 0.042, 0.13, c, 0.7)
for i in range(6):
    bau(kassette, (0, 0, 0), pos=R(-0.30 + 0.002 * i, 0.0, 1.713 + i * 0.0125), rot=(0, 0, 90 + 3 * i))


flug = [  # Bildstelle u, v, Abstand, Drehung, Größe, Farbe
    (0.735, 0.17, 1.95, (35, 50, 10), 1.0, gruen), (0.845, 0.40, 1.80, (110, 20, 40), 1.0, braun), (0.85, 0.735, 1.70, (150, 40, 0), 1.0, gelb),
    (0.60, 0.13, 2.30, (70, -40, 20), 1.0, blau), (0.93, 0.18, 1.70, (60, 30, 80), 1.0, gruen)]
for u, v, a, rot, s, c in flug:
    einmachglas(B(u, v, a), 0.042, 0.13, c, 0.6, M=Euler([math.radians(x) for x in rot]).to_matrix())
for u, v, a, rot in ((0.690, 0.93, 1.65, (60, 20, 30)), (0.925, 0.60, 1.55, (20, 60, 100)), (0.735, 0.30, 2.0, (80, 10, 140)), (0.90, 0.92, 1.6, (30, 110, 0)), (0.225, 0.84, 1.7, (70, 40, 20))):
    p_ = B(u, v, a)
    vorher = set(bpy.data.objects)
    kassette_fein((0, 0, -0.006), s=1.15)
    gruppe(set(bpy.data.objects) - vorher, p_, zur_kamera(p_, cam, rot[2], rot[0] % 50 - 25, rot[1] % 60 - 30))
tonband([B(0.690, 0.93, 1.65), B(0.71, 0.80, 1.65), B(0.735, 0.66, 1.72), B(0.70, 0.57, 1.75), B(0.76, 0.47, 1.8), B(0.72, 0.38, 1.9), B(0.735, 0.30, 2.0)])
SP = mat((0.62, 0.78, 0.80), 0.06, alpha=0.75)
scherben(B(0.775, 0.56, 1.75), 0.25, 34, SP, seed=7, groesse=(0.010, 0.040), hoehe=0.35)
scherben(B(0.31, 0.62, 2.3), 0.22, 12, SP, seed=9, groesse=(0.010, 0.035), hoehe=0.18)
for i, (u, v) in enumerate(((0.285, 0.60), (0.325, 0.52), (0.345, 0.63), (0.310, 0.71))):
    tassenscherbe(B(u, v, 2.35), (40 * i, 70 + 50 * i, 25 * i), 0, 95, 0.0, 0.07, henkel=i == 1, material=mat(TASSE_GELB, 0.22), seed=i, r=0.048)

# ---------------------------------------------------------------- Licht: umgestoßene Tischlampe von links unten, kalte Röhre dahinter
lampe((1.60, -0.02, TZ), (1.67, -0.32, 1.04), (2.65, Y, 1.50), energie=70, winkel=95)
spot((1.75, -1.95, 1.00), HALS + V((0, 0, 0.04)), 18, WARM, angle=36, blend=1.0, r=0.06)
spot((2.75, -2.10, 2.25), HALS, 42, KALT, angle=24, blend=1.0, r=0.10)
area((3.12, -2.00, 1.78), HALS, 6.5, KALT, 0.28)
neonroehre((1.55, 0.55, 2.36), 1.2, 0, staerke=10, energie=45, ziel=(2.45, Y + 0.1, 1.2))
area((0.2, -2.6, 2.1), (2.6, Y, 1.4), 5, (0.6, 0.72, 1.0), 1.0)
spot((1.75, -0.45, 1.12), B(0.315, 0.62, 2.35), 9, WARM, angle=50, blend=1.0, r=0.05)
dunst((0.5, 0.0, 1.3), (5.6, 5.6, 2.6), 0.018)
render("szene_08b", exposure=0.25)
