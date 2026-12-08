#!/usr/bin/env python3
"""Rapport HTML complet de l'étape 1 : inventaire des pages et contenu attendu.

Pour chaque surface : capture réelle de l'app (grab Qt pour les pages PC et
designers, Playwright pour la page web), annotée de numéros posés sur chaque
élément ; légende associant chaque numéro à l'élément, au contenu attendu, à la
justification (spec du vault ou code) et à un commentaire. Les éléments non
capturables (tray, surfaces back) sont listés avec leur justification.

Sortie : docs-fork/RAPPORT-ETAPE1.html (autonome, images base64)
         docs-fork/screenshots/etape1/NN_<page>_annot.png
"""
from __future__ import annotations

import base64
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as sca  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from PySide6.QtWidgets import (QApplication, QPushButton, QComboBox, QSpinBox,
                               QLineEdit, QCheckBox, QLabel, QWidget)  # noqa: E402
from PySide6.QtCore import QPoint  # noqa: E402

SHOTS = ROOT / "docs-fork" / "screenshots" / "etape1"
RAW = ROOT / ".git" / "etape1_raw"
REPORT = ROOT / "docs-fork" / "RAPPORT-ETAPE1.html"

NUM = 0
LEGEND: list = []   # (page, n, elem, attendu, spec, comment)


def next_n():
    global NUM
    NUM += 1
    return NUM


def add(page, elem, attendu, spec, comment):
    LEGEND.append({"page": page, "n": next_n(), "elem": elem,
                   "attendu": attendu, "spec": spec, "comment": comment})
    return NUM


def font(size=16):
    for path in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def annotate(raw_path: str, out_path: str, marks: list) -> str:
    """marks : [(x, y, n)] en coordonnées de l'image brute."""
    img = Image.open(raw_path).convert("RGB")
    d = ImageDraw.Draw(img)
    f = font(15)
    for x, y, n in marks:
        x, y = int(x), int(y)
        r = 13
        d.ellipse((x - r, y - r, x + r, y + r), fill="#35e0c8",
                  outline="#0a0f14", width=2)
        t = str(n)
        bb = d.textbbox((0, 0), t, font=f)
        d.text((x - (bb[2] - bb[0]) / 2, y - (bb[3] - bb[1]) / 2 - 2), t,
               fill="#0a0f14", font=f)
    SHOTS.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return str(out_path)


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


# --------------------------------------------------------------------------- #
# captures Qt annotées
# --------------------------------------------------------------------------- #
def qt_marks(win: QWidget, targets: list) -> list:
    """targets : [(n, widget)] → coordonnées dans le grab de win."""
    marks = []
    for n, w in targets:
        try:
            if w is None or not w.isVisible():
                continue
            p = w.mapTo(win, QPoint(0, 0))
            marks.append((p.x() + w.width() / 2, p.y() + w.height() / 2, n))
        except RuntimeError:
            continue
    return marks


def find_by_text(parent, texts):
    out = []
    for w in parent.findChildren(QWidget):
        try:
            if not w.isVisible():
                continue
        except RuntimeError:
            continue
        t = (getattr(w, "text", lambda: "")() or w.objectName() or "").strip()
        for want in texts:
            if t == want or t.startswith(want):
                out.append(w)
                break
    return out


def capture_qt(qapp, ctrl, page_name, build, targets_spec):
    """build(win) prépare la surface ; targets_spec : [(clé, textes)] → marks."""
    win = build(ctrl)
    win.resize(760, 940) if page_name in ("main", "settings") else \
        win.resize(1280, 820)
    win.show()
    qapp.processEvents()
    time.sleep(0.5)
    RAW.mkdir(parents=True, exist_ok=True)
    raw = RAW / f"{page_name}_raw.png"
    win.grab().save(str(raw))
    targets = []
    for key, texts in targets_spec:
        ws = find_by_text(win, texts)
        if ws:
            targets.append((key, ws[0]))
    marks = qt_marks(win, targets)
    out = SHOTS / f"{page_name}_annot.png"
    annotate(str(raw), str(out), marks)
    win.close()
    return out, {k: n for (k, _), (_, n) in zip(targets_spec, targets)}


