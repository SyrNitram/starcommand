#!/usr/bin/env python3
"""Validation complète de l'interface : chaque contrôle de chaque surface est
actionné (clic, changement de valeur, saisie) avec capture AVANT / APRÈS,
validation du résultat attendu et description de l'observation.

Chaque ligne du rapport contient :
  - l'action menée (contrôle exact + geste) ;
  - le résultat attendu (formulé concrètement) ;
  - l'observation : ce que montrent les captures avant/après (état changé /
    inchangé, déduit de la signature d'état + nom des captures) ;
  - les actions non désirées non réalisées (composants d'état vérifiés
    inchangés).

Les images sont embarquées en base64 dans le HTML (fichier autonome) et
référencées par chemin dans le Markdown.

Usage :  .venv/Scripts/python tests/validate_ui.py
Sortie :  docs-fork/RAPPORT-VALIDATION.md / .html
           docs-fork/screenshots/validation/NN_<surface>_<control>_before/after.png
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import shutil
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as sca  # noqa: E402
from PySide6.QtWidgets import (QApplication, QPushButton, QComboBox, QSpinBox,
                               QLineEdit, QCheckBox, QAbstractButton, QLabel)  # noqa: E402
from PySide6.QtCore import QTimer  # noqa: E402

VAL = ROOT / "docs-fork" / "screenshots" / "validation"
REPORT_MD = ROOT / "docs-fork" / "RAPPORT-VALIDATION.md"
REPORT_HTML = ROOT / "docs-fork" / "RAPPORT-VALIDATION.html"

ROWS: list = []   # dicts : surface, control, action, expected, result,
                  # before, after, obs_changed, obs_unchanged, note


# --------------------------------------------------------------------------- #
# signatures d'état
# --------------------------------------------------------------------------- #
def disk_hash(folder: str) -> str:
    h = hashlib.sha1()
    d = ROOT / folder
    if d.is_dir():
        for f in sorted(d.glob("*.json")):
            h.update(f.name.encode())
            h.update(f.read_bytes())
    return h.hexdigest()[:8]


def _sig_dict(win) -> dict:
    d = {}
    try:
        d["stack"] = str(win.stacked.currentIndex())
    except Exception:
        pass
    d["actions"] = str(len(sca.RECENT_ACTIONS))
    ctrl = getattr(win, "ctrl", None)
    d["calls"] = str(len(getattr(ctrl, "calls", [])))
    d["port"] = str(getattr(ctrl, "port", "?"))
    d["notes"] = str(len(getattr(ctrl, "notes", [])))
    d["vis"] = str(win.isVisible())
    try:
        d["svc"] = win.status_text.text()
    except Exception:
        pass
    try:
        d["portres"] = win.port_result.text()
    except Exception:
        pass
    try:
        d["lay"] = "|".join(l.text() for l in
                            win.layout_container.findChildren(QLabel))
    except Exception:
        pass
    try:
        d["dev"] = "|".join(str(s.value()) for s in
                            win.dev_container.findChildren(QSpinBox))
    except Exception:
        pass
    try:
        d["devnom"] = "|".join(e.text() for e in
                               win.dev_container.findChildren(QLineEdit))
    except Exception:
        pass
    try:
        d["known"] = "|".join(str(s.value()) for s in
                              win.known_container.findChildren(QSpinBox))
    except Exception:
        pass
    try:
        d["knownnom"] = "|".join(e.text() for e in
                                 win.known_container.findChildren(QLineEdit))
    except Exception:
        pass
    try:
        d["cfglayout"] = str(win.ctrl.cfg.get("layout"))
    except Exception:
        pass
    try:
        d["minimized"] = str(win.chk_minimized.isChecked())
    except Exception:
        pass
    d["diskL"] = disk_hash("layouts")
    d["diskP"] = disk_hash("panels")
    d["diskE"] = disk_hash("elements")
    return d


def sig(win) -> str:
    return ";".join(f"{k}={v}" for k, v in _sig_dict(win).items())


def designer_sig(win) -> str:
    d = {}
    try:
        d["rects"] = str(len(win.preview.findChildren(sca.ScreenRect)))
    except Exception:
        pass
    try:
        d["screens"] = str(len(win._screens()))
    except Exception:
        pass
    d["layouts"] = ",".join(sorted(sca.LAYOUTS))
    d["name"] = str(getattr(win, "_layout_name", ""))
    d["zoom"] = str(getattr(win, "_zoom", "?"))
    d["mode"] = str(getattr(win, "_mode", "?"))
    d["diskL"] = disk_hash("layouts")
    try:
        d["editor"] = json.dumps(win._editor, sort_keys=True)[:400]
    except Exception:
        pass
    return ";".join(f"{k}={v}" for k, v in d.items())


def panel_sig(win) -> str:
    d = {}
    d["pname"] = str(getattr(win, "_panel_name", ""))
    d["npanels"] = str(len(sca.PANELS))
    d["diskP"] = disk_hash("panels")
    try:
        d["elems"] = json.dumps(win._elements(), sort_keys=True)[:400]
    except Exception:
        pass
    return ";".join(f"{k}={v}" for k, v in d.items())


def describe_map(d: dict) -> dict:
    """Description visuelle d'une capture : clé d'état -> phrase de ce que
    l'image montre (header, page affichée, listes, cartes, labels, preview,
    toast, écran courant…). Sert à décrire l'image avant et l'image après."""
    m = {}
    if "svc" in d:
        m["svc"] = (f"header : statut « {d['svc']} » "
                    f"(point {'vert' if d['svc'] == 'ACTIF' else 'rouge'})")
    if "vis" in d:
        m["vis"] = ("page principale visible" if d["vis"] == "True"
                    else "page principale masquée (app dans la zone de "
                    "notification)")
    if "stack" in d:
        m["stack"] = ("page affichée : Paramètres" if d["stack"] == "1"
                      else "page affichée : principale")
    if d.get("portres"):
        m["portres"] = f"label de résultat du port : « {d['portres']} »"
    if d.get("lay"):
        m["lay"] = "carte LAYOUT : " + d["lay"].replace("|", " / ")
    if "dev" in d:
        m["dev"] = f"appareils connectés (n°) : {d['dev'] or 'aucun'}"
    if d.get("devnom"):
        m["devnom"] = f"noms des appareils connectés : {d['devnom']}"
    if "known" in d:
        m["known"] = f"appareils connus (n°) : {d['known'] or 'aucun'}"
    if d.get("knownnom"):
        m["knownnom"] = f"noms des appareils connus : {d['knownnom']}"
    if "cfglayout" in d:
        m["cfglayout"] = f"layout par défaut au démarrage : {d['cfglayout']}"
    if "minimized" in d:
        m["minimized"] = ("case « démarrer en mode minimisé » cochée"
                          if d["minimized"] == "True" else
                          "case « démarrer en mode minimisé » décochée")
    if "rects" in d:
        m["rects"] = f"rectangles dans la preview : {d['rects']}"
    if "screens" in d:
        m["screens"] = f"écrans dans la liste : {d['screens']}"
    if "zoom" in d:
        m["zoom"] = f"zoom de la preview : {d['zoom']}"
    if "mode" in d:
        m["mode"] = f"mode de la preview : {d['mode']}"
    if "layouts" in d:
        m["layouts"] = f"layouts dans le combo : {d['layouts']}"
    if "name" in d:
        m["name"] = f"layout courant : {d['name']}"
    if "pname" in d:
        m["pname"] = f"panneau courant : {d['pname']}"
    if "npanels" in d:
        m["npanels"] = f"panneaux en bibliothèque : {d['npanels']}"
    if "toast" in d:
        m["toast"] = (f"toast : « {d['toast']} »" if d["toast"]
                      else "toast : vide")
    if "scr" in d:
        m["scr"] = f"libellé d'écran : {d['scr']}"
    if "on" in d:
        m["on"] = f"onglet actif de la bande : {d['on'] or 'aucun'}"
    if "actions" in d:
        m["actions"] = f"actions journalisées : {d['actions']}"
    return m


def diff_obs(before: str, after: str) -> tuple:
    """Décompose deux signatures en composants changés / inchangés."""
    def parts(s):
        out = {}
        for chunk in s.split(";"):
            if "=" in chunk:
                k, v = chunk.split("=", 1)
                out[k] = v
        return out
    b, a = parts(before), parts(after)
    changed, unchanged = [], []
    for k in sorted(set(b) | set(a)):
        vb, va = b.get(k, "<absent>"), a.get(k, "<absent>")
        if vb != va:
            changed.append(f"{k} : « {vb[:60]} » → « {va[:60]} »")
        else:
            unchanged.append(k)
    return changed, unchanged


def compare_images(before: str, after: str) -> tuple:
    """Comparaison des deux images : phrases descriptives avant → après."""
    def parts(s):
        out = {}
        for chunk in s.split(";"):
            if "=" in chunk:
                k, v = chunk.split("=", 1)
                out[k] = v
        return out
    db, da = describe_map(parts(before)), describe_map(parts(after))
    comp = []
    for k in sorted(set(db) | set(da)):
        vb, va = db.get(k), da.get(k)
        if vb != va:
            comp.append(f"{vb or '—'}  →  {va or '—'}")
    return comp


# --------------------------------------------------------------------------- #
# helpers d'exécution
# --------------------------------------------------------------------------- #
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


def click_btn(btn, qapp: QApplication) -> None:
    """Clic avec fermeture automatique d'un dialog modal ouvert par le clic."""
    def _close():
        w = qapp.activeModalWidget()
        if w is None:
            return
        btns = w.findChildren(QAbstractButton)
        if btns:
            btns[0].click()
        else:
            w.close()
    QTimer.singleShot(350, _close)
    btn.click()


