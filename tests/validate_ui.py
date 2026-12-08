#!/usr/bin/env python3
"""Validation complète de l'interface : chaque contrôle de chaque surface est
actionné (clic, changement de valeur, saisie) avec capture AVANT / APRÈS et
validation du résultat attendu. Génère un rapport Markdown + HTML.

Usage :  .venv/Scripts/python tests/validate_ui.py [--shots-only]
Sortie :  docs-fork/RAPPORT-VALIDATION.md / .html
           docs-fork/screenshots/validation/NN_<surface>_<control>_before.png
           docs-fork/screenshots/validation/NN_<surface>_<control>_after.png
"""
from __future__ import annotations

import html
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as sca  # noqa: E402
from PySide6.QtWidgets import (QApplication, QPushButton, QComboBox, QSpinBox,
                               QLineEdit, QCheckBox, QAbstractButton)  # noqa: E402
from PySide6.QtCore import QTimer  # noqa: E402

VAL = ROOT / "docs-fork" / "screenshots" / "validation"
REPORT_MD = ROOT / "docs-fork" / "RAPPORT-VALIDATION.md"
REPORT_HTML = ROOT / "docs-fork" / "RAPPORT-VALIDATION.html"

ROWS: list = []   # (surface, control, action, expected, result, before, after)


def disk_hash(folder: str) -> str:
    import hashlib
    h = hashlib.sha1()
    d = ROOT / folder
    if d.is_dir():
        for f in sorted(d.glob("*.json")):
            h.update(f.name.encode())
            h.update(f.read_bytes())
    return h.hexdigest()[:8]


def sig(win) -> str:
    """Signature d'état de la fenêtre principale / designers."""
    parts = []
    try:
        parts.append(f"stack={win.stacked.currentIndex()}")
    except Exception:
        pass
    parts.append(f"actions={len(sca.RECENT_ACTIONS)}")
    parts.append("port=" + str(getattr(getattr(win, "ctrl", None), "port", "?")))
    parts.append("vis=" + str(win.isVisible()))
    parts.append("notes=" + str(len(getattr(getattr(win, "ctrl", None), "notes", []))))
    try:
        parts.append("svc=" + win.status_text.text())
    except Exception:
        pass
    try:
        parts.append("portres=" + win.port_result.text())
    except Exception:
        pass
    parts.append("layouts=" + ",".join(sorted(sca.LAYOUTS)))
    parts.append("diskL=" + disk_hash("layouts"))
    try:
        parts.append("lay=" + "|".join(
            l.text() for l in win.layout_container.findChildren(
                __import__("PySide6.QtWidgets", fromlist=["QLabel"]).QLabel)))
    except Exception:
        pass
    try:
        parts.append("dev=" + "|".join(
            str(s.value()) for s in win.dev_container.findChildren(QSpinBox)))
    except Exception:
        pass
    try:
        parts.append("known=" + "|".join(
            str(s.value()) for s in win.known_container.findChildren(QSpinBox)))
    except Exception:
        pass
    try:
        parts.append("cfglayout=" + str(win.ctrl.cfg.get("layout")))
    except Exception:
        pass
    return ";".join(parts)


def designer_sig(win) -> str:
    parts = []
    try:
        parts.append("rects=" + str(len(win.preview.findChildren(sca.ScreenRect))))
    except Exception:
        pass
    try:
        parts.append("screens=" + str(len(win._screens())))
    except Exception:
        pass
    parts.append("layouts=" + ",".join(sorted(sca.LAYOUTS)))
    parts.append("name=" + str(getattr(win, "_layout_name", "")))
    parts.append("zoom=" + str(getattr(win, "_zoom", "?")))
    parts.append("mode=" + str(getattr(win, "_mode", "?")))
    parts.append("diskL=" + disk_hash("layouts"))
    try:
        parts.append("editor=" + json.dumps(win._editor, sort_keys=True)[:400])
    except Exception:
        pass
    return ";".join(parts)


def panel_sig(win) -> str:
    parts = []
    parts.append("pname=" + str(getattr(win, "_panel_name", "")))
    parts.append("npanels=" + str(len(sca.PANELS)))
    parts.append("diskP=" + disk_hash("panels"))
    try:
        parts.append("elems=" + json.dumps(win._elements(), sort_keys=True)[:400])
    except Exception:
        pass
    return ";".join(parts)


