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


def main() -> None:
    make(64, True, ASSETS / "icon_on.png")
    make(64, False, ASSETS / "icon_off.png")
    make(256, True, ASSETS / "icon_window.png")


if __name__ == "__main__":
    main()
