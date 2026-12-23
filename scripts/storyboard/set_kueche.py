"""Das Haus der Familie Voss: Küche, Flur mit Haustür und Schlafzimmer (Szenen 1, 4, 6 und 7).

Grundriss (Meter, Blick nach +Y): Rückwand y=1.55. Von links nach rechts: Tür zum Flur (x=-2.2),
Kühlschrank (x=-1.25), Küchenzeile mit Fenster (x=1.15), Kellertür (x=2.95).
Der Esstisch steht frei im Raum, der Sessel rechts davor mit Blick zum Tisch (sessel_pos=None lässt ihn weg).
Das Schlafzimmer ist ein eigener Raum mit eigenen Koordinaten, siehe schlafzimmer().
"""
import os
import sys
import types


def _lade_kit():
    """Lädt kit.py mit einer kleinen Korrektur im Speicher (die Datei bleibt, wie sie ist):
    Beide Hände krümmen sich zur Handfläche, Daumen innen. Einzelne Hände lassen sich weglassen (OHNE_HAND)."""
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit.py")
    with open(pfad) as fh:
        q = fh.read()
    for alt, neu in (("pn = d.cross(rs * sg)\n", "pn = d.cross(rs)\n"),
                     ("th = w + d * 0.025 * k - sd * sg * 0.026 * k", "th = w + d * 0.025 * k + sd * sg * 0.026 * k"),
                     ("+ pn * 0.35 - sd * sg * 0.45)", "+ pn * 0.35 + sd * sg * 0.45)"),
                     ("        hand_ells += [", "        if s not in OHNE_HAND: hand_ells += ["),
                     ("        skin_caps += [(w - d", "        if s not in OHNE_HAND: skin_caps += [(w - d"),
                     ("        skin_caps += [(th, th", "        if s not in OHNE_HAND: skin_caps += [(th, th")):
        if alt not in q:
            print("Hinweis: Handkorrektur passt nicht mehr zu kit.py:", alt.strip()[:40])
        q = q.replace(alt, neu)
    k = types.ModuleType("kit")
    k.__file__ = pfad
    k.OHNE_HAND = set()
    sys.modules["kit"] = k
    exec(compile(q, pfad, "exec"), k.__dict__)
    return k


kit = _lade_kit()
from kit import *  # noqa: E402,F401,F403

WAND = (0.42, 0.36, 0.27)
STRICK = (0.30, 0.17, 0.20)
TISCH = (0.70, -0.30)
SESSEL = (1.72, -1.50)
SESSEL_YAW = 4
Y0 = 1.55  # Innenseite der Rückwand