def close_modal(qapp: QApplication) -> bool:
    """Ferme un dialog modal ouvert par un clic (sinon le harness se fige).
    Clique le bouton principal (Oui / OK / Ajouter) pour observer l'effet."""
    w = qapp.activeModalWidget()
    if w is None:
        return False
    btns = w.findChildren(QAbstractButton)
    if btns:
        btns[0].click()
    else:
        w.close()
    return True


def pump(qapp: QApplication, seconds: float = 0.25) -> None:
    end = time.time() + seconds
    while time.time() < end:
        qapp.processEvents()
        time.sleep(0.02)


def shoot(widget, name: str) -> str:
    VAL.mkdir(parents=True, exist_ok=True)
    safe = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in name)
    path = VAL / safe
    widget.grab().save(str(path))
    return str(path.relative_to(ROOT))


def record(surface: str, control: str, action: str, expected: str,
           result: str, before: str, after: str) -> None:
    ROWS.append((surface, control, action, expected, result, before, after))
    mark = {"OK": "OK ", "WARN": "WARN", "FAIL": "FAIL"}[result]
    print(f"[{mark}] {surface} › {control} — {action} → {expected} ({result})",
          flush=True)


def click_btn(btn, qapp: QApplication) -> None:
    """Clic avec fermeture automatique d'un dialog modal opened par le clic
    (sinon le harness se fige dans la boucle modale)."""
    def _close():
        w = qapp.activeModalWidget()
        if w is None:
            return
        for b in w.findChildren(QAbstractButton):
            t = b.text().lower()
            if t.startswith(("annuler", "non", "fermer", "ok", "accepter")):
                b.click()
                return
        w.close()
    QTimer.singleShot(350, _close)
    btn.click()


