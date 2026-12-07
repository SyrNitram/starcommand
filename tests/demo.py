# -*- coding: utf-8 -*-
"""Démo filmable de StarCommand Fork.

Lance l'app, attend la fenêtre, puis enchaîne des actions UI (via timers,
donc dans le thread Qt) en capturant l'écran complet à chaque étape :

    docs-fork/screenshots/demo/NN_*.png

Usage :  .venv\\Scripts\\python tests\\demo.py [--loop]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QTimer, Qt  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import app as scf  # noqa: E402

OUT = ROOT / "docs-fork" / "screenshots" / "demo"
OUT.mkdir(parents=True, exist_ok=True)

STEP_MS = 2600  # durée de chaque étape (tempo de la vidéo)


def grab(name: str) -> None:
    from PIL import ImageGrab
    path = OUT / name
    ImageGrab.grab().save(path)
    print(f"[demo] capture -> {path.name}", flush=True)


class Demo:
    def __init__(self) -> None:
        self.qapp = QApplication(sys.argv)
        self.ctrl = scf.Controller(self.qapp)
        self.win = self.ctrl.window
        self.win.show()
        self.win.raise_()
        self.win.activateWindow()
        self.steps = []
        self.i = 0

    # --- étapes (exécutées dans le thread Qt) ---
    def s_focus(self):
        self.win.showNormal()
        self.win.raise_()
        self.win.activateWindow()

    def s_main(self):
        self.win.stacked.setCurrentIndex(0)
        self.s_focus()

    def s_settings(self):
        self.win.stacked.setCurrentIndex(1)
        self.s_focus()

    def s_layout_designer(self):
        self.ctrl.open_layout_designer()
        QTimer.singleShot(400, self.ctrl._layout_designer._reframe)

    def s_panel_designer(self):
        self.ctrl.open_panel_designer()

    def s_element_designer(self):
        self.ctrl.open_element_designer()

    def s_stop_dialog(self):
        self.ctrl.confirm_stop()  # dialog modal : la vidéo filme le dialogue
        # si personne ne répond (vidéo sans souris), relancer la démo après 4 s
        QTimer.singleShot(4000, self._stop_fallback)

    def _stop_fallback(self):
        if self.ctrl.window.isHidden():
            self.ctrl._set_service(on=True)
            self.ctrl.tray.show()
            self.ctrl.window.show()
            self.s_focus()

    def s_close_all(self):
        for w in (self.ctrl._panel_designer, self.ctrl._element_designer,
                  self.ctrl._layout_designer):
            if w is not None:
                w.hide()
        self.s_main()

    def s_web(self):
        import webbrowser
        webbrowser.open("http://127.0.0.1:%d/" % self.ctrl.port)

    # --- orchestration ---
    def run(self, loop: bool) -> None:
        self.steps = [
            ("00_main", self.s_main),
            ("01_settings", self.s_settings),
            ("02_layout_designer", self.s_layout_designer),
            ("03_panel_designer", self.s_panel_designer),
            ("04_element_designer", self.s_element_designer),
            ("05_close_designers", self.s_close_all),
            ("06_web_deck", self.s_web),
            ("07_stop_dialog", self.s_stop_dialog),
        ]

        def tick():
            if self.i >= len(self.steps):
                if loop:
                    # boucle : on ferme tout et on repart du menu principal
                    self.s_close_all()
                    self.i = 0
                    QTimer.singleShot(STEP_MS, tick)
                return
            name, fn = self.steps[self.i]
            fn()
            self.qapp.processEvents()
            # capture différée pour laisser l'UI se poser
            QTimer.singleShot(900, lambda n=name: grab(n + ".png"))
            self.i += 1
            if self.i < len(self.steps) or loop:
                QTimer.singleShot(STEP_MS - 900, tick)

        QTimer.singleShot(1500, tick)
        self.qapp.exec()


if __name__ == "__main__":
    d = Demo()
    d.run("--loop" in sys.argv)