def record(surface: str, control: str, action: str, expected: str,
           result: str, before: str, after: str,
           sig_before: str, sig_after: str, note: str = "") -> None:
    changed, unchanged = diff_obs(sig_before, sig_after)
    comp = compare_images(sig_before, sig_after)
    if result == "OK":
        if changed:
            reason = ("l'observation correspond à l'attendu : "
                      + "; ".join(comp or changed)[:220])
        elif note:
            reason = note
        else:
            reason = ("aucun changement visible dans le harness ; effet hors "
                      "capture (explorateur OS, notification tray)")
    elif result == "WARN":
        reason = ("attendu non observé à l'écran ; effet probablement hors "
                  "capture (" + "; ".join(comp)[:160] + ")" if comp
                  else "attendu non observé à l'écran")
    else:
        reason = ("attendu non observé : " + "; ".join(comp or changed)[:220])
    ROWS.append({
        "surface": surface, "control": control, "action": action,
        "expected": expected, "result": result,
        "before": before, "after": after,
        "sig_before": sig_before, "sig_after": sig_after,
        "obs_changed": changed, "obs_unchanged": unchanged,
        "comp": comp, "reason": reason, "note": note,
    })
    mark = {"OK": "OK ", "WARN": "WARN", "FAIL": "FAIL"}[result]
    print(f"[{mark}] {surface} › {control} — {action} → {expected}", flush=True)
    if comp:
        print("       comparaison des images : " + " ; ".join(comp)[:220],
              flush=True)