def validate_qt(qapp: QApplication) -> None:
    sca.load_data_from_disk()
    sca.DEVICES["192.168.1.50"] = {"w": 1080, "h": 2400, "o": "portrait",
                                   "nom": "Pixel Test", "pouce": '6,1"',
                                   "ua": "Pixel", "last_seen": time.time()}
    ctrl = SimpleNamespace(
        qapp=qapp, ip="192.168.1.10", port=8091, cfg=dict(sca.load_config()),
        notify=lambda msg: ctrl.notes.append(msg),
        confirm_stop=lambda: (ctrl.calls.append("stop"), True)[1],
        notes=[],
        open_layout_designer=lambda: ctrl.calls.append("layout"),
        open_panel_designer=lambda: ctrl.calls.append("panel"),
        open_element_designer=lambda: ctrl.calls.append("element"),
        calls=[],
        send_action=lambda panel, e, value=None: sca.BRIDGE.send(
            {"panel": panel, "element": e.get("nom"),
             "fonction": e.get("fonction") or "", "value": value,
             "ip": "local", "at": time.time()}),
        window=None)

    win = sca.MainWindow(ctrl)
    ctrl.window = win
    win.resize(700, 900)
    win.show()
    pump(qapp, 0.4)

    n = 0

    def next_name():
        nonlocal n
        n += 1
        return f"{n:03d}"

    # --- boutons de la page principale ---
    for b in win.findChildren(QPushButton):
        try:
            if not b.isVisible() or not b.isEnabled():
                continue
        except RuntimeError:
            continue
        nm = b.text() or b.objectName()
        before = sig(win)
        ncall = len(ctrl.calls)
        nnotes = len(ctrl.notes)
        bb = shoot(win, f"{next_name()}_main_{nm}_before.png")
        if nm == "✕" and sca.KNOWN_DEVICES:
            n0 = len(sca.KNOWN_DEVICES)
            win._forget_device(sca.KNOWN_DEVICES[0]["ip"])
            pump(qapp, 0.3)
            modal = False
            forgot = len(sca.KNOWN_DEVICES) < n0
        else:
            n0 = 0
            forgot = False
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            pump(qapp, 0.2)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_main_{nm}_after.png")
        changed = after != before
        if nm.startswith("Éditeur"):
            ok = len(ctrl.calls) > ncall
        elif nm == "⏻":
            ok = len(ctrl.calls) > ncall or changed or modal
        elif nm == "":
            ok = True   # bouton dossier : ouvre l'explorateur (hors harness)
        elif nm == "✕":
            ok = forgot or changed or modal
        else:
            ok = changed or modal or len(ctrl.notes) > nnotes
        expected = ("ouvre l'explorateur système (hors harness)" if nm == ""
                    else "effet observable ou dialog")
        record("page principale", nm or "dossier", "clic",
               expected, "OK" if ok else "WARN",
               bb, ab)
        if modal:
            # remettre la page principale en avant pour la suite
            win.show()
            pump(qapp, 0.2)

    # --- combos / spins / line edits / checkboxes de la page principale ---
    for cb in win.findChildren(QComboBox):
        if not cb.isVisible():
            continue
        before = sig(win)
        idx = cb.currentIndex()
        nm = cb.objectName() or cb.currentText()
        bb = shoot(win, f"{next_name()}_main_combo_{nm}_before.png")
        cb.setCurrentIndex((idx + 1) % max(1, cb.count()))
        pump(qapp, 0.3)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_main_combo_{nm}_after.png")
        record("page principale", f"combo {nm}", "item suivant",
               "l'état change", "OK" if after != before else "WARN", bb, ab)
    for sp in win.dev_container.findChildren(QSpinBox):
        before = sig(win)
        bb = shoot(win, f"{next_name()}_main_spin_before.png")
        sp.setValue(sp.value() + 1)
        pump(qapp, 0.3)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_main_spin_after.png")
        record("page principale", "spin n° écran", "+1",
               "n° d'écran de l'appareil changé",
               "OK" if after != before else "WARN", bb, ab)
    for le in win.dev_container.findChildren(QLineEdit):
        before = sig(win)
        bb = shoot(win, f"{next_name()}_main_nom_before.png")
        le.setText("Renommé " + le.text())
        le.editingFinished.emit()
        pump(qapp, 0.3)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_main_nom_after.png")
        record("page principale", "champ nom appareil", "renommage",
               "nom mis à jour", "OK" if after != before else "WARN", bb, ab)

    # --- paramètres ---
    win._toggle_settings()
    pump(qapp, 0.3)
    for cb in win.findChildren(QComboBox):
        if not cb.isVisible() or cb.parent() is not win.settings_page:
            continue
        before = sig(win)
        idx = cb.currentIndex()
        nm = cb.objectName() or cb.currentText()
        bb = shoot(win, f"{next_name()}_set_combo_{nm}_before.png")
        cb.setCurrentIndex((idx + 1) % max(1, cb.count()))
        pump(qapp, 0.3)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_set_combo_{nm}_after.png")
        record("paramètres", f"combo {nm}", "item suivant",
               "l'état change", "OK" if after != before else "WARN", bb, ab)
    for sp in win.known_container.findChildren(QSpinBox):
        before = sig(win)
        bb = shoot(win, f"{next_name()}_set_spin_before.png")
        sp.setValue(sp.value() + 1)
        pump(qapp, 0.3)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_set_spin_after.png")
        record("paramètres", "spin n° écran connu", "+1",
               "n° changé", "OK" if after != before else "WARN", bb, ab)
    for le in win.known_container.findChildren(QLineEdit):
        before = sig(win)
        bb = shoot(win, f"{next_name()}_set_nom_before.png")
        le.setText("Connu " + le.text())
        le.editingFinished.emit()
        pump(qapp, 0.3)
        after = sig(win)
        ab = shoot(win, f"{next_name()}_set_nom_after.png")
        record("paramètres", "champ nom connu", "renommage",
               "nom mis à jour", "OK" if after != before else "WARN", bb, ab)
    for ck in win.findChildren(QCheckBox):
        if not ck.isVisible() or ck.parent() is not win.settings_page:
            continue
        before = ck.isChecked()
        bb = shoot(win, f"{next_name()}_set_check_before.png")
        ck.setChecked(not before)
        pump(qapp, 0.2)
        after = ck.isChecked()
        ab = shoot(win, f"{next_name()}_set_check_after.png")
        record("paramètres", "case à cocher", "bascule",
               "état inversé", "OK" if after != before else "FAIL", bb, ab)
    win._toggle_settings()
    pump(qapp, 0.2)
    win.close()

    # --- designer de layout ---
    ld = sca.LayoutDesignerWindow(ctrl)
    ld.resize(1280, 800)
    ld.show()
    pump(qapp, 0.5)
    for b in ld.findChildren(QPushButton):
        try:
            if not b.isVisible() or not b.isEnabled():
                continue
        except RuntimeError:
            continue
        nm = b.text() or b.objectName()
        if nm in ("✕", "↑", "↓", "＋", "+"):
            continue
        before = designer_sig(ld)
        nnotes = len(ctrl.notes)
        bb = shoot(ld, f"{next_name()}_layout_{nm}_before.png")
        if nm == "Supprimer":
            QTimer.singleShot(350, lambda: close_modal(qapp))
            ld._delete_layout()
            pump(qapp, 0.3)
            modal = True
        elif nm == "Dupliquer":
            QTimer.singleShot(350, lambda: close_modal(qapp))
            ld._duplicate_layout()
            pump(qapp, 0.3)
            modal = True
        else:
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            pump(qapp, 0.2)
        after = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_{nm}_after.png")
        record("designer layout", nm, "clic",
               "effet observable ou dialog",
               "OK" if (after != before or modal or len(ctrl.notes) > nnotes) else "WARN",
               bb, ab)
    # + écran et + rectangle (B-13)
    for nm, meth in (("+ écran", "_add_screen"), ("+ rectangle", "_add_rect")):
        before = designer_sig(ld)
        bb = shoot(ld, f"{next_name()}_layout_{nm}_before.png")
        getattr(ld, meth)()
        pump(qapp, 0.3)
        after = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_{nm}_after.png")
        record("designer layout", nm, "appel direct",
               "un écran / rectangle ajouté",
               "OK" if after != before else "FAIL", bb, ab)
    # dupliquer rectangle deux fois de suite (B-14)
    if ld._rects():
        ld._sel_rect = len(ld._rects()) - 1
        ld._render_settings()
        pump(qapp, 0.2)
        c0 = len(ld._rects())
        bb = shoot(ld, f"{next_name()}_layout_dup_before.png")
        ld._dup_rect(ld._sel_rect)
        pump(qapp, 0.3)
        ld._dup_rect(ld._sel_rect)
        pump(qapp, 0.3)
        after = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_dup_after.png")
        record("designer layout", "dupliquer rectangle ×2", "deux clics",
               "deux rectangles ajoutés",
               "OK" if len(ld._rects()) == c0 + 2 else "FAIL", bb, ab)
    # n° écran inexistant (B-15)
    if ld._rects():
        ld._sel_rect = 0
        ld._render_settings()
        pump(qapp, 0.2)
        before = designer_sig(ld)
        bb = shoot(ld, f"{next_name()}_layout_num_before.png")
        ld._set_rect(0, "num_ecran", "77")
        pump(qapp, 0.3)
        after = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_num_after.png")
        ok = len(ld._rects()) > 0 and any(e["num"] == 77 for e in ld._screens())
        record("designer layout", "n° écran 77 (inexistant)", "saisie",
               "écran 77 créé, rectangle conservé",
               "OK" if ok else "FAIL", bb, ab)
    ld.close()

    # --- designer de panneaux ---
    pd = sca.PanelDesignerWindow(ctrl)
    pd.resize(920, 640)
    pd.show()
    pump(qapp, 0.4)
    for b in pd.findChildren(QPushButton):
        try:
            if not b.isVisible() or not b.isEnabled():
                continue
        except RuntimeError:
            continue
        nm = b.text() or b.objectName()
        if nm in ("✕", "↑", "↓", "✎"):
            continue
        before = panel_sig(pd)
        nnotes = len(ctrl.notes)
        bb = shoot(pd, f"{next_name()}_panel_{nm}_before.png")
        if nm in ("Supprimer", "Dupliquer", "+ Ajouter un élément"):
            meth = {"Supprimer": "_delete", "Dupliquer": "_duplicate",
                    "+ Ajouter un élément": "_add_elem"}[nm]
            QTimer.singleShot(400, lambda: close_modal(qapp))
            getattr(pd, meth)()
            pump(qapp, 0.4)
            modal = True
        else:
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            pump(qapp, 0.2)
        after = panel_sig(pd)
        ab = shoot(pd, f"{next_name()}_panel_{nm}_after.png")
        record("designer panneaux", nm, "clic",
               "effet observable ou dialog",
               "OK" if (after != before or modal or len(ctrl.notes) > nnotes) else "WARN",
               bb, ab)
    if pd._elements():
        pd._select(0)
        pump(qapp, 0.2)
        before = panel_sig(pd)
        bb = shoot(pd, f"{next_name()}_panel_detail_before.png")
        pd._det_set("fonction", "vehicle.actions.gear.toggle")
        pump(qapp, 0.3)
        after = panel_sig(pd)
        ab = shoot(pd, f"{next_name()}_panel_detail_after.png")
        record("designer panneaux", "détail : fonction par instance", "saisie",
               "fonction de l'instance changée",
               "OK" if after != before else "FAIL", bb, ab)
    pd.close()

    # --- designer d'éléments ---
    ed = sca.ElementDesignerWindow(ctrl)
    ed.resize(920, 640)
    ed.show()
    pump(qapp, 0.4)
    for cb in ed.findChildren(QComboBox):
        if not cb.isVisible():
            continue
        nm = cb.objectName() or cb.currentText()
        before = ed._elem().get("type"), ed._elem().get("fonction")
        bb = shoot(ed, f"{next_name()}_elem_combo_{nm}_before.png")
        idx = cb.currentIndex()
        cb.setCurrentIndex((idx + 1) % max(1, cb.count()))
        pump(qapp, 0.3)
        after = ed._elem().get("type"), ed._elem().get("fonction")
        ab = shoot(ed, f"{next_name()}_elem_combo_{nm}_after.png")
        record("designer éléments", f"combo {nm}", "item suivant",
               "l'élément change", "OK" if after != before else "WARN", bb, ab)
    ed.close()