def main():
    qapp = QApplication(sys.argv)
    qapp.setQuitOnLastWindowClosed(False)
    sca.load_data_from_disk()
    ctrl = sca.Controller(qapp)
    ctrl.notes = []
    win = ctrl.window
    win.resize(760, 940)
    win.show()
    qapp.processEvents()
    time.sleep(0.5)

    # ---- P2 page principale ----
    marks = []
    def mk(texts):
        ws = find_by_text(win, texts)
        return ws[0] if ws else None
    t_header = mk(["StarCommand Fork"])
    t_status = win.status_dot
    t_stop = mk(["⏻"])
    t_gear = mk(["btnIcon", "⚙"])
    t_link = None
    t_qr = None
    for w in win.findChildren(QLabel):
        try:
            if not w.isVisible():
                continue
        except RuntimeError:
            continue
        if t_link is None and w.objectName() == "link":
            t_link = w
        if t_qr is None and w.pixmap() is not None:
            t_qr = w
        if t_link and t_qr:
            break
    t_scan = mk(["Scannez"])
    t_combo = win.cmb_layout_main if hasattr(win, "cmb_layout_main") else None
    t_dev = None
    for w in win.findChildren(QSpinBox):
        try:
            if w.isVisible():
                t_dev = w
                break
        except RuntimeError:
            continue
    t_lay = None
    for w in win.findChildren(QLabel):
        try:
            if not w.isVisible():
                continue
        except RuntimeError:
            continue
        t = w.text()
        if t and t[0].isdigit() and " → " in t:
            t_lay = w
            break
    targets = [(t, w) for t, w in
               [(add("P2", "header nom + version", "nom de l'app et version "
                     "affichés en tête de page", "UJ §2 (ASCII header)",
                     "le header porte le nom, la version et l'état du service"),
                 t_header),
                (add("P2", "point d'état + ACTIF/ARRÊTÉ", "point vert ACTIF ou "
                     "rouge ARRÊTÉ selon l'état du service", "UJ §1, §2",
                     "l'état d'allumage est visible en permanence"), t_status),
                (add("P2", "bouton ⏻", "arrêt du service avec popup de "
                     "confirmation ; ferme page + paramètres, designers "
                     "indépendants", "UJ §1 + note vA.0.3",
                     "clic → dialog → stop_service → page masquée"), t_stop),
                (add("P2", "bouton ⚙", "ouvre la page Paramètres dans la même "
                     "fenêtre", "UJ §2, §3", "stacked widget, pas de 2e fenêtre"),
                 t_gear),
                (add("P2", "lien de connexion", "IP locale + port écrits en "
                     "toutes lettres et cliquables", "UJ §2",
                     "le lien sert à connecter un écran externe"), t_link),
                (add("P2", "QR code", "vrai QR encodant le lien de connexion",
                     "UJ §2", "scanner = ouvrir le lien"), t_qr),
                (add("P2", "mention « Scannez ou ouvrez le lien »", "texte "
                     "d'accompagnement du QR", "UJ §2 ASCII", "indique la "
                     "manière de se connecter"), t_scan),
                (add("P2", "rangée appareil connecté (n°, nom, format, taille, "
                     "orientation, enregistrer)", "par appareil : numéro "
                     "éditable, nom, format, taille physique, orientation, "
                     "bouton enregistrer ; ✓ connu + bouton désactivé si déjà "
                     "connu", "UJ §2, §3 ; B-2, B-7, B-8",
                     "la liste reflète connected_devices() + écrans PC"), t_dev),
                (add("P2", "combo layout actif", "sélection du layout actif ; "
                     "attribue les numéros d'écran aux appareils", "UJ §2",
                     "le combo pilote la carte LAYOUT et le deck web"), t_combo),
                (add("P2", "carte LAYOUT (écrans numérotés, noms, ratios, "
                     "puces de panels)", "par écran : numéro, nom "
                     "personnalisé, ratio, puces des panels dans l'ordre ; "
                     "re-rendue au changement de layout", "UJ §2, lexique "
                     "layout ; B-1", "la carte est la copie de l'état du deck"),
                 t_lay)]]
    marks = qt_marks(win, targets)
    RAW.mkdir(parents=True, exist_ok=True)
    raw = RAW / "main_raw.png"
    win.grab().save(str(raw))
    p2 = SHOTS / "P2_main_annot.png"
    SHOTS.mkdir(parents=True, exist_ok=True)
    annotate(str(raw), str(p2), marks)

    # ---- P3 paramètres ----
    win._toggle_settings()
    qapp.processEvents()
    time.sleep(0.4)
    targets = []
    t_min = win.chk_minimized if hasattr(win, "chk_minimized") else None
    t_port = win.port_edit if hasattr(win, "port_edit") else None
    t_test = mk(["Tester"])
    t_apply = mk(["Appliquer"])
    t_pres = win.port_result if hasattr(win, "port_result") else None
    t_ldef = win.cmb_layout_default if hasattr(win, "cmb_layout_default") else None
    t_knom = None
    for w in win.findChildren(QLineEdit):
        try:
            if not w.isVisible():
                continue
        except RuntimeError:
            continue
        txt = w.text()
        if txt and not txt.isdigit():
            t_knom = w
            break
    t_kspin = None
    for w in win.findChildren(QSpinBox):
        try:
            if w.isVisible():
                t_kspin = w
                break
        except RuntimeError:
            continue
    t_kfor = None
    for w in win.findChildren(QPushButton):
        try:
            if w.isVisible() and w.text() == "✕":
                t_kfor = w
                break
        except RuntimeError:
            continue
    t_edl = mk(["Éditeur layout"])
    t_edp = mk(["Éditeur panneaux"])
    t_ede = mk(["Éditeur éléments"])
    targets = [(add("P3", "case « démarrer en mode minimisé »", "cochée : au "
                    "lancement aucune page, seulement le tray", "UJ §1, §3",
                    "l'option est sauvegardée dans config.json"), t_min),
               (add("P3", "champ port numérique", "saisie du port du service "
                     "(chiffres uniquement)", "UJ §3", "validateur entier"), t_port),
               (add("P3", "bouton Tester", "teste la disponibilité du port et "
                     "affiche le résultat", "UJ §3", "label de résultat sous la "
                     "rangée"), t_test),
               (add("P3", "bouton Appliquer", "sauvegarde le nouveau port pour "
                     "les prochains démarrages", "UJ §3", "ctrl.port + config"),
                t_apply),
               (add("P3", "label résultat du test + port actuel", "« ✓ Port X "
                     "disponible. » / « ✗ Port X déjà utilisé. » / « ✗ Port "
                     "invalide » + port en cours", "UJ §3",
                     "retour visuel du test de port"), t_pres),
               (add("P3", "combo layout par défaut à l'allumage", "layout "
                     "appliqué aux prochains démarrages", "UJ §3",
                     "cfg[layout] au boot"), t_ldef),
               (add("P3", "rangée appareil connu (nom familier, n°, oublier)",
                    "nom familier éditable, orientation, numéro d'écran "
                    "attribuable et réattribuable, bouton oublier", "UJ §3 ; "
                    "B-2, B-4, B-5", "la rangée mirror KNOWN_DEVICES"), t_knom),
               (add("P3", "spin n° d'écran d'un appareil connu", "numéro "
                     "d'écran attribuable, numéro par défaut libre pour un "
                     "nouvel appareil", "UJ §2, §3 ; B-5",
                     "your_num côté web suit ce numéro"), t_kspin),
               (add("P3", "bouton oublier (✕)", "retire l'appareil de la liste "
                     "des connus", "UJ §3", "_forget_device"), t_kfor),
               (add("P3", "bouton Ouvrir l'éditeur de layout", "ouvre le "
                     "designer de layout", "UJ §3", "fenêtre indépendante"), t_edl),
               (add("P3", "bouton Ouvrir l'éditeur de panel", "ouvre le "
                     "designer de panneaux", "UJ §3", "fenêtre indépendante"), t_edp),
               (add("P3", "bouton Ouvrir l'éditeur d'élément", "ouvre le "
                     "designer d'éléments", "UJ §3", "fenêtre indépendante"),
                t_ede)]
    marks = qt_marks(win, targets)
    raw = RAW / "settings_raw.png"
    win.grab().save(str(raw))
    p3 = SHOTS / "P3_settings_annot.png"
    annotate(str(raw), str(p3), marks)
    win._toggle_settings()
    qapp.processEvents()

    # ---- P4 designer layout ----
    ld = sca.LayoutDesignerWindow(ctrl)
    ld.resize(1280, 820)
    ld.show()
    qapp.processEvents()
    time.sleep(0.5)
    targets = []
    t_lcomb = ld.cmb_layout if hasattr(ld, "cmb_layout") else None
    t_del = mk_in(ld, ["Supprimer"])
    t_dup = mk_in(ld, ["Dupliquer"])
    t_save = mk_in(ld, ["Enregistrer"])
    t_saveas = mk_in(ld, ["Enregistrer sous"])
    t_fold = None
    for w in ld.findChildren(QPushButton):
        if not w.text() and w.isVisible():
            t_fold = w
            break
    t_scr = None
    for w in ld.findChildren(QLabel):
        try:
            if w.isVisible() and w.text().startswith("#"):
                t_scr = w
                break
        except RuntimeError:
            continue
    t_panel = None
    for w in ld.findChildren(QPushButton):
        try:
            if w.isVisible() and w.text() == "↑":
                t_panel = w
                break
        except RuntimeError:
            continue
    t_sset = None
    for w in ld.findChildren(QComboBox):
        try:
            if w.isVisible() and w.currentText() in ("haut", "bas",
                                                      "gauche", "droite"):
                t_sset = w
                break
        except RuntimeError:
            continue
    t_plus = None
    for w in ld.findChildren(QPushButton):
        try:
            if w.isVisible() and w.text() == "+":
                t_plus = w
                break
        except RuntimeError:
            continue
    t_list = ld.list_widget if hasattr(ld, "list_widget") else None
    t_pouce = ld.edit_pouce if hasattr(ld, "edit_pouce") else None
    t_zoom = ld.lbl_zoom if hasattr(ld, "lbl_zoom") else None
    t_prev = ld.preview
    targets = [(add("P4", "combo de sélection du layout", "le layout "
                    "sélectionné s'ouvre dans l'éditeur", "UJ §4A",
                    "combo des layouts existants"), t_lcomb),
               (add("P4", "bouton Supprimer", "popup de confirmation puis "
                     "suppression du layout ouvert", "UJ §4A",
                     "QMessageBox question"), t_del),
               (add("P4", "bouton Dupliquer", "copie l'état enregistré, popup "
                     "de nom du nouveau layout", "UJ §4A",
                     "duplique l'état save, pas l'éditeur"), t_dup),
               (add("P4", "bouton Enregistrer", "écrase le layout ouvert avec "
                     "les modifications de l'éditeur", "UJ §4A",
                     "hash du dossier layouts modifié"), t_save),
               (add("P4", "bouton Enregistrer sous", "popup de choix de nom ; "
                     "sauve l'état de l'éditeur dans un nouveau layout",
                    "UJ §4A", "nouveau fichier layouts/"), t_saveas),
               (add("P4", "bouton dossier", "ouvre le dossier des layouts dans "
                     "l'explorateur", "UJ §4A", "hors capture"), t_fold),
               (add("P4", "liste des écrans et panels (texte)", "hiérarchie "
                     "écrans → panels en texte dans la bande gauche",
                    "UJ §4A", "la liste mirror l'éditeur"), t_list),
               (add("P4", "boutons par écran (+, dupliquer, ✕)", "+ ajoute un "
                     "panel (popup de sélection), duplique l'écran, ✕ efface "
                     "l'écran avec confirmation si panels", "UJ §4A",
                     "B-13 : + écran restauré"), t_plus),
               (add("P4", "boutons par panel (↑, ↓, ✕)", "réordonne les panels "
                     "d'un écran et supprime un panel", "UJ §4A",
                     "ordre = ordre de la bande web"), t_panel),
               (add("P4", "réglages écran (bande, flèches, noms d'onglets, "
                     "couleurs, nom)", "position de bande haut/bas/gauche/"
                     "droite, type de flèches extrémité/début/fin, visibilité "
                     "des noms, couleur par onglet + couleur unique, nom "
                     "d'écran", "UJ §4A, lexique bande",
                     "champs de l'encart « Écran sélectionné »"), t_sset),
               (add("P4", "réglages rectangle (pouce, ratio, orientation, "
                     "dupliquer, n° écran, nom)", "taille physique en pouce + "
                     "ratio saisissables + tailles connues, orientation, "
                     "dupliquer, numéro d'écran associé, nom du rectangle",
                    "UJ §4A ; B-11, B-15", "l'échelle en pouces est vérifiable "
                    "par la règle"), t_pouce),
               (add("P4", "barre d'outils preview (−, +, Recadrer, Mode, "
                     "label zoom)", "zoom uniformes, recadrer recentre sans "
                     "déplacer, bascule placé ↔ grille, label % et px/pouce",
                    "UJ §4A ; B-12", "recadrer ne déplace pas les écrans entre "
                    "eux"), t_zoom),
               (add("P4", "preview avec rectangles à l'échelle + règle en "
                     "pouces", "rectangles aux tailles physiques, règle tous "
                     "les 5″, preview live et fonctionnelle (bande navigable, "
                     "panels en live), 3\" comme 27\" pleins", "UJ §4A ; "
                     "B-11, B-16", "la preview simule chaque écran"), t_prev)]
    marks = qt_marks(ld, targets)
    raw = RAW / "layout_raw.png"
    ld.grab().save(str(raw))
    p4 = SHOTS / "P4_layout_annot.png"
    annotate(str(raw), str(p4), marks)
    # second état : rectangle sélectionné → réglages rectangle visibles
    ld._sel_rect = 0
    ld._render_settings()
    qapp.processEvents()
    time.sleep(0.3)
    marks33 = qt_marks(ld, [(33, t_pouce)])
    raw = RAW / "layout_rect_raw.png"
    ld.grab().save(str(raw))
    p4b = SHOTS / "P4_layout_rect_annot.png"
    annotate(str(raw), str(p4b), marks33)
    ld.close()

    # ---- P5 designer panneaux ----
    pd = sca.PanelDesignerWindow(ctrl)
    pd.resize(980, 680)
    pd.show()
    qapp.processEvents()
    time.sleep(0.5)
    targets = []
    t_pcomb = pd.cmb if hasattr(pd, "cmb") else None
    t_pdel = mk_in(pd, ["Supprimer"])
    t_pdup = mk_in(pd, ["Dupliquer"])
    t_psave = mk_in(pd, ["Enregistrer"])
    t_psaveas = mk_in(pd, ["Enregistrer sous"])
    t_el = None
    for w in pd.container.findChildren(QLabel):
        t_el = w
        break
    t_elup = None
    for w in pd.container.findChildren(QPushButton):
        if w.text() == "↑":
            t_elup = w
            break
    t_elledel = None
    for w in pd.container.findChildren(QPushButton):
        if w.text() == "✕":
            t_elledel = w
            break
    t_det = None
    for w in pd.findChildren(QLineEdit):
        if w.isVisible() and w is not t_pcomb:
            t_det = w
            break
    t_pprev = pd.preview if hasattr(pd, "preview") else None
    targets = [(add("P5", "combo de sélection du panel", "le panel "
                    "sélectionné s'ouvre dans l'éditeur", "UJ §4A Panel",
                    "combo des panels existants"), t_pcomb),
               (add("P5", "boutons Supprimer / Dupliquer / Enregistrer / "
                     "Enregistrer sous / dossier", "suppression avec popup, "
                     "duplication avec popup de nom, enregistrement du panel "
                     "courant, enregistrement sous, ouverture du dossier des "
                     "panels", "UJ §4A Panel", "un fichier par panel"), t_pdel),
               (add("P5", "liste des éléments du panel (groupe, tri)", "liste "
                     "des éléments triés par groupe, avec insertion depuis la "
                     "bibliothèque", "UJ §4A Panel ; EX-5",
                     "la liste mirror l'éditeur"), t_el),
               (add("P5", "boutons par élément (↑, ↓, ✎, ✕)", "réordonne, "
                     "édite l'élément (fonction par instance), supprime",
                    "UJ §4A Panel ; EX-5", "✎ ouvre le détail par instance"),
                t_elup),
               (add("P5", "détail de l'élément sélectionné (nom, type, "
                     "fonction, kind, unité, couleur, x/y/w/h, min/max)",
                    "redéfinition par instance de chaque paramètre de "
                    "l'élément", "EX-5 ; UJ §4A Panel",
                    "l'instance écrase la bibliothèque par « from »"), t_det),
               (add("P5", "preview du panel (grille live)", "éléments dessinés "
                     "et mis à jour en live, télémétrés", "UJ §4A Panel ; "
                     "EX-6", "la preview est le panneau rendu"), t_pprev)]
    marks = qt_marks(pd, targets)
    raw = RAW / "panel_raw.png"
    pd.grab().save(str(raw))
    p5 = SHOTS / "P5_panel_annot.png"
    annotate(str(raw), str(p5), marks)
    pd.close()

    # ---- P6 designer éléments ----
    ed = sca.ElementDesignerWindow(ctrl)
    ed.resize(980, 680)
    ed.show()
    qapp.processEvents()
    time.sleep(0.5)
    targets = []
    t_ety = ed.cmb_type if hasattr(ed, "cmb_type") else None
    t_fun = ed.cmb_fon if hasattr(ed, "cmb_fon") else None
    combos = [c for c in ed.findChildren(QComboBox) if c.isVisible()]
    if combos:
        t_ety = combos[0]
    if len(combos) > 1:
        t_fun = combos[1]
    t_efield = None
    for w in ed.findChildren(QLineEdit):
        if w.isVisible():
            t_efield = w
            break
    t_eprev = ed.preview if hasattr(ed, "preview") else None
    targets = [(add("P6", "combo type d'élément", "choix du type (bouton, "
                    "slider, afficheur, jauge, voyant, valeur…)", "UJ §1 "
                    "panels ; EX-4", "le type pilote le rendu"), t_ety),
               (add("P6", "combo fonction bindée", "canal de télémétrie ou "
                     "commande, combo éditable", "EX-5, EX-8 ; UJ §1",
                     "la fonction binde l'affichage ou l'action"), t_fun),
               (add("P6", "champs kind / unité / couleur / géométrie / min/max",
                    "kind (bar/value/bool/radial), unité, couleur, x/y/w/h en "
                    "cellules, bornes min/max", "EX-4 ; UJ §1 panels",
                    "champs du détail de l'élément"), t_efield),
               (add("P6", "preview de l'élément télémétrée", "rendu live de "
                     "l'élément avec valeurs du bridge simulé", "EX-6",
                    "la preview suit la télémétrie"), t_eprev)]
    marks = qt_marks(ed, targets)
    raw = RAW / "element_raw.png"
    ed.grab().save(str(raw))
    p6 = SHOTS / "P6_element_annot.png"
    annotate(str(raw), str(p6), marks)
    ed.close()

    ctrl.window.hide()
    win.close()

    # ---- P7 page web ----
    web_marks, web_boxes = web_annotate(ctrl, qapp)

    write_report(p2, p3, p4, p4b, p5, p6, web_marks)
    print(f"Rapport : {REPORT.name} — {NUM} éléments numérotés.")