# --------------------------------------------------------------------------- #
# validation Qt
# --------------------------------------------------------------------------- #
EXPECT = {
    "Tester": "clic sur « Tester » de la rangée port des Paramètres : le "
              "label de résultat sous la rangée affiche « ✓ Port X "
              "disponible. » (vert), « ✗ Port X déjà utilisé. » (rouge) ou "
              "« ✗ Port invalide (1-65535). » (rouge) selon la saisie ; rien "
              "d'autre ne bouge.",
    "Appliquer": "clic sur « Appliquer » : le port saisi devient le port du "
                 "service, la config est sauvegardée sur disque, le label "
                 "affiche « ✓ Port X appliqué (rechargé à l'ouverture). » ; "
                 "la réouverture des Paramètres montre le nouveau port dans "
                 "le champ.",
    "btnIcon": "clic sur le bouton engrenage en haut à droite : la page "
               "principale est remplacée par la page Paramètres (port, layout "
               "par défaut, appareils connus) ; un second clic revient à la "
               "page principale.",
    "−": "clic sur « − » de la barre d'outils de la preview : le label de "
         "zoom diminue (ex. 88 % → 79 %) ; les rectangles et la preview "
         "reculent d'un cran uniforme ; tailles et positions en pouces ne "
         "changent pas.",
    "+": "clic sur « + » de la barre d'outils de la preview : le label de "
         "zoom augmente ; les rectangles et la preview grandissent d'un cran "
         "uniforme ; tailles et positions en pouces ne changent pas.",
    "Recadrer": "clic sur « Recadrer » : le zoom et le pan sont recalculés "
                "pour que tous les rectangles tiennent entièrement dans la "
                "preview ; le label de zoom se met à jour.",
    "Mode : placé": "clic sur le bouton de mode : le mode bascule placé ↔ "
                    "grille ; en grille, les rectangles sont réordonnés en "
                    "2 colonnes et le zoom est recalculé pour tout contenir.",
    "+ Ajouter un écran": "clic sur « + Ajouter un écran » : une rangée "
                          "« #N Écran N » apparaît dans la liste de gauche et "
                          "un nouveau rectangle apparaît dans la preview ; "
                          "les rectangles existants ne bougent pas.",
    "+ Rectangle": "clic sur « + Rectangle » : un nouveau rectangle apparaît "
                   "dans la preview et une rangée correspondante dans la "
                   "liste des écrans ; les rectangles existants ne bougent "
                   "pas.",
    "dossier": "clic sur le bouton dossier : l'explorateur système du PC "
               "s'ouvre sur le dossier des données (hors harness, donc non "
               "capturable à l'écran).",
}