def validate_web() -> None:
    from playwright.sync_api import sync_playwright
    sca.load_data_from_disk()
    cfg = sca.load_config()
    cfg["layout"] = "MFD Vaisseau"   # layout multi-écrans pour la validation
    sca.save_config(cfg)
    srv = sca.start_connection_server(8099)
    assert srv is not None
    time.sleep(0.3)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 412, "height": 900},
                            has_touch=True, is_mobile=True,
                            device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("http://127.0.0.1:8099/", wait_until="networkidle")
        pg.wait_for_timeout(1000)
        VAL.mkdir(parents=True, exist_ok=True)
        n = len(ROWS) + 1

        def wshot(name):
            path = VAL / name
            pg.screenshot(path=str(path))
            return str(path.relative_to(ROOT))

        # boutons de panneau : clic → toast + action serveur
        # (clic par sélecteur : le polling 8 s rebuilde le DOM, les handles
        # capturés avant un poll seraient détachés)
        n_btn = pg.evaluate("() => document.querySelectorAll('button.el').length")
        for i in range(min(6, n_btn)):
            label = pg.evaluate(
                f"() => document.querySelectorAll('button.el')[{i}]?.textContent") or f"btn{i}"
            before = pg.evaluate("() => document.getElementById('toast').textContent")
            n0 = len(sca.RECENT_ACTIONS)
            bb = wshot(f"{n:03d}_web_btn_{i}_before.png")
            pg.click(f"button.el >> nth={i}")
            pg.wait_for_timeout(400)
            after = pg.evaluate("() => document.getElementById('toast').textContent")
            ab = wshot(f"{n:03d}_web_btn_{i}_after.png")
            ok = after != before and len(sca.RECENT_ACTIONS) > n0
            record("page web", f"bouton {label.strip()}", "clic",
                   "toast + action journalisée", "OK" if ok else "FAIL", bb, ab)
            n += 1
        # flèches de bande : changement de panneau
        before = pg.evaluate("() => document.querySelector('.band .tabs .on')?.textContent")
        bb = wshot(f"{n:03d}_web_band_before.png")
        pg.click(".band .arr >> nth=0")
        pg.wait_for_timeout(400)
        after = pg.evaluate("() => document.querySelector('.band .tabs .on')?.textContent")
        ab = wshot(f"{n:03d}_web_band_after.png")
        record("page web", "flèche de bande", "clic",
               "panneau courant changé",
               "OK" if after != before else "FAIL", bb, ab)
        n += 1
        # swipe : changement d'écran
        before = pg.evaluate("() => document.getElementById('scrName').textContent")
        bb = wshot(f"{n:03d}_web_swipe_before.png")
        pg.evaluate("""() => {
            const t = (x) => new Touch({identifier: 1, target: document.body,
                clientX: x, clientY: 400});
            document.dispatchEvent(new TouchEvent('touchstart',
                {touches: [t(300)], changedTouches: [t(300)], bubbles: true}));
            document.dispatchEvent(new TouchEvent('touchend',
                {touches: [], changedTouches: [t(100)], bubbles: true}));
        }""")
        pg.wait_for_timeout(400)
        after = pg.evaluate("() => document.getElementById('scrName').textContent")
        ab = wshot(f"{n:03d}_web_swipe_after.png")
        record("page web", "swipe", "glissement",
               "écran changé", "OK" if after != before else "WARN", bb, ab)
        n += 1
        # champs d'identification
        before = pg.evaluate("() => localStorage.getItem('scf_nom')")
        bb = wshot(f"{n:03d}_web_nom_before.png")
        pg.fill("#devName", "Pixel Valid")
        pg.wait_for_timeout(400)
        after = pg.evaluate("() => localStorage.getItem('scf_nom')")
        ab = wshot(f"{n:03d}_web_nom_after.png")
        record("page web", "champ nom appareil", "saisie",
               "nom persisté en localStorage",
               "OK" if after == "Pixel Valid" else "FAIL", bb, ab)
        n += 1
        b.close()
    sca.stop_connection_server(srv)