# ---------------------------------------------------------------- Materialien
def _welt_noise(color, rough, scale, var, bump, streck=(1, 1, 1)):
    """Struktur nach Weltposition, damit sie über mehrere Bauteile durchläuft."""
    m = bpy.data.materials.new("wn")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    g = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeVectorMath")
    mp.operation = "MULTIPLY"
    mp.inputs[1].default_value = streck
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 6
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = 1 - var
    r.inputs["To Max"].default_value = 1 + var
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    mx.inputs[0].default_value = color
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.01
    ln = nt.links.new
    ln(g.outputs["Position"], mp.inputs[0])
    ln(mp.outputs[0], n.inputs["Vector"])
    ln(n.outputs["Fac"], r.inputs["Value"])
    ln(r.outputs["Result"], mx.inputs["Scale"])
    ln(mx.outputs["Vector"], b.inputs["Base Color"])
    ln(n.outputs["Fac"], bp.inputs["Height"])
    ln(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def dielen():
    """Holzdielen entlang X mit dunklen Fugen und Maserung."""
    m = bpy.data.materials.new("dielen")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.37
    br.inputs["Color1"].default_value = (0.19, 0.105, 0.055, 1)
    br.inputs["Color2"].default_value = (0.13, 0.070, 0.037, 1)
    br.inputs["Mortar"].default_value = (0.02, 0.012, 0.008, 1)
    br.inputs["Scale"].default_value = 1
    br.inputs["Mortar Size"].default_value = 0.0035
    br.inputs["Brick Width"].default_value = 1.7
    br.inputs["Row Height"].default_value = 0.14
    g = nt.nodes.new("ShaderNodeNewGeometry")
    st = nt.nodes.new("ShaderNodeVectorMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = (1.6, 22, 1)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.6
    n.inputs["Detail"].default_value = 8
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = 0.78
    r.inputs["To Max"].default_value = 1.22
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    ln = nt.links.new
    ln(g.outputs["Position"], br.inputs["Vector"])
    ln(g.outputs["Position"], st.inputs[0])
    ln(st.outputs[0], n.inputs["Vector"])
    ln(n.outputs["Fac"], r.inputs["Value"])
    ln(br.outputs["Color"], mx.inputs[0])
    ln(r.outputs["Result"], mx.inputs["Scale"])
    ln(mx.outputs["Vector"], b.inputs["Base Color"])
    return m


def _von_bis(x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, bevel=bevel)


# ---------------------------------------------------------------- Raum
def raum(fenster_glow=(0.22, 0.34, 0.62), fenster_staerke=0.8, flur="zu", keller="zu", notiz=True, magnet=True,
         tisch_pos=TISCH, stuehle=(), sessel_pos=SESSEL, sessel_yaw=SESSEL_YAW, jacke=False, decke=True, deko=True, gardine=True, pfanne=False):
    """Baut die ganze Küche. flur: 'zu', 'offen' oder 'haustuer' (Haustür steht offen). keller: 'zu', 'spalt' oder 'licht' (Spalt mit Licht dahinter).
    stuehle: Liste (x, y, yaw). pfanne: Pfanne statt Wasserkessel auf dem Herd."""
    w = _welt_noise(WAND, 0.92, 3.0, 0.07, 0.05)
    holz = mat((0.36, 0.31, 0.23), 0.55)
    # Boden, Wände, Decke
    _von_bis(-3.3, 3.9, -7, 4.2, -0.04, 0, dielen())
    T, F = (-2.62, -1.78), (0.55, 1.75)
    for x0, x1, z0, z1 in ((-3.3, T[0], 0, 2.65), (*T, 2.05, 2.65), (T[1], F[0], 0, 2.65), (*F, 0, 1.075), (*F, 2.025, 2.65), (F[1], 3.9, 0, 2.65)):
        _von_bis(x0, x1, Y0, Y0 + 0.12, z0, z1, w)
    _von_bis(-3.4, -3.3, -7, 4.2, 0, 2.65, w)
    _von_bis(3.9, 4.0, -7, Y0 + 0.12, 0, 2.65, w)
    if decke:
        # ohne Flur endet die Decke an der Wand, damit die Sonne durchs Fenster kommt
        _von_bis(-3.4, 4.0, -3.4, Y0 + 0.12 if flur == "zu" else 4.2, 2.65, 2.7, mat((0.5, 0.47, 0.42), 0.95))
    for x0, x1 in ((-3.3, T[0] - 0.08), (T[1] + 0.08, -1.58), (2.42, 2.5), (3.4, 3.9)):
        _von_bis(x0, x1, Y0 - 0.018, Y0, 0, 0.09, holz, 0.004)

    # Kühlschrank und Zettel
    kuehlschrank((-1.25, 1.22, 0), yaw=180)
    if notiz or magnet:
        zettel((-1.18, 0.905, 1.07), yaw=180, w=0.24, h=0.18, papier=notiz, magnet=magnet)

    # Küchenzeile
    box((0.75, 1.3, 0.46), (3.3, 0.6, 0.80), mat((0.30, 0.25, 0.18), 0.6, var=0.1), bevel=0.01)
    box((0.75, 1.34, 0.03), (3.3, 0.5, 0.06), mat((0.03, 0.025, 0.02), 0.8))
    box((0.75, 1.27, 0.88), (3.35, 0.66, 0.04), mat(WOOD, 0.35, var=0.3, scale=9))
    for x in (-0.55, 0.2, 0.95, 1.7, 2.2):
        b = 0.68 if x < 2 else 0.24
        x = x if x < 2 else 2.21
        box((x, 0.995, 0.47), (b, 0.015, 0.70), mat((0.34, 0.29, 0.21), 0.55), bevel=0.006)
        tube((x - 0.06, 0.975, 0.75), (x + 0.06, 0.975, 0.75), 0.006, mat(STEEL, 0.3, 1))
    fl = tiles((0.44, 0.40, 0.31), (0.16, 0.14, 0.11), 0.1, 0.3)
    _von_bis(-0.93, F[0] - 0.04, Y0 - 0.01, Y0, 0.90, 1.40, fl)
    _von_bis(F[0] - 0.04, F[1] + 0.04, Y0 - 0.01, Y0, 0.90, 1.03, fl)
    _von_bis(F[1] + 0.04, 2.42, Y0 - 0.01, Y0, 0.90, 1.40, fl)

    # Fenster: die leuchtende Scheibe hält die Sonne nicht auf
    vorher = set(bpy.data.objects)
    fenster((1.15, 1.54, 1.55), (1.2, 0.95), yaw=180, glow=fenster_glow, staerke=fenster_staerke, gardine=gardine)
    neu = [o for o in bpy.data.objects if o not in vorher]
    neu[0].visible_shadow = False
    neu[0].location.y = Y0 + 0.11
    for o in neu:
        if o.name.startswith("gardine"):
            o.data.materials[0] = mat((0.72, 0.66, 0.54), 0.95, alpha=0.86)

    tuer_flur(flur)
    tuer_keller(keller)

    # Tisch, Stühle, Sessel
    tisch(tisch_pos, (1.3, 0.8, 0.75))
    for x, y, yw in stuehle:
        stuhl((x, y, 0), yw)
    if sessel_pos is not None:
        sessel((*sessel_pos, 0), sessel_yaw)
    if jacke:
        strickjacke(sessel_pos, sessel_yaw)

    if deko:
        _deko(pfanne)


def _rahmen(x0, x1, h, m):
    for x in (x0 - 0.045, x1 + 0.045):
        _von_bis(x - 0.045, x + 0.045, Y0 - 0.025, Y0 + 0.13, 0, h + 0.09, m, 0.006)
    _von_bis(x0 - 0.09, x1 + 0.09, Y0 - 0.025, Y0 + 0.13, h, h + 0.09, m, 0.006)


def tuer_flur(zustand="zu"):
    m = mat((0.50, 0.46, 0.38), 0.45)
    _rahmen(-2.62, -1.78, 2.05, m)
    if zustand == "zu":
        _von_bis(-2.62, -1.78, Y0 + 0.02, Y0 + 0.06, 0.01, 2.05, m)
        for z0, z1 in ((0.2, 0.9), (1.05, 1.9)):
            _von_bis(-2.5, -1.9, Y0 + 0.012, Y0 + 0.02, z0, z1, mat((0.44, 0.40, 0.33), 0.5), 0.004)
        tube((-1.86, Y0 - 0.02, 1.02), (-1.97, Y0 - 0.02, 1.02), 0.009, mat(STEEL, 0.3, 1))
        return
    if zustand == "haustuer":
        flur_haustuer(m)
        return
    # offen: Türblatt steht nach hinten in den Flur, dahinter der Flur mit Garderobe
    w = math.radians(118)
    d = V((math.cos(w), math.sin(w), 0))
    a = V((-2.62, Y0 + 0.14, 0))
    box(a + d * 0.41 + V((0, 0, 1.03)), (0.82, 0.04, 2.03), m, (0, 0, 118), bevel=0.004)
    n_ = V((d.y, -d.x, 0))
    tube(a + d * 0.76 + n_ * 0.05 + V((0, 0, 1.02)), a + d * 0.65 + n_ * 0.05 + V((0, 0, 1.02)), 0.009, mat(STEEL, 0.3, 1))
    fw = _welt_noise((0.50, 0.42, 0.30), 0.92, 3.0, 0.07, 0.05)
    _von_bis(-3.3, 0.6, 3.6, 3.7, 0, 2.65, fw)
    _von_bis(0.5, 0.6, Y0 + 0.12, 3.6, 0, 2.65, fw)
    _von_bis(-3.3, 0.5, 3.58, 3.6, 0, 0.09, m)
    # Garderobe
    _von_bis(-2.15, -1.25, 3.57, 3.6, 1.62, 1.70, mat(WOOD, 0.5))
    for i, c in enumerate(((0.10, 0.07, 0.05), (0.05, 0.08, 0.12))):
        x = -1.95 + i * 0.42
        blob([(V((x, 3.52, 1.60)), V((x, 3.50, 0.95)), 0.05, 0.13), (V((x - 0.1, 3.52, 1.48)), V((x - 0.15, 3.50, 0.95)), 0.04, 0.05), (V((x + 0.1, 3.52, 1.48)), V((x + 0.15, 3.50, 0.95)), 0.04, 0.05)], mat(c, 0.95, bump=0.4, scale=60))


def tuer_keller(zustand="zu"):
    """Alte Brettertür mit Riegel. 'spalt': einen Spalt offen, dahinter schwarz. 'licht': Spalt mit warmem Licht dahinter."""
    m = mat((0.11, 0.075, 0.05), 0.7, bump=0.25, var=0.35, scale=14)
    r = mat((0.17, 0.115, 0.075), 0.6, bump=0.1, var=0.2, scale=10)
    x0, x1, h = 2.58, 3.32, 1.95
    for x in (x0 - 0.04, x1 + 0.04):
        _von_bis(x - 0.04, x + 0.04, Y0 - 0.03, Y0, 0, h + 0.08, r, 0.006)
    _von_bis(x0 - 0.08, x1 + 0.08, Y0 - 0.03, Y0, h, h + 0.08, r, 0.006)
    _von_bis(x0, x1, Y0 - 0.004, Y0, 0, h, mat((1.0, 0.42, 0.13), 1.0, emit=0.75) if zustand == "licht" else mat((0.001, 0.001, 0.001), 1.0))
    a = {"zu": 0, "licht": 22}.get(zustand, -28)
    q = Matrix.Rotation(math.radians(a), 3, "Z")
    p = V((x1, Y0 - 0.022, 0))  # Angel rechts, Tür geht in die Küche auf
    n = 5
    bw = (x1 - x0) / n
    for i in range(n):
        box(p + q @ V((-(i + 0.5) * bw, 0, h / 2)), (bw - 0.008, 0.028, h - 0.02), m, (0, 0, a), bevel=0.004)
    for z in (0.35, 1.6):
        box(p + q @ V((-(x1 - x0) / 2, -0.022, z)), (x1 - x0 - 0.04, 0.02, 0.11), m, (0, 0, a), bevel=0.004)
        box(p + q @ V((-0.17, -0.036, z)), (0.34, 0.006, 0.035), mat((0.03, 0.03, 0.03), 0.5, 0.8), (0, 0, a))
    e = mat((0.05, 0.05, 0.05), 0.4, 0.9)
    tube(p + q @ V((-0.66, -0.05, 0.96)), p + q @ V((-0.66, -0.05, 1.10)), 0.010, e)
    box(p + q @ V((-0.66, -0.018, 1.03)), (0.045, 0.012, 0.2), e, (0, 0, a), bevel=0.003)


def _deko(pfanne=False):
    """Wandbrett mit Gläsern und Tassen, Wasserkessel oder Pfanne, Spüle, Brotkasten."""
    h = mat(WOOD, 0.45, var=0.3, scale=9)
    _von_bis(-0.78, 0.38, Y0 - 0.19, Y0, 1.60, 1.63, h, 0.004)
    for x in (-0.68, 0.28):
        _von_bis(x - 0.012, x + 0.012, Y0 - 0.15, Y0, 1.47, 1.60, h)
    farben = ((0.45, 0.20, 0.07), (0.55, 0.48, 0.34), (0.16, 0.20, 0.12), (0.50, 0.33, 0.12))
    for i, c in enumerate(farben):
        x = -0.66 + i * 0.13
        cyl((x, Y0 - 0.09, 1.63 + 0.07), 0.045, 0.14, mat(c, 0.35))
        cyl((x, Y0 - 0.09, 1.63 + 0.15), 0.046, 0.02, mat((0.3, 0.28, 0.24), 0.4, 0.6))
    for x in (0.0, 0.12, 0.24):
        cyl((x, Y0 - 0.09, 1.63 + 0.04), 0.03, 0.08, mat((0.62, 0.58, 0.50), 0.3), r2=0.042)
    # Wasserkessel auf der Herdplatte
    _von_bis(-0.72, -0.22, 1.05, 1.50, 0.90, 0.912, mat((0.02, 0.02, 0.022), 0.15))
    if pfanne:
        bratpfanne((-0.46, 1.20, 0.914))
        _spuele()
        return
    k = mat((0.45, 0.10, 0.06), 0.25)
    blob([], k, voxel=0.008, ell=[(V((-0.48, 1.28, 0.985)), Matrix.Diagonal((0.10, 0.10, 0.075)))])
    tube((-0.40, 1.28, 0.99), (-0.33, 1.28, 1.06), 0.018, k, 0.011)
    path([(-0.55, 1.28, 1.04), (-0.54, 1.28, 1.11), (-0.48, 1.28, 1.14), (-0.42, 1.28, 1.11), (-0.41, 1.28, 1.04)], 0.008, mat((0.02, 0.02, 0.02), 0.5))
    _spuele()


def _spuele():
    """Wasserhahn unter dem Fenster, Brotkasten und Holzbrett."""
    st = mat(STEEL, 0.2, 1)
    path([(1.15, 1.46, 0.90), (1.15, 1.46, 1.02), (1.15, 1.43, 1.07), (1.15, 1.35, 1.08), (1.15, 1.31, 1.05)], 0.011, st)
    # Brotkasten und Holzbretter
    box((2.10, 1.33, 0.99), (0.36, 0.22, 0.18), mat((0.40, 0.30, 0.17), 0.5, var=0.15, scale=8), bevel=0.04)
    box((0.30, 1.48, 1.05), (0.24, 0.02, 0.30), mat(WOOD, 0.45, var=0.3, scale=9), (-8, 0, 0), bevel=0.01)


# ---------------------------------------------------------------- Requisiten
def haengelampe(pos=TISCH, z=1.62, an=True, energie=60, farbe=WARM):
    """Emaillelampe über dem Tisch. z ist die Unterkante des Schirms."""
    x, y = pos
    e = mat((0.05, 0.10, 0.075), 0.3)
    n = 48
    prof = ((0.022, 0.215), (0.05, 0.20), (0.065, 0.15), (0.13, 0.085), (0.19, 0.02), (0.195, 0.0))
    vs = [V((x + math.cos(2 * math.pi * k / n) * r, y + math.sin(2 * math.pi * k / n) * r, z + h)) for r, h in prof for k in range(n)]
    fs = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)]
    kit._obj("schirm", vs, fs, e)
    vi = [V((x + (v.x - x) * 0.965, y + (v.y - y) * 0.965, v.z - 0.004)) for v in vs]
    kit._obj("schirm_innen", vi, fs, mat((0.9, 0.72, 0.45), 0.6, emit=1.6) if an else mat((0.7, 0.68, 0.6), 0.6))
    tube((x, y, z + 0.21), (x, y, 2.65), 0.005, mat((0.01, 0.01, 0.01), 0.7))
    if an:
        ball((x, y, z + 0.05), 0.035, mat((1.0, 0.78, 0.48), emit=22))
        spot((x, y, z + 0.03), (x, y, 0), energie, farbe, angle=140, blend=0.6, r=0.06)
    else:
        ball((x, y, z + 0.05), 0.035, mat((0.8, 0.78, 0.7), 0.2))


