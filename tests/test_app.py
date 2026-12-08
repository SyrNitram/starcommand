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
        send_action=lambda panel, e, value=None: sca.BRIDGE.send(
            {"layout": None, "panel": panel, "element": e.get("nom"),
             "fonction": e.get("fonction") or "", "value": value,
             "ip": "local", "at": time.time()}),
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
    check("appareils mock détectés", len(devs) >= 2 and
          any(d["ip"] == "192.168.1.50" for d in devs), str(devs))
    check("écrans physiques PC distincts (B-7)",
          any(d.get("local") for d in devs), str(devs))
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

    # --- bridge : télémétrie + actions montantes (EX-2 / EX-5) ---
    import json as _json
    tel = sca.BRIDGE.telemetry_for(["vehicle.physics.speed", "vehicle.annunciators.gear"])
    check("bridge : télémétrie simulée", isinstance(tel.get("vehicle.physics.speed"), (int, float)),
          str(tel))
    payload = _json.loads(sca.deck_payload())
    used_chans = set()
    for p in payload["panels"].values():
        for e in p.get("elements", []):
            if e.get("fonction") in sca.bridge_mod.CHANNELS:
                used_chans.add(e["fonction"])
    check("deck : télémétrie des canaux utilisés", used_chans and
          all(c in payload["telemetry"] for c in used_chans),
          f"manquants : {used_chans - set(payload['telemetry'])}")
    check("deck : catalogue de commandes", isinstance(payload.get("commands"), dict)
          and len(payload["commands"]) > 0)
    n0 = len(sca.RECENT_ACTIONS)
    sca.BRIDGE.send({"panel": "P", "element": "E", "fonction": "vehicle.actions.boost.toggle",
                     "value": None, "ip": "test", "at": time.time()})
    check("bridge : action montante journalisée avec sa fonction",
          len(sca.RECENT_ACTIONS) == n0 + 1 and
          sca.RECENT_ACTIONS[0]["fonction"] == "vehicle.actions.boost.toggle",
          str(sca.RECENT_ACTIONS[:1]))

    # --- PanelGridWidget : affichages bindés sur la télémétrie ---
    from PySide6.QtWidgets import QPushButton as _QPB
    panel = {"elements": [
        {"type": "indicator", "nom": "VIT", "fonction": "vehicle.physics.speed",
         "props": {"kind": "value", "x": 0, "y": 0, "w": 1, "h": 1, "unit": " m/s"}},
        {"type": "button", "nom": "BOOST", "fonction": "vehicle.actions.boost.toggle",
         "props": {"x": 1, "y": 0, "w": 1, "h": 1}},
    ]}
    got = []
    grid = sca.PanelGridWidget(panel, cell=40, telemetry={"vehicle.physics.speed": 123.4},
                               on_action=lambda e, v: got.append((e["nom"], e["fonction"], v)))
    grid.resize(200, 100)
    pump(qapp, 0.1)
    vals = [l.text() for l in grid.findChildren(sca.QLabel) if l.text().endswith("m/s")]
    check("panneau : afficheur bindé sur le canal", any("123.4" in v for v in vals), str(vals))
    btns = grid.findChildren(_QPB)
    check("panneau : bouton présent", len(btns) >= 1)
    if btns:
        btns[0].click()
        pump(qapp, 0.1)
    check("panneau : clic bouton -> action avec fonction",
          got and got[0] == ("BOOST", "vehicle.actions.boost.toggle", None), str(got))

    # --- héritage bibliothèque -> instance (EX-5) ---
    res = sca.resolve_element({"from": "Bouton boost"})
    check("élément : hérite du modèle bibliothèque",
          res.get("type") == "button" and
          res.get("fonction") == "vehicle.actions.boost.toggle", str(res))
    res2 = sca.resolve_element({"from": "Bouton boost", "nom": "X",
                                "fonction": "vehicle.actions.gear.toggle"})
    check("élément : l'instance écrase le modèle",
          res2.get("nom") == "X" and
          res2.get("fonction") == "vehicle.actions.gear.toggle",
          str(res2))

    # --- designer de panneaux : fonction par instance (EX-5) ---
    pd2 = sca.PanelDesignerWindow(ctrl)
    pd2.show()
    pump(qapp, 0.2)
    pd2._select(0)
    pump(qapp, 0.1)
    old_fon = pd2._elements()[0].get("fonction")
    pd2._det_set("fonction", "vehicle.actions.gear.toggle")
    check("designer panneau : fonction par instance éditable",
          pd2._elements()[0]["fonction"] == "vehicle.actions.gear.toggle")
    pd2._det_set("fonction", old_fon or "")
    pd2.close()

    # --- preview du designer de layout : clic bouton -> action bridge ---
    ld2 = sca.LayoutDesignerWindow(ctrl)
    ld2.show()
    pump(qapp, 0.4)
    sr2 = ld2.preview.findChildren(sca.ScreenRect)
    n1 = len(sca.RECENT_ACTIONS)
    fired = False
    if sr2:
        for b in sr2[0].findChildren(_QPB):
            b.click()
            pump(qapp, 0.05)
            if len(sca.RECENT_ACTIONS) > n1:
                fired = True
                break
    check("preview layout : bouton -> action journalisée", fired,
          str(len(sca.RECENT_ACTIONS)))
    ld2.close()

    win.close()
    print()
    if FAILURES:
        print(f"{len(FAILURES)} échec(s) : {FAILURES}")
        return 1
    print("Tous les checks passent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())