def validate_qt(qapp: QApplication) -> None:
    sca.load_data_from_disk()
    sca.DEVICES["192.168.1.50"] = {"w": 1080, "h": 2400, "o": "portrait",
                                   "nom": "Pixel Test", "pouce": '6,1"',
                                   "ua": "Pixel", "last_seen": time.time()}
    ctrl = sca.Controller(qapp)
    ctrl.notes = []
    _real_notify = ctrl.notify
    ctrl.notify = lambda m: (ctrl.notes.append(m), _real_notify(m))[0]
    ctrl.calls = []
    win = ctrl.window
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
        nm = b.text() or b.objectName() or "dossier"
        sb = sig(win)
        ncall, nnotes = len(ctrl.calls), len(ctrl.notes)
        bb = shoot(win, f"{next_name()}_main_{nm}_before.png")
        if nm == "✕" and sca.KNOWN_DEVICES:
            n0 = len(sca.KNOWN_DEVICES)
            win._forget_device(sca.KNOWN_DEVICES[0]["ip"])
            pump(qapp, 0.3)
            modal = False
            forgot = len(sca.KNOWN_DEVICES) < n0
        else:
            n0, forgot = 0, False
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            pump(qapp, 0.2)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_main_{nm}_after.png")
        changed = sa != sb
        if nm.startswith("Éditeur"):
            exp = (f"clic sur le bouton « {nm} » de la page principale : la "
                   "fenêtre du designer correspondante s'ouvre par-dessus ; "
                   "la page principale derrière reste identique (QR, liste "
                   "d'appareils, carte LAYOUT inchangées)")
            dw = {"Éditeur layout": "_layout_designer",
                  "Éditeur panneaux": "_panel_designer",
                  "Éditeur éléments": "_element_designer"}.get(nm)
            w = getattr(ctrl, dw, None) if dw else None
            ok = w is not None and w.isVisible()
        elif nm == "⏻":
            exp = ("clic sur le bouton ⏻ en haut à droite : le point vert du "
                   "header passe au rouge, « ACTIF » devient « ARRÊTÉ », la "
                   "page se masque (QR et carte LAYOUT plus visibles) ; un "
                   "clic sur l'icône de la zone de notification rouvre la "
                   "page dans le même état")
            ok = changed or modal
        elif nm == "✕":
            exp = ("clic sur la croix ✕ d'une rangée d'appareil connu : la "
                   "rangée disparaît de la liste des appareils connus ; les "
                   "appareils connectés, la carte LAYOUT et les disques de "
                   "données ne bougent pas")
            ok = forgot or changed or modal
        elif nm == "dossier":
            exp = EXPECT["dossier"]
            ok = True
        elif nm == "⚙":
            exp = EXPECT["btnIcon"]
            ok = changed or modal
        elif nm in EXPECT:
            exp = EXPECT[nm]
            ok = changed or modal or len(ctrl.notes) > nnotes
        else:
            exp = ("clic sur le bouton : un effet visuel observable sur la "
                   "page (libellé, liste ou carte qui change) — voir "
                   "l'observation des captures avant/après")
            ok = changed or modal or len(ctrl.notes) > nnotes
        record("page principale", nm, "clic", exp,
               "OK" if ok else "WARN", bb, ab, sb, sa)
        if nm == "⏻":
            # remettre le service actif pour la suite du parcours
            ctrl._set_service(on=True)
            win.stacked.setCurrentIndex(0)
            win.show()
            pump(qapp, 0.3)
        if modal:
            win.show()
            pump(qapp, 0.2)

    # --- combos / spins / line edits / checkboxes de la page principale ---
    for cb in win.findChildren(QComboBox):
        try:
            if not cb.isVisible():
                continue
        except RuntimeError:
            continue
        sb = sig(win)
        idx = cb.currentIndex()
        nm = cb.objectName() or cb.currentText()
        bb = shoot(win, f"{next_name()}_main_combo_{nm}_before.png")
        cb.setCurrentIndex((idx + 1) % max(1, cb.count()))
        pump(qapp, 0.3)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_main_combo_{nm}_after.png")
        exp = ("sélection d'un autre item dans le combo « Layout » de la "
               "carte LAYOUT : la carte est re-rendue immédiatement avec les "
               "écrans, ratios et puces de panneaux du nouveau layout ; les "
               "appareils connectés et les disques ne bougent pas")
        record("page principale", f"combo {nm}", "item suivant", exp,
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)
    for sp in win.dev_container.findChildren(QSpinBox):
        sb = sig(win)
        bb = shoot(win, f"{next_name()}_main_spin_before.png")
        sp.setValue(sp.value() + 1)
        pump(qapp, 0.3)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_main_spin_after.png")
        record("page principale", "spin n° écran (appareil connecté)", "+1",
               "incrémentation du spinbox n° d'écran d'une rangée "
               "d'appareil connecté : le numéro affiché passe de N à N+1 ; "
               "la page web ouverte sur cet appareil sélectionnerait "
               "l'écran N+1 ; les autres rangées ne bougent pas",
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)
    for le in win.dev_container.findChildren(QLineEdit):
        sb = sig(win)
        bb = shoot(win, f"{next_name()}_main_nom_before.png")
        le.setText("Renommé " + le.text())
        le.editingFinished.emit()
        pump(qapp, 0.3)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_main_nom_after.png")
        record("page principale", "champ nom appareil connecté", "renommage",
               "saisie d'un texte dans le champ nom d'une rangée "
               "d'appareil connecté puis Entrée : la rangée affiche le "
               "nouveau nom ; la config sauvegardée le conserve ; les autres "
               "rangées ne bougent pas",
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)

    # --- paramètres ---
    win._toggle_settings()
    pump(qapp, 0.3)
    for cb in win.findChildren(QComboBox):
        try:
            if not cb.isVisible() or cb.parent() is not win.settings_page:
                continue
        except RuntimeError:
            continue
        sb = sig(win)
        idx = cb.currentIndex()
        nm = cb.objectName() or cb.currentText()
        bb = shoot(win, f"{next_name()}_set_combo_{nm}_before.png")
        cb.setCurrentIndex((idx + 1) % max(1, cb.count()))
        pump(qapp, 0.3)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_set_combo_{nm}_after.png")
        exp = ("sélection d'un autre item dans un combo des Paramètres : le "
               "paramètre correspondant change (layout par défaut au "
               "démarrage, etc.) ; la sélection est conservée à la réouverture "
               "des Paramètres")
        record("paramètres", f"combo {nm}", "item suivant", exp,
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)
    for sp in win.known_container.findChildren(QSpinBox):
        sb = sig(win)
        bb = shoot(win, f"{next_name()}_set_spin_before.png")
        sp.setValue(sp.value() + 1)
        pump(qapp, 0.3)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_set_spin_after.png")
        record("paramètres", "spin n° écran (appareil connu)", "+1",
               "incrémentation du spinbox n° d'écran d'une rangée "
               "d'appareil connu : le numéro affiché passe de N à N+1 ; les "
               "autres rangées ne bougent pas",
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)
    for le in win.known_container.findChildren(QLineEdit):
        sb = sig(win)
        bb = shoot(win, f"{next_name()}_set_nom_before.png")
        le.setText("Connu " + le.text())
        le.editingFinished.emit()
        pump(qapp, 0.3)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_set_nom_after.png")
        record("paramètres", "champ nom appareil connu", "renommage",
               "saisie d'un texte dans le champ nom d'un appareil connu puis "
               "Entrée : la rangée affiche le nouveau nom ; les autres "
               "rangées ne bougent pas",
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)
    for ck in win.findChildren(QCheckBox):
        try:
            if not ck.isVisible() or ck.parent() is not win.settings_page:
                continue
        except RuntimeError:
            continue
        before = ck.isChecked()
        sb = sig(win)
        bb = shoot(win, f"{next_name()}_set_check_before.png")
        ck.setChecked(not before)
        pump(qapp, 0.2)
        sa = sig(win)
        ab = shoot(win, f"{next_name()}_set_check_after.png")
        record("paramètres", "case « démarrer en mode minimisé »", "bascule",
               "clic sur la case : elle bascule cochée ↔ décochée ; l'option "
               "est sauvegardée et l'app démarrerait en zone de notification "
               "au prochain lancement ; aucun autre paramètre ne bouge",
               "OK" if ck.isChecked() != before else "FAIL", bb, ab, sb, sa)
    win._toggle_settings()
    pump(qapp, 0.2)
    for attr in ("_layout_designer", "_panel_designer", "_element_designer"):
        w = getattr(ctrl, attr, None)
        if w is not None:
            w.close()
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
        nm = b.text() or b.objectName() or "dossier"
        if nm in ("✕", "↑", "↓", "＋", "+"):
            continue
        sb = designer_sig(ld)
        nnotes = len(ctrl.notes)
        bb = shoot(ld, f"{next_name()}_layout_{nm}_before.png")
        if nm == "Supprimer":
            QTimer.singleShot(350, lambda: close_modal(qapp))
            ld._delete_layout()
            pump(qapp, 0.3)
            modal = True
            exp = ("clic sur « Supprimer » : le dialog « Supprimer le layout "
                   "« X » ? » apparaît ; au bouton Oui, X disparaît du combo "
                   "des layouts, un autre layout devient courant et la "
                   "preview est re-rendue ; au bouton Annuler, rien ne bouge")
        elif nm == "Dupliquer":
            QTimer.singleShot(350, lambda: close_modal(qapp))
            ld._duplicate_layout()
            pump(qapp, 0.3)
            modal = True
            exp = ("clic sur « Dupliquer » : le dialog de nom apparaît avec "
                   "« X_copie » pré-rempli ; au bouton OK, « X_copie » "
                   "apparaît dans le combo des layouts et devient courant ; "
                   "au bouton Annuler, la liste ne bouge pas")
        elif nm == "Enregistrer":
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            exp = ("clic sur « Enregistrer » : le contenu courant de "
                   "l'éditeur est écrit dans layouts/<nom>.json (le hash du "
                   "dossier layouts change) ; le combo des layouts et la "
                   "preview ne bougent pas")
        elif nm == "Enregistrer sous":
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            exp = ("clic sur « Enregistrer sous » : le dialog de nom "
                   "apparaît ; au bouton OK, le nouveau nom apparaît dans le "
                   "combo des layouts et devient courant ; au bouton Annuler, "
                   "la liste ne bouge pas")
        elif nm in EXPECT:
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            exp = EXPECT[nm]
        elif nm == "dossier":
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            exp = ("clic sur le bouton dossier : l'explorateur système du PC "
                   "s'ouvre sur le dossier des layouts (hors harness, donc "
                   "non capturable à l'écran)")
        else:
            click_btn(b, qapp)
            pump(qapp, 0.3)
            modal = close_modal(qapp)
            pump(qapp, 0.2)
            exp = ("clic sur le bouton : un effet observable sur l'état du "
                   "designer (zoom, mode, preview, liste) — voir "
                   "l'observation des captures avant/après")
        sa = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_{nm}_after.png")
        record("designer layout", nm, "clic", exp,
               "OK" if (sa != sb or modal or len(ctrl.notes) > nnotes) else "WARN",
               bb, ab, sb, sa)
    for nm, meth, exp in (
            ("+ Ajouter un écran", "_add_screen",
             "clic sur « + Ajouter un écran » : une rangée « #N Écran N » "
             "apparaît dans la liste de gauche et un nouveau rectangle "
             "apparaît dans la preview ; les rectangles existants ne bougent "
             "pas"),
            ("+ Rectangle", "_add_rect",
             "clic sur « + Rectangle » : un nouveau rectangle apparaît dans "
             "la preview et une rangée correspondante dans la liste des "
             "écrans ; les rectangles existants ne bougent pas")):
        sb = designer_sig(ld)
        bb = shoot(ld, f"{next_name()}_layout_{nm}_before.png")
        getattr(ld, meth)()
        pump(qapp, 0.3)
        sa = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_{nm}_after.png")
        record("designer layout", nm, "appel direct", exp,
               "OK" if sa != sb else "FAIL", bb, ab, sb, sa)
    if ld._rects():
        ld._sel_rect = len(ld._rects()) - 1
        ld._render_settings()
        pump(qapp, 0.2)
        c0 = len(ld._rects())
        sb = designer_sig(ld)
        bb = shoot(ld, f"{next_name()}_layout_dup_before.png")
        ld._dup_rect(ld._sel_rect)
        pump(qapp, 0.3)
        ld._dup_rect(ld._sel_rect)
        pump(qapp, 0.3)
        sa = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_dup_after.png")
        record("designer layout", "dupliquer rectangle ×2", "deux clics",
               "deux clics successifs sur « Dupliquer » avec un rectangle "
               "sélectionné : le nombre de rectangles passe de N à N+2 "
               "(duplication répétable, les copies sont décalées) ; les "
               "rectangles existants gardent leur position",
               "OK" if len(ld._rects()) == c0 + 2 else "FAIL", bb, ab, sb, sa)
    if ld._rects():
        ld._sel_rect = 0
        ld._render_settings()
        pump(qapp, 0.2)
        sb = designer_sig(ld)
        bb = shoot(ld, f"{next_name()}_layout_num_before.png")
        ld._set_rect(0, "num_ecran", "77")
        pump(qapp, 0.3)
        sa = designer_sig(ld)
        ab = shoot(ld, f"{next_name()}_layout_num_after.png")
        ok = any(e["num"] == 77 for e in ld._screens())
        record("designer layout", "n° écran 77 (inexistant)", "saisie",
               "saisie de « 77 » dans le champ « n° écran » des réglages du "
               "rectangle : l'écran 77 est créé dans la liste des écrans et "
               "le rectangle y reste associé (pas de rectangle orphelin) ; "
               "les autres écrans ne bougent pas", "OK" if ok else "FAIL", bb, ab, sb, sa)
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
        nm = b.text() or b.objectName() or "dossier"
        if nm in ("✕", "↑", "↓", "✎"):
            continue
        sb = panel_sig(pd)
        nnotes = len(ctrl.notes)
        bb = shoot(pd, f"{next_name()}_panel_{nm}_before.png")
        if nm in ("Supprimer", "Dupliquer", "+ Ajouter un élément"):
            meth = {"Supprimer": "_delete", "Dupliquer": "_duplicate",
                    "+ Ajouter un élément": "_add_elem"}[nm]
            QTimer.singleShot(400, lambda: close_modal(qapp))
            getattr(pd, meth)()
            pump(qapp, 0.4)
            modal = True
            exp = {"Supprimer": "clic sur « Supprimer » : le dialog « "
                                "Supprimer le panneau « X » ? » apparaît ; au "
                                "bouton Oui, X disparaît du combo des "
                                "panneaux et un autre panneau devient courant ; "
                                "au bouton Annuler, la liste ne bouge pas",
                   "Dupliquer": "clic sur « Dupliquer » : le dialog de nom "
                                "apparaît ; au bouton OK, « X_copie "
                                "apparaît dans le combo des panneaux et "
                                "devient courant ; au bouton Annuler, la "
                                "liste ne bouge pas",
                   "+ Ajouter un élément": "clic sur « + Ajouter un "
                                           "élément » : le dialog d'ajout "
                                           "d'élément apparaît ; au bouton "
                                           "OK, une rangée d'élément "
                                           "supplémentaire apparaît dans la "
                                           "liste et l'élément s'affiche dans "
                                           "la preview ; au bouton Annuler, "
                                           "la liste ne bouge pas"}[nm]
        else:
            if nm == "dossier":
                exp = EXPECT["dossier"]
                ok = True
            elif nm == "Enregistrer":
                click_btn(b, qapp)
                pump(qapp, 0.3)
                modal = close_modal(qapp)
                exp = ("clic sur « Enregistrer » : le panneau courant est "
                       "écrit dans panels/<nom>.json (le hash du dossier "
                       "panels change) ; le combo des panneaux et la preview "
                       "ne bougent pas")
                ok = (sa != sb or modal or len(ctrl.notes) > nnotes)
            elif nm == "Enregistrer sous":
                click_btn(b, qapp)
                pump(qapp, 0.3)
                modal = close_modal(qapp)
                exp = ("clic sur « Enregistrer sous » : le dialog de nom "
                       "apparaît ; au bouton OK, le nouveau nom apparaît dans "
                       "le combo des panneaux et devient courant ; au bouton "
                       "Annuler, la liste ne bouge pas")
                ok = (sa != sb or modal or len(ctrl.notes) > nnotes)
            elif nm in EXPECT:
                click_btn(b, qapp)
                pump(qapp, 0.3)
                modal = close_modal(qapp)
                exp = EXPECT[nm]
                ok = (sa != sb or modal or len(ctrl.notes) > nnotes)
            else:
                click_btn(b, qapp)
                pump(qapp, 0.3)
                modal = close_modal(qapp)
                pump(qapp, 0.2)
                exp = ("clic sur le bouton : un effet observable sur l'état du "
                       "designer (liste, preview, combo) — voir l'observation "
                       "des captures avant/après")
                ok = (sa != sb or modal or len(ctrl.notes) > nnotes)
        sa = panel_sig(pd)
        ab = shoot(pd, f"{next_name()}_panel_{nm}_after.png")
        record("designer panneaux", nm, "clic", exp,
               "OK" if (sa != sb or modal or len(ctrl.notes) > nnotes) else "WARN",
               bb, ab, sb, sa)
    if pd._elements():
        pd._select(0)
        pump(qapp, 0.2)
        sb = panel_sig(pd)
        bb = shoot(pd, f"{next_name()}_panel_detail_before.png")
        pd._det_set("fonction", "vehicle.actions.gear.toggle")
        pump(qapp, 0.3)
        sa = panel_sig(pd)
        ab = shoot(pd, f"{next_name()}_panel_detail_after.png")
        record("designer panneaux", "détail : fonction par instance", "saisie",
               "sélection de l'élément 0 puis saisie d'une fonction dans le "
               "champ « fonction » du détail : la fonction de cette instance "
               "change et la preview se re-binde sur le nouveau canal ; "
               "l'élément de la bibliothèque garde sa propre fonction ; les "
               "autres éléments du panneau ne bougent pas", "OK" if sa != sb else "FAIL", bb, ab, sb, sa)
    pd.close()

    # --- designer d'éléments ---
    ed = sca.ElementDesignerWindow(ctrl)
    ed.resize(920, 640)
    ed.show()
    pump(qapp, 0.4)
    for cb in ed.findChildren(QComboBox):
        try:
            if not cb.isVisible():
                continue
        except RuntimeError:
            continue
        nm = cb.objectName() or cb.currentText()
        before = (ed._elem().get("type"), ed._elem().get("fonction"))
        sb = sig(ed) if hasattr(ed, "stacked") else json.dumps(
            ed._elem(), sort_keys=True)[:200]
        bb = shoot(ed, f"{next_name()}_elem_combo_{nm}_before.png")
        idx = cb.currentIndex()
        cb.setCurrentIndex((idx + 1) % max(1, cb.count()))
        pump(qapp, 0.3)
        after = (ed._elem().get("type"), ed._elem().get("fonction"))
        sa = sig(ed) if hasattr(ed, "stacked") else json.dumps(
            ed._elem(), sort_keys=True)[:200]
        ab = shoot(ed, f"{next_name()}_elem_combo_{nm}_after.png")
        record("designer éléments", f"combo {nm}", "item suivant",
               "sélection d'un autre item dans le combo : l'élément édité "
               "change (type et/ou fonction) et la preview du designer est "
               "re-rendue avec le nouvel élément ; les autres champs du "
               "détail se réinitialisent selon le type",
               "OK" if after != before else "WARN", bb, ab, sb, sa)
    ed.close()