def tischlampe(base, an=True, energie=14, farbe=WARM, h=0.40):
    """Kleine Stehlampe mit Stoffschirm."""
    b = V(base)
    f = mat((0.24, 0.13, 0.06), 0.4)
    cyl(b + V((0, 0, 0.012)), 0.065, 0.024, f)
    tube(b + V((0, 0, 0.02)), b + V((0, 0, h - 0.10)), 0.011, f)
    n = 48
    vs = [b + V((math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, z)) for r, z in ((0.125, h - 0.17), (0.075, h + 0.02)) for k in range(n)]
    s = kit._obj("schirm", vs, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], mat((0.95, 0.62, 0.32), 0.9, emit=2.3) if an else mat((0.6, 0.5, 0.38), 0.9))
    s.visible_shadow = False
    if an:
        ball(b + V((0, 0, h - 0.09)), 0.024, mat((1.0, 0.75, 0.42), emit=16))
        point(b + V((0, 0, h - 0.07)), energie, farbe, r=0.07)


def suppenteller(center, voll=True):
    c = V(center)
    p = mat((0.78, 0.75, 0.68), 0.2)
    n = 48
    prof = ((0.045, 0.0), (0.06, 0.006), (0.085, 0.030), (0.12, 0.040), (0.121, 0.044), (0.084, 0.036), (0.055, 0.012), (0.001, 0.010))
    vs = [c + V((math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, h)) for r, h in prof for k in range(n)]
    kit._obj("teller", vs, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)], p)
    if voll:
        cyl(c + V((0, 0, 0.026)), 0.072, 0.006, mat((0.72, 0.27, 0.04), 0.12), r2=0.079)
        for i in range(9):
            a, r = i * 2.4, 0.012 + 0.052 * ((i * 0.37) % 1)
            cyl(c + V((math.cos(a) * r, math.sin(a) * r, 0.0295)), 0.007, 0.003, mat((0.12, 0.28, 0.05) if i % 3 else (0.8, 0.42, 0.06), 0.4))