def write_reports() -> None:
    lines = ["# Rapport de validation — StarCommand Fork",
             "",
             f"Généré le {time.strftime('%Y-%m-%d %H:%M')}. "
             f"{len(ROWS)} interactions validées (captures avant/après).",
             "",
             "| Surface | Contrôle | Action | Attendu | Résultat |",
             "|---|---|---|---|---|"]
    for surface, control, action, expected, result, bb, ab in ROWS:
        lines.append(f"| {surface} | {control} | {action} | {expected} | {result} "
                     f"|")
    lines.append("")
    lines.append("## Captures avant / après")
    lines.append("")
    for surface, control, action, expected, result, bb, ab in ROWS:
        lines.append(f"- **{surface} › {control}** ({action}) — {result}")
        lines.append(f"  - avant : `docs-fork/screenshots/validation/{Path(bb).name}`")
        lines.append(f"  - après : `docs-fork/screenshots/validation/{Path(ab).name}`")
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")

    h = ["<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>",
         "<title>Rapport de validation — StarCommand Fork</title>",
         "<style>body{background:#0b0f14;color:#cfe3e8;font-family:system-ui,"
         "sans-serif;margin:24px}table{border-collapse:collapse;width:100%}",
         "th,td{border:1px solid #1f3a4a;padding:6px;font-size:12px;text-align:left}",
         "th{color:#35e0c8}.OK{color:#50dc82}.WARN{color:#ffce54}.FAIL{color:#e0533a}",
         "img{max-width:220px;border:1px solid #1f3a4a;border-radius:6px;margin:4px}",
         "h2{color:#35e0c8}</style></head><body>",
         "<h1>Rapport de validation — StarCommand Fork</h1>",
         f"<p>{len(ROWS)} interactions, généréré le "
         f"{time.strftime('%Y-%m-%d %H:%M')}.</p>",
         "<table><tr><th>Surface</th><th>Contrôle</th><th>Action</th>"
         "<th>Attendu</th><th>Résultat</th><th>Avant</th><th>Après</th></tr>"]
    for surface, control, action, expected, result, bb, ab in ROWS:
        h.append(f"<tr><td>{html.escape(surface)}</td><td>{html.escape(control)}"
                 f"</td><td>{html.escape(action)}</td><td>{html.escape(expected)}"
                 f"</td><td class='{result}'>{result}</td>"
                 f"<td><img src='screenshots/validation/{Path(bb).name}'></td>"
                 f"<td><img src='screenshots/validation/{Path(ab).name}></td></tr>")
    h.append("</table></body></html>")
    REPORT_HTML.write_text("\n".join(h), encoding="utf-8")
    fails = [r for r in ROWS if r[4] == "FAIL"]
    warns = [r for r in ROWS if r[4] == "WARN"]
    print(f"\nRapport : {REPORT_MD.name} / {REPORT_HTML.name} — "
          f"{len(ROWS)} interactions, {len(fails)} échec(s), {len(warns)} avertissement(s).")


def main() -> int:
    import shutil
    backup = ROOT / ".git" / "validate_backup"
    if backup.exists():
        shutil.rmtree(backup)
    backup.mkdir(parents=True)
    for folder in ("layouts", "panels", "elements"):
        shutil.copytree(ROOT / folder, backup / folder)
    cfg = ROOT / "config.json"
    if cfg.exists():
        shutil.copy2(cfg, backup / "config.json")
    try:
        qapp = QApplication(sys.argv)
        qapp.setQuitOnLastWindowClosed(False)
        validate_qt(qapp)
        validate_web()
        write_reports()
    finally:
        for folder in ("layouts", "panels", "elements"):
            shutil.rmtree(ROOT / folder, ignore_errors=True)
            shutil.copytree(backup / folder, ROOT / folder)
        if (backup / "config.json").exists():
            shutil.copy2(backup / "config.json", cfg)
        shutil.rmtree(backup, ignore_errors=True)
    fails = [r for r in ROWS if r[4] == "FAIL"]
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())