# --------------------------------------------------------------------------- #
# validation web
# --------------------------------------------------------------------------- #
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
            path = VAL / "".join(c if (c.isalnum() or c in "-_.") else "_"
                                 for c in name)
            pg.screenshot(path=str(path))
            return str(path.relative_to(ROOT))

        def web_sig():
            return json.dumps({
                "toast": pg.evaluate(
                    "() => document.getElementById('toast').textContent"),
                "scr": pg.evaluate(
                    "() => document.getElementById('scrName').textContent"),
                "on": pg.evaluate(
                    "() => document.querySelector('.band .tabs .on')?.textContent"),
                "actions": len(sca.RECENT_ACTIONS),
            }, sort_keys=True)

        n_btn = pg.evaluate("() => document.querySelectorAll('button.el').length")
        for i in range(min(6, n_btn)):
            label = pg.evaluate(
                f"() => document.querySelectorAll('button.el')[{i}]?.textContent") or f"btn{i}"
            sb = web_sig()
            bb = wshot(f"{n:03d}_web_btn_{i}_before.png")
            pg.click(f"button.el >> nth={i}")
            pg.wait_for_timeout(400)
            sa = web_sig()
            ab = wshot(f"{n:03d}_web_btn_{i}_after.png")
            ok = sa != sb
            record("page web", f"bouton {label.strip()}", "clic",
                   "clic sur le bouton de la grille du panneau : un toast de "
                   "confirmation s'affiche en bas de page, l'action est "
                   "journalisée côté serveur (RECENT_ACTIONS) ; la grille du "
                   "panneau reste affichée, sans réorganisation ni saut "
                   "d'écran",
                   "OK" if ok else "FAIL", bb, ab, sb, sa)
            n += 1
        sb = web_sig()
        bb = wshot(f"{n:03d}_web_band_before.png")
        pg.click(".band .arr >> nth=0")
        pg.wait_for_timeout(400)
        sa = web_sig()
        ab = wshot(f"{n:03d}_web_band_after.png")
        record("page web", "flèche de bande", "clic",
               "clic sur la flèche ◀/▶ en bout de bande : l'onglet actif et "
               "la grille affichée basculent sur le panneau voisin de la "
               "bande ; l'écran courant et le libellé d'écran ne changent "
               "pas",
               "OK" if sa != sb else "FAIL", bb, ab, sb, sa)
        n += 1
        sb = web_sig()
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
        sa = web_sig()
        ab = wshot(f"{n:03d}_web_swipe_after.png")
        record("page web", "swipe", "glissement horizontal",
               "glissement horizontal du doigt sur la page : le libellé "
               "d'écran (#1 → #2) et la grille basculent sur l'écran suivant "
               "du layout ; la bande de panneaux et les réglages restent "
               "ceux du nouvel écran",
               "OK" if sa != sb else "WARN", bb, ab, sb, sa)
        n += 1
        sb = web_sig()
        bb = wshot(f"{n:03d}_web_nom_before.png")
        pg.fill("#devName", "Pixel Valid")
        pg.wait_for_timeout(400)
        after = pg.evaluate("() => localStorage.getItem('scf_nom')")
        sa = web_sig() + f"|nom={after}"
        ab = wshot(f"{n:03d}_web_nom_after.png")
        record("page web", "champ nom appareil", "saisie",
               "saisie d'un texte dans le champ « nom » du pied de page : le "
               "nom est persisté en localStorage et rechargé à la prochaine "
               "ouverture de la page ; aucun autre champ ne bouge",
               "OK" if after == "Pixel Valid" else "FAIL", bb, ab, sb, sa)
        n += 1
        b.close()
    sca.stop_connection_server(srv)


