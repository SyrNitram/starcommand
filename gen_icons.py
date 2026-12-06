#!/usr/bin/env python3
"""Génère les icônes du mock-up StarCommand.

Produit (dans assets/):
  - icon_on.png     : icône tray, service ACTIF (accent cyan + point vert)
  - icon_off.png    : icône tray, service ARRÊTÉ (gris)
  - icon_window.png : icône fenêtre / raccourci (256 px)
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
ASSETS.mkdir(exist_ok=True)

ON = (53, 224, 200, 255)        # cyan
OFF = (96, 104, 114, 255)       # gris
BG = (13, 18, 24, 255)          # fond navy
RING = (30, 40, 52, 255)        # liseré
DOT_ON = (80, 220, 130, 255)    # point vert (actif)


def power_glyph(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color, width: int) -> None:
    """Symbole d'alimentation : cercle avec une ouverture en haut + barre verticale."""
    # cercle avec un gap de ~60° centré en haut (270° dans Pillow)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=300, end=240, fill=color, width=width)
    # barre verticale, du sommet (au-dessus du gap) jusqu'au centre
    top = cy - r - int(width * 0.6)
    d.line([cx, top, cx, cy], fill=color, width=width)


def make(size: int, on: bool, path: Path) -> None:
    scale = 4
    S = size * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    accent = ON if on else OFF
    m = int(S * 0.05)
    # pastille arrondie (fond)
    d.rounded_rectangle(
        [m, m, S - m, S - m],
        radius=int(S * 0.22),
        fill=BG,
        outline=RING,
        width=max(1, int(S * 0.02)),
    )
    # glyphe d'alimentation
    cx, cy = S // 2, int(S * 0.56)
    r = int(S * 0.20)
    w = max(2, int(S * 0.05))
    power_glyph(d, cx, cy, r, accent, w)
    # point d'état (uniquement si actif)
    if on:
        dr = int(S * 0.06)
        dx, dy = int(S * 0.76), int(S * 0.24)
        d.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=DOT_ON)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(path)
    print("wrote", path)


def gear_glyph(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color, width: int) -> None:
    """Engrenage monochrome : corps + dents radiales + trou central."""
    import math
    n = 8
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / n
        x1 = cx + int(r * 0.80 * math.cos(a))
        y1 = cy + int(r * 0.80 * math.sin(a))
        x2 = cx + int(r * 1.12 * math.cos(a))
        y2 = cy + int(r * 1.12 * math.sin(a))
        d.line([x1, y1, x2, y2], fill=color, width=width)
    d.ellipse([cx - r * 0.80, cy - r * 0.80, cx + r * 0.80, cy + r * 0.80],
              outline=color, width=width)
    d.ellipse([cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34],
              outline=color, width=width)


def folder_glyph(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color, width: int) -> None:
    """Dossier monochrome : corps arrondi + onglet en haut à gauche."""
    w = int(r * 1.9)
    h = int(r * 1.45)
    x0, y0 = cx - w // 2, cy - h // 2
    body_top = y0 + int(h * 0.18)
    d.rounded_rectangle([x0, body_top, x0 + w, y0 + h],
                        radius=int(r * 0.14), outline=color, width=width)
    d.line([x0, body_top, x0, y0], fill=color, width=width)
    d.line([x0, y0, x0 + int(w * 0.42), y0], fill=color, width=width)
    d.line([x0 + int(w * 0.42), y0, x0 + int(w * 0.55), body_top], fill=color, width=width)



def floppy_glyph(d, cx, cy, r, color, width):
    """Disquette monochrome : carré + encoche coin + volet métallique + étiquette."""
    w = int(r * 2.0)
    h = int(r * 2.0)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = x0 + w, y0 + h
    notch = int(w * 0.25)
    d.line([x0, y0, x1 - notch, y0], fill=color, width=width)
    d.line([x1 - notch, y0, x1, y0 + notch], fill=color, width=width)
    d.line([x1, y0 + notch, x1, y1], fill=color, width=width)
    d.line([x1, y1, x0, y1], fill=color, width=width)
    d.line([x0, y1, x0, y0], fill=color, width=width)
    vw = int(w * 0.46)
    vx0 = x0 + int(w * 0.27)
    d.rectangle([vx0, y0 + int(h * 0.10), vx0 + vw, y0 + int(h * 0.45)], outline=color, width=width)
    d.line([x0 + int(w * 0.20), y0 + int(h * 0.62), x1 - int(w * 0.20), y0 + int(h * 0.62)], fill=color, width=width)
    d.line([x0 + int(w * 0.20), y0 + int(h * 0.82), x1 - int(w * 0.20), y0 + int(h * 0.82)], fill=color, width=width)

def glyph_icon(size: int, draw_fn, color, path: Path) -> None:
    """Icône glyphe seule (fond transparent), dessinée en 4x puis réduite."""
    scale = 4
    S = size * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d, S // 2, S // 2, int(S * 0.34), color, max(2, int(S * 0.055)))
    img = img.resize((size, size), Image.LANCZOS)
    img.save(path)
    print("wrote", path)


def main() -> None:
    make(64, True, ASSETS / "icon_on.png")
    make(64, False, ASSETS / "icon_off.png")
    make(256, True, ASSETS / "icon_window.png")
    glyph_icon(64, gear_glyph, ON, ASSETS / "icon_gear.png")
    glyph_icon(64, folder_glyph, ON, ASSETS / "icon_folder.png")
    glyph_icon(64, floppy_glyph, ON, ASSETS / "icon_floppy.png")


if __name__ == "__main__":
    main()
