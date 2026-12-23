"""Außenorte für das Storyboard v5.

Auto innen (03a)      autocockpit(): Fahrtrichtung +Y, Fahrer links, Frontscheibe mit tropfen().
Hof am Waldrand (12a) hof(): Kamera schaut nach +Y, hinten der Wald mit der Ausfahrt, links hinten das flache Gebäude.
Kleinbus innen (14a)  bus_cockpit(): Fahrtrichtung +Y, Kamera steht vor der Frontscheibe.
Klaras Straße (14b)   strasse() und wohnhaus() mit echten Fensteröffnungen.
Feldweg               feldweg(): aus einer früheren Fassung, zur Zeit nicht benutzt.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
from kit import *  # noqa: F401,F403
from kit import _light, _obj

RNG = np.random.default_rng(11)


# ---------------------------------------------------------------- Hilfen
def lokal(pos, yaw):
    q, p = Matrix.Rotation(math.radians(yaw), 3, "Z"), V(pos)
    return lambda x, y, z=0.0: p + q @ V((x, y, z))


def netz(name, co, quads, material, attr=None, smooth=True):
    """Großes Netz nur aus Vierecken, direkt aus numpy."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    me.loops.add(len(quads) * 4)
    me.loops.foreach_set("vertex_index", np.asarray(quads, np.int32).ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set("loop_start", np.arange(0, len(quads) * 4, 4, dtype=np.int32))
    for k, v in (attr or {}).items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32).ravel())
    me.update(calc_edges=True)
    me.materials.append(material)
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def kopie(o, loc, scale=1.0, rotz=0.0):
    n = bpy.data.objects.new(o.name, o.data)
    bpy.context.scene.collection.objects.link(n)
    n.location, n.scale, n.rotation_euler = loc, (scale, scale, scale), (0, 0, rotz)
    return n