def mk_in(parent, texts):
    for w in parent.findChildren(QWidget):
        try:
            if not w.isVisible():
                continue
        except RuntimeError:
            continue
        t = (getattr(w, "text", lambda: "")() or "").strip()
        for want in texts:
            if t == want or t.startswith(want):
                return w
    return None


def web_annotate(ctrl, qapp):
    from playwright.sync_api import sync_playwright
    sca.load_data_from_disk()
    cfg = sca.load_config()
    cfg["layout"] = "MFD Vaisseau"
    sca.save_config(cfg)
    srv = sca.start_connection_server(8099)
    assert srv is not None
    time.sleep(0.3)
    marks = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 412, "height": 900},
                            has_touch=True, is_mobile=True,
                            device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("http://127.0.0.1:8099/", wait_until="networkidle")
        pg.wait_for_timeout(1000)
        RAW.mkdir(parents=True, exist_ok=True)
        raw = RAW / "web_raw.png"
        pg.screenshot(path=str(raw))
        specs = [
            ("bande : flèches de navigation", ".band .arr >> nth=0",
             "UJ §1, lexique bande", "flèches gauche/droite (ou haut/bas) pour "
             "passer d'un panel à l'autre"),
            ("bande : cases onglets par panel", ".band .tabs button >> nth=0",
             "UJ §1, lexique bande", "une case par panel, nom/couleur/texte "
             "paramétrables"),
            ("grille : éléments du panel (boutons, jauges, rings, valeurs)",
             "button.el >> nth=0", "EX-4, EX-8 ; 5-Style v1.0.0",
             "tous les types d'éléments rendus bindés sur la télémétrie"),
            ("pied : libellé d'écran #N nom", "#scrName", "lexique layout",
             "le nom d'écran est visible devant l'écran connecté"),
            ("pied : champs nom et taille d'appareil", "#devName", "UJ §2",
             "identification de l'appareil depuis la page"),
        ]
        for label, sel, spec, comment in specs:
            try:
                el = pg.query_selector(sel)
                if el is None:
                    continue
                bb = el.bounding_box()
                if not bb:
                    continue
                n = add("P7", label, comment, spec, comment)
                marks.append((bb["x"] * 2 + bb["width"], bb["y"] * 2 + 4, n))
            except Exception:
                continue
        b.close()
    sca.stop_connection_server(srv)
    out = SHOTS / "P7_web_annot.png"
    SHOTS.mkdir(parents=True, exist_ok=True)
    annotate(str(raw), str(out), marks)
    return out, marks


