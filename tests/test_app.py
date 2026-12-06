#!/usr/bin/env python3
"""Harness de test du fork StarCommand.

Instantie les fenêtres sans passer par main() (pas de tray, pas d'instance
unique), force les rendus, capture des PNG dans docs-fork/screenshots/ et
vérifie des invariants simples (géométrie, contenus).

Usage :  .venv/Scripts/python tests/test_app.py [--shots]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as sca  # noqa: E402
from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

SHOTS = ROOT / "docs-fork" / "screenshots"
FAILURES: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    mark = "OK " if cond else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def pump(app: QApplication, seconds: float = 0.25) -> None:
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        time.sleep(0.02)


def shot(w, name: str) -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    path = SHOTS / name
    w.grab().save(str(path))
    print(f"  capture -> {path}")


def fake_controller(app: QApplication):
    sca.load_data_from_disk()
    sca.DEVICES["192.168.1.50"] = {"w": 1080, "h": 2400, "o": "portrait",
                                   "ua": "Pixel", "last_seen": time.time()}
    sca.DEVICES["192.168.1.51"] = {"w": 1600, "h": 2560, "o": "portrait",
                                   "ua": "Tab", "last_seen": time.time()}
    return SimpleNamespace(
        qapp=app,
        ip="192.168.1.10",
        port=8091,
        cfg=dict(sca.load_config()),
        notify=lambda msg: print(f"  [notify] {msg}"),
        confirm_stop=lambda: None,
        open_layout_designer=lambda: None,
        open_panel_designer=lambda: None,
        open_element_designer=lambda: None,
        window=None,
    )


def main() -> int:
    qapp = QApplication(sys.argv)
    qapp.setQuitOnLastWindowClosed(False)
    from PySide6.QtGui import QPalette, QColor
    pal = qapp.palette()
    for role, col in [("Window", "#0b0f14"), ("Base", "#0d131a"), ("Button", "#14222b"),
                      ("WindowText", "#cfe3e8"), ("Text", "#cfe3e8"), ("ButtonText", "#cfe3e8")]:
        pal.setColor(getattr(QPalette, role), QColor(col))
    qapp.setPalette(pal)
    qapp.setStyleSheet(sca.STYLE)

    ctrl = fake_controller(qapp)

    # --- fenêtre principale ---
    win = sca.MainWindow(ctrl)
    ctrl.window = win
    win.resize(520, 780)
    win.show()
    pump(qapp)
    check("main visible", win.isVisible())
    check("layouts chargés depuis le disque", len(sca.LAYOUTS) > 0,
          f"{list(sca.LAYOUTS)}")
    check("panneaux chargés depuis le disque", len(sca.PANELS) > 0)
    devs = sca.connected_devices()
    check("appareils mock détectés", len(devs) == 2, str(devs))
    if "--shots" in sys.argv:
        shot(win, "01_main.png")
        win._toggle_settings()
        pump(qapp)
        shot(win, "02_settings.png")
        win._toggle_settings()
        pump(qapp)

    # --- designer de layout ---
    ld = sca.LayoutDesignerWindow(ctrl)
    ld.show()
    pump(qapp, 0.4)
    ld._reframe()
    pump(qapp, 0.3)
    rects = ld.preview.findChildren(sca.ScreenRect)
    check("layout designer : rectangles rendus", len(rects) > 0, str(len(rects)))
    # navigation de bande fonctionnelle
    sr = rects[0]
    before = sr._cur_panel
    sr._go_panel(before + 1)
    check("navigation panneau (borne)", sr._cur_panel == min(before + 1, len(sr.ecran.get("panneaux", [])) - 1))
    sr._go_panel(before)  # retour panneau 0 pour la capture
    pump(qapp, 0.4)  # laisse le temps au rendu de se stabiliser
    if "--shots" in sys.argv:
        shot(ld, "03_layout_place.png")
        ld.btn_mode.setChecked(True)   # mode grille
        pump(qapp, 0.4)
        shot(ld, "04_layout_grille.png")
        ld.btn_mode.setChecked(False)
        pump(qapp, 0.3)
        # sélection d'un écran -> réglages
        if ld._screens():
            ld._sel_screen, ld._sel_rect = 0, None
            ld._render_screens()
            pump(qapp, 0.2)
            shot(ld, "05_layout_settings_ecran.png")
    ld.close()

    # --- designer de panneaux ---
    pd = sca.PanelDesignerWindow(ctrl)
    pd.show()
    pump(qapp, 0.3)
    if "--shots" in sys.argv:
        shot(pd, "06_panel_designer.png")
    pd.close()

    # --- designer d'éléments ---
    ed = sca.ElementDesignerWindow(ctrl)
    ed.show()
    pump(qapp, 0.3)
    if "--shots" in sys.argv:
        shot(ed, "07_element_designer.png")
    ed.close()

    win.close()
    print()
    if FAILURES:
        print(f"{len(FAILURES)} échec(s) : {FAILURES}")
        return 1
    print("Tous les checks passent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())