def dampf(center, h=0.30, r=0.055, dichte=9.0):
    """Aufsteigender Dampf über Suppe oder Kaffee."""
    m = bpy.data.materials.new("dampf")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    ln, new = nt.links.new, nt.nodes.new
    tc = new("ShaderNodeTexCoord")
    st = new("ShaderNodeVectorMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = (1, 1, 0.42)
    n = new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 16
    n.inputs["Detail"].default_value = 3
    n.inputs["Distortion"].default_value = 1.6
    ln(tc.outputs["Object"], st.inputs[0])
    ln(st.outputs[0], n.inputs["Vector"])
    kante = new("ShaderNodeMapRange")
    kante.inputs["From Min"].default_value, kante.inputs["From Max"].default_value = 0.52, 0.74
    ln(n.outputs["Fac"], kante.inputs["Value"])
    sp = new("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sp.inputs[0])
    xy = new("ShaderNodeCombineXYZ")
    ln(sp.outputs["X"], xy.inputs["X"])
    ln(sp.outputs["Y"], xy.inputs["Y"])
    le = new("ShaderNodeVectorMath")
    le.operation = "LENGTH"
    ln(xy.outputs[0], le.inputs[0])
    rad = new("ShaderNodeMapRange")
    rad.inputs["From Min"].default_value, rad.inputs["From Max"].default_value = r, r * 0.2
    ln(le.outputs["Value"], rad.inputs["Value"])
    hoch = new("ShaderNodeMapRange")
    hoch.inputs["From Min"].default_value, hoch.inputs["From Max"].default_value = h / 2, -h / 2
    ln(sp.outputs["Z"], hoch.inputs["Value"])
    werte = [kante.outputs[0], rad.outputs[0], hoch.outputs[0]]
    aus = werte[0]
    for w in werte[1:]:
        mu = new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        ln(aus, mu.inputs[0])
        ln(w, mu.inputs[1])
        aus = mu.outputs[0]
    mu = new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = dichte
    ln(aus, mu.inputs[0])
    v = new("ShaderNodeVolumeScatter")
    v.inputs["Color"].default_value = (1, 1, 1, 1)
    ln(mu.outputs[0], v.inputs["Density"])
    ln(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return box(V(center) + V((0, 0, h / 2)), (2 * r, 2 * r, h), m)


def loeffel(a, b):
    a, b = V(a), V(b)
    s = mat(STEEL, 0.2, 1)
    tube(a, b, 0.004, s)
    ball(b, 0.018, s, (0.8, 1.2, 0.35), (0, 0, math.degrees(math.atan2((b - a).y, (b - a).x)) - 90))


def blutbeutel(center, yaw=0, s=1.0):
    """Voller Blutbeutel mit weißem Etikett und Schlauch, liegt flach."""
    q, c = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(center)
    rot = mat((0.33, 0.004, 0.008), 0.12)
    n, mm = 16, 20
    vs = []
    for j in range(mm + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / mm * 2 - 1
            w = max(0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 4))
            vs.append(c + q @ V((u * 0.062 * s, v * 0.092 * s, 0.004 + 0.030 * s * w ** 0.55)))
    kit._obj("beutel", vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(mm) for i in range(n)], rot)
    box(c + V((0, 0, 0.003)), (0.142 * s, 0.205 * s, 0.004), mat((0.45, 0.06, 0.06), 0.15), (0, 0, yaw), bevel=0.0015)
    et = [c + q @ V((x * s, y * s, 0.0355 * s + 0.002 - 9.0 * (x * x) - 0.9 * (y - 0.015) ** 2)) for y in (-0.03, 0.0, 0.03, 0.055) for x in (-0.036, -0.018, 0, 0.018, 0.036)]
    kit._obj("etikett", et, [(r * 5 + i, r * 5 + i + 1, r * 5 + i + 6, r * 5 + i + 5) for r in range(3) for i in range(4)], mat((0.85, 0.84, 0.8), 0.7))
    path([c + q @ V((x * s, y * s, z)) for x, y, z in ((0.0, 0.10, 0.006), (0.0, 0.15, 0.006), (0.03, 0.19, 0.006), (0.08, 0.19, 0.006), (0.10, 0.15, 0.006), (0.09, 0.11, 0.006))], 0.0035, mat((0.40, 0.01, 0.015), 0.15))


def strickstoff(color, rippen=0.35, skala=62):
    """Strick mit feinen senkrechten Rippen."""
    m = bpy.data.materials.new("strick")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.96
    ln, new = nt.links.new, nt.nodes.new
    g = new("ShaderNodeNewGeometry")
    wv = new("ShaderNodeTexWave")
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = skala
    wv.inputs["Distortion"].default_value = 1.2
    wv.inputs["Detail"].default_value = 2
    n = new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 260
    ln(g.outputs["Position"], wv.inputs["Vector"])
    ln(g.outputs["Position"], n.inputs["Vector"])
    ad = new("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.6
    ln(n.outputs["Fac"], ad.inputs[0])
    ln(wv.outputs["Fac"], ad.inputs[2])
    bp = new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = rippen
    bp.inputs["Distance"].default_value = 0.004
    ln(ad.outputs[0], bp.inputs["Height"])
    ln(bp.outputs["Normal"], b.inputs["Normal"])
    r = new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.72, 1.12
    ln(wv.outputs["Fac"], r.inputs["Value"])
    mx = new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    mx.inputs[0].default_value = color
    ln(r.outputs["Result"], mx.inputs["Scale"])
    ln(mx.outputs["Vector"], b.inputs["Base Color"])
    return m


def strickjacke(sessel_pos, yaw):
    """Die Strickjacke der Mutter hängt über der Rückenlehne: Schultern oben, Ärmel lose herunter."""
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V((*sessel_pos, 0))
    m = strickstoff(STRICK)
    bund = strickstoff(tuple(c * 0.78 for c in STRICK), 0.6, 95)
    W = lambda x, y, z: p + q @ V((x, y, z))
    hinten = lambda z: -0.428 - (z - 0.66) * 0.158  # Rückseite der Lehne

    # Rückenteil: (z oder None, y, halbe Breite). Beginnt vorn auf der Lehne, läuft über die Kante nach hinten
    reihen = [(1.02, -0.250, 0.150), (1.075, -0.275, 0.165), (1.108, -0.330, 0.185), (1.112, -0.400, 0.205), (1.092, -0.462, 0.225), (1.045, -0.500, 0.243)]
    for i in range(1, 15):
        z = 1.045 - i * 0.0325
        reihen.append((z, hinten(z) - 0.022, 0.243 + 0.002 * i))
    nx, vs = 56, []
    for j, (z, y, w) in enumerate(reihen):
        t = max(0, (j - 5) / (len(reihen) - 6))
        for i in range(nx + 1):
            u = i / nx * 2 - 1
            falte = t * (0.012 * math.sin(u * 9 + 1.2 + t) + 0.007 * math.sin(u * 17 + t * 3)) + 0.004 * math.sin(u * 4 + j * 0.8)
            zug = 0.010 * math.exp(-((abs(u) - 0.8 + 0.5 * t) / 0.10) ** 2) * (1 - t)  # Zugfalten von der Schulter
            vs.append(W(u * w + 0.006 * math.sin(j * 0.7), y - abs(falte) - zug, z - 0.022 * t * (0.5 + 0.5 * math.cos(u * 2.6 + 0.4))))
    o = kit._obj("jacke", vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(len(reihen) - 1) for i in range(nx)], m)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness, so.offset = 0.012, 0
    sb = o.modifiers.new("u", "SUBSURF")
    sb.levels = sb.render_levels = 1
    # Bund unten und Kragen
    for dz, r in ((0.0, 0.0125), (0.014, 0.0125), (0.028, 0.012)):
        path([vs[(len(reihen) - 1) * (nx + 1) + i] + V((0, 0, dz)) for i in range(0, nx + 1, 2)], r, bund)
    kr = []
    for i in range(21):
        u = i / 20 * 2 - 1
        b_ = math.sqrt(max(0, 1 - u * u))
        kr.append(W(u * 0.092, -0.345 - 0.150 * b_, 1.118 - 0.050 * b_ ** 2.2))
    path(kr, 0.0135, bund)
    # Ärmel
    for sx, l, k in ((-1, 0.0, 0.0), (1, 0.035, 0.012)):
        a = [(0.200, -0.462, 1.072), (0.258, -0.500, 1.035), (0.300, -0.512, 0.955), (0.318 + k, -0.515, 0.86), (0.324 + k, -0.512, 0.76), (0.318, -0.505, 0.665), (0.326 + k, -0.500, 0.585 - l)]
        P = [W(x * sx, y, z) for x, y, z in a]
        rr = [0.046, 0.053, 0.050, 0.046, 0.047, 0.040, 0.038]
        caps = [(P[i], P[i + 1], rr[i], rr[i + 1]) for i in range(len(P) - 1)]
        for i, t in ((2, 0.4), (3, 0.1), (3, 0.7), (4, 0.5)):  # Stauchfalten
            c = P[i].lerp(P[i + 1], t)
            caps.append((c - q @ V((0.012, 0, 0.004 * sx)), c + q @ V((0.012, 0, 0.004 * sx)), rr[i] * 0.93, rr[i] * 0.93))
        blob(caps, m, voxel=0.008, smooth=5)
        d = (P[-1] - P[-2]).normalized()
        for i in range(4):
            c = P[-1] + d * (0.004 + i * 0.013)
            blob([(c, c + d * 0.004, 0.0345, 0.0345)], bund, voxel=0.005, smooth=2)


def pflaster(a, b, r=0.045, breite=0.024, oben=V((0, 0, 1))):
    """Pflaster quer über einen Unterarm (Achse a nach b)."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    s = d.cross(oben).normalized()
    n = s.cross(d).normalized()
    c = (a + b) / 2
    vs = [c + d * k * breite / 2 + (n * math.cos(w) + s * math.sin(w)) * (r + 0.0025) for k in (-1, 1) for w in [math.radians(-62 + 124 * i / 12) for i in range(13)]]
    kit._obj("pflaster", vs, [(i, i + 1, i + 14, i + 13) for i in range(12)], mat((0.86, 0.80, 0.70), 0.7))


def ohne_hand(rolle, seiten, **kw):
    """Figur bauen, aber die Hände 'l', 'r' oder 'lr' weglassen, damit hand_fein() sie ersetzen kann."""
    kit.OHNE_HAND = set(seiten)
    try:
        return rolle(**kw)
    finally:
        kit.OHNE_HAND = set()


def hocker(pos, h=0.45):
    m = mat(WOOD, 0.5, bump=0.1, var=0.25, scale=12)
    p = V(pos)
    cyl(p + V((0, 0, h - 0.018)), 0.17, 0.036, m)
    for w in (0.6, 2.2, 3.7, 5.3):
        d = V((math.cos(w), math.sin(w), 0))
        tube(p + d * 0.11 + V((0, 0, h - 0.03)), p + d * 0.17, 0.016, m, 0.013)


def hand_fein(gelenk, richtung, handflaeche, seite="r", beuge=(0.35, 0.5, 0.35), daumen=(0.7, 0.3), spreiz=0.08,
              skin=SKIN, s=1.0, aermel=None, arm_laenge=0.32, arm_richtung=None, haargummi=False, beugen=None):
    """Hand mit einzelnen Fingern für Nahaufnahmen, samt Unterarm im Ärmel.

    gelenk Handgelenk, richtung Handgelenk zu den Fingern, handflaeche wohin die Innenseite zeigt.
    beuge Winkel der drei Fingergelenke in rad, beugen optional pro Finger (Zeige- bis kleiner Finger).
    daumen (Abspreizung zur Seite, Beugung zur Innenseite).
    """
    w = V(gelenk)
    d = V(richtung).normalized()
    n = V(handflaeche)
    n = (n - d * n.dot(d)).normalized()
    # q zeigt zum Daumen
    q = d.cross(n) if seite == "r" else n.cross(d)
    q.normalize()
    m = mat(skin, 0.5, bump=0.06, scale=160, var=0.05)
    caps, tips = [], []
    basis = ((0.030, 0.092, 0.0100), (0.0100, 0.097, 0.0104), (-0.0105, 0.093, 0.0099), (-0.0290, 0.083, 0.0088))
    laengen = ((0.043, 0.026, 0.021), (0.048, 0.030, 0.022), (0.044, 0.028, 0.021), (0.034, 0.021, 0.019))
    hub = w + d * 0.012 * s
    for i, ((qo, l0, r), ls) in enumerate(zip(basis, laengen)):
        b = beugen[i] if beugen else beuge
        k0 = w + (d * l0 + q * qo - n * 0.002) * s
        caps.append((hub + q * qo * 0.55 * s, k0, 0.0165 * s, (r + 0.0025) * s))
        sp = spreiz * (1.5 - i)
        dd = (d * math.cos(sp) + q * math.sin(sp)).normalized()
        a, ang = k0, 0.0
        rr = r
        for j in range(3):
            ang += b[j]
            v = dd * math.cos(ang) + n * math.sin(ang)
            e = a + v * ls[j] * s
            caps.append((a, e, rr * s, (rr - 0.0009) * s))
            a, rr = e, rr - 0.0009
        tips.append(a)
    # Handballen und Daumen
    caps.append((w + (q * 0.012 + d * 0.022 + n * 0.006) * s, w + (q * 0.030 + d * 0.060 + n * 0.006) * s, 0.017 * s, 0.013 * s))
    caps.append((w + (-q * 0.016 + d * 0.022 + n * 0.005) * s, w + (-q * 0.022 + d * 0.065 + n * 0.005) * s, 0.016 * s, 0.013 * s))
    t0 = w + (q * 0.026 + d * 0.034 + n * 0.006) * s
    a1 = daumen[0]
    v1 = (d * math.cos(a1) + q * math.sin(a1) + n * daumen[1]).normalized()
    t1 = t0 + v1 * 0.040 * s
    v2 = (d * math.cos(a1 * 0.55) + q * math.sin(a1 * 0.55) + n * daumen[1] * 1.7).normalized()
    t2 = t1 + v2 * 0.031 * s
    v3 = (d * math.cos(a1 * 0.25) + q * math.sin(a1 * 0.25) + n * daumen[1] * 2.2).normalized()
    t3 = t2 + v3 * 0.022 * s
    caps += [(t0, t1, 0.0145 * s, 0.0118 * s), (t1, t2, 0.0118 * s, 0.0108 * s), (t2, t3, 0.0108 * s, 0.0088 * s)]
    tips.append(t3)
    ad = V(arm_richtung).normalized() if arm_richtung is not None else -d
    caps += [(w + ad * 0.09 * s, w, 0.029 * s, 0.0255 * s), (w, w + d * 0.03 * s, 0.0245 * s, 0.022 * s)]
    blob(caps, m, voxel=0.0026 * s, smooth=5)
    if aermel:
        st = mat(aermel, 0.94, bump=0.5, scale=190, var=0.08)
        bd = mat(tuple(c * 0.78 for c in aermel), 0.95, bump=0.7, scale=260)
        a, e = w + ad * 0.075 * s, w + ad * arm_laenge
        blob([(a, e, 0.041 * s, 0.055 * s), (a + ad * 0.05, a + ad * 0.065, 0.047 * s, 0.046 * s), (a + ad * 0.11, a + ad * 0.125, 0.050 * s, 0.049 * s)], st, voxel=0.006, smooth=8)
        blob([(a - ad * 0.030 * s, a + ad * 0.012 * s, 0.0375 * s, 0.040 * s)], bd, voxel=0.004, smooth=3)
    if haargummi:
        qq = ad.to_track_quat("Z", "Y")
        c = w + ad * 0.022 * s
        k = 40
        path([c + qq @ V((math.cos(i * 2 * math.pi / k) * 0.0305 * s, math.sin(i * 2 * math.pi / k) * 0.0305 * s, 0.0025 * math.sin(i * 0.9))) for i in range(k + 1)], 0.0052 * s, mat((0.006, 0.006, 0.007), 0.85, bump=0.6, scale=400))
    return tips


def bratpfanne(pos, stiel=-62):
    """Schwarze Pfanne mit Pfannkuchen. stiel: Winkel des Griffs in Grad."""
    c = V(pos)
    m = mat((0.02, 0.02, 0.022), 0.3, 0.4)
    n = 48
    prof = ((0.001, 0.0), (0.105, 0.0), (0.135, 0.042), (0.131, 0.042), (0.102, 0.005), (0.001, 0.005))
    vs = [c + V((math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, h)) for r, h in prof for k in range(n)]
    kit._obj("pfanne", vs, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)], m)
    d = V((math.cos(math.radians(stiel)), math.sin(math.radians(stiel)), 0))
    tube(c + d * 0.13 + V((0, 0, 0.036)), c + d * 0.31 + V((0, 0, 0.062)), 0.011, m, 0.013)
    cyl(c + V((0, 0, 0.012)), 0.094, 0.012, mat((0.62, 0.36, 0.10), 0.7, bump=0.3, scale=60, var=0.35))


# ---------------------------------------------------------------- Flur mit offener Haustür
FLUR_Y = 3.62  # Innenseite der Wand mit der Haustür
HAUSTUER = (-2.28, -1.36)


def flur_haustuer(m):
    """Flur hinter der Küchentür. Die Haustür gegenüber steht offen, dahinter Hof, Bäume und Nachthimmel."""
    x0, x1 = HAUSTUER
    fw = _welt_noise((0.50, 0.42, 0.30), 0.92, 3.0, 0.07, 0.05)
    # Küchentür, ganz in den Flur aufgeschlagen
    _von_bis(-2.665, -2.625, Y0 + 0.14, Y0 + 0.96, 0.01, 2.04, m, 0.004)
    for a, b, z0, z1 in ((-3.3, x0, 0, 2.65), (x1, 0.6, 0, 2.65), (x0, x1, 2.08, 2.65)):
        _von_bis(a, b, FLUR_Y, FLUR_Y + 0.14, z0, z1, fw)
    _von_bis(0.5, 0.6, Y0 + 0.12, FLUR_Y, 0, 2.65, fw)
    for a, b in ((-3.3, x0 - 0.09), (x1 + 0.09, 0.5)):
        _von_bis(a, b, FLUR_Y - 0.02, FLUR_Y, 0, 0.09, m)
    for x in (x0 - 0.045, x1 + 0.045):
        _von_bis(x - 0.045, x + 0.045, FLUR_Y - 0.025, FLUR_Y + 0.16, 0, 2.17, m, 0.006)
    _von_bis(x0 - 0.09, x1 + 0.09, FLUR_Y - 0.025, FLUR_Y + 0.16, 2.08, 2.17, m, 0.006)
    # Haustür, dunkelgrün, Angel rechts, nach innen offen
    g = mat((0.045, 0.085, 0.065), 0.4)
    w = math.radians(-100)
    d = V((math.cos(w), math.sin(w), 0))
    a = V((x1 - 0.01, FLUR_Y - 0.03, 0))
    box(a + d * 0.45 + V((0, 0, 1.03)), (0.90, 0.045, 2.04), g, (0, 0, -100), bevel=0.004)
    n = V((d.y, -d.x, 0))
    for zc, h in ((0.55, 0.75), (1.5, 0.85)):
        box(a + d * 0.45 + n * 0.026 + V((0, 0, zc)), (0.62, 0.012, h), mat((0.035, 0.068, 0.052), 0.45), (0, 0, -100), bevel=0.004)
    tube(a + d * 0.80 + n * 0.06 + V((0, 0, 1.04)), a + d * 0.70 + n * 0.06 + V((0, 0, 1.04)), 0.010, mat(STEEL, 0.25, 1))
    # Schwelle und draußen
    _von_bis(x0 - 0.3, x1 + 0.3, FLUR_Y + 0.10, FLUR_Y + 0.9, -0.03, 0.012, mat((0.12, 0.12, 0.125), 0.7, bump=0.3, scale=30))
    _von_bis(-14, 12, FLUR_Y + 0.6, 26, -0.10, 0.002, mat((0.018, 0.024, 0.020), 0.9, bump=0.6, scale=8))
    nachthimmel(24)
    for x, y, h in ((-6.4, 17, 5.5), (-3.6, 20, 7.2), (2.1, 18, 4.4), (3.5, 21, 7.6), (-1.4, 24, 3.6)):
        baum((x, y, 0), h, color=(0.006, 0.010, 0.016))


def nachthimmel(y, unten=(0.075, 0.15, 0.36), oben=(0.012, 0.025, 0.085), h=9.0, staerke=1.0):
    """Leuchtende Himmelsfläche mit Verlauf, steht quer zu Y."""
    m = bpy.data.materials.new("himmel")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    new, ln = nt.nodes.new, nt.links.new
    g, s, r, mx, e = new("ShaderNodeNewGeometry"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeMapRange"), new("ShaderNodeMix"), new("ShaderNodeEmission")
    mx.data_type = "RGBA"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.0, h
    ln(g.outputs["Position"], s.inputs[0])
    ln(s.outputs["Z"], r.inputs["Value"])
    ln(r.outputs["Result"], mx.inputs["Factor"])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*unten, 1), (*oben, 1)
    ln(mx.outputs[2], e.inputs["Color"])
    e.inputs["Strength"].default_value = staerke
    ln(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    kit._obj("himmel", [(-30, y, -1), (30, y, -1), (30, y, 22), (-30, y, 22)], [(0, 1, 2, 3)], m, smooth=False)


# ---------------------------------------------------------------- Schlafzimmer
# Eigener Grundriss: Kopfende an der linken Wand (x=-1.25), Bett längs zu X, Türwand rechts (x=3.05),
# Fenster in der Rückwand (y=1.95). Der Nachttisch steht vorn neben dem Kopfende.
ZIMMER = dict(x0=-1.25, x1=3.05, y0=-2.75, y1=1.95)
BETT = dict(x0=-1.18, x1=0.90, y0=0.0, y1=1.35, z=0.50)
NACHTTISCH = (-0.93, -0.27, 0.56)  # Mitte und Höhe der Platte
ZTUER = (-1.15, -0.29)


def schlafzimmer(fenster_glow=(0.10, 0.17, 0.36), fenster_staerke=0.55, tuer="zu", vorn=False, nachttisch=True, schrank=True):
    """Schlafzimmer der Eltern. tuer: 'zu' oder 'offen' (dahinter der Flur mit offener Haustür im Morgenlicht).
    vorn=True baut auch die Wand hinter der Kamera, mit einer Fensteröffnung, durch die eine sun() scheinen kann."""
    R = ZIMMER
    w = _welt_noise(WAND, 0.92, 3.0, 0.07, 0.05)
    m = mat((0.50, 0.46, 0.38), 0.45)
    _von_bis(R["x0"] - 0.2, 6.4, R["y0"] - 0.4, R["y1"] + 0.2, -0.04, 0, dielen())
    _von_bis(R["x0"] - 0.12, 6.4, R["y0"] - 0.12, R["y1"] + 0.12, 2.55, 2.62, mat((0.5, 0.47, 0.42), 0.95))
    _von_bis(R["x0"] - 0.12, R["x0"], R["y0"] - 0.12, R["y1"] + 0.12, 0, 2.6, w)
    # Rückwand mit Fenster
    fx0, fx1, fz0, fz1 = 0.95, 1.95, 1.0, 2.05
    for a, b, z0, z1 in ((R["x0"], fx0, 0, 2.6), (fx1, 6.4, 0, 2.6), (fx0, fx1, 0, fz0), (fx0, fx1, fz1, 2.6)):
        _von_bis(a, b, R["y1"], R["y1"] + 0.12, z0, z1, w)
    _von_bis(R["x0"], R["x1"], R["y1"] - 0.018, R["y1"], 0, 0.09, m, 0.004)
    vorher = set(bpy.data.objects)
    fenster(((fx0 + fx1) / 2, R["y1"] - 0.01, (fz0 + fz1) / 2), (fx1 - fx0, fz1 - fz0), yaw=180, glow=fenster_glow, staerke=fenster_staerke)
    neu = [o for o in bpy.data.objects if o not in vorher]
    neu[0].location.y = R["y1"] + 0.11
    for o in neu:
        if o.name.startswith("gardine"):
            o.data.materials[0] = mat((0.72, 0.66, 0.54), 0.95, alpha=0.86)
    # Türwand rechts
    x, (t0, t1) = R["x1"], ZTUER
    for a, b, z0, z1 in ((R["y0"] - 0.12, t0, 0, 2.6), (t1, R["y1"], 0, 2.6), (t0, t1, 2.05, 2.6)):
        _von_bis(x, x + 0.12, a, b, z0, z1, w)
    for a, b in ((R["y0"], t0 - 0.09), (t1 + 0.09, R["y1"])):
        _von_bis(x - 0.018, x, a, b, 0, 0.09, m, 0.004)
    for y in (t0 - 0.045, t1 + 0.045):
        _von_bis(x - 0.025, x + 0.145, y - 0.045, y + 0.045, 0, 2.14, m, 0.006)
    _von_bis(x - 0.025, x + 0.145, t0 - 0.09, t1 + 0.09, 2.05, 2.14, m, 0.006)
    if tuer == "zu":
        _von_bis(x + 0.02, x + 0.06, t0, t1, 0.01, 2.05, m)
        for z0, z1 in ((0.2, 0.9), (1.05, 1.9)):
            _von_bis(x + 0.012, x + 0.02, t0 + 0.12, t1 - 0.12, z0, z1, mat((0.44, 0.40, 0.33), 0.5), 0.004)
        tube((x - 0.02, t0 + 0.08, 1.02), (x - 0.02, t0 + 0.19, 1.02), 0.009, mat(STEEL, 0.3, 1))
    else:
        _flur_morgen(x, t0, t1, m)
    if vorn:  # Wand hinter der Kamera mit Fensteröffnung für die Morgensonne
        y, (a0, a1, z0, z1) = R["y0"], VORNFENSTER
        for a, b, c, d in ((R["x0"], a0, 0, 2.6), (a1, R["x1"], 0, 2.6), (a0, a1, 0, z0), (a0, a1, z1, 2.6)):
            _von_bis(a, b, y - 0.12, y, c, d, w)
        for u in (a0, (a0 + a1) / 2, a1):
            _von_bis(u - 0.025, u + 0.025, y - 0.08, y - 0.03, z0, z1, m)
        for u in (z0, z0 + (z1 - z0) * 0.66, z1):
            _von_bis(a0, a1, y - 0.08, y - 0.03, u - 0.025, u + 0.025, m)
    if nachttisch:
        nachttisch_bauen()
    if schrank:
        kleiderschrank((2.45, 1.62, 0))


VORNFENSTER = (0.75, 1.95, 0.95, 2.15)


def _flur_morgen(x, t0, t1, m):
    """Der Flur hinter der Schlafzimmertür. Am Ende steht die Haustür offen, draußen ist es schon hell."""
    fw = _welt_noise((0.50, 0.42, 0.30), 0.92, 3.0, 0.07, 0.05)
    X = 5.0
    h0, h1 = t0 - 0.10, t1 - 0.02
    # Türblatt, in den Flur aufgeschlagen, Angel hinten (links im Bild)
    _von_bis(x + 0.14, x + 0.95, t1 + 0.005, t1 + 0.045, 0.01, 2.04, m, 0.004)
    for a, b, z0, z1 in ((ZIMMER["y0"] - 0.12, h0, 0, 2.6), (h1, ZIMMER["y1"], 0, 2.6), (h0, h1, 2.08, 2.6)):
        _von_bis(X, X + 0.14, a, b, z0, z1, fw)
    for y in (h0 - 0.045, h1 + 0.045):
        _von_bis(X - 0.025, X + 0.16, y - 0.045, y + 0.045, 0, 2.17, m, 0.006)
    _von_bis(X - 0.025, X + 0.16, h0 - 0.09, h1 + 0.09, 2.08, 2.17, m, 0.006)
    # helles Draußen, wirft selbst keinen Schatten, damit die Sonne hindurchkommt
    h = _von_bis(X + 1.6, X + 1.62, h0 - 3, h1 + 3, -0.5, 4.5, mat((1.0, 0.90, 0.74), emit=3.2))
    h.visible_shadow = False
    _von_bis(X + 0.1, X + 1.6, h0 - 1.2, h1 + 1.2, -0.03, 0.01, mat((0.30, 0.29, 0.27), 0.8, bump=0.3, scale=30))


def nachttisch_bauen(pos=NACHTTISCH):
    x, y, h = pos
    m = mat(WOOD, 0.45, var=0.3, scale=9)
    box((x, y, h - 0.0125), (0.46, 0.42, 0.025), m, bevel=0.006)
    box((x, y, h - 0.115), (0.42, 0.38, 0.18), mat((0.16, 0.08, 0.036), 0.5, var=0.25, scale=9), bevel=0.004)
    box((x, y - 0.194, h - 0.115), (0.36, 0.012, 0.13), m, bevel=0.004)
    ball((x, y - 0.208, h - 0.115), 0.012, mat(STEEL, 0.3, 1))
    box((x, y, 0.16), (0.42, 0.38, 0.02), m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((x + sx * 0.19, y + sy * 0.17, (h - 0.03) / 2), (0.035, 0.035, h - 0.03), m)


def kleiderschrank(pos, b=1.05, t=0.58, h=2.05):
    """Alter Holzschrank, Front nach -Y."""
    x, y, _ = pos
    m = mat((0.13, 0.065, 0.032), 0.5, bump=0.08, var=0.3, scale=6)
    box((x, y, h / 2 + 0.03), (b, t, h - 0.06), m, bevel=0.008)
    box((x, y - 0.02, h + 0.01), (b + 0.08, t + 0.06, 0.05), m, bevel=0.012)
    for sx in (-1, 1):
        box((x + sx * b / 4, y - t / 2 - 0.008, h / 2 + 0.05), (b / 2 - 0.03, 0.02, h - 0.22), mat((0.16, 0.08, 0.04), 0.45, bump=0.08, var=0.3, scale=6), bevel=0.006)
        box((x + sx * b / 4, y - t / 2 - 0.020, h / 2 + 0.05), (b / 2 - 0.17, 0.012, h - 0.42), m, bevel=0.01)
        ball((x + sx * 0.045, y - t / 2 - 0.03, 1.0), 0.013, mat((0.35, 0.24, 0.08), 0.3, 0.9))


def eimer(pos, r=0.135, h=0.26, farbe=(0.14, 0.24, 0.36)):
    """Putzeimer mit Henkel."""
    c = V(pos)
    m = mat(farbe, 0.35)
    n = 48
    prof = ((0.001, 0.006), (r * 0.74, 0.0), (r, h), (r + 0.010, h), (r + 0.010, h - 0.014), (r - 0.004, h - 0.006), (r * 0.74 - 0.005, 0.010), (0.001, 0.010))
    vs = [c + V((math.cos(2 * math.pi * k / n) * q, math.sin(2 * math.pi * k / n) * q, z)) for q, z in prof for k in range(n)]
    kit._obj("eimer", vs, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)], m)
    path([c + V((math.cos(w) * (r + 0.012), -math.sin(w) * (r + 0.012) * 0.86, h - 0.01 + math.sin(w) * 0.035)) for w in [math.pi * i / 16 for i in range(17)]], 0.0032, mat(STEEL, 0.3, 1))


def kissen(center, size=(0.62, 0.44, 0.17), rot=(0, 0, 0), farbe=(0.74, 0.72, 0.67), seed=1):
    """Weiches Kopfkissen. size: Breite (X), Höhe (Y), Dicke (Z) vor der Drehung."""
    from mathutils import noise
    M = Euler([math.radians(a) for a in rot]).to_matrix()
    n, vs, fs = 26, [], []
    for sg in (1, -1):
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1
                bauch = max(0.0, (1 - abs(u) ** 3.2) * (1 - abs(v) ** 3.2)) ** 0.55
                k = noise.noise(V((u * 2.1 + seed * 7, v * 2.1, sg * 1.7))) * 0.16 + noise.noise(V((u * 5 + seed, v * 5, sg))) * 0.05
                x = u * size[0] / 2 * (1 - 0.05 * (1 - abs(v)) * abs(u) ** 2)
                y = v * size[1] / 2 * (1 - 0.07 * (1 - abs(u)) * abs(v) ** 2)
                vs.append(V(center) + M @ V((x, y, sg * size[2] / 2 * bauch * (1 + k))))
    q = (n + 1) ** 2
    for s in (0, 1):
        for j in range(n):
            for i in range(n):
                a = s * q + j * (n + 1) + i
                f = (a, a + 1, a + n + 2, a + n + 1)
                fs.append(f if s == 0 else tuple(reversed(f)))
    o = kit._obj("kissen", vs, fs, mat(farbe, 0.95, bump=0.15, scale=60))
    sb = o.modifiers.new("u", "SUBSURF")
    sb.levels = sb.render_levels = 1
    return o


def bett(koerper=(), von=-0.30, farbe=(0.20, 0.25, 0.33), umschlag=True, ueberhang=0.30, seed=2):
    """Holzbett mit Matratze und Decke. koerper: Kapseln (a, b, Radius), über die sich die Decke legt.
    von: x, an dem die Decke anfängt; ueberhang: wie weit sie vorn herunterhängt."""
    from mathutils import noise
    B = BETT
    h, y0, y1 = B["z"], B["y0"], B["y1"]
    m = mat((0.17, 0.085, 0.04), 0.45, bump=0.08, var=0.3, scale=7)
    ym, yb = (y0 + y1) / 2, y1 - y0
    box((B["x0"] - 0.03, ym, 0.56), (0.05, yb + 0.10, 1.12), m, bevel=0.012)
    box((B["x0"] - 0.03, ym, 1.13), (0.075, yb + 0.16, 0.05), m, bevel=0.015)
    box((B["x1"] + 0.045, ym, 0.34), (0.05, yb + 0.10, 0.68), m, bevel=0.012)
    for y in (y0 + 0.0, y1 - 0.0):
        box(((B["x0"] + B["x1"]) / 2, y, 0.27), (B["x1"] - B["x0"], 0.035, 0.16), m, bevel=0.005)
    box(((B["x0"] + B["x1"]) / 2, ym, 0.42), (B["x1"] - B["x0"] - 0.02, yb, 0.18), mat((0.72, 0.70, 0.66), 0.95, bump=0.12, scale=25), bevel=0.045)

    def hoch(x, y):
        z = h
        for a, b, r in koerper:
            a, b = V(a), V(b)
            d = V((b.x - a.x, b.y - a.y))
            t = min(max(((x - a.x) * d.x + (y - a.y) * d.y) / max(d.length_squared, 1e-6), 0), 1)
            q = a.lerp(b, t)
            ab = math.hypot(x - q.x, y - q.y)
            z = max(z, h + (q.z + r - h) * math.exp(-(max(ab - 0.55 * r, 0) / (1.05 * r)) ** 2))
        return z

    def tuch(xa, xe, hub, dicke, material, drop, falte, nx, ny=88):
        W = yb + 2 * drop
        vs = []
        for j in range(ny + 1):
            s = -drop + W * j / ny
            for i in range(nx + 1):
                x = xa + (xe - xa) * i / nx
                k = noise.noise(V((x * 3.1 + seed, s * 3.1, 0.3))) * 0.022 + noise.noise(V((x * 8 + seed, s * 6, 1.3))) * 0.008
                if 0 <= s <= yb:
                    rand = min(s, yb - s)
                    z = hoch(x, y0 + s) + hub + k * min(rand / 0.08, 1) - 0.022 * math.exp(-(rand / 0.03))
                    vs.append(V((x + 0.01 * k, y0 + s, z)))
                else:
                    sg, tief = (-1, -s) if s < 0 else (1, s - yb)
                    kante = y0 if s < 0 else y1
                    t = tief / drop
                    aus = 0.022 + hub + 0.028 * t * (1 + math.sin(x * 15 + seed + 1.5 * math.sin(x * 4))) * falte
                    z = hoch(x, kante) + hub - 0.022 - tief * (1 - 0.06 * math.sin(x * 5 + seed))
                    vs.append(V((x + 0.012 * math.sin(tief * 9 + x * 7), kante + sg * min(aus, tief * 2 + 0.004), z)))
        o = kit._obj("decke", vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], material)
        so = o.modifiers.new("s", "SOLIDIFY")
        so.thickness, so.offset = dicke, 1
        sb = o.modifiers.new("u", "SUBSURF")
        sb.levels = sb.render_levels = 1
        return o

    tuch(von, B["x1"] + 0.01, 0.012, 0.022, mat(farbe, 0.95, bump=0.3, scale=90, var=0.08), ueberhang, 1.0, 90)
    if umschlag:
        tuch(von - 0.03, von + 0.17, 0.036, 0.012, mat((0.74, 0.72, 0.67), 0.95, bump=0.15, scale=60), ueberhang - 0.03, 1.0, 14)


def gedreht(center, achse, winkel, bauen):
    """Ruft bauen() auf und dreht alles, was dabei entsteht, um eine Achse durch center (Grad)."""
    vorher = set(bpy.data.objects)
    erg = bauen()
    bpy.context.view_layer.update()
    c = Matrix.Translation(V(center))
    M = c @ Matrix.Rotation(math.radians(winkel), 4, V(achse)) @ c.inverted()
    for o in bpy.data.objects:
        if o not in vorher and o.parent is None:
            o.matrix_world = M @ o.matrix_world
    return erg


# ---------------------------------------------------------------- Essen
def brotscheibe(center, normale=(0, 0, 1), oben=(0, 1, 0), s=1.0, biss=True, belag=True):
    """Halbe Scheibe Brot mit Rinde, auf Wunsch angebissen. normale: Schnittfläche, oben: Richtung der runden Seite."""
    n = V(normale).normalized()
    o_ = (V(oben) - n * V(oben).dot(n)).normalized()
    r = o_.cross(n)
    rand = []
    for i in range(40):
        w = 2 * math.pi * i / 40
        x, y = math.cos(w) * 0.062, math.sin(w) * 0.042
        x = math.copysign(abs(math.cos(w)) ** 0.7, math.cos(w)) * 0.062
        y = (math.sin(w) if math.sin(w) > 0 else -abs(math.sin(w)) ** 0.5 * 0.8) * 0.043
        p = V((x, y))
        if biss:
            for bx, by, br in ((0.052, 0.040, 0.024), (0.030, 0.052, 0.018)):
                q = p - V((bx, by))
                if q.length < br:
                    p = V((bx, by)) + q.normalized() * br if q.length > 1e-4 else p
        rand.append(p * s)
    def platte(f, z0, z1, mt):
        P = lambda p, z: V(center) + r * p.x * f + o_ * p.y * f + n * z * s
        k = len(rand)
        vs = [P(p, z0) for p in rand] + [P(p, z1) for p in rand] + [P(V((0, 0)), z0), P(V((0, 0)), z1)]
        fs = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(2 * k, (i + 1) % k, i) for i in range(k)] + [(2 * k + 1, k + i, k + (i + 1) % k) for i in range(k)]
        kit._obj("brot", vs, fs, mt, smooth=False)
    platte(1.0, -0.006, 0.006, mat((0.20, 0.085, 0.03), 0.9, bump=0.4, scale=80))
    platte(0.92, -0.0066, 0.0066, mat((0.62, 0.42, 0.22), 0.95, bump=0.7, scale=140, var=0.25))
    if belag:
        platte(0.86, 0.0066, 0.0095, mat((0.80, 0.58, 0.22), 0.5))


def broetchen(center, yaw=0, s=1.0, kipp=0):
    """Ein Brötchen mit Einschnitt."""
    M = Euler((math.radians(kipp), 0, math.radians(yaw))).to_matrix()
    c = V(center)
    m = mat((0.66, 0.36, 0.13), 0.65, bump=0.25, scale=55, var=0.3)
    blob([], m, voxel=0.004, smooth=3, ell=[(c, M @ Matrix.Diagonal((0.052 * s, 0.038 * s, 0.031 * s)))])
    blob([], mat((0.74, 0.52, 0.27), 0.8, bump=0.4, scale=90), voxel=0.003, smooth=3, ell=[(c + M @ V((0, 0, 0.0165 * s)), M @ Matrix.Diagonal((0.042 * s, 0.0105 * s, 0.0180 * s)))])


def papiertuete(boden, achse=(0, 0, 1), dreh=0, h=0.30, b=0.20, t=0.10, farbe=(0.50, 0.33, 0.17), seed=1):
    """Zerknitterte Bäckertüte. boden: Mitte des Bodens, achse: vom Boden zur Öffnung."""
    from mathutils import noise
    q = V(achse).normalized().to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(dreh), 3, "Z")
    seg, rows, vs = 64, 22, []
    for j in range(rows + 1):
        v = j / rows
        for i in range(seg):
            w = 2 * math.pi * i / seg
            cx, cy = math.cos(w), math.sin(w)
            x = math.copysign(abs(cx) ** 0.35, cx) * b / 2
            y = math.copysign(abs(cy) ** 0.35, cy) * t / 2
            eng = 1 - 0.10 * math.sin(v * math.pi) + 0.05 * v
            k = noise.noise(V((x * 24 + seed, y * 24, v * 7))) * 0.014 + noise.noise(V((x * 60, y * 60 + seed, v * 17))) * 0.006
            r = V((x, y, 0)).normalized()
            z = h * v + (0.012 * math.sin(w * 3 + seed) + 0.008 * math.sin(w * 7) if j == rows else 0)
            vs.append(V(boden) + q @ (V((x * eng, y * eng, z)) + r * k * min(v * 5, 1)))
    vs.append(V(boden))
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rows) for i in range(seg)]
    fs += [(len(vs) - 1, (i + 1) % seg, i) for i in range(seg)]
    o = kit._obj("tuete", vs, fs, mat(farbe, 0.9, bump=0.5, scale=45, var=0.12))
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.0015
    return o


# ---------------------------------------------------------------- Perlenkette
PERLE = (0.88, 0.83, 0.74)


def perlenkette(punkte, r=0.0052):
    """Perlen dicht an dicht entlang einer Linie."""
    pts = [V(p) for p in punkte]
    m = bpy.data.materials.new("perle")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*PERLE, 1)
    b.inputs["Roughness"].default_value = 0.16
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Subsurface Weight"].default_value = 0.2
    b.inputs["Subsurface Scale"].default_value = 0.003
    rest, n = 0.0, 0
    for a, c in zip(pts, pts[1:]):
        L = (c - a).length
        while rest <= L:
            ball(a.lerp(c, rest / max(L, 1e-9)), r, m)
            rest += r * 2.02
            n += 1
        rest -= L
    path(pts, r * 0.16, mat((0.7, 0.66, 0.58), 0.8))
    return n


def etikett(center, body, normale=(0, -0.75, 0.66), rechts=(1, 0, 0), b=0.070, h=0.038, groesse=0.036):
    """Papieretikett mit Handschrift, liegt flach an center. rechts: Leserichtung, normale: wohin die Schrift schaut."""
    n, r = V(normale).normalized(), V(rechts).normalized()
    u = n.cross(r).normalized()
    M = Matrix.Translation(V(center)) @ Matrix((r, u, n)).transposed().to_4x4()
    p = box((0, 0, 0), (b, h, 0.0008), mat((0.86, 0.84, 0.77), 0.85))
    p.matrix_world = M
    t = text(body, (0, 0, 0), groesse, mat((0.012, 0.014, 0.03), 0.6), (0, 0, 0))
    t.data.offset = groesse * 0.012  # etwas kräftiger, wie mit Filzstift
    t.matrix_world = M @ Matrix.Translation((0, -groesse * 0.33, 0.0012))