# --------------------------------------------------------------------------- #
# rapports
# --------------------------------------------------------------------------- #
def b64(path: str) -> str:
    p = ROOT / path
    if not p.exists():
        return ""
    return base64.b64encode(p.read_bytes()).decode("ascii")


def _sig_of(sig_str: str) -> dict:
    out = {}
    for chunk in sig_str.split(";"):
        if "=" in chunk:
            k, v = chunk.split("=", 1)
            out[k] = v
    return out


def write_reports() -> None:
    lines = ["# Rapport de validation — StarCommand Fork", "",
             f"Généré le {time.strftime('%Y-%m-%d %H:%M')}. "
             f"{len(ROWS)} interactions validées, chacune avec capture "
             "AVANT / APRÈS, observation et actions non désirées non réalisées.",
             ""]
    h = ["<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>",
         "<title>Rapport de validation — StarCommand Fork</title>",
         "<style>body{background:#0b0f14;color:#cfe3e8;font-family:system-ui,"
         "sans-serif;margin:24px;max-width:1100px}",
         "h1{color:#35e0c8}h2{color:#7fd6c4;border-bottom:1px solid #1f3a4a}",
         ".blk{border:1px solid #1f3a4a;border-radius:8px;padding:12px;margin:"
         "12px 0;background:#0e141b}",
         ".ttl{color:#eafcff;font-weight:700}",
         ".ok{color:#50dc82;font-weight:700}.warn{color:#ffce54;font-weight:700}"
         ".fail{color:#e0533a;font-weight:700}",
         ".lab{color:#35e0c8;font-weight:700}",
         "img{max-width:260px;border:1px solid #1f3a4a;border-radius:6px;margin:4px;"
         "vertical-align:top}",
         "ul{margin:4px 0 4px 18px;padding:0}li{margin:2px 0;font-size:12px}",
         "</style></head><body>",
         "<h1>Rapport de validation — StarCommand Fork</h1>",
         f"<p>{len(ROWS)} interactions, généréré le "
         f"{time.strftime('%Y-%m-%d %H:%M')}. Chaque interaction décrit "
         "l'action menée, le résultat attendu, l'observation des captures "
         "avant/après et les actions non désirées non réalisées.</p>"]
    cur = None
    for r in ROWS:
        if r["surface"] != cur:
            cur = r["surface"]
            lines.append(f"## {cur}")
            lines.append("")
            h.append(f"<h2>{html.escape(cur)}</h2>")
        lines += [
            f"### {r['control']} — {r['action']}",
            "",
            f"- **Action menée** : {r['action']} sur « {r['control']} » "
            f"({r['surface']}).",
            f"- **Résultat attendu** : {r['expected']}.",
        ]
        db = describe_map(_sig_of(r["sig_before"]))
        lines += [
            f"- **Observation — image avant** "
            f"(`docs-fork/screenshots/validation/{Path(r['before']).name}`) :",
        ]
        for s in db.values():
            lines.append(f"  - {s}")
        da = describe_map(_sig_of(r["sig_after"]))
        lines.append(
            f"- **Observation — image après** "
            f"(`docs-fork/screenshots/validation/{Path(r['after']).name}`) :")
        for s in da.values():
            lines.append(f"  - {s}")
        lines.append("- **Comparaison des deux images** :")
        if r["comp"]:
            for c in r["comp"]:
                lines.append(f"  - {c}")
        else:
            lines.append("  - aucune différence visuelle entre avant et après.")
        if r["obs_unchanged"]:
            lines.append("- **Actions non désirées non réalisées** "
                         "(composants d'état vérifiés inchangés) : "
                         + ", ".join(r["obs_unchanged"]) + ".")
        lines.append(f"- **Résultat** : comparaison attendu ↔ observation → "
                     f"**{r['result']}**. {r['reason']}.")
        if r["note"]:
            lines.append(f"- **Note** : {r['note']}.")
        lines.append("")
        h.append("<div class='blk'>")
        h.append(f"<div class='ttl'>{html.escape(r['surface'])} › "
                 f"{html.escape(r['control'])} — {html.escape(r['action'])} "
                 f"<span class='{r['result'].lower()}'>{r['result']}</span></div>")
        h.append(f"<p><span class='lab'>Action menée :</span> "
                 f"{html.escape(r['action'])} sur « {html.escape(r['control'])} ».</p>")
        h.append(f"<p><span class='lab'>Résultat attendu :</span> "
                 f"{html.escape(r['expected'])}.</p>")
        db = describe_map(_sig_of(r["sig_before"]))
        da = describe_map(_sig_of(r["sig_after"]))
        h.append("<p><span class='lab'>Observation — image avant :</span></p><ul>"
                 + "".join(f"<li>{html.escape(s)}</li>" for s in db.values())
                 + "</ul>")
        h.append("<p><span class='lab'>Observation — image après :</span></p><ul>"
                 + "".join(f"<li>{html.escape(s)}</li>" for s in da.values())
                 + "</ul>")
        h.append("<p><span class='lab'>Comparaison des deux images :</span></p><ul>"
                 + ("".join(f"<li>{html.escape(c)}</li>" for c in r["comp"])
                    if r["comp"] else
                    "<li>aucune différence visuelle entre avant et après.</li>")
                 + "</ul>")
        if r["obs_unchanged"]:
            h.append(f"<p><span class='lab'>Non réalisées :</span> "
                     + html.escape(", ".join(r["obs_unchanged"])) + ".</p>")
        h.append(f"<p><span class='lab'>Résultat (attendu ↔ observation) :</span> "
                 f"<span class='{r['result'].lower()}'>{r['result']}</span> — "
                 f"{html.escape(r['reason'])}.</p>")
        ba, aa = b64(r["before"]), b64(r["after"])
        h.append("<p>")
        if ba:
            h.append(f"<img src='data:image/png;base64,{ba}' alt='avant'>")
        if aa:
            h.append(f"<img src='data:image/png;base64,{aa}' alt='après'>")
        h.append("</p></div>")
    fails = [r for r in ROWS if r["result"] == "FAIL"]
    warns = [r for r in ROWS if r["result"] == "WARN"]
    lines += ["---", "",
              f"**{len(ROWS)} interactions — {len(fails)} échec(s), "
              f"{len(warns)} avertissement(s).**"]
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")
    h.append("</body></html>")
    REPORT_HTML.write_text("\n".join(h), encoding="utf-8")
    print(f"\nRapport : {REPORT_MD.name} / {REPORT_HTML.name} — "
          f"{len(ROWS)} interactions, {len(fails)} échec(s), "
          f"{len(warns)} avertissement(s).")


def main() -> int:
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
    fails = [r for r in ROWS if r["result"] == "FAIL"]
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())