"""Szene 10, Keller: Nora kniet zwischen Scherben, ihrem Blut und dem Grün aus den Pens. Der Daumen liegt auf dem grünen Knopf, da läuft ihr die schwarze Ader in die Hand."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from set_keller import *  # noqa: F401,F403

reset()
world((0.02, 0.025, 0.04), 0.14)
keller(tuerlicht=(0.35, 0.5, 1.0), staerke=0.4)
werktisch()
standregal((3.17, -0.90, 0), 90, breite=1.5, tiefe=0.32, bretter=(0.10, 0.50, 0.90, 1.30, 1.70, 2.06), h=2.10)

O = V((2.35, -0.75, 0))
o = lambda x, y, z=0.0: O + V((x, y, z))

# Nora kniet, das Handy in der linken Hand
HP = o(-0.50, -0.32, 0.55)
W, griff = handy_in_hand(HP, (0.26, -0.10, 0.95), (-0.95, 0.06, 0.24), "l", glow=0.75)
griff["spitzen"] = {i: p - V((0.26, -0.10, 0.95)).normalized() * 0.006 for i, p in griff["spitzen"].items()}   # sonst sticht eine Kuppe durch das Display
n = puppe(nora, k=0.98, voxel=0.0014, sleeves=False, pelvis=o(0, 0, 0.28), yaw=94, lean=35, look=HP + V((0.02, 0.02, 0)), tilt=0,
          foot_l=o(0.07, -0.13, -0.02), foot_r=o(0.07, 0.13, -0.02), knee_l=(-1, -0.15, -0.1), knee_r=(-1, 0.15, -0.1),
          hand_l=W, hand_r=o(-0.36, 0.17, 0.235), elbow_l=(0.5, -0.5, -0.7), elbow_r=(0.4, 0.8, 0.1),
          links=griff, rechts=dict(d=V((-1, 0.0, -0.25)), pn=V((0, 0, -1))))
print("Abstand Hand", (n["hand_l"] - W).length)
for s in "lr":
    krempel(n, s, (0.36, 0.47, 0.56), 0.98)
KAM = o(-0.36, -1.02, 1.28)
handabdruck(n["haut_l"], n["elbow_l"], n["hand_l"], KAM - n["hand_l"], weg=0.36, s=0.80, dreh=-55, seite=-1)

# Die Ader: vom Abdruck über das Handgelenk und den Handrücken bis in die Daumenspitze
H = n["Hl"]
dm = H["daumen"]
aus = (KAM - dm[1]).normalized()
adern({"haut": n["haut_l"]}, n["elbow_l"].lerp(n["hand_l"], 0.55), n["hand_l"], radius=0.07, n=5, seed=4, dick=0.0020, bis=0.8)
dg = bpy.context.evaluated_depsgraph_get()
dg.update()
bvh = BVHTree.FromObject(n["haut_l"][0], dg)


def ader(punkte, dick, seed=1):
    """Eine einzelne kräftige Ader entlang der Punkte, von der Kamera aus auf die Haut gelegt."""
    rng = random.Random(seed)
    pts = kurve(punkte, 9)
    haut_, q = [], (pts[-1] - pts[0]).normalized().cross(aus)
    for i, p in enumerate(pts):
        p = p + q * 0.0022 * math.sin(i * 0.9 + seed)
        t = bvh.ray_cast(p + aus * 0.08, -aus, 0.12)
        if t[0] is not None:
            haut_.append(t[0] + t[1] * 0.0004)
    m = mat((0.004, 0.003, 0.006), 0.35)
    N_ = len(haut_)
    for i in range(N_ - 1):
        if (haut_[i] - haut_[i + 1]).length < 0.02:
            tube(haut_[i], haut_[i + 1], dick * (1 - 0.5 * i / N_), m, dick * (1 - 0.5 * (i + 1) / N_))
        if i % 5 == 3 and i < N_ - 4:
            g, alt_ = (haut_[i + 1] - haut_[i]).normalized() * 0.7 + q * rng.choice((-1, 1)) * 0.7, haut_[i]
            for j in range(rng.randint(3, 6)):
                t = bvh.ray_cast(alt_ + g * 0.0045 + aus * 0.05, -aus, 0.08)
                if t[0] is None or (t[0] - alt_).length > 0.012:
                    break
                neu = t[0] + t[1] * 0.0003
                tube(alt_, neu, dick * 0.5 * (1 - 0.15 * j), m)
                alt_ = neu


E, HG = n["elbow_l"], n["hand_l"]
ader([E.lerp(HG, 0.62), E.lerp(HG, 0.85), HG, HG.lerp(dm[1], 0.5), dm[1], dm[2], dm[2].lerp(dm[3], 0.75)], 0.0031, 2)
ader([E.lerp(HG, 0.66) + V((0, 0, 0.01)), E.lerp(HG, 0.9) + V((0, 0, 0.012)), HG + V((0, 0, 0.010)), HG.lerp(H["finger"][0][0], 0.55), H["finger"][0][0]], 0.0017, 5)

# Vor ihr auf dem Boden
rekorder(o(-0.80, 0.26, 0), 62)
bau(kassette_fein, pos=o(-0.98, 0.02, 0.001), rot=(0, 0, -160))
FL = o(-0.66, -0.02, 0.001)
blut(FL + V((0.03, 0.04, 0)), 0.095, seed=6, spritzer=12, color=(0.046, 0.0010, 0.0016))
# Das Grün aus den beiden zertretenen Pens
GR = (0.010, 0.13, 0.045)
blut(FL + V((-0.17, -0.12, 0)), 0.10, seed=9, spritzer=12, color=GR)
mat(GR, 0.08).node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*GR, 1)
mat(GR, 0.08).node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.22
for (x, y), w, lang in (((-0.22, -0.07), 35, 0.05), ((-0.10, -0.17), 160, 0.045)):
    p_, r_ = FL + V((x, y, 0.009)), V((math.cos(math.radians(w)), math.sin(math.radians(w)), 0))
    tube(p_, p_ + r_ * lang, 0.0085, mat(GREEN, 0.25, emit=0.7), 0.0070)
    tube(p_ - r_ * 0.018 + V((0.004, 0.01, 0)), p_ - r_ * 0.070 + V((0.006, 0.02, 0)), 0.0095, mat((0.01, 0.012, 0.012), 0.3))
bs = mat((0.046, 0.0010, 0.0016), 0.08).node_tree.nodes["Principled BSDF"]   # angetrocknet: matt statt spiegelnd
bs.inputs["Roughness"].default_value, bs.inputs["Specular IOR Level"].default_value = 0.85, 0.0
lappen(FL + V((-0.02, 0.10, 0.002)), 0.11, seed=3)
G = mat(TASSE_GELB, 0.22)
for x, y, rot, w1, h in ((-1.02, 0.18, (82, 0, 20), 120, False), (-1.10, -0.02, (95, 10, 130), 85, True), (-0.92, -0.14, (90, -10, 200), 70, False), (-1.14, 0.12, (85, 0, 300), 60, False), (-0.55, 0.34, (88, 0, 250), 75, False)):
    tassenscherbe(o(x, y, 0.022), rot, 0, w1, 0, 0.07, h, G, seed=int(-x * 100))
scherben(o(-0.95, 0.05), 0.42, 26, seed=5, groesse=(0.006, 0.028), frei=lambda p: (p - FL).length > 0.12)

# Kleine Lampe steht auf dem Boden
lampe(o(-1.28, 0.50, 0), o(-1.06, 0.40, 0.40), o(-0.50, -0.02, 0.24), energie=17, winkel=125)
spot(o(-1.0, -0.55, 1.0), dm[1], 8, WARM, angle=26, blend=1.0, r=0.10)
point(HP + V((0.06, 0.02, 0.10)), 0.35, (0.45, 0.65, 1.0), 0.04)
area(o(0.9, -0.9, 1.6), o(0, 0, 0.6), 1.6, MOND, 0.7)
spot(o(-0.1, 1.2, 1.7), n["head"], 14, (0.6, 0.72, 1.0), angle=34, blend=1.0, r=0.1)
area(o(-1.5, -0.9, 1.0), o(-0.85, 0.05, 0.0), 3.2, WARM, 0.4)
dunst((0.5, 0.0, 1.3), (5.6, 5.6, 2.6), 0.012)
kamera(KAM, o(-0.52, -0.06, 0.515), lens=28, fstop=4, focus=dm[2])
render("szene_10a", exposure=0.5)
