"""Szene 1, nah: Eva legt Klara von hinten ihre Perlenkette um. Hände, Hals und Perlen, dahinter unscharf Evas Gesicht."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_kueche import *  # noqa: F401,F403
import set_keller as K

reset()
world((0.05, 0.06, 0.10), 0.14)
raum(fenster_glow=(0.12, 0.20, 0.42), fenster_staerke=0.8, keller="zu", notiz=False, magnet=False, sessel_pos=None, tisch_pos=(2.02, 0.22))
haengelampe((1.98, 0.22), z=1.24, energie=45)

# Klara von vorn, Gesicht zur Seite geneigt, die Haare liegen über der linken Schulter
B = V((0.55, -0.55, 0))
k = klara(pelvis=B + V((0, 0, 0.55)), yaw=168, lean=2, look=B + V((0.75, -0.95, 0.90)), tilt=5, necklace=False, hair="ohne",
          hand_l=B + V((0.15, -0.4, 0.62)), hand_r=B + V((-0.10, -0.4, 0.62)))
c, hf, hu, hr, N = k["head"], k["hf"], k["hu"], k["hr"], k["neck"]
r_, f_, u_ = k["r"], k["f"], k["u"]
s = 0.96
L = lambda x, y, z: c + (hr * x + hf * y + hu * z) * s
mh = mat(HAIR["klara"], 0.72, bump=0.18, scale=220, var=0.2)
Bm = Matrix((hr, hf, hu)).transposed()
straehnen = []
for i, (dx, dy, l, dick) in enumerate(((0.0, 0.0, 0.24, 0.026), (-0.020, 0.014, 0.22, 0.022), (0.016, 0.018, 0.21, 0.021), (-0.010, -0.022, 0.25, 0.022), (0.018, -0.014, 0.23, 0.020))):
    a0, a1 = L(0.035 + dx * 0.8, -0.078, 0.02 + dy), L(-0.050, -0.088 + dy * 0.6, -0.038 + dx * 0.8)
    a2 = N - r_ * (0.112 - dx) - f_ * (0.030 - dy) + u_ * 0.045
    a3 = N - r_ * (0.128 - dx) + f_ * (0.070 + dy) - u_ * 0.010
    a4 = a3 - u_ * l * 0.55 + f_ * 0.045
    a5 = a3 - u_ * l + f_ * 0.050 + r_ * (0.006 + dx * 0.7)
    straehnen += [(a0, a1, dick * 1.3, dick * 1.5), (a1, a2, dick * 1.5, dick * 1.25), (a2, a3, dick * 1.25, dick * 1.1), (a3, a4, dick * 1.1, dick), (a4, a5, dick, dick * 0.4)]
blob(straehnen,
     mh, voxel=0.0045, smooth=5,
     ell=[(L(0, -0.022, 0.044), Bm @ Matrix.Diagonal((0.083 * s, 0.092 * s, 0.088 * s))), (L(0, 0.008, 0.078), Bm @ Matrix.Diagonal((0.071 * s, 0.080 * s, 0.050 * s)))])

# Die Kette hängt als Bogen von Hand zu Hand vor dem Hals
PR, PL = N + r_ * 0.088 + f_ * 0.020 + u_ * 0.062, N - r_ * 0.074 + f_ * 0.050 + u_ * 0.070
tief = N + f_ * 0.112 - u_ * 0.052
bogen = []
for i in range(41):
    t = i / 40 * 2 - 1
    q = PR.lerp(PL, i / 40)
    g = 1 - abs(t) ** 2.4
    bogen.append(q + (tief - (PR + PL) / 2) * g)
perlenkette(bogen, r=0.0056)

# Eva dahinter, ihr Gesicht neben Klaras Schulter
E_ = B - f_ * 0.36 + r_ * 0.17
WR, WL = PR + r_ * 0.100 - f_ * 0.050 - u_ * 0.012, PL - r_ * 0.100 - f_ * 0.050 - u_ * 0.012
e = ohne_hand(eva, "lr", pelvis=E_ + V((0, 0, 0.585)), yaw=168, lean=9, side=2, look=N + f_ * 0.12 - u_ * 0.03, tilt=4,
              hand_r=WR, hand_l=WL, elbow_r=r_ * 1.0 - V((0, 0, 0.7)) - f_ * 0.2, elbow_l=-r_ * 1.0 - V((0, 0, 0.7)) - f_ * 0.2)
print("DBG", (e["hand_r"] - WR).length, (e["hand_l"] - WL).length)
hm = K.haut(SKIN_PALE)
for w, p, sg, seite, el in ((e["hand_r"], PR, 1, "r", e["elbow_r"]), (e["hand_l"], PL, -1, "l", e["elbow_l"])):
    d = (p - w) - u_ * 0.010
    K.hand(w, d, (-f_ * 0.75 - u_ * 0.55), seite, spitzen={0: p - u_ * 0.006 + f_ * 0.004, 1: p - u_ * 0.012 + f_ * 0.002 + r_ * sg * 0.010}, daumen_ziel=p + u_ * 0.007 - f_ * 0.002,
           finger=((30, 45, 25, 0), (34, 50, 28, 0), (30, 42, 24, -3), (26, 38, 22, -8)), k=0.94, skin=hm, arm=w + (el - w).normalized() * 0.09, alt=True, dick=0.90)

# Für die Nähe: echter Strick statt der groben Struktur aus dem Baukasten
for farbe in ((0.42, 0.13, 0.08), (0.30, 0.17, 0.20)):
    for f_wert, bump, skala in ((1.0, 0.35, 220), (0.72, 0.4, 260)):
        alt = mat(tuple(c_ * f_wert for c_ in farbe) if f_wert != 1.0 else farbe, 0.92, bump=bump, scale=skala, var=0.05 if f_wert == 1.0 else 0.0)
        neu = strickstoff(tuple(c_ * f_wert for c_ in farbe), 0.30, 48)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data.materials and o.data.materials[0] == alt:
                o.data.materials[0] = neu

# Licht: warme Lampe von links oben, blaue Kante vom Fenster
area(B + V((-0.95, -0.15, 1.70)), N, 13, WARM, 0.30)
area(B + V((0.9, 0.9, 1.75)), N + u_ * 0.05, 9, (0.55, 0.62, 1.0), 0.5)
area(B + V((0.9, -0.9, 1.2)), N, 2.2, WARM, 0.6)
T = N + u_ * 0.032 + f_ * 0.02 + r_ * 0.045
KP = T + f_ * 0.80 + r_ * 0.52 + V((0, 0, 0.06))
kamera(KP, T - r_ * 0.005, lens=50, fstop=1.8, focus=N + f_ * 0.06)
render("szene_01b", exposure=0.45)
