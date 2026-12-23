"""Geflieste Räume (Szenen 5, 9, 10): Labor und Flur im selben Gebäude.

labor(...)  Metalltisch in der Mitte bei (0, 0), Rückwand bei y=2.3, Kühlschrank links, Tür rechts, Fenster links.
flur(...)   Lange Wand bei y=1.0 mit Heizung, Bank, Kittel am Haken und Franks Tür. Ausgang rechts.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

from kit import *  # noqa: F401,F403
from kit import _obj

TISCH_H = 0.88
FLIESE = (0.60, 0.65, 0.64)
FUGE = (0.20, 0.22, 0.22)
PUTZ = (0.50, 0.53, 0.52)
KANTE = (0.05, 0.16, 0.16)


# ------------------------------------------------------------ Material
def fliesen(plane, color=FLIESE, size=0.15, rough=0.22, grout=FUGE, dreck=0.10):
    """tiles() aus dem Baukasten, dazu vertiefte Fugen und leichte Flecken."""
    m = tiles(color, grout, size=size, rough=rough, plane=plane)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = next(n for n in nt.nodes if n.type == "TEX_BRICK")
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.004
    bp.invert = True
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    g = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.6
    n.inputs["Detail"].default_value = 5
    nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 1 - dreck * 1.6, 1 + dreck * 0.5
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    nt.links.new(br.outputs["Color"], mx.inputs[0])
    nt.links.new(r.outputs["Result"], mx.inputs["Scale"])
    nt.links.new(mx.outputs["Vector"], b.inputs["Base Color"])
    return m


def edelstahl(rough=0.32):
    return mat((0.55, 0.58, 0.60), rough, 0.95, bump=0.03, scale=6)


def wand(a, b, h=2.7, oeffnungen=(), dicke=0.12, fliesen_h=2.1):
    """Geflieste Wand von a nach b (achsparallel). Raumseite liegt auf der Linie, die Dicke geht nach außen
    (bei Wänden quer zu Y nach +Y, quer zu X von der Raummitte weg). oeffnungen: (von, bis, unten, oben) entlang der Wand."""
    quer = abs(a[1] - b[1]) < 1e-6
    f = fliesen("xz" if quer else "yz")
    p = mat(PUTZ, 0.9, bump=0.05, scale=30, var=0.04)
    k = mat(KANTE, 0.3)
    lo, hi = (a[0], b[0]) if quer else (a[1], b[1])
    fest = a[1] if quer else a[0]
    aus = 1 if quer or fest > 0 else -1

    def teil(u0, u1, z0, z1, m, vor=0.0):
        if u1 - u0 < 1e-3 or z1 - z0 < 1e-3:
            return
        d = dicke + vor
        q = fest + aus * (dicke / 2 - vor / 2)
        if quer:
            box(((u0 + u1) / 2, q, (z0 + z1) / 2), (u1 - u0, d, z1 - z0), m)
        else:
            box((q, (u0 + u1) / 2, (z0 + z1) / 2), (d, u1 - u0, z1 - z0), m)

    def saeule(u0, u1, z0, z1):
        teil(u0, u1, z0, min(z1, fliesen_h), f)
        teil(u0, u1, max(z0, fliesen_h), z1, p)
        if z0 < fliesen_h < z1:
            teil(u0, u1, fliesen_h - 0.02, fliesen_h + 0.02, k, vor=0.012)

    u = lo
    for (o0, o1, z0, z1) in sorted(oeffnungen):
        saeule(u, o0, 0, h)
        saeule(o0, o1, 0, z0)
        saeule(o0, o1, z1, h)
        u = o1
    saeule(u, hi, 0, h)


def tuer(x, y, breite=0.9, hoehe=2.05, offen=0, holz=(0.20, 0.27, 0.27), griff=True, zarge=True, dicke=0.12):
    """Tür in einer Wand quer zu Y. offen in Grad (Angel links, geht nach hinten auf)."""
    z = mat((0.10, 0.13, 0.13), 0.45)
    if zarge:
        for sx in (-1, 1):
            box((x + sx * (breite / 2 + 0.03), y + dicke / 2 - 0.02, hoehe / 2), (0.07, dicke + 0.06, hoehe), z, bevel=0.006)
        box((x, y + dicke / 2 - 0.02, hoehe + 0.03), (breite + 0.13, dicke + 0.06, 0.07), z, bevel=0.006)
    e = bpy.data.objects.new("tuer", None)
    bpy.context.scene.collection.objects.link(e)
    m = mat(holz, 0.38, bump=0.06, scale=14, var=0.12)
    st = mat(STEEL, 0.25, 1)
    ps = [box((breite / 2, 0, hoehe / 2), (breite - 0.012, 0.045, hoehe - 0.012), m, bevel=0.004)]
    # Füllungen als flache Rahmen
    dk = mat(tuple(c * 0.72 for c in holz), 0.42, bump=0.06, scale=14)
    for z0, z1 in ((0.18, 0.92), (1.14, 1.90)):
        ps.append(box((breite / 2, -0.0235, (z0 + z1) / 2), (breite - 0.26, 0.004, z1 - z0), dk, bevel=0.0015))
    if griff:
        gx = breite - 0.075
        ps.append(box((gx, -0.026, 1.02), (0.04, 0.008, 0.22), st, bevel=0.004))
        ps.append(tube((gx, -0.028, 1.06), (gx, -0.075, 1.06), 0.009, st))
        ps.append(tube((gx, -0.075, 1.06), (gx - 0.12, -0.075, 1.06), 0.0095, st))
        ps.append(cyl((gx, -0.032, 0.965), 0.011, 0.012, mat((0.02, 0.02, 0.02), 0.4), rot=(90, 0, 0)))
    for p in ps:
        p.parent = e
    e.location = (x - breite / 2, y + 0.03, 0)
    e.rotation_euler = (0, 0, math.radians(offen))
    return e


def neonlampe(center, laenge=1.2, yaw=0, farbe=(0.8, 0.95, 1.0), staerke=6.0):
    """Wannenleuchte an der Decke."""
    q, c = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(center)
    box(c, (laenge + 0.06, 0.16, 0.05), mat((0.5, 0.52, 0.52), 0.5), (0, 0, yaw), bevel=0.01)
    for sy in (-0.035, 0.035):
        tube(c + q @ V((-laenge / 2, sy, -0.035)), c + q @ V((laenge / 2, sy, -0.035)), 0.013, mat(farbe, 0.4, emit=staerke))


# ------------------------------------------------------------ Einrichtung
def metalltisch(center=(0, 0.3), size=(0.72, 1.9), h=TISCH_H, rand=True):
    """Untersuchungstisch aus Edelstahl mit Randleiste, Ablage unten und Rollen."""
    x, y = size
    c = V((center[0], center[1], 0))
    s, rohr = edelstahl(0.28), mat((0.5, 0.52, 0.54), 0.25, 1.0)
    box(c + V((0, 0, h - 0.015)), (x, y, 0.03), s, bevel=0.006)
    if rand:
        for sy in (-1, 1):
            tube(c + V((-x / 2, sy * y / 2, h - 0.004)), c + V((x / 2, sy * y / 2, h - 0.004)), 0.011, rohr)
        for sx in (-1, 1):
            tube(c + V((sx * x / 2, -y / 2, h - 0.004)), c + V((sx * x / 2, y / 2, h - 0.004)), 0.011, rohr)
    box(c + V((0, 0, 0.32)), (x - 0.12, y - 0.12, 0.02), s)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = c + V((sx * (x / 2 - 0.05), sy * (y / 2 - 0.05), 0))
            tube(p + V((0, 0, 0.08)), p + V((0, 0, h - 0.03)), 0.018, rohr)
            cyl(p + V((0, 0, 0.045)), 0.045, 0.025, mat((0.02, 0.02, 0.02), 0.6), rot=(90, 0, 0))


def heizung(x0, x1, y, z0=0.18, z1=0.82):
    """Alter Rippenheizkörper vor einer Wand quer zu Y."""
    m = mat((0.62, 0.62, 0.57), 0.4)
    n = int((x1 - x0) / 0.062)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        for dy in (-0.045, 0.045):
            tube((x, y + dy, z0 + 0.03), (x, y + dy, z1 - 0.03), 0.017, m)
        tube((x, y - 0.045, z1 - 0.03), (x, y + 0.045, z1 - 0.03), 0.022, m)
        tube((x, y - 0.045, z0 + 0.03), (x, y + 0.045, z0 + 0.03), 0.022, m)
    for z in (z0 + 0.05, z1 - 0.05):
        tube((x0, y, z), (x1, y, z), 0.018, m)
    tube((x1, y, z0 + 0.05), (x1 + 0.09, y, z0 + 0.05), 0.012, m)
    tube((x1 + 0.09, y, z0 + 0.05), (x1 + 0.09, y, 0.0), 0.012, m)
    tube((x1 + 0.03, y, z1 - 0.05), (x1 + 0.10, y, z1 - 0.05), 0.022, mat((0.75, 0.75, 0.72), 0.5))
    for x in (x0 + 0.1, x1 - 0.1):
        tube((x, y, 0.0), (x, y, z0 + 0.03), 0.014, m)


def bank(x0, x1, y, h=0.46, tiefe=0.40):
    """Holzbank mit Metallfüßen, längs zu X."""
    holz = mat((0.23, 0.14, 0.075), 0.45, bump=0.08, var=0.25, scale=11)
    st = mat((0.12, 0.14, 0.14), 0.4, 0.6)
    for i in range(4):
        yy = y - tiefe / 2 + (i + 0.5) * tiefe / 4
        box(((x0 + x1) / 2, yy, h - 0.016), (x1 - x0, tiefe / 4 - 0.012, 0.032), holz, bevel=0.007)
    for x in (x0 + 0.16, x1 - 0.16):
        for sy in (-1, 1):
            box((x, y + sy * (tiefe / 2 - 0.05), (h - 0.03) / 2), (0.035, 0.035, h - 0.03), st)
        box((x, y, h - 0.045), (0.035, tiefe - 0.04, 0.025), st)
        box((x, y, 0.12), (0.03, tiefe - 0.1, 0.025), st)


def kittel_am_haken(x, y, z=1.72, laenge=1.02, farbe=WHITE):
    """Weißer Kittel, hängt am Haken an einer Wand quer zu Y (Raum ist auf der Seite von -Y).
    Gibt die Mitte der Taschenöffnung zurück (rechte Seite, +X)."""
    st = mat(STEEL, 0.25, 1)
    box((x, y - 0.006, z + 0.05), (0.05, 0.012, 0.11), st, bevel=0.004)
    path([(x, y - 0.01, z + 0.07), (x, y - 0.06, z + 0.045), (x, y - 0.085, z + 0.06), (x, y - 0.088, z + 0.09)], 0.006, st)
    m = mat(farbe, 0.85, bump=0.15, scale=45, var=0.05)
    rows, seg = 44, 72
    vs, fs = [], []
    for i in range(rows + 1):
        t = i / rows
        s = min(t / 0.20, 1)
        s = s * s * (3 - 2 * s)
        w = 0.035 + (0.165 + 0.055 * t) * s
        d = 0.028 + 0.055 * s + 0.02 * t
        amp = 0.05 + 0.20 * t
        for k in range(seg):
            a = 2 * math.pi * k / seg
            falte = 1 + amp * (0.55 * math.sin(a * 7 + 0.6 * math.sin(t * 3)) + 0.45 * math.sin(a * 11 + 1.3 + t))
            px = math.cos(a) * w * (1 + 0.25 * (falte - 1))
            py = math.sin(a) * d * falte
            vs.append((x + px, min(y - 0.075 + py, y - 0.004), z - 0.005 - t * laenge + 0.012 * math.sin(a * 3) * t))
    for i in range(rows):
        for k in range(seg):
            n = (k + 1) % seg
            fs.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + n, i * seg + n))
    fs.append(tuple(range(seg)))
    o = _obj("kittel", vs, fs, m)
    # Ärmel hängen schlaff an den Seiten
    for sx in (-1, 1):
        a = V((x + sx * 0.125, y - 0.08, z - 0.15))
        b_ = V((x + sx * 0.215, y - 0.085, z - 0.42))
        c = V((x + sx * 0.232, y - 0.095, z - 0.70))
        blob([(a, b_, 0.052, 0.050), (b_, c, 0.050, 0.047)], m, voxel=0.01, smooth=8)
        tube(c + V((0, 0, 0.012)), c + V((sx * 0.002, 0, -0.045)), 0.045, m, 0.046)
    # Kragen, offene Vorderkante, Knöpfe
    for sx in (-1, 1):
        blob([(V((x + sx * 0.02, y - 0.10, z - 0.02)), V((x + sx * 0.055, y - 0.150, z - 0.16)), 0.016, 0.024),
              (V((x + sx * 0.055, y - 0.150, z - 0.16)), V((x + sx * 0.012, y - 0.172, z - 0.34)), 0.022, 0.008)], m, voxel=0.007)
    return V((x + 0.10, y - 0.165, z - 0.60))


def tasche(center, breite=0.15, hoehe=0.17, farbe=WHITE, offen=0.022):
    """Aufgesetzte Kitteltasche, Öffnung oben, leicht ausgebeult. center ist die Mitte der Öffnung, vorn ist -Y."""
    c = V(center)
    m = mat(tuple(q * 0.93 for q in farbe), 0.85, bump=0.15, scale=45, var=0.05)
    n, r = 16, 12
    vs = []
    for j in range(r + 1):
        t = j / r
        for i in range(n + 1):
            u = i / n * 2 - 1
            bauch = (1 - u * u) * (offen + 0.012 * math.sin(math.pi * min(t * 1.2, 1)) * 1.0) * (1 - t ** 3)
            vs.append(c + V((u * breite / 2, -0.004 - bauch, -t * hoehe)))
    fs = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(r) for i in range(n)]
    o = _obj("tasche", vs, fs, m)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.004
    path([vs[i] + V((0, -0.002, -0.004)) for i in range(n + 1)], 0.0035, m)
    path([vs[i] + V((0, -0.002, -0.022)) for i in range(n + 1)], 0.0012, mat((0.3, 0.32, 0.32), 0.9))
    return c


def schluesselbund(center, s=1.0):
    """Ring mit vier Schlüsseln, hängt nach unten."""
    c = V(center)
    st, ms = mat((0.7, 0.72, 0.74), 0.18, 1), mat((0.75, 0.52, 0.2), 0.22, 1)
    n = 24
    path([c + V((math.cos(2 * math.pi * i / n) * 0.02 * s, 0, math.sin(2 * math.pi * i / n) * 0.02 * s)) for i in range(n + 1)], 0.0022 * s, st)
    for a, l, m, dy in ((-34, 0.062, st, -0.004), (-10, 0.07, ms, 0.003), (14, 0.058, st, -0.002), (36, 0.066, ms, 0.004)):
        w = math.radians(a)
        d = V((math.sin(w), 0, -math.cos(w)))
        nr = V((math.cos(w), 0, math.sin(w)))
        k = c + d * 0.030 * s + V((0, dy, 0))
        cyl(k, 0.0125 * s, 0.003 * s, m, rot=(90, 0, 0))
        e = k + d * l * s * 0.6
        box((k + e) / 2 + d * 0.008 * s, (0.006 * s, 0.003 * s, l * s * 0.72), m, (0, -a, 0))
        for i in range(3):
            box(e + d * (0.004 - 0.009 * i) * s + nr * 0.005 * s, (0.007 * s, 0.0028 * s, 0.005 * s), m, (0, -a, 0))


def op_hemd_flach(center, yaw=0, farbe=GOWN, s=1.0, seed=3.0):
    """Leeres OP-Hemd, ausgebreitet auf dem Tisch. Kragen zeigt nach +X (bei yaw=0), Ärmel nach ±Y."""
    m = mat(farbe, 0.85, bump=0.25, scale=120, var=0.12)
    c, q = V(center), Matrix.Rotation(math.radians(yaw), 3, "Z")
    st = 0.0125

    def innen(x, y):
        a = abs(y)
        if -0.52 <= x <= 0.40 and a <= 0.235 + 0.05 * (0.40 - x) / 0.92:
            return (x + 0.0) < 0.40 - 0.10 * max(0, 1 - (a / 0.085) ** 2) and x < 0.42 - 0.22 * max(a - 0.09, 0)
        if 0.12 <= x <= 0.40 and a <= 0.43:
            return x < 0.42 - 0.22 * max(a - 0.09, 0) and x > 0.14 + 0.12 * max(a - 0.25, 0)
        return False

    nx, ny = int(0.96 / st), int(0.90 / st)
    idx, vs, fs = {}, [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -0.54 + i * st, -0.45 + j * st
            if not innen(x, y):
                continue
            n1 = noise.noise(V((x * 3.2 + seed, y * 9 + 2, 0.3)))
            n2 = noise.noise(V((x * 9 + seed, y * 17, 1.7)))
            n3 = noise.noise(V((x * 5 - y * 7, y * 4 + x * 3, seed)))
            z = 0.012 + 0.020 * max(1 - abs(n1) * 5, 0) + 0.008 * abs(n2) + 0.016 * max(1 - abs(n3) * 6, 0)
            idx[i, j] = len(vs)
            vs.append(c + q @ V((x * s, y * s, z * s)))
    for (i, j) in list(idx):
        k = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if all(p in idx for p in k):
            fs.append(tuple(idx[p] for p in k))
    o = _obj("ophemd", vs, fs, m)
    o.modifiers.new("sm", "SMOOTH").iterations = 3
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.005
    # Bindebänder am Kragen
    for sy in (-1, 1):
        path([c + q @ V((0.40 * s, sy * 0.095 * s, 0.018)), c + q @ V((0.45 * s, sy * 0.12 * s, 0.01)), c + q @ V((0.50 * s, sy * 0.10 * s, 0.008)), c + q @ V((0.56 * s, sy * 0.135 * s, 0.008))], 0.004, m)
    return o


def schachtel_offen(center, rot=0, reihen=2, je=6, glow=1.6):
    """Weiße Schachtel ohne Deckel, voll mit grünen Pens, die leicht schräg herausschauen. center ist die Mitte unten."""
    c, q = V(center), Matrix.Rotation(math.radians(rot), 3, "Z")
    m = mat((0.80, 0.81, 0.80), 0.6)
    x, y, h, d = 0.24, 0.13, 0.085, 0.005
    box(c + V((0, 0, d / 2)), (x, y, d), m, (0, 0, rot))
    for sy in (-1, 1):
        box(c + q @ V((0, sy * (y / 2 - d / 2), h / 2)), (x, d, h), m, (0, 0, rot))
    for sx in (-1, 1):
        box(c + q @ V((sx * (x / 2 - d / 2), 0, h / 2)), (d, y, h), m, (0, 0, rot))
    rnd = random.Random(round(rot * 7 + center[0] * 100))
    for r in range(reihen):
        for i in range(je):
            p = V((-x / 2 + 0.026 + i * (x - 0.052) / (je - 1), -y / 4 + r * y / 2, 0.095 + rnd.uniform(-0.004, 0.006)))
            u = V((rnd.uniform(-0.07, 0.07), rnd.uniform(-0.10, 0.02), -1))
            pen(c + q @ p, q @ u, 0.13, glow)


def klarglas(tint=(0.93, 0.98, 0.97), glanz=0.02):
    """Dünnes Glas ohne Brechung: bleibt auch bei wenigen Lichtsprüngen durchsichtig."""
    m = bpy.data.materials.new("klarglas")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, g, mx, lw = [nt.nodes.new(n) for n in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeLayerWeight")]
    t.inputs["Color"].default_value = (*tint, 1)
    g.inputs["Roughness"].default_value = glanz
    lw.inputs["Blend"].default_value = 0.22
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "MULTIPLY"
    ab.inputs[1].default_value = 0.7
    nt.links.new(lw.outputs["Facing"], ab.inputs[0])
    nt.links.new(ab.outputs[0], mx.inputs["Fac"])
    nt.links.new(t.outputs[0], mx.inputs[1])
    nt.links.new(g.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def wasserglas(base, r=0.042, h=0.16, wasser=0.55):
    """Wie glas() aus dem Baukasten, aber klar durchsichtig."""
    b, n = V(base), 64
    vs = [b + V((math.cos(2 * math.pi * k / n) * q, math.sin(2 * math.pi * k / n) * q, z)) for q, z in ((r * 0.86, 0.004), (r, h)) for k in range(n)]
    _obj("glas", vs, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], klarglas())
    cyl(b + V((0, 0, 0.005)), r * 0.86, 0.010, mat((0.55, 0.66, 0.66), 0.08), seg=64)
    path([b + V((math.cos(2 * math.pi * k / 32) * (r - 0.001), math.sin(2 * math.pi * k / 32) * (r - 0.001), h)) for k in range(33)], 0.0013, mat((0.85, 0.92, 0.92), 0.05))
    if wasser:
        cyl(b + V((0, 0, 0.011 + h * wasser / 2)), r * 0.86 - 0.003, h * wasser, klarglas((0.74, 0.90, 0.90)), r2=r * 0.86 + 0.14 * r * wasser - 0.003, seg=64)


def rose_geneigt(base, height=0.33, lean=(0, 0), s=1.5, neigung=(18, 0), **kw):
    """Rose aus dem Baukasten, die Blüte neigt sich. neigung in Grad: (zur Kamera hin nach -Y, nach +X)."""
    vor = set(bpy.data.objects)
    top = rose(base, height, lean, s=s, **kw)
    bpy.context.view_layer.update()
    d = Matrix.Translation(top) @ (Matrix.Rotation(math.radians(neigung[0]), 4, "X") @ Matrix.Rotation(math.radians(neigung[1]), 4, "Y")) @ Matrix.Translation(-V(top))
    for o in bpy.data.objects:
        if o not in vor and o.name.startswith("petal"):
            o.matrix_world = d @ o.matrix_world
    return top


def saum(j, farbe, k=1.0):
    """Deckt die Hüfte ab, wo beim Vorbeugen sonst die Hose durch den Pullover oder Kittel kommt."""
    m = mat(farbe, 0.92, bump=0.35, scale=220, var=0.05)
    P, u, r = j["pelvis"], j["u"], j["r"]
    f = u.cross(r).normalized()
    prof = ((-0.125, 0.188, 0.126), (-0.07, 0.192, 0.128), (0.0, 0.184, 0.122), (0.07, 0.160, 0.108), (0.13, 0.142, 0.092))
    blob([], m, smooth=8, loft=[[(P + u * h * k, r * a * k, f * b * k) for h, a, b in prof]])


def kittelrock(j, k=1.0, laenge=0.56, spalt=0.035, farbe=WHITE, schwung=(0, 0, 0)):
    """Unterteil des Kittels, weiter als im Baukasten, damit die Hüfte nicht durchkommt. schwung versetzt den Saum."""
    m = mat(farbe, 0.8, bump=0.2, scale=50, var=0.08)
    P, u, r = j["pelvis"], j["u"], j["r"]
    f = u.cross(r).normalized()
    hang = ((j["knee_l"] + j["knee_r"]) / 2 - P).normalized()
    ax = (f - hang * f.dot(hang)).normalized()
    rows, seg = 16, 60
    knie = max(abs((j["knee_l"] - P).dot(r)), abs((j["knee_r"] - P).dot(r)))
    vs, fs = [], []
    for i in range(rows + 1):
        t = i / rows
        c = P + u * 0.15 * k * (1 - t) + hang * laenge * k * t + V(schwung) * t * t
        e = min(t / 0.28, 1)
        e = e * e * (3 - 2 * e)
        wx = (0.146 + 0.048 * e + max(knie / k + 0.065 - 0.194, 0.02) * max(t - 0.28, 0) / 0.72) * k
        wy = (0.104 + 0.032 * e + 0.035 * t) * k
        for q in range(seg + 1):
            w = math.pi / 2 + (spalt * t + (1 - 2 * spalt * t) * q / seg) * 2 * math.pi
            rip = 1 + 0.05 * t * math.sin(w * 8 + 0.8 * math.sin(t * 2.5)) + 0.025 * t * math.sin(w * 13 + 2)
            vs.append(c + r * math.cos(w) * wx * rip + ax * math.sin(w) * wy * rip)
    for i in range(rows):
        for q in range(seg):
            a = i * (seg + 1) + q
            fs.append((a, a + 1, a + seg + 2, a + seg + 1))
    o = _obj("kittelrock", vs, fs, m)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.006
    return o


def hemdschoss(j, k=1.0, farbe=GOWN, ueberhang=0.13):
    """OP-Hemd im Sitzen: liegt über den Oberschenkeln und fällt über die Knie. Ersetzt das Unterteil aus dem Baukasten."""
    alt = [o for o in bpy.data.objects if o.name.startswith("skirt")]
    bpy.data.objects.remove(alt[-1], do_unlink=True)
    m = mat(farbe, 0.85, bump=0.25, scale=120, var=0.12)
    P, u, r = j["pelvis"], j["u"], j["r"]
    f = V((0, 0, 1)).cross(r).normalized()
    z = V((0, 0, 1))
    km = (j["knee_l"] + j["knee_r"]) / 2
    sp = (j["knee_l"] - j["knee_r"]).dot(r)
    sp = abs(sp) / 2
    th = km - (P - u * 0.02)
    ph = math.degrees(math.atan2(th.dot(f), -th.dot(z)))
    ph0 = -math.degrees(math.atan2(u.dot(f), u.dot(z)))
    l = th.length
    t = th.normalized()
    rings = [(P + u * 0.17 * k, ph0, 0.150, 0.104), (P + u * 0.10 * k, ph0, 0.162, 0.116), (P + u * 0.03 * k + t * 0.02, ph0 * 0.6 + ph * 0.35, 0.182, 0.128),
             (P + t * l * 0.30, ph * 0.9, 0.195, 0.120), (P + t * l * 0.55, ph, 0.5 * (0.195 + sp + 0.085), 0.108), (P + t * l * 0.80, ph, sp + 0.085, 0.100),
             (km + t * 0.005, ph * 0.86, sp + 0.092, 0.098), (km + t * 0.045 - z * 0.035, ph * 0.45, sp + 0.100, 0.100), (km + t * 0.055 - z * ueberhang, ph * 0.16, sp + 0.108, 0.108)]
    seg, vs, fs, fein = 72, [], [], 5
    n = len(rings)
    zeilen = []
    for i in range(n - 1):  # weiche Zwischenringe
        for q in range(fein):
            v = q / fein
            p0, p1, p2, p3 = rings[max(i - 1, 0)], rings[i], rings[i + 1], rings[min(i + 2, n - 1)]
            cr = lambda a, b, c, d: b + (c - a) * (0.5 * v) + (a * 2 - b * 5 + c * 4 - d) * (0.5 * v * v) + (b * 3 - a - c * 3 + d) * (0.5 * v * v * v)
            zeilen.append(tuple(cr(p0[e], p1[e], p2[e], p3[e]) for e in range(4)))
    zeilen.append(rings[-1])
    for i, (c, w, a_, b_) in enumerate(zeilen):
        q = i / (len(zeilen) - 1)
        bv = f * math.cos(math.radians(w)) + z * math.sin(math.radians(w))
        for e in range(seg):
            g = 2 * math.pi * e / seg
            rip = 1 + 0.045 * q * math.sin(g * 9 + 1.5 * math.sin(q * 5)) + 0.02 * q * math.sin(g * 15 + 1)
            oben = 1 - 0.16 * max(math.sin(g), 0) * max(q - 0.45, 0) * (1 - abs(math.cos(g)) ** 2) * 1.6  # sinkt zwischen den Beinen ein
            vs.append(c + r * math.cos(g) * a_ * k * rip + bv * math.sin(g) * b_ * k * rip * oben)
    for i in range(len(zeilen) - 1):
        for e in range(seg):
            h = (e + 1) % seg
            fs.append((i * seg + e, i * seg + h, (i + 1) * seg + h, (i + 1) * seg + e))
    o = _obj("hemdschoss", vs, fs, m)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.005
    return o


# ------------------------------------------------------------ Hände mit Fingern
GRIFFE = {  # je Finger (Grundgelenk, Mitte, Spitze) in Grad, dann Daumen: (vor, seitlich, zur Handfläche) für zwei Glieder
    "locker": (((18, 25, 14), (22, 28, 16), (26, 32, 18), (30, 36, 20)), ((0.75, 0.60, 0.25), (0.92, 0.25, 0.30))),
    "flach": (((4, 8, 4), (3, 7, 4), (4, 8, 4), (6, 10, 5)), ((0.72, 0.68, 0.12), (0.90, 0.42, 0.10))),
    "offen": (((2, 12, 8), (6, 14, 8), (8, 18, 10), (6, 20, 12)), ((0.60, 0.78, 0.15), (0.80, 0.58, 0.12))),
    "faust": (((62, 88, 55), (66, 90, 55), (70, 92, 55), (74, 92, 55)), ((0.62, 0.38, 0.68), (0.55, -0.60, 0.58))),
    "greifen": (((38, 48, 30), (40, 50, 30), (43, 52, 30), (46, 54, 30)), ((0.45, 0.45, 0.77), (0.75, -0.10, 0.65))),
    "glas": (((26, 40, 26), (28, 42, 26), (30, 44, 26), (32, 46, 26)), ((0.40, 0.42, 0.80), (0.80, 0.0, 0.60))),
    "stift": (((40, 38, 18), (46, 48, 24), (58, 62, 34), (64, 70, 40)), ((0.62, 0.30, 0.72), (0.93, -0.12, 0.35))),
    "zange": (((50, 52, 24), (56, 56, 28), (62, 62, 34), (66, 68, 40)), ((0.55, 0.30, 0.78), (0.86, 0.02, 0.50))),
}


def hand_fein(w, d, innen, seite="r", griff="locker", k=1.0, skin=SKIN, unterarm=None, voxel=0.0032, spreiz=1.0):
    """Hand mit fünf Fingern. w Handgelenk, d Fingerrichtung, innen: wohin die Handfläche zeigt.
    griff: Name aus GRIFFE oder eigenes Tupel. Gibt Greifpunkt, Fingerspitzen und Achsen zurück."""
    w, d = V(w), V(d).normalized()
    pn = V(innen) - d * V(innen).dot(d)
    pn = pn.normalized() if pn.length > 1e-3 else d.orthogonal().normalized()
    a = d.cross(pn) * (1 if seite == "r" else -1)  # zur Daumenseite
    finger, daumen = GRIFFE[griff] if isinstance(griff, str) else griff
    caps, spitzen = [], []
    u = V(unterarm).normalized() if unterarm is not None else d
    caps.append((w - u * 0.045 * k, w, 0.0255 * k, 0.0250 * k))
    caps.append((w, w + d * 0.022 * k, 0.0250 * k, 0.0235 * k))
    lage = ((0.0310, 0.088, 0.072, 5), (0.0105, 0.094, 0.080, 1), (-0.0100, 0.090, 0.074, -3), (-0.0290, 0.079, 0.059, -8))
    for (sx, vor, lang, sp), win in zip(lage, finger):
        b = w + (d * vor + a * sx) * k
        caps.append((w + (d * 0.022 + a * sx * 0.52) * k, b, 0.0165 * k, 0.0118 * k))
        q = math.radians(sp * spreiz)
        d0 = d * math.cos(q) + a * math.sin(q)
        th, p, r0 = 0.0, b, 0.0100 if sx > -0.02 else 0.0088
        for gl, wi, r1 in zip((0.44, 0.31, 0.25), win, (0.92, 0.85, 0.74)):
            th += math.radians(wi)
            n = p + (d0 * math.cos(th) + pn * math.sin(th)) * gl * lang * k
            caps.append((p, n, r0 * k, r0 * r1 * k))
            p, r0 = n, r0 * r1
        spitzen.append(p)
    caps.append((w + (d * 0.020 + a * 0.012) * k, w + (d * 0.040 + a * 0.026 + pn * 0.010) * k, 0.0185 * k, 0.0165 * k))
    p, r0 = w + (d * 0.030 + a * 0.026 + pn * 0.008) * k, 0.0150
    for (x, y, z), lang, r1 in zip(daumen, (0.050, 0.034), (0.0112, 0.0088)):
        n = p + (d * x + a * y + pn * z).normalized() * lang * k
        caps.append((p, n, r0 * k, r1 * k))
        p, r0 = n, r1
    m = mat(skin, 0.55, bump=0.05, scale=90)
    obj = blob(caps, m, voxel=voxel, smooth=4, ell=[(w + (d * 0.055 + pn * 0.004) * k, Matrix((a, pn, d)).transposed() @ Matrix.Diagonal((0.037 * k, 0.0155 * k, 0.046 * k)))])
    return {"griff": w + (d * 0.088 + pn * 0.030) * k, "spitzen": spitzen, "daumen": p, "d": d, "a": a, "innen": pn, "w": w, "obj": obj}


def fuss(j, s, yaw, k=1.0, skin=SKIN):
    """Barfuß mit Zehen, Sohle auf dem Boden."""
    ank, q = j["foot_" + s], Matrix.Rotation(math.radians(yaw), 3, "Z")
    f, r, sg = q @ V((0, 1, 0)), q @ V((1, 0, 0)), (1 if s == "r" else -1)
    b = V((ank.x, ank.y, 0))
    P = lambda y, x, z: b + (f * y + r * x * sg + V((0, 0, z))) * k
    caps = [(ank, P(-0.02, 0, 0.040), 0.038 * k, 0.038 * k), (P(-0.03, 0, 0.036), P(0.10, -0.012, 0.026), 0.034 * k, 0.025 * k), (P(-0.03, 0.004, 0.034), P(0.09, 0.022, 0.021), 0.032 * k, 0.020 * k), (ank, P(0.07, -0.005, 0.036), 0.034 * k, 0.026 * k)]
    for i, (x, y, rad) in enumerate(((-0.026, 0.150, 0.0135), (-0.004, 0.150, 0.0098), (0.012, 0.142, 0.0092), (0.026, 0.132, 0.0088), (0.038, 0.120, 0.0082))):
        caps.append((P(0.095, x * 0.9, 0.020), P(y, x, rad), 0.013 * k, rad * k))
    blob(caps, mat(skin, 0.55, bump=0.05, scale=90), voxel=0.004, smooth=4)


def mit_haenden(rolle, links=None, rechts=None, k=1.0, yaw=0, skin=SKIN, barfuss=False, freie_arme=False, wer=None, **kw):
    """Baut eine Figur aus dem Baukasten und tauscht ihre Fäustlinge gegen Hände mit Fingern.
    links/rechts: dict(innen=Richtung der Handfläche, griff=Name, d=eigene Fingerrichtung)."""
    vor = set(bpy.data.objects)
    j = rolle(wer, yaw=yaw, **kw) if wer else rolle(yaw=yaw, **kw)
    haut = mat(skin, 0.55, bump=0.05, scale=90)
    neu = [o for o in bpy.data.objects if o not in vor and o.name.startswith("blob") and o.data.materials and o.data.materials[0] == haut]
    neu.sort(key=lambda o: (len(o.name), o.name))
    bpy.data.objects.remove(neu[-2], do_unlink=True)
    j["haut"] = [neu[-1]]
    j["haende"] = {}
    for s, h in (("l", links or {}), ("r", rechts or {})):
        e, w = j["elbow_" + s], j["hand_" + s]
        ua = (w - e).normalized()
        sg = 1 if s == "r" else -1
        innen = h.get("innen", -j["r"] * sg)
        j["haende"][s] = hand_fein(w, h.get("d", ua), innen, s, h.get("griff", "locker"), k, h.get("skin", skin), unterarm=ua)
        j["haut"].append(j["haende"][s]["obj"])
        if freie_arme:
            j["haut"].append(tube(e, w - ua * 0.02 * k, 0.045 * k, haut, 0.029 * k))
        if barfuss:
            fuss(j, s, yaw + h.get("fuss", 0), k, skin)
    j["neu"] = [o for o in bpy.data.objects if o not in vor]
    return j


# ------------------------------------------------------------ Räume
LABORTUER = 2.0


def labor(nacht=False, tuer_offen=78, kuehlschrank_offen=False, fenster_licht=True, tisch_rand=True, kuehl=True, tisch=True):
    """Der geflieste Raum. Kamera steht auf der Seite von -Y."""
    box((0, 0, -0.02), (7.4, 7, 0.04), fliesen("xy", (0.24, 0.27, 0.27), 0.30, 0.18, (0.09, 0.10, 0.10)))
    box((0, 0, 2.72), (7.4, 7, 0.04), mat((0.45, 0.48, 0.48), 0.9))
    wand((-3.0, 2.3), (3.2, 2.3), oeffnungen=[(-2.35, -1.15, 1.20, 2.07), (LABORTUER - 0.45, LABORTUER + 0.45, 0, 2.05)])
    wand((-3.0, -3.4), (-3.0, 2.42), oeffnungen=[(-0.9, 0.9, 1.15, 2.2)])
    wand((3.2, -3.4), (3.2, 2.42))
    glow = (0.06, 0.16, 0.22) if nacht else (0.72, 0.86, 1.0)
    fenster((-1.75, 2.37, 1.635), (1.2, 0.87), yaw=180, glow=glow, staerke=0.5 if nacht else 2.6, gardine=False)
    fenster((-3.06, 0, 1.675), (1.8, 1.05), yaw=-90, glow=glow, staerke=0.5 if nacht else 2.6, gardine=False)
    tuer(LABORTUER, 2.3, offen=tuer_offen)
    # Flur hinter der Tür: dieselben Fliesen
    box((LABORTUER, 3.9, 1.35), (4.4, 0.1, 2.7), fliesen("xz"))
    if kuehl:
        kuehlschrank((0.0, 1.97, 0), yaw=180, h=1.72, color=(0.78, 0.79, 0.78), offen=kuehlschrank_offen)
    # Waschbecken unter dem Fenster
    s = edelstahl(0.3)
    box((-1.75, 2.02, 0.84), (1.25, 0.54, 0.05), s, bevel=0.01)
    box((-1.75, 2.05, 0.42), (1.2, 0.48, 0.80), mat((0.50, 0.53, 0.53), 0.45), bevel=0.006)
    path([(-1.75, 2.22, 0.86), (-1.75, 2.22, 1.10), (-1.75, 2.16, 1.15), (-1.75, 2.06, 1.13), (-1.75, 2.05, 1.08)], 0.012, mat(STEEL, 0.15, 1))
    neonlampe((0, 0.3, 2.66), 1.5, yaw=90, farbe=(0.45, 0.95, 1.0) if nacht else (0.85, 0.95, 1.0), staerke=9 if nacht else 1.5)
    if tisch:
        metalltisch(rand=tisch_rand)


HAKEN = (1.29, 1.0, 1.72)   # Kittel neben Franks Tür
FRANKS_TUER = 0.55           # Mitte der Tür auf der Flurwand
AUSGANG = 2.95


def flur(tuer_offen=0, kittel=True):
    """Der Flur. Lange Wand bei y=1.0, Ausgang am rechten Ende (x=AUSGANG). Kamera steht bei -Y.
    Gibt die linke Taschenöffnung des Kittels zurück."""
    box((0, -0.6, -0.02), (9, 5, 0.04), fliesen("xy", (0.24, 0.27, 0.27), 0.30, 0.18, (0.09, 0.10, 0.10)))
    box((0, -0.6, 2.72), (9, 5, 0.04), mat((0.45, 0.48, 0.48), 0.9))
    wand((-4.2, 1.0), (AUSGANG + 0.12, 1.0), oeffnungen=[(FRANKS_TUER - 0.45, FRANKS_TUER + 0.45, 0, 2.05)])
    tuer(FRANKS_TUER, 1.0, offen=tuer_offen)
    box((FRANKS_TUER, 2.3, 1.3), (2.0, 0.05, 2.7), mat((0.03, 0.04, 0.05), 0.9))
    # Ende des Flurs mit der offenen Ausgangstür, draußen ist Nacht
    wand((AUSGANG, -3.6), (AUSGANG, 1.12), oeffnungen=[(-0.95, 0.10, 0, 2.08)])
    z = mat((0.10, 0.13, 0.13), 0.45)
    for y in (-0.98, 0.13):
        box((AUSGANG + 0.04, y, 1.05), (0.18, 0.07, 2.12), z, bevel=0.006)
    box((AUSGANG + 0.04, -0.425, 2.11), (0.18, 1.18, 0.07), z, bevel=0.006)
    box((AUSGANG + 1.6, -0.4, 1.4), (0.05, 5, 3.4), mat((0.10, 0.20, 0.44), emit=0.55))
    for x, y, h in ((1.35, -1.25, 5.0), (1.25, -0.55, 4.2), (1.4, 0.15, 5.4), (1.3, 0.75, 4.6)):
        baum((AUSGANG + x, y, 0), h, 0.07)
    box((AUSGANG + 0.9, -0.4, -0.03), (1.6, 5, 0.04), mat((0.05, 0.06, 0.07), 0.8))
    wand((-4.2, -3.6), (-4.2, 1.12))
    if kittel:
        p = kittel_am_haken(*HAKEN)
        tasche(p)
        q = p - V((0.20, 0, 0))
        tasche(q)
        return q


# ============================================================ Labor in v5 (Bilder 04b, 05a, 09a, 11a bis 11d)
TISCH = V((-0.45, 0.10, TISCH_H))     # Tischmitte, der Tisch steht quer zur Kamera
TISCH_MASS = (1.90, 0.76)
KUEHL = V((0.0, 1.97, 0.0))           # Kühlschrank mit Glastür, Front bei y = 1.67
ROEHRE = (0.55, 0.95, 1.0)            # Farbe der Leuchtstoffröhre nachts
BLUTROT = (0.24, 0.003, 0.006)        # heller als im Baukasten, sonst wird Blut im blaugrünen Licht schwarz
HANDSCHUH = (0.80, 0.83, 0.84)


def drehkoerper(prof, material, M=None, seg=48, name="dreh"):
    """Rotationskörper um die Z-Achse aus (Radius, Höhe). M setzt ihn in die Welt."""
    vs = [V((math.cos(2 * math.pi * k / seg) * r, math.sin(2 * math.pi * k / seg) * r, z)) for r, z in prof for k in range(seg)]
    fs = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(len(prof) - 1) for k in range(seg)]
    o = _obj(name, vs, fs, material)
    if M is not None:
        o.matrix_world = M
    return o


def achsen(pos, z, x=(1, 0, 0)):
    """Matrix: Punkt pos, Z-Achse nach z, X-Achse ungefähr nach x."""
    z = V(z).normalized()
    x = V(x) - z * V(x).dot(z)
    x = x.normalized() if x.length > 1e-3 else z.orthogonal().normalized()
    return Matrix.Translation(V(pos)) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


def pen_kuehlschrank(pos=KUEHL, yaw=180, tuer=0, glow=2.4, licht=16, schluessel=False, luecken=0.0, bretter=5):
    """Weißer Kühlschrank mit Glastür, voll mit grünen Pens, leuchtet grün. tuer = Öffnungswinkel in Grad.
    Angel bei yaw=180 rechts (+X), Griff und Schloss links. Gibt den Punkt des Schlosses zurück."""
    w, d, h = 0.68, 0.60, 1.80
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    P = lambda x, y, z: p + q @ V((x, y, z))
    m, innen = mat((0.78, 0.79, 0.78), 0.28), mat((0.62, 0.72, 0.68), 0.5)
    for sx in (-1, 1):
        box(P(sx * (w / 2 - 0.02), 0, h / 2), (0.04, d, h), m, (0, 0, yaw), bevel=0.006)
        box(P(sx * (w / 2 - 0.044), 0.02, h / 2), (0.006, d - 0.06, h - 0.2), innen, (0, 0, yaw))
        box(P(sx * (w / 2 - 0.055), d / 2 - 0.035, h / 2 + 0.04), (0.010, 0.012, h - 0.32), mat((0.45, 1.0, 0.62), emit=glow * 2.2), (0, 0, yaw))
    box(P(0, -d / 2 + 0.02, h / 2), (w, 0.04, h), innen, (0, 0, yaw))
    box(P(0, 0, h - 0.06), (w, d, 0.12), m, (0, 0, yaw), bevel=0.006)
    box(P(0, 0, 0.09), (w, d, 0.18), m, (0, 0, yaw), bevel=0.006)
    # Bretter und Pens: ein Pen, viele Kopien
    glasbrett = mat((0.55, 0.70, 0.66), 0.2)
    vor = set(bpy.data.objects)
    pen((0, 0, 0), (0, 0, 1), 0.15, glow)
    teile = [o for o in bpy.data.objects if o not in vor]
    rng = random.Random(4)
    hoehe = (h - 0.36) / bretter
    for b in range(bretter):
        z = 0.20 + b * hoehe
        box(P(0, 0.0, z), (w - 0.09, d - 0.10, 0.010), glasbrett, (0, 0, yaw))
        box(P(0, d / 2 - 0.075, z + 0.030), (w - 0.10, 0.006, 0.055), mat((0.72, 0.74, 0.74), 0.5), (0, 0, yaw))
        for r in range(2):
            for i in range(13):
                if rng.random() < luecken:
                    continue
                loc = P(-w / 2 + 0.075 + i * (w - 0.15) / 12 + rng.uniform(-0.004, 0.004), d / 2 - 0.11 - r * 0.10, z + 0.105)
                for o in teile:
                    n = o.copy()
                    bpy.context.scene.collection.objects.link(n)
                    n.location = loc
                    n.rotation_euler = (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 0)
    for o in teile:
        bpy.data.objects.remove(o, do_unlink=True)
    # Tür
    e = bpy.data.objects.new("kuehltuer", None)
    bpy.context.scene.collection.objects.link(e)
    st = mat(STEEL, 0.22, 1)
    ps = [box((x, 0.025, h / 2), (0.065, 0.05, h - 0.02), m, bevel=0.008) for x in (0.0325, w - 0.0325)]
    ps += [box((w / 2, 0.025, z), (w, 0.05, zh), m, bevel=0.008) for z, zh in ((0.075, 0.13), (h - 0.06, 0.10))]
    sch = box((w / 2, 0.025, h / 2), (w - 0.12, 0.006, h - 0.2), klarglas((0.90, 1.0, 0.95), 0.03))
    sch.visible_shadow = False
    ps.append(sch)
    ps.append(tube((w - 0.032, 0.095, 0.86), (w - 0.032, 0.095, 1.30), 0.011, st))
    for z in (0.88, 1.28):
        ps.append(tube((w - 0.032, 0.05, z), (w - 0.032, 0.095, z), 0.008, st))
    ps.append(cyl((w - 0.032, 0.054, 1.40), 0.018, 0.014, st, rot=(90, 0, 0)))
    ps.append(box((w - 0.032, 0.0615, 1.40), (0.003, 0.002, 0.014), mat((0.01, 0.01, 0.01))))
    if schluessel:
        ps.append(box((w - 0.032, 0.075, 1.40), (0.003, 0.03, 0.010), st))
        ps.append(cyl((w - 0.032, 0.098, 1.40), 0.012, 0.003, st, rot=(0, 90, 0)))
    for o in ps:
        o.parent = e
    e.location = P(-w / 2, d / 2 + 0.004, 0)
    e.rotation_euler = (0, 0, math.radians(yaw + tuer))
    if licht:  # grüner Schein in den Raum
        a = area(P(0, d / 2 + 0.07, 1.0), P(0, d / 2 + 2, 0.9), licht, (0.22, 1.0, 0.42), 0.55)
        a.data.shape = "RECTANGLE"
        a.data.size_y = 1.3
        a.visible_camera = a.visible_glossy = False
    return e.location + Matrix.Rotation(math.radians(yaw + tuer), 3, "Z") @ V((w - 0.032, 0.07, 1.40))


def kantine():
    """Was von der Großküche übrig ist: Töpfe, Kellen, Tellerstapel, gestapelte Stühle links hinten."""
    s, dk = edelstahl(0.25), mat((0.02, 0.022, 0.024), 0.5)
    for x, y, r, h in ((-2.18, 2.03, 0.155, 0.24), (-1.36, 2.05, 0.125, 0.17)):
        cyl((x, y, 0.866 + h / 2), r, h, s, seg=64)
        cyl((x, y, 0.868 + h), r * 1.03, 0.012, s, seg=64)
        tube((x - 0.03, y, 0.895 + h), (x + 0.03, y, 0.895 + h), 0.008, dk)
        for sx in (-1, 1):
            tube((x + sx * r, y, 0.866 + h * 0.75), (x + sx * (r + 0.03), y, 0.866 + h * 0.75), 0.010, dk)
    tube((-1.02, 2.265, 1.74), (-0.42, 2.265, 1.74), 0.007, s)
    for i, x in enumerate((-0.96, -0.84, -0.72, -0.60, -0.48)):
        l = 0.30 + 0.05 * (i % 3)
        tube((x, 2.25, 1.73), (x, 2.25, 1.73 - l), 0.005, s)
        blob([], s, voxel=0, ell=[(V((x, 2.235, 1.71 - l)), Matrix.Diagonal((0.042, 0.022, 0.042)))])
    for i in range(9):
        cyl((-0.72, 2.08, 0.915 + i * 0.011), 0.10, 0.007, mat((0.72, 0.73, 0.71), 0.2), r2=0.13)
    box((-0.75, 2.04, 0.89), (0.62, 0.50, 0.03), s, bevel=0.006)
    box((-0.75, 2.06, 0.44), (0.58, 0.44, 0.86), mat((0.50, 0.53, 0.53), 0.45), bevel=0.006)
    for i in range(4):
        stuhl((-2.62, 1.25 - 0.02 * i, 0.085 * i), -90, mat((0.30, 0.33, 0.34), 0.35, 0.6))


def labor_v5(nacht=True, kantine_an=True, kuehltuer=0, **kw):
    """Derselbe Raum für alle Laborbilder in v5: Tisch quer, Kühlschrank mit Glastür, Reste der Kantine.
    kw geht an pen_kuehlschrank(). Gibt den Punkt des Kühlschrankschlosses zurück."""
    labor(nacht=nacht, kuehl=False, tisch=False)
    metalltisch((TISCH.x, TISCH.y), TISCH_MASS)
    if kantine_an:
        kantine()
    return pen_kuehlschrank(tuer=kuehltuer, **kw)


def nachtlicht(key=1.0, fuell=1.0, flur_hell=1.0):
    """Licht für alle Nachtbilder im Labor: Röhre über dem Tisch, blaues Fenster, kalter Flur hinter der Tür."""
    world((0.08, 0.26, 0.32), 0.05)
    neonlampe((TISCH.x, 0.35, 2.60), 1.5, yaw=0, farbe=ROEHRE, staerke=7)
    spot((TISCH.x, 0.25, 2.52), (TISCH.x, 0.20, 0.8), 190 * key, (0.62, 0.95, 1.0), angle=112, blend=0.9, r=0.35)
    area((-2.8, 0.0, 2.0), (0.2, 0.4, 1.0), 16 * fuell, (0.20, 0.55, 0.85), 1.2)
    area((LABORTUER + 0.3, 3.5, 2.35), (LABORTUER - 0.1, 2.0, 0.9), 34 * flur_hell, (0.55, 0.88, 1.0), 0.8)
    area((0.3, -3.2, 2.3), (0.0, 0.8, 1.1), 13 * fuell, (0.30, 0.80, 0.92), 1.6)


# ------------------------------------------------------------ Sekt
def sektmat():
    m = klarglas((1.0, 0.80, 0.42), 0.05)
    return m


def sektglas(base, voll=0.7, liegt=None, s=1.0, dreh=0):
    """Sektglas. liegt=None steht, liegt=Winkel in Grad: umgekippt, Öffnung zeigt in diese Richtung."""
    b = V(base)
    if liegt is None:
        M = Matrix.Translation(b)
    else:
        a = math.radians(liegt)
        M = Matrix.Translation(b + V((0, 0, 0.030 * s))) @ achsen((0, 0, 0), (math.cos(a), math.sin(a), -0.045))
    M = M @ Matrix.Scale(s, 4)
    g = klarglas((0.90, 0.97, 0.97), 0.02)
    drehkoerper(((0.0005, 0.003), (0.031, 0.0025), (0.0315, 0.001), (0.0315, 0.000)), g, M)
    drehkoerper(((0.010, 0.003), (0.0042, 0.012), (0.0034, 0.045), (0.0042, 0.078), (0.012, 0.088)), mat((0.62, 0.72, 0.74), 0.06), M, seg=24)
    drehkoerper(((0.004, 0.084), (0.014, 0.092), (0.0235, 0.115), (0.0275, 0.145), (0.0268, 0.180), (0.0240, 0.215)), g, M)
    ring = [M @ V((math.cos(2 * math.pi * k / 32) * 0.0240, math.sin(2 * math.pi * k / 32) * 0.0240, 0.215)) for k in range(33)]
    path(ring, 0.0010 * s, mat((0.85, 0.95, 0.95), 0.05))
    if voll:
        z1 = 0.092 + 0.115 * voll
        prof = [(0.0005, 0.089), (0.0125, 0.0925), (0.0222, 0.115), (0.0262, 0.145), (0.0255, 0.180), (0.0232, 0.210)]
        teil = [p for p in prof if p[1] < z1]
        r = teil[-1][0]
        drehkoerper(teil + [(r, z1), (0.0005, z1)], glasmat((1.0, 0.76, 0.36), 0.10), M)
        rng = random.Random(round(b.x * 1000))
        for i in range(9):
            w, q = rng.uniform(0, 6.28), rng.uniform(0, 0.018)
            ball(M @ V((math.cos(w) * q, math.sin(w) * q, rng.uniform(0.10, z1))), 0.0011 * s, mat((1.0, 0.92, 0.7), 0.1, emit=1.2))


def sektflasche(base, liegt=None):
    b = V(base)
    M = Matrix.Translation(b) if liegt is None else achsen(b + V((0, 0, 0.044)), (math.cos(math.radians(liegt)), math.sin(math.radians(liegt)), -0.05))
    drehkoerper(((0.0005, 0), (0.040, 0.0), (0.043, 0.006), (0.043, 0.16), (0.036, 0.195), (0.018, 0.235), (0.0145, 0.27)), mat((0.010, 0.035, 0.018), 0.08), M)
    drehkoerper(((0.0150, 0.225), (0.0165, 0.27), (0.0170, 0.300), (0.0005, 0.302)), mat((0.50, 0.36, 0.12), 0.3, 0.8), M)
    drehkoerper(((0.0436, 0.045), (0.0436, 0.13)), mat((0.70, 0.67, 0.55), 0.6), M)


def lache(center, r, seed=1, art="blut", spritzer=10, strecken=(1, 1)):
    """Pfütze auf dem Tisch oder Boden. art: "blut" oder "sekt"."""
    vor = set(bpy.data.objects)
    blut((0, 0, 0), r, seed, "xy", spritzer, BLUTROT)
    m = None
    if art == "sekt":
        m = klarglas((1.0, 0.84, 0.50), 0.03)
        mx = next(n for n in m.node_tree.nodes if n.type == "MATH")
        mx.inputs[1].default_value = 1.6
    for o in bpy.data.objects:
        if o not in vor:
            o.location = V(center)
            o.scale = (strecken[0], strecken[1], 1)
            if m:
                o.data.materials.clear()
                o.data.materials.append(m)


def tropfkante(x, y, z=TISCH_H, laenge=0.10, seed=1, art="blut", n=4, breite=0.10):
    """Flüssigkeit läuft über die vordere Tischkante und tropft."""
    rng = random.Random(seed)
    m = mat(BLUTROT, 0.08) if art == "blut" else mat((0.62, 0.45, 0.16), 0.05)
    for i in range(n):
        xx = x + (i / max(n - 1, 1) - 0.5) * breite + rng.uniform(-0.008, 0.008)
        l = laenge * rng.uniform(0.35, 1.0)
        r = rng.uniform(0.0022, 0.0042)
        path([(xx, y + 0.012, z + 0.007), (xx, y - 0.009, z + 0.006), (xx, y - 0.0135, z - 0.006), (xx + rng.uniform(-0.004, 0.004), y - 0.011, z - l)], r, m)
        ball((xx, y - 0.011, z - l), r * 1.6, m, (1, 1, 1.4))
        if rng.random() < 0.7:
            ball((xx, y - 0.011, z - l - rng.uniform(0.05, 0.22)), r * 1.3, m, (1, 1, 1.5))


# ------------------------------------------------------------ Dinge auf Körpern
def _baeume(ziele):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    return [BVHTree.FromObject(o, dg) for o in ziele if o.type == "MESH" and o.data.polygons and not o.parent]


def fleck_auf(ziele, punkt, richtung, r=0.06, seed=1, spritzer=10, laeufe=0, color=BLUTROT, rauh=0.18, hoehe=0.0016, strecken=(1, 1), lauf_laenge=0.10, rough=0.22):
    """Blut auf Kleidung oder Haut. ziele: Objekte (z. B. J["neu"]), richtung: von außen auf den Körper zu.
    laeufe: so viele Rinnsale laufen nach unten."""
    baum = _baeume(ziele)
    d = V(richtung).normalized()
    x = d.cross(V((0, 0, 1)))
    x = x.normalized() if x.length > 1e-3 else V((1, 0, 0))
    y = x.cross(d).normalized()
    c, rng, m = V(punkt), random.Random(seed), mat(color, rough)

    def ort(u, v):
        tr = [t for t in (b.ray_cast(c + x * u + y * v - d * 0.35, d, 0.8) for b in baum) if t[0] is not None]
        if not tr:
            return None
        t = min(tr, key=lambda q: q[3])
        n = t[1] if t[1].dot(d) < 0 else -t[1]
        return t[0] + n * hoehe

    def fleck(u0, v0, rr, rauh_, ringe, seg):
        ph = [rng.uniform(0, 6.28) for _ in range(4)]
        vs, idx = [], {}
        for j in range(ringe + 1):
            for i in range(seg if j else 1):
                w = 2 * math.pi * i / seg
                q = rr * j / ringe * (1 + (rauh_ * math.sin(2 * w + ph[0]) + rauh_ * 0.7 * math.sin(3 * w + ph[1]) + rauh_ * 0.5 * math.sin(7 * w + ph[2]) + rauh_ * 0.35 * math.sin(13 * w + ph[3])))
                p = ort(u0 + math.cos(w) * q * strecken[0], v0 + math.sin(w) * q * strecken[1])
                if p is not None:
                    idx[j, i] = len(vs)
                    vs.append(p)
        fs = []
        for j in range(ringe):
            for i in range(seg):
                n = (i + 1) % seg
                k = [(0, 0), (1, i), (1, n)] if j == 0 else [(j, i), (j + 1, i), (j + 1, n), (j, n)]
                if all(t in idx for t in k):
                    pk = [vs[idx[t]] for t in k]
                    if max((a - b).length for a in pk for b in pk) < rr / ringe * 4 + 0.02:
                        fs.append(tuple(idx[t] for t in k))
        if fs:
            _obj("fleck", vs, fs, m)

    fleck(0, 0, r, rauh, 9, 60)
    for _ in range(spritzer):
        w, q = rng.uniform(0, 6.28), r * rng.uniform(1.15, 2.3)
        fleck(math.cos(w) * q * strecken[0], math.sin(w) * q * strecken[1], r * rng.uniform(0.04, 0.16), 0.08, 3, 14)
    for i in range(laeufe):
        u = rng.uniform(-0.7, 0.7) * r * strecken[0]
        pts = [ort(u + 0.002 * math.sin(t * 0.9 + i), -r * 0.4 * strecken[1] - t * 0.008) for t in range(int(lauf_laenge * rng.uniform(0.5, 1.0) / 0.008) + 4)]
        ok = []
        for p in pts:
            if p is None or (ok and (p - ok[-1]).length > 0.05):
                break
            ok.append(p)
        if len(ok) > 1:
            path(ok, rng.uniform(0.0022, 0.0036), m)


def streifen_auf(ziele, punkt, richtung, hoch, n=4, laenge=0.085, abstand=0.017, seed=2, dick=0.0052):
    """Vier schwarze Fingerstreifen auf einer Wange, von denen feine Adern wegwachsen.
    richtung: von außen auf die Haut zu, hoch: Verlauf der Finger."""
    baum, rng = _baeume(ziele), random.Random(seed)
    d = V(richtung).normalized()
    y = (V(hoch) - d * V(hoch).dot(d)).normalized()
    x = y.cross(d).normalized()
    c, m = V(punkt), mat((0.004, 0.003, 0.006), 0.32)

    def ort(u, v):
        tr = [t for t in (b.ray_cast(c + x * u + y * v - d * 0.15, d, 0.3) for b in baum) if t[0] is not None]
        if not tr:
            return None
        t = min(tr, key=lambda q: q[3])
        return t[0] + (t[1] if t[1].dot(d) < 0 else -t[1]) * 0.0003

    def linie(u, v, du, dv, l, r0, tiefe):
        ok, rich = [], 0.0
        st = max(4, int(l / 0.004))
        for i in range(st + 1):
            p = ort(u, v)
            if p is None or (ok and (p - ok[-1]).length > 0.02):
                break
            ok.append(p)
            if tiefe < 3 and i > 1 and rng.random() < (0.20 if tiefe == 0 else 0.22):
                sg = rng.choice((-1, 1))
                linie(u, v, du * 0.85 + sg * dv * 0.5, dv * 0.85 - sg * du * 0.5, l * rng.uniform(0.18, 0.40), min(r0 * 0.35, 0.0016), tiefe + 1)
            rich = rich * 0.7 + rng.uniform(-0.25, 0.25) * (0.35 if tiefe == 0 else 1.6)
            a = math.atan2(dv, du) + rich * 0.25
            du, dv = math.cos(a), math.sin(a)
            u, v = u + du * l / st, v + dv * l / st
        for i in range(len(ok) - 1):
            t = i / len(ok)
            q = r0 * (math.sin(math.pi * min(t * 0.9 + 0.12, 1)) ** 0.5 if tiefe == 0 else 1 - 0.7 * t)
            tube(ok[i], ok[i + 1], max(q, 0.0004), m)

    for i in range(n):
        u = (i - (n - 1) / 2) * abstand
        l = laenge * (1 - 0.16 * abs(i - 1.3))
        linie(u, l * 0.5 - 0.004 * i, 0.05, -1, l, dick, 0)


def schwarze_haut(a, b, skin=SKIN, von=0.15, bis=0.95, rauschen=0.35):
    """Hautmaterial, das bei Weltpunkt a schwarz ist und bis b in normale Haut übergeht."""
    a, b = V(a), V(b)
    m = bpy.data.materials.new("schwarzehaut")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.42
    g = nt.nodes.new("ShaderNodeNewGeometry")
    s = nt.nodes.new("ShaderNodeVectorMath")
    s.operation = "SUBTRACT"
    s.inputs[1].default_value = a
    dt = nt.nodes.new("ShaderNodeVectorMath")
    dt.operation = "DOT_PRODUCT"
    dt.inputs[1].default_value = (b - a) / (b - a).length_squared
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 55
    n.inputs["Detail"].default_value = 7
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = rauschen * 2
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = von, bis
    e[0].color, e[1].color = (0.006, 0.005, 0.008, 1), (*skin, 1)
    mi = e.new((von + bis) / 2)
    mi.color = (skin[0] * 0.22, skin[1] * 0.17, skin[2] * 0.22, 1)
    nt.links.new(g.outputs["Position"], s.inputs[0])
    nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    nt.links.new(s.outputs[0], dt.inputs[0])
    nt.links.new(n.outputs["Fac"], ad.inputs[0])
    sb = nt.nodes.new("ShaderNodeMath")
    sb.operation = "SUBTRACT"
    sb.inputs[1].default_value = rauschen
    nt.links.new(dt.outputs["Value"], sb.inputs[0])
    nt.links.new(sb.outputs[0], ad.inputs[2])
    nt.links.new(ad.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], p.inputs["Base Color"])
    return m


def person(rolle, links=None, rechts=None, k=1.0, yaw=0, skin=SKIN, wer=None, freie_arme=False, **kw):
    """Figur mit den ausgearbeiteten Händen aus set_keller (für alles, was nah an der Kamera ist).
    links/rechts: Argumente für set_keller.hand(), dazu weg=True: gar keine Hand bauen."""
    import set_keller as K
    vor = set(bpy.data.objects)
    j = rolle(wer, yaw=yaw, **kw) if wer else rolle(yaw=yaw, **kw)
    kopf = j["haut"][-1]
    for o in [o for o in bpy.data.objects if o not in vor]:
        if any(md.type == "REMESH" and abs(md.voxel_size - 0.0055) < 1e-6 for md in o.modifiers):
            bpy.data.objects.remove(o, do_unlink=True)
    j["haut"] = [kopf]
    hm = K.haut(skin)
    for s, a in (("l", links or {}), ("r", rechts or {})):
        a = dict(a)
        if a.pop("weg", False):
            continue
        w, e = j["hand_" + s], j["elbow_" + s]
        d = a.pop("d", None) or (w - e)
        pn = a.pop("pn", None) or -j["r"] * (1 if s == "r" else -1)
        a.setdefault("skin", hm)
        a.setdefault("arm", e if freie_arme else w + (e - w).normalized() * 0.045)
        a.setdefault("voxel", 0.002)
        j["H" + s] = K.hand(w, d, pn, s, k=k, **a)
        j["haut"].append(j["H" + s]["obj"])
    j["neu"] = [o for o in bpy.data.objects if o not in vor]
    return j


def umhang(j, k=1.0, farbe=(0.022, 0.024, 0.032), laenge=0.75, tisch_z=None, offen=0.30, rueck=0.0):
    """Mantel, der nur über den Schultern liegt, mit leeren Ärmeln. tisch_z: liegt unten auf dieser Höhe auf.
    offen: halbe Öffnung vorn in Radiant/pi."""
    m = mat(farbe, 0.85, bump=0.25, scale=60, var=0.10)
    P, u, r = j["pelvis"], j["u"], j["r"]
    f = u.cross(r).normalized()
    hals = P + u * 0.515 * k
    prof = ((0.0, 0.074, 0.070, 0.0), (0.018, 0.125, 0.084, 0.0), (0.040, 0.190, 0.100, 0.0), (0.075, 0.236, 0.118, 0.0), (0.14, 0.262, 0.134, 0.004), (0.24, 0.274, 0.150, 0.010), (0.40, 0.284, 0.166, 0.016), (0.60, 0.296, 0.182, 0.022), (0.80, 0.310, 0.200, 0.028), (1.00, 0.325, 0.215, 0.034))
    reihen, seg = 60, 110
    vs, fs = [], []
    for i in range(reihen + 1):
        t = i / reihen
        s = t ** 1.25 * laenge
        q = 0
        while q < len(prof) - 2 and prof[q + 1][0] < s:
            q += 1
        a0, a1 = prof[q], prof[q + 1]
        v = min(max((s - a0[0]) / (a1[0] - a0[0]), 0), 1)
        wx, wy, rf = (a0[n] + (a1[n] - a0[n]) * v for n in (1, 2, 3))
        for e in range(seg + 1):
            oe = offen * (0.55 + 0.45 * min(s / 0.3, 1))
            w = math.pi / 2 + (oe + (2 - 2 * oe) * e / seg) * math.pi
            fal = 1 + rf * 1.6 * math.sin(w * 7 + 0.7 * math.sin(s * 9)) + rf * 0.9 * math.sin(w * 12 + 1.7)
            zeltform = 1 - 0.35 * max(0, -math.sin(w)) * 0  # Rücken fällt gerade
            p = hals - V((0, 0, 1)) * s * 0.75 * k - u * s * 0.25 * k + r * math.cos(w) * wx * fal * k + f * (math.sin(w) * wy * fal * zeltform - rueck * s) * k
            if tisch_z is not None and p.z < tisch_z + 0.006:  # liegt auf dem Tisch auf und schiebt sich nach außen
                ueber = tisch_z + 0.006 - p.z
                aus = (r * math.cos(w) + f * min(math.sin(w), 0.15)).normalized()
                p = p + aus * ueber * 0.55
                p.z = tisch_z + 0.006 + 0.010 * abs(math.sin(w * 9 + ueber * 40)) * min(ueber / 0.05, 1)
            vs.append(p)
    for i in range(reihen):
        for e in range(seg):
            a = i * (seg + 1) + e
            fs.append((a, a + 1, a + seg + 2, a + seg + 1))
    o = _obj("umhang", vs, fs, m)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.007
    so.offset = 1
    # Kragen
    pts = []
    for i in range(25):
        w = math.pi / 2 + (offen * 0.6 + (2 - 1.2 * offen) * i / 24) * math.pi
        pts.append(hals + u * (0.012 + 0.012 * max(0, -math.sin(w))) * k + r * math.cos(w) * 0.080 * k + f * math.sin(w) * 0.078 * k)
    path(pts, 0.013 * k, m)
    for sx in (-1, 1):  # Revers und leere Ärmel
        a = hals + r * sx * 0.070 * k + f * 0.045 * k
        blob([(a, a - V((0, 0, 0.17)) * k + r * sx * 0.050 * k + f * 0.075 * k, 0.018 * k, 0.026 * k), (a - V((0, 0, 0.17)) * k + r * sx * 0.050 * k + f * 0.075 * k, a - V((0, 0, 0.36)) * k + r * sx * 0.075 * k + f * 0.085 * k, 0.026 * k, 0.010 * k)], m, voxel=0.008)
        s0 = P + u * 0.44 * k + r * sx * 0.232 * k
        s1 = s0 - V((0, 0, 0.24)) * k + r * sx * 0.060 * k + f * 0.01
        s2 = s1 - V((0, 0, 0.21)) * k + r * sx * 0.030 * k + f * 0.03
        blob([(s0, s1, 0.058 * k, 0.052 * k), (s1, s2, 0.052 * k, 0.050 * k)], m, voxel=0.010, smooth=8)
    return o


def leuchtmat(color, staerke=1.0):
    """Leuchtet nur, nimmt kein Raumlicht an (Bildschirme)."""
    m = mat((0.004, 0.004, 0.005), 0.12, emit=0.0, var=0.0, scale=round(sum(color) * 1000 + staerke * 7, 3))
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = staerke
    return m


def handy_video(center, normal, oben=(0, 0, 1), glow=3.0, s=1.0, quer=True, an=True):
    """Kesslers Handy mit dem Video von Eva: warmes Küchenlicht, zwei Tanzende als Schatten.
    normal: wohin der Bildschirm zeigt."""
    y = V(normal).normalized()
    z = (V(oben) - y * V(oben).dot(y)).normalized()
    x = y.cross(z).normalized()
    M = Matrix.Translation(V(center)) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(s, 4)
    b, h = (0.150, 0.074) if quer else (0.074, 0.150)

    def teil(o):
        o.matrix_world = M @ o.matrix_basis
        return o

    teil(box((0, 0, 0), (b, 0.009, h), mat((0.01, 0.01, 0.012), 0.3), bevel=0.004))
    if not an:
        teil(box((0, 0.0052, 0), (b - 0.010, 0.0008, h - 0.008), mat((0.004, 0.004, 0.005), 0.08)))
        return M
    teil(box((0, 0.0052, 0), (b - 0.010, 0.0008, h - 0.008), leuchtmat((1.0, 0.50, 0.17), glow)))
    k = min(b, h) / 0.074
    teil(box((-b * 0.27, 0.0060, h * 0.14), (0.030 * k, 0.0004, 0.030 * k), leuchtmat((1.0, 0.80, 0.48), glow * 1.8)))
    dk, ro = mat((0.030, 0.012, 0.008), 0.6), leuchtmat((0.55, 0.05, 0.04), glow * 0.35)
    for cx, col, neig in ((0.004, dk, 0.10), (0.024, ro, -0.12)):
        o = blob([], col, voxel=0, ell=[(V((cx + neig * 0.022, 0.0066, 0.016)), Matrix.Diagonal((0.0046, 0.0006, 0.0052))), (V((cx, 0.0066, -0.001)), Matrix.Diagonal((0.0064, 0.0006, 0.0125))), (V((cx - neig * 0.02, 0.0066, -0.019)), Matrix.Diagonal((0.0060 if col is dk else 0.0085, 0.0006, 0.0130)))])
        o.data.transform(Matrix.Scale(k, 4))
        teil(o)
    o = blob([(V((0.004, 0.0068, 0.006)), V((0.014, 0.0068, 0.013)), 0.0016, 0.0014), (V((0.024, 0.0068, 0.006)), V((0.014, 0.0068, 0.013)), 0.0016, 0.0014)], dk, voxel=0)
    o.data.transform(Matrix.Scale(k, 4))
    teil(o)
    return M


def flaeschchen(boden, achse=(0, 0, 1), fuell=0.7, glow=1.6, s=1.0):
    """Glasfläschchen mit grünem Mittel, Verschluss in Richtung achse. Gibt den Punkt der Gummikappe zurück."""
    M = achsen(boden, achse) @ Matrix.Scale(s, 4)
    drehkoerper(((0.0005, 0), (0.0145, 0), (0.0155, 0.003), (0.0155, 0.040), (0.0090, 0.050), (0.0085, 0.056)), klarglas((0.92, 1.0, 0.96), 0.03), M)
    unten = V(achse).z < 0
    a, b = (0.041 * (1 - fuell), 0.048) if unten else (0.002, 0.002 + 0.040 * fuell)
    drehkoerper(((0.0005, a), (0.0138, a), (0.0138, min(b, 0.040)), (0.0085 if unten else 0.0138, b), (0.0005, b)), mat(GREEN, 0.25, emit=glow), M)
    drehkoerper(((0.0005, 0.053), (0.0105, 0.053), (0.0105, 0.064), (0.0005, 0.064)), mat((0.62, 0.64, 0.66), 0.25, 0.9), M)
    return M @ V((0, 0, 0.064))


def tablet(center, normal, oben, glow=1.2):
    y = V(normal).normalized()
    z = (V(oben) - y * V(oben).dot(y)).normalized()
    M = Matrix.Translation(V(center)) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()
    for o in (box((0, 0, 0), (0.18, 0.009, 0.25), mat((0.02, 0.02, 0.022), 0.35), bevel=0.004), box((0, 0.0052, 0), (0.162, 0.0008, 0.226), mat((0.62, 0.82, 0.95), 0.3, emit=glow))):
        o.matrix_world = M @ o.matrix_basis


def handschuh():
    return mat(HANDSCHUH, 0.42, bump=0.06, scale=120)


def stulpe(j, s, k=1.0):
    """Umgeschlagener Rand des Handschuhs über dem Kittelärmel."""
    w, e = j["hand_" + s], j["elbow_" + s]
    d = (e - w).normalized()
    m = handschuh()
    tube(w - d * 0.004, w + d * 0.050 * k, 0.0335 * k, m, 0.0405 * k)
    q = d.to_track_quat("Z", "Y")
    path([w + d * 0.052 * k + q @ V((math.cos(2 * math.pi * i / 28) * 0.041 * k, math.sin(2 * math.pi * i / 28) * 0.041 * k, 0)) for i in range(29)], 0.0028 * k, m)


def mantelruecken(j, farbe, k=1.0, laenge=0.60):
    """Für Mantel und Kittel von hinten: ein glatter Rücken ohne Naht und ein weiter Schoß."""
    P, u, r = j["pelvis"], j["u"], j["r"]
    rs, fs = j["r"], j["f"]
    m = mat(farbe, 0.8, bump=0.2, scale=50, var=0.08)
    prof = ((0.06, 0.170, 0.118), (0.16, 0.166, 0.114), (0.26, 0.170, 0.116), (0.36, 0.180, 0.121), (0.42, 0.172, 0.108), (0.455, 0.140, 0.090))
    blob([], m, smooth=8, loft=[[(P + u * h * k - fs * 0.008 * k, rs * a * k, fs * b * k) for h, a, b in prof]])
    kittelrock(j, k, laenge=laenge, farbe=farbe)


def hustenblut(j, punkt, richtung, r=0.05, seed=3, color=(0.20, 0.004, 0.006)):
    """Aufs Hemd gehustetes Blut: mehrere eingezogene Flecken, viele Tröpfchen, ein paar Läufe."""
    rng = random.Random(seed)
    x = V(richtung).normalized().cross(V((0, 0, 1))).normalized()
    for i, (u, v, q, n, l) in enumerate(((0, 0, 1.0, 22, 2), (-0.9, 0.55, 0.62, 8, 0), (0.75, -0.75, 0.70, 6, 2), (0.5, 0.95, 0.42, 6, 0), (-0.55, -1.0, 0.40, 4, 1))):
        fleck_auf(j["neu"], V(punkt) + x * u * r + V((0, 0, v * r)), richtung, r * q, seed + i, n, l, color, 0.26, 0.0014 + 0.0003 * i, (1, 1.15), 0.09, 0.6)


def hemd(j, farbe, k=1.0):
    """Macht aus dem Pullover ein Hemd: Kragenecken und Knopfleiste."""
    m = mat(tuple(min(c * 1.12, 0.85) for c in farbe), 0.8, bump=0.1, scale=60)
    n, u, f, r = j["neck"], j["u"], j["f"], j["r"]
    for sx in (-1, 1):
        blob([(n + (r * sx * 0.058 + f * 0.020 + u * 0.004) * k, n + (r * sx * 0.030 + f * 0.066 - u * 0.016) * k, 0.015 * k, 0.015 * k),
              (n + (r * sx * 0.030 + f * 0.066 - u * 0.016) * k, n + (r * sx * 0.048 + f * 0.092 - u * 0.066) * k, 0.015 * k, 0.007 * k)], m, voxel=0.005, smooth=4)
        blob([(n + (r * sx * 0.058 + f * 0.020 + u * 0.004) * k, n + (r * sx * 0.045 - f * 0.050 + u * 0.012) * k, 0.015 * k, 0.015 * k)], m, voxel=0.005)


ANZUG = (0.030, 0.034, 0.048)


def hemd_krawatte(j, k=1.0, krawatte=(0.05, 0.09, 0.16), tief=0.0):
    """Weißes Hemd im Ausschnitt, Kragenecken und Krawatte über einem dunklen Oberteil (top=ANZUG)."""
    B = Matrix((j["r"], j["f"], j["u"])).transposed()
    c, u, f, r = j["chest"], j["u"], j["f"], j["r"]
    w, kr = mat((0.72, 0.74, 0.76), 0.75), mat(krawatte, 0.45, bump=0.1, scale=90)
    vorn = f * (0.036 + tief) * k
    blob([], w, voxel=0.007, ell=[(c + vorn + u * 0.050 * k, B @ Matrix.Diagonal((0.052 * k, 0.090 * k, 0.120 * k)))])
    n = j["neck"]
    for sx in (-1, 1):
        blob([(n + (r * sx * 0.056 + f * 0.022 - u * 0.004) * k, n + (r * sx * 0.020 + f * 0.070 - u * 0.020) * k, 0.014 * k, 0.014 * k),
              (n + (r * sx * 0.020 + f * 0.070 - u * 0.020) * k, n + (r * sx * 0.036 + f * 0.092 - u * 0.055) * k, 0.013 * k, 0.006 * k)], w, voxel=0.005, smooth=4)
    kn = n + (f * (0.132 + tief) - u * 0.046) * k
    blob([(kn, kn - u * 0.012 * k, 0.013 * k, 0.010 * k)], kr, voxel=0.004)
    pts = [kn - u * 0.012 * k, j["pelvis"] + (f * (0.137 + tief) + u * 0.420) * k, j["pelvis"] + (f * (0.126 + tief) + u * 0.320) * k]
    blob([(pts[0], pts[1], 0.009 * k, 0.014 * k), (pts[1], pts[2], 0.014 * k, 0.016 * k)], kr, voxel=0.005)


def anzug(j, k=1.0, farbe=ANZUG, krawatte=(0.05, 0.09, 0.16), schoss=0.27):
    """Macht aus kessler(mantel=False) einen Anzug: Hemd, Krawatte, Revers, Jackenschoß, weiße Manschetten."""
    hemd_krawatte(j, k, krawatte, tief=0.007)
    m = mat(farbe, 0.92, bump=0.35, scale=220, var=0.05)
    c, u, f, r, n = j["chest"], j["u"], j["f"], j["r"], j["neck"]
    knopf = c - u * 0.105 * k + f * 0.106 * k
    for sx in (-1, 1):
        a = n + (r * sx * 0.066 + f * 0.030 - u * 0.018) * k
        b = c + (r * sx * 0.062 + f * 0.106 + u * 0.040) * k
        blob([(a, b, 0.017 * k, 0.024 * k), (b, knopf + r * sx * 0.012 * k, 0.024 * k, 0.012 * k)], m, voxel=0.006, smooth=5)
    ball(knopf + f * 0.014 * k, 0.007 * k, mat((0.01, 0.01, 0.012), 0.3))
    P = j["pelvis"]
    prof = ((0.12 - schoss, 0.198, 0.138), (-0.06, 0.194, 0.135), (0.02, 0.180, 0.125), (0.12, 0.155, 0.108), (0.24, 0.159, 0.108), (0.35, 0.172, 0.113), (0.43, 0.165, 0.098), (0.47, 0.122, 0.078))
    blob([], m, smooth=6, loft=[[(P + u * h * k, r * a * k, f * b * k) for h, a, b in prof]])
    path([P + u * h * k + f * b * k for h, b in ((0.10, 0.113), (0.02, 0.124), (-0.06, 0.133), (0.125 - schoss, 0.137))], 0.0035 * k, m)
    for s in ("l", "r"):
        w, e = j["hand_" + s], j["elbow_" + s]
        d = (e - w).normalized()
        tube(w + d * 0.006 * k, w + d * 0.022 * k, 0.0300 * k, mat((0.72, 0.74, 0.76), 0.75), 0.034 * k)
        tube(w + d * 0.014 * k, w + d * 0.075 * k, 0.0425 * k, m, 0.043 * k)


# ------------------------------------------------------------ Szene 11: feste Plätze, damit die vier Bilder zusammenpassen
VSTIN_X, VSTAND_X = -0.86, -1.30      # Vorständin und Vorstand hinter dem Tisch, y ungefähr 0.75
KESSLER_TOT = V((0.93, 2.13, 0.12))   # hier sitzt Kessler in 11d an der Wand zwischen Kühlschrank und Tür


def raum_szene11(kuehltuer=0, licht=20, schluessel=False):
    """Raum und Licht für 11a bis 11d, immer gleich."""
    s = labor_v5(kuehltuer=kuehltuer, licht=licht, glow=2.4, schluessel=schluessel)
    nachtlicht(key=1.0)
    dunst((0, 0, 1.35), (5.9, 4.5, 2.6), 0.016)
    return s


def gaeste_tisch(umgekippt=False):
    """Der gedeckte Tisch. umgekippt=True: derselbe Tisch nach dem Sturz."""
    T = TISCH_H + 0.0005
    tuch = mat((0.62, 0.66, 0.68), 0.9, bump=0.3, scale=150)
    if not umgekippt:
        sektflasche((-0.62, 0.30, T))
        for x, y, v in ((-1.12, 0.22, 0.75), (-0.86, 0.16, 0.8), (-0.42, 0.20, 0.75), (-0.27, 0.26, 0.7)):
            sektglas((x, y, T), v)
        box((0.14, 0.10, T + 0.004), (0.34, 0.24, 0.008), edelstahl(0.18), bevel=0.003)
        box((0.14, 0.10, T + 0.010), (0.28, 0.18, 0.004), tuch, (0, 0, 3), bevel=0.001)
        return
    sektflasche((-0.36, 0.22, T), liegt=205)
    for x, y, w in ((-1.14, -0.04, 250), (-0.58, -0.12, 285), (-0.44, 0.06, 330)):
        sektglas((x, y, T), 0, liegt=w)
    sektglas((-0.27, 0.27, T), 0.7)
    box((0.14, 0.10, T + 0.004), (0.34, 0.24, 0.008), edelstahl(0.18), bevel=0.003)
    box((0.14, 0.10, T + 0.010), (0.28, 0.18, 0.004), tuch, (0, 0, 3), bevel=0.001)
    spritze((0.13, 0.10, T + 0.026), (1, 0.25, 0), 0.0, s=1.5)
    lache((-0.50, 0.02, T), 0.19, 4, "sekt", 16, (1.5, 0.9))
    lache((-1.06, -0.10, T), 0.12, 8, "sekt", 10, (1.3, 0.9))
    tropfkante(-0.76, TISCH.y - TISCH_MASS[1] / 2, laenge=0.20, seed=3, art="sekt", n=6, breite=0.20)   # nur Sekt: das Blut der beiden ist fest
    tropfkante(-0.46, TISCH.y - TISCH_MASS[1] / 2, laenge=0.14, seed=5, art="sekt", n=4, breite=0.18)


def adern_hand(H, seed=3, dick=0.0016, n=4):
    """Schwarze Adern in jeden Finger einer set_keller-Hand."""
    for i, kette in enumerate(H["finger"] + [H["daumen"]]):
        for q in range(len(kette) - 1):
            adern([H["obj"]], kette[q], kette[q + 1], radius=0.020, n=n, seed=seed + i * 7 + q, dick=dick)


def kittelkoerper(j, k=1.0, farbe=WHITE, **kw):
    """Kittel in einem Stück: glatter Rumpf ohne Naht an der Taille, dazu der weite Schoß."""
    P, u, r, f = j["pelvis"], j["u"], j["r"], j["f"]
    ohne_schoss(j)
    m = mat(farbe, 0.8, bump=0.2, scale=50, var=0.08)
    prof = ((-0.04, 0.176, 0.124), (0.02, 0.174, 0.122), (0.10, 0.165, 0.115), (0.17, 0.164, 0.114), (0.25, 0.171, 0.117), (0.35, 0.182, 0.121), (0.42, 0.176, 0.107), (0.468, 0.136, 0.087))
    blob([], m, smooth=8, loft=[[(P + u * h * k, r * a * k, f * b * k) for h, a, b in prof]])
    c, n = j["chest"], j["neck"]
    for sx in (-1, 1):  # Revers, das unten flach in der Knopfleiste endet
        a = n + (r * sx * 0.062 + f * 0.030 - u * 0.018) * k
        b = c + (r * sx * 0.052 + f * 0.106 + u * 0.040) * k
        blob([(a, b, 0.016 * k, 0.021 * k), (b, c + (r * sx * 0.010 + f * 0.098 - u * 0.120) * k, 0.021 * k, 0.010 * k)], m, voxel=0.006, smooth=6)
    return kittelrock(j, k, farbe=farbe, **kw)


def kopftuch(j, k=1.0, farbe=(0.30, 0.07, 0.10)):
    """Kopftuch mit Stirnrand, Knoten im Nacken und zwei Zipfeln."""
    c, hr, hf, hu = j["head"], j["hr"], j["hf"], j["hu"]
    L = lambda x, y, z: c + (hr * x + hf * y + hu * z) * k
    B = Matrix((hr, hf, hu)).transposed()
    m = mat(farbe, 0.85, bump=0.35, scale=70, var=0.25)
    blob([(L(0, -0.100, 0.000), L(0, -0.118, -0.018), 0.026 * k, 0.020 * k)], m, voxel=0.005, smooth=5,
         ell=[(L(0, -0.018, 0.046), B @ Matrix.Diagonal((0.086 * k, 0.098 * k, 0.092 * k))), (L(0, 0.010, 0.084), B @ Matrix.Diagonal((0.076 * k, 0.084 * k, 0.050 * k)))])
    n = 30
    pts = []
    for i in range(n + 1):  # Rand über Stirn und Ohren in den Nacken
        w = math.radians(-172 + 344 * i / n)
        pts.append(L(math.sin(w) * 0.080, math.cos(w) * 0.090 - 0.010, 0.036 + 0.036 * math.cos(w)))
    path(pts, 0.0075 * k, m)
    for sx, l in ((-1, 0.15), (1, 0.19)):
        a = L(sx * 0.008, -0.120, -0.016)
        b = a + (hr * sx * 0.030 - hf * 0.018 - hu * 0.05) * k
        d = V((0, 0, -1)) if abs(hu.z) > 0.5 else (-hf * 0.4 - V((0, 0, 1))).normalized()
        blob([(a, b, 0.012 * k, 0.020 * k), (b, b + d * (l - 0.05) * k + hr * sx * 0.012 * k, 0.020 * k, 0.012 * k)], m, voxel=0.005, smooth=5)


def ohne_schoss(j):
    """Entfernt den Mantelschoß aus dem Baukasten, wenn ein eigener gebaut wird."""
    revers = lambda o: any(md.type == "REMESH" and abs(md.voxel_size - 0.008) < 1e-6 for md in o.modifiers)
    for o in [o for o in j.get("neu", ()) if o.name.startswith("skirt") or revers(o)]:
        j["neu"].remove(o)
        bpy.data.objects.remove(o, do_unlink=True)


def tote_vorstaendin():
    """Vorständin nach dem Sturz, in 11b bis 11d immer gleich."""
    v = person(vorstaendin, k=0.94, skin=SKIN_PALE, pelvis=(VSTIN_X, 0.60, 0.985), yaw=180, lean=88, look=(VSTIN_X - 1.2, -0.42, 0.80), tilt=0,
               foot_l=(VSTIN_X + 0.10, 1.14, 0.03), foot_r=(VSTIN_X - 0.14, 1.20, 0.03),
               hand_l=(VSTIN_X + 0.34, -0.26, 0.935), elbow_l=(1, 0.2, 0.3), hand_r=(VSTIN_X - 0.24, -0.20, 0.93), elbow_r=(-1, 0.4, 0.3),
               links=dict(d=(0.25, -0.95, 0.10), pn=(0, 0, -1), finger=((8, 26, 18, 8), (6, 30, 20, 2), (10, 34, 22, -5), (12, 36, 24, -11))),
               rechts=dict(d=(-0.15, -0.95, -0.10), pn=(0, 0, -1)))
    kittelkoerper(v, 0.94, (0.42, 0.29, 0.17), laenge=0.52)
    kopftuch(v, 0.94)
    return v


def toter_vorstand():
    """Vorstand, über das linke Tischende gekippt (11c und 11d)."""
    x = VSTAND_X - 0.02
    m = mit_haenden(vorstand, k=1.04, top=ANZUG, pelvis=(x, 0.66, 0.96), yaw=176, lean=84, look=(x + 1.0, -0.30, 0.86),
                    foot_l=(x + 0.12, 1.12, 0.03), foot_r=(x - 0.12, 1.18, 0.03), hand_l=(x + 0.22, -0.36, 0.92), elbow_l=(1, 0.2, 0.3), hand_r=(x - 0.26, 0.10, 0.72), elbow_r=(-1, 0.3, 0.2))
    kittelkoerper(m, 1.04, (0.11, 0.12, 0.14), laenge=0.52)
    return m


def wischspur(x, z0, z1, breite=0.24, y=2.297, seed=3, n=30, color=(0.20, 0.003, 0.006)):
    """Breite Blutspur an der Rückwand, wo jemand mit dem Rücken heruntergerutscht ist: oben gerundet, streifig, unten ausgefranst."""
    rng = random.Random(seed)
    m = mat(color, 0.5)
    for i in range(n):
        o = (i + 0.5) / n * 2 - 1
        oben = z0 - 0.16 * o * o * abs(o) - rng.uniform(0, 0.05)
        unten = z1 + rng.uniform(0, 0.10) + (0.18 * rng.random() if rng.random() < 0.3 else 0)
        w = breite / n * rng.uniform(0.35, 0.95)
        ph, st = rng.uniform(0, 6.28), 18
        vs = []
        for q in range(st + 1):
            t = q / st
            z = oben + (unten - oben) * t
            xx = x + o * breite / 2 * (1 - 0.10 * t) + 0.006 * math.sin(t * 5 + 1.2) + 0.0012 * math.sin(t * 17 + ph)
            ww = w * min(1, t * 9 + 0.15) * (1 - 0.75 * max(t - 0.6, 0) / 0.4) * (0.8 + 0.2 * math.sin(t * 11 + ph))
            vs += [V((xx - ww, y - 0.0004 * (i % 3), z)), V((xx + ww, y - 0.0004 * (i % 3), z))]
        _obj("spur", vs, [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(st)], m)
