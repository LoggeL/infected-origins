"""Set-Datei Keller: der Kellerraum (Szenen 2, 4, 11) und ausgearbeitete Hände für Nahaufnahmen.

hand()        Hand mit vier Fingern und Daumen, Finger einzeln steuerbar, Pinzettengriff und Umgreifen
aermel()      gestrickter Ärmel mit Bündchen
keller()      Raum mit Treppe, Werktisch, Regal
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
from kit import *  # noqa: F401,F403

V = Vector

# Farben der Pullover, wie in kit.py
C_LILITH = (0.36, 0.47, 0.56)
C_FRANK = (0.10, 0.13, 0.10)
C_KLARA = (0.42, 0.13, 0.08)
C_MUTTER = (0.30, 0.17, 0.20)


# ---------------------------------------------------------------- Material
def haut(color=SKIN, sss=0.12, rough=0.5):
    m = bpy.data.materials.new("haut")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.006
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 260
    n.inputs["Detail"].default_value = 4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ---------------------------------------------------------------- Hand
#            Grundgelenk (längs, zur Daumenseite)  Glieder                  Radien
_FINGER = (((0.088, 0.0275), (0.040, 0.025, 0.019), (0.0094, 0.0086, 0.0080, 0.0068)),
           ((0.092, 0.0085), (0.045, 0.029, 0.020), (0.0096, 0.0088, 0.0082, 0.0069)),
           ((0.087, -0.0105), (0.041, 0.027, 0.020), (0.0092, 0.0084, 0.0078, 0.0066)),
           ((0.078, -0.0285), (0.032, 0.020, 0.018), (0.0084, 0.0074, 0.0069, 0.0060)))
_DAUMEN = ((0.016, 0.018), (0.046, 0.033, 0.026), (0.0140, 0.0112, 0.0100, 0.0080))

LOCKER = ((18, 28, 16, 3), (22, 32, 18, 0), (26, 36, 20, -3), (30, 38, 22, -7))
OFFEN = ((6, 14, 8, 5), (6, 14, 8, 1), (9, 18, 10, -4), (12, 22, 12, -10))
FAUST = ((70, 85, 45, 0), (74, 88, 45, 0), (78, 90, 45, 0), (80, 90, 45, 0))
D_LOCKER = ((0.62, 0.66, 0.30), (0.84, 0.42, 0.30), (0.92, 0.22, 0.30))
D_OFFEN = ((0.55, 0.80, 0.12), (0.72, 0.66, 0.12), (0.80, 0.58, 0.08))


def _dir(a, s):
    a, s = math.radians(a), math.radians(s)
    return np.array((math.cos(a) * math.cos(s), math.cos(a) * math.sin(s), math.sin(a)))


def _kette(i, p):
    """Gelenkpunkte eines Fingers im Handsystem (längs, Daumenseite, Handfläche)."""
    (a, b), ln, _ = _FINGER[i]
    pts = [np.array((a, b, -0.002))]
    w = 0
    for L, g in zip(ln, p[:3]):
        w += g
        pts.append(pts[-1] + _dir(w, p[3]) * L)
    return pts


def _suche(kosten, start, lo, hi, n=2600, seed=3):
    """Kleine Zufallssuche, reicht für Fingerwinkel."""
    rng = np.random.default_rng(seed)
    x = np.array(start, float)
    c = kosten(x)
    s = (np.array(hi, float) - np.array(lo, float)) * 0.25
    for j in range(n):
        y = np.clip(x + rng.normal(0, 1, len(x)) * s * (0.985 ** (j / 8)), lo, hi)
        cy = kosten(y)
        if cy < c:
            x, c = y, cy
    return x


def hand(w, d, pn, seite="r", finger=LOCKER, daumen=D_LOCKER, k=1.0, skin=None, spitzen=None, daumen_ziel=None,
         zylinder=None, zyl_finger=(0, 1, 2, 3), alt=False, naegel=True, arm=None, voxel=0.0016, dick=1.0, weich=False):
    """Ausgearbeitete Hand.

    w Handgelenk, d Richtung zu den Fingern, pn Richtung, in die die Handfläche zeigt
    finger   vier Tupel (Grundgelenk, Mittelgelenk, Endgelenk, Spreizung) in Grad, Zeigefinger zuerst
    spitzen  {0: Punkt} Fingerkuppe an Weltpunkt führen; daumen_ziel ebenso für den Daumen
    zylinder (Punkt, Achse, Radius) Finger legen sich darum
    arm      Weltpunkt Richtung Ellbogen, dann läuft die Haut bis dorthin weiter
    alt      hervortretende Knöchel und Sehnen
    weich    Handballen weich modelliert, wenn man in die Handfläche schaut
    """
    w = V(w)
    d = V(d).normalized()
    pn = V(pn)
    pn = (pn - d * pn.dot(d)).normalized()
    t = d.cross(pn) if seite == "r" else pn.cross(d)
    P = lambda q: w + (d * float(q[0]) + t * float(q[1]) + pn * float(q[2])) * k
    inv = lambda p: np.array([(V(p) - w).dot(x) / k for x in (d, t, pn)])
    skin = skin or haut()
    fing = [list(f) for f in finger]
    lo, hi = (-15, 0, 0, -14), (92, 108, 70, 14)
    for i, z in (spitzen or {}).items():
        zi, s0 = inv(z), np.array(fing[i], float)
        fing[i] = list(_suche(lambda x: 1e4 * np.sum((_kette(i, x)[3] - zi) ** 2) + 2e-6 * np.sum((x - s0) ** 2) + 1e-4 * (x[2] - 0.55 * x[1]) ** 2 / 50, s0, lo, hi))
    if zylinder:
        cp, ca, cr = inv(zylinder[0]), np.array([V(zylinder[1]).normalized().dot(x) for x in (d, t, pn)]), zylinder[2] / k

        def abst(p):
            q = p - cp
            return np.linalg.norm(q - ca * q.dot(ca))
        for i in zyl_finger:
            rad, s0 = _FINGER[i][2], np.array(fing[i], float)

            def kosten(x):
                pts = _kette(i, x)
                c = 0
                for j in range(3):
                    for u in (0.35, 0.7, 1.0):
                        r_ = rad[j] + (rad[j + 1] - rad[j]) * u
                        e = abst(pts[j] + (pts[j + 1] - pts[j]) * u) - cr - r_
                        c += e * e * (30 if e < 0 else 1)
                return c * 1e4 + 1e-5 * (x[3] - s0[3]) ** 2
            fing[i] = list(_suche(kosten, s0, lo, hi))
    ketten = [_kette(i, fing[i]) for i in range(4)]
    # Daumen
    (a, b), ln, _ = _DAUMEN
    dv = np.array([np.array(x, float) / np.linalg.norm(x) for x in daumen])

    def dk(x):
        pts = [np.array((a, b, 0.004))]
        for j in range(3):
            e = x[3 * j:3 * j + 3]
            pts.append(pts[-1] + e / max(np.linalg.norm(e), 1e-6) * ln[j])
        return pts
    x = dv.flatten()
    if daumen_ziel is not None:
        zi, x0 = inv(daumen_ziel), x.copy()

        def kosten(y):
            e = [y[3 * j:3 * j + 3] / max(np.linalg.norm(y[3 * j:3 * j + 3]), 1e-6) for j in range(3)]
            knick = max(0, 0.72 - e[0].dot(e[1])) ** 2 + max(0, 0.62 - e[1].dot(e[2])) ** 2
            return 1e4 * np.sum((dk(y)[3] - zi) ** 2) + 0.03 * np.sum((y - x0) ** 2) + 3 * knick
        x = _suche(kosten, x0, [-1.3] * 9, [1.3] * 9, n=5000)
    dp = dk(x)
    # Hülle
    caps, ell = [], []
    kn = 1.12 if alt else 1.0
    fr = (0.86 if alt else 1.0) * dick
    for i, pts in enumerate(ketten):
        r = _FINGER[i][2]
        for j in range(3):
            caps.append((P(pts[j]), P(pts[j + 1]), r[j] * fr * k, r[j + 1] * fr * k))
        for j in (1, 2):
            ell.append((P(pts[j]), Matrix.Identity(3) * (r[j] * fr * kn * 1.03 * k)))
        m0 = pts[0]
        caps.append((P((0.010, m0[1] * 0.55, 0.0015)), P(m0 + np.array((0, 0, 0.0012))), 0.0135 * k, 0.0110 * k))
        if alt:
            caps.append((P((0.020, m0[1] * 0.5, -0.0125)), P(m0 + np.array((0.0, 0, -0.0085))), 0.0022 * k, 0.0042 * k))
    r = _DAUMEN[2]
    for j in range(3):
        caps.append((P(dp[j]), P(dp[j + 1]), r[j] * dick * k, r[j + 1] * dick * k))
    ell.append((P(dp[2]), Matrix.Identity(3) * (r[2] * dick * kn * 1.03 * k)))
    caps.append((P((0.012, 0.012, 0.006)), P(dp[1] * 0.8 + np.array((0.04, 0.012, 0.004)) * 0.2), 0.0165 * k, 0.0125 * k))
    haut_mitte = dp[0] * 0.35 + dp[1] * 0.65
    caps.append((P(haut_mitte), P((0.066, 0.022, 0.001)), 0.0085 * k, 0.0095 * k))
    caps.append((P(dp[0] * 0.6 + dp[1] * 0.4), P((0.050, 0.018, 0.001)), 0.0105 * k, 0.0115 * k))
    if not weich:
        caps.append((P((0.012, -0.013, 0.005)), P((0.064, -0.027, 0.005)), 0.0145 * k, 0.0125 * k))
    # Unterarm
    M = Matrix((d, t, pn)).transposed()
    if weich:
        ell.append((P((0.040, -0.021, 0.0035)), M @ Matrix.Diagonal((0.044 * k, 0.0165 * k, 0.0150 * k))))
        ell.append((P((0.070, -0.004, 0.0030)), M @ Matrix.Diagonal((0.020 * k, 0.034 * k, 0.0120 * k))))
    ell.append((P((0.036, 0.013, 0.007)), M @ Matrix.Diagonal((0.034 * k, 0.021 * k, 0.0125 * k))))
    ell.append((P((0.012, 0.0, 0.0025)), M @ Matrix.Diagonal((0.026 * k, 0.0265 * k, 0.0165 * k))))
    flaeche = [(P((a_, m_, 0.0005)), t * b_ * k, pn * c_ * k) for a_, m_, b_, c_ in
               ((-0.004, 0, 0.025, 0.0165), (0.02, 0, 0.0300, 0.0172), (0.045, 0, 0.0350, 0.0162), (0.070, 0, 0.0378, 0.0140), (0.086, 0, 0.0370, 0.0118), (0.094, 0.002, 0.031, 0.0085))]
    e = V(arm) if arm is not None else w - d * 0.06 * k
    ax = (w - e).normalized()
    ta = (t - ax * t.dot(ax)).normalized()
    pa = (pn - ax * pn.dot(ax)).normalized()
    L = (w - e).length
    rings = []
    for q in range(11):
        u = q / 10
        s = L * (1 - u)
        z = min(s / 0.22, 1)
        rings.append((e + ax * L * u, ta * (0.0265 + 0.017 * z) * k * (0.95 if alt else 1), pa * (0.0185 + 0.020 * z) * k * (0.95 if alt else 1)))
    ell.append((w, Matrix((ta, pa, ax)).transposed() @ Matrix.Diagonal((0.0265 * k, 0.0175 * k, 0.022 * k))))
    ell.append((w - ax * 0.010 * k - ta * 0.018 * k - pa * 0.0095 * k, Matrix.Identity(3) * 0.0070 * k))
    o = blob(caps, skin, voxel=voxel * k, smooth=24 if weich else 9, ell=ell, loft=[rings, flaeche])
    if naegel:
        c = skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
        nm = mat((min(c[0] * 1.10, 1), min(c[1] * 1.10, 1), min(c[2] * 1.14, 1)), 0.28)
        for pts, r_, br in [(p, _FINGER[i][2][3], 0.0058) for i, p in enumerate(ketten)] + [(dp, _DAUMEN[2][3], 0.0072)]:
            z = V(P(pts[3]) - P(pts[2])).normalized()
            if pts is dp:
                # Daumennagel zeigt vom Zeigefinger weg
                n0 = P(dp[3]) - P(ketten[0][3]) if daumen_ziel is not None and spitzen else (t * 0.55 - pn * 0.8)
            else:
                n0 = z.cross(t).normalized() * (1 if z.cross(t).dot(pn) < 0 else -1)
                n0 = (d * z.dot(pn) * -1 + pn * z.dot(d)) * -1
            n1 = (n0 - z * n0.dot(z)).normalized()
            s1 = z.cross(n1)
            blob([], nm, voxel=0, ell=[(P(pts[3]) - z * 0.0005 * k + n1 * r_ * 0.62 * k * fr, Matrix((s1, n1, z)).transposed() @ Matrix.Diagonal((br * k, r_ * 0.46 * k, 0.0072 * k)))])
    return {"finger": [[P(q) for q in p] for p in ketten], "daumen": [P(q) for q in dp], "P": P, "d": d, "t": t, "pn": pn, "w": w, "obj": o, "winkel": fing}


# ---------------------------------------------------------------- Strick
def strick(color, rough=0.95):
    m = bpy.data.materials.new("strick")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = 0.25
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 420
    n.inputs["Detail"].default_value = 5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = 0.7
    r.inputs["To Max"].default_value = 1.3
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    mx.inputs[0].default_value = color
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], mx.inputs["Scale"])
    nt.links.new(mx.outputs["Vector"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.0012
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def aermel(punkte, color, r0=0.037, r1=0.056, breit=(1, 0, 0), flach=0.8, bund=0.045, masche=0.0052, falten=0.0028, seed=1):
    """Gestrickter Ärmel vom Handgelenk (erster Punkt) den Arm hinauf. breit = Achse der breiten Seite."""
    pts = [V(p) for p in punkte]
    ls = [0]
    for a, b in zip(pts, pts[1:]):
        ls.append(ls[-1] + (b - a).length)
    L = ls[-1]
    rows = int(L / masche * 6)
    st = int(2 * math.pi * (r0 + r1) / 2 / masche)
    seg = st * 7
    rng = random.Random(seed)
    ph = [(rng.uniform(0, 6.28), rng.uniform(25, 75), rng.choice((1, 2, 2, 3)), rng.uniform(-2.5, 2.5)) for _ in range(6)]
    th = np.arange(seg) / seg * 2 * np.pi
    vs = []
    for i in range(rows + 1):
        s = L * i / rows
        j = min(max(sum(1 for q in ls if q <= s) - 1, 0), len(pts) - 2)
        u = (s - ls[j]) / max(ls[j + 1] - ls[j], 1e-6)
        c = pts[j].lerp(pts[j + 1], u)
        t0 = (pts[j + 1] - pts[j]).normalized()
        nx = (pts[min(j + 2, len(pts) - 1)] - pts[j + 1])
        nx = nx.normalized() if nx.length > 1e-6 else t0
        ax = t0.lerp(nx, u).normalized()
        a = V(breit)
        a = (a - ax * a.dot(ax)).normalized()
        b = ax.cross(a)
        R = r0 + (r1 - r0) * min(s / 0.22, 1) ** 0.8
        inb = s < bund
        if inb:
            h = 0.0016 * np.sign(np.sin(th * st / 2)) * np.abs(np.sin(th * st / 2)) ** 0.5 - 0.002
            h = h + 0.003 * math.exp(-((s - 0.0) / 0.006) ** 2) * -0.4
        else:
            fu = (th * st / (2 * np.pi)) % 1.0
            v = s / masche - 0.9 * np.abs(fu - 0.5)
            h = 0.0013 * (1 - (2 * np.abs(np.abs(fu - 0.5) * 2 - 0.5)) ** 2) * (0.35 + 0.65 * np.abs(np.sin(np.pi * v)))
            q = min((s - bund) / 0.03, 1)
            h = h + 0.005 * math.sin(math.pi * min((s - bund) / 0.05, 1)) + 0.0015 * q
            for p0, fr, m_, sk in ph:
                h = h + falten * q * 0.5 * np.sin(s * fr * 2.2 + m_ * th + p0 + sk)
        cx, sx = np.cos(th) * (R + h), np.sin(th) * (R + h) * flach
        A, B, C = np.array(a), np.array(b), np.array(c)
        vs.append(C + cx[:, None] * A + sx[:, None] * B)
    vs = np.concatenate(vs)
    idx = np.arange(seg)
    nxt = (idx + 1) % seg
    fs = np.concatenate([np.stack((i * seg + idx, i * seg + nxt, (i + 1) * seg + nxt, (i + 1) * seg + idx), 1) for i in range(rows)])
    me = bpy.data.meshes.new("aermel")
    me.from_pydata(vs.tolist(), [], fs.tolist())
    me.update()
    me.shade_smooth()
    me.materials.append(strick(color))
    o = bpy.data.objects.new("aermel", me)
    bpy.context.scene.collection.objects.link(o)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.004
    so.offset = -1
    return o


def haargummi(H, abstand=0.006, r=0.0032, k=1.0):
    """Schwarzes Haargummi am Handgelenk einer hand()."""
    w, d, t, pn = H["w"], H["d"], H["t"], H["pn"]
    n = 40
    m = mat((0.006, 0.006, 0.007), 0.85, bump=0.6, scale=600)
    path([w - d * abstand + (t * math.cos(2 * math.pi * i / n) * (0.0262 + r * 0.6) + pn * math.sin(2 * math.pi * i / n) * (0.0182 + r * 0.6)) * k
          + d * 0.0016 * math.sin(6 * math.pi * i / n) for i in range(n + 1)], r * k, m)


def mit_haenden(figur, links=None, rechts=None, k=0.98, skin=SKIN, gummi=False, **kw):
    """Figur aus kit.py, aber mit den ausgearbeiteten Händen. links/rechts: Argumente für hand()."""
    vorher = set(bpy.data.objects)
    J = figur(**kw)
    for o in set(bpy.data.objects) - vorher:
        for md in o.modifiers:
            if md.type == "REMESH" and abs(md.voxel_size - 0.0055) < 1e-6:
                bpy.data.objects.remove(o)
                break
    hm = haut(skin)
    for s, a in (("l", links or {}), ("r", rechts or {})):
        a = dict(a)
        w, e = J["hand_" + s], J["elbow_" + s]
        d = a.pop("d", None) or (w - e)
        pn = a.pop("pn", None) or (V((0, 0, -1)) if abs((w - e).normalized().z) < 0.8 else J["r"] * (1 if s == "l" else -1))
        H = hand(w, d, pn, s, k=k, skin=hm, arm=w + (e - w).normalized() * 0.08, voxel=0.002, **a)
        J["H" + s] = H
        if gummi and s == "l":
            haargummi(H, r=0.0042, k=k)
    return J


# ---------------------------------------------------------------- Raum
def mauer(color=(0.30, 0.26, 0.21), fuge=(0.10, 0.085, 0.07), plane="xz", stein=(0.25, 0.085)):
    """Alte, einmal gekalkte Ziegelwand."""
    m = tiles(color, fuge, 0.2, 0.92, 0.5, plane)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = next(n for n in nt.nodes if n.type == "TEX_BRICK")
    br.inputs["Brick Width"].default_value = stein[0]
    br.inputs["Row Height"].default_value = stein[1]
    br.inputs["Mortar Size"].default_value = 0.007
    br.inputs["Mortar Smooth"].default_value = 0.6
    br.inputs["Color2"].default_value = (*[c * 0.62 for c in color], 1)
    g = next(n for n in nt.nodes if n.type == "NEW_GEOMETRY")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.0
    n1.inputs["Detail"].default_value = 8
    nt.links.new(g.outputs["Position"], n1.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.45, 1.25
    nt.links.new(n1.outputs["Fac"], r.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    nt.links.new(br.outputs["Color"], mx.inputs[0])
    nt.links.new(r.outputs["Result"], mx.inputs["Scale"])
    nt.links.new(mx.outputs["Vector"], b.inputs["Base Color"])
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 28
    n2.inputs["Detail"].default_value = 6
    nt.links.new(g.outputs["Position"], n2.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "SUBTRACT"
    nt.links.new(n2.outputs["Fac"], ad.inputs[0])
    nt.links.new(br.outputs["Fac"], ad.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.8
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(ad.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def staubmat(color, rough=0.5, metal=0.0, staub=0.0):
    """Material, auf dem oben Staub liegt."""
    if not staub:
        return mat(color, rough, metal)
    m = bpy.data.materials.new("staub")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Normal"], s.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 22
    n.inputs["Detail"].default_value = 9
    nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.1, 0.9
    nt.links.new(s.outputs["Z"], r.inputs["Value"])
    r2 = nt.nodes.new("ShaderNodeMapRange")
    r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = 0.3, 0.65
    r2.inputs["To Min"].default_value = 0.45
    nt.links.new(n.outputs["Fac"], r2.inputs["Value"])
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    nt.links.new(r.outputs[0], mu.inputs[0])
    nt.links.new(r2.outputs[0], mu.inputs[1])
    mu2 = nt.nodes.new("ShaderNodeMath")
    mu2.operation = "MULTIPLY"
    nt.links.new(mu.outputs[0], mu2.inputs[0])
    mu2.inputs[1].default_value = staub
    mi = nt.nodes.new("ShaderNodeMix")
    mi.data_type = "RGBA"
    mi.inputs["A"].default_value = (*color, 1)
    mi.inputs["B"].default_value = (0.36, 0.33, 0.28, 1)
    nt.links.new(mu2.outputs[0], mi.inputs["Factor"])
    nt.links.new(mi.outputs["Result"], b.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough, 0.98
    nt.links.new(mu2.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal * (1 - staub)
    return m


TX, TY, TZ = 0.72, 0.0, 0.78      # Werktisch: Mitte x, Mitte y, Höhe der Platte
WANDY = 2.3                        # Rückwand
TREPPE = (-2.08, -1.12)            # Treppenöffnung von x bis x
STUFE = (0.27, 0.18)               # Tiefe, Höhe


def keller(tuerlicht=WARM, staerke=6.0, staub=0.0):
    """Kellerraum. Treppe hinten links, Regal an der Rückwand rechts, Tür oben an der Treppe."""
    w1, w2 = mauer(), mauer(plane="yz")
    boden = mat((0.13, 0.115, 0.10), 0.75, bump=0.5, var=0.35, scale=5)
    box((0, 1, -0.05), (7.4, 9, 0.1), boden)
    x0, x1 = TREPPE
    H = 2.45
    box(((x1 + 3.4) / 2, WANDY + 0.1, H / 2), (3.4 - x1, 0.2, H), w1)
    box(((x0 - 3.0) / 2, WANDY + 0.1, H / 2), (x0 + 3.0, 0.2, H), w1)
    box(((x0 + x1) / 2, WANDY + 0.1, 2.32), (x1 - x0, 0.2, 0.26), w1)
    box(((x0 + x1) / 2, WANDY + 0.09, 2.16), (x1 - x0 + 0.3, 0.24, 0.12), mat(tuple(c * 0.6 for c in WOOD), 0.8, bump=0.4, var=0.4, scale=8))
    box((3.45, 0, H / 2), (0.1, 5, H), w2)
    box((-3.05, 0, H / 2), (0.1, 5, H), w2)
    box((0.2, 0, H + 0.05), (6.6, 5, 0.1), mat((0.10, 0.085, 0.07), 0.95, bump=0.4))
    for y in (-1.2, -0.2, 0.8, 1.8):
        box((0.2, y, H - 0.09), (6.6, 0.14, 0.18), mat(tuple(c * 0.55 for c in WOOD), 0.85, bump=0.5, var=0.4, scale=7))
    # Treppe
    d, h = STUFE
    st = mat((0.17, 0.14, 0.11), 0.8, bump=0.4, var=0.3, scale=9)
    n = 11
    for i in range(n):
        y = WANDY + 0.05 + i * d
        box(((x0 + x1) / 2, y + d / 2 + 0.6, (i + 1) * h / 2), (x1 - x0, d + 1.2, (i + 1) * h), st, bevel=0.008)
    ye, ze = WANDY + 0.05 + n * d, n * h
    for x in (x0 - 0.06, x1 + 0.06):
        box((x, (WANDY + 0.2 + ye + 1.2) / 2, 2.2), (0.12, ye + 1.0 - WANDY, 4.4), w2)
    box(((x0 + x1) / 2, ye + 1.15, 3.2), (x1 - x0 + 0.4, 0.1, 3.0), mat(tuerlicht, emit=staerke))
    box(((x0 + x1) / 2, ye + 0.02, ze + 2.45), (x1 - x0 + 0.2, 0.1, 0.9), w1)
    # Geländer
    ho = mat((0.10, 0.055, 0.03), 0.5, var=0.3, scale=10)
    tube((x1 - 0.07, WANDY + 0.10, 0.98), (x1 - 0.07, ye, 0.98 + (ye - WANDY - 0.10) * h / d), 0.02, ho)
    # Rohr an der Wand
    ro = mat((0.16, 0.10, 0.07), 0.5, 0.6, bump=0.2)
    tube((x1 + 0.35, WANDY - 0.06, 0.0), (x1 + 0.35, WANDY - 0.06, H), 0.028, ro)
    tube((x1 + 0.35, WANDY - 0.06, 2.12), (3.4, WANDY - 0.06, 2.12), 0.022, ro)


def werktisch(staub=0.0):
    m = staubmat(tuple(c * 0.85 for c in WOOD), 0.55, 0, staub) if staub else mat(tuple(c * 0.85 for c in WOOD), 0.45, bump=0.25, var=0.4, scale=7)
    box((TX, TY, TZ - 0.03), (2.0, 0.78, 0.06), m, bevel=0.006)
    b = mat(tuple(c * 0.5 for c in WOOD), 0.7, bump=0.3)
    for sx in (-0.92, 0.92):
        for sy in (-0.32, 0.32):
            box((TX + sx, TY + sy, (TZ - 0.06) / 2), (0.08, 0.08, TZ - 0.06), b)
    box((TX, TY + 0.32, 0.3), (1.8, 0.04, 0.1), b)


def regal(x=0.95, z=1.30, breite=1.25, schachteln=True, staub=0.0):
    """Wandregal mit zwei Brettern. Mit oder ohne die zwei weißen Schachteln."""
    m = staubmat((0.20, 0.12, 0.07), 0.6, 0, staub) if staub else mat((0.20, 0.12, 0.07), 0.6, bump=0.3, var=0.3, scale=8)
    y = WANDY - 0.15
    for zz in (z, z + 0.42):
        box((x, y, zz), (breite, 0.26, 0.03), m, bevel=0.003)
        for sx in (-0.42, 0.42):
            box((x + sx * breite, WANDY - 0.03, zz - 0.09), (0.025, 0.02, 0.17), mat(BLACK, 0.5))
            tube((x + sx * breite, WANDY - 0.03, zz - 0.16), (x + sx * breite, y - 0.08, zz - 0.02), 0.009, mat(BLACK, 0.5))
    if schachteln:
        for sx, r in ((-0.17, -3), (0.10, 4)):
            c = V((x + sx, y - 0.02, z + 0.015 + 0.055))
            box(c, (0.24, 0.15, 0.11), mat((0.82, 0.83, 0.82), 0.6), (0, 0, r), bevel=0.004)
            box(c + V((0, 0, 0.045)), (0.246, 0.156, 0.03), mat((0.88, 0.89, 0.88), 0.55), (0, 0, r), bevel=0.004)


def lampe(fuss, kopf, ziel, an=True, staub=0.0, energie=30, winkel=95, farbe=WARM):
    """Alte Gelenklampe mit Blechschirm. Beleuchtet das Ziel."""
    m = staubmat((0.05, 0.11, 0.09), 0.35, 0.2, staub)
    f, k_, z = V(fuss), V(kopf), V(ziel)
    cyl(f + V((0, 0, 0.012)), 0.085, 0.024, m, r2=0.075)
    e = (f + k_) / 2 + V(((f.x - k_.x) * 0.35, 0.03, 0.10))
    d = (z - k_).normalized()
    hinten = k_ - d * 0.10
    tube(f + V((0, 0, 0.02)), e, 0.007, mat(STEEL, 0.35, 0.9))
    tube(e, hinten, 0.007, mat(STEEL, 0.35, 0.9))
    ball(e, 0.014, m)
    rings = [(-0.115, 0.018), (-0.095, 0.030), (-0.06, 0.036), (-0.045, 0.045), (0.0, 0.072), (0.035, 0.085), (0.040, 0.087)]
    q = d.to_track_quat("Z", "Y")
    seg = 40
    vs = [k_ + q @ V((math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r, a)) for a, r in rings for i in range(seg)]
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(rings) - 1) for i in range(seg)]
    fs.append(tuple(reversed(range(seg))))
    o = _obj_kit("schirm", vs, fs, m)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.003
    if an:
        ball(k_ + d * 0.0, 0.026, mat((1.0, 0.72, 0.42), emit=22))
        spot(k_ + d * 0.045, z, energie, farbe, angle=winkel, blend=0.7, r=0.045)
    else:
        ball(k_ + d * 0.0, 0.026, mat((0.6, 0.6, 0.55), 0.2))


_obj_kit = kit._obj


def mikroskop(pos, yaw=0, staub=0.0):
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    w, s = staubmat((0.42, 0.42, 0.40), 0.35, 0, staub), staubmat((0.03, 0.03, 0.032), 0.4, 0, staub)
    A = lambda x, y, z: p + q @ V((x, y, z))
    box(A(0, 0, 0.02), (0.15, 0.20, 0.04), w, (0, 0, yaw), bevel=0.012)
    box(A(0, -0.07, 0.15), (0.05, 0.05, 0.26), w, (0, 0, yaw), bevel=0.012)
    box(A(0, 0.02, 0.125), (0.12, 0.12, 0.012), s, (0, 0, yaw), bevel=0.002)
    box(A(0, -0.02, 0.275), (0.055, 0.15, 0.05), w, (0, 0, yaw), bevel=0.012)
    tube(A(0, 0.02, 0.24), A(0, 0.02, 0.17), 0.013, s, 0.009)
    tube(A(0, 0.02, 0.28), A(0, -0.075, 0.385), 0.019, s)
    tube(A(0, -0.075, 0.385), A(0, -0.10, 0.413), 0.014, s)
    for sx in (-1, 1):
        cyl(A(sx * 0.04, -0.07, 0.10), 0.022, 0.02, s, rot=(0, 90, yaw))


def reagenzglaeser(pos, yaw=0, staub=0.0, voll=(1, 0, 1, 1, 0)):
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    h = staubmat((0.30, 0.19, 0.10), 0.6, 0, staub)
    for z in (0.012, 0.075):
        box(p + V((0, 0, z)), (0.20, 0.05, 0.010), h, (0, 0, yaw), bevel=0.002)
    for sx in (-0.095, 0.095):
        box(p + q @ V((sx, 0, 0.045)), (0.010, 0.05, 0.09), h, (0, 0, yaw), bevel=0.002)
    for i, v in enumerate(voll):
        c = p + q @ V((-0.07 + i * 0.035, 0, 0.02))
        glas(c, 0.0095, 0.115, 0)
        if v:
            cyl(c + V((0, 0, 0.035)), 0.0075, 0.05, mat((0.10, 0.5, 0.2), 0.1, emit=0.15))


def flasche(pos, r=0.032, h=0.12, farbe=(0.16, 0.06, 0.02), staub=0.0):
    p = V(pos)
    m = staubmat(farbe, 0.15, 0, staub)
    prof = [(0, r * 0.95), (0.004, r), (h * 0.62, r), (h * 0.74, r * 0.75), (h * 0.80, r * 0.42), (h * 0.93, r * 0.40)]
    seg = 28
    vs = [p + V((math.cos(2 * math.pi * i / seg) * q, math.sin(2 * math.pi * i / seg) * q, z)) for z, q in prof for i in range(seg)]
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
    fs += [tuple(reversed(range(seg))), tuple((len(prof) - 1) * seg + i for i in range(seg))]
    _obj_kit("flasche", vs, fs, m)
    cyl(p + V((0, 0, h * 0.95)), r * 0.5, h * 0.12, staubmat((0.02, 0.02, 0.02), 0.5, 0, staub))
    cyl(p + V((0, 0, h * 0.32)), r * 1.01, h * 0.30, staubmat((0.6, 0.55, 0.42), 0.8, 0, staub))


def heft(pos, yaw=0, staub=0.0):
    p = V(pos)
    q = Matrix.Rotation(math.radians(yaw), 3, "Z")
    for sx in (-1, 1):
        box(p + q @ V((sx * 0.078, 0, 0.006)), (0.155, 0.21, 0.010), staubmat((0.62, 0.57, 0.45), 0.9, 0, staub), (0, sx * 2, yaw), bevel=0.002)
    for i in range(9):
        for sx in (-1, 1):
            box(p + q @ V((sx * 0.078, 0.075 - i * 0.018, 0.0135)), (0.11 - 0.02 * ((i * 7 + sx) % 3), 0.0012, 0.0006), mat((0.05, 0.06, 0.14), 0.9), (0, sx * 2, yaw))


def geraete(staub=0.0):
    """Alles, was dauerhaft auf dem Werktisch steht."""
    mikroskop((1.28, 0.12, TZ), 205, staub)
    reagenzglaeser((0.98, 0.20, TZ), 6, staub)
    flasche((0.80, 0.29, TZ), staub=staub)
    flasche((0.72, 0.31, TZ), 0.026, 0.10, (0.25, 0.27, 0.25), staub)
    flasche((1.10, 0.31, TZ), 0.036, 0.15, (0.16, 0.06, 0.02), staub)


# ---------------------------------------------------------------- Rosen
def _bluetenmat(rand, mitte, translu=0.35, samt=0.35):
    """Samtige Blütenblätter, Farbe aus dem Attribut 'ton' (0 = mitte, 1 = rand)."""
    m = bpy.data.materials.new("bluete")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55 if samt else 0.75
    b.inputs["Specular IOR Level"].default_value = 0.5 if samt else 0.12
    b.inputs["Sheen Weight"].default_value = samt
    b.inputs["Sheen Roughness"].default_value = 0.4
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "ton"
    mi = nt.nodes.new("ShaderNodeMix")
    mi.data_type = "RGBA"
    mi.inputs["A"].default_value = (*mitte, 1)
    mi.inputs["B"].default_value = (*rand, 1)
    nt.links.new(a.outputs["Fac"], mi.inputs["Factor"])
    nt.links.new(mi.outputs["Result"], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(mi.outputs["Result"], tr.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader")
    ms.inputs[0].default_value = translu
    nt.links.new(b.outputs[0], ms.inputs[1])
    nt.links.new(tr.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def _matt(color):
    m = mat(color, 0.85)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.15
    return m


def _netz(o, werte):
    at = o.data.attributes.new("ton", "FLOAT", "POINT")
    at.data.foreach_set("value", [float(x) for x in werte])


def rosenblatt(c, Q, L, breit, phis, r0, rng, m, adern=None, knitter=0.0, nu=18, nv=16):
    """Ein Blütenblatt. phis = Neigung zur Achse unten, Mitte, oben (Grad)."""
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    amp = 0.04 + knitter
    p0, p1, p2 = [math.radians(a) for a in phis]
    N = 24
    prof = [(r0, 0.0)]
    for i in range(N):
        v = (i + 0.5) / N
        w = p0 + (p1 - p0) * min(v / 0.5, 1) if v < 0.5 else p1 + (p2 - p1) * ((v - 0.5) / 0.5) ** 1.6
        prof.append((prof[-1][0] + math.sin(w) * L / N, prof[-1][1] + math.cos(w) * L / N))

    def f(u, v):
        spitze = 1 - 0.20 * abs(u) ** 2.6 + 0.025 * math.exp(-(u / 0.16) ** 2)
        ve = max(v * spitze, 0)
        q = min(ve * N, N - 1e-6)
        i = int(q)
        r = prof[i][0] + (prof[i + 1][0] - prof[i][0]) * (q - i)
        z = prof[i][1] + (prof[i + 1][1] - prof[i][1]) * (q - i)
        half = breit * (0.42 + 0.58 * math.sin(min(ve * 1.55 + 0.05, 1.57)) ** 0.8)
        s = u * half
        R = max(r, 0.35 * breit + 0.002)
        a = s / R
        r += (0.10 * abs(u) ** 2.5 * v ** 2 + amp * v ** 2.5 * (math.sin(3.1 * u + ph[0]) + 0.6 * math.sin(6.3 * u + ph[1]))) * L * 0.5
        z += amp * v ** 2.5 * math.sin(4.7 * u + ph[2]) * L * 0.35 - 0.05 * L * abs(u) ** 2 * v
        # Blatt liegt auf einem Kreisbogen mit Radius R, dessen Scheitel bei r liegt
        x = r - R + R * math.cos(a)
        y = R * math.sin(a)
        return V(c) + Q @ V((x, y, z))
    vs, ton = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu * 2 - 1, j / nv
            vs.append(f(u, v))
            if adern:
                d = min(abs(u - k_ * v ** 0.75) for k_ in (-0.9, -0.55, -0.22, 0.12, 0.45, 0.8))
                ton.append(min(1, 0.9 * math.exp(-(d / 0.075) ** 2) + 0.75 * max(0, (v - 0.80) / 0.20) ** 1.5 + 0.7 * max(0, 1 - v / 0.25) + 0.5 * max(0, abs(u) - 0.85) / 0.15))
            else:
                ton.append(min(1, 0.75 * max(0, 1 - v / 0.55) + 0.35 * max(0, (v - 0.85) / 0.15)))
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = _obj_kit("rosenblatt", vs, fs, m)
    _netz(o, ton)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.0005
    sf = o.modifiers.new("u", "SUBSURF")
    sf.levels = sf.render_levels = 1
    if adern:
        for k_ in (-0.9, -0.55, -0.22, 0.12, 0.45, 0.8):
            pts = [f(max(-1, min(1, k_ * (v / 10) ** 0.75 + 0.02 * math.sin(v * 1.9 + k_ * 9))), v / 10) for v in range(1, 11)]
            blob([(pts[i], pts[i + 1], 0.0012 * (1 - 0.07 * i), 0.0012 * (1 - 0.07 * (i + 1))) for i in range(9)], adern, voxel=0)
            for v0, sg in ((3, 1), (5, -1), (7, 1)):
                b0 = k_ * (v0 / 10) ** 0.75 + 0.02 * math.sin(v0 * 1.9 + k_ * 9)
                pts = [f(max(-1, min(1, b0 + sg * 0.05 * t)), min(1, v0 / 10 + 0.045 * t)) for t in range(4)]
                blob([(pts[i], pts[i + 1], 0.0006, 0.0005) for i in range(3)], adern, voxel=0)
    return o


def rosenlaub(c, richtung, m, L=0.05, haengt=0.0, adern=None):
    """Gezacktes Rosenblatt am Stiel."""
    d = V(richtung).normalized()
    s = d.cross(V((0, 0, 1)))
    s = s.normalized() if s.length > 1e-3 else V((1, 0, 0))
    n = s.cross(d).normalized()
    nv, nu = 26, 8
    vs = []
    for j in range(nv + 1):
        v = j / nv
        w = 0.32 * L * math.sin(math.pi * v ** 0.80) ** 0.85 * (1 + 0.10 * (1 if j % 2 else -1) * (0.1 < v < 0.97))
        mitte = V(c) + d * L * v - V((0, 0, 1)) * haengt * L * v ** 2 - n * 0.12 * L * v ** 2
        for i in range(nu + 1):
            u = i / nu * 2 - 1
            vs.append(mitte + s * w * u + n * (abs(u) * w * 0.28 + 0.02 * L * math.sin(v * 14) * abs(u)))
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = _obj_kit("laub", vs, fs, m)
    if adern:
        mid = [vs[j * (nu + 1) + nu // 2] + n * 0.0004 for j in range(0, nv + 1, 2)]
        path(mid, 0.0009, adern)
        for j in range(4, nv - 3, 4):
            for i in (0, nu):
                path([vs[j * (nu + 1) + nu // 2], (vs[j * (nu + 1) + nu // 2] + vs[(j + 2) * (nu + 1) + i]) / 2 + n * 0.0006, vs[(j + 2) * (nu + 1) + i]], 0.0006, adern)
    return o


def kurve(punkte, n=8):
    """Weiche Linie durch die Punkte (Catmull-Rom)."""
    p = [V(q) for q in punkte]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def rose_schoen(base, spitze, state="bluehend", s=1.0, schwarz=False, seed=1, dreh=0, blaetter=((0.40, 200), (0.58, 20)), achse=None):
    """Gartenrose mit gewundener Blüte. base = Stielende, spitze = Punkt unter der Blüte.

    state: bluehend, halb, welk. schwarz=True: dunkel mit schwarzen Adern. Gibt die Blütenmitte zurück.
    """
    rng = random.Random(seed)
    b, t = V(base), V(spitze)
    ad = mat((0.002, 0.002, 0.003), 0.42) if schwarz else None
    gr = _matt((0.010, 0.010, 0.008)) if schwarz else mat((0.05, 0.15, 0.035), 0.55, bump=0.1, scale=90, var=0.2)
    if schwarz:
        m = _bluetenmat((0.0015, 0.0012, 0.0015), (0.060, 0.003, 0.006), 0.06, 0.0)
    elif state == "welk":
        m = _bluetenmat((0.10, 0.035, 0.018), (0.34, 0.03, 0.03), 0.25)
    else:
        m = _bluetenmat((0.34, 0.004, 0.014), (0.72, 0.016, 0.035), 0.32)
    L = (t - b).length
    qz = (t - b).normalized()
    ax = V(achse).normalized() if achse is not None else (qz * 0.6 + V((0, 0, 0.4))).normalized()
    pts = [b, b.lerp(t, 0.35) + V((0.004, 0.003, 0)), b.lerp(t, 0.7) + V((-0.003, 0, 0))]
    if state == "welk":
        ax = V(achse).normalized() if achse is not None else V((0.75, -0.1, -0.65)).normalized()
        h = V((ax.x, ax.y, 0)).normalized()
        pts += [t - h * 0.012 - V((0, 0, 0.012)), t + V((0, 0, 0.003)), t + h * 0.014 - V((0, 0, 0.002)), t + h * 0.022 - V((0, 0, 0.014))]
    else:
        pts += [t]
    pts = kurve(pts)
    path(pts, 0.0024 * s, gr)
    kopf = pts[-1]
    for i in range(6):  # Dornen
        q = pts[int(len(pts) * (0.30 + 0.07 * i))]
        w = rng.uniform(0, 6.28)
        tube(q, q + V((math.cos(w), math.sin(w), -0.25)) * 0.008, 0.0016, gr, 0.0003)
    for h_, w_ in blaetter:
        q = b.lerp(t, h_)
        w = math.radians(w_)
        r = V((math.cos(w), math.sin(w), -0.25 if (schwarz or state == "welk") else 0.45)).normalized()
        e = q + r * 0.035
        path([q, q + r * 0.018 + V((0, 0, 0.003)), e], 0.0012, gr)
        hg = 0.9 if (schwarz or state == "welk") else 0.25
        rosenlaub(e, r, gr, 0.055 * s, hg, ad)
        for sg in (-1, 1):
            r2 = V((math.cos(w + sg * 1.05), math.sin(w + sg * 1.05), r.z)).normalized()
            rosenlaub(q + r * 0.026, r2, gr, 0.040 * s, hg, ad)
    Q = ax.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(dreh), 3, "Z")
    blob([], gr, voxel=0, ell=[(kopf + ax * 0.002 * s, Q @ Matrix.Diagonal((0.0075 * s, 0.0075 * s, 0.009 * s)))])
    c = kopf + ax * 0.006 * s
    for i in range(5):  # Kelch
        QQ = Q @ Matrix.Rotation(2 * math.pi * i / 5, 3, "Z")
        r = QQ @ V((1, 0, 0.10 if state == "bluehend" else 0.8)) - (V((0, 0, 0.2)) if state == "bluehend" else V((0, 0, 0)))
        rosenlaub(kopf + ax * 0.003 * s, r, gr, 0.026 * s, 0.4)
    n = {"bluehend": 27, "halb": 14, "welk": 14}[state]
    for i in range(n):
        q = i / (n - 1)
        w = i * 2.39996 + rng.uniform(-0.12, 0.12)
        QQ = Q @ Matrix.Rotation(w, 3, "Z")
        if state == "bluehend":
            Lp = (0.024 + 0.019 * q ** 0.7) * s
            br = (0.011 + 0.012 * q ** 0.8) * s
            phis = (28 + 52 * q, -6 + 34 * q ** 1.1, 2 + 96 * q ** 1.3)
            r0 = 0.0012 * s
            kn = 0.015
        elif state == "halb":
            Lp = (0.028 + 0.012 * q) * s
            br = (0.010 + 0.0105 * q) * s
            phis = (24 + 34 * q, -7 + 12 * q, 2 + 44 * q ** 2)
            r0 = 0.001 * s
            kn = 0.01
        else:
            Lp = (0.026 + 0.014 * q) * s
            br = (0.009 + 0.008 * q) * s
            phis = (26 + 40 * q, -4 + 26 * q + rng.uniform(-6, 10), -25 + 60 * q + rng.uniform(-20, 20))
            r0 = 0.001 * s
            kn = 0.11
        rosenblatt(c, QQ, Lp * rng.uniform(0.95, 1.05), br, phis, r0, rng, m, ad if (schwarz and q > 0.25) else None, kn)
    return c + ax * 0.02 * s


# ---------------------------------------------------------------- Taschenlampe, Staub
def taschenlampe(vorn, richtung, energie=40, winkel=30, farbe=(1.0, 0.93, 0.80), blend=0.35, laenge=0.17):
    """Schwarze Taschenlampe, vorn = Mitte der Linse. Gibt die Mitte des Griffs zurück."""
    a, d = V(vorn), V(richtung).normalized()
    m = mat((0.015, 0.015, 0.017), 0.35, 0.4)
    tube(a - d * 0.045, a - d * laenge, 0.0145, m)
    tube(a - d * 0.050, a - d * 0.022, 0.0165, m, 0.023)
    q = d.to_track_quat("Z", "Y")
    seg = 40
    vs = [a + q @ V((math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r, z)) for z, r in ((-0.03, 0.0235), (0.004, 0.0250), (0.004, 0.0215), (-0.004, 0.0205)) for i in range(seg)]
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(3) for i in range(seg)]
    _obj_kit("kopf", vs, fs, m)
    cyl(a - d * 0.004, 0.0205, 0.002, mat(farbe, emit=30)).rotation_euler = q.to_euler()
    spot(a + d * 0.006, a + d, energie, farbe, angle=winkel, blend=blend, r=0.014)
    return a - d * (laenge * 0.62)


def staubkoerner(a, richtung, laenge, winkel, n=140, seed=4, r=(0.0004, 0.0011)):
    """Schwebende Staubkörner im Lichtkegel."""
    rng = random.Random(seed)
    d = V(richtung).normalized()
    q = d.to_track_quat("Z", "Y")
    m = mat((0.8, 0.75, 0.65), 0.9)
    for _ in range(n):
        s = laenge * (0.12 + 0.88 * rng.random() ** 0.8)
        R = s * math.tan(math.radians(winkel / 2)) * math.sqrt(rng.random()) * 0.95
        w = rng.uniform(0, 6.283)
        ball(V(a) + q @ V((math.cos(w) * R, math.sin(w) * R, s)), rng.uniform(*r), m)


def lichtkegel(a, richtung, laenge, winkel, density=0.35, farbe=(0.9, 0.88, 0.82)):
    """Dichterer Dunst genau im Strahl, damit man den Kegel sieht."""
    o = dunst((0, 0, 0), (1, 1, 1), density, farbe)
    m = o.data.materials[0]
    bpy.data.objects.remove(o)
    d = V(richtung).normalized()
    q = d.to_track_quat("Z", "Y")
    R = laenge * math.tan(math.radians(winkel / 2)) * 1.05
    seg = 48
    vs = [V(a) + q @ V((math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r, z)) for z, r in ((0.004, 0.021), (laenge, R)) for i in range(seg)]
    fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(reversed(range(seg))), tuple(seg + i for i in range(seg))]
    return _obj_kit("kegel", vs, fs, m, smooth=False)


def hocker(x, y, h=0.51):
    cyl((x, y, h - 0.02), 0.17, 0.04, mat(WOOD, 0.5, var=0.3, scale=9))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube((x + sx * 0.10, y + sy * 0.10, h - 0.03), (x + sx * 0.15, y + sy * 0.15, 0.0), 0.016, mat(WOOD, 0.5))


# ================================================================ Ergänzungen für v5
def puppe(rolle, links=None, rechts=None, k=1.0, skin=SKIN, voxel=0.002, **kw):
    """Figur mit ausgearbeiteten Händen, auch mit nackten Unterarmen (sleeves=False).

    links/rechts: Argumente für hand(). J["haut"] enthält danach die sichtbaren Hautteile, damit adern() darauf wächst:
    J["haut_l"], J["haut_r"] die Arme, J["haut_kopf"] der Kopf. J["Hl"], J["Hr"] sind die Hände."""
    vorher = set(bpy.data.objects)
    J = rolle(**kw)
    bpy.data.objects.remove(J["haut"][0])
    kopf = J["haut"][1:]
    if kw.get("trauer"):  # schwarze Strumpfhose zum Trauerkleid
        for o in set(bpy.data.objects) - vorher - set(kopf):
            if o.type == "MESH" and o.data.materials and o.data.materials[0] == mat(skin, 0.55, bump=0.05, scale=90):
                o.data.materials[0] = mat((0.020, 0.019, 0.022), 0.55)
    nackt = not kw.get("sleeves", not kw.get("trauer", False))
    hm = haut(skin)
    teile = {}
    for s, a in (("l", links or {}), ("r", rechts or {})):
        a = dict(a)
        w, e = J["hand_" + s], J["elbow_" + s]
        d = a.pop("d", None) or (w - e)
        pn = a.pop("pn", None) or (V((0, 0, -1)) if abs((w - e).normalized().z) < 0.8 else J["r"] * (1 if s == "l" else -1))
        H = hand(w, d, pn, s, k=k, skin=hm, arm=e if nackt else w + (e - w).normalized() * 0.08, voxel=voxel, **a)
        J["H" + s] = H
        teile[s] = H["obj"]
    J["haut_l"], J["haut_r"], J["haut_kopf"] = [teile["l"]], [teile["r"]], kopf
    J["haut"] = [teile["l"], teile["r"]] + kopf
    return J


def krempel(J, s, color, k=1.0, weg=0.05, r=0.050):
    """Hochgeschobener Ärmel: Stoffwulst am Ellbogen."""
    e, w = J["elbow_" + s], J["hand_" + s]
    d = (w - e).normalized()
    m = mat(color, 0.92, bump=0.35, scale=220, var=0.05)
    blob([(e - d * 0.01, e + d * weg * k, 0.049 * k, r * k), (e + d * (weg - 0.018) * k, e + d * weg * k, (r + 0.004) * k, (r + 0.003) * k), (e, e + d * 0.001, 0.0545 * k, 0.0545 * k)], m, voxel=0.004, smooth=4)


def rauch(start, h=0.45, seed=1, breite=0.035, staerke=0.35, wind=(0.03, 0.0), farbe=(0.85, 0.86, 0.9)):
    """Zigarettenrauch: dünne, sich drehende Schleier, unten schmal, oben breit und zerfasert."""
    rng = random.Random(seed)
    m = bpy.data.materials.new("rauch")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    N, K = nt.nodes.new, nt.links.new
    at = N("ShaderNodeAttribute")
    at.attribute_name = "ton"
    tl, df, tr, mx, ad = N("ShaderNodeBsdfTranslucent"), N("ShaderNodeBsdfDiffuse"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeMixShader")
    for x in (tl, df):
        x.inputs["Color"].default_value = (*farbe, 1)
    ad.inputs[0].default_value = 0.5
    K(tl.outputs[0], ad.inputs[1])
    K(df.outputs[0], ad.inputs[2])
    n = N("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 26
    n.inputs["Detail"].default_value = 3
    tc = N("ShaderNodeTexCoord")
    K(tc.outputs["Object"], n.inputs["Vector"])
    mu = N("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    K(at.outputs["Fac"], mu.inputs[0])
    K(n.outputs["Fac"], mu.inputs[1])
    K(mu.outputs[0], mx.inputs[0])
    K(tr.outputs[0], mx.inputs[1])
    K(ad.outputs[0], mx.inputs[2])
    K(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    s0 = V(start)
    for b in range(3):
        p1, p2, p3 = (rng.uniform(0, 6.28) for _ in range(3))
        nv, nu = 90, 8
        vs, ton = [], []
        for j in range(nv + 1):
            t = j / nv
            c = s0 + V((wind[0] * t + 0.040 * t ** 1.3 * math.sin(9 * t + p1 * 0.2) + 0.012 * t * math.sin(23 * t + p2), wind[1] * t + 0.030 * t ** 1.3 * math.cos(8 * t + p2 * 0.2), h * t))
            w = 0.0015 + breite * t ** 1.2 * (0.7 + 0.3 * math.sin(11 * t + p3))
            a = p3 * 0.3 + 5.0 * t + 0.8 * math.sin(6 * t + p1)
            q = V((math.cos(a), math.sin(a), 0))
            for i in range(nu + 1):
                u = i / nu * 2 - 1
                vs.append(c + q * w * u + V((0, 0, 0.01 * t * math.sin(3 * u + p1))))
                ton.append(staerke * (1 - abs(u) ** 2) * (1 - t) ** 0.8 * min(1, 0.55 + 3 * (0.4 - t)) if t < 0.95 else 0)
        fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        o = _obj_kit("rauch", vs, fs, m)
        _netz(o, [max(x, 0) for x in ton])
        o.visible_shadow = False


def aschenbecher(pos, yaw=0, r=0.062, brennt=True, stummel=3):
    """Glasaschenbecher mit Stummeln und einer glimmenden Zigarette am Rand. Gibt die Glut zurück."""
    p = V(pos)
    n = 40
    m = mat((0.10, 0.13, 0.12), 0.12)
    prof = ((r * 0.9, 0), (r, 0.012), (r, 0.030), (r * 0.86, 0.030), (r * 0.74, 0.010))
    vs = [p + V((math.cos(2 * math.pi * i / n) * q, math.sin(2 * math.pi * i / n) * q, z)) for q, z in prof for i in range(n)]
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    fs += [tuple(reversed(range(n))), tuple((len(prof) - 1) * n + i for i in range(n))]
    _obj_kit("ascher", vs, fs, m)
    ball(p + V((0, 0, 0.009)), 0.030, mat((0.16, 0.155, 0.15), 1.0, bump=0.8, scale=120), (1, 1, 0.16))
    rng = random.Random(3)
    for i in range(stummel):
        w = rng.uniform(0, 6.28)
        zigarette(p + V((math.cos(w) * 0.022, math.sin(w) * 0.022, 0.018)), (math.cos(w + 2.4), math.sin(w + 2.4), 0.12), 0.034, False)
    q = Matrix.Rotation(math.radians(yaw), 3, "Z")
    a, d = p + q @ V((r * 1.22, 0, 0.046)), q @ V((-1, 0, -0.16))
    if brennt:
        zigarette(a, d, 0.075, True)
        return a + d.normalized() * 0.077
    return a


def mikrofon(pos, ziel, h=0.16, kabel=None):
    """Kleines Tischmikrofon auf Dreibein. ziel: Punkt, zu dem es zeigt. kabel: Punkt, an dem das Kabel endet."""
    p, m = V(pos), mat((0.05, 0.05, 0.055), 0.35, 0.5)
    cyl(p + V((0, 0, 0.008)), 0.045, 0.016, m, r2=0.036)
    kopf = p + V((0, 0, h))
    d = (V(ziel) - kopf).normalized()
    tube(p + V((0, 0, 0.012)), kopf - d * 0.02, 0.0045, mat(STEEL, 0.3, 1))
    tube(kopf - d * 0.075, kopf + d * 0.012, 0.0095, m, 0.014)
    ball(kopf + d * 0.035, 0.0225, mat((0.35, 0.36, 0.37), 0.35, 0.9, bump=0.9, scale=420), (1, 1, 1.15))
    if kabel is not None:
        a, b = kopf - d * 0.075, V(kabel)
        path(kurve([a, a - d * 0.03 + V((0, 0, -0.03)), V((a.x - d.x * 0.02, a.y - d.y * 0.02, p.z + 0.004)), V(((p.x + b.x) / 2 + 0.03, (p.y + b.y) / 2 - 0.05, p.z + 0.004)), b], 8), 0.0028, mat(BLACK, 0.6))
    return kopf


def kaefig(pos, yaw=0, size=(0.34, 0.22, 0.20)):
    """Kleiner Mäusekäfig aus Draht mit Streu."""
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    x, y, z = size
    box(p + V((0, 0, 0.02)), (x, y, 0.04), mat((0.12, 0.16, 0.20), 0.4), (0, 0, yaw), bevel=0.004)
    box(p + V((0, 0, 0.044)), (x * 0.95, y * 0.94, 0.02), mat((0.40, 0.29, 0.15), 1.0, bump=1.0, scale=60, var=0.4), (0, 0, yaw))
    A = lambda u, v, w: p + q @ V((u * x / 2, v * y / 2, w))
    caps = []
    for i in range(15):
        u = i / 14 * 2 - 1
        caps += [(A(u, -1, 0.04), A(u, -1, z)), (A(u, 1, 0.04), A(u, 1, z)), (A(u, -1, z), A(u, 1, z))]
    for i in range(9):
        v = i / 8 * 2 - 1
        caps += [(A(-1, v, 0.04), A(-1, v, z)), (A(1, v, 0.04), A(1, v, z))]
    for h in (0.10, 0.15, z):
        caps += [(A(-1, -1, h), A(1, -1, h)), (A(-1, 1, h), A(1, 1, h)), (A(-1, -1, h), A(-1, 1, h)), (A(1, -1, h), A(1, 1, h))]
    blob([(a, b, 0.0013, 0.0013) for a, b in caps], mat(STEEL, 0.3, 0.9), voxel=0)
    for c, w in ((A(0.35, -0.3, 0.068), 20), (A(-0.3, 0.1, 0.068), 200)):
        ball(c, 0.019, mat((0.62, 0.60, 0.57), 0.95), (1.5, 0.9, 0.85), (0, 0, w))
        r = Matrix.Rotation(math.radians(w), 3, "Z")
        ball(c + r @ V((0.028, 0, 0.002)), 0.010, mat((0.62, 0.60, 0.57), 0.95), (1.3, 0.9, 0.9), (0, 0, w))


def schaelchen(pos, r=0.045, h=0.016, kipp=None, inhalt=(0.10, 0.002, 0.004), hoehe=0.55, wellig=0.0, glanz=0.08, wand=0.0022):
    """Glasschälchen mit Blut. kipp: 3x3-Matrix um pos (Mitte unten). hoehe: Füllstand 0..1, wellig: feste, unebene Oberfläche.
    Gibt eine Funktion zurück, die Punkte im Schälchen (x, y, z) in die Welt rechnet."""
    p, M = V(pos), kipp or Matrix.Identity(3)
    n = 72
    A = lambda x, y, z: p + M @ V((x, y, z))
    ring = lambda q, z: [A(math.cos(2 * math.pi * i / n) * q, math.sin(2 * math.pi * i / n) * q, z) for i in range(n)]
    vs = ring(r - 0.002, 0) + ring(r, 0.002) + ring(r, h) + ring(r - wand, h) + ring(r - wand, wand)
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [tuple(reversed(range(n)))]
    o = _obj_kit("schale", vs, fs, glasmat((0.90, 0.97, 0.96), 0.30))
    o.visible_shadow = False
    rand = ring(r - wand / 2, h)
    path(rand + rand[:1], wand * 0.55, glasmat((0.85, 0.95, 0.95), 0.55))
    if inhalt:
        m = mat(inhalt, glanz) if not wellig else mat(inhalt, glanz, bump=0.35, scale=55, var=0.3)
        z1 = wand + (h - wand) * hoehe
        ri = r - wand * 1.3
        vs, rings, seg = [], 14, 72
        for j in range(rings + 1):
            q = j / rings
            for i in range(seg):
                w = 2 * math.pi * i / seg
                x, y = math.cos(w) * ri * q, math.sin(w) * ri * q
                z = z1 + wellig * (math.sin(x * 160 + 1.3) * math.cos(y * 190) + 0.6 * math.sin((x - y) * 330)) * (1 - q ** 4) + 0.0010 * q ** 8
                vs.append(A(x, y, z))
        vs += [A(math.cos(2 * math.pi * i / seg) * ri, math.sin(2 * math.pi * i / seg) * ri, wand * 1.1) for i in range(seg)]
        fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rings + 1) for i in range(seg)]
        fs.append(tuple(reversed([(rings + 1) * seg + i for i in range(seg)])))
        _obj_kit("inhalt", vs, fs, m)
    return A


def scherben(center, r=0.25, n=14, material=None, seed=1, groesse=(0.015, 0.055), dicke=0.0025, hoehe=0.0, frei=None):
    """Flache, spitze Scherben, verstreut auf dem Boden. hoehe>0: in der Luft, wild gedreht. frei(p): False = Stelle auslassen."""
    rng = random.Random(seed)
    m = material or glasmat((0.80, 0.92, 0.90), 0.45)
    c = V(center)
    for _ in range(n):
        for _v in range(30):
            w, q = rng.uniform(0, 6.283), r * math.sqrt(rng.random())
            p = c + V((math.cos(w) * q, math.sin(w) * q, rng.uniform(0, hoehe)))
            if frei is None or frei(p):
                break
        g = rng.uniform(*groesse)
        k_ = rng.choice((3, 4, 4, 5))
        ws = sorted(rng.uniform(0, 6.283) for _ in range(k_))
        pts = [V((math.cos(x) * g * rng.uniform(0.4, 1), math.sin(x) * g * rng.uniform(0.25, 0.8), 0)) for x in ws]
        E = Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)) if hoehe else (rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(0, 6.28))).to_matrix()
        h = V((0, 0, dicke))
        lift = V((0, 0, 0 if hoehe else 0.004))
        vs = [p + lift + E @ x for x in pts] + [p + lift + E @ (x + h) for x in pts]
        fs = [tuple(reversed(range(k_))), tuple(k_ + i for i in range(k_))] + [(i, (i + 1) % k_, k_ + (i + 1) % k_, k_ + i) for i in range(k_)]
        o = _obj_kit("scherbe", vs, fs, m, smooth=False)
        if not material:
            o.visible_shadow = False


def tassenscherbe(pos, rot=(0, 0, 0), w0=0, w1=80, z0=0.0, z1=0.07, henkel=False, material=None, seed=1, r=0.040):
    """Gewölbtes Stück einer zerbrochenen Tasse. w0..w1 Winkel in Grad, z0..z1 Höhe, Kanten gezackt."""
    rng = random.Random(seed)
    m = material or mat((0.75, 0.72, 0.65), 0.25)
    M = Matrix.Translation(V(pos)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    nu, nv = 14, 8
    zu = [rng.uniform(-0.007, 0.007) for _ in range(nu + 1)]
    zo = [rng.uniform(-0.009, 0.004) for _ in range(nu + 1)]
    kl = [rng.uniform(-7, 7) for _ in range(nv + 1)]
    kr = [rng.uniform(-7, 7) for _ in range(nv + 1)]
    mid = math.radians((w0 + w1) / 2)
    c0 = V((math.cos(mid) * r, math.sin(mid) * r, (z0 + z1) / 2))
    P = lambda q, w, z: M @ (Matrix.Rotation(-mid, 3, "Z") @ (V((math.cos(w) * q, math.sin(w) * q, z)) - c0))
    vs = []
    for q in (r, r - 0.0045):
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                w = math.radians((w0 + kl[j]) * (1 - u) + (w1 + kr[j]) * u)
                a, b = z0 + (zu[i] if z0 > 0.002 else 0), z1 + (zo[i] if z1 < 0.069 else 0)
                vs.append(P(q * (0.72 + 0.28 * (a + (b - a) * v) / 0.07), w, a + (b - a) * v))
    k_ = (nu + 1) * (nv + 1)
    fs = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            fs += [(a, a + 1, a + nu + 2, a + nu + 1), (k_ + a, k_ + a + nu + 1, k_ + a + nu + 2, k_ + a + 1)]
    rand = [i for i in range(nu)] + [j * (nu + 1) + nu for j in range(nv)] + [nv * (nu + 1) + i for i in range(nu, 0, -1)] + [j * (nu + 1) for j in range(nv, 0, -1)]
    for i in range(len(rand)):
        a, b = rand[i], rand[(i + 1) % len(rand)]
        fs.append((a, k_ + a, k_ + b, b))
    _obj_kit("tassenscherbe", vs, fs, m, smooth=False)
    if henkel:
        path([P(r - 0.003 + 0.026 * math.sin(math.pi * i / 10), mid, 0.056 - 0.036 * i / 10) for i in range(11)], 0.0048, m)


def handabdruck(haut_objs, e, w, richtung, weg=0.42, s=0.92, dreh=-52, seite=1, seed=2, color=(0.004, 0.003, 0.006), dicht=0.96):
    """Schwarzer Abdruck einer zugreifenden Hand auf einem Unterarm.

    haut_objs  Hautobjekte (J["haut_l"]); e, w Ellbogen und Handgelenk; richtung: Seite des Arms, auf der die Handfläche lag
    weg        Lage auf dem Unterarm (0 Ellbogen, 1 Handgelenk); dreh: Finger schräg um den Arm (Grad, 0 = quer)
    seite      1 oder -1, spiegelt den Daumen. Der Abdruck liegt genau auf der Haut, die Ränder sind weich und zerfasert."""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    bvh = [BVHTree.FromObject(o, dg) for o in haut_objs]
    e, w = V(e), V(w)
    ax = (w - e).normalized()
    n0 = V(richtung)
    n0 = (n0 - ax * n0.dot(ax)).normalized()
    q0 = ax.cross(n0)
    L = (w - e).length
    rng = random.Random(seed)
    # Abdruck in der Ebene: y Richtung Fingerspitzen, x zum Daumen, Meter
    seg = []  # (a, b, ra, rb)
    seg += [((-0.026, -0.030), (-0.026, 0.024), 0.016, 0.017), ((-0.008, -0.034), (-0.008, 0.027), 0.017, 0.016), ((0.010, -0.034), (0.010, 0.027), 0.017, 0.016), ((0.026, -0.026), (0.027, 0.024), 0.016, 0.015)]
    for x, y0, y1, k_ in ((0.031, 0.040, 0.092, 1.16), (0.011, 0.044, 0.104, 1.02), (-0.010, 0.042, 0.098, 0.92), (-0.030, 0.036, 0.078, 0.72)):
        x1 = x * k_ * 1.25
        m_ = 0.5 * (y0 + y1)
        xm = (x + x1) / 2
        seg += [((x, y0), (xm, m_ - 0.004), 0.0086, 0.0082), ((xm, m_ + 0.004), (x1, y1), 0.0082, 0.0076)]
    seg += [((0.030, -0.018), (0.058, 0.010), 0.0125, 0.0105), ((0.060, 0.013), (0.074, 0.036), 0.0100, 0.0086)]

    def sd(x, y):
        best = 1e9
        for a, b, ra, rb in seg:
            ax_, ay_, bx, by = *a, *b
            dx, dy = bx - ax_, by - ay_
            t = max(0, min(1, ((x - ax_) * dx + (y - ay_) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax_ - dx * t, y - ay_ - dy * t) - (ra + (rb - ra) * t))
        return best
    cd, sn = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    res, R = 0.0016, 0.041
    nu, nv = int(0.26 / res), int(0.25 / res)
    vs, ton, idx, fs = [], [], {}, []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = (i / nu - 0.5) * 0.26, (j / nv - 0.5) * 0.25  # u entlang des Arms, v um den Arm
            # Drehung und Maßstab
            y, x = (v * cd - u * sn) / s, (v * sn + u * cd) / s * seite
            dst = sd(x, y - 0.0)
            if dst > 0.012:
                continue
            t = weg * L + u
            if t < 0.005 or t > L + 0.09:
                continue
            a = v / R
            if abs(a) > 2.9:
                continue
            aus = n0 * math.cos(a) + q0 * math.sin(a)
            p = e + ax * t
            tr = [h for h in (b.ray_cast(p + aus * 0.09, -aus, 0.09) for b in bvh) if h[0] is not None]
            if not tr:
                continue
            h = min(tr, key=lambda z: z[3])
            idx[(i, j)] = len(vs)
            vs.append(h[0] + h[1] * 0.0005)
            ton.append(max(0, min(1, 0.5 - dst / 0.007)))
    for (i, j), a in idx.items():
        q = [idx.get(z) for z in ((i + 1, j), (i + 1, j + 1), (i, j + 1))]
        if None not in q:
            if max((vs[z] - vs[a]).length for z in q) < 0.012:
                fs.append((a, *q))
    m = bpy.data.materials.new("abdruck")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.42
    N, K = nt.nodes.new, nt.links.new
    at = N("ShaderNodeAttribute")
    at.attribute_name = "ton"
    no = N("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 210
    no.inputs["Detail"].default_value = 5
    tc = N("ShaderNodeTexCoord")
    K(tc.outputs["Object"], no.inputs["Vector"])
    ad = N("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.75
    K(no.outputs["Fac"], ad.inputs[0])
    K(at.outputs["Fac"], ad.inputs[2])
    mr = N("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.78, 1.06
    mr.inputs["To Max"].default_value = dicht
    K(ad.outputs[0], mr.inputs["Value"])
    K(mr.outputs[0], b.inputs["Alpha"])
    o = _obj_kit("abdruck", vs, fs, m)
    _netz(o, ton)
    # feine Adern, die von den Rändern weglaufen
    am = mat(color, 0.35)
    enden = [((x * 1.45, y1), (0.15 * (1 if x > 0 else -1), 1)) for x, y1 in ((0.031, 0.096), (0.011, 0.108), (-0.010, 0.102), (-0.028, 0.082))]
    enden += [((0.078, 0.040), (0.6, 0.8)), ((-0.040, 0.0), (-1, 0.1)), ((-0.040, -0.028), (-0.8, -0.6)), ((-0.012, -0.050), (-0.2, -1)), ((0.012, -0.050), (0.2, -1)), ((0.040, -0.034), (0.7, -0.7)), ((-0.040, 0.02), (-1, 0.3))]

    def ort(x, y):
        x, y = x * seite * s, y * s
        u, v = -y * sn + x * cd, y * cd + x * sn
        t, a = weg * L + u, v / R
        if t < 0.0 or t > L + 0.08 or abs(a) > 3.0:
            return None
        aus = n0 * math.cos(a) + q0 * math.sin(a)
        tr = [h for h in (b_.ray_cast(e + ax * t + aus * 0.09, -aus, 0.09) for b_ in bvh) if h[0] is not None]
        if not tr:
            return None
        h = min(tr, key=lambda z: z[3])
        return h[0] + h[1] * 0.0003

    def ast(x, y, dx, dy, n, d0, tief):
        w_ = math.atan2(dy, dx)
        alt_, drift = ort(x, y), 0.0
        for i in range(n):
            drift = drift * 0.7 + rng.uniform(-0.35, 0.35)
            w_ += drift * 0.5
            x, y = x + math.cos(w_) * 0.004, y + math.sin(w_) * 0.004
            p = ort(x, y)
            if p is None or alt_ is None or (p - alt_).length > 0.02:
                return
            q = d0 * (1 - 0.75 * i / n)
            tube(alt_, p, q, am, q * 0.95)
            alt_ = p
            if tief < 2 and rng.random() < 0.22:
                g = w_ + rng.choice((-1, 1)) * 0.6
                ast(x, y, math.cos(g), math.sin(g), int(n * 0.45), q * 0.7, tief + 1)
    for (x, y), (dx, dy) in enden:
        for _ in range(2):
            ast(x + rng.uniform(-0.003, 0.003), y, dx + rng.uniform(-0.4, 0.4), dy + rng.uniform(-0.4, 0.4), rng.randint(5, 11), 0.0011, 0)
    return o


def standregal(pos, yaw=0, breite=1.2, tiefe=0.34, bretter=(0.10, 0.50, 0.92, 1.34, 1.74), h=2.02, kipp=0.0):
    """Hohes Holzregal, Vorderseite Richtung yaw. kipp: Neigung nach hinten in Grad. Gibt eine Funktion lokal → Welt zurück
    (x längs, y nach vorn, z hoch)."""
    m = mat((0.20, 0.12, 0.07), 0.6, bump=0.3, var=0.3, scale=8)
    M = Matrix.Translation(V(pos)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(kipp), 4, "X")

    def b(c, size, bevel=0.003):
        o = box((0, 0, 0), size, m, bevel=bevel)
        o.matrix_world = M @ Matrix.Translation(V(c))
    for z in bretter:
        b((0, 0, z), (breite, tiefe, 0.026))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b((sx * (breite / 2 - 0.02), sy * (tiefe / 2 - 0.018), h / 2), (0.045, 0.036, h))
    return lambda x, y, z: M @ V((x, y, z))


def einmachglas(pos, r=0.042, h=0.13, farbe=(0.10, 0.45, 0.20), voll=0.7, leuchtet=0.0, M=None):
    """Schraubglas mit Deckel und farbigem Inhalt. M: 3x3-Drehung um pos."""
    vorher = set(bpy.data.objects)
    glas((0, 0, 0), r, h, 0)
    if voll:
        c = cyl((0, 0, 0.008 + h * voll / 2), r * 0.88, h * voll, mat(farbe, 0.12, emit=leuchtet))
        c.visible_shadow = True
    cyl((0, 0, h + 0.006), r * 1.03, 0.018, mat((0.35, 0.33, 0.28), 0.35, 0.8), seg=28)
    return gruppe(set(bpy.data.objects) - vorher, pos, M)


def gruppe(objekte, pos, M=None):
    """Hängt Objekte, die um den Ursprung gebaut sind, an einen gemeinsamen Punkt."""
    e = bpy.data.objects.new("gruppe", None)
    bpy.context.scene.collection.objects.link(e)
    for o in objekte:
        if o.parent is None:
            o.parent = e
    e.matrix_world = Matrix.Translation(V(pos)) @ (M or Matrix.Identity(3)).to_4x4()
    return e


def bau(fn, *a, pos=(0, 0, 0), rot=(0, 0, 0), **kw):
    """Baut fn(*a, **kw) am Ursprung und setzt das Ergebnis gedreht an pos. Für fallende oder umgekippte Dinge."""
    vorher = set(bpy.data.objects)
    fn(*a, **kw)
    return gruppe(set(bpy.data.objects) - vorher, pos, Euler([math.radians(x) for x in rot]).to_matrix())


def faellt(e, weg=(0, 0, -0.09), dreh=(20, 10, 0)):
    """Bewegungsunschärfe: das Teil bewegt sich pro Bild um weg (Meter) und dreh (Grad)."""
    e.rotation_mode = "XYZ"
    p, r = e.matrix_world.to_translation(), e.matrix_world.to_euler()
    for f, q in ((0, -1), (1, 0), (2, 1)):
        e.location = p + V(weg) * q
        e.rotation_euler = [a + math.radians(b) * q for a, b in zip(r, dreh)]
        e.keyframe_insert("location", frame=f)
        e.keyframe_insert("rotation_euler", frame=f)


def bewegung(shutter=0.35):
    """Bewegungsunschärfe einschalten, nach allen faellt()-Aufrufen und vor render()."""
    s = bpy.context.scene
    s.frame_set(1)
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = shutter


def neonroehre(center, laenge=1.2, yaw=0, farbe=(0.72, 0.88, 1.0), staerke=9.0, energie=60, ziel=None):
    """Nackte Leuchtstoffröhre an der Kellerdecke, kaltes Licht."""
    c, q = V(center), Matrix.Rotation(math.radians(yaw), 3, "Z")
    box(c + V((0, 0, 0.045)), (laenge + 0.06, 0.07, 0.05), mat((0.5, 0.52, 0.52), 0.5), (0, 0, yaw), bevel=0.004)
    tube(c + q @ V((-laenge / 2, 0, 0)), c + q @ V((laenge / 2, 0, 0)), 0.014, mat(farbe, emit=staerke))
    o = area(c - V((0, 0, 0.03)), ziel or (c.x, c.y, 0), energie, farbe, laenge)
    o.data.shape = "RECTANGLE"
    o.data.size, o.data.size_y = laenge, 0.06
    o.rotation_euler.z += math.radians(yaw) if ziel is None else 0
    return o


def lichtschalter(center, normale=(0, -1, 0)):
    """Alter Aufputzschalter mit Kabelrohr nach oben."""
    c, n = V(center), V(normale).normalized()
    yaw = math.degrees(math.atan2(-n.x, n.y))
    q = Matrix.Rotation(math.radians(yaw), 3, "Z")
    w = mat((0.62, 0.60, 0.54), 0.4)
    box(c + n * 0.016, (0.075, 0.032, 0.075), w, (0, 0, yaw), bevel=0.006)
    box(c + n * 0.036, (0.026, 0.014, 0.042), mat((0.72, 0.70, 0.64), 0.3), (10, 0, yaw), bevel=0.003)
    tube(c + n * 0.012 + V((0, 0, 0.037)), c + n * 0.012 + V((0, 0, 1.1)), 0.009, w)
    return q


def lappen(center, r=0.12, color=(0.42, 0.40, 0.36), fleck=(0.16, 0.006, 0.008), seed=1, hoch=0.035):
    """Zusammengeknüllter Lappen mit Blutflecken."""
    rng = random.Random(seed)
    ph = [(rng.uniform(0, 6.28), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(5)]
    m = mat(color, 0.95, bump=0.5, scale=260)
    m = m.copy()
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.4 / r
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.48, 0.60
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    mi = nt.nodes.new("ShaderNodeMix")
    mi.data_type = "RGBA"
    mi.inputs["A"].default_value = (*color, 1)
    mi.inputs["B"].default_value = (*fleck, 1)
    nt.links.new(mr.outputs[0], mi.inputs["Factor"])
    nt.links.new(mi.outputs["Result"], b.inputs["Base Color"])
    nv, nu = 26, 64
    vs = []
    for j in range(nv + 1):
        q = j / nv
        for i in range(nu):
            w = 2 * math.pi * i / nu
            rr = r * q * (1 + 0.10 * math.sin(3 * w + ph[0][0]) + 0.06 * math.sin(5 * w + ph[1][0]))
            h = sum(math.sin(f * w + a + 7 * q * (1 + 0.3 * math.sin(c + w))) for a, f, c in ph) / 5
            z = 0.006 + hoch * (0.55 + 0.75 * h) * (1 - q ** 3) + 0.010 * q * abs(math.sin(4 * w + ph[2][0]))
            vs.append(V((math.cos(w) * rr, math.sin(w) * rr, max(z, 0.004))))
    fs = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    o = _obj_kit("lappen", vs, fs, m)
    o.location = center
    sf = o.modifiers.new("s", "SUBSURF")
    sf.levels = sf.render_levels = 1
    so = o.modifiers.new("d", "SOLIDIFY")
    so.thickness = 0.003
    return o


def vorab(rolle, **kw):
    """Baut die Figur nur, um ihre Gelenkpunkte zu bekommen, und räumt sie wieder weg."""
    vorher = set(bpy.data.objects)
    J = rolle(**kw)
    for o in set(bpy.data.objects) - vorher:
        bpy.data.objects.remove(o)
    J["haut"] = []
    return J


TASSE_GELB = (0.78, 0.50, 0.07)


def papa_tasse(pos, yaw=0, voll=True):
    """Die gelbe Tasse mit dem gemalten roten Herz (Papas weltbeste Tochter). Henkel bei yaw=0 nach +X, Herz nach -Y."""
    p, q = V(pos), Matrix.Rotation(math.radians(yaw), 3, "Z")
    m = mat(TASSE_GELB, 0.22)
    n = 48
    prof = ((0.0, 0.026), (0.003, 0.030), (0.074, 0.040), (0.076, 0.0385), (0.074, 0.0365), (0.010, 0.027))
    vs = [p + V((math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, z)) for z, r in prof for i in range(n)]
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    fs += [tuple(reversed(range(n))), tuple((len(prof) - 1) * n + i for i in range(n))]
    _obj_kit("tasse", vs, fs, m)
    if voll:
        cyl(p + V((0, 0, 0.060)), 0.0352, 0.002, mat((0.05, 0.02, 0.008), 0.08))
    path([p + q @ V((0.034 + 0.026 * math.sin(math.pi * i / 10), 0, 0.060 - 0.040 * i / 10)) for i in range(11)], 0.0050, m)
    herz = []
    for i in range(25):
        t = 2 * math.pi * i / 24
        x, z = 0.0011 * 16 * math.sin(t) ** 3, 0.0011 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        zz = 0.042 + z
        r = 0.030 + 0.010 * zz / 0.074 + 0.0004
        a = x / r - math.pi / 2
        herz.append(p + q @ V((math.cos(a) * r, math.sin(a) * r, zz)))
    path(herz, 0.0017, mat((0.55, 0.015, 0.02), 0.5))


def essen(pos, yaw=0):
    """Teller mit Kartoffeln, Bohnen und einem Stück Fleisch, Gabel daneben."""
    p, q = V(pos), Matrix.Rotation(math.radians(yaw), 3, "Z")
    w = mat((0.76, 0.75, 0.70), 0.2)
    cyl(p + V((0, 0, 0.006)), 0.075, 0.012, w, r2=0.105)
    cyl(p + V((0, 0, 0.013)), 0.118, 0.006, w, r2=0.126)
    cyl(p + V((0, 0, 0.0145)), 0.080, 0.005, mat((0.70, 0.69, 0.64), 0.25))
    rng = random.Random(4)
    for x, y in ((-0.040, 0.020), (-0.012, 0.045), (-0.045, -0.018), (-0.008, 0.008)):
        ball(p + q @ V((x, y, 0.030)), 0.021, mat((0.70, 0.52, 0.20), 0.6, bump=0.2, scale=40), (1.2, 0.95, 0.8), (0, 0, rng.uniform(0, 180)))
    for i in range(9):
        a = p + q @ V((0.010 + 0.004 * i, -0.052 + 0.008 * (i % 3), 0.022 + 0.004 * (i % 2)))
        tube(a, a + q @ V((0.040, 0.022 + 0.002 * i, 0.001)), 0.0040, mat((0.07, 0.17, 0.03), 0.5))
    ball(p + q @ V((0.040, 0.030, 0.026)), 0.030, mat((0.15, 0.055, 0.022), 0.45, bump=0.6, scale=60), (1.25, 0.9, 0.42), (0, 0, 25))
    g = mat(STEEL, 0.25, 1)
    a = p + q @ V((0.150, -0.08, 0.004))
    tube(a, a + q @ V((0.0, 0.12, 0.002)), 0.0035, g, 0.0025)
    for i in range(4):
        b = a + q @ V((-0.009 + 0.006 * i, 0.135, 0.004))
        tube(a + q @ V((0, 0.12, 0.002)), b, 0.0022, g)
        tube(b, b + q @ V((0, 0.038, 0.002)), 0.0013, g)


def stift_in_hand(tip, achse, seite="r", von=(-0.02, -0.11, 0.045), farbe=(0.55, 0.01, 0.015), L=0.135, r=0.0055):
    """Schreibende Hand: Filzstift mit der Spitze auf tip. Gibt (Handgelenk, Argumente für hand()) zurück."""
    t, a = V(tip), V(achse).normalized()
    tube(t, t + a * 0.010, 0.0012, mat(farbe, 0.6), 0.0030)
    tube(t + a * 0.010, t + a * 0.030, 0.0034, mat((0.75, 0.75, 0.73), 0.4), r)
    tube(t + a * 0.030, t + a * L, r, mat(farbe, 0.35))
    w = t + V(von)
    d = (t + a * 0.03 - w).normalized()
    quer = d.cross(V((0, 0, 1))).normalized() * (1 if seite == "r" else -1)   # weg vom Körper
    griff = t + a * 0.034
    hf = griff - quer * 0.0 + d * 0.004
    return w, dict(d=d, pn=(-quer * 0.9 + V((0, 0, -0.55))), spitzen={0: griff + V((0, 0, 0.007)) + quer * 0.004, 1: griff - a * 0.004 + quer * 0.012, 2: t + a * 0.018 + quer * 0.024, 3: t + quer * 0.036 + V((0, 0, 0.010))},
                   daumen_ziel=hf - quer * 0.012 + a * 0.006)


def strich(pts, normale, breite, material):
    """Flacher Filzstiftstrich mit runden Enden auf Papier. normale zeigt vom Papier weg."""
    n = V(normale).normalized()
    pts = [V(p) + n * 0.0008 * i / len(pts) for i, p in enumerate(pts)]   # steigt leicht an, damit sich Kreuzungen nicht beißen
    vs, fs = [], []
    N = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        q = n.cross(t).normalized() * breite / 2
        vs += [p - q, p + q]
    fs += [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N - 1)]
    for p in (pts[0] - n * 0.0002, pts[-1] + n * 0.0002):
        a = n.orthogonal().normalized()
        b = n.cross(a)
        k = len(vs)
        vs += [p + (a * math.cos(math.pi * j / 8) + b * math.sin(math.pi * j / 8)) * breite / 2 for j in range(16)]
        fs.append(tuple(k + j for j in range(16)))
    return _obj_kit("strich", vs, fs, material, smooth=False)


def ziffern(body, wohin, size, material, dick=0.105, normale=(0, 0, 1)):
    """Handgeschriebene Ziffern als Filzstiftstriche. wohin(x, y) → Weltpunkt auf dem Papier, size = Zeichenhöhe in Metern."""
    sn, cs, pi = math.sin, math.cos, math.pi
    form = {
        "0": (0.62, [[(0.30 + 0.24 * sn(-t * 2 * pi / 24 + 0.35), 0.50 + 0.47 * cs(-t * 2 * pi / 24 + 0.35)) for t in range(26)]]),
        ",": (0.30, [[(0.14, 0.07), (0.13, -0.02), (0.05, -0.15)]]),
        "8": (0.62, [[(0.30 + 0.21 * sn(2 * a) * (1.0 if cs(a) > 0 else 1.18), 0.52 + 0.45 * cs(a)) for a in [0.25 + t * 2 * pi / 40 for t in range(42)]]]),
        "6": (0.60, [[(0.47, 0.96), (0.33, 0.86), (0.17, 0.62), (0.09, 0.36), (0.14, 0.12), (0.30, 0.03), (0.46, 0.12), (0.50, 0.29), (0.40, 0.44), (0.25, 0.44), (0.12, 0.31)]]),
        " ": (0.3, []),
    }
    x0 = -sum(form[c][0] for c in body) / 2
    for c in body:
        w, striche = form[c]
        for st in striche:
            pts = [wohin((x0 + x + 0.06 * y) * size, y * size) for x, y in st]
            strich(kurve(pts, 5) if len(pts) < 20 else pts, normale, size * dick, material)
        x0 += w


def schwarz_werden(obj, a, b, skin=SKIN, color=(0.008, 0.006, 0.010), kante=0.35, zerfasert=0.55):
    """Färbt ein Hautobjekt von a (ganz schwarz) nach b (gesunde Haut) mit zerfasertem Übergang."""
    m = haut(skin)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    N, K = nt.nodes.new, nt.links.new
    a, d = V(a), V(b) - V(a)
    tc, su, dp = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeVectorMath")
    su.operation, dp.operation = "SUBTRACT", "DOT_PRODUCT"
    su.inputs[1].default_value = a
    dp.inputs[1].default_value = d / d.length_squared
    K(tc.outputs["Object"], su.inputs[0])
    K(su.outputs[0], dp.inputs[0])
    st, no = N("ShaderNodeVectorMath"), N("ShaderNodeTexNoise")
    st.operation = "MULTIPLY"
    n_ = d.normalized()
    st.inputs[1].default_value = [1 - 0.72 * abs(x) for x in n_]
    K(tc.outputs["Object"], st.inputs[0])
    K(st.outputs[0], no.inputs["Vector"])
    no.inputs["Scale"].default_value = 75
    no.inputs["Detail"].default_value = 5
    ad = N("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = zerfasert * 2
    K(no.outputs["Fac"], ad.inputs[0])
    K(dp.outputs["Value"], ad.inputs[2])
    mr = N("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = zerfasert + 0.5 - kante / 2
    mr.inputs["From Max"].default_value = zerfasert + 0.5 + kante / 2
    K(ad.outputs[0], mr.inputs["Value"])
    mi = N("ShaderNodeMix")
    mi.data_type = "RGBA"
    mi.inputs["A"].default_value = (*color, 1)
    mi.inputs["B"].default_value = (*skin, 1)
    K(mr.outputs[0], mi.inputs["Factor"])
    K(mi.outputs["Result"], bs.inputs["Base Color"])
    rr = N("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.38, 0.5
    K(mr.outputs[0], rr.inputs["Value"])
    K(rr.outputs[0], bs.inputs["Roughness"])
    bs.inputs["Subsurface Weight"].default_value = 0.03
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return m


def sucher(cam):
    """Gibt f(u, v, abstand) zurück: Weltpunkt an der Bildstelle u, v (0..1, links oben = 0, 0) in dieser Entfernung zur Kamera."""
    bpy.context.view_layer.update()
    M, d = cam.matrix_world.copy(), cam.data
    b = d.sensor_width / d.lens
    return lambda u, v, abstand: M @ V(((u - 0.5) * b * abstand, (0.5 - v) * b * H / W * abstand, -abstand))


def tonband(punkte, breite=0.006):
    """Herausgerissenes, flatterndes Tonband."""
    pts = kurve(punkte, 14)
    vs = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = i * 0.16
        s = t.orthogonal().normalized()
        q = s * math.cos(a) + t.cross(s) * math.sin(a)
        vs += [p - q * breite / 2, p + q * breite / 2]
    _obj_kit("band", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], mat((0.045, 0.022, 0.012), 0.18, 0.3))


def handy_in_hand(mitte, normale, hoch, seite="l", daumen=(0.0, -0.030), glow=3.0, knopf=True, k=1.0):
    """Handy mit Bildschirm in Richtung normale, Oberkante Richtung hoch, gehalten von einer Hand. daumen: Lage der Daumenkuppe
    auf dem Bildschirm (zur Daumenseite, nach oben) in Metern. Gibt (Handgelenk, Argumente für hand()) zurück."""
    c, n = V(mitte), V(normale).normalized()
    u = V(hoch)
    u = (u - n * u.dot(n)).normalized()
    q = u.cross(n) * (1 if seite == "r" else -1)      # Daumenseite
    e = handy((0, 0, 0), glow=glow)
    e.matrix_world = Matrix.Translation(c) @ Matrix((n.cross(u), n, u)).transposed().to_4x4()
    Q = lambda a, b, h=0.0: c + q * a + u * b + n * h
    if knopf:
        g = cyl((0, 0, 0), 0.0125, 0.0008, mat((0.02, 0.75, 0.15), 0.4, emit=glow * 1.2))
        g.matrix_world = Matrix.Translation(Q(0, -0.034, 0.0060)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4()
    w = Q(0.040 * k, -0.100 * k, -0.030 * k)
    arg = dict(d=u * 0.90 - q * 0.36, pn=n, spitzen={0: Q(-0.047, 0.040, -0.003), 1: Q(-0.048, 0.016, -0.002), 2: Q(-0.047, -0.008, -0.002), 3: Q(-0.045, -0.030, -0.003)},
               daumen_ziel=Q(daumen[0], daumen[1], 0.0135))
    return w, arg


HEMD = (0.33, 0.37, 0.42)   # Richards zerknittertes Hemd in Szene 8


def zur_kamera(ort, cam, dreh=0, kipp=0, seit=0):
    """Drehmatrix: lokale z-Achse zeigt von ort zur Kamera, dann um dreh (in der Bildebene), kipp und seit (Grad) verdreht."""
    z = (cam.location - V(ort)).normalized()
    q = z.to_track_quat("Z", "Y").to_matrix()
    return q @ Euler([math.radians(a) for a in (kipp, seit, dreh)]).to_matrix()


def kassette_fein(center=(0, 0, 0), s=1.0, farbe=(0.75, 0.72, 0.62)):
    """Kassette mit Beschriftungsfeld, Fenster und zwei Spulen, liegend. Unterseite auf center."""
    c = V(center)
    kassette(c, s=s)
    f = mat(farbe, 0.75)
    for y, h in ((0.0195, 0.013), (-0.0185, 0.012)):
        box(c + V((0, y * s, 0.0128 * s)), (0.086 * s, h * s, 0.0006 * s), f)
    for i in range(2):
        box(c + V((-0.004 * s, (0.0220 - 0.006 * i) * s, 0.0133 * s)), (0.060 * s, 0.0010 * s, 0.0004 * s), mat((0.05, 0.06, 0.14), 0.9))
    for x in (-0.0215, 0.0215):
        cyl(c + V((x * s, 0.002 * s, 0.0131 * s)), 0.0088 * s, 0.0012 * s, mat((0.02, 0.02, 0.02), 0.4), seg=24)
        cyl(c + V((x * s, 0.002 * s, 0.0137 * s)), 0.0058 * s, 0.0012 * s, mat((0.80, 0.80, 0.78), 0.5), seg=6)
    for x in (-0.046, 0.046):
        for y in (-0.027, 0.027):
            cyl(c + V((x * s, y * s, 0.0118 * s)), 0.0018 * s, 0.001 * s, mat(STEEL, 0.3, 1), seg=12)


def haare_wild(J, farbe, richtung=(0.8, -0.3, -0.35), k=1.0, laenge=0.27, seed=1, streu=0.45):
    """Ersetzt das glatte lange Haar durch Strähnen, die in richtung fliegen. J: Rückgabe der Figur."""
    mh = mat(farbe, 0.62, bump=0.12, scale=140, var=0.12)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == mh and o.name.startswith("blob"):
            bpy.data.objects.remove(o)
    rng = random.Random(seed)
    B = Matrix((J["hr"], J["hf"], J["hu"])).transposed()
    L = lambda x, y, z: J["head"] + (J["hr"] * x + J["hf"] * y + J["hu"] * z) * k
    ell = [(L(0, -0.024, 0.045), B @ Matrix.Diagonal((0.084 * k, 0.092 * k, 0.09 * k))), (L(0, 0.006, 0.086), B @ Matrix.Diagonal((0.068 * k, 0.074 * k, 0.044 * k)))]
    st, zi = [], V(richtung).normalized()
    for i in range(22):
        w = math.radians(-112 + 224 * i / 21)
        x, y = math.sin(w) * 0.070, -math.cos(w) * 0.078 - 0.012
        a = L(x, y, 0.045 - 0.05 * rng.random())
        d = ((a - J["head"]).normalized() * 0.45 - J["hu"] * 0.45 + zi * 0.35).normalized()
        zu = (zi + V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * streu).normalized()
        n, r0, p = 7, rng.uniform(0.013, 0.021) * k, a
        ln = laenge * rng.uniform(0.75, 1.15) * k
        for j in range(n):
            d = (d * 0.62 + zu * 0.38 + V((0, 0, -0.03 * j))).normalized()
            q = p + d * ln / n
            st.append((p, q, r0 * (1 - 0.85 * j / n), r0 * (1 - 0.85 * (j + 1) / n)))
            p = q
    return blob(st, mh, voxel=0.0045, smooth=4, ell=ell)
