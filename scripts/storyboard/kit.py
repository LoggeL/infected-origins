"""Baukasten für die Storyboard-Bilder von INFECTED ORIGINS v5 (Blender + Cycles).

Aufruf einer Szene:
    Blender -b --factory-startup -P scripts/storyboard/szene_07a.py -- [--preview]

Koordinaten in Metern, Z ist oben, Boden bei z=0. Winkel in Grad.
yaw=0 heißt: Figur blickt nach +Y, yaw=90 nach -X, yaw=-90 nach +X, yaw=180 nach -Y.
Alle Figuren sind absichtlich gesichtslose Modellpuppen.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

W, H = 1912, 800
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "v5", "render")
PREVIEW = "--preview" in sys.argv
V = Vector


# ---------------------------------------------------------------- Grundlagen
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    world((0.02, 0.025, 0.035), 0.3)


def world(color, strength):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength


_mats = {}


def mat(color, rough=0.7, metal=0.0, emit=0.0, alpha=1.0, trans=0.0, bump=0.0, scale=40.0, var=0.0):
    """Material. emit>0 leuchtet, trans>0 ist Glas, bump/var geben Struktur und Farbflecken."""
    key = (tuple(color), rough, metal, emit, alpha, trans, bump, scale, var)
    if key in _mats:
        try:
            _mats[key].name
            return _mats[key]
        except ReferenceError:
            pass
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if bump or var:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 6
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.02
            nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        if var:
            r = nt.nodes.new("ShaderNodeMapRange")
            r.inputs["To Min"].default_value = 1 - var
            r.inputs["To Max"].default_value = 1 + var
            mx = nt.nodes.new("ShaderNodeVectorMath")
            mx.operation = "SCALE"
            mx.inputs[0].default_value = color
            nt.links.new(n.outputs["Fac"], r.inputs["Value"])
            nt.links.new(r.outputs["Result"], mx.inputs["Scale"])
            nt.links.new(mx.outputs["Vector"], b.inputs["Base Color"])
    _mats[key] = m
    return m


def tiles(color=(0.55, 0.6, 0.6), grout=(0.12, 0.13, 0.13), size=0.15, rough=0.25, offset=0.0, plane="xz"):
    """Fliesenmaterial. plane='xz' für Wände quer zu Y, 'yz' für Wände quer zu X, 'xy' für Böden."""
    m = bpy.data.materials.new("tiles")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Color1"].default_value = (*color, 1)
    br.inputs["Color2"].default_value = (*[c * 0.86 for c in color], 1)
    br.inputs["Mortar"].default_value = (*grout, 1)
    br.inputs["Scale"].default_value = 1
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size
    g = nt.nodes.new("ShaderNodeNewGeometry")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(g.outputs["Position"], s.inputs[0])
    a, d = {"xz": ("X", "Z"), "yz": ("Y", "Z"), "xy": ("X", "Y")}[plane]
    nt.links.new(s.outputs[a], c.inputs["X"])
    nt.links.new(s.outputs[d], c.inputs["Y"])
    nt.links.new(c.outputs[0], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def _obj(name, verts, faces, material, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if material:
        me.materials.append(material)
    if smooth:
        me.shade_smooth()
    return o


def box(center, size, material, rot=(0, 0, 0), bevel=0.0):
    x, y, z = [s / 2 for s in size]
    vs = [V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = _obj("box", vs, fs, material, smooth=False)
    o.location = center
    o.rotation_euler = [math.radians(a) for a in rot]
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 3
        o.data.shade_smooth()
        o.modifiers.new("w", "WEIGHTED_NORMAL")
    return o


def _capsule(a, b, r1, r2, seg=20, cap=6):
    a, b = V(a), V(b)
    d = b - a
    if d.length < 1e-6:
        d = V((0, 0, 1e-4))
    q = d.to_track_quat("Z", "Y")
    rings = []
    for i in range(cap + 1):
        t = math.pi / 2 * i / cap
        rings.append((-math.cos(t) * r1, math.sin(t) * r1))
    for i in range(cap + 1):
        t = math.pi / 2 * i / cap
        rings.append((d.length + math.sin(t) * r2, math.cos(t) * r2))
    vs, fs = [], []
    for z, r in rings:
        for k in range(seg):
            w = 2 * math.pi * k / seg
            vs.append(a + q @ V((math.cos(w) * max(r, 1e-4), math.sin(w) * max(r, 1e-4), z)))
    for i in range(len(rings) - 1):
        for k in range(seg):
            n = (k + 1) % seg
            fs.append((i * seg + k, i * seg + n, (i + 1) * seg + n, (i + 1) * seg + k))
    fs.append(tuple(reversed(range(seg))))
    fs.append(tuple((len(rings) - 1) * seg + k for k in range(seg)))
    return vs, fs


def tube(a, b, r, material, r2=None):
    vs, fs = _capsule(a, b, r, r if r2 is None else r2)
    return _obj("tube", vs, fs, material)


def path(points, r, material):
    """Schlauch entlang mehrerer Punkte (Kabel, Stängel, Adern, Kette)."""
    return blob([(points[i], points[i + 1], r, r) for i in range(len(points) - 1)], material, voxel=0)


def cyl(center, r, h, material, r2=None, seg=40, rot=(0, 0, 0)):
    """Zylinder oder Kegelstumpf, center ist die Mitte."""
    r2 = r if r2 is None else r2
    vs = [V((math.cos(2 * math.pi * k / seg) * q, math.sin(2 * math.pi * k / seg) * q, z)) for q, z in ((r, -h / 2), (r2, h / 2)) for k in range(seg)]
    fs = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
    fs += [tuple(reversed(range(seg))), tuple(seg + k for k in range(seg))]
    o = _obj("cyl", vs, fs, material, smooth=False)
    o.location = center
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def ball(center, r, material, scale=(1, 1, 1), rot=(0, 0, 0)):
    vs, fs = _capsule((0, 0, 0), (0, 0, 1e-4), 1, 1, seg=32, cap=12)
    o = _obj("ball", vs, fs, material)
    o.scale = [r * s for s in scale]
    o.location = center
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def _loft(rings, seg=36):
    """Geschlossene Hülle aus Querschnitten (Mitte, Halbachse a, Halbachse b)."""
    vs, fs = [], []
    for c, a, b in rings:
        for k in range(seg):
            w = 2 * math.pi * k / seg
            vs.append(c + a * math.cos(w) + b * math.sin(w))
    for i in range(len(rings) - 1):
        for k in range(seg):
            n = (k + 1) % seg
            fs.append((i * seg + k, i * seg + n, (i + 1) * seg + n, (i + 1) * seg + k))
    fs.append(tuple(reversed(range(seg))))
    fs.append(tuple((len(rings) - 1) * seg + k for k in range(seg)))
    return vs, fs


def blob(caps, material, voxel=0.012, smooth=6, ell=(), loft=()):
    """Verschmilzt Kapseln (a, b, r1, r2), Ellipsoide (Mitte, Matrix3x3) und Lofts zu einer weichen Form."""
    vs, fs = [], []
    for rings in loft:
        v, f = _loft(rings)
        n = len(vs)
        vs += v
        fs += [tuple(i + n for i in q) for q in f]
    for a, b, r1, r2 in caps:
        v, f = _capsule(a, b, r1, r2)
        n = len(vs)
        vs += v
        fs += [tuple(i + n for i in q) for q in f]
    for c, m in ell:
        v, f = _capsule((0, 0, 0), (0, 0, 1e-4), 1, 1, seg=28, cap=10)
        n = len(vs)
        vs += [V(c) + m @ p for p in v]
        fs += [tuple(i + n for i in q) for q in f]
    o = _obj("blob", vs, fs, material)
    if voxel:
        r = o.modifiers.new("r", "REMESH")
        r.mode = "VOXEL"
        r.voxel_size = voxel
        r.use_smooth_shade = True
        s = o.modifiers.new("s", "SMOOTH")
        s.factor = 0.6
        s.iterations = smooth
    return o


def text(body, loc, size, material, rot=(90, 0, 0), align="CENTER"):
    c = bpy.data.curves.new("t", "FONT")
    c.body = body
    c.size = size
    c.align_x = align
    for f in ("/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf", "/System/Library/Fonts/Noteworthy.ttc"):
        if os.path.exists(f):
            try:
                c.font = bpy.data.fonts.load(f)
                break
            except RuntimeError:
                pass
    c.materials.append(material)
    o = bpy.data.objects.new("t", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


# ---------------------------------------------------------------- Farben
SKIN = (0.55, 0.36, 0.27)
SKIN_PALE = (0.62, 0.45, 0.37)
WHITE = (0.75, 0.76, 0.76)
JEANS = (0.05, 0.09, 0.19)
BLACK = (0.012, 0.012, 0.014)
WOOD = (0.22, 0.11, 0.05)
STEEL = (0.45, 0.48, 0.5)
GREEN = (0.05, 0.75, 0.22)
ROSE = (0.55, 0.012, 0.03)
GOWN = (0.45, 0.62, 0.68)

HAIR = {"lilith": (0.035, 0.018, 0.012), "frank": (0.012, 0.01, 0.01), "klara": (0.11, 0.05, 0.022),
        "susan": (0.06, 0.04, 0.03), "lia": (0.03, 0.016, 0.012), "daniel": (0.03, 0.02, 0.015),
        "monica": (0.16, 0.09, 0.05), "mutter": (0.42, 0.41, 0.4),
        "richard": (0.13, 0.12, 0.115), "kessler": (0.55, 0.55, 0.54), "vorstand": (0.30, 0.29, 0.28)}


# ---------------------------------------------------------------- Figuren
def _ik(a, t, l1, l2, pole):
    a, t = V(a), V(t)
    d = t - a
    L = min(max(d.length, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    n = d.normalized()
    t = a + n * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(l1 * l1 - x * x, 0))
    p = V(pole) - n * V(pole).dot(n)
    if p.length < 1e-4:
        p = n.orthogonal()
    return a + n * x + p.normalized() * h, t


def figure(pelvis=(0, 0, 0.95), yaw=0, lean=0, side=0, twist=0, look=None, tilt=0,
           hand_l=None, hand_r=None, foot_l=None, foot_r=None, elbow_l=None, elbow_r=None,
           knee_l=None, knee_r=None, up=None, hair="kurz", hair_color=(0.03, 0.02, 0.015), skin=SKIN,
           top=(0.5, 0.5, 0.48), legs=JEANS, shoes=WHITE, coat=None, coat_len=0.52, gown=None,
           vest=False, apron_trim=None, mask=False, barefoot=False, curl=0.35, scale=1.0,
           necklace=False, wristband_l=False, wristband_r=False, sleeves=True):
    """Baut eine Modellpuppe.

    pelvis  Beckenmitte (stehend z=0.95, auf Stuhl 0.52, auf dem Boden sitzend 0.12)
    lean    Oberkörper nach vorn (+) oder hinten (-), side seitlich nach rechts (+)
    look    Weltpunkt, zu dem der Kopf schaut; tilt neigt den Kopf seitlich
    hand_*, foot_*  Zielpunkte in der Welt; elbow_*/knee_* Richtung, in die das Gelenk zeigt
    up      Alternative Körperachse (Vector), z.B. zum Liegen
    Gibt ein dict mit Gelenkpunkten zurück.
    """
    k = scale
    P = V(pelvis)
    ry = Matrix.Rotation(math.radians(yaw), 3, "Z")
    f0, r0 = ry @ V((0, 1, 0)), ry @ V((1, 0, 0))
    if up is not None:
        u = V(up).normalized()
        f = (f0 - u * f0.dot(u))
        f = f.normalized() if f.length > 1e-3 else V((0, 0, 1))
        r = f.cross(u).normalized()
    else:
        u = (V((0, 0, 1)) * math.cos(math.radians(lean)) + f0 * math.sin(math.radians(lean)))
        u = (u * math.cos(math.radians(side)) + r0 * math.sin(math.radians(side))).normalized()
        r = f0.cross(u).normalized()
        f = u.cross(r).normalized()
    tw = Matrix.Rotation(math.radians(twist), 3, u)
    rs, fs = tw @ r, tw @ f
    belly, chest, neck = P + u * 0.17 * k, P + u * 0.36 * k + fs * 0.01, P + u * 0.51 * k
    sh = {"l": P + u * 0.455 * k - rs * 0.175 * k, "r": P + u * 0.455 * k + rs * 0.175 * k}
    hip = {"l": P - r * 0.095 * k - u * 0.02, "r": P + r * 0.095 * k - u * 0.02}
    down = V((0, 0, -1)) if up is None else -u
    hands = {"l": hand_l, "r": hand_r}
    feet = {"l": foot_l, "r": foot_r}
    ep, kp = {"l": elbow_l, "r": elbow_r}, {"l": knee_l, "r": knee_r}
    J = {"pelvis": P, "chest": chest, "neck": neck, "u": u, "f": fs, "r": rs, "haut": []}
    m_skin = mat(skin, 0.55, bump=0.05, scale=90)
    m_top = mat(top, 0.92, bump=0.35, scale=220, var=0.05)
    m_leg = mat(legs, 0.9, bump=0.3, scale=80, var=0.2)
    arm_caps, leg_caps, skin_caps, shoe_caps, hand_ells = [], [], [], [], []
    for s, sg in (("l", -1), ("r", 1)):
        t = V(hands[s]) if hands[s] is not None else sh[s] + down * 0.53 * k + rs * sg * 0.07 + fs * 0.06
        e, w = _ik(sh[s], t, 0.285 * k, 0.255 * k, ep[s] if ep[s] is not None else (rs * sg * 0.6 - fs * 0.7 + down * 0.4))
        J["elbow_" + s], J["hand_" + s] = e, w
        arm_caps += [(sh[s], e, 0.058 * k, 0.045 * k)]
        (arm_caps if sleeves else skin_caps).append((e, w - (w - e) * 0.08, 0.044 * k, 0.031 * k))
        # Hand mit Fingern
        d = (w - e).normalized()
        pn = d.cross(rs * sg)
        pn = pn.normalized() if pn.length > 1e-3 else fs
        sd = d.cross(pn).normalized()
        c1 = curl
        d1 = d * math.cos(c1 * 0.6) + pn * math.sin(c1 * 0.6)
        d2 = d * math.cos(c1 * 1.8) + pn * math.sin(c1 * 1.8)
        p0 = w + d * 0.045 * k
        p1 = p0 + d1 * 0.04 * k
        p2 = p1 + d2 * 0.045 * k
        hand_ell = lambda c, ax, a_, b_, c_: (c, Matrix((sd, ax.cross(sd).normalized(), ax)).transposed() @ Matrix.Diagonal((a_ * k, b_ * k, c_ * k)))
        hand_ells += [hand_ell(p0, d, 0.038, 0.017, 0.046), hand_ell(p1, d1, 0.036, 0.0145, 0.036), hand_ell((p1 + p2) / 2 + d2 * 0.012 * k, d2, 0.030, 0.012, 0.036)]
        skin_caps += [(w - d * 0.02, w + d * 0.02, 0.025 * k, 0.026 * k)]
        th = w + d * 0.025 * k - sd * sg * 0.026 * k
        skin_caps += [(th, th + (d * 0.8 + pn * 0.35 - sd * sg * 0.45).normalized() * 0.05 * k, 0.0125 * k, 0.009 * k)]
        J["griff_" + s] = p1 + pn * 0.02 * k
        if (wristband_l and s == "l") or (wristband_r and s == "r"):
            q = d.to_track_quat("Z", "Y")
            n = 24
            path([w - d * 0.012 + q @ V((math.cos(i * 2 * math.pi / n) * 0.036 * k, math.sin(i * 2 * math.pi / n) * 0.036 * k, 0)) for i in range(n + 1)], 0.005, mat((0.004, 0.004, 0.004), 0.9))
        # Bein
        ft = V(feet[s]) if feet[s] is not None else V((hip[s].x, hip[s].y, 0.0)) + r * sg * 0.03 if up is None else (V(feet[s]) if feet[s] is not None else hip[s] - u * 0.86 * k)
        ank = ft + (V((0, 0, 0.075)) if up is None else V((0, 0, 0.0)))
        kn, ank = _ik(hip[s], ank, 0.43 * k, 0.43 * k, kp[s] if kp[s] is not None else f0 + V((0, 0, 0.3)))
        J["knee_" + s], J["foot_" + s] = kn, ank
        leg_caps += [(hip[s], kn, 0.085 * k, 0.058 * k), (kn, ank, 0.056 * k, 0.04 * k)]
        sd2 = (ank - kn).normalized()
        fd = f0 if up is None else f
        fd = (fd - sd2 * fd.dot(sd2) * 0.85)
        fd = fd.normalized() if fd.length > 1e-3 else f0
        heel, toe = ank - fd * 0.03 - V((0, 0, 0.035 if up is None else 0)), ank + fd * 0.15 * k - V((0, 0, 0.045 if up is None else 0))
        (skin_caps if barefoot else shoe_caps).append((heel, toe, 0.042 * k, 0.034 * k))
        (skin_caps if barefoot else shoe_caps).append((ank, heel, 0.036 * k, 0.04 * k))
    bas = Matrix((rs, fs, u)).transposed()
    def torso(sw=1.0, sd_=1.0, lo=-0.1, hi=0.54, add=0.0):
        prof = ((-0.10, 0.150, 0.104), (-0.05, 0.160, 0.110), (0.02, 0.158, 0.108), (0.12, 0.146, 0.098), (0.24, 0.152, 0.100), (0.35, 0.166, 0.106), (0.43, 0.160, 0.092), (0.475, 0.115, 0.072), (0.505, 0.066, 0.058), (0.54, 0.052, 0.050))
        out = []
        for h_, w_, d_ in prof:
            if lo - 1e-6 <= h_ <= hi + 1e-6:
                m_ = min(max(h_ / 0.36, 0), 1)
                a_ = (r * (1 - m_) + rs * m_).normalized()
                b_ = (f * (1 - m_) + fs * m_).normalized()
                out.append((P + u * h_ * k, a_ * (w_ * sw + add) * k, b_ * (d_ * sd_ + add) * k))
        return out

    shoulder = [(sh["l"], sh["r"], 0.055 * k, 0.055 * k)]
    outer = mat(coat, 0.8, bump=0.2, scale=50, var=0.08) if coat else (mat(gown, 0.85, bump=0.25, scale=120, var=0.12) if gown else m_top)
    if coat:  # offener Kittel: Schulterpartie in Kittelfarbe, darunter das Oberteil
        blob(shoulder + arm_caps, outer, smooth=10, loft=[torso(add=0.013, lo=0.24, hi=0.505)])
        blob([], m_top, smooth=6, loft=[torso(add=0.003)])
    else:
        blob(shoulder + arm_caps, outer if gown else m_top, smooth=10, loft=[torso(add=0.004)])
    blob(leg_caps, m_skin if gown else m_leg, ell=[(P - u * 0.02, Matrix((r, f, u)).transposed() @ Matrix.Diagonal((0.15 * k, 0.112 * k, 0.11 * k)))])
    if not coat and not gown and not vest:  # Pullover: Bund, Kragen und Bündchen
        cu = mat(tuple(c * 0.72 for c in top), 0.92, bump=0.4, scale=260)
        n = 36
        for zz, rx, ry_, th in ((-0.098, 0.157, 0.111, 0.010), (-0.082, 0.160, 0.113, 0.010), (-0.066, 0.162, 0.114, 0.010)):
            path([P + u * zz * k + r * math.cos(2 * math.pi * i / n) * rx * k + f * math.sin(2 * math.pi * i / n) * ry_ * k for i in range(n + 1)], th * k, cu)
        path([neck - u * 0.028 * k + rs * math.cos(2 * math.pi * i / n) * 0.060 * k + fs * (math.sin(2 * math.pi * i / n) * 0.057 + 0.004) * k - u * 0.012 * k * math.sin(2 * math.pi * i / n) for i in range(n + 1)], 0.011 * k, cu)
        for s in ('l', 'r'):
            if sleeves:
                e_, w_ = J['elbow_' + s], J['hand_' + s]
                d_ = (w_ - e_).normalized()
                tube(w_ - d_ * 0.06 * k, w_ - d_ * 0.015 * k, 0.041 * k, cu, 0.038 * k)
    if coat or gown:
        ln = coat_len if coat else 0.62
        kmid = (J["knee_l"] + J["knee_r"]) / 2
        hipm = (hip["l"] + hip["r"]) / 2
        hang = (kmid - hipm)
        hang = hang.normalized() if hang.length > 1e-3 else -u
        spread = max((J["knee_l"] - J["knee_r"]).length / 2, 0.1)
        rows, seg = 16, 44
        vs, fsx = [], []
        ob = 0.33 if coat else 0.12  # Ansatzhöhe über dem Becken
        for i in range(rows + 1):
            weg = (ob + ln - 0.12) * k * i / rows
            if weg <= ob * k:  # am Rumpf entlang
                c, t, uv = P + u * (ob * k - weg), 0.0, -u
                hh = ob - weg / k
                wx = (0.150 + 0.020 * (1 - hh / 0.33)) * k + 0.016 * k
                wy = 0.106 * k + 0.018 * k
                if gown:  # Kleid oder Hemd liegt an der Taille an
                    wx, wy = (0.186 - 0.036 * hh / ob) * k, (0.124 - 0.022 * hh / ob) * k
            else:  # ab Hüfte mit den Beinen
                t = (weg - ob * k) / max((ln - 0.12) * k, 1e-6)
                c, uv = P + hang * (weg - ob * k), hang
                wx = (0.186 + (max(spread + 0.075, 0.20) - 0.186) * t) * k
                wy = (0.124 + 0.052 * t) * k
            gap = (0.055 + 0.075 * i / rows) if coat else 0.0
            ax_f = (f - uv * f.dot(uv))
            ax_f = ax_f.normalized() if ax_f.length > 1e-3 else f
            for q in range(seg + 1):
                w = (math.pi / 2 if coat else -math.pi / 2) + (gap + (1 - 2 * gap) * q / seg) * 2 * math.pi
                rip = 1 + 0.045 * t * math.sin(w * 9 + i * 0.25)
                vs.append(c + r * math.cos(w) * wx * rip + ax_f * math.sin(w) * wy * rip)
        for i in range(rows):
            for q in range(seg):
                a = i * (seg + 1) + q
                fsx.append((a, a + 1, a + seg + 2, a + seg + 1))
        o = _obj("skirt", vs, fsx, outer)
        so = o.modifiers.new("s", "SOLIDIFY")
        so.thickness = 0.008
        if coat:  # helles Oberteil im Ausschnitt
            blob([], m_top, voxel=0.01, ell=[(chest + fs * 0.030 * k - u * 0.01, bas @ Matrix.Diagonal((0.055 * k, 0.092 * k, 0.17 * k)))])
            lap = [(neck + rs * sg * 0.052 * k + fs * 0.035 * k - u * 0.02, chest + rs * sg * 0.035 * k + fs * 0.116 * k - u * 0.09 * k, 0.018 * k, 0.012 * k) for sg in (-1, 1)]
            blob(lap, outer, voxel=0.008)
    if vest:
        blob([], mat((0.008, 0.008, 0.009), 0.6, bump=0.4, scale=70), loft=[torso(1.0, 1.12, 0.02, 0.475, 0.016)])
        for sx in (-0.09, 0.0, 0.09):
            c = belly + fs * 0.132 * k + rs * sx * k
            b = box((0, 0, 0), (0.07 * k, 0.04 * k, 0.1 * k), mat((0.014, 0.014, 0.015), 0.7), bevel=0.008)
            b.matrix_world = Matrix.Translation(c) @ bas.to_4x4()
        b = box((0, 0, 0), (0.05 * k, 0.03 * k, 0.11 * k), mat((0.02, 0.02, 0.02), 0.4), bevel=0.006)
        b.matrix_world = Matrix.Translation(chest + fs * 0.13 * k - rs * 0.1 * k + u * 0.05 * k) @ bas.to_4x4()
        tube(chest + fs * 0.13 * k - rs * 0.115 * k + u * 0.1 * k, chest + fs * 0.13 * k - rs * 0.115 * k + u * 0.2 * k, 0.005, mat((0.02, 0.02, 0.02)))
    if apron_trim:
        for s in ("l", "r"):
            a = J["elbow_" + s] + (sh[s] - J["elbow_" + s]) * 0.18
            tube(a, a + (sh[s] - a).normalized() * 0.018, 0.056 * k, mat(apron_trim, 0.8))
    if necklace:
        n = 34
        for i in range(n):
            w = 2 * math.pi * i / n
            fr = 0.5 + 0.5 * math.sin(w)
            c = neck - u * (0.0 + 0.055 * fr) * k + rs * math.cos(w) * 0.075 * k + fs * (math.sin(w) * 0.075 + 0.03 * fr) * k
            ball(c, 0.0075 * k, mat((0.9, 0.86, 0.78), 0.2))
    if skin_caps:
        J["haut"].append(blob(skin_caps, m_skin, voxel=0.0055, smooth=5, ell=hand_ells))
    if shoe_caps:
        blob(shoe_caps, mat(shoes, 0.6), voxel=0.01)
    # Kopf
    hc = neck + u * 0.155 * k + fs * 0.025 * k
    hf = (V(look) - hc).normalized() if look is not None else fs
    hu = (u - hf * u.dot(hf))
    hu = hu.normalized() if hu.length > 1e-3 else V((0, 0, 1))
    hr = hf.cross(hu).normalized()
    tl = Matrix.Rotation(math.radians(tilt), 3, hf)
    hu, hr = tl @ hu, tl @ hr
    B = Matrix((hr, hf, hu)).transposed()
    J["head"], J["hf"], J["hu"], J["hr"] = hc, hf, hu, hr

    def L(x, y, z):
        return hc + (hr * x + hf * y + hu * z) * k

    kopf = blob([(neck - u * 0.03, hc - hu * 0.03 * k - hf * 0.01 * k, 0.047 * k, 0.045 * k), (L(0, 0.082, 0.016), L(0, 0.094, -0.012), 0.007 * k, 0.010 * k),
          (L(-0.072, -0.004, 0.012), L(-0.074, -0.008, -0.014), 0.010 * k, 0.008 * k), (L(0.072, -0.004, 0.012), L(0.074, -0.008, -0.014), 0.010 * k, 0.008 * k)],
         m_skin, voxel=0.005, smooth=9,
         ell=[(L(0, -0.006, 0.034), B @ Matrix.Diagonal((0.073 * k, 0.090 * k, 0.088 * k))), (L(0, 0.022, -0.022), B @ Matrix.Diagonal((0.058 * k, 0.066 * k, 0.078 * k))), (L(0, 0.046, -0.066), B @ Matrix.Diagonal((0.030 * k, 0.032 * k, 0.030 * k)))])
    J["haut"].append(kopf)
    vorn = (L(0, 0.008, 0.078), B @ Matrix.Diagonal((0.071 * k, 0.080 * k, 0.050 * k)))  # Haaransatz
    mh = mat(hair_color, 0.62, bump=0.12, scale=140, var=0.12)
    cap = [(L(0, -0.024, 0.045), B @ Matrix.Diagonal((0.084 * k, 0.092 * k, 0.09 * k)))]
    if hair == "kurz":
        blob([], mh, voxel=0.007, ell=cap + [(L(0, 0.02, 0.085), B @ Matrix.Diagonal((0.066 * k, 0.07 * k, 0.045 * k)))])
    elif hair == "dutt_tief":
        blob([], mh, voxel=0.006, ell=[(L(0, -0.022, 0.042), B @ Matrix.Diagonal((0.081 * k, 0.09 * k, 0.086 * k))), vorn, (L(0, -0.122, 0.0), B @ Matrix.Diagonal((0.04 * k, 0.034 * k, 0.04 * k)))])
    elif hair == "dutt_hoch":
        blob([], mh, voxel=0.006, ell=cap + [vorn, (L(0, -0.09, 0.115), B @ Matrix.Diagonal((0.044 * k, 0.044 * k, 0.04 * k)))])
    elif hair in ("lang", "bob"):
        ln = 0.27 if hair == "lang" else 0.10
        dn = (V((0, 0, -1)) * 0.8 - hu * 0.2).normalized() if up is None else -hu
        st = []
        for i in range(11):
            w = math.radians(-118 + 236 * i / 10)
            x, y = math.sin(w) * 0.070, -math.cos(w) * 0.078 - 0.012
            a = L(x, y, 0.03)
            m_ = L(x * 1.10, y * 1.06, -0.05)
            st += [(a, m_, 0.026 * k, 0.025 * k), (m_, m_ + dn * ln * k * (1 - 0.18 * abs(math.sin(w))) - hf * 0.012 * k, 0.025 * k, 0.017 * k)]
        blob(st, mh, voxel=0.007, smooth=10, ell=cap + [(L(0, 0.006, 0.086), B @ Matrix.Diagonal((0.068 * k, 0.074 * k, 0.044 * k)))])
    elif hair == "zopf":
        dn = (down * 0.85 - hf * 0.15).normalized()
        a = L(0, -0.115, 0.0)
        blob([(a + dn * 0.05 * i, a + dn * 0.05 * (i + 1), 0.026 * k, 0.017 * k) for i in range(7)], mh, voxel=0.006, ell=cap + [vorn])
    if mask:
        blob([], mat((0.2, 0.55, 0.62), 0.8), voxel=0.005, ell=[(L(0, 0.042, -0.042), B @ Matrix.Diagonal((0.06 * k, 0.064 * k, 0.046 * k)))])
    return J


def lilith(kittel=False, **kw):
    d = dict(hair="dutt_tief" if kittel else "lang", hair_color=HAIR["lilith"], top=(0.36, 0.47, 0.56), legs=JEANS, shoes=WHITE, coat=WHITE if kittel else None, scale=0.98)
    return figure(**{**d, **kw})


def frank(gown=False, **kw):
    d = dict(hair="kurz", hair_color=HAIR["frank"], top=(0.10, 0.13, 0.10), legs=(0.05, 0.05, 0.055), shoes=(0.1, 0.08, 0.06), scale=1.03)
    if gown:
        d.update(gown=GOWN, barefoot=True)
    return figure(**{**d, **kw})


def klara(**kw):
    return figure(**{**dict(hair="lang", hair_color=HAIR["klara"], top=(0.42, 0.13, 0.08), legs=(0.09, 0.11, 0.16), necklace=True, scale=0.96, skin=SKIN_PALE), **kw})


def susan(**kw):
    return figure(**{**dict(hair="dutt_hoch", hair_color=HAIR["susan"], top=(0.42, 0.4, 0.34), legs=(0.55, 0.55, 0.53), coat=WHITE, mask=True, scale=1.0), **kw})


def lia(**kw):
    return figure(**{**dict(hair="dutt_hoch", hair_color=HAIR["lia"], top=(0.75, 0.75, 0.78), legs=(0.7, 0.7, 0.7), apron_trim=(0.16, 0.05, 0.42), sleeves=False, scale=0.96), **kw})


def wache(wer="daniel", **kw):
    return figure(**{**dict(hair="kurz" if wer == "daniel" else "zopf", hair_color=HAIR[wer], top=BLACK, legs=(0.015, 0.016, 0.02), shoes=(0.01, 0.01, 0.01), vest=True, scale=1.05 if wer == "daniel" else 0.98), **kw})


def mutter(**kw):
    return figure(**{**dict(hair="bob", hair_color=HAIR["mutter"], top=(0.30, 0.17, 0.20), legs=(0.12, 0.10, 0.10), shoes=(0.2, 0.12, 0.1), scale=0.94, skin=SKIN_PALE), **kw})


def nora(trauer=False, **kw):
    """Nora zu Hause: offene Haare, graublauer Pullover. trauer=True: schwarzes Kleid (Szenen 8 bis 10)."""
    if trauer:
        return lilith(**{**dict(top=(0.013, 0.013, 0.016), gown=(0.013, 0.013, 0.016), shoes=BLACK, sleeves=False), **kw})
    return lilith(**kw)


def eva(**kw):
    """Eva: graues, kinnlanges Haar, weinrote Strickjacke. necklace=True nur in Szene 1, bevor Klara die Kette bekommt."""
    return mutter(**kw)


def richard(**kw):
    """Richard: graumeliertes kurzes Haar, braune Strickjacke. Im guten Hemd: top=(0.62, 0.66, 0.70)."""
    return figure(**{**dict(hair="kurz", hair_color=HAIR["richard"], top=(0.17, 0.105, 0.06), legs=(0.06, 0.06, 0.065), shoes=(0.05, 0.03, 0.02), scale=1.02), **kw})


def kessler(mantel=True, **kw):
    """Kessler: silbernes Haar, langer schwarzer Mantel, helles Hemd. mantel=False: dunkler Anzug ohne Mantel."""
    d = dict(hair="kurz", hair_color=HAIR["kessler"], top=(0.60, 0.62, 0.64) if mantel else (0.03, 0.035, 0.05), legs=(0.02, 0.022, 0.03), shoes=(0.01, 0.01, 0.01), scale=1.03)
    if mantel:
        d.update(coat=(0.022, 0.024, 0.032), coat_len=0.62)
    return figure(**{**d, **kw})


def vorstaendin(**kw):
    """Vorständin: krank und dünn, Kopftuch, heller Kamelhaarmantel."""
    return figure(**{**dict(hair="kurz", hair_color=(0.30, 0.07, 0.10), top=(0.05, 0.05, 0.06), legs=(0.03, 0.03, 0.035), shoes=(0.02, 0.01, 0.01), coat=(0.42, 0.29, 0.17), scale=0.94, skin=SKIN_PALE), **kw})


def vorstand(**kw):
    """Vorstand: grauer Mantel, graues Haar."""
    return figure(**{**dict(hair="kurz", hair_color=HAIR["vorstand"], top=(0.62, 0.64, 0.66), legs=(0.03, 0.032, 0.04), shoes=(0.02, 0.01, 0.01), coat=(0.11, 0.12, 0.14), scale=1.04), **kw})


# ---------------------------------------------------------------- Ansteckung, Blut, Waffen
def adern(J, a, b, radius=0.06, bis=1.0, n=9, seed=1, dick=0.0022, von=0, um=360, color=(0.004, 0.003, 0.006)):
    """Schwarze, verästelte Adern, die auf der Haut einer Figur von a nach b wachsen.

    J       Rückgabe der Figur (oder eine Liste von Haut-Objekten); die Adern legen sich genau auf deren Haut.
    a, b    Anfang und Ende auf der Achse des Körperteils: J["hand_l"] → J["elbow_l"], J["neck"] → J["head"] …
    radius  großzügig größer als das Körperteil (Arm 0.06, Kopf und Hals 0.13); bis 0..1: wie weit sie gewachsen sind
    von, um Startwinkel und Breite in Grad, um nur eine Seite zu bewachsen. Für den Unterarm sleeves=False an der Figur setzen.
    """
    rng = random.Random(seed)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    haut = [BVHTree.FromObject(o, dg) for o in (J["haut"] if isinstance(J, dict) else J) if o is not None]
    a, b = V(a), V(b)
    d = (b - a).normalized()
    L = (b - a).length
    x = d.orthogonal().normalized()
    y = d.cross(x)
    m = mat(color, 0.35)

    def ort(t, w):
        achse = a + d * (t * L)
        aus = x * math.cos(w) + y * math.sin(w)
        treffer = [h for h in (tr.ray_cast(achse + aus * radius, -aus, radius) for tr in haut) if h[0] is not None]
        if not treffer:
            return None
        h = min(treffer, key=lambda q: q[3])
        return h[0] + h[1] * 0.0004

    def ast(t, w, laenge, dicke, tiefe):
        p0 = ort(t, w)
        if p0 is None:
            return
        pts, rich = [p0], rng.uniform(-0.5, 0.5)
        schritte = max(3, int(laenge * L / 0.006))
        for i in range(schritte):
            rich = rich * 0.8 + rng.uniform(-0.55, 0.55)
            t2 = t + laenge * (i + 1) / schritte
            w += rich * 0.11
            p1 = ort(t2, w) if t2 <= min(1.0, bis) else None
            if p1 is None or (p1 - pts[-1]).length > 0.03:
                break
            pts.append(p1)
            if tiefe < 2 and rng.random() < 0.15:
                ast(t2, w + rng.choice((-1, 1)) * 0.10, laenge * rng.uniform(0.25, 0.5), dicke * 0.62, tiefe + 1)
        for i in range(len(pts) - 1):
            q = dicke * (1 - 0.65 * i / len(pts))
            tube(pts[i], pts[i + 1], q, m, q * 0.94)

    for i in range(n):
        ast(0.0, math.radians(von + um * i / n) + rng.uniform(-0.25, 0.25), bis * rng.uniform(0.65, 1.0), dick * rng.uniform(0.7, 1.15), 0)


def blut(center, r=0.25, seed=1, plane="xy", spritzer=14, color=(0.075, 0.001, 0.003)):
    """Blutlache oder Fleck mit unregelmäßigem Rand. plane: "xy" Boden/Tisch, "xz" Wand mit Normale nach -y, "yz" Wand mit Normale nach -x."""
    rng = random.Random(seed)
    m = mat(color, 0.08)
    ax = {"xy": (V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))), "xz": (V((1, 0, 0)), V((0, 0, 1)), V((0, -1, 0))), "yz": (V((0, 1, 0)), V((0, 0, 1)), V((-1, 0, 0)))}[plane]
    ph = [rng.uniform(0, 6.28) for _ in range(5)]

    def fleck(c, rr, seg=56, rauh=0.16):
        vs = [c + ax[2] * 0.0035]
        for ring, h in ((0.8, 0.003), (1.0, 0.0006)):
            for i in range(seg):
                w = 2 * math.pi * i / seg
                q = rr * ring * (1 + rauh * math.sin(2 * w + ph[0]) + rauh * 0.7 * math.sin(3 * w + ph[1]) + rauh * 0.45 * math.sin(7 * w + ph[2]))
                vs.append(c + ax[0] * math.cos(w) * q + ax[1] * math.sin(w) * q + ax[2] * h)
        fs = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
        fs += [(1 + i, 1 + seg + i, 1 + seg + (i + 1) % seg, 1 + (i + 1) % seg) for i in range(seg)]
        _obj("blut", vs, fs, m)

    c = V(center)
    fleck(c, r)
    for _ in range(spritzer):
        w, q = rng.uniform(0, 6.28), r * rng.uniform(1.15, 2.1)
        fleck(c + ax[0] * math.cos(w) * q + ax[1] * math.sin(w) * q, r * rng.uniform(0.015, 0.07), 14, 0.06)


def blutspur(a, b, breite=0.10, seed=1, normale=(0, -1, 0), color=(0.075, 0.001, 0.003)):
    """Schleifspur an einer Wand von a (oben) nach b (unten), wie wenn jemand daran herunterrutscht."""
    rng = random.Random(seed)
    a, b, n = V(a), V(b), V(normale)
    d = (b - a).normalized()
    s = d.cross(n).normalized()
    m = mat(color, 0.12)
    for i in range(9):
        o = (i / 8 - 0.5) * breite
        st, en = rng.uniform(0, 0.12), rng.uniform(0.72, 1.0)
        p, q = a.lerp(b, st) + s * o, a.lerp(b, en) + s * (o + rng.uniform(-0.01, 0.01))
        w = breite / 8 * rng.uniform(0.35, 0.75)
        _obj("spur", [p - s * w + n * 0.001, p + s * w + n * 0.001, q + s * w * 0.4 + n * 0.001, q - s * w * 0.4 + n * 0.001], [(0, 1, 2, 3)], m)


def spritze(center, direction=(0, 0, 1), fuellung=0.6, etikett=None, glow=1.0, s=1.0, blick=None):
    """Spritze mit grüner Flüssigkeit. direction zeigt zur Nadel. fuellung 0..1 (0 = leer). etikett: kurzer Text, z. B. "0,8". blick: Kameraposition, dann zeigt das Etikett genau dorthin."""
    c, d = V(center), V(direction).normalized()
    L = 0.085 * s
    a, b = c - d * L / 2, c + d * L / 2
    tube(a, b, 0.0088 * s, glasmat((0.80, 0.90, 0.88), 0.10))
    if fuellung > 0:
        tube(b - d * L * 0.94 * fuellung, b - d * 0.003 * s, 0.0070 * s, mat(GREEN, 0.25, emit=glow))
    st = b - d * L * 0.94 * max(fuellung, 0.03)
    tube(st - d * 0.004 * s, st, 0.0074 * s, mat(BLACK, 0.5))
    tube(a - d * (0.018 + 0.05 * fuellung) * s, st, 0.0028 * s, mat((0.75, 0.77, 0.77), 0.4))
    for q, rr in ((a, 0.015), (a - d * (0.018 + 0.05 * fuellung) * s, 0.0105)):
        o = cyl((0, 0, 0), rr * s, 0.003 * s, mat((0.75, 0.77, 0.77), 0.4))
        o.matrix_world = Matrix.Translation(q) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    tube(b, b + d * 0.010 * s, 0.0042 * s, mat((0.75, 0.77, 0.77), 0.4), 0.0025 * s)
    tube(b + d * 0.010 * s, b + d * 0.044 * s, 0.0007 * s, mat(STEEL, 0.2, 1))
    if etikett:
        q = d.to_track_quat("X", "Z")
        o = text(etikett, (0, 0, 0), 0.017 * s, mat((0.01, 0.01, 0.012), 0.6), (0, 0, 0))
        p = box((0, 0, 0), (0.040 * s, 0.017 * s, 0.0006), mat((0.85, 0.84, 0.78), 0.8))
        n = q @ V((0, 0, 1))
        if blick is not None:
            n = V(blick) - c
            n = (n - d * n.dot(d)).normalized()
            x = d if n.cross(d).z >= 0 else -d
            M3 = Matrix((x, n.cross(x), n)).transposed().to_4x4()
            for ob, h in ((p, 0.0095), (o, 0.0102)):
                ob.matrix_world = Matrix.Translation(c + n * h * s - n.cross(x) * (0.0055 * s if ob is o else 0)) @ M3
            return
        for ob, h in ((p, 0.0095), (o, 0.0102)):
            ob.matrix_world = Matrix.Translation(c + n * h * s) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.pi if d.x < 0 else 0, 4, "Z")  # lesbar für Kameras, die nach +y schauen


def pistole(griff, richtung, up=(0, 0, 1), s=1.0):
    """Pistole. griff: Punkt in der Faust, richtung: wohin sie zielt."""
    g, d = V(griff), V(richtung).normalized()
    r_ = d.cross(V(up)).normalized()
    u = r_.cross(d).normalized()
    M = Matrix((d, -r_, u)).transposed().to_4x4()
    m = mat((0.012, 0.012, 0.014), 0.35, 0.6)

    def teil(c, size, dreh=0):
        b = box((0, 0, 0), tuple(x * s for x in size), m, bevel=0.003 * s)
        b.matrix_world = Matrix.Translation(g) @ M @ Matrix.Translation(V(c) * s) @ Matrix.Rotation(math.radians(dreh), 4, "Y")

    teil((0.055, 0, 0.062), (0.185, 0.026, 0.032))
    teil((0.045, 0, 0.040), (0.135, 0.022, 0.018))
    teil((-0.012, 0, -0.005), (0.042, 0.024, 0.105), 12)
    teil((0.045, 0, 0.010), (0.050, 0.008, 0.004))
    teil((0.069, 0, 0.022), (0.004, 0.008, 0.028))
    muendung = g + (M.to_3x3() @ V((0.148, 0, 0.062))) * s
    return muendung


def rekorder(center, yaw=0, an=True, s=1.0):
    """Alter Kassettenrekorder, flach liegend, mit Fenster und Kassette. Vorderseite (Tasten) zeigt bei yaw=0 nach -y."""
    c, m = V(center), Matrix.Rotation(math.radians(yaw), 3, "Z")

    def b(o, size, material, bevel=0.0):
        return box(c + m @ (V(o) * s), tuple(x * s for x in size), material, (0, 0, yaw), bevel * s)

    b((0, 0, 0.028), (0.17, 0.27, 0.056), mat((0.025, 0.025, 0.028), 0.45), 0.006)
    b((0, 0.045, 0.0565), (0.130, 0.105, 0.003), mat((0.05, 0.05, 0.055), 0.15))
    b((0, 0.045, 0.0585), (0.102, 0.064, 0.003), mat((0.50, 0.46, 0.38), 0.6))
    b((0, 0.050, 0.0605), (0.086, 0.030, 0.001), mat((0.80, 0.77, 0.68), 0.8))
    for x in (-0.021, 0.021):
        cyl(c + m @ (V((x, 0.040, 0.061)) * s), 0.0095 * s, 0.002 * s, mat((0.02, 0.02, 0.02), 0.4))
        cyl(c + m @ (V((x, 0.040, 0.0625)) * s), 0.0045 * s, 0.002 * s, mat((0.8, 0.8, 0.8), 0.5))
    for i in range(5):
        b((-0.056 + i * 0.028, -0.105, 0.058), (0.023, 0.030, 0.010), mat((0.45, 0.45, 0.44) if i != 1 else (0.45, 0.02, 0.02), 0.4), 0.002)
    for i in range(6):
        b((0, -0.030 - i * 0.008, 0.0572), (0.10, 0.003, 0.002), mat((0.008, 0.008, 0.008), 0.6))
    if an:
        ball(c + m @ (V((0.066, -0.068, 0.058)) * s), 0.004 * s, mat((0.9, 0.02, 0.01), 0.4, emit=18))


def kassette(center, rot=(0, 0, 0), s=1.0):
    """Einzelne Kassette, liegend."""
    M = Matrix.Translation(V(center)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    for o, size, mt in (((0, 0, 0.006), (0.102, 0.064, 0.011), mat((0.06, 0.06, 0.065), 0.4)), ((0, 0.006, 0.0118), (0.088, 0.040, 0.0008), mat((0.80, 0.77, 0.68), 0.8)),
                        ((0, 0.002, 0.0123), (0.050, 0.013, 0.0008), mat((0.015, 0.015, 0.015), 0.3))):
        b = box((0, 0, 0), tuple(x * s for x in size), mt, bevel=0.001 * s)
        b.matrix_world = M @ Matrix.Translation(V(o) * s)


def zigarette(a, richtung, laenge=0.075, an=True):
    a, d = V(a), V(richtung).normalized()
    tube(a, a + d * laenge * 0.3, 0.0042, mat((0.55, 0.32, 0.14), 0.8))
    tube(a + d * laenge * 0.3, a + d * laenge, 0.0040, mat((0.85, 0.84, 0.80), 0.9))
    if an:
        ball(a + d * laenge, 0.0044, mat((1.0, 0.22, 0.03), 0.6, emit=14))


# ---------------------------------------------------------------- Requisiten
def pen(center, direction=(0, 0, 1), length=0.14, glow=1.2):
    c, d = V(center), V(direction).normalized()
    tube(c - d * length / 2, c + d * length * 0.2, 0.0085, mat(GREEN, 0.25, emit=glow))
    tube(c + d * length * 0.2, c + d * length / 2, 0.0095, mat((0.01, 0.012, 0.012), 0.3))
    tube(c - d * length / 2, c - d * (length / 2 + 0.03), 0.0016, mat(STEEL, 0.2, 1))


def schachtel(center, rot=0, pens=False):
    box(center, (0.2, 0.13, 0.07), mat((0.8, 0.81, 0.8), 0.6), (0, 0, rot), bevel=0.004)
    if pens:
        c, m = V(center), Matrix.Rotation(math.radians(rot), 3, "Z")
        for i in range(6):
            pen(c + m @ V((-0.07 + i * 0.028, 0, 0.045)), m @ V((0, 1, 0)), 0.1)


def kuechenuhr(center, yaw=0, zeiger=0, r=0.05, tilt=0):
    """Runde Küchenuhr zum Aufziehen, Zifferblatt schaut in Richtung yaw. zeiger in Grad, 0 = null."""
    e = bpy.data.objects.new("uhr", None)
    bpy.context.scene.collection.objects.link(e)
    parts = [cyl((0, 0, 0), r, 0.04, mat((0.6, 0.12, 0.05), 0.35), rot=(90, 0, 0)), cyl((0, 0.0215, 0), r * 0.88, 0.003, mat((0.85, 0.82, 0.72), 0.5), rot=(90, 0, 0))]
    for i in range(12):
        w = math.radians(i * 30)
        parts.append(box((math.sin(w) * r * 0.74, 0.0245, math.cos(w) * r * 0.74), (0.0025, 0.002, 0.009 if i % 3 else 0.014), mat((0.02, 0.02, 0.02)), (0, i * 30, 0)))
    w = math.radians(zeiger)
    parts.append(box((-math.sin(w) * r * 0.32, 0.026, math.cos(w) * r * 0.32), (0.006, 0.003, r * 0.68), mat((0.02, 0.02, 0.02)), (0, -zeiger, 0)))
    parts.append(cyl((0, 0.032, 0), 0.012, 0.018, mat(STEEL, 0.3, 1), rot=(90, 0, 0)))
    for p in parts:
        p.parent = e
    e.location = center
    e.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    return e


def rose(base, height=0.32, lean=(0, 0), state="bluehend", s=1.0, color=ROSE, veins=False):
    """state: bluehend, halb, welk, kahl. veins=True zeichnet schwarze Adern auf dunkle Blüten."""
    b = V(base)
    top = b + V((lean[0], lean[1], height))
    mid = (b + top) / 2 + V((lean[0] * 0.2, 0.01, 0))
    sm = mat((0.02, 0.02, 0.018) if veins else (0.04, 0.13, 0.035), 0.7)
    stiel = top
    if state == "welk":
        tip = top + V((lean[0] * 0.5 + 0.03, 0, -0.04))
        path([b, mid, top, tip], 0.004 * s, sm)
        top = tip
    else:
        path([b, mid, top], 0.004 * s, sm)
    for t, w in ((0.45, 0.6), (0.62, 3.4)):
        c = b.lerp(mid, t * 2) if t < 0.5 else mid.lerp(stiel, t * 2 - 1)
        d = V((math.cos(w), math.sin(w), 0.35 if state != "welk" else -0.7)).normalized()
        q = d.to_track_quat("X", "Z").to_matrix()
        blob([(c, c + d * 0.02, 0.003, 0.003)], sm, voxel=0)
        n = 8
        vs = [c + q @ V((0.02 + 0.055 * i / n, y * 0.018 * math.sin(math.pi * i / n), -0.01 * (i / n) ** 2)) for i in range(n + 1) for y in (-1, 0, 1)]
        _obj("blatt", vs, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n) for j in (0, 1)], sm)
    if state == "kahl":
        ball(top, 0.011 * s, sm)
        return top
    col = tuple(c * 0.22 + 0.003 for c in color) if veins else color
    m = mat(col, 0.55, bump=0.1, scale=90, var=0.18)
    # (Anzahl, Radius, Höhe, Öffnung), von innen nach außen
    layers = {"bluehend": ((3, 0.009, 0.036, 0.0), (4, 0.016, 0.040, 0.06), (5, 0.024, 0.041, 0.16), (5, 0.031, 0.038, 0.34), (6, 0.036, 0.031, 0.62)),
              "halb": ((3, 0.009, 0.040, 0.0), (4, 0.015, 0.043, 0.04), (5, 0.021, 0.041, 0.12), (4, 0.025, 0.033, 0.4)),
              "welk": ((3, 0.009, 0.030, 0.0), (4, 0.015, 0.032, 0.1), (5, 0.020, 0.032, 0.3), (3, 0.024, 0.028, 0.7))}[state]
    ax = V((0, 0, 1)) if state != "welk" else V((0.6, 0, -0.8)).normalized()
    Q = ax.to_track_quat("Z", "Y").to_matrix()
    for li, (n, rad, ht, op) in enumerate(layers):
        for i in range(n):
            w = 2 * math.pi * i / n + li * 0.7
            petal(top, Q @ Matrix.Rotation(w, 3, "Z"), rad * s, ht * s, op, m, veins)
    blob([], sm, voxel=0, ell=[(top - ax * 0.004, Matrix.Diagonal((0.014 * s, 0.014 * s, 0.012 * s)))])
    return top


def petal(center, basis, rad, ht, op, material, veins=False, mitte=False):
    nu, nv = 11, 9
    vs = []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            e = i / nu * 2 - 1
            a = e * 0.98 * (0.62 + 0.38 * math.sin(math.pi * min(t * 0.72 + 0.12, 1)))
            rr = rad * (0.22 + 0.78 * math.sin(min(t * 1.35, 1.0) * math.pi / 2)) + op * rad * 0.75 * t ** 2.4
            z = ht * (t ** 1.15) * (1 - 0.22 * op * t) - ht * 0.26 * abs(e) ** 2.4 * t
            lip = max(t - 0.78, 0) / 0.22
            rr += (0.0025 + 0.010 * op) * lip ** 1.5
            z -= ht * (0.05 + 0.16 * op) * lip ** 2
            z += 0.0012 * math.sin(e * 5 + rad * 900) * t
            vs.append(V(center) + basis @ V((math.cos(a) * rr, math.sin(a) * rr, z)))
    if mitte:
        c0 = sum(vs, V((0, 0, 0))) / len(vs)
        vs = [v - c0 + V(center) for v in vs]
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = _obj("petal", vs, fs, material)
    sf = o.modifiers.new("s", "SUBSURF")
    sf.levels = sf.render_levels = 1
    if veins:
        bl = mat((0.001, 0.001, 0.001), 0.3)
        for i in (2, 4, 6, 7, 9):
            path([vs[j * (nu + 1) + min(max(round(i + (i - 5.5) * 0.05 * j), 0), nu)] + basis @ V((0.0007, 0, 0)) for j in range(1, nv + 1)], 0.0012, bl)
        for i, j, di in ((4, 4, -2), (6, 5, 2), (7, 3, 2), (5, 6, -1)):
            path([vs[(j + q) * (nu + 1) + min(max(i + round(di * q / 3), 0), nu)] + basis @ V((0.0007, 0, 0)) for q in range(4) if j + q <= nv], 0.0008, bl)
    return o


def blatt_lose(center, rot=(0, 0, 0), material=None, s=1.0, liegend=False):
    """Einzelnes Blütenblatt. Fallend mit rot=(x, y, z) in Grad, liegend=True legt es flach hin (nur rot[2] zählt)."""
    if liegend:
        rot = (0, -78, rot[2])
        center = V(center) + V((0, 0, 0.006 * s))
    e = Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y") @ Matrix.Rotation(math.radians(rot[0]), 3, "X")
    return petal(center, e, 0.034 * s, 0.042 * s, 0.35, material or mat(ROSE, 0.55, var=0.18, scale=90), mitte=True)


def glas(base, r=0.035, h=0.13, wasser=0.5):
    """Trinkglas, wasser = Füllstand 0 bis 1."""
    b = V(base)
    n = 48
    wall = 0.0022
    prof = ((r * 0.85, 0), (r, h), (r - wall, h), (r * 0.85 - wall, 0.008))
    vs = [b + V((math.cos(2 * math.pi * k / n) * q, math.sin(2 * math.pi * k / n) * q, z)) for q, z in prof for k in range(n)]
    fs = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(3) for k in range(n)]
    fs += [tuple(reversed(range(n))), tuple(3 * n + k for k in range(n))]
    o = _obj("glas", vs, fs, glasmat((0.93, 0.98, 0.98), 0.16))
    o.visible_shadow = False
    if wasser:
        w = cyl(b + V((0, 0, 0.009 + h * wasser / 2)), r * 0.85 - wall * 1.4, h * wasser, glasmat((0.72, 0.86, 0.86), 0.10), r2=r * 0.85 + r * 0.15 * wasser - wall * 1.4)
        w.visible_shadow = False


def glasmat(color, dichte=0.15):
    """Dünnes Glas ohne Brechung: überwiegend durchsichtig, an den Rändern spiegelnd. Rechnet schnell und wird nie schwarz."""
    m = bpy.data.materials.new("glas")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr, gl, mx, fr = (nt.nodes.new(x) for x in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    tr.inputs["Color"].default_value = (*color, 1)
    gl.inputs["Roughness"].default_value = 0.04
    fr.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "MULTIPLY"
    pw.inputs[1].default_value = dichte * 2.2
    nt.links.new(fr.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def tasse(center, material=None, untertasse=True, schief=0):
    c = V(center)
    m = material or mat((0.75, 0.72, 0.65), 0.25)
    if untertasse:
        cyl(c + V((0, 0, 0.006)), 0.045, 0.012, m, r2=0.075)
    c = c + V((0, 0, 0.012 if untertasse else 0))
    o = cyl(c + V((0, 0, 0.035)), 0.028, 0.07, m, r2=0.04, rot=(schief, 0, 0))
    cyl(c + V((0, 0, 0.0695)), 0.035, 0.003, mat((0.06, 0.025, 0.01), 0.1), rot=(schief, 0, 0))
    path([c + V((0.036 + 0.022 * math.sin(math.pi * i / 8), 0, 0.055 - 0.035 * i / 8)) for i in range(9)], 0.0045, m)
    return o


def zettel(center, yaw=0, w=0.16, h=0.12, magnet=True, papier=True):
    """Zettel am Kühlschrank, Vorderseite schaut Richtung yaw (0 = +Y)."""
    q = Matrix.Rotation(math.radians(yaw), 3, "Z")
    c = V(center)
    if papier:
        box(c, (w, 0.002, h), mat((0.85, 0.78, 0.6), 0.9), (0, 2, yaw))
        ink = mat((0.02, 0.03, 0.12), 0.8)
        text("Klara, Blut,\nmontags", c + q @ V((0, 0.0025, h * 0.12)), h * 0.24, ink, (90, 0, yaw + 180))
        text("Lindenweg 4", c + q @ V((0, 0.0025, -h * 0.36)), h * 0.17, ink, (90, 0, yaw + 180))
    if magnet:
        cyl(c + q @ V((0, 0.008, h * 0.42)), 0.013, 0.012, mat((0.6, 0.03, 0.03), 0.3), rot=(90, 0, yaw))


def funkgeraet(center, rot=(0, 0, 0), an=True):
    e = bpy.data.objects.new("funk", None)
    bpy.context.scene.collection.objects.link(e)
    k = mat((0.025, 0.027, 0.028), 0.5)
    ps = [box((0, 0, 0), (0.055, 0.032, 0.11), k, bevel=0.006), cyl((-0.017, 0, 0.105), 0.006, 0.1, k), box((0, 0.0165, 0.02), (0.035, 0.002, 0.022), mat((0.35, 0.7, 0.15) if an else (0.03, 0.04, 0.03), 0.4, emit=2.5 if an else 0))]
    ps += [box((0, 0.0168, -0.012 - i * 0.009), (0.036, 0.002, 0.003), mat((0.004, 0.004, 0.004))) for i in range(4)]
    if an:
        ps.append(ball((0.018, 0.0, 0.058), 0.004, mat((1, 0.05, 0.02), emit=12)))
    for p in ps:
        p.parent = e
    e.location = center
    e.rotation_euler = [math.radians(a) for a in rot]
    return e


def handy(center, rot=(0, 0, 0), glow=6.0, name=None):
    e = bpy.data.objects.new("handy", None)
    bpy.context.scene.collection.objects.link(e)
    ps = [box((0, 0, 0), (0.074, 0.009, 0.15), mat((0.01, 0.01, 0.012), 0.3), bevel=0.004), box((0, 0.0052, 0), (0.066, 0.0008, 0.138), mat((0.35, 0.55, 0.9), 0.3, emit=glow))]
    if name:
        t = text(name, (0, 0.0062, 0.03), 0.02, mat((0, 0, 0)), (90, 0, 180))
        ps.append(t)
    for p in ps:
        p.parent = e
    e.location = center
    e.rotation_euler = [math.radians(a) for a in rot]
    return e


def rucksack(pos, yaw=0, color=(0.13, 0.08, 0.24)):
    """Gepackter Wanderrucksack mit Isomatte, Vorderseite Richtung yaw."""
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    m, m2, g = mat(color, 0.9, bump=0.3, scale=160), mat(tuple(c * 0.6 for c in color), 0.9), mat((0.02, 0.02, 0.02), 0.8)
    box(p + V((0, 0, 0.25)), (0.32, 0.2, 0.46), m, (-4, 0, yaw), bevel=0.07)
    box(p + q @ V((0, 0.10, 0.17)), (0.24, 0.1, 0.24), m, (-4, 0, yaw), bevel=0.035)
    box(p + q @ V((0, 0.02, 0.49)), (0.33, 0.25, 0.07), m2, (-6, 0, yaw), bevel=0.03)
    tube(p + q @ V((-0.21, 0.0, 0.585)), p + q @ V((0.21, 0.0, 0.585)), 0.062, mat((0.22, 0.24, 0.10), 0.95, bump=0.3, scale=60))
    for x in (-0.12, 0.12):
        path([p + q @ V((x, y, z)) for y, z in ((0.03, 0.655), (0.075, 0.62), (0.13, 0.50), (0.155, 0.36), (0.16, 0.28))], 0.007, g)
        path([p + q @ V((x * 0.8, y, z)) for y, z in ((-0.10, 0.46), (-0.17, 0.36), (-0.17, 0.2), (-0.10, 0.08))], 0.018, m2)


def stuhl(pos, yaw=0, material=None):
    m = material or mat(WOOD, 0.5, bump=0.1, var=0.25, scale=12)
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    for x in (-0.19, 0.19):
        tube(p + q @ V((x, 0.19, 0)), p + q @ V((x, 0.19, 0.44)), 0.017, m)
        tube(p + q @ V((x, -0.19, 0)), p + q @ V((x, -0.23, 0.92)), 0.017, m)
    box(p + V((0, 0, 0.45)), (0.43, 0.43, 0.035), m, (0, 0, yaw), bevel=0.01)
    for z in (0.66, 0.77, 0.88):
        tube(p + q @ V((-0.19, -0.215, z)), p + q @ V((0.19, -0.215, z)), 0.015, m)


def tisch(center, size=(1.5, 0.85, 0.75), material=None):
    m = material or mat(WOOD, 0.4, bump=0.08, var=0.3, scale=9)
    x, y, z = size
    c = V((center[0], center[1], 0))
    box(c + V((0, 0, z - 0.02)), (x, y, 0.04), m, bevel=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(c + V((sx * (x / 2 - 0.06), sy * (y / 2 - 0.06), (z - 0.04) / 2)), (0.06, 0.06, z - 0.04), m)


def sessel(pos, yaw=0, color=(0.10, 0.16, 0.13), strickjacke=False):
    m = mat(color, 0.95, bump=0.5, scale=90, var=0.2)
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    box(p + q @ V((0, 0.02, 0.27)), (0.6, 0.62, 0.3), m, (0, 0, yaw), bevel=0.06)
    box(p + q @ V((0, -0.33, 0.66)), (0.78, 0.18, 0.85), m, (9, 0, yaw), bevel=0.08)
    for sx in (-1, 1):
        box(p + q @ V((sx * 0.37, 0.0, 0.38)), (0.16, 0.72, 0.5), m, (0, 0, yaw), bevel=0.07)
    if strickjacke:
        k = mat((0.30, 0.17, 0.20), 0.95, bump=0.8, scale=120)
        blob([(p + q @ V((x, -0.40, 1.08)), p + q @ V((x * 1.15, -0.50, 0.72)), 0.05, 0.04) for x in (-0.24, -0.12, 0, 0.12, 0.24)] + [(p + q @ V((x, -0.33, 1.09)), p + q @ V((x, -0.21, 0.92)), 0.04, 0.03) for x in (-0.2, 0, 0.2)], k, voxel=0.012)


def kuehlschrank(pos, yaw=0, h=1.7, color=(0.72, 0.72, 0.68), offen=False):
    """Front schaut Richtung yaw. offen=True: Tür auf, innen hell, zwei Schachteln."""
    m = mat(color, 0.25)
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    if not offen:
        box(p + V((0, 0, h / 2)), (0.6, 0.6, h), m, (0, 0, yaw), bevel=0.02)
        box(p + q @ V((0, 0.302, h * 0.7)), (0.6, 0.012, 0.012), mat((0.05, 0.05, 0.05)), (0, 0, yaw))
        tube(p + q @ V((0.24, 0.33, h * 0.78)), p + q @ V((0.24, 0.33, h * 0.95)), 0.01, mat(STEEL, 0.2, 1))
        tube(p + q @ V((0.24, 0.33, h * 0.45)), p + q @ V((0.24, 0.33, h * 0.64)), 0.01, mat(STEEL, 0.2, 1))
        return
    for sx in (-0.28, 0.28):
        box(p + q @ V((sx, 0, h / 2)), (0.04, 0.6, h), m, (0, 0, yaw))
    box(p + q @ V((0, -0.28, h / 2)), (0.6, 0.04, h), mat((0.8, 0.85, 0.85), 0.4), (0, 0, yaw))
    box(p + V((0, 0, 0.03)), (0.6, 0.6, 0.06), m, (0, 0, yaw))
    box(p + V((0, 0, h - 0.03)), (0.6, 0.6, 0.06), m, (0, 0, yaw))
    for z in (0.45, 0.8, 1.15):
        if z < h - 0.1:
            box(p + q @ V((0, 0, z)), (0.52, 0.5, 0.01), mat((0.7, 0.8, 0.8), 0.2), (0, 0, yaw))
    box(p + q @ V((0, 0.0, h - 0.075)), (0.3, 0.2, 0.01), mat((0.8, 0.95, 1.0), emit=14), (0, 0, yaw))
    box(p + q @ V((-0.58, 0.55, h / 2)), (0.05, 0.6, h), m, (0, 0, yaw - 12), bevel=0.01)


def fenster(center, size=(1.0, 1.1), yaw=0, glow=(0.5, 0.65, 0.9), staerke=1.0, gardine=True):
    """Fenster an einer Wand, Innenseite schaut Richtung yaw."""
    q, c = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(center)
    w, h = size
    m = mat((0.6, 0.58, 0.52), 0.5)
    box(c - q @ V((0, 0.02, 0)), (w, 0.01, h), mat(glow, emit=staerke), (0, 0, yaw))
    for x in (-w / 2, 0, w / 2):
        box(c + q @ V((x, 0.015, 0)), (0.05, 0.05, h + 0.05), m, (0, 0, yaw))
    for z in (-h / 2, h * 0.2, h / 2):
        box(c + q @ V((0, 0.015, z)), (w + 0.05, 0.05, 0.05), m, (0, 0, yaw))
    box(c + q @ V((0, 0.08, -h / 2 - 0.03)), (w + 0.2, 0.2, 0.03), m, (0, 0, yaw))
    if gardine:
        g = mat((0.7, 0.66, 0.58), 0.95, alpha=0.75)
        for sx in (-1, 1):
            n = 24
            vs = [c + q @ V((sx * (w / 2 + 0.1 - 0.3 * i / n), 0.1 + 0.018 * math.sin(i * 1.7), z)) for i in range(n + 1) for z in (h / 2 + 0.12, -h / 2 - 0.05)]
            _obj("gardine", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], g)


def kleinbus(pos, yaw=0, color=(0.72, 0.74, 0.74), tuer_offen=False, ruecklicht=0.0, scheinwerfer=0.0):
    """Heller Kleinbus, Front Richtung yaw (0 = +Y). Schiebetür auf der rechten Seite (+X bei yaw=0)."""
    e = bpy.data.objects.new("bus", None)
    bpy.context.scene.collection.objects.link(e)
    m, gl, dk = mat(color, 0.28), mat((0.01, 0.012, 0.016), 0.06), mat((0.012, 0.012, 0.013), 0.7)
    prof = [(-2.4, 0.38), (-2.45, 0.9), (-2.36, 1.85), (-2.2, 1.95), (0.95, 1.95), (1.25, 1.84), (1.95, 1.12), (2.38, 0.98), (2.46, 0.62), (2.4, 0.38)]
    n = len(prof)
    vs = [(x * (1 if z < 1.2 else 0.9), y, z) for x in (-0.95, 0.95) for y, z in prof]
    if tuer_offen:
        # Seite rechts mit Türöffnung aus Einzelteilen
        fs = [tuple(range(n)), *[(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]]
        ps = [_obj("bus", vs, fs, m, smooth=False)]
        for y0, y1 in ((-2.42, -0.75), (0.45, 2.3)):
            ps.append(box((0.94, (y0 + y1) / 2, 0.8), (0.04, y1 - y0, 0.84), m))
        ps.append(box((0.9, -1.55, 1.55), (0.04, 1.6, 0.75), m, (0, -7, 0)))
        ps.append(box((0.9, 0.7, 1.55), (0.04, 0.45, 0.75), m, (0, -7, 0)))
        ps.append(box((1.02, -1.45, 1.13), (0.05, 1.25, 1.45), m, (0, -3, 0), bevel=0.02))
        ps.append(box((1.0, -1.45, 1.5), (0.045, 0.95, 0.5), gl, (0, -5, 0)))
        ps.append(box((0, -0.2, 0.42), (1.8, 3.6, 0.04), dk))
        for y in (-1.6, -0.6):
            ps.append(box((-0.35, y, 0.72), (1.0, 0.5, 0.22), dk, bevel=0.05))
            ps.append(box((-0.35, y - 0.25, 1.15), (1.0, 0.14, 0.75), dk, bevel=0.05))
    else:
        fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n))), *[(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]]
        ps = [_obj("bus", vs, fs, m, smooth=False)]
        for y0, y1 in ((-2.05, -0.95), (-0.8, 0.35), (0.5, 1.2)):
            ps.append(box((0.905, (y0 + y1) / 2, 1.52), (0.02, y1 - y0, 0.52), gl, (0, -5, 0)))
    for y0, y1 in ((-2.05, -0.95), (-0.8, 0.35), (0.5, 1.2)):
        ps.append(box((-0.905, (y0 + y1) / 2, 1.52), (0.02, y1 - y0, 0.52), gl, (0, 5, 0)))
    ps.append(box((0, 1.62, 1.49), (1.55, 0.02, 0.88), gl, (45.5, 0, 0)))
    ps.append(box((0, -2.42, 1.5), (1.45, 0.03, 0.5), gl, (-5, 0, 0)))
    ps.append(box((0, -2.47, 0.52), (1.9, 0.12, 0.2), dk, bevel=0.03))
    ps.append(box((0, 2.45, 0.5), (1.9, 0.12, 0.24), dk, bevel=0.03))
    ps.append(box((0, -2.46, 0.86), (0.5, 0.02, 0.11), mat((0.7, 0.7, 0.68), 0.5)))
    for sx in (-1, 1):
        ps.append(box((sx * 0.84, -2.43, 1.05), (0.14, 0.05, 0.36), mat((0.7, 0.01, 0.01), 0.2, emit=ruecklicht) if ruecklicht else mat((0.25, 0.01, 0.01), 0.2)))
        ps.append(box((sx * 0.72, 2.42, 0.85), (0.36, 0.06, 0.18), mat((1, 0.93, 0.8), 0.1, emit=scheinwerfer) if scheinwerfer else mat((0.6, 0.62, 0.65), 0.1)))
        for y in (-1.5, 1.55):
            ps.append(cyl((sx * 0.85, y, 0.33), 0.33, 0.22, dk, rot=(0, 90, 0)))
            ps.append(cyl((sx * 0.955, y, 0.33), 0.19, 0.03, mat(STEEL, 0.35, 0.9), rot=(0, 90, 0)))
    for p in ps:
        p.parent = e
    e.location = pos
    e.rotation_euler = (0, 0, math.radians(yaw))
    return e


def auto(pos, yaw=0, color=(0.05, 0.07, 0.10)):
    e = bpy.data.objects.new("auto", None)
    bpy.context.scene.collection.objects.link(e)
    m, gl, dk = mat(color, 0.25), mat((0.02, 0.025, 0.03), 0.05), mat((0.012, 0.012, 0.013), 0.7)
    low = [(-2.0, 0.3), (-2.05, 0.75), (-1.95, 0.92), (1.1, 0.95), (1.9, 0.78), (2.05, 0.55), (2.0, 0.3)]
    cab = [(-1.75, 0.9), (-1.35, 1.42), (0.25, 1.45), (1.05, 0.92)]
    ps = []
    for prof, w, w2, mt in ((low, 0.88, 0.88, m), (cab, 0.8, 0.66, gl)):
        n = len(prof)
        vs = [(s * (w if z < 1 else w2), y, z) for s in (-1, 1) for y, z in prof]
        ps.append(_obj("auto", vs, [tuple(range(n)), tuple(reversed(range(n, 2 * n))), *[(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]], mt, smooth=False))
    ps.append(box((0, -0.55, 1.455), (1.3, 1.65, 0.03), m, bevel=0.01))
    for sx in (-1, 1):
        for y in (-1.25, 1.25):
            ps.append(cyl((sx * 0.8, y, 0.31), 0.31, 0.2, dk, rot=(0, 90, 0)))
            ps.append(cyl((sx * 0.9, y, 0.31), 0.18, 0.02, mat(STEEL, 0.35, 0.9), rot=(0, 90, 0)))
    for p in ps:
        p.parent = e
    e.location = pos
    e.rotation_euler = (0, 0, math.radians(yaw))


def fahrrad(pos, yaw=0, color=(0.08, 0.25, 0.28), tueten=True):
    """Fahrtrichtung yaw (0 = +Y)."""
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    m, dk = mat(color, 0.3), mat((0.015, 0.015, 0.015), 0.6)
    P = lambda y, z, x=0: p + q @ V((x, y, z))
    for y in (-0.52, 0.55):
        n = 36
        path([P(y + math.cos(2 * math.pi * i / n) * 0.33, 0.35 + math.sin(2 * math.pi * i / n) * 0.33) for i in range(n + 1)], 0.017, dk)
        for i in range(12):
            w = math.pi * i / 12
            tube(P(y + math.cos(w) * 0.32, 0.35 + math.sin(w) * 0.32), P(y - math.cos(w) * 0.32, 0.35 - math.sin(w) * 0.32), 0.0015, mat(STEEL, 0.3, 1))
    for a, b in (((-0.52, 0.35), (-0.05, 0.3)), ((-0.05, 0.3), (-0.2, 0.85)), ((-0.18, 0.75), (0.38, 0.8)), ((-0.05, 0.3), (0.42, 0.7)), ((-0.52, 0.35), (-0.18, 0.75)), ((0.55, 0.35), (0.36, 0.98))):
        tube(P(*a), P(*b), 0.015, m)
    blob([(P(-0.28, 0.92), P(-0.1, 0.92), 0.05, 0.025)], dk)
    path([P(0.2, 1.02, -0.28), P(0.34, 1.03, -0.2), P(0.36, 1.0, 0), P(0.34, 1.03, 0.2), P(0.2, 1.02, 0.28)], 0.012, mat(STEEL, 0.25, 1))
    if tueten:
        for sx, c in ((-1, (0.75, 0.72, 0.6)), (1, (0.65, 0.68, 0.62))):
            blob([(P(0.3, 0.72, sx * 0.26), P(0.32, 0.58, sx * 0.27), 0.06, 0.1), (P(0.3, 1.0, sx * 0.24), P(0.3, 0.75, sx * 0.26), 0.008, 0.04)], mat(c, 0.6, bump=0.4, scale=30), voxel=0.012)


def baum(pos, h=6.0, r=0.16, nadel=True, color=(0.012, 0.028, 0.014)):
    p = V(pos)
    tube(p, p + V((0, 0, h * 0.95)), r, mat((0.05, 0.035, 0.025), 0.95, bump=1.0, scale=15), r * 0.25)
    m = mat(color, 0.95, bump=1.0, scale=20, var=0.5)
    if nadel:
        for i in range(9):
            t = 0.2 + 0.8 * i / 9
            cyl(p + V((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), h * t + 0.3)), h * 0.23 * (1.08 - t), h * 0.17, m, r2=0.02, seg=11, rot=(random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(0, 90)))
    else:
        for i in range(12):
            a = random.uniform(0, 6.28)
            ball(p + V((math.cos(a) * h * 0.17, math.sin(a) * h * 0.17, h * random.uniform(0.55, 1.0))), h * random.uniform(0.11, 0.17), m)


# ---------------------------------------------------------------- Licht, Kamera, Ausgabe
def _light(kind, loc, target, energy, color, **kw):
    d = bpy.data.lights.new("l", kind)
    d.energy = energy
    d.color = color
    for k, v in kw.items():
        setattr(d, k, v)
    o = bpy.data.objects.new("l", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


WARM, KALT, LABOR, MOND = (1.0, 0.62, 0.32), (0.62, 0.78, 1.0), (0.25, 0.85, 0.95), (0.35, 0.5, 1.0)


def area(loc, target, energy, color=(1, 1, 1), size=1.0):
    return _light("AREA", loc, target, energy, color, size=size)


def spot(loc, target, energy, color=(1, 1, 1), angle=40, blend=0.4, r=0.05):
    return _light("SPOT", loc, target, energy, color, spot_size=math.radians(angle), spot_blend=blend, shadow_soft_size=r)


def point(loc, energy, color=(1, 1, 1), r=0.05):
    return _light("POINT", loc, None, energy, color, shadow_soft_size=r)


def sun(direction, energy, color=(1, 1, 1), angle=1.0):
    return _light("SUN", (0, 0, 10), V((0, 0, 10)) + V(direction), energy, color, angle=math.radians(angle))


def dunst(center, size, density=0.03, color=(0.8, 0.85, 0.9)):
    """Leichter Nebel im Raum, macht Lichtkegel sichtbar. density 0.01 bis 0.08."""
    m = bpy.data.materials.new("dunst")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Density"].default_value = density
    v.inputs["Anisotropy"].default_value = 0.4
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return box(center, size, m)


def kamera(loc, target, lens=40, fstop=2.8, focus=None, roll=0):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    c.sensor_width = 36
    c.dof.use_dof = True
    c.dof.aperture_fstop = fstop
    c.dof.focus_distance = (V(focus if focus is not None else target) - V(loc)).length
    o = bpy.data.objects.new("c", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    q = (V(target) - V(loc)).to_track_quat("-Z", "Y")
    o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()
    bpy.context.scene.camera = o
    return o


def render(name, exposure=0.0, samples=160, look="AgX - Medium High Contrast"):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    try:
        p.compute_device_type = "METAL"
        p.get_devices()
        for d in p.devices:
            d.use = d.type == "METAL"
        s.cycles.device = "GPU"
    except TypeError:
        s.cycles.device = "CPU"
    s.cycles.samples = 40 if PREVIEW else samples
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 6
    s.cycles.transparent_max_bounces = 16
    s.cycles.volume_bounces = 0
    s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.resolution_percentage = 50 if PREVIEW else 100
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = look
    except TypeError:
        pass
    s.view_settings.exposure = exposure
    os.makedirs(OUT, exist_ok=True)
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = os.path.join(OUT, name + ("_preview" if PREVIEW else "") + ".png")
    bpy.ops.render.render(write_still=True)
    print("FERTIG", s.render.filepath)