def himmel(zenit, mitte, horizont, staerke=1.0, richtung=None, schein=(1, 0.6, 0.25), schein_kraft=1.0, schein_enge=6.0,
           wolken=None, wolken_menge=0.5, sterne=0.0):
    """Himmel mit Farbverlauf, Schein um Sonne oder Mond, dünnen Wolken und Sternen."""
    nt = bpy.context.scene.world.node_tree
    N, K = nt.nodes.new, nt.links.new
    bg = nt.nodes["Background"]
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    K(tc.outputs["Generated"], sep.inputs[0])
    ramp = N("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*horizont, 1)
    el[1].position, el[1].color = 0.75, (*zenit, 1)
    e = el.new(0.2)
    e.color = (*mitte, 1)
    K(sep.outputs["Z"], ramp.inputs[0])
    farbe = ramp.outputs[0]

    def plus(a, col, fac):
        s = N("ShaderNodeVectorMath")
        s.operation = "SCALE"
        s.inputs[0].default_value = col
        K(fac, s.inputs["Scale"])
        ad = N("ShaderNodeVectorMath")
        ad.operation = "ADD"
        K(a, ad.inputs[0])
        K(s.outputs[0], ad.inputs[1])
        return ad.outputs[0]

    def rechne(op, a, b):
        m = N("ShaderNodeMath")
        m.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                m.inputs[i].default_value = x
            else:
                K(x, m.inputs[i])
        return m.outputs[0]

    glanz = None
    if richtung is not None:
        d = N("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        K(tc.outputs["Generated"], d.inputs[0])
        d.inputs[1].default_value = V(richtung).normalized()
        c = rechne("MAXIMUM", d.outputs["Value"], 0.0)
        glanz = rechne("POWER", c, schein_enge)
        farbe = plus(farbe, tuple(x * schein_kraft for x in schein), glanz)
        farbe = plus(farbe, tuple(x * schein_kraft * 2.5 for x in schein), rechne("POWER", c, schein_enge * 14))
    if wolken is not None:
        z = rechne("ADD", rechne("MAXIMUM", sep.outputs["Z"], 0.0), 0.12)
        cb = N("ShaderNodeCombineXYZ")
        K(rechne("DIVIDE", sep.outputs["X"], z), cb.inputs[0])
        K(rechne("MULTIPLY", rechne("DIVIDE", sep.outputs["Y"], z), 0.45), cb.inputs[1])
        n = N("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 0.9
        n.inputs["Detail"].default_value = 9
        n.inputs["Roughness"].default_value = 0.58
        K(cb.outputs[0], n.inputs["Vector"])
        mr = N("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.72 - 0.35 * wolken_menge
        mr.inputs["From Max"].default_value = 0.92 - 0.25 * wolken_menge
        K(n.outputs["Fac"], mr.inputs["Value"])
        farbe = plus(farbe, wolken, mr.outputs["Result"])
    if sterne:
        vo = N("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 170
        K(tc.outputs["Generated"], vo.inputs["Vector"])
        st = rechne("MULTIPLY", rechne("LESS_THAN", vo.outputs["Distance"], 0.034), rechne("MAXIMUM", sep.outputs["Z"], 0.0))
        farbe = plus(farbe, (sterne, sterne, sterne * 1.2), st)
    K(farbe, bg.inputs[0])
    bg.inputs[1].default_value = staerke


# ---------------------------------------------------------------- Hände mit einzelnen Fingern
def hand(J, s, palm, finger=None, curl=(0.25, 0.4, 0.3), spreiz=0.0, daumen=(0.7, 0.6, 0.5), k=1.0, skin=SKIN):
    """Hand mit Fingern am Handgelenk J['hand_l'/'hand_r'].

    palm    Richtung, in die die Handfläche schaut
    finger  Richtung der Finger (sonst verlängert sie den Unterarm)
    curl    Beugung der drei Fingerglieder in Radiant
    daumen  Anteile Daumenseite, Fingerrichtung, Handfläche
    Gibt den Punkt in der Mitte des Griffs zurück."""
    w, e = J["hand_" + s], J["elbow_" + s]
    arm = (w - e).normalized()
    d = arm if finger is None else V(finger).normalized()
    n = V(palm)
    n = (n - d * n.dot(d)).normalized()
    th = d.cross(n) * (1 if s == "r" else -1)
    m = mat(skin, 0.55, bump=0.05, scale=90)
    caps = [(w - arm * 0.035 * k, w + d * 0.012 * k, 0.026 * k, 0.024 * k)]
    for q in (-0.026, -0.009, 0.009, 0.026):
        caps.append((w + d * 0.012 * k + th * q * 0.55 * k, w + d * 0.082 * k + th * q * k, 0.0145 * k, 0.0125 * k))
    for i, (q, l) in enumerate(((0.030, 0.92), (0.010, 1.05), (-0.010, 1.0), (-0.029, 0.8))):
        p = w + d * 0.084 * k + th * q * k
        a = 0.0
        dd = (d + th * q * spreiz * 12).normalized()
        for seg, c, r in ((0.044, curl[0], 0.0098), (0.029, curl[1], 0.0088), (0.022, curl[2], 0.0078)):
            a += c
            p2 = p + (dd * math.cos(a) + n * math.sin(a)) * seg * l * k
            caps.append((p, p2, r * k, (r - 0.0007) * k))
            p = p2
    p = w + d * 0.022 * k + th * 0.024 * k + n * 0.004 * k
    t1 = (th * daumen[0] + d * daumen[1] + n * daumen[2]).normalized()
    p2 = p + t1 * 0.042 * k
    t2 = (t1 + d * 0.35 + n * 0.25 * daumen[2]).normalized()
    caps += [(p, p2, 0.0145 * k, 0.0115 * k), (p2, p2 + t2 * 0.034 * k, 0.0112 * k, 0.0085 * k)]
    J.setdefault("haut", []).append(blob(caps, m, voxel=0.0032, smooth=4))
    return w + d * 0.088 * k + n * 0.028 * k


def puppe(fn, haende=True, **kw):
    """Figur aus dem Baukasten, ohne deren einfache Hände. Danach hand() für beide Seiten aufrufen."""
    vorher = {o.name for o in bpy.data.objects}
    J = fn(**kw)
    neu = [o for o in bpy.data.objects if o.name not in vorher]
    J["teile"] = neu
    if haende:
        skin = mat(kw.get("skin", SKIN_PALE if fn is klara else SKIN), 0.55, bump=0.05, scale=90)
        best, bd = None, 1e9
        for o in neu:
            if o.name.startswith("blob") and o.data.materials and o.data.materials[0] == skin:
                dist = min((v.co - J["hand_l"]).length for v in o.data.vertices)
                if dist < bd:
                    best, bd = o, dist
        neu.remove(best)
        J["haut"] = [o for o in J["haut"] if o != best]
        bpy.data.objects.remove(best)
    return J


def vorab(fn, **kw):
    """Baut die Figur nur, um ihre Gelenkpunkte zu bekommen, und räumt sie wieder weg."""
    vorher = {o.name for o in bpy.data.objects}
    J = fn(**kw)
    for o in [o for o in bpy.data.objects if o.name not in vorher]:
        bpy.data.objects.remove(o)
    return J


def handy_am_ohr(J, s, k=1.0, glow=5.0):
    """Setzt ein Handy ans Ohr, Bildschirm zum Kopf. Gibt Mitte, Außenrichtung und Längsachse zurück."""
    sg = -1 if s == "l" else 1
    aus = J["hr"] * sg
    lang = (J["hu"] * 0.86 - J["hf"] * 0.42).normalized()
    c = J["head"] + aus * 0.086 * k + J["hf"] * 0.012 * k - J["hu"] * 0.012 * k
    h = handy((0, 0, 0), glow=glow)
    innen = -(aus - J["hf"] * 0.16).normalized()
    quer = innen.cross(lang).normalized()
    innen = lang.cross(quer).normalized()
    h.matrix_world = Matrix.Translation(c) @ Matrix((quer, innen, lang)).transposed().to_4x4()
    return c, aus, lang


def haaransatz(J, farbe, k=1.0):
    """Zieht bei Dutt und Zopf den Haaransatz bis über die Stirn, sonst wirkt der Kopf von vorn kahl."""
    B = Matrix((J["hr"], J["hf"], J["hu"])).transposed()
    c = J["head"] + (J["hf"] * -0.010 + J["hu"] * 0.071) * k
    blob([], mat(farbe, 0.62, bump=0.12, scale=140, var=0.12), voxel=0.006, smooth=4, ell=[(c, B @ Matrix.Diagonal((0.0785 * k, 0.0935 * k, 0.062 * k)))])


_PROF = np.array(((-0.10, 0.150, 0.104), (-0.05, 0.160, 0.110), (0.02, 0.158, 0.108), (0.12, 0.146, 0.098), (0.24, 0.152, 0.100), (0.35, 0.166, 0.106), (0.43, 0.160, 0.092), (0.475, 0.115, 0.072), (0.505, 0.066, 0.058)))


def kittel_neu(J, k=0.98, wind=(0, 0, 0), offen=0.35, laenge=0.60, weite=1.0, falten=1.0, innen=(0.36, 0.47, 0.56)):
    """Ersetzt Ausschnitt und Schoß des Kittels: offener Kragen, Knopfleiste, lange Bahnen, die im Wind wehen können.

    offen   halber Öffnungswinkel vorn am Saum in Radiant, wind verschiebt den Saum"""
    P, u, f, r = J["pelvis"], J["u"], J["f"], J["r"]
    for o in list(J["teile"]):  # Oberteil und Kittel aus dem Baukasten entfernen, beides wird hier neu gebaut
        mm = o.data.materials[0] if o.data and o.data.materials else None
        if mm is None:
            continue
        c = V(mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3])
        ro = mm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value
        if o.name.startswith("skirt") or (c - V(innen)).length < 0.01 or ((c - V(WHITE)).length < 0.01 and ro > 0.7):
            J["teile"].remove(o)
            bpy.data.objects.remove(o)
    # Stoff: weiß, im Ausschnitt und unter der offenen Knopfleiste der Pullover
    m = bpy.data.materials.new("kittel")
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8
    geo = N("ShaderNodeNewGeometry")
    sub = N("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    K(geo.outputs["Position"], sub.inputs[0])
    sub.inputs[1].default_value = P

    def dot(ax):
        d = N("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        K(sub.outputs[0], d.inputs[0])
        d.inputs[1].default_value = ax
        return d.outputs["Value"]

    def mr(v, a0, a1, b0, b1):
        x = N("ShaderNodeMapRange")
        for i, q in zip(("From Min", "From Max", "To Min", "To Max"), (a0 * k, a1 * k, b0 * k, b1 * k)):
            x.inputs[i].default_value = q
        K(v, x.inputs["Value"])
        return x.outputs[0]

    def ma(op, a_, b_):
        x = N("ShaderNodeMath")
        x.operation = op
        for i, q in enumerate((a_, b_)):
            if isinstance(q, (int, float)):
                x.inputs[i].default_value = q
            else:
                K(q, x.inputs[i])
        return x.outputs[0]

    h, vor = dot(u), dot(f)
    breit = ma("MAXIMUM", mr(h, 0.20, 0.47, 0.004, 0.066), mr(h, 0.04, -0.12, 0.004, 0.05))
    maske = ma("MULTIPLY", ma("LESS_THAN", ma("ABSOLUTE", dot(r), 0), breit), ma("MULTIPLY", ma("GREATER_THAN", vor, 0.02), ma("LESS_THAN", vor, 0.135 * k)))
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    K(maske, mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*WHITE, 1), (*innen, 1)
    K(mx.outputs[2], b.inputs["Base Color"])
    no, bp = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
    no.inputs["Scale"].default_value = 26
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.012
    K(no.outputs[0], bp.inputs["Height"])
    K(bp.outputs[0], b.inputs["Normal"])
    sh = {s: P + (u * 0.455 + r * 0.175 * sg) * k for s, sg in (("l", -1), ("r", 1))}
    caps = [(sh["l"], sh["r"], 0.055 * k, 0.055 * k)]
    for s in "lr":
        e_, w_ = J["elbow_" + s], J["hand_" + s]
        caps += [(sh[s], e_, 0.060 * k, 0.047 * k), (e_, w_ - (w_ - e_) * 0.08, 0.046 * k, 0.034 * k)]
    blob(caps, m, smooth=10, loft=[[(P + u * h_ * k, r * (w_ + 0.012) * k, f * (d_ + 0.012) * k) for h_, w_, d_ in [*_PROF, (0.54, 0.052, 0.050)]]])
    stoff = mat(WHITE, 0.8, bump=0.2, scale=50, var=0.05)

    def huelle(hh, lat, plus):
        w_, d_ = np.interp(hh, _PROF[:, 0], _PROF[:, 1]) + 0.012, np.interp(hh, _PROF[:, 0], _PROF[:, 2]) + 0.012
        return P + (u * hh + r * lat + f * (d_ * math.sqrt(max(1 - (lat / w_) ** 2, 0.02)) + plus)) * k

    for sg in (-1, 1):  # Revers
        vs, n = [], 12
        for i in range(n + 1):
            q = i / n
            hh = 0.19 + 0.31 * q
            inn = 0.004 + 0.060 * min(max((hh - 0.20) / 0.27, 0), 1)
            br = 0.055 * math.sin(math.pi * min(q * 1.15, 1) * 0.62) * (0.62 if 0.74 < q < 0.80 else 1)
            for j in range(4):
                vs.append(huelle(hh, sg * (inn + br * j / 3), 0.006 + 0.012 * math.sin(math.pi * j / 3 * 0.8)))
        o = _obj("revers", vs, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(n) for j in range(3)], stoff)
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.005
    kr = [J["neck"] + (r * math.cos(w) * 0.066 + f * (math.sin(w) * 0.062 + 0.006) - u * (0.012 + 0.03 * max(math.sin(w), 0))) * k for w in np.linspace(math.radians(35), math.radians(-215), 24)]
    path(kr, 0.0125 * k, stoff)
    for hh in (0.155, 0.085, 0.015):
        ball(huelle(hh, 0.012, 0.003), 0.0075 * k, mat((0.25, 0.26, 0.27), 0.3))
    # Schoß
    rows, seg = 16, 72
    vs = []
    W_ = V(wind)
    for i in range(rows + 1):
        t = i / rows
        gerade = (-u * (1 - min(t * 1.6, 1)) + V((0, 0, -1)) * min(t * 1.6, 1)).normalized()
        c = P + u * 0.10 * k + (-u * min(t, 0.25) * laenge + gerade * max(t - 0.25, 0) * laenge) * k + W_ * t ** 1.7
        wx = (0.163 + 0.018 * min(t * 3, 1) + 0.062 * weite * t ** 1.3) * k
        wy = (0.116 + 0.016 * min(t * 3, 1) + 0.070 * weite * t ** 1.3) * k
        gap = 0.03 + (offen - 0.03) * t ** 0.8
        for q in range(seg + 1):
            w = math.pi / 2 + gap + (2 * math.pi - 2 * gap) * q / seg
            rip = 1 + falten * (0.05 * t * math.sin(w * 8 + 0.6 * math.sin(i * 0.3)) + 0.03 * t * math.sin(w * 13 + 1.7 + i * 0.12))
            p = c + r * math.cos(w) * wx * rip + f * math.sin(w) * wy * rip
            if W_.length > 0.05:
                p += W_.normalized() * 0.035 * t * math.sin(w * 3 + t * 5) + V((0, 0, 0.03 * t * math.sin(w * 5 + 1)))
            vs.append(p)
    fs = [(i * (seg + 1) + q, i * (seg + 1) + q + 1, (i + 1) * (seg + 1) + q + 1, (i + 1) * (seg + 1) + q) for i in range(rows) for q in range(seg)]
    o = _obj("skirt", vs, fs, stoff)
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.006
    J["teile"].append(o)


# ---------------------------------------------------------------- Pflanzen
def _halm_mat(farben, durchlass=0.45):
    m = bpy.data.materials.new("halme")
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    at = N("ShaderNodeAttribute")
    at.attribute_name = "farbe"
    r = N("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    for i, c in enumerate(farben):
        p = i / (len(farben) - 1)
        e = el[0] if i == 0 else (el[-1] if i == len(farben) - 1 else el.new(p))
        e.position, e.color = p, (*c, 1)
    K(at.outputs["Fac"], r.inputs[0])
    K(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    t = N("ShaderNodeBsdfTranslucent")
    K(r.outputs[0], t.inputs["Color"])
    mx = N("ShaderNodeMixShader")
    mx.inputs[0].default_value = durchlass
    K(b.outputs[0], mx.inputs[1])
    K(t.outputs[0], mx.inputs[2])
    K(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def halme(x, y, z, hoehe, breite, material, neigung=0.3, aehre=False, wind=(0.0, 0.0)):
    """Viele Halme auf einmal. aehre=True: dünner Stiel, oben dick wie Getreide."""
    n = len(x)
    w = RNG.uniform(0, 2 * np.pi, n)
    a = RNG.uniform(0, 2 * np.pi, n)
    ne = np.abs(RNG.normal(0, neigung, n)) * hoehe
    dx, dy = np.cos(a) * ne + wind[0] * hoehe, np.sin(a) * ne + wind[1] * hoehe
    prof = ((0.0, 0.35), (0.72, 0.3), (0.80, 1.0), (0.93, 0.85), (1.0, 0.1)) if aehre else ((0.0, 1.0), (0.35, 0.9), (0.7, 0.6), (1.0, 0.04))
    co = np.zeros((n, len(prof), 2, 3), np.float32)
    for i, (t, b) in enumerate(prof):
        for j, sg in enumerate((-1, 1)):
            co[:, i, j, 0] = x + dx * t ** 2 + sg * np.cos(w) * breite * b / 2
            co[:, i, j, 1] = y + dy * t ** 2 + sg * np.sin(w) * breite * b / 2
            co[:, i, j, 2] = z + hoehe * t * (1 - 0.12 * t * (ne / np.maximum(hoehe, 1e-3)))
    m = len(prof) * 2
    base = (np.arange(n) * m)[:, None, None]
    q = np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(prof) - 1)])[None]
    farbe = np.clip(np.repeat(RNG.normal(0.5, 0.2, n), m) + np.tile(np.repeat([p[0] for p in prof], 2), n) * 0.25 - 0.1, 0, 1)
    return netz("halme", co.reshape(-1, 3), (base + q).reshape(-1, 4), material, {"farbe": farbe})


def tanne(h=9.0, material=None, stufen=26, seed=1):
    """Tannenbaum mit hängenden Zweigen, steht bei (0,0,0). Mit kopie() vervielfältigen."""
    g = np.random.default_rng(seed)
    co, fs = [], []
    for i in range(stufen):
        t = 0.10 + 0.9 * i / stufen
        r = h * 0.21 * (1.03 - t) ** 0.85
        na = max(int(15 * (1.1 - t)), 5) + 3
        for j in range(na):
            a = 2 * np.pi * (j + g.uniform(-0.4, 0.4)) / na + i * 0.6
            l = r * g.uniform(0.7, 1.12)
            zz = h * t + g.uniform(-0.12, 0.12)
            d = np.array([np.cos(a), np.sin(a), 0.0])
            s = np.array([-np.sin(a), np.cos(a), 0.0])
            nt = 6
            for u in range(nt):  # Fächer aus Zweigen am Ast entlang
                f0 = 0.12 + 0.85 * u / nt
                p = d * l * f0 + np.array([0, 0, zz - l * 0.42 * f0 ** 1.4])
                for sg in (-1, 1):
                    ln = l * 0.42 * (1.15 - f0) + 0.10
                    e = p + (d * 0.75 + s * sg * 0.75) * ln + np.array([0, 0, -ln * 0.38])
                    b = (d * 0.5 - s * sg * 0.5) * ln * 0.34
                    k = len(co)
                    co += [p - b, p + b, e + b * 0.2, e - b * 0.2]
                    fs.append((k, k + 1, k + 2, k + 3))
    k0 = len(co)
    for zz, r in ((0, h * 0.016), (h, h * 0.003)):
        co += [np.array([np.cos(a) * r, np.sin(a) * r, zz]) for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
    fs += [(k0 + i, k0 + (i + 1) % 8, k0 + 8 + (i + 1) % 8, k0 + 8 + i) for i in range(8)]
    return netz("tanne", np.array(co), np.array(fs), material or mat((0.014, 0.032, 0.018), 0.85, var=0.5, scale=3), smooth=False)


def laubbaum(h=7.0, material=None, seed=3, n=9000):
    """Laubbaum mit runder Krone aus vielen kleinen Blättern, steht bei (0,0,0)."""
    g = np.random.default_rng(seed)
    kugeln = [(np.array([0, 0, h * 0.62]), h * 0.25)] + [(np.array([math.cos(a) * h * 0.19, math.sin(a) * h * 0.19, h * z]), h * r) for a, z, r in zip(g.uniform(0, 6.28, 9), g.uniform(0.34, 0.86, 9), g.uniform(0.12, 0.20, 9))]
    wahl = g.integers(0, len(kugeln), n)
    c = np.array([k[0] for k in kugeln])[wahl]
    r = np.array([k[1] for k in kugeln])[wahl]
    d = g.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    p = c + d * (r * g.uniform(0.75, 1.06, n))[:, None]
    a, b = g.normal(size=(n, 3)), g.normal(size=(n, 3))
    a /= np.linalg.norm(a, axis=1)[:, None]
    b -= a * (a * b).sum(1)[:, None]
    b /= np.linalg.norm(b, axis=1)[:, None]
    s = h * 0.016
    co = np.stack([p - a * s, p + b * s * 0.6, p + a * s, p - b * s * 0.6], 1).reshape(-1, 3)
    o = netz("laub", co, np.arange(n * 4).reshape(-1, 4), material or _halm_mat([(0.03, 0.05, 0.012), (0.09, 0.10, 0.02)], 0.4), {"farbe": np.repeat(g.uniform(0, 1, n), 4)}, smooth=False)
    caps = [((0, 0, -0.2), (0, 0, h * 0.5), h * 0.028, h * 0.018)]
    for k in kugeln[1:7]:
        caps.append(((0, 0, h * 0.38), tuple(k[0]), h * 0.012, h * 0.005))
    st = blob(caps, mat((0.05, 0.035, 0.022), 0.95, bump=0.8, scale=8), voxel=0)
    return o, st


def tuete(griff, unten=0.44, color=(0.74, 0.72, 0.62), yaw=0, inhalt=None):
    """Volle Einkaufstüte, die an einem Griff hängt. inhalt: 'toast' oder 'kakao' schaut oben heraus."""
    g, z1 = V(griff), griff[2] - 0.20
    q = Matrix.Rotation(math.radians(yaw), 3, "Z")
    m = mat(color, 0.45, bump=0.6, scale=18)
    ringe = []
    for t, a, b in ((0, 0.085, 0.055), (0.06, 0.115, 0.078), (0.35, 0.128, 0.088), (0.7, 0.122, 0.072), (0.92, 0.120, 0.050), (1.0, 0.124, 0.042)):
        z = unten + (z1 - unten) * t
        ringe.append((V((g.x, g.y, z)), q @ V((0, a, 0)), q @ V((b, 0, 0))))
    vs, fs = kit._loft(ringe, seg=40)
    vs = [v + (v - V((g.x, g.y, v.z))) * (0.06 * math.sin(v.z * 55 + i * 0.8) + 0.05 * math.sin(i * 2.4 + v.z * 21)) for i, v in enumerate(vs)]
    _obj("tuete", vs, fs[:-1], m)
    for sx in (-1, 1):
        path([V((g.x, g.y, z1)) + q @ V((sx * 0.032, -0.07, -0.01)), V((g.x, g.y, z1)) + q @ V((sx * 0.02, -0.04, 0.10)), g + V((0, 0, 0.012)), V((g.x, g.y, z1)) + q @ V((sx * 0.02, 0.04, 0.10)), V((g.x, g.y, z1)) + q @ V((sx * 0.032, 0.07, -0.01))], 0.0055, m)
    if inhalt == "toast":
        box(V((g.x, g.y, z1 + 0.015)) + q @ V((0, 0.02, 0)), (0.075, 0.09, 0.16), mat((0.55, 0.30, 0.10), 0.7, var=0.2, scale=30), (0, 6, yaw), bevel=0.02)
    if inhalt == "kakao":
        box(V((g.x, g.y, z1 + 0.02)) + q @ V((0, -0.02, 0)), (0.06, 0.075, 0.15), mat((0.28, 0.10, 0.04), 0.5), (5, 0, yaw), bevel=0.004)
        box(V((g.x, g.y, z1 + 0.0)) + q @ V((0, 0.055, 0)), (0.06, 0.06, 0.15), mat((0.75, 0.72, 0.66), 0.5), (-6, 0, yaw), bevel=0.004)


# ---------------------------------------------------------------- Feldweg
_WY = np.array([-40, -24, -10, 0, 10, 22, 36, 50, 65, 80, 95], float)
_WX = np.array([-28, -17, -7.0, 0, 6.2, 10.6, 11.2, 7.5, 1.5, -2.0, -3.5], float)
HAUS = (-7.0, 86.0)


def weg_x(y):
    """Mittellinie des Wegs, weich durch die Stützpunkte."""
    y = np.asarray(y, float)
    t = np.gradient(_WX, _WY)
    i = np.clip(np.searchsorted(_WY, y) - 1, 0, len(_WY) - 2)
    h = _WY[i + 1] - _WY[i]
    u = (y - _WY[i]) / h
    return (2 * u**3 - 3 * u**2 + 1) * _WX[i] + (u**3 - 2 * u**2 + u) * h * t[i] + (-2 * u**3 + 3 * u**2) * _WX[i + 1] + (u**3 - u**2) * h * t[i + 1]


_LY = np.linspace(-39, 94, 900)
_LX = weg_x(_LY)
_TX, _TY = np.gradient(_LX, _LY), np.ones_like(_LY)
_TL = np.hypot(_TX, _TY)


def abstand(x, y):
    """Seitlicher Abstand vom Weg, rechts positiv (Blick zum Haus)."""
    x, y = np.atleast_1d(np.asarray(x, np.float32)).ravel(), np.atleast_1d(np.asarray(y, np.float32)).ravel()
    out = np.empty(len(x), np.float32)
    for a in range(0, len(x), 20000):
        dx, dy = x[a:a + 20000, None] - _LX[None].astype(np.float32), y[a:a + 20000, None] - _LY[None].astype(np.float32)
        i = np.argmin(dx * dx + dy * dy, 1)
        k = np.arange(len(i))
        out[a:a + 20000] = (dx[k, i] * (_TY / _TL)[i] - dy[k, i] * (_TX / _TL)[i])
    return out


def _wellen(x, y):
    return 0.5 * np.sin(x * 0.055 + 1.3) * np.cos(y * 0.043) + 0.35 * np.sin(x * 0.021 - y * 0.032 + 0.6)


def gelaende(x, y, s=None):
    """Höhe des Bodens."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    s = abstand(x, y).reshape(x.shape) if s is None else s
    fern = np.clip((np.hypot(x, y) - 14) / 40, 0, 1)
    fern = fern * fern * (3 - 2 * fern)
    z = fern * _wellen(x, y) * 1.3
    t = np.clip((y - 12) / 75, 0, 1)
    z = z + 2.6 * t * t * (3 - 2 * t)
    z = z - 0.028 * np.exp(-((np.abs(s) - 0.68) / 0.30) ** 2) + 0.015 * np.exp(-(s / 0.3) ** 2)
    z = z + 0.06 * np.clip((np.abs(s) - 1.35) / 1.2, 0, 1)
    z = z + 0.005 * np.sin(x * 5.1 + y * 2.3) * np.sin(y * 4.3 - x * 1.7)
    return z


def bz(x, y):
    """Bodenhöhe an einem Punkt, für Füße und Räder."""
    return float(gelaende(np.array([x]), np.array([y]))[0])


def haus(pos, yaw=0, licht=True):
    p = lokal(pos, yaw)
    w = mat((0.50, 0.46, 0.38), 0.9, bump=0.2, var=0.1, scale=3)
    d = mat((0.16, 0.06, 0.04), 0.8, bump=0.6, scale=6, var=0.3)
    box(p(0, 0, 1.4), (9, 7, 3.4), w, (0, 0, yaw))
    vs = [p(x, y, z) for x in (-4.9, 4.9) for y, z in ((-4.0, 2.75), (0, 6.3), (4.0, 2.75), (4.0, 2.95), (0, 6.55), (-4.0, 2.95))]
    _obj("dach", vs, [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6), (0, 6, 7, 1), (1, 7, 8, 2), (3, 9, 10, 4), (4, 10, 11, 5), (0, 5, 11, 6), (2, 8, 9, 3)], d, smooth=False)
    _obj("giebel", [p(x, y, z) for x in (-4.5, 4.5) for y, z in ((-3.5, 3.0), (3.5, 3.0), (0, 6.1))], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], w, smooth=False)
    box(p(2.2, 0.6, 6.7), (0.6, 0.6, 1.5), d, (0, 0, yaw))
    rahm = mat((0.55, 0.55, 0.5), 0.6)
    for x, an in ((-3.0, True), (-1.2, False), (2.9, licht)):
        hell = licht and an
        box(p(x, -3.52, 1.75), (1.25, 0.06, 1.25), mat((1.0, 0.60, 0.26), emit=9.0) if hell else mat((0.02, 0.025, 0.035), 0.1), (0, 0, yaw))
        for dx in (-0.62, 0, 0.62):
            box(p(x + dx, -3.56, 1.75), (0.08, 0.06, 1.35), rahm, (0, 0, yaw))
        for dz in (-0.64, 0.64):
            box(p(x, -3.56, 1.75 + dz), (1.35, 0.06, 0.08), rahm, (0, 0, yaw))
    box(p(0.9, -3.53, 1.1), (1.0, 0.06, 2.1), mat((0.10, 0.05, 0.03), 0.6), (0, 0, yaw))
    if licht:
        ball(p(0.9, -3.75, 2.45), 0.13, mat((1.0, 0.72, 0.4), emit=40))
        point(p(0.9, -4.1, 2.4), 260, WARM, 0.15)


def zaun(y0, y1, seite=2.6, schritt=2.7):
    """Weidezaun am linken oder rechten Wegrand."""
    m = mat((0.17, 0.13, 0.09), 0.95, bump=0.8, scale=14, var=0.3)
    dr = mat((0.25, 0.25, 0.25), 0.4, 0.8)
    ys, vor = np.arange(y0, y1, schritt), None
    for i, y in enumerate(ys):
        x = float(weg_x(y))
        k = int(np.argmin(np.abs(_LY - y)))
        px, py = x + seite * _TY[k] / _TL[k], y - seite * _TX[k] / _TL[k]
        z = bz(px, py)
        ne = V((random.uniform(-0.05, 0.05), random.uniform(-0.05, 0.05), 0))
        t = V((px, py, z + 1.05)) + ne
        tube((px, py, z - 0.1), t, 0.045, m, 0.04)
        pkt = [V((px, py, z + h)) + ne * (h / 1.05) for h in (0.45, 0.92)]
        if vor:
            for a, b in zip(vor, pkt):
                path([a.lerp(b, u / 6) - V((0, 0, 0.05 * math.sin(math.pi * u / 6))) for u in range(7)], 0.004, dr)
        vor = pkt


def feldweg(kamera_ort, blick, nacht=False, dichte=1.0, winkel=36, frei=0.0):
    """Baut den ganzen Ort. Gras wird nur im Blickfeld gestreut, nah dichter als fern.
    frei: so viele Meter um die Kamera steht kein Getreide."""
    # Boden: nah fein, fern grob
    n = 620
    u = np.linspace(-1, 1, n)
    ach = 16 * u + 170 * np.sign(u) * np.abs(u) ** 4
    X, Y = np.meshgrid(ach, ach + 8, indexing="ij")
    S = abstand(X.ravel(), Y.ravel()).reshape(X.shape)
    Z = gelaende(X, Y, S)
    aussen = (Y > 93.5) | (Y < -38.5)
    S = np.where(aussen, 50, S)
    idx = np.arange(n * n).reshape(n, n)
    q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    a = np.abs(S)
    erde = np.clip((1.55 - a) / 0.45, 0, 1) * np.clip(0.25 + (a - 0.18) / 0.25, 0.25, 1)
    korn = np.clip((S - 3.4) / 0.6, 0, 1)
    m = bpy.data.materials.new("feld")
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = N("ShaderNodeTexCoord")

    def noise(scale, detail=6):
        t = N("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        K(tc.outputs["Object"], t.inputs["Vector"])
        return t.outputs["Fac"]

    def ramp(f, c0, c1, p0=0.3, p1=0.7):
        r = N("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = p0, (*c0, 1)
        r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = p1, (*c1, 1)
        K(f, r.inputs[0])
        return r.outputs[0]

    def misch(f, a_, b_):
        x = N("ShaderNodeMix")
        x.data_type = "RGBA"
        K(f, x.inputs[0])
        K(a_, x.inputs[6])
        K(b_, x.inputs[7])
        return x.outputs[2]

    def att(name):
        t = N("ShaderNodeAttribute")
        t.attribute_name = name
        return t.outputs["Fac"]

    weg = ramp(noise(9), (0.15, 0.10, 0.06), (0.36, 0.26, 0.16))
    wiese = ramp(noise(0.9), (0.07, 0.085, 0.022), (0.17, 0.16, 0.05))
    feld = ramp(noise(0.6), (0.30, 0.20, 0.07), (0.44, 0.31, 0.12))
    K(misch(att("erde"), misch(att("korn"), wiese, feld), weg), b.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.45, 0.02
    K(noise(22, 9), bp.inputs["Height"])
    K(bp.outputs[0], b.inputs["Normal"])
    netz("boden", np.stack([X, Y, Z], -1).reshape(-1, 3), q, m, {"erde": erde.ravel(), "korn": korn.ravel()})

    # Halme im Blickfeld
    k, r0 = V(kamera_ort), V(blick) - V(kamera_ort)
    haupt = math.atan2(r0.y, r0.x)
    gm = _halm_mat([(0.035, 0.05, 0.012), (0.10, 0.12, 0.03), (0.30, 0.25, 0.09)])
    am = _halm_mat([(0.24, 0.15, 0.045), (0.42, 0.29, 0.10), (0.60, 0.45, 0.19)])

    def streu(menge, rmin, rmax, potenz):
        r = rmin + (rmax - rmin) * RNG.uniform(0, 1, menge) ** potenz
        w = haupt + RNG.uniform(-1, 1, menge) * math.radians(winkel)
        x, y = k.x + np.cos(w) * r, k.y + np.sin(w) * r
        ok = (y < 93) & (y > -38)
        x, y, r = x[ok], y[ok], r[ok]
        return x, y, r, abstand(x, y)

    x, y, r, s = streu(int(420000 * dichte), 0.5, 55, 2.0)
    a = np.abs(s)
    p = np.where(a < 0.34, 0.5, np.where(a < 1.15, 0.015, np.clip((a - 1.15) / 0.5, 0, 1)))
    ok = (RNG.uniform(0, 1, len(x)) < p) & (s < 3.9)
    x, y, r, s, a = x[ok], y[ok], r[ok], s[ok], a[ok]
    fleck = 0.75 + 0.5 * np.sin(x * 0.9 + 1.7 * np.sin(y * 0.6)) * np.sin(y * 0.8)
    h = np.where(a < 1.15, RNG.uniform(0.03, 0.10, len(x)), RNG.uniform(0.10, 0.34, len(x)) * np.clip(fleck, 0.35, 1.3) * np.clip((a - 0.9) / 0.9, 0.35, 1))
    h = h * np.where((s < 0) & (s > -3.2) & (r < 13), 0.5, 1.0)
    halme(x, y, gelaende(x, y, s) - 0.01, h, 0.006 + 0.0016 * r, gm, 0.35)
    x, y, r, s = streu(int(420000 * dichte), 1.0, 75, 1.7)
    ok = (s > 3.4) & (r > frei + 0.5 * np.sin(x * 2.1))
    x, y, r, s = x[ok], y[ok], r[ok], s[ok]
    halme(x, y, gelaende(x, y, s) - 0.02, RNG.uniform(0.62, 0.86, len(x)), 0.011 + 0.0014 * r, am, 0.12, aehre=True, wind=(0.08, -0.04))
    # hohe trockene Gräser am Wegrand
    x, y, r, s = streu(int(26000 * dichte), 0.8, 40, 1.8)
    ok = ((s < -1.7) & (s > -4.5) | (s > 1.9) & (s < 3.3)) & (r > frei * 0.9)
    x, y, r, s = x[ok], y[ok], r[ok], s[ok]
    hoch = np.where((s < 0) & (r < 14), 0.45, 1.0)  # links am Weg niedrig, damit die Abendsonne auf den Weg fällt
    ok = RNG.uniform(0, 1, len(x)) < np.where(hoch < 1, 0.35, 1)
    x, y, r, s, hoch = x[ok], y[ok], r[ok], s[ok], hoch[ok]
    halme(x, y, gelaende(x, y, s), RNG.uniform(0.35, 0.72, len(x)) * hoch, 0.007 + 0.0012 * r, am, 0.2, aehre=True, wind=(0.08, -0.04))

    zaun(-8, 60, seite=-2.7)
    haus((HAUS[0], HAUS[1], bz(HAUS[0], HAUS[1]) - 0.1), yaw=6, licht=nacht)
    # Bäume: einer allein links, dann Hecken und Waldrand
    lb, st = laubbaum(7.5)
    for o in (lb, st):
        o.location = (-17, 47, bz(-17, 47))
    for px, py, sc, rz in ((-17.5, 92, 1.1, 1), (6.5, 97, 1.25, 2), (14, 99, 0.95, 3), (-26, 96, 1.3, 4), (30, 78, 0.9, 5)):
        for o in (lb, st):
            kopie(o, (px, py, bz(px, py)), sc, rz)
    g = np.random.default_rng(4)
    for i in range(230):
        w = math.radians(28 + 124 * i / 230 + g.uniform(-0.5, 0.5))
        rr = g.uniform(148, 175)
        px, py, sc = math.cos(w) * rr, math.sin(w) * rr, g.uniform(0.9, 1.5) * (1 + 0.25 * math.sin(i * 0.13))
        kopie(lb, (px, py, bz(px, py) - 2.3 * sc), sc, g.uniform(0, 6))
    for i in range(26):  # niedrige Hecke am Feldrand
        px, py, sc = -44 + i * 3.4 + g.uniform(-1, 1), 100 + g.uniform(-2, 2), g.uniform(0.35, 0.6)
        kopie(lb, (px, py, bz(px, py) - 2.2 * sc), sc, g.uniform(0, 6))


# ---------------------------------------------------------------- Hof am Waldrand
def nasser_kies(color=(0.055, 0.055, 0.058)):
    m = bpy.data.materials.new("hof")
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc = N("ShaderNodeTexCoord")
    gr = N("ShaderNodeTexNoise")
    gr.inputs["Scale"].default_value, gr.inputs["Detail"].default_value = 0.55, 4
    fe = N("ShaderNodeTexNoise")
    fe.inputs["Scale"].default_value, fe.inputs["Detail"].default_value = 55, 4
    K(tc.outputs["Object"], gr.inputs["Vector"])
    K(tc.outputs["Object"], fe.inputs["Vector"])
    nass = N("ShaderNodeMapRange")
    nass.inputs["From Min"].default_value, nass.inputs["From Max"].default_value = 0.50, 0.57
    K(gr.outputs["Fac"], nass.inputs["Value"])
    ro = N("ShaderNodeMapRange")
    ro.inputs["To Min"].default_value, ro.inputs["To Max"].default_value = 0.72, 0.06
    K(nass.outputs[0], ro.inputs["Value"])
    K(ro.outputs[0], b.inputs["Roughness"])
    fa = N("ShaderNodeValToRGB")
    fa.color_ramp.elements[0].position, fa.color_ramp.elements[0].color = 0.3, (*[c * 0.5 for c in color], 1)
    fa.color_ramp.elements[1].position, fa.color_ramp.elements[1].color = 0.7, (*[c * 1.7 for c in color], 1)
    K(fe.outputs["Fac"], fa.inputs[0])
    K(fa.outputs[0], b.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Distance"].default_value = 0.012
    st = N("ShaderNodeMapRange")
    st.inputs["To Min"].default_value, st.inputs["To Max"].default_value = 0.8, 0.02
    K(nass.outputs[0], st.inputs["Value"])
    K(st.outputs[0], bp.inputs["Strength"])
    K(fe.outputs["Fac"], bp.inputs["Height"])
    K(bp.outputs[0], b.inputs["Normal"])
    return m


def hof(ausfahrt=2.0):
    """Hof: Kies mit Pfützen, Wald ab y=13, Ausfahrt durch den Wald bei x=ausfahrt, flaches Gebäude links."""
    box((0, 20, -0.05), (80, 90, 0.1), nasser_kies())
    # flaches Gebäude mit Tür und Lampe
    w = mat((0.30, 0.31, 0.32), 0.9, bump=0.2, var=0.12, scale=2)
    g0 = 1.3
    box((-11.5 + g0, 12.0, 1.5), (11, 5, 3.0), w)
    box((-11.5 + g0, 12.0, 3.08), (11.5, 5.5, 0.18), mat((0.04, 0.042, 0.045), 0.7))
    for x in (-13.7, -11.3, -8.9):
        box((x, 9.47, 1.8), (1.5, 0.06, 0.8), mat((0.015, 0.02, 0.025), 0.08))
        box((x, 9.45, 1.37), (1.6, 0.1, 0.06), w)
    box((-6.3, 9.47, 1.08), (1.0, 0.06, 2.12), mat((0.10, 0.12, 0.13), 0.5))
    box((-6.3, 9.36, 2.45), (0.34, 0.24, 0.10), mat((0.05, 0.05, 0.05), 0.5))
    box((-6.3, 9.36, 2.39), (0.28, 0.18, 0.02), mat((0.75, 0.95, 1.0), emit=26))
    spot((-6.3, 9.2, 2.36), (-6.3, 8.7, 0), 160, (0.6, 0.9, 1.0), angle=120, blend=0.8, r=0.08)
    # Wald
    arten = [tanne(9.5, seed=s) for s in (1, 2, 3)]
    for o in arten:
        o.location = (0, -200, 0)
    g = np.random.default_rng(8)
    for reihe, y0 in enumerate((13.5, 16.5, 20.5, 25, 31)):
        for x in np.arange(-34, 36, 2.0):
            px, py = x + g.uniform(-0.7, 0.7), y0 + g.uniform(-1.1, 1.1)
            if abs(px - ausfahrt) < 3.0 + 0.02 * py or (px < -3.6 and py < 15.6):
                continue
            kopie(arten[g.integers(0, 3)], (px, py, -0.1), g.uniform(0.75, 1.3), g.uniform(0, 6.28))
    for x in np.arange(-16, 30, 1.7):  # schließt die Lücke hinter der Ausfahrt
        kopie(arten[g.integers(0, 3)], (x + g.uniform(-0.6, 0.6), 46 + g.uniform(-2, 2) + 0.02 * x * x, -0.1), g.uniform(0.9, 1.3), g.uniform(0, 6.28))
    # Gras und Laub am Rand
    n = 60000
    x, y = g.uniform(-22, 24, n), g.uniform(11.2, 17, n)
    ok = (np.abs(x - ausfahrt) > 2.3 + 0.3 * np.sin(y * 2)) & ~((x < -4.4) & (y < 15))
    x, y = x[ok], y[ok]
    halme(x, y, np.zeros(len(x)), g.uniform(0.12, 0.5, len(x)) * np.clip((y - 11.0) / 1.5, 0.2, 1), np.full(len(x), 0.022), _halm_mat([(0.02, 0.035, 0.015), (0.05, 0.07, 0.03), (0.13, 0.12, 0.06)]), 0.3)


def bus_seite(pos, yaw):
    """Ergänzt am offenen Kleinbus aus dem Baukasten Beifahrerfenster, Türrahmen und Dachkante."""
    p = lokal(pos, yaw)
    weiss, gl, dk = mat((0.72, 0.74, 0.74), 0.28), mat((0.01, 0.012, 0.016), 0.06), mat((0.012, 0.012, 0.013), 0.7)
    sx = lambda z, d=0.0: 0.955 - 0.10 * (z - 1.12) / 0.72 + d
    def tafel(pkt, d, m):
        n = len(pkt)
        _obj("tafel", [p(sx(z, d), y, z) for y, z in pkt] + [p(sx(z, d - 0.03), y, z) for y, z in pkt], [tuple(range(n)), tuple(reversed(range(n, 2 * n))), *[(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]], m, smooth=False)
    tafel([(0.46, 1.10), (1.98, 1.10), (1.27, 1.86), (0.95, 1.96), (0.46, 1.96)], 0.0, weiss)
    tafel([(0.98, 1.20), (1.74, 1.20), (1.22, 1.76), (0.98, 1.80)], 0.012, gl)
    tafel([(0.62, 0.42), (0.625, 0.42), (0.625, 1.9), (0.62, 1.9)], 0.012, dk)
    tafel([(1.52, 0.42), (1.525, 0.42), (1.525, 1.2), (1.52, 1.2)], 0.012, dk)
    box(p(0.985, 0.74, 1.06), (0.02, 0.14, 0.03), dk, (0, 0, yaw))
    box(p(0.86, -0.15, 1.90), (0.07, 1.25, 0.10), weiss, (0, 0, yaw))
    box(p(0.95, -0.15, 0.40), (0.05, 1.25, 0.05), mat(STEEL, 0.3, 1), (0, 0, yaw))
    for z in (1.02, 0.42):
        box(p(0.965, -1.4, z), (0.015, 2.0, 0.02), dk, (0, 0, yaw))


def auto_lichter(pos, yaw, vorn=0.0, hinten=0.0, kegel=0.0, farbe=(1.0, 0.86, 0.66)):
    p = lokal(pos, yaw)
    for sx in (-1, 1):
        hell = mat(farbe, 0.1, emit=vorn) if vorn else mat((0.5, 0.52, 0.55), 0.08)
        ball(p(sx * 0.62, 1.96, 0.66), 0.12, hell, (1.25, 0.45, 0.62), (0, 0, yaw))
        box(p(sx * 0.66, -2.03, 0.72), (0.34, 0.05, 0.13), mat((0.8, 0.01, 0.01), 0.2, emit=hinten) if hinten else mat((0.22, 0.01, 0.01), 0.15), (0, 0, yaw))
        if kegel:
            spot(p(sx * 0.62, 2.12, 0.68), p(sx * 0.62, 8, 0.75), kegel, farbe, angle=64, blend=0.8, r=0.08)
    box(p(0, 2.02, 0.45), (1.0, 0.05, 0.14), mat((0.01, 0.01, 0.01), 0.4), (0, 0, yaw))
    box(p(0, 2.06, 0.38), (0.5, 0.02, 0.11), mat((0.7, 0.7, 0.68), 0.5), (0, 0, yaw))


def bus_scheinwerfer(pos, yaw, kraft=500, farbe=(1.0, 0.90, 0.74), winkel=80):
    """Lichtkegel zu kleinbus(scheinwerfer=...)."""
    p = lokal(pos, yaw)
    for sx in (-1, 1):
        spot(p(sx * 0.72, 2.56, 0.85), p(sx * 0.80, 8, 0.80), kraft, farbe, angle=winkel, blend=0.7, r=0.07)


def fahrrad_liegend(pos, yaw=0, kipp=84, **kw):
    """Umgefallenes Fahrrad ohne Tüten. yaw ist die Fahrtrichtung, kipp > 0 fällt auf die rechte Seite."""
    vor = set(bpy.data.objects)
    fahrrad((0, 0, 0), 0, **{**dict(tueten=False), **kw})
    bpy.context.view_layer.update()
    M = Matrix.Translation(V(pos)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(kipp), 4, "Y")
    for o in [o for o in bpy.data.objects if o not in vor]:
        o.matrix_world = M @ o.matrix_world


def pistole_in_hand(ziel, richtung, quer, abstand=0.0, k=1.0):
    """Handgelenk, damit die Mündung einer Pistole genau an ziel sitzt. quer: Richtung der Handfläche. Danach hand() und pistole()."""
    d, n = V(richtung).normalized(), V(quer).normalized()
    r_ = d.cross(V((0, 0, 1))).normalized()
    u = r_.cross(d).normalized()
    return V(ziel) - d * (0.148 + abstand) - u * 0.062 - d * 0.088 * k - n * 0.028 * k


def kieselsteine(x0, x1, y0, y1, n=26000, gross=(0.008, 0.022), farbe=(0.10, 0.10, 0.105), seed=5):
    """Streut einzelne Kiesel auf den Boden, damit der Hof im Vordergrund nach Kies aussieht."""
    g = np.random.default_rng(seed)
    wuerfel = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float) / math.sqrt(3)
    fl = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    s = g.uniform(gross[0], gross[1], n) * g.uniform(0.5, 1.0, n)
    form = wuerfel[None] * g.uniform(0.6, 1.4, (n, 8, 1)) * g.uniform(0.7, 1.3, (n, 1, 3)) * s[:, None, None]
    w = g.uniform(0, 6.28, n)
    co = np.empty((n, 8, 3))
    co[..., 0] = form[..., 0] * np.cos(w)[:, None] - form[..., 1] * np.sin(w)[:, None] + g.uniform(x0, x1, n)[:, None]
    co[..., 1] = form[..., 0] * np.sin(w)[:, None] + form[..., 1] * np.cos(w)[:, None] + g.uniform(y0, y1, n)[:, None]
    co[..., 2] = form[..., 2] * 0.7 + s[:, None] * 0.25
    m = bpy.data.materials.new("kiesel")
    m.use_nodes = True
    nt = m.node_tree
    at, r = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeValToRGB")
    at.attribute_name = "farbe"
    r.color_ramp.elements[0].color = (*[c * 0.4 for c in farbe], 1)
    r.color_ramp.elements[1].color = (*[c * 2.2 for c in farbe], 1)
    nt.links.new(at.outputs["Fac"], r.inputs[0])
    nt.links.new(r.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
    return netz("kiesel", co.reshape(-1, 3), (np.arange(n)[:, None, None] * 8 + fl[None]).reshape(-1, 4), m, {"farbe": np.repeat(g.uniform(0, 1, n) ** 1.6, 8)})


# ---------------------------------------------------------------- Auto und Kleinbus von innen
def _profil(pkt, dicke, material, M):
    """Platte aus einem Umriss in der Ebene x/y, Dicke nach +z, durch M in die Welt gebracht."""
    n = len(pkt)
    vs = [M @ V((x, y, z)) for z in (0, dicke) for x, y in pkt]
    return _obj("platte", vs, [tuple(reversed(range(n))), tuple(range(n, 2 * n)), *[(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]], material, smooth=False)


def tropfen(ecken, n=420, gross=(0.0025, 0.0075), laeufer=26, seed=4, aussen=None):
    """Regentropfen auf einer Scheibe. ecken: vier Punkte (unten links, unten rechts, oben rechts, oben links), aussen: Seite, auf der sie sitzen."""
    g = np.random.default_rng(seed)
    a, b, c, d = [V(e) for e in ecken]
    nn = (b - a).cross(d - a).normalized()
    if aussen is not None and nn.dot(V(aussen)) < 0:
        nn = -nn
    hoch = ((d + c) - (a + b)).normalized()
    quer = hoch.cross(nn).normalized()
    m = mat((0.97, 0.99, 1.0), 0.0, trans=1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    formen = []
    for k in range(5):  # flache, etwas unregelmäßige Kuppeln
        vs, fs, seg, ringe = [V((0, 0, 0.42))], [], 14, 5
        ph = g.uniform(0, 6.28, 3)
        for i in range(1, ringe + 1):
            t = i / ringe
            for q in range(seg):
                w = 2 * math.pi * q / seg
                r = t * (1 + 0.16 * math.sin(2 * w + ph[0]) + 0.10 * math.sin(3 * w + ph[1]))
                vs.append(V((math.cos(w) * r, math.sin(w) * r * 1.12, 0.42 * (1 - t ** 2.6))))
        fs += [(0, 1 + q, 1 + (q + 1) % seg) for q in range(seg)]
        fs += [(1 + (i - 1) * seg + q, 1 + i * seg + q, 1 + i * seg + (q + 1) % seg, 1 + (i - 1) * seg + (q + 1) % seg) for i in range(1, ringe) for q in range(seg)]
        fs.append(tuple(reversed(range(1 + (ringe - 1) * seg, 1 + ringe * seg))))
        o = _obj("tropfen", vs, fs, m)
        o.location = (0, 0, -50)
        formen.append(o)
    B = Matrix((quer, hoch, nn)).transposed()

    def setze(u, v, r, lang=1.0):
        p = a.lerp(b, u).lerp(d.lerp(c, u), v)
        o = bpy.data.objects.new("tropfen", formen[g.integers(0, 5)].data)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Translation(p + nn * 0.0006) @ (B @ Matrix.Diagonal((r, r * lang, r))).to_4x4()
        o.visible_shadow = False

    for _ in range(n):
        setze(g.uniform(0, 1), g.uniform(0, 1), gross[0] + (gross[1] - gross[0]) * g.uniform(0, 1) ** 2.2, g.uniform(1.0, 1.35))
    for _ in range(laeufer):  # Tropfen, die nach unten laufen und eine Spur ziehen
        u, v, l = g.uniform(0.02, 0.98), g.uniform(0.15, 0.85), g.uniform(0.08, 0.30)
        setze(u, v, gross[1] * 1.05, 1.5)
        k = int(l / 0.022)
        for i in range(1, k):
            setze(u + 0.004 * math.sin(i * 0.9 + u * 40), min(v + i * 0.022, 1), gross[1] * g.uniform(0.22, 0.42), g.uniform(1.2, 2.2))


def lenkrad(center, neigung=28, r=0.19, material=None):
    """Lenkrad, die Fläche schaut zum Fahrer (nach -Y) und neigt sich nach vorn. Gibt die Matrix zurück (z zum Fahrer)."""
    m = material or mat((0.012, 0.012, 0.013), 0.5)
    n = V((0, -math.cos(math.radians(neigung)), math.sin(math.radians(neigung))))
    x = V((1, 0, 0))
    y = n.cross(x).normalized()
    M = Matrix.Translation(V(center)) @ Matrix((x, y, n)).transposed().to_4x4()
    path([M @ V((math.cos(2 * math.pi * i / 48) * r, math.sin(2 * math.pi * i / 48) * r, 0)) for i in range(49)], 0.0145, m)
    for w in (200, -20, 270):
        q = math.radians(w)
        tube(M @ V((0, 0, -0.02)), M @ V((math.cos(q) * r, math.sin(q) * r, 0)), 0.013, m)
    o = cyl((0, 0, 0), 0.055, 0.04, m)
    o.matrix_world = M @ Matrix.Translation((0, 0, -0.015))
    tube(M @ V((0, 0, -0.03)), M @ V((0, 0, -0.30)), 0.03, m)
    return M


def autocockpit():
    """Innenraum eines älteren Autos, Fahrtrichtung +Y, Fahrer bei x=-0.37. Kamera sitzt hinten in der Mitte.
    Gibt die Ecken der Frontscheibe zurück."""
    dk, ka, st = mat((0.020, 0.021, 0.023), 0.65, bump=0.15, scale=150), mat((0.035, 0.036, 0.040), 0.8, bump=0.25, scale=90), mat((0.10, 0.095, 0.085), 0.95, bump=0.4, scale=120)
    himmelstoff = mat((0.16, 0.16, 0.155), 0.95, bump=0.2, scale=200)
    # Armaturenbrett mit Ablage, Hutze und Mittelkonsole
    _profil([(0.62, 0.66), (0.60, 0.86), (0.66, 0.925), (1.12, 0.945), (1.20, 0.90), (1.20, 0.5), (0.72, 0.5)], 1.44, dk, Matrix(((0, 0, 1, -0.72), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    box((-0.37, 0.69, 0.955), (0.36, 0.20, 0.07), dk, (-6, 0, 0), bevel=0.02)
    box((-0.37, 0.592, 0.945), (0.30, 0.004, 0.055), mat((0.004, 0.004, 0.005), 0.15), (-6, 0, 0))
    for x in (-0.44, -0.30):
        cyl((x, 0.589, 0.945), 0.024, 0.003, mat((0.35, 0.45, 0.42), 0.5, emit=0.25), rot=(84, 0, 0))
    for x in (-0.06, 0.06, 0.60):  # Lüftungsdüsen
        box((x, 0.605, 0.885), (0.095, 0.012, 0.045), mat((0.006, 0.006, 0.006), 0.5), (-10, 0, 0), bevel=0.004)
    box((0, 0.63, 0.79), (0.22, 0.03, 0.065), mat((0.006, 0.006, 0.007), 0.3), (-8, 0, 0), bevel=0.004)
    box((0, 0.622, 0.80), (0.10, 0.03, 0.020), mat((0.15, 0.55, 0.35), 0.4, emit=0.5), (-8, 0, 0))
    box((0, 0.25, 0.52), (0.20, 0.95, 0.24), dk, bevel=0.03)
    tube((0, 0.38, 0.62), (0.0, 0.34, 0.76), 0.009, mat(STEEL, 0.3, 1))
    ball((0, 0.338, 0.775), 0.024, dk)
    # Sitze ohne Kopfstützen
    for x in (-0.37, 0.37):
        box((x, 0.02, 0.36), (0.50, 0.52, 0.18), st, bevel=0.06)
        box((x, -0.265, 0.63), (0.49, 0.13, 0.56), st, (12, 0, 0), bevel=0.055)
    # Scheibenrahmen
    ul, ur, ore, oli = V((-0.68, 1.17, 0.93)), V((0.68, 1.17, 0.93)), V((0.56, 0.52, 1.385)), V((-0.56, 0.52, 1.385))
    for a, b in ((ul, oli), (ur, ore)):
        blob([(a, b, 0.038, 0.034)], ka, voxel=0)
    blob([(oli, ore, 0.030, 0.030)], ka, voxel=0)
    # Himmel, Boden, Türen mit Seitenfenstern
    box((0, -0.35, 1.415), (1.20, 1.78, 0.03), himmelstoff, bevel=0.01)
    box((0, 0.2, 0.22), (1.5, 2.6, 0.05), ka)
    for sx in (-1, 1):
        box((sx * 0.745, 0.10, 0.60), (0.07, 2.3, 0.66), ka, bevel=0.02)
        box((sx * 0.70, 0.15, 0.70), (0.05, 0.45, 0.06), dk, bevel=0.02)
        tube((sx * 0.60, 0.50, 1.385), (sx * 0.60, -1.25, 1.385), 0.032, ka)
        tube((sx * 0.735, -0.36, 0.92), (sx * 0.60, -0.42, 1.39), 0.040, ka)
    # Innenspiegel und Scheibenwischer
    tube((-0.03, 0.60, 1.385), (-0.03, 0.565, 1.350), 0.008, dk)
    box((-0.03, 0.555, 1.338), (0.19, 0.018, 0.050), dk, (-12, 0, 0), bevel=0.009)
    box((-0.03, 0.5445, 1.336), (0.176, 0.002, 0.039), mat((0.75, 0.8, 0.82), 0.05, 1.0), (-12, 0, 0))
    for x0, x1, t in ((-0.55, -0.02, 0.10), (0.12, 0.62, 0.10)):
        a, b = V((x0, 1.18, 0.945)), V((x1, 1.165 - 0.65 * t, 0.945 + 0.455 * t))
        tube(a, b, 0.007, dk)
    # Motorhaube
    box((0, 1.85, 0.86), (1.42, 1.30, 0.05), mat((0.05, 0.08, 0.12), 0.18), (-4, 0, 0), bevel=0.02)
    return ul, ur, ore, oli


def wohnhaus(pos, yaw=0, breite=8.0, hoehe=5.4, tiefe=6.0, fenster=(), tuer=None, putz=(0.50, 0.46, 0.38), dach=(0.16, 0.06, 0.04), dachhoehe=2.4):
    """Haus mit echter Fassade bei lokal y=0 (schaut nach -Y bei yaw=0). fenster: (x, z Mitte, Breite, Höhe, Lichtstärke, Farbe).
    Lichtstärke 0 ist dunkles Glas, sonst ist die Öffnung frei und dahinter liegt ein Zimmer. tuer: (x, Breite, Höhe)."""
    p = lokal(pos, yaw)
    w = mat(putz, 0.9, bump=0.25, var=0.12, scale=4)
    rahm = mat((0.62, 0.62, 0.58), 0.5)
    xs = sorted({-breite / 2, breite / 2, *[q for f_ in fenster for q in (f_[0] - f_[2] / 2, f_[0] + f_[2] / 2)]})
    for x0, x1 in zip(xs, xs[1:]):  # Wandstreifen zwischen den Fensterkanten
        mitte = (x0 + x1) / 2
        loch = sorted((f_[1] - f_[3] / 2, f_[1] + f_[3] / 2) for f_ in fenster if abs(mitte - f_[0]) < f_[2] / 2)
        z = 0.0
        for z0, z1 in loch + [(hoehe + 0.25, hoehe)]:  # bis unter das Dach
            if z0 - z > 1e-3:
                box(p(mitte, 0.15, (z + z0) / 2), (x1 - x0 + 0.002, 0.30, z0 - z), w, (0, 0, yaw))
            z = z1
    for sx in (-1, 1):
        box(p(sx * (breite / 2 - 0.1), tiefe / 2, hoehe / 2), (0.2, tiefe, hoehe), w, (0, 0, yaw))
    box(p(0, tiefe, hoehe / 2), (breite, 0.2, hoehe), w, (0, 0, yaw))
    _obj("giebel", [p(x, y, z) for x in (-breite / 2 + 0.02, breite / 2 - 0.02) for y, z in ((0, hoehe - 0.05), (tiefe, hoehe - 0.05), (tiefe / 2, hoehe + dachhoehe - 0.05))], [(0, 1, 2), (5, 4, 3)], w, smooth=False)
    d = mat(dach, 0.8, bump=0.6, scale=6, var=0.3)
    b2 = breite / 2 + 0.35
    vs = [p(x, y, z) for x in (-b2, b2) for y, z in ((-0.55, hoehe - 0.15), (tiefe / 2, hoehe + dachhoehe), (tiefe + 0.55, hoehe - 0.15), (tiefe + 0.55, hoehe + 0.05), (tiefe / 2, hoehe + dachhoehe + 0.22), (-0.55, hoehe + 0.05))]
    _obj("dach", vs, [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6), (0, 6, 7, 1), (1, 7, 8, 2), (3, 9, 10, 4), (4, 10, 11, 5), (0, 5, 11, 6), (2, 8, 9, 3)], d, smooth=False)
    tube(p(-b2, -0.60, hoehe - 0.06), p(b2, -0.60, hoehe - 0.06), 0.07, mat((0.20, 0.21, 0.21), 0.4, 0.6))
    for x, z, b, h, licht, *rest in fenster:
        box(p(x, -0.05, z - h / 2 - 0.03), (b + 0.24, 0.22, 0.05), rahm, (0, 0, yaw))
        if licht:
            farbe = rest[0] if rest else (1.0, 0.68, 0.36)
            zi = mat((0.62, 0.50, 0.36), 0.9)
            box(p(x, 2.4, z), (b + 2.2, 0.05, h + 1.6), zi, (0, 0, yaw))
            for sx in (-1, 1):
                box(p(x + sx * (b / 2 + 0.9), 1.35, z), (0.05, 2.1, h + 1.6), zi, (0, 0, yaw))
            for sz in (-1, 1):
                box(p(x, 1.35, z + sz * (h / 2 + 0.7)), (b + 1.8, 2.1, 0.05), zi, (0, 0, yaw))
            point(p(x + 0.1, 1.5, z + h / 2 + 0.35), licht, farbe, 0.12)
        else:
            box(p(x, 0.17, z), (b, 0.01, h), mat((0.012, 0.016, 0.022), 0.06), (0, 0, yaw))
            for q in (-b / 2 + 0.03, 0, b / 2 - 0.03):
                box(p(x + q, 0.13, z), (0.06, 0.06, h), rahm, (0, 0, yaw))
        for q in (-h / 2 + 0.03, h / 2 - 0.03):
            box(p(x, 0.13, z + q), (b, 0.06, 0.06), rahm, (0, 0, yaw))
    if tuer:
        x, b, h = tuer
        box(p(x, -0.02, h / 2), (b, 0.08, h), mat((0.10, 0.05, 0.03), 0.6), (0, 0, yaw))
        box(p(x, -0.35, 0.08), (b + 0.5, 0.7, 0.16), mat((0.25, 0.25, 0.25), 0.9), (0, 0, yaw))
    return p


def bus_cockpit(farbe=(0.50, 0.52, 0.53)):
    """Führerhaus des Kleinbusses, Fahrtrichtung +Y, Fahrer bei x=-0.42. Die Kamera steht davor und schaut nach -Y.
    Gibt die Ecken der Frontscheibe zurück."""
    dk, ka = mat((0.022, 0.023, 0.026), 0.6, bump=0.15, scale=150), mat((0.05, 0.052, 0.058), 0.8)
    st, la = mat((0.045, 0.047, 0.055), 0.95, bump=0.4, scale=120), mat(farbe, 0.25)
    # Armaturenbrett
    _profil([(0.60, 0.72), (0.58, 0.93), (0.66, 0.99), (1.30, 1.06), (1.40, 1.02), (1.40, 0.6)], 1.62, dk, Matrix(((0, 0, 1, -0.81), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    box((-0.42, 0.70, 1.035), (0.36, 0.22, 0.08), dk, (6, 0, 0), bevel=0.025)
    # Sitze mit Kopfstützen
    for x in (-0.42, 0.42):
        box((x, 0.02, 0.62), (0.52, 0.54, 0.20), st, bevel=0.06)
        box((x, -0.27, 0.98), (0.50, 0.14, 0.66), st, (10, 0, 0), bevel=0.06)
        box((x, -0.36, 1.44), (0.27, 0.10, 0.17), st, (8, 0, 0), bevel=0.04)
    box((0, -0.95, 0.66), (1.5, 0.5, 0.20), st, bevel=0.06)
    box((0, -1.25, 1.05), (1.5, 0.14, 0.70), st, (8, 0, 0), bevel=0.06)
    # Scheibe mit Rahmen in Wagenfarbe
    ul, ur, ore, oli = V((-0.80, 1.38, 1.09)), V((0.80, 1.38, 1.09)), V((0.70, 0.86, 1.86)), V((-0.70, 0.86, 1.86))
    aus = V((0, 0.045, 0.03))
    for a, b in ((ul, oli), (ur, ore)):
        blob([(a + aus * 0.2, b + aus * 0.2, 0.050, 0.046)], la, voxel=0)
        blob([(a - aus, b - aus, 0.045, 0.042)], dk, voxel=0)
    blob([(oli + aus * 0.2, ore + aus * 0.2, 0.050, 0.050)], la, voxel=0)
    blob([(ul + V((0, 0.02, -0.02)), ur + V((0, 0.02, -0.02)), 0.022, 0.022)], dk, voxel=0)
    _obj("scheibe", [ul, ur, ore, oli], [(0, 1, 2, 3)], glasmat((0.90, 0.96, 1.0), 0.16), smooth=False)
    for x0, x1 in ((-0.66, -0.06), (0.10, 0.70)):
        a, b = ul.lerp(ur, (x0 + 0.8) / 1.6) + V((0, 0.02, 0.012)), ul.lerp(ur, (x1 + 0.8) / 1.6) + V((0, -0.035, 0.085))
        tube(a, b, 0.007, mat((0.008, 0.008, 0.008), 0.5))
    # Haube, Dach, Türen, Rückwand mit Heckfenstern
    _profil([(1.38, 1.07), (2.02, 0.95), (2.10, 0.70), (1.38, 0.70)], 1.70, la, Matrix(((0, 0, 1, -0.85), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    box((0, -0.75, 1.93), (1.56, 3.3, 0.05), la, bevel=0.02)
    box((0, -0.75, 1.895), (1.50, 3.2, 0.02), ka)
    box((0, -0.4, 0.40), (1.6, 3.4, 0.05), ka)
    for sx in (-1, 1):
        box((sx * 0.87, 0.35, 0.78), (0.06, 1.9, 0.68), la, bevel=0.02)
        box((sx * 0.83, 0.35, 0.78), (0.05, 1.9, 0.64), dk)
        tube((sx * 0.84, -0.42, 1.10), (sx * 0.73, -0.46, 1.90), 0.055, ka)
        box((sx * 0.80, -1.50, 1.20), (0.05, 2.0, 1.45), ka, (0, sx * -5, 0))
        # Außenspiegel
        tube((sx * 0.86, 0.95, 1.20), (sx * 1.02, 1.00, 1.24), 0.014, dk)
        box((sx * 1.10, 1.00, 1.32), (0.17, 0.07, 0.27), dk, (0, 0, sx * 8), bevel=0.03)
    box((0, -2.4, 0.95), (1.6, 0.05, 1.05), ka)
    for x in (-0.36, 0.36):
        box((x, -2.38, 1.62), (0.60, 0.02, 0.34), mat((0.10, 0.17, 0.32), 0.4, emit=0.35))
    tube((0, 0.80, 1.86), (0, 0.76, 1.80), 0.009, dk)
    box((0, 0.76, 1.775), (0.24, 0.025, 0.065), dk, (10, 0, 0), bevel=0.01)
    return ul, ur, ore, oli


def fensterfluegel(p, x, z, b, h, winkel=48, yaw=0):
    """Zwei nach innen offene Fensterflügel in einer Öffnung von wohnhaus(). p ist die Rückgabe von wohnhaus.
    Gibt die beiden freien Kanten (links, rechts von außen gesehen) in Fenstermitte zurück."""
    rahm, gl = mat((0.62, 0.62, 0.58), 0.5), glasmat((0.92, 0.97, 1.0), 0.2)
    w, kanten = b / 2 - 0.02, []
    q = math.radians(winkel)
    for sg in (-1, 1):
        an = V((x + sg * (b / 2 - 0.02), 0.24, z))
        r = V((-sg * math.cos(q), math.sin(q), 0))
        P = lambda u, v: p(*(an + r * u + V((0, 0, v))))
        for u0, v0, u1, v1 in ((0, -h / 2 + 0.05, 0, h / 2 - 0.05), (w, -h / 2 + 0.05, w, h / 2 - 0.05), (0, -h / 2 + 0.05, w, -h / 2 + 0.05), (0, h / 2 - 0.05, w, h / 2 - 0.05)):
            tube(P(u0, v0), P(u1, v1), 0.028, rahm)
        _obj("fluegel", [P(0, -h / 2 + 0.05), P(w, -h / 2 + 0.05), P(w, h / 2 - 0.05), P(0, h / 2 - 0.05)], [(0, 1, 2, 3)], gl, smooth=False)
        kanten.append(P(w, 0))
    return kanten


def nasser_asphalt(farbe=(0.030, 0.032, 0.036)):
    """Dunkler, stellenweise nasser Straßenbelag: nasser_kies in feinerer Körnung."""
    m = nasser_kies(farbe).copy()
    for n in m.node_tree.nodes:
        if n.type == "TEX_NOISE" and n.inputs["Scale"].default_value > 10:
            n.inputs["Scale"].default_value = 240
        if n.type == "BUMP":
            n.inputs["Distance"].default_value = 0.004
    return m


def strasse(y_haus=9.0, y0=-6.0):
    """Wohnstraße quer zur Blickrichtung +Y: Asphalt, gegenüber Bordstein, Gehweg und Vorgarten bis y_haus."""
    box((0, y0 + 10, -0.05), (70, 26, 0.1), nasser_asphalt())
    st = mat((0.20, 0.205, 0.21), 0.85, bump=0.4, scale=30, var=0.15)
    yb = y_haus - 3.0
    for i in range(-14, 15):
        box((i * 1.0, yb, 0.06), (0.985, 0.14, 0.13), st, bevel=0.015)
        for j in range(3):
            box((i * 1.0 + 0.25 * (j % 2), yb + 0.33 + j * 0.42, 0.045), (0.985, 0.405, 0.12), st, bevel=0.008)
    box((0, y_haus + 6, 0.05), (60, 17 - 0.4 + 0.4, 0.10), mat((0.030, 0.045, 0.022), 0.95, bump=1.0, scale=8, var=0.4))
    m = mat((0.10, 0.075, 0.055), 0.8, bump=0.5, scale=14, var=0.2)
    for x in np.arange(-14, 15, 0.16):  # niedriger Lattenzaun
        if abs(x - 4.2) > 0.6:
            box((x, yb + 1.55, 0.50), (0.075, 0.025, 0.72), m)
    for z in (0.32, 0.70):
        box((-5.4, yb + 1.58, z), (18.0, 0.03, 0.07), m)
        box((9.8, yb + 1.58, z), (10.0, 0.03, 0.07), m)


def laterne(pos, kraft=300, farbe=(0.70, 0.86, 1.0), h=5.0, arm=(0.9, 0, 0)):
    """Straßenlaterne mit kaltem Licht."""
    p, a, m = V(pos), V(arm), mat((0.05, 0.055, 0.06), 0.45, 0.7)
    tube(p, p + V((0, 0, h)), 0.055, m, 0.038)
    path([p + V((0, 0, h)), p + a * 0.4 + V((0, 0, h + 0.22)), p + a + V((0, 0, h + 0.20))], 0.03, m)
    box(p + a + V((0, 0, h + 0.17)), (0.46, 0.22, 0.09), m, bevel=0.03)
    box(p + a + V((0, 0, h + 0.118)), (0.36, 0.15, 0.015), mat(farbe, 0.4, emit=30))
    spot(p + a + V((0, 0, h + 0.08)), p + a, kraft, farbe, angle=130, blend=0.7, r=0.12)


def regen(x0, x1, y0, y1, z1=5.0, n=2600, laenge=(0.18, 0.42), breite=0.0035, kraft=0.5, schraeg=(0.05, 0.0), seed=9):
    """Fallender Regen als dünne helle Striche, die zur Kamera (-Y) zeigen."""
    g = np.random.default_rng(seed)
    x, y, z, l = g.uniform(x0, x1, n), g.uniform(y0, y1, n), g.uniform(0, z1, n), g.uniform(*laenge, n)
    b = breite * g.uniform(0.6, 1.4, n)
    co = np.empty((n, 4, 3))
    for k, (sx, o) in enumerate(((-1, 0), (1, 0), (1, 1), (-1, 1))):
        co[:, k, 0], co[:, k, 1], co[:, k, 2] = x + sx * b / 2 + o * l * schraeg[0], y + o * l * schraeg[1], z + o * l
    m = mat((0.75, 0.82, 0.90), 0.3, emit=kraft, alpha=0.30)
    o = netz("regen", co.reshape(-1, 3), np.arange(n * 4).reshape(-1, 4), m, smooth=False)
    o.visible_shadow = False
    return o
