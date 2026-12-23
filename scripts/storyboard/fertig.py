"""Letzter Schliff: PNG aus assets/v5/render → leichter Schein, Vignette, Filmkorn → WebP in assets/v5.

Aufruf: python3 scripts/storyboard/fertig.py [szene_07a ...]   (ohne Namen: alle)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2] / "assets" / "v5"


def fertig(png):
    im = Image.open(png).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255
    hell = np.clip(a - 0.62, 0, 1) * 1.6
    schein = Image.fromarray((np.clip(hell, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(im.width / 70))
    a = 1 - (1 - a) * (1 - np.asarray(schein).astype(np.float32) / 255 * 0.55)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2) * 0.75)
    a *= (1 - 0.42 * np.clip(r - 0.45, 0, 1) ** 1.6)[..., None]
    korn = np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32)
    a += korn[..., None] * 0.016
    ziel = ROOT / (png.stem + ".webp")
    bild = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    bild.save(ziel, quality=86, method=6)
    bild.resize((bild.width // 2, bild.height // 2), Image.LANCZOS).save(ROOT / (png.stem + "-klein.webp"), quality=82, method=6)
    print(ziel.name, ziel.stat().st_size // 1024, "KB")


namen = sys.argv[1:]
for p in sorted((ROOT / "render").glob("*.png")):
    if "_preview" not in p.stem and (not namen or p.stem in namen):
        fertig(p)