def write_report(p2, p3, p4, p4b, p5, p6, p7):
    pages = {
        "P1": ("Zone de notification (tray) et cycle de vie",
               "Icône distincte actif/arrêté, clic = ouvrir l'app, menu arrêter "
               "le service, instance unique, arrêt = fermeture page + paramètres "
               "designers indépendants, case minimisé, notifications d'actions.",
               "UJ §1 + note vA.0.3 ; B (retour user)",
               "Non capturable en grab de fenêtre : l'icône vit dans la zone de "
               "notification Windows. Vérifiée par le harness (tray visible, "
               "notifications) et par capture d'écran réelle."),
        "P2": ("Page principale (menu principal)", None, None, None),
        "P3": ("Page Paramètres (même fenêtre)", None, None, None),
        "P4": ("Designer de layout", None, None, None),
        "P5": ("Designer de panneaux", None, None, None),
        "P6": ("Designer d'éléments", None, None, None),
        "P7": ("Page compagnon web (un écran du layout par appareil)",
               None, None, None),
        "P8": ("Contenu MFD de référence",
               "Écrans MFD du jeu à dupliquer en live : configuration, "
               "diagnostics, power management, shields, self status, "
               "configurations → panneaux et canaux par défaut.",
               "3-Elément extrait du jeu.md ; 1-Intentions §Liaison SC ; EX-8",
               "Référence spec : captures MFD du jeu dans "
               "_Docs/01_Projets/003_StarCommand/_Captures/."),
        "P9": ("Surfaces back observables",
               "Routes /api/deck, /api/action, /api/devices, /api/actions, "
               "/api/seedinfo, /report ; dossiers layouts/panels/elements + "
               "config.json ; bridge 41 canaux + 13 commandes ; adaptateurs jeu.",
               "EX-2, EX-7 ; UJ §4A (fichier par entrée)",
               "Non pages : observées par requêtes HTTP et hash de disques "
               "dans le harness."),
    }
    h = ["<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>",
         "<title>Rapport étape 1 — pages et contenu attendu — StarCommand Fork</title>",
         "<style>body{background:#0b0f14;color:#cfe3e8;font-family:system-ui,"
         "sans-serif;margin:24px;max-width:1200px}",
         "h1{color:#35e0c8}h2{color:#7fd6c4;border-bottom:1px solid #1f3a4a}",
         "h3{color:#eafcff}",
         ".blk{border:1px solid #1f3a4a;border-radius:8px;padding:12px;margin:"
         "12px 0;background:#0e141b}",
         ".lab{color:#35e0c8;font-weight:700}",
         "table{border-collapse:collapse;width:100%}",
         "th,td{border:1px solid #1f3a4a;padding:6px;font-size:12px;text-align:"
         "left;vertical-align:top}",
         "th{color:#35e0c8}",
         "img{max-width:100%;border:1px solid #1f3a4a;border-radius:6px}",
         ".n{display:inline-block;min-width:22px;text-align:center;background:"
         "#35e0c8;color:#0a0f14;border-radius:50%;font-weight:700}",
         "</style></head><body>",
         "<h1>Rapport étape 1 — inventaire des pages et contenu attendu</h1>",
         "<p>StarCommand Fork. Chaque surface est capturée réellement, annotée "
         "de numéros posés sur les éléments ; la légende associe chaque numéro "
         "à l'élément, au contenu attendu, à la justification (spec du vault ou "
         "code) et à un commentaire. Méthode : "
         "_Docs/01_Projets/003_StarCommand/7- Méthode de test et de validation.md "
         "§étape 1.</p>"]
    order = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9"]
    imgs = {"P2": p2, "P3": p3, "P4": p4, "P4b": p4b, "P5": p5, "P6": p6,
            "P7": p7}
    for key in order:
        title, attendu, spec, note = pages[key]
        h.append(f"<h2>{key} — {title}</h2>")
        if attendu:
            h.append(f"<div class='blk'><span class='lab'>Contenu attendu :</span> "
                     f"{attendu}<br><span class='lab'>Justification :</span> "
                     f"{spec}<br><span class='lab'>Observation :</span> {note}</div>")
        img = imgs.get(key)
        if img and img.exists():
            h.append(f"<div class='blk'><img src='data:image/png;base64,{b64(img)}"
                     f"' alt='{key}'></div>")
        if key == "P4" and imgs.get("P4b") and imgs["P4b"].exists():
            h.append("<div class='blk'><img "
                     f"src='data:image/png;base64,{b64(imgs['P4b'])}' "
                     "alt='P4 rectangle sélectionné'></div>")
        rows = [r for r in LEGEND if r["page"] == key]
        if rows:
            h.append("<table><tr><th>N°</th><th>Élément</th><th>Contenu attendu"
                     "</th><th>Justification (spec / code)</th><th>Commentaire"
                     "</th></tr>")
            for r in rows:
                h.append(f"<tr><td><span class='n'>{r['n']}</span></td>"
                         f"<td>{r['elem']}</td><td>{r['attendu']}</td>"
                         f"<td>{r['spec']}</td><td>{r['comment']}</td></tr>")
            h.append("</table>")
    h.append("<h2>Couverture de la spec</h2>")
    h.append("<div class='blk'>Le contrôle de couverture exigeant-exigence → "
             "page → état figure dans <code>docs-fork/SPEC-PAGES.md</code> "
             "(section « Contrôle de couverture de la spec »), avec les trous "
             "listés : presets de preview, groupes d'éléments et double preview, "
             "formats/variantes de panels, routines d'action/indication, "
             "fonctions user codées, interrupteur du glissement, reconnaissance "
             "MAC, preset de layout par appareil, événements/haptique de "
             "télémétrie, poignées de redimensionnement.</div>")
    h.append("</body></html>")
    REPORT.write_text("\n".join(h), encoding="utf-8")


if __name__ == "__main__":
    main()