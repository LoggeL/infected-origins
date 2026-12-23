"""Szene 4: Die alte Kantine bei kaltem Tageslicht. Kessler zeigt Nora den Raum."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kit import *  # noqa: F401,F403
from set_fliesen import *  # noqa: F401,F403

reset()
world((0.42, 0.56, 0.76), 0.10)
labor_v5(nacht=False, kuehltuer=100, glow=1.3, licht=4, luecken=0.35)

# Vorn von hinten: Nora und Kessler, sein Arm öffnet den Raum
no = mit_haenden(nora, k=0.98, pelvis=(-1.50, -0.98, 0.93), yaw=-24, look=(0.2, 1.9, 1.40),
            hand_l=(-1.77, -0.92, 0.50), hand_r=(-1.20, -0.84, 0.50), rechts=dict(griff="locker"), links=dict(griff="locker"))
saum(no, (0.36, 0.47, 0.56), 0.98)
ke = mit_haenden(kessler, k=1.03, pelvis=(-0.84, -0.96, 0.98), yaw=-6, twist=-6, look=(-1.36, -0.72, 1.60),
                 hand_r=(-0.40, -0.60, 1.22), elbow_r=(0.4, -0.3, -0.9), hand_l=(-1.13, -1.00, 0.55),
                 rechts=dict(griff="offen", innen=(-0.2, 0.3, 1)))
mantelruecken(ke, (0.022, 0.024, 0.032), 1.03)

# Susan hinter dem Tisch mit Tablet, Lia am offenen Kühlschrank
s = mit_haenden(susan, pelvis=(0.78, 0.62, 0.95), yaw=118, look=(0.48, 0.40, 1.18), lean=3,
                hand_l=(0.48, 0.22, 1.13), hand_r=(0.48, 0.60, 1.17), elbow_l=(0.3, -0.5, -0.9), elbow_r=(0.4, 0.5, -0.8),
                links=dict(griff="greifen", innen=(-0.3, 0.6, 0.6)), rechts=dict(griff="stift", innen=(0, -0.3, -1)))
kittelkoerper(s)
tablet((0.425, 0.37, 1.19), (0.75, 0.25, 0.62), (-0.6, -0.2, 0.75), glow=1.0)
L = mit_haenden(lia, k=0.96, pelvis=(-0.24, 1.14, 0.92), yaw=-46, look=(0.18, 1.7, 1.22), freie_arme=True,
                hand_r=(0.15, 1.44, 1.29), hand_l=(-0.02, 1.48, 1.02), elbow_r=(0.1, -0.6, -0.8), elbow_l=(-0.6, 0.4, -0.7),
                rechts=dict(griff="zange", innen=(-0.3, 0.9, -0.1)), links=dict(griff="greifen", innen=(0.4, 0.2, 1)))
saum(L, (0.75, 0.75, 0.78), 0.96)
h = L["haende"]["r"]
pen((h["spitzen"][0] + h["daumen"]) / 2 + V((0, 0.01, 0.02)), (0.1, 0.15, 1), 0.15, glow=1.8)
schachtel_offen((-0.25, 0.22, TISCH_H + 0.002), 8, glow=1.2)
schachtel_offen((-0.62, 0.18, TISCH_H + 0.002), -12, glow=1.2)
schachtel((-1.02, 0.20, TISCH_H + 0.037), 20)

# Wachen an der Tür
mit_haenden(wache, wer="daniel", k=1.05, pelvis=(1.78, 1.98, 0.985), yaw=155, look=(-0.6, -1.2, 1.5),
            hand_l=(1.84, 1.76, 1.0), hand_r=(1.67, 1.73, 0.97), links=dict(griff="faust", innen=(0, 1, 0)), rechts=dict(innen=(0, 1, 0)))
mit_haenden(wache, wer="monica", k=0.98, pelvis=(2.52, 1.90, 0.93), yaw=152, look=(1.4, 1.2, 1.62),
            hand_l=(2.58, 1.68, 0.95), hand_r=(2.42, 1.65, 0.92), links=dict(griff="faust", innen=(0, 1, 0)), rechts=dict(innen=(0, 1, 0)))

# Licht: kalter Tag durch das große Fenster links, der Flur hinter der Tür ist hell
spot((-2.75, -0.4, 2.5), (0.2, 0.6, 0.9), 900, (0.78, 0.89, 1.0), angle=70, blend=0.7, r=0.35)
area((-2.85, 0.6, 1.8), (0.4, 0.9, 1.1), 42, (0.72, 0.86, 1.0), 1.4)
area((LABORTUER, 3.5, 2.3), (LABORTUER, 2.6, 0.9), 45, (0.82, 0.92, 1.0), 0.8)
area((2.9, -1.4, 2.4), (0.8, 0.6, 1.1), 9, (0.72, 0.85, 1.0), 1.2)
area((-0.6, -3.2, 2.4), (-0.9, -1.3, 1.3), 5, (0.7, 0.84, 1.0), 1.0)
dunst((0, 0, 1.35), (5.9, 4.5, 2.6), 0.014)

kamera((-0.55, -3.25, 1.52), (-0.34, 0.6, 1.20), lens=27, fstop=4, focus=(0.4, 0.4, 1.2))
render("szene_04b", exposure=0.2)
