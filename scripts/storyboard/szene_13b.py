"""Szene 13, nah: Auf dem Tablett liegt eine grüne Spritze. Susan legt eine zweite daneben, die dritte hält sie schon bereit."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
world((0.10, 0.30, 0.36), 0.04)
labor(nacht=True, tuer_offen=0)
H = TISCH_H
st = edelstahl(0.22)

# Tablett mit hochgezogenem Rand, darauf ein grünes Tuch
TX, TY = 0.0, -0.36
box((TX, TY, H + 0.004), (0.44, 0.27, 0.006), st, bevel=0.003)
for sy in (-1, 1):
    tube((TX - 0.22, TY + sy * 0.135, H + 0.017), (TX + 0.22, TY + sy * 0.135, H + 0.017), 0.0045, st)
    box((TX, TY + sy * 0.135, H + 0.010), (0.44, 0.003, 0.016), st)
for sx in (-1, 1):
    tube((TX + sx * 0.22, TY - 0.135, H + 0.017), (TX + sx * 0.22, TY + 0.135, H + 0.017), 0.0045, st)
    box((TX + sx * 0.22, TY, H + 0.010), (0.003, 0.27, 0.016), st)
box((TX, TY, H + 0.0085), (0.38, 0.22, 0.003), mat((0.10, 0.22, 0.23), 0.95, bump=0.4, scale=160))

KAM = V((-0.42, -1.08, 1.09))
QUER = V((0.86, -0.50, 0)).normalized()  # quer zur Blickrichtung


def griffpunkt(d, innen, seite, griff):
    """Abstand vom Handgelenk zu dem Punkt zwischen Daumen und Fingerspitzen."""
    vor = set(bpy.data.objects)
    h = hand_fein((0, 0, 0), d, innen, seite, griff)
    for o in [o for o in bpy.data.objects if o not in vor]:
        bpy.data.objects.remove(o)
    return (h["spitzen"][0] + h["spitzen"][1] + h["daumen"] * 2) / 4


# erste Spritze liegt schon da
spritze((-0.085, TY - 0.065, H + 0.022), QUER, 0.62, glow=1.5, s=1.35)

# Susan steht rechts am Tisch: die rechte Hand legt die zweite ab, die linke hält die dritte
ZWEI, DREI = V((0.045, TY + 0.045, H + 0.050)), V((0.315, -0.40, 1.115))
dr, ir, dl, il = V((-0.80, -0.30, -0.42)), V((-0.35, 0.0, -1)), V((-0.92, 0.10, 0.22)), V((0.1, 0.9, -0.5))
s = mit_haenden(susan, pelvis=(0.60, -0.14, 0.94), yaw=93, lean=24, look=(0.02, TY, H),
                hand_r=ZWEI - griffpunkt(dr, ir, "r", "zange"), hand_l=DREI - griffpunkt(dl, il, "l", "zange"), elbow_r=(0.4, 0.8, 0.1), elbow_l=(0.6, -0.5, -0.8),
                rechts=dict(griff="zange", d=dr, innen=ir), links=dict(griff="zange", d=dl, innen=il))
kittelrock(s)
for hd, ziel, ri in ((s["haende"]["r"], ZWEI, QUER + V((0, 0, -0.10))), (s["haende"]["l"], DREI, V((-0.22, 0.12, 1)))):
    g = (hd["spitzen"][0] + hd["spitzen"][1] + hd["daumen"] * 2) / 4
    print("DBG", tuple(round(c, 3) for c in g), tuple(round(c, 3) for c in ziel))
    spritze(g, ri, 0.62, glow=1.5, s=1.35)

# Hinten unscharf: Wanduhr und das leere OP-Hemd am Haken
UH = V((0.66, 2.27, 1.43))
cyl(UH, 0.165, 0.035, mat((0.05, 0.06, 0.06), 0.4), rot=(90, 0, 0))
cyl(UH - V((0, 0.019, 0)), 0.150, 0.004, mat((0.80, 0.90, 0.88), 0.5, emit=0.25), rot=(90, 0, 0))
sw = mat((0.01, 0.01, 0.01), 0.6)
for i in range(12):
    w = math.radians(30 * i)
    box(UH + V((math.sin(w) * 0.125, -0.022, math.cos(w) * 0.125)), (0.009, 0.003, 0.026 if i % 3 else 0.040), sw, (0, 30 * i, 0))
for w, l, b in ((78, 0.085, 0.016), (-60, 0.115, 0.012)):
    q = math.radians(w)
    box(UH + V((math.sin(q) * l / 2, -0.025, math.cos(q) * l / 2)), (b, 0.003, l), sw, (0, w, 0))
kittel_am_haken(1.18, 2.30, z=1.53, laenge=1.0, farbe=GOWN)

spot((-0.3, -0.5, 2.5), (0.05, TY, H), 80, (0.50, 0.94, 1.0), angle=42, blend=0.9, r=0.12)
area((-1.0, -1.0, 1.7), (0.1, TY, 0.95), 5, (0.75, 0.95, 1.0), 0.6)
spot((0.6, 0.7, 2.5), (0.95, 2.3, 1.35), 60, (0.45, 0.9, 1.0), angle=64, blend=0.9, r=0.1)
dunst((0, 0, 1.35), (5.9, 4.5, 2.6), 0.012)
kamera(KAM, (0.045, -0.33, 1.012), lens=31, fstop=2.4, focus=(0.0, TY, H + 0.05))
render("szene_13b", exposure=0.4)
