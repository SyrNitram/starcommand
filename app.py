#!/usr/bin/env python3
"""StarCommand — mock-up · Étape 2 : Menu principal (connexion rapide).

Le menu principal est LA page de connexion rapide :
- lien de connexion (IP locale + port), écrit + cliquable ;
- QR code (vrai) encodant ce lien ;
- liste des appareils connectés (IP, résolution, orientation) — temps réel ;
- icône de paramètres (⚙) qui ouvre le menu de paramètres (point 3, minimal).

Câblé : connexion réseau (serveur local), QR, liste des connectés, bouton ⚙.
Lancement : python app.py (dev)  |  StarCommand.exe (package)
"""
from __future__ import annotations

import json
import os
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import qrcode

import bridge as bridge_mod
from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QIcon, QImage, QPixmap, QIntValidator, QGuiApplication
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
    QDialog,
    QInputDialog,
    QProgressBar,
    QScrollArea,
    QSlider,
    QSplitter,
)


# Fork autonome du mock-up (voir docs-fork/JOURNAL.md) : identité séparée pour
# pouvoir tourner en parallèle de l'original (mutex, serveur local, port).
APP_NAME = "StarCommand Fork"
SUBTITLE = "fork — build autonome"
VERSION = "1.0.0"
PORT = 8091
SINGLE_MUTEX = "StarCommandFork_SingleInstance_Mutex"
SINGLE_SERVER = "StarCommandFork_instance"
DEVICE_TTL = 15  # secondes avant de considérer un appareil déconnecté
# Mock data : layouts (écran -> liste de panneaux)
# --------------------------------------------------------------------------- #
# Modèle de données (mock) : layout -> écrans -> panneaux -> éléments -> fonctions
# --------------------------------------------------------------------------- #
# Types d'éléments + fonctions disponibles (mock)
ELEMENT_TYPES = ["Bouton", "Jauge", "Label", "Slider", "Image", "Texte", "indicator"]
FUNCTIONS = [""] + sorted(bridge_mod.CHANNELS) + sorted(bridge_mod.COMMANDS)

# Contenu par défaut (EX-8) : source unique dans defaults.py ; dumpé en JSON
# (panels/ elements/ layouts/) par tools/write_defaults.py.
from defaults import ELEMENTS, LAYOUTS, PANELS, DATA_REV  # noqa: E402,F401

# (PANELS / ELEMENTS / LAYOUTS par défaut : voir defaults.py, importé plus haut.)

# Mock data : appareils connus (partagés menu principal + paramètres)
KNOWN_DEVICES = [
    {"ip": "192.168.1.50", "nom": "Pixel 8", "orientation": "portrait", "numero": 1, "taille": '6,1"', "format": "1080×2400"},
    {"ip": "192.168.1.51", "nom": "Galaxy Tab", "orientation": "portrait", "numero": 2, "taille": '11"', "format": "1600×2560"},
    {"ip": "192.168.1.61", "nom": "Écran PC", "orientation": "landscape", "numero": 3, "taille": '27"', "format": "2560×1440"},
]


# --------------------------------------------------------------------------- #
# Chemins (gère le mode « gelé » PyInstaller : assets packés vs config stable)
# --------------------------------------------------------------------------- #
def _frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def assets_dir() -> Path:
    if _frozen():
        return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "assets"
    return Path(__file__).resolve().parent / "assets"


def data_dir() -> Path:
    if _frozen():
        base = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "StarCommandFork"
    else:
        base = Path(__file__).resolve().parent
    base.mkdir(parents=True, exist_ok=True)
    return base


def bundled_data_dir(name: str):
    """Dossier de données par défaut embarqué dans le build PyInstaller
    (layouts/panels/elements copiés à la construction). None si absent."""
    if _frozen():
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        p = base / name
        return p if p.is_dir() else None
    return None


def _load_dict_from_dir(d: Path) -> dict:
    """Charge un dictionnaire depuis un dossier de fichiers JSON (clé = nom du fichier)."""
    data = {}
    if d.exists():
        for f in sorted(d.glob("*.json")):
            try:
                data[f.stem] = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                pass
    return data


def _persist_dict(data: dict, d: Path) -> None:
    """Écrit un dictionnaire dans un dossier (un fichier JSON par clé)."""
    try:
        d.mkdir(parents=True, exist_ok=True)
        for name, val in data.items():
            safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "sans_nom"
            (d / f"{safe}.json").write_text(
                json.dumps(val, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def load_data_from_disk() -> None:
    """Charge layouts/panneaux/éléments depuis le disque (source de vérité).
    Si un dossier est vide, il est seedé avec les valeurs par défaut."""
    global LAYOUTS, PANELS, ELEMENTS
    for name, target in (("layouts", "LAYOUTS"), ("panels", "PANELS"), ("elements", "ELEMENTS")):
        d = data_dir() / name
        loaded = _load_dict_from_dir(d)
        if not loaded:
            b = bundled_data_dir(name)
            if b:
                loaded = _load_dict_from_dir(b)
        if loaded:
            if target == "LAYOUTS":
                LAYOUTS = loaded
            elif target == "PANELS":
                PANELS = loaded
            else:
                ELEMENTS = loaded
            _persist_dict(loaded, d)
        else:
            _persist_dict({"LAYOUTS": LAYOUTS, "PANELS": PANELS, "ELEMENTS": ELEMENTS}[target], d)


CONFIG_PATH = data_dir() / "config.json"


def load_config() -> dict:
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def save_config(cfg: dict) -> None:
    try:
        CONFIG_PATH.write_text(
            json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    except Exception:
        pass


# --------------------------------------------------------------------------- #
# Instance unique : un seul StarCommand ; un 2e clic ouvre la fenêtre existante
# --------------------------------------------------------------------------- #
_g_mutex = None  # garde le handle du mutex vivant (libéré à la mort du process)


def _is_second_instance() -> bool:
    """Crée le mutex d'instance unique. True si une instance tourne déjà."""
    global _g_mutex
    if sys.platform == "win32":
        import ctypes

        k32 = ctypes.windll.kernel32
        _g_mutex = k32.CreateMutexW(None, False, SINGLE_MUTEX)
        return k32.GetLastError() == 183  # ERROR_ALREADY_EXISTS
    return False


def _signal_existing_instance() -> bool:
    """Demande à l'instance en cours d'afficher sa fenêtre (simple connexion)."""
    app = QCoreApplication.instance() or QCoreApplication(sys.argv)
    for _ in range(8):
        sock = QLocalSocket()
        sock.connectToServer(SINGLE_SERVER)
        if sock.waitForConnected(250):
            sock.disconnectFromServer()
            sock.deleteLater()
            return True
        sock.deleteLater()
        time.sleep(0.15)
    return False


# --------------------------------------------------------------------------- #
# Connexion locale : serveur web simple + page téléphone quasi vide
# --------------------------------------------------------------------------- #
def local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


DEVICES: dict = {}  # ip -> {w, h, o, ua, last_seen}

# Actions envoyées depuis la page compagnon (démos web / 2e écran).
RECENT_ACTIONS: list = []          # dernières actions, plus récente en tête
_ACTION_HOOK = None                # callable(dict) posé par l'UI si besoin


def set_action_hook(fn):
    """Permet à l'UI (tray/fenêtre) de recevoir les actions du deck web."""
    global _ACTION_HOOK
    _ACTION_HOOK = fn


def _bande(position="haut", fleches="extrémités", onglets_nom=True, couleur="#35e0c8") -> dict:
    return {"position": position, "fleches": fleches,
            "onglets_nom": onglets_nom, "couleur": couleur}


def _rect(x, y, pouce, ratio, orientation, num_ecran, nom) -> dict:
    return {"x": x, "y": y, "pouce": pouce, "ratio": ratio,
            "orientation": orientation, "num_ecran": num_ecran, "nom": nom}


def resolve_element(e: dict) -> dict:
    """Fusionne un élément de panneau avec son modèle de bibliothèque (``from``).

    EX-5 : l'éditeur de panneau peut définir la fonction par instance ; sinon
    l'élément hérite du modèle de la bibliothèque (type, fonction, props).
    """
    src = e.get("from")
    if not src or src not in ELEMENTS:
        return e
    base = dict(ELEMENTS[src])
    base["props"] = dict(base.get("props", {}))
    for k, v in e.items():
        if k != "props":
            base[k] = v
    p = dict(base["props"])
    p.update(e.get("props", {}))
    base["props"] = p
    return base


def _record_action(act: dict) -> None:
    RECENT_ACTIONS.insert(0, act)
    del RECENT_ACTIONS[20:]


def _tray_hook(act: dict) -> None:
    if _ACTION_HOOK:
        try:
            _ACTION_HOOK(act)
        except Exception:
            pass


# Bridge unique de l'app : télémétrie descendante + actions montantes (EX-2).
# Toutes les surfaces (page PC, previews Qt, page web) passent par lui.
BRIDGE = bridge_mod.make_bridge(_record_action, _tray_hook)


def web_dir() -> Path:
    """Dossier des pages web embarquées (compatible PyInstaller onedir)."""
    for base in (Path(__file__).resolve().parent,
                 Path(getattr(sys, "frozen", False) and sys.executable or __file__).resolve().parent):
        d = base / "web"
        if d.is_dir():
            return d
    return Path(__file__).resolve().parent / "web"


def deck_payload() -> bytes:
    """JSON du deck : layout actif + données des panneaux référencés."""
    cfg = load_config()
    name = cfg.get("layout") if cfg.get("layout") in LAYOUTS else (next(iter(LAYOUTS), None))
    data = LAYOUTS.get(name, {}) if name else {}
    used = {p for e in data.get("ecrans", []) for p in e.get("panneaux", [])}
    chans = set()
    panels_out = {}
    for p in sorted(used):
        els = [resolve_element(e) for e in PANELS.get(p, {}).get("elements", [])]
        panels_out[p] = {"elements": els}
        for e in els:
            f = e.get("fonction") or ""
            if f in bridge_mod.CHANNELS:
                chans.add(f)
    return json.dumps({
        "app": APP_NAME,
        "version": VERSION,
        "data_rev": DATA_REV,
        "layout": name,
        "layout_data": data,
        "panels": panels_out,
        "telemetry": BRIDGE.telemetry_for(sorted(chans)),
        "commands": bridge_mod.COMMANDS,
    }, ensure_ascii=False).encode("utf-8")

PHONE_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StarCommand</title>
<style>
  html,body{margin:0;height:100%;background:#0b0f14;color:#cfe3e8;
    font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center}
  .card{text-align:center;padding:20px}
  .ok{color:#50dc82;font-size:64px;line-height:1}
  h1{font-weight:600;letter-spacing:2px;margin:12px 0 6px}
  p{color:#8aa0ab;margin:4px 0}
</style>
</head>
<body>
<div class="card">
  <div class="ok">&#10003;</div>
  <h1>Connect&eacute;</h1>
  <p id="info">&hellip;</p>
</div>
<script>
function report(){
  var dpr = window.devicePixelRatio || 1;
  var w = Math.round(screen.width * dpr);
  var h = Math.round(screen.height * dpr);
  var o = (screen.orientation && screen.orientation.type) || (window.orientation || 0);
  document.getElementById('info').textContent = w + ' \\u00d7 ' + h + ' \\u00b7 ' + o;
  fetch('/report?w='+w+'&h='+h+'&o='+encodeURIComponent(o)+'&ua='+encodeURIComponent(navigator.userAgent));
}
report();
setInterval(report, 5000);
window.addEventListener('resize', report);
if (screen.orientation && screen.orientation.addEventListener)
  screen.orientation.addEventListener('change', report);
</script>
</body>
</html>
"""


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # silence le log HTTP
        pass

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except Exception:
            pass

    def do_GET(self):
        u = urlparse(self.path)
        ip = self.client_address[0]
        if u.path == "/report":
            q = parse_qs(u.query)
            DEVICES[ip] = {
                "w": q.get("w", ["?"])[0],
                "h": q.get("h", ["?"])[0],
                "o": q.get("o", ["?"])[0],
                "nom": q.get("nom", [""])[0].strip(),
                "pouce": q.get("pouce", [""])[0].strip(),
                "ua": q.get("ua", [""])[0],
                "last_seen": time.time(),
            }
            self._send(204, "")
        elif u.path == "/api/actions":
            self._send(200, json.dumps(RECENT_ACTIONS, ensure_ascii=False).encode("utf-8"),
                       "application/json")
        elif u.path == "/api/seedinfo":
            info = {
                "meipass": str(getattr(sys, "_MEIPASS", "")),
                "data_dir": str(data_dir()),
                "bundled_panels": str(bundled_data_dir("panels") or ""),
                "bundled_has": bool(bundled_data_dir("panels")),
                "data_rev": DATA_REV,
                "nav_first": [e.get("nom") for e in
                              PANELS.get("MFD Navigation", {}).get("elements", [])][:4],
                "nav_n": len(PANELS.get("MFD Navigation", {}).get("elements", [])),
                "nav_radials": sum(1 for e in PANELS.get("MFD Navigation", {})
                                   .get("elements", [])
                                   if e.get("props", {}).get("gauge") == "radial"),
                "bundle_nav_n": len(
                    _load_dict_from_dir(bundled_data_dir("panels") or Path("."))
                    .get("MFD Navigation", {}).get("elements", [])),
                "bundle_nav_radials": sum(
                    1 for e in _load_dict_from_dir(bundled_data_dir("panels") or Path("."))
                    .get("MFD Navigation", {}).get("elements", [])
                    if e.get("props", {}).get("gauge") == "radial"),
            }
            self._send(200, json.dumps(info, ensure_ascii=False).encode("utf-8"),
                       "application/json")
        elif u.path == "/api/deck":
            payload = json.loads(deck_payload().decode("utf-8"))
            ip_num = (DEVICES.get(ip) or {}).get("numero")
            if ip_num is None:
                k = next((k for k in KNOWN_DEVICES if k["ip"] == ip), None)
                ip_num = k["numero"] if k else None
            payload["your_num"] = ip_num
            self._send(200, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                       "application/json")
        elif u.path == "/api/devices":
            now = time.time()
            items = [
                {"ip": k, **v} for k, v in DEVICES.items() if now - v["last_seen"] < DEVICE_TTL
            ]
            self._send(200, json.dumps(items), "application/json")
        else:
            # page compagnon (2e écran) : deck des layouts/panneaux
            try:
                page = (web_dir() / "deck.html").read_text(encoding="utf-8")
            except OSError:
                page = PHONE_PAGE
            self._send(200, page)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/api/action":
            try:
                n = int(self.headers.get("Content-Length", 0))
                act = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception:
                act = {}
            act["ip"] = self.client_address[0]
            act["at"] = time.time()
            BRIDGE.send(act)
            self._send(200, '{"ok": true}', "application/json")
        else:
            self._send(404, "")


def _clear_layout(lay) -> None:
    """Vide un layout sans faire apparaitre les widgets orphelins.

    Un widget enfant qui recoit setParent(None) devient top-level et, s'il
    est encore visible, clignote brievement en petite fenetre (bug vA.0.5 :
    'micro fenetre pendant 1s' au clic sur la liste des ecrans). On le cache
    d'abord pour eviter le flash.
    """
    while lay.count():
        it = lay.takeAt(0)
        w = it.widget()
        if w is not None:
            w.hide()
            w.setParent(None)
            w.deleteLater()
        else:
            sub = it.layout()
            if sub is not None:
                _clear_layout(sub)
                sub.deleteLater()

def start_connection_server(port: int = PORT):
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), _Handler)
    except OSError:
        return None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def stop_connection_server(server=None) -> None:
    """Arrête le serveur HTTP de connexion (harnais de validation)."""
    if server is not None:
        try:
            server.shutdown()
            server.server_close()
        except Exception:
            pass


def connected_devices() -> list:
    now = time.time()
    items = [
        {"ip": k, **v} for k, v in DEVICES.items() if now - v["last_seen"] < DEVICE_TTL
    ]
    # B-7 : chaque écran physique du PC est un appareil distinct
    if QGuiApplication.instance() is not None:
        for i, s in enumerate(QGuiApplication.screens()):
            geo = s.geometry()
            items.append({"ip": f"local-{i}", "nom": f"Écran PC {i + 1}",
                          "w": geo.width(), "h": geo.height(),
                          "o": "landscape", "local": True, "last_seen": now})
    return items


def make_qr_pixmap(url: str, size: int = 168) -> QPixmap:
    img = qrcode.make(url).convert("RGBA")
    data = img.tobytes()
    qimg = QImage(data, img.width, img.height, img.width * 4, QImage.Format_RGBA8888)
    return QPixmap.fromImage(qimg).scaled(
        size, size, Qt.KeepAspectRatio, Qt.FastTransformation
    )


# --------------------------------------------------------------------------- #
# Styles (architecture visuelle : cockpit sombre, accent cyan)
# --------------------------------------------------------------------------- #
STYLE = """
* { color: #cfe3e8; font-family: "Segoe UI", "Inter", sans-serif; font-size: 13px; }
QMainWindow, QWidget#root { background: #0b0f14; }
QLabel#title { font-size: 20px; font-weight: 700; color: #eafcff; letter-spacing: 3px; }
QLabel#subtitle { font-size: 11px; color: #5f7480; letter-spacing: 1px; }
QLabel#statusText { font-size: 11px; color: #7fd6c4; letter-spacing: 2px; font-weight: 600; }
QLabel#cardTitle { color: #35e0c8; font-size: 12px; letter-spacing: 3px; font-weight: 700; }
QLabel#link { color: #ffce54; font-size: 14px; font-weight: 600; }
QLabel#hint { color: #6f8390; font-size: 12px; }
QLabel#dev { color: #cfe3e8; font-size: 13px; }
QLabel#empty { color: #4d5f6a; font-size: 12px; font-style: italic; }
QFrame#hline { max-height: 1px; min-height: 1px; background: #1c2530; border: none; }
QFrame#card { background: #10161d; border: 1px solid #1f2a35; border-radius: 10px; }
QFrame#qrframe { background: #ffffff; border-radius: 8px; }
QPushButton#btnIcon {
    background: transparent; border: 1px solid #26313d; border-radius: 8px;
    padding: 4px 10px; font-size: 16px; color: #cfe3e8;
}
QPushButton#btnIcon:hover { background: #141c24; border-color: #35e0c8; }
QPushButton:checked { background: #16323b; border-color: #35e0c8; color: #7ff0dd; }
QPushButton#btnForget { background: transparent; border: 1px solid #3a2222; border-radius: 6px; color: #ff5c5c; font-size: 13px; font-weight: 700; }
QPushButton#btnForget:hover { background: #2a1414; border-color: #ff5c5c; }
QMenu { background: #10161d; border: 1px solid #1f2a35; }
QMenu::item { padding: 6px 20px; }
QMenu::item:selected { background: #16222c; }
QMenu::separator { height: 1px; background: #1c2530; margin: 4px 8px; }
QCheckBox { color: #cfe3e8; padding: 6px 0px; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #35e0c8; border-radius: 3px; background: #0d131a; }
QCheckBox::indicator:checked { background: #35e0c8; }
QGroupBox { color: #cfe3e8; font-weight: 600; border: 1px solid #1f2a35; border-radius: 8px; margin-top: 12px; padding-top: 10px; background: #10161d; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; left: 10px; padding: 0 4px; color: #35e0c8; background: #10161d; }
QScrollArea { background: #0d131a; border: none; }
QScrollArea > QWidget { background: #0d131a; }
QScrollArea > QWidget > QWidget { background: #0d131a; }
QComboBox QAbstractItemView { background: #10161d; color: #cfe3e8; border: 1px solid #1f3a4a; selection-background-color: #1f3a4a; selection-color: #eafcff; }
QToolTip { background: #10161d; color: #cfe3e8; border: 1px solid #1f3a4a; }
QLabel#panel { background: #14222b; border: 1px solid #1f3a4a; border-radius: 6px; padding: 2px 8px; color: #7fd6c4; font-size: 12px; }
QFrame#designerLeft { background: #0d131a; border-right: 1px solid #1f2a35; }
QFrame#designerRight { background: #0b0f14; }
QWidget#previewSurface { background: #080b0f; border: 1px solid #1f2a35; border-radius: 8px; }
QFrame#screenRect { background: #0e1a22; border: 2px solid #35e0c8; border-radius: 6px; }
QScrollBar:vertical { background: #0d131a; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: #1f3a4a; border-radius: 5px; min-height: 24px; }
QScrollBar::handle:vertical:hover { background: #35e0c8; }
QScrollBar:horizontal { background: #0d131a; height: 10px; margin: 0; }
QScrollBar::handle:horizontal { background: #1f3a4a; border-radius: 5px; min-width: 24px; }
QScrollBar::handle:horizontal:hover { background: #35e0c8; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; background: none; border: none; }
QScrollBar::add-page, QScrollBar::sub-page { background: none; }
QFrame#designerTop { background: #0d131a; border-bottom: 1px solid #1f2a35; }
QWidget#band { background: #0a141a; border-radius: 4px; }
QPushButton#tab { background: #14222b; border: 1px solid #1f3a4a; color: #7fd6c4; border-radius: 4px; padding: 2px 6px; font-size: 11px; }
QPushButton#tab:hover { border-color: #35e0c8; color: #35e0c8; }
QPushButton#arrow { background: #14222b; border: 1px solid #1f3a4a; color: #7fd6c4; border-radius: 4px; }
QLabel#panelView { color: #cfe8e2; font-size: 12px; }
QWidget#elem { background: #111820; border: 1px solid #1f3a4a; border-radius: 6px; }
"""


# --------------------------------------------------------------------------- #
# Fenêtre principale — menu principal (connexion rapide)
# --------------------------------------------------------------------------- #
class MainWindow(QMainWindow):
    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(700, 900)
        self.setMinimumSize(620, 700)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(12)

        # --- en-tête : titre + icône paramètres + état du service ---
        header = QHBoxLayout()
        title_block = QVBoxLayout()
        title_block.setSpacing(2)
        title_row = QHBoxLayout()
        title = QLabel(APP_NAME)
        title.setObjectName("title")
        title_row.addWidget(title)
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #50dc82; font-size: 15px;")
        title_row.addWidget(self.status_dot)
        self.status_text = QLabel("ACTIF")
        self.status_text.setObjectName("statusText")
        title_row.addWidget(self.status_text)
        title_row.addStretch(1)
        title_block.addLayout(title_row)
        version = QLabel(f"V {VERSION}")
        version.setObjectName("subtitle")
        title_block.addWidget(version)
        header.addLayout(title_block, 1)
        self.btn_power = QPushButton("⏻")
        self.btn_power.setObjectName("btnIcon")
        self.btn_power.setFixedWidth(40)
        self.btn_power.setToolTip("Arrêter le service")
        self.btn_power.clicked.connect(self.ctrl.confirm_stop)
        header.addWidget(self.btn_power)
        self.btn_settings = QPushButton()
        self.btn_settings.setObjectName("btnIcon")
        self.btn_settings.setFixedWidth(40)
        self.btn_settings.setIcon(QIcon(str(assets_dir() / "icon_gear.png")))
        self.btn_settings.setIconSize(QSize(18, 18))
        self.btn_settings.setToolTip("Paramètres")
        self.btn_settings.clicked.connect(self._toggle_settings)
        header.addWidget(self.btn_settings)
        lay.addLayout(header)

        line = QFrame()
        line.setObjectName("hline")
        lay.addWidget(line)
        # --- vue empilée : menu principal / paramètres (même fenêtre) ---
        self.stacked = QStackedWidget()
        self.stacked.setMinimumHeight(380)
        lay.addWidget(self.stacked, 1)
        main_page = QWidget()
        main_page_lay = QVBoxLayout(main_page)
        main_page_lay.setContentsMargins(0, 0, 0, 0)
        main_page_lay.setSpacing(12)

        # --- carte : connexions (lien + QR côte à côte) ---
        conn = QFrame()
        conn.setObjectName("card")
        conn_lay = QVBoxLayout(conn)
        conn_lay.setContentsMargins(16, 16, 16, 16)
        conn_lay.setSpacing(10)
        conn_title = QLabel("CONNEXIONS")
        conn_title.setObjectName("cardTitle")
        conn_lay.addWidget(conn_title)
        url = f"http://{self.ctrl.ip}:{self.ctrl.port}/"
        conn_row = QHBoxLayout()
        conn_row.setSpacing(12)
        left_block = QVBoxLayout()
        left_block.setSpacing(6)
        link = QLabel(f'<a href="{url}" style="color:#ffce54;">{url}</a>')
        link.setObjectName("link")
        link.setTextFormat(Qt.RichText)
        link.setOpenExternalLinks(True)
        link.setTextInteractionFlags(Qt.TextBrowserInteraction)
        left_block.addWidget(link)
        hint = QLabel("Scannez ou ouvrez le lien")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        left_block.addWidget(hint)
        conn_row.addLayout(left_block, 1)
        qr_wrap = QFrame()
        qr_wrap.setObjectName("qrframe")
        qr_wrap_lay = QVBoxLayout(qr_wrap)
        qr_wrap_lay.setContentsMargins(6, 6, 6, 6)
        qr_label = QLabel()
        qr_label.setPixmap(make_qr_pixmap(url, 120))
        qr_wrap_lay.addWidget(qr_label)
        conn_row.addWidget(qr_wrap, 0, Qt.AlignTop)
        conn_lay.addLayout(conn_row)
        main_page_lay.addWidget(conn)

        # --- carte : appareils connectés ---
        dev = QFrame()
        dev.setObjectName("card")
        dev_lay = QVBoxLayout(dev)
        dev_lay.setContentsMargins(16, 16, 16, 16)
        dev_lay.setSpacing(8)
        self.dev_title = QLabel("ÉCRANS / APPAREILS DÉTECTÉS")
        self.dev_title.setObjectName("cardTitle")
        dev_lay.addWidget(self.dev_title)
        self.dev_container = QVBoxLayout()
        self.dev_container.setSpacing(4)
        dev_lay.addLayout(self.dev_container)
        main_page_lay.addWidget(dev, 0)


        # --- carte : layout actif (sélection + écrans -> panneaux) ---
        lay_card = QFrame()
        lay_card.setObjectName("card")
        lay_card_lay = QVBoxLayout(lay_card)
        lay_card_lay.setContentsMargins(16, 16, 16, 16)
        lay_card_lay.setSpacing(8)
        lay_title_row = QHBoxLayout()
        lay_card_title = QLabel("LAYOUT")
        lay_card_title.setObjectName("cardTitle")
        lay_title_row.addWidget(lay_card_title)
        lay_title_row.addStretch(1)
        self.cmb_layout_main = QComboBox()
        self.cmb_layout_main.addItems(list(LAYOUTS.keys()))
        _def_main = load_config().get("layout")
        if _def_main in LAYOUTS:
            self.cmb_layout_main.setCurrentText(_def_main)
        self.cmb_layout_main.setFixedWidth(170)
        self.cmb_layout_main.currentIndexChanged.connect(self._refresh_layout_lists)
        lay_title_row.addWidget(self.cmb_layout_main)
        lay_card_lay.addLayout(lay_title_row)
        self.layout_container = QVBoxLayout()
        self.layout_container.setSpacing(4)
        lay_card_lay.addLayout(self.layout_container)
        main_page_lay.addWidget(lay_card, 0)
        main_page_lay.addStretch(1)
        self._render_layout_main()
        self._build_settings_page()
        self.stacked.addWidget(main_page)
        self.stacked.addWidget(self.settings_page)
        self.stacked.setCurrentIndex(0)
        self.refresh_devices()

    def refresh_devices(self) -> None:
        _clear_layout(self.dev_container)
        devs = connected_devices()
        self.dev_title.setText(f"ÉCRANS / APPAREILS DÉTECTÉS ({len(devs)})")
        if not devs:
            empty = QLabel("Aucun appareil connecté pour l'instant.")
            empty.setObjectName("empty")
            self.dev_container.addWidget(empty)
            return
        for d in devs:
            row_w = QWidget()
            row = QHBoxLayout(row_w)
            row.setContentsMargins(0, 0, 8, 0)
            row.setSpacing(8)
            known = next((k for k in KNOWN_DEVICES if k["ip"] == d["ip"]), None)
            spin = QSpinBox()
            spin.setRange(0, 99)
            spin.setValue(known["numero"] if known else (d.get("numero") or 0))
            spin.setFixedWidth(64)
            spin.setToolTip("Numéro d'écran (éditable) : quel écran du layout cet appareil affiche")
            spin.valueChanged.connect(lambda v, ip=d["ip"]: self.set_device_num(ip, v))
            row.addWidget(spin)
            nom_edit = QLineEdit(known["nom"] if known else (d.get("nom") or d["ip"]))
            nom_edit.setObjectName("dev")
            nom_edit.setMinimumWidth(90)
            nom_edit.setToolTip("Nom de l'appareil (éditable)")
            nom_edit.editingFinished.connect(
                lambda le=nom_edit, ip=d["ip"]: self.set_device_name(ip, le.text()))
            row.addWidget(nom_edit, 1)
            info_txt = f"{d['w']}×{d['h']} · {d['o']}"
            if d.get("pouce"):
                info_txt += f" · {d['pouce']}"
            info = QLabel(info_txt)
            info.setObjectName("dev")
            row.addWidget(info)
            btn_save_dev = QPushButton()
            btn_save_dev.setObjectName("btnIcon")
            btn_save_dev.setIcon(QIcon(str(assets_dir() / "icon_floppy.png")))
            btn_save_dev.setIconSize(QSize(18, 18))
            btn_save_dev.setFixedWidth(36)
            btn_save_dev.setToolTip("Enregistrer l'appareil dans les appareils connus")
            if known:
                ok = QLabel("✓ connu")
                ok.setObjectName("dev")
                ok.setStyleSheet("color:#50dc82;")
                row.addWidget(ok)
                btn_save_dev.setEnabled(False)
            else:
                btn_save_dev.clicked.connect(lambda _=False, d=d: self._save_device(d))
            row.addWidget(btn_save_dev)
            self.dev_container.addWidget(row_w)
        self.dev_container.addStretch(1)

    def set_device_name(self, ip: str, name: str) -> None:
        """Renomme un appareil connecté ou connu (B-4)."""
        name = name.strip() or ip
        d = DEVICES.get(ip)
        if d is not None:
            d["nom"] = name
        k = next((k for k in KNOWN_DEVICES if k["ip"] == ip), None)
        if k is not None:
            k["nom"] = name
        self.refresh_devices()
        self._render_known_devices()
        self.ctrl.notify(f"Appareil {ip} renommé « {name} ».")

    def set_device_num(self, ip: str, num: int) -> None:
        """Change le n° d'écran d'un appareil : l'appareil affiche aussitôt
        l'écran du layout portant ce numéro (page web au prochain poll)."""
        k = next((k for k in KNOWN_DEVICES if k["ip"] == ip), None)
        if k is not None:
            k["numero"] = int(num)
        d = DEVICES.get(ip)
        if d is not None:
            d["numero"] = int(num)
        self.refresh_devices()
        self._render_known_devices()
        self.ctrl.notify(f"Appareil {ip} → écran n°{num} du layout.")

    def _next_free_num(self) -> int:
        """B-5 : prochain numéro d'écran libre parmi les appareils connus."""
        return max([int(k.get("numero", 0) or 0) for k in KNOWN_DEVICES],
                   default=0) + 1

    def _save_device(self, d: dict) -> None:
        """Ajoute un appareil détecté aux appareils connus (point 2)."""
        if any(k["ip"] == d["ip"] for k in KNOWN_DEVICES):
            self.ctrl.notify("Appareil déjà dans les appareils connus.")
            return
        KNOWN_DEVICES.append({
            "ip": d["ip"],
            "nom": d.get("nom") or d["ip"],
            "orientation": d["o"],
            "numero": self._next_free_num(),   # B-5 : numéro par défaut libre
            "taille": d.get("pouce") or "—",
            "format": f"{d['w']}×{d['h']}",
        })
        self.refresh_devices()
        self._render_known_devices()
        self.ctrl.notify(f"Appareil {d['ip']} ajouté aux appareils connus.")

    # --- page Paramètres (même fenêtre que le menu principal) ---
    def _build_settings_page(self) -> None:
        page = QWidget()
        page.setObjectName("settingsPage")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        inner_lay = QVBoxLayout(inner)
        inner_lay.setContentsMargins(0, 0, 0, 8)
        inner_lay.setSpacing(14)

        # --- carte : paramètres (général + port + layout par défaut) ---
        gen = QFrame()
        gen.setObjectName("card")
        gen_lay = QVBoxLayout(gen)
        gen_lay.setContentsMargins(16, 22, 16, 16)
        gen_lay.setSpacing(10)
        gen_title = QLabel("PARAMÈTRES")
        gen_title.setObjectName("cardTitle")
        gen_lay.addWidget(gen_title)
        self.chk_minimized = QCheckBox("Démarrer en mode minimisé (tray)")
        self.chk_minimized.setChecked(self.ctrl.cfg.get("start_minimized", False))
        self.chk_minimized.toggled.connect(self._set_minimized)
        gen_lay.addWidget(self.chk_minimized)
        port_row = QHBoxLayout()
        port_row.addWidget(QLabel("Port :"))
        self.port_edit = QLineEdit(str(self.ctrl.port))
        self.port_edit.setValidator(QIntValidator(1, 65535, self.port_edit))
        self.port_edit.setFixedWidth(90)
        port_row.addWidget(self.port_edit)
        btn_test = QPushButton("Tester")
        btn_test.setFixedWidth(70)
        btn_test.clicked.connect(self._test_port)
        port_row.addWidget(btn_test)
        btn_apply = QPushButton("Appliquer")
        btn_apply.setFixedWidth(80)
        btn_apply.clicked.connect(self._apply_port)
        port_row.addWidget(btn_apply)
        port_row.addStretch(1)
        gen_lay.addLayout(port_row)
        self.port_result = QLabel("")
        self.port_result.setObjectName("hint")
        self.port_result.setText(f"Port en cours : {self.ctrl.port}")
        gen_lay.addWidget(self.port_result)
        lay_row = QHBoxLayout()
        lay_row.addWidget(QLabel("Layout par défaut au démarrage :"))
        self.cmb_layout_default = QComboBox()
        self.cmb_layout_default.addItems(list(LAYOUTS.keys()))
        self.cmb_layout_default.setCurrentText(self.ctrl.cfg.get("layout", "Cockpit"))
        self.cmb_layout_default.currentTextChanged.connect(self._set_layout)
        lay_row.addWidget(self.cmb_layout_default)
        lay_row.addStretch(1)
        gen_lay.addLayout(lay_row)
        inner_lay.addWidget(gen)

        # --- carte : appareils connus (suppression uniquement) ---
        dev = QFrame()
        dev.setObjectName("card")
        dev_lay = QVBoxLayout(dev)
        dev_lay.setContentsMargins(16, 16, 16, 16)
        dev_lay.setSpacing(8)
        dev_title = QLabel("APPAREILS CONNUS")
        dev_title.setObjectName("cardTitle")
        dev_lay.addWidget(dev_title)
        hint = QLabel("Ajout depuis le menu principal (icône disquette).")
        hint.setObjectName("hint")
        dev_lay.addWidget(hint)
        self.known_container = QVBoxLayout()
        self.known_container.setSpacing(4)
        dev_lay.addLayout(self.known_container)
        dev_lay.addStretch(1)
        inner_lay.addWidget(dev)

        # --- carte : personnalisation (layout, panel, élément) ---
        pers = QFrame()
        pers.setObjectName("card")
        pers_lay = QVBoxLayout(pers)
        pers_lay.setContentsMargins(16, 16, 16, 16)
        pers_lay.setSpacing(10)
        pers_title = QLabel("PERSONALISATION")
        pers_title.setObjectName("cardTitle")
        pers_lay.addWidget(pers_title)
        btn_row = QHBoxLayout()
        self.btn_layouts = QPushButton("Éditeur layout")
        self.btn_layouts.clicked.connect(self.ctrl.open_layout_designer)
        btn_row.addWidget(self.btn_layouts)
        self.btn_panels = QPushButton("Éditeur panneaux")
        self.btn_panels.clicked.connect(self.ctrl.open_panel_designer)
        btn_row.addWidget(self.btn_panels)
        self.btn_elements = QPushButton("Éditeur éléments")
        self.btn_elements.clicked.connect(self.ctrl.open_element_designer)
        btn_row.addWidget(self.btn_elements)
        pers_lay.addLayout(btn_row)
        inner_lay.addWidget(pers)

        inner_lay.addStretch(1)
        scroll.setWidget(inner)
        lay.addWidget(scroll)
        self.settings_page = page
        self._render_known_devices()

    def _set_minimized(self, checked: bool) -> None:
        self.ctrl.cfg["start_minimized"] = checked
        save_config(self.ctrl.cfg)

    def _set_layout(self, name: str) -> None:
        self.ctrl.cfg["layout"] = name
        save_config(self.ctrl.cfg)
        self._render_layout_main()

    def _test_port(self) -> None:
        p = self.port_edit.text().strip()
        if not p.isdigit() or not (1 <= int(p) <= 65535):
            self.port_result.setText("✗ Port invalide (1-65535).")
            self.port_result.setStyleSheet("color: #ff6b6b;")
            return
        if int(p) == self.ctrl.port:
            self.port_result.setText(f"✓ Port {p} déjà actif.")
            self.port_result.setStyleSheet("color: #50dc82;")
            return
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            s.connect(("127.0.0.1", int(p)))
            s.close()
            self.port_result.setText(f"✗ Port {p} déjà utilisé.")
            self.port_result.setStyleSheet("color: #ff6b6b;")
        except Exception:
            self.port_result.setText(f"✓ Port {p} disponible.")
            self.port_result.setStyleSheet("color: #50dc82;")

    def _apply_port(self) -> None:
        p = self.port_edit.text().strip()
        if not p.isdigit() or not (1 <= int(p) <= 65535):
            self.port_result.setText("✗ Port invalide (1-65535).")
            self.port_result.setStyleSheet("color: #ff6b6b;")
            return
        self.ctrl.port = int(p)
        self.ctrl.cfg["port"] = int(p)
        save_config(self.ctrl.cfg)
        self.port_result.setText(f"✓ Port {p} appliqué (rechargé à l'ouverture).")
        self.port_result.setStyleSheet("color: #50dc82;")

    def _render_known_devices(self) -> None:
        _clear_layout(self.known_container)
        if not KNOWN_DEVICES:
            empty = QLabel("Aucun appareil connu.")
            empty.setObjectName("empty")
            self.known_container.addWidget(empty)
            return
        for d in KNOWN_DEVICES:
            row_w = QWidget()
            row = QHBoxLayout(row_w)
            row.setContentsMargins(0, 0, 8, 0)
            row.setSpacing(10)
            spin = QSpinBox()
            spin.setRange(0, 99)
            spin.setValue(int(d["numero"]))
            spin.setFixedWidth(56)
            spin.setToolTip("N° d'écran du layout affiché par cet appareil")
            spin.valueChanged.connect(
                lambda v, ip=d["ip"]: self.set_device_num(ip, v))
            row.addWidget(spin)
            nom_edit = QLineEdit(d["nom"])
            nom_edit.setObjectName("dev")
            nom_edit.setMinimumWidth(90)
            nom_edit.setToolTip("Nom de l'appareil connu (éditable)")
            nom_edit.editingFinished.connect(
                lambda le=nom_edit, ip=d["ip"]: self.set_device_name(ip, le.text()))
            row.addWidget(nom_edit, 1)
            fmt = QLabel(d["format"])
            fmt.setObjectName("dev")
            fmt.setFixedWidth(70)
            row.addWidget(fmt)
            ratio = self._compute_ratio(d["format"])
            if ratio:
                rlbl = QLabel(ratio)
                rlbl.setObjectName("dev")
                rlbl.setFixedWidth(40)
                row.addWidget(rlbl)
            taille = QLabel(d["taille"])
            taille.setObjectName("dev")
            taille.setFixedWidth(48)
            row.addWidget(taille)
            orient = QLabel(d["orientation"])
            orient.setObjectName("dev")
            orient.setFixedWidth(70)
            row.addWidget(orient)
            btn_forget = QPushButton("✕")
            btn_forget.setObjectName("btnForget")
            btn_forget.setFixedSize(28, 28)
            btn_forget.setToolTip("Oublier l'appareil")
            btn_forget.clicked.connect(lambda _=False, ip=d["ip"]: self._forget_device(ip))
            row.addWidget(btn_forget)
            self.known_container.addWidget(row_w)
        self.known_container.addStretch(1)

    def _forget_device(self, ip: str) -> None:
        global KNOWN_DEVICES
        KNOWN_DEVICES = [d for d in KNOWN_DEVICES if d["ip"] != ip]
        self._render_known_devices()

    def _compute_ratio(self, fmt: str) -> str:
        """Calcule le ratio (ex: '1080×2400' -> '9/16') depuis une résolution."""
        try:
            from math import gcd
            parts = fmt.replace("×", "x").split("x")
            if len(parts) == 2:
                w, h = int(parts[0]), int(parts[1])
                g = gcd(w, h)
                return f"{w // g}/{h // g}"
        except Exception:
            pass
        return ""

    def _toggle_settings(self) -> None:
        if self.stacked.currentIndex() == 0:
            self.stacked.setCurrentIndex(1)
            self.btn_settings.setIcon(QIcon())
            self.btn_settings.setText("←")
            self.btn_settings.setToolTip("Retour au menu")
        else:
            self.stacked.setCurrentIndex(0)
            self.btn_settings.setText("")
            self.btn_settings.setIcon(QIcon(str(assets_dir() / "icon_gear.png")))
            self.btn_settings.setToolTip("Paramètres")
    @staticmethod
    def _flow_rows(widgets: list, max_width: int) -> QVBoxLayout:
        """Répartit des widgets en plusieurs lignes quand la largeur manque
        (B-10 : liste de panneaux illisible au-delà de 3 par écran)."""
        rows: list = []
        cur: list = []
        cur_w = 0
        for wgt in widgets:
            wgt.setObjectName("panel")
            cw = wgt.sizeHint().width()
            if cur and cur_w + cw > max_width:
                rows.append(cur)
                cur = []
                cur_w = 0
            cur.append(wgt)
            cur_w += cw + 6
        if cur:
            rows.append(cur)
        lay = QVBoxLayout()
        lay.setContentsMargins(14, 0, 0, 0)
        lay.setSpacing(2)
        for r in rows:
            hl = QHBoxLayout()
            hl.setContentsMargins(0, 0, 0, 0)
            hl.setSpacing(6)
            for c in r:
                hl.addWidget(c)
            hl.addStretch(1)
            lay.addLayout(hl)
        return lay

    def _render_layout_main(self, *args) -> None:
        """Rend la carte LAYOUT (n° -> nom écran -> panneaux)."""
        _clear_layout(self.layout_container)
        layout_data = LAYOUTS.get(self.cmb_layout_main.currentText(), {})
        ecrans = layout_data.get("ecrans", [])
        rectangles = layout_data.get("rectangles", [])
        for ecran in ecrans:
            rect = next((r for r in rectangles if r.get("num_ecran") == ecran["num"]), None)
            ratio = rect.get("ratio", "") if rect else ""
            # deux niveaux : titre écran (jamais tronqué) puis chips panneaux
            row_w = QWidget()
            row = QVBoxLayout(row_w)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(2)
            head = QHBoxLayout()
            head.setContentsMargins(0, 0, 0, 0)
            head.setSpacing(6)
            lbl = QLabel(f'{ecran["num"]} → "{ecran["nom"]}"' + (f"  ({ratio})" if ratio else ""))
            lbl.setObjectName("dev")
            head.addWidget(lbl)
            head.addStretch(1)
            row.addLayout(head)
            chips = self._flow_rows(
                [QLabel(f" {p} ") for p in ecran["panneaux"]], 300)
            row.addLayout(chips)
            self.layout_container.addWidget(row_w)


    def _refresh_layout_lists(self) -> None:
        """Met à jour les listes de layouts (menu principal + paramètres) depuis le disque."""
        global LAYOUTS
        # recharge depuis le disque (source de vérité)
        loaded = _load_dict_from_dir(data_dir() / "layouts")
        if loaded:
            LAYOUTS = loaded
        names = list(LAYOUTS.keys())
        # menu principal
        cur_main = self.cmb_layout_main.currentText()
        self.cmb_layout_main.blockSignals(True)
        self.cmb_layout_main.clear()
        self.cmb_layout_main.addItems(names)
        if cur_main in names:
            self.cmb_layout_main.setCurrentText(cur_main)
        self.cmb_layout_main.blockSignals(False)
        # carte LAYOUT du menu principal : re-render avec le layout choisi
        self._render_layout_main()
        # paramètres
        if hasattr(self, "cmb_layout_default"):
            cur_def = self.cmb_layout_default.currentText()
            self.cmb_layout_default.blockSignals(True)
            self.cmb_layout_default.clear()
            self.cmb_layout_default.addItems(names)
            if cur_def in names:
                self.cmb_layout_default.setCurrentText(cur_def)
            self.cmb_layout_default.blockSignals(False)
        self._render_layout_main()
    def hide_to_tray(self) -> None:
        self.hide()
        self.ctrl.notify("Page fermée — StarCommand reste actif dans la zone de notification.")

    def closeEvent(self, event) -> None:  # fermer la page ≠ fermer l'app
        event.ignore()
        self.hide_to_tray()


# --------------------------------------------------------------------------- #
# Fenêtre de paramètres (point 3 — minimal pour l'instant)
# --------------------------------------------------------------------------- #
class RadialGauge(QWidget):
    """Jauge radiale : arc 270° + rond (knob) en bout de course + valeur au centre.

    Paramètres par élément (props) : gauge="radial", unit, min, max, show.
    Garde le style cockpit : arc de fond #1f3a4a, arc de valeur couleur,
    knob rond, texte centré clair.
    """

    def __init__(self, nom: str, color: str, unit: str = "", vmin: float = 0,
                 vmax: float = 100, value: float = 0, show: str = "val",
                 parent=None):
        super().__init__(parent)
        self._nom = nom
        self._color = color
        self._unit = unit
        self._min = float(vmin)
        self._max = float(vmax)
        self._v = float(value)
        self._show = show

    def set_value(self, v: float) -> None:
        self._v = float(v)
        self.update()

    def paintEvent(self, event) -> None:
        from PySide6.QtGui import QPainter, QPen, QColor, QFont, QBrush
        from PySide6.QtCore import QRectF, QPointF, Qt as QtNS
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        if w < 8 or h < 8:
            return
        d = min(w, h) * 0.86
        rect = QRectF((w - d) / 2, (h - d) / 2, d, d)
        lw = max(2, int(d * 0.10))
        # arc de fond (270°, de 45° dans le sens antihoraire)
        pen = QPen(QColor("#1f3a4a"), lw)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, 45 * 16, 270 * 16)
        # arc de valeur
        span = max(0.0, min(1.0, (self._v - self._min) / max(1e-6, self._max - self._min)))
        pen = QPen(QColor(self._color), lw)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, 45 * 16, int(270 * span) * 16)
        # knob : rond en bout de course
        import math as _m
        ang = _m.radians(45 + 270 * span)
        cx, cy = rect.center().x(), rect.center().y()
        r = d / 2 - lw / 2
        kx = cx + r * _m.cos(ang)
        ky = cy - r * _m.sin(ang)
        kr = max(2.5, d * 0.075)
        p.setBrush(QBrush(QColor(self._color)))
        p.setPen(QPen(QColor("#0a0f14"), 1))
        p.drawEllipse(QPointF(kx, ky), kr, kr)
        # texte central : valeur + unité (ou val/max, %)
        if self._show == "valmax":
            txt = f"{self._v:g}/{self._max:g}"
        elif self._show == "pct":
            txt = f"{span * 100:.0f}%"
        else:
            txt = f"{self._v:g}{self._unit}"
        fs = max(7, int(d * 0.24))
        f = QFont()
        f.setPixelSize(fs)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#cfe3e8"))
        p.drawText(rect, QtNS.AlignCenter, txt)
        p.end()


class PanelGridWidget(QWidget):
    """Rend un panneau comme une grille de contrôle.

    Chaque élément est positionné selon ses coordonnées grille (x, y, w, h)
    stockées dans props, et rendu selon son type :
      - button / Bouton       -> QPushButton
      - indicator/bar, Jauge  -> label + jauge (QProgressBar)
      - indicator/bool        -> label + LED
      - indicator/value       -> pastille d'annonciateur (nom + état)
      - Slider / Label / autre-> label

    Modes de taille :
      - fixe   : cellule de `cell` px, taille fixe cols*cell x rows*cell ;
      - fit    : la grille remplit le parent ; les cellules s'étirent pour
                 couvrir tout l'espace (rendu "écran MFD" dans la preview).
    """

    def __init__(self, panel: dict, cell: int = 46, parent=None, fit: bool = False,
                 max_cell: int = 0, telemetry: dict | None = None,
                 on_action=None, fscale: float = 1.0):
        super().__init__(parent)
        self._cell = max(10, int(cell))
        self._max_cell = max(0, int(max_cell))
        self._fit = fit
        self._fscale = max(0.3, float(fscale))
        self._items: list = []
        self._telemetry = telemetry or {}
        self._on_action = on_action
        self._displays: list = []   # (kind, widget, element) pour le rafraîchissement
        self.panel = panel
        self._build()
        if self._telemetry:
            self._timer = QTimer(self)
            self._timer.setInterval(1000)
            self._timer.timeout.connect(self._refresh_values)
            self._timer.start()
            self._refresh_values()

    def _tel(self, e: dict):
        """Valeur télémétrie d'un élément (canal = sa fonction), sinon dérivée."""
        f = e.get("fonction") or ""
        if f and f in self._telemetry:
            return self._telemetry[f]
        if not f:
            return None
        h = 2166136261
        for c in f:
            h ^= ord(c)
            h = (h * 16777619) & 0xFFFFFFFF
        return round(20 + (h & 0xFFFFFFFF) / 4294967295.0 * 60, 1)

    def _emit(self, e: dict, value=None) -> None:
        if self._on_action:
            try:
                self._on_action(e, value)
            except Exception:
                pass

    def _lbl_fs(self, base: int = 10) -> int:
        """Taille de police des libellés, mise à l'échelle du zoom de la
        preview (B-17 : les textes suivent le rectangle, pas la page)."""
        return max(7, int(base * self._fscale))

    @staticmethod
    def _ring_style(color: str, on: bool) -> str:
        if on:
            return (f"border-radius:9px; border:2px solid {color}; "
                    f"background:qradialgradient(cx:0.5, cy:0.5, radius:0.6, "
                    f"center:0.5,0.5, focal:0.5,0.5, stop:0 {color}, stop:1 #0d131a);")
        return ("border-radius:9px; border:2px solid #39241f; "
                "background:#0d131a;")

    def _fmt(self, e: dict, v) -> str:
        p = e.get("props", {})
        unit = p.get("unit", "")
        show = p.get("show", "val")
        lo, hi = float(p.get("min", 0) or 0), float(p.get("max", 100) or 100)
        if show == "valmax":
            return f"{v:g}/{hi:g}{unit}"
        if show == "pct":
            return f"{(v - lo) / max(1e-6, hi - lo) * 100:.0f}%"
        return f"{v:g}{unit}"

    def _refresh_values(self) -> None:
        for kind, wgt, e in self._displays:
            v = self._tel(e)
            if v is None:
                continue
            if kind == "bar":
                wgt.setValue(int(v))
            elif kind == "barval":
                wgt.setText(self._fmt(e, v))
            elif kind == "radial":
                wgt.set_value(v)
            elif kind == "bool":
                color = e.get("props", {}).get("color") or "#35e0c8"
                wgt.setStyleSheet(self._ring_style(color, bool(v)))
            elif kind == "value":
                wgt.setText(self._fmt(e, v))

    def _build(self):
        els = [resolve_element(e) for e in self.panel.get("elements", [])]
        cols = max([int(e.get("props", {}).get("x", 0)) + int(e.get("props", {}).get("w", 1)) for e in els] or [1])
        rows = max([int(e.get("props", {}).get("y", 0)) + int(e.get("props", {}).get("h", 1)) for e in els] or [1])
        self._cols, self._rows = cols, rows
        self._items = []
        self.setStyleSheet("background:#0a0f14; border:1px solid #1f3a4a; border-radius:6px;")
        for e in els:
            p = e.get("props", {})
            x, y = int(p.get("x", 0)), int(p.get("y", 0))
            w, h = int(p.get("w", 1)), int(p.get("h", 1))
            wgt = self._make_element(e)
            wgt.setParent(self)
            self._items.append((wgt, x, y, w, h))
        if not self._fit:
            self.setFixedSize(cols * self._cell, rows * self._cell)
            self._place(self._cell)
        else:
            self._relayout()

    def _place(self, cw: int, ch: int | None = None):
        ch = cw if ch is None else ch
        for wgt, x, y, w, h in self._items:
            wgt.setGeometry(x * cw + 3, y * ch + 3,
                            max(8, w * cw - 6), max(8, h * ch - 6))
        self._scale_fonts()

    def _scale_fonts(self) -> None:
        """Les textes suivent la taille des cellules (ni minuscules figés,
        ni textes qui grossissent au dézoom)."""
        for kind, wgt, e in self._displays:
            if kind in ("value", "barval"):
                fs = max(8, min(40, int(min(wgt.width(), wgt.height()) * 0.34)))
                f = wgt.font()
                f.setPixelSize(fs)
                f.setBold(True)
                wgt.setFont(f)

    def _relayout(self):
        if not self._fit:
            return
        avail_w = max(10, self.width() - 8)
        avail_h = max(10, self.height() - 8)
        cw = int(avail_w / max(1, self._cols))
        ch = int(avail_h / max(1, self._rows))
        if self._max_cell:
            cw = min(cw, self._max_cell)
            ch = min(ch, self._max_cell)
        # recentre la grille si des cellules bornes ont été appliquées
        ox = max(0, (self.width() - cw * self._cols) // 2)
        oy = max(0, (self.height() - ch * self._rows) // 2)
        for wgt, x, y, w, h in self._items:
            wgt.setGeometry(ox + x * cw + 3, oy + y * ch + 3,
                            max(8, w * cw - 6), max(8, h * ch - 6))
        self._scale_fonts()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._fit:
            self._relayout()

    def _make_element(self, e: dict) -> QWidget:
        t = e.get("type", "")
        kind = e.get("props", {}).get("kind", "")
        nom = e.get("nom", "?")
        color = e.get("props", {}).get("color") or "#35e0c8"
        if t in ("button", "Bouton"):
            b = QPushButton(nom)
            b.setStyleSheet(
                f"QPushButton {{ background:#10161d; color:#cfe3e8; border:1px solid {color}; "
                f"border-radius:4px; font-weight:700; font-size:11px; }}"
                f"QPushButton:hover {{ background:#1f3a4a; }}"
            )
            b.clicked.connect(lambda _=False, e=e: self._emit(e, None))
            return b
        if t in ("indicator", "Jauge") and (kind == "bar" or t == "Jauge"):
            if e.get("props", {}).get("gauge") == "radial":
                g = RadialGauge(nom, color, e.get("props", {}).get("unit", ""),
                                e.get("props", {}).get("min", 0),
                                e.get("props", {}).get("max", 100),
                                self._tel(e) or 0,
                                e.get("props", {}).get("show", "val"))
                self._displays.append(("radial", g, e))
                return g
            w = QWidget()
            w.setStyleSheet("background:#0d131a; border:1px solid #1f3a4a; border-radius:4px;")
            lay = QVBoxLayout(w)
            lay.setContentsMargins(6, 4, 6, 4)
            lay.setSpacing(2)
            lbl = QLabel(nom)
            lbl.setStyleSheet(f"color:#7fd6c4; font-size:{self._lbl_fs()}px; font-weight:700;")
            lay.addWidget(lbl)
            bar = QProgressBar()
            bar.setValue(int(self._tel(e) or 0))
            bar.setFixedHeight(12)
            bar.setTextVisible(False)
            bar.setStyleSheet(
                f"QProgressBar {{ background:#0a0f14; border:none; border-radius:2px; }}"
                f"QProgressBar::chunk {{ background:{color}; border-radius:2px; }}"
            )
            lay.addWidget(bar)
            show = e.get("props", {}).get("show", "")
            if show in ("val", "valmax", "pct"):
                vl = QLabel("")
                vl.setStyleSheet("color:#cfe3e8; font-weight:700;")
                lay.addWidget(vl)
                self._displays.append(("barval", vl, e))
            self._displays.append(("bar", bar, e))
            return w
        if t == "indicator" and kind == "value":
            # encart de valeur : nom + grand chiffre + ligne d'accompagnement
            w = QWidget()
            w.setStyleSheet(
                f"background:#0d131a; border:1px solid {color}; border-radius:4px;")
            lay = QVBoxLayout(w)
            lay.setContentsMargins(4, 2, 4, 2)
            lay.setSpacing(1)
            lbl = QLabel(nom)
            lbl.setStyleSheet(f"color:{color}; font-size:{self._lbl_fs()}px; font-weight:700;")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setWordWrap(True)
            lay.addWidget(lbl)
            val = QLabel("")
            val.setStyleSheet("color:#cfe3e8; font-weight:700;")
            val.setAlignment(Qt.AlignCenter)
            lay.addWidget(val, 1)
            self._displays.append(("value", val, e))
            if e.get("props", {}).get("bar"):
                bar = QProgressBar()
                bar.setTextVisible(False)
                bar.setFixedHeight(6)
                bar.setStyleSheet(
                    f"QProgressBar {{ background:#0a0f14; border:none; border-radius:2px; }}"
                    f"QProgressBar::chunk {{ background:{color}; border-radius:2px; }}")
                lay.addWidget(bar)
                self._displays.append(("bar", bar, e))
            return w
        if t == "indicator" and kind == "bool":
            w = QWidget()
            w.setStyleSheet("background:#0d131a; border:1px solid #1f3a4a; border-radius:4px;")
            lay = QVBoxLayout(w)
            lay.setContentsMargins(6, 4, 6, 4)
            lay.setSpacing(2)
            lbl = QLabel(nom)
            lbl.setStyleSheet(f"color:#7fd6c4; font-size:{self._lbl_fs()}px; font-weight:700;")
            lay.addWidget(lbl)
            led = QLabel("")
            led.setFixedSize(18, 18)
            on = bool(self._tel(e))
            led.setStyleSheet(self._ring_style(color, on))
            lay.addWidget(led, 0, Qt.AlignCenter)
            self._displays.append(("bool", led, e))
            return w
        if t in ("slider", "Slider"):
            w = QWidget()
            w.setStyleSheet("background:#0d131a; border:1px solid #1f3a4a; border-radius:4px;")
            lay = QVBoxLayout(w)
            lay.setContentsMargins(6, 4, 6, 4)
            lay.setSpacing(2)
            lbl = QLabel(nom)
            lbl.setStyleSheet(f"color:{color}; font-size:{self._lbl_fs()}px; font-weight:700;")
            lay.addWidget(lbl)
            s = QSlider(Qt.Horizontal)
            s.setRange(int(e.get("props", {}).get("min", 0)),
                       int(e.get("props", {}).get("max", 100)))
            s.setValue(int(self._tel(e) or 50))
            s.sliderMoved.connect(
                lambda v, e=e: self._emit(e, v))
            lay.addWidget(s)
            self._displays.append(("bar", s, e))
            return w
        # défaut : label
        w = QWidget()
        w.setStyleSheet("background:#0d131a; border:1px solid #1f3a4a; border-radius:4px;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 4, 6, 4)
        lay.addWidget(QLabel(nom))
        return w

# --------------------------------------------------------------------------- #
# Designer de layout (point 4A)
# --------------------------------------------------------------------------- #
class PreviewCanvas(QWidget):
    """Surface de preview du designer de layout avec règle en pouces (B-11) :
    traits tous les 5 pouces logiques, étiquetés tous les 25, dans le même
    repère (34 px/pouce × zoom + pan) que les rectangles — l'échelle est donc
    vérifiable à l'œil : un 5″ fait bien 5/27 d'un 27″, pas la moitié."""

    def paintEvent(self, event):
        from PySide6.QtGui import QPainter, QPen, QColor
        p = QPainter(self)
        zoom = getattr(self, "_zoom", 1.0) or 1.0
        pan = getattr(self, "_pan", None) or QPoint(0, 0)
        px_in = 34.0 * zoom
        if px_in <= 0:
            return
        p.setPen(QPen(QColor("#15222c")))
        start_x = int((0 - pan.x()) / px_in)
        inch = (start_x // 5) * 5
        while inch * px_in + pan.x() < self.width():
            x = int(inch * px_in + pan.x())
            if x >= 0:
                p.drawLine(x, 0, x, self.height())
            inch += 5
        start_y = int((0 - pan.y()) / px_in)
        inch = (start_y // 5) * 5
        while inch * px_in + pan.y() < self.height():
            y = int(inch * px_in + pan.y())
            if y >= 0:
                p.drawLine(0, y, self.width(), y)
            inch += 5
        p.setPen(QColor("#31465a"))
        inch = (start_x // 25) * 25
        while inch * px_in + pan.x() < self.width():
            x = int(inch * px_in + pan.x())
            if x >= 0:
                p.drawText(x + 3, 12, f"{inch}″")
            inch += 25
        inch = (start_y // 25) * 25
        while inch * px_in + pan.y() < self.height():
            y = int(inch * px_in + pan.y())
            if y >= 0:
                p.drawText(3, y + 12, f"{inch}″")
            inch += 25
        p.end()


class ScreenRect(QFrame):
    """Rectangle d'écran dans la preview : déplaçable + navigation fonctionnelle."""

    def __init__(self, rect: dict, ecran: dict, parent=None, scale: float = 1.0,
                 on_action=None):
        super().__init__(parent)
        self.rect = rect
        self.ecran = ecran
        self._on_action = on_action
        self.setObjectName("screenRect")
        self._drag = None
        self._cur_panel = 0
        self._scale = max(0.3, min(3.0, scale))
        self._cscale = max(0.4, float(self.rect.get("pouce", 27) or 27) / 27.0)
        self._zoom = 1.0
        self._pan = QPoint(0, 0)
        self._compute_size(scale)
        self._build_content()
    def _compute_size(self, scale: float = 1.0):
        pouce = float(self.rect.get("pouce", 27) or 27)
        ratio = self.rect.get("ratio", "16:9")
        try:
            rw, rh = (float(x) for x in ratio.split(":"))
        except Exception:
            rw, rh = 16.0, 9.0
        px_per_inch = 34.0 * scale
        w = pouce * px_per_inch
        h = w * (rh / rw) if rw else w
        if self.rect.get("orientation") == "portrait":
            w, h = h, w
        # vA.0.6 : clamp assoupli — un 27" reste petit, un 3" encore plus ;
        # c'est le zoom de la preview qui rend le contenu lisible.
        self.setFixedSize(max(24, int(w)), max(16, int(h)))

    def _build_content(self):
        s = self._scale
        lay = QVBoxLayout(self)
        lay.setContentsMargins(max(2, int(6 * s)), max(2, int(6 * s)), max(2, int(6 * s)), max(2, int(6 * s)))
        lay.setSpacing(max(1, int(3 * s)))
        self.band = self._build_band()
        self.panel_view = QWidget()
        self.panel_view.setObjectName("panelView")
        self.panel_view.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._pv_lay = QVBoxLayout(self.panel_view)
        self._pv_lay.setContentsMargins(0, 0, 0, 0)
        self._update_panel_view()
        pos = self.ecran.get("bande", {}).get("position", "haut")
        if pos == "haut":
            lay.addWidget(self.band)
            lay.addWidget(self.panel_view, 1)
        elif pos == "bas":
            lay.addWidget(self.panel_view, 1)
            lay.addWidget(self.band)
        else:
            h = QHBoxLayout()
            h.setSpacing(3)
            if pos == "gauche":
                h.addWidget(self.band)
                h.addWidget(self.panel_view, 1)
            else:
                h.addWidget(self.panel_view, 1)
                h.addWidget(self.band)
            lay.addLayout(h, 1)

    def _build_band(self) -> QWidget:
        pos = self.ecran.get("bande", {}).get("position", "haut")
        vertical = pos in ("gauche", "droite")
        w = QWidget()
        w.setObjectName("band")
        h = QVBoxLayout(w) if vertical else QHBoxLayout(w)
        h.setContentsMargins(2, 2, 2, 2)
        h.setSpacing(2)
        fleches = self.ecran.get("bande", {}).get("fleches", "extrémités")
        onglets_nom = self.ecran.get("bande", {}).get("onglets_nom", True)
        panneaux = self.ecran.get("panneaux", [])
        self._tabs = []
        cs = self._cscale * self._zoom
        n_start = 2 if fleches == "début" else (1 if fleches == "extrémités" else 0)
        for _ in range(n_start):
            h.addWidget(self._arrow("▲" if vertical else "◀", cs))
        tabs_w = QWidget()
        tl = QHBoxLayout(tabs_w)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(2)
        for i, p in enumerate(panneaux):
            label = p if onglets_nom else "▪"
            if onglets_nom and len(label) > 9:
                label = label[:8] + "…"
            tab = QPushButton(label)
            tab.setObjectName("tab")
            tab.setToolTip(p)
            tab.setFixedHeight(max(12, int(22 * cs)))
            tf = tab.font()
            tf.setPointSize(max(6, int(10 * cs)))
            tab.setFont(tf)
            tab.clicked.connect(lambda _=False, i=i: self._go_panel(i))
            tl.addWidget(tab)
            self._tabs.append(tab)
        tl.addStretch(1)
        h.addWidget(tabs_w, 1)
        n_end = 2 if fleches == "fin" else (1 if fleches == "extrémités" else 0)
        for _ in range(n_end):
            h.addWidget(self._arrow("▼" if vertical else "▶", cs))
        return w

    def _arrow(self, txt: str, cs: float = 1.0) -> QPushButton:
        b = QPushButton(txt)
        b.setObjectName("arrow")
        sz = max(14, int(22 * cs))
        b.setFixedSize(sz, sz)
        if txt in ("◀", "▲"):
            b.clicked.connect(lambda _=False: self._go_panel(self._cur_panel - 1))
        else:
            b.clicked.connect(lambda _=False: self._go_panel(self._cur_panel + 1))
        return b

    def _go_panel(self, i: int):
        n = len(self.ecran.get("panneaux", []))
        if n == 0:
            return
        self._cur_panel = max(0, min(n - 1, i))
        self._update_panel_view()

    def _update_panel_view(self):
        panneaux = self.ecran.get("panneaux", [])
        _clear_layout(self._pv_lay)
        if not panneaux:
            self._pv_lay.addWidget(QLabel("(aucun panneau)"))
            return
        p = panneaux[self._cur_panel]
        panel = PANELS.get(p, {})
        # le panneau remplit l'écran (les cellules s'étirent, rendu MFD)
        chans = [e.get("fonction") for e in panel.get("elements", [])
                 if e.get("fonction")]
        # B-16 : le contenu suit la taille physique du rectangle — un 5" affiche
        # un contenu proportionnellement plus petit qu'un 27" au même zoom.
        pouce = float(self.rect.get("pouce", 27) or 27)
        phys = max(0.35, min(2.2, pouce / 27.0))
        grid = PanelGridWidget(
            panel, cell=15, fit=True,
            fscale=self._zoom * phys,
            telemetry=BRIDGE.telemetry_for(chans),
            on_action=(lambda ee, v, p=p: self._on_action(p, ee, v))
            if self._on_action else None)
        # B-16 : le contenu est contraint à la taille du rectangle — un 5″ ne
        # déborde pas d'un MFD dessiné pour un 27″.
        grid.setMinimumSize(0, 0)
        grid.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self._pv_lay.addWidget(grid, 1)

    def mousePressEvent(self, event):
        if getattr(self, "_grid_mode", False):
            return
        if event.button() == Qt.LeftButton:
            self._drag = event.globalPosition().toPoint()
            self._orig_pos = self.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag is None:
            return
        parent = self.parentWidget()
        if parent is not None:
            delta = event.globalPosition().toPoint() - self._drag
            x = max(0, min(self._orig_pos.x() + delta.x(), parent.width() - self.width()))
            y = max(0, min(self._orig_pos.y() + delta.y(), parent.height() - self.height()))
            self.move(x, y)
            # vA.0.6 : conversion en coordonnées logiques (zoom + pan) pour que
            # le rectangle garde sa position réelle après un zoom ou un rendu.
            zoom = self._zoom or 1.0
            self.rect["x"] = round((x - self._pan.x()) / zoom, 1)
            self.rect["y"] = round((y - self._pan.y()) / zoom, 1)
        event.accept()
    def mouseReleaseEvent(self, event):
        self._drag = None


class LayoutDesignerWindow(QMainWindow):
    """Designer de layout (point 4A) : layouts, écrans, panneaux, preview 2D."""

    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(f"{APP_NAME} — Designer de layout")
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(1200, 760)
        self.setMinimumSize(980, 620)
        _def_layout = load_config().get("layout")
        self._layout_name = _def_layout if _def_layout in LAYOUTS else (list(LAYOUTS.keys())[0] if LAYOUTS else "")
        self._sel_screen = 0
        self._sel_rect = None
        self._mode = "place"
        self._zoom = 1.0
        self._pan = QPoint(10, 10)
        self._panning = None
        import copy
        self._editor = copy.deepcopy(LAYOUTS.get(self._layout_name, {"ecrans": [], "rectangles": []}))
        self._build_ui()
        # sync le combo avec le layout chargé (sinon il affiche le 1er item, pas le défaut)
        if self._layout_name in LAYOUTS:
            self.cmb_layout.setCurrentText(self._layout_name)

    # --- données ---
    def _layout(self) -> dict:
        return self._editor

    def _screens(self) -> list:
        return self._layout().get("ecrans", [])

    def _rects(self) -> list:
        return self._layout().get("rectangles", [])

    # --- UI ---
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # bandeau haut : sélection layout + 4 boutons + dossier
        top = QFrame()
        top.setObjectName("designerTop")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(12, 8, 12, 8)
        tl.setSpacing(8)
        tl.addWidget(QLabel("Layout :"))
        self.cmb_layout = QComboBox()
        self.cmb_layout.addItems(list(LAYOUTS.keys()))
        self.cmb_layout.currentTextChanged.connect(self._on_layout_changed)
        tl.addWidget(self.cmb_layout, 1)
        self.btn_delete = QPushButton("Supprimer")
        self.btn_delete.clicked.connect(self._delete_layout)
        tl.addWidget(self.btn_delete)
        self.btn_dup = QPushButton("Dupliquer")
        self.btn_dup.clicked.connect(self._duplicate_layout)
        tl.addWidget(self.btn_dup)
        self.btn_save = QPushButton("Enregistrer")
        self.btn_save.clicked.connect(self._save)
        tl.addWidget(self.btn_save)
        self.btn_saveas = QPushButton("Enregistrer sous")
        self.btn_saveas.clicked.connect(self._save_as)
        tl.addWidget(self.btn_saveas)
        self.btn_folder = QPushButton()
        self.btn_folder.setIcon(QIcon(str(assets_dir() / "icon_folder.png")))
        self.btn_folder.setIconSize(QSize(18, 18))
        self.btn_folder.setFixedWidth(36)
        self.btn_folder.setToolTip("Ouvrir le dossier des layouts")
        self.btn_folder.clicked.connect(self._open_folder)
        tl.addWidget(self.btn_folder)
        outer.addWidget(top)

        # corps : gauche (liste + settings) | droite (preview)
        body = QWidget()
        bl = QHBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)

        left = QFrame()
        left.setObjectName("designerLeft")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(12, 12, 12, 12)
        ll.setSpacing(8)
        t = QLabel("ÉCRANS / PANNEAUX")
        t.setObjectName("cardTitle")
        ll.addWidget(t)
        btn_add_screen = QPushButton("+ Ajouter un écran")
        btn_add_screen.clicked.connect(self._add_screen)
        ll.addWidget(btn_add_screen)
        # splitter vertical : liste (scroll) + réglages (scroll), redimensionnables
        self.split_left = QSplitter(Qt.Vertical)
        self.list_widget = QWidget()
        self.screens_container = QVBoxLayout(self.list_widget)
        self.screens_container.setContentsMargins(2, 2, 2, 2)
        self.screens_container.setSpacing(4)
        self.list_scroll = QScrollArea()
        self.list_scroll.setWidgetResizable(True)
        self.list_scroll.setWidget(self.list_widget)
        self.settings_box = QGroupBox("Réglages")
        self.settings_lay = QVBoxLayout(self.settings_box)
        self.settings_scroll = QScrollArea()
        self.settings_scroll.setWidgetResizable(True)
        self.settings_scroll.setWidget(self.settings_box)
        self.split_left.addWidget(self.list_scroll)
        self.split_left.addWidget(self.settings_scroll)
        self.split_left.setSizes([320, 320])
        ll.addWidget(self.split_left, 1)
        bl.addWidget(left, 1)

        right = QFrame()
        right.setObjectName("designerRight")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(12, 12, 12, 12)
        rl.setSpacing(8)
        row = QHBoxLayout()
        pt = QLabel("PREVIEW")
        pt.setObjectName("cardTitle")
        row.addWidget(pt)
        row.addStretch(1)
        self.btn_add_rect = QPushButton("+ Rectangle")
        self.btn_add_rect.clicked.connect(self._add_rect)
        row.addWidget(self.btn_add_rect)
        self.btn_zoom_out = QPushButton("−")
        self.btn_zoom_out.setFixedWidth(32)
        self.btn_zoom_out.setToolTip("Zoom arrière (ou molette)")
        self.btn_zoom_out.clicked.connect(lambda: self._zoom_step(1 / 1.25))
        row.addWidget(self.btn_zoom_out)
        self.lbl_zoom = QLabel("100 %")
        self.lbl_zoom.setFixedWidth(52)
        self.lbl_zoom.setAlignment(Qt.AlignCenter)
        row.addWidget(self.lbl_zoom)
        self.btn_zoom_in = QPushButton("+")
        self.btn_zoom_in.setFixedWidth(32)
        self.btn_zoom_in.setToolTip("Zoom avant (ou molette)")
        self.btn_zoom_in.clicked.connect(lambda: self._zoom_step(1.25))
        row.addWidget(self.btn_zoom_in)
        self.btn_reframe = QPushButton("Recadrer")
        self.btn_reframe.setToolTip("Ajuster la vue à tous les écrans (sans les déplacer)")
        self.btn_reframe.clicked.connect(self._reframe)
        row.addWidget(self.btn_reframe)
        self.btn_mode = QPushButton("Mode : placé")
        self.btn_mode.setMinimumWidth(120)  # le texte ne doit pas être tronqué (vA.0.6)
        self.btn_mode.setCheckable(True)
        self.btn_mode.toggled.connect(self._on_mode)
        row.addWidget(self.btn_mode)
        rl.addLayout(row)
        self.preview = PreviewCanvas()
        self.preview.setObjectName("previewSurface")
        self.preview.installEventFilter(self)  # molette = zoom
        rl.addWidget(self.preview, 1)
        bl.addWidget(right, 2)

        outer.addWidget(body, 1)
        self._render_screens()
        self._render_preview()

    # --- rendu : liste écrans/panneaux (gauche) ---
    def _render_screens(self):
        _clear_layout(self.screens_container)
        for i, ecran in enumerate(self._screens()):
            row = QHBoxLayout()
            row.setSpacing(4)
            row.setContentsMargins(0, 0, 10, 0)   # B-3 : la croix n'est pas coupée par le bord
            lbl = QLabel(f'#{ecran["num"]}  {ecran["nom"]}')
            lbl.setStyleSheet("font-weight: 700; color: #eafcff;")
            row.addWidget(lbl, 1)
            b_add = QPushButton("+")
            b_add.setFixedSize(24, 24)
            b_add.setToolTip("Ajouter un panneau (choisir parmi les existants)")
            b_add.clicked.connect(lambda _=False, i=i: self._add_panel(i))
            row.addWidget(b_add)
            b_dup = QPushButton("⧉")
            b_dup.setFixedSize(24, 24)
            b_dup.setToolTip("Dupliquer l'écran")
            b_dup.clicked.connect(lambda _=False, i=i: self._dup_screen(i))
            row.addWidget(b_dup)
            b_del = QPushButton("✕")
            b_del.setFixedSize(24, 24)
            b_del.setToolTip("Supprimer l'écran")
            b_del.clicked.connect(lambda _=False, i=i: self._del_screen(i))
            row.addWidget(b_del)
            w = QWidget()
            w.setLayout(row)
            w._screen_index = i
            w.installEventFilter(self)
            w.setCursor(Qt.PointingHandCursor)
            if i == self._sel_screen and self._sel_rect is None:
                w.setStyleSheet("background: #12202a; border-radius: 4px;")
            self.screens_container.addWidget(w)
            for j, p in enumerate(ecran.get("panneaux", [])):
                prow = QHBoxLayout()
                prow.setSpacing(4)
                prow.setContentsMargins(0, 0, 10, 0)   # B-3
                plbl = QLabel(f"   · {p}")
                plbl.setObjectName("dev")
                prow.addWidget(plbl, 1)
                pb_up = QPushButton("↑")
                pb_up.setFixedSize(22, 22)
                pb_up.clicked.connect(lambda _=False, i=i, j=j: self._move_panel(i, j, j - 1))
                prow.addWidget(pb_up)
                pb_dn = QPushButton("↓")
                pb_dn.setFixedSize(22, 22)
                pb_dn.clicked.connect(lambda _=False, i=i, j=j: self._move_panel(i, j, j + 1))
                prow.addWidget(pb_dn)
                pb_del = QPushButton("✕")
                pb_del.setFixedSize(22, 22)
                pb_del.clicked.connect(lambda _=False, i=i, j=j: self._del_panel(i, j))
                prow.addWidget(pb_del)
                pw = QWidget()
                pw.setLayout(prow)
                self.screens_container.addWidget(pw)
        if not self._screens():
            self.screens_container.addWidget(QLabel("(aucun écran — ajoutez-en un)"))
        self._render_settings()

    # --- rendu : réglages (gauche basse) ---
    def _render_settings(self):
        _clear_layout(self.settings_lay)
        if self._sel_rect is not None:
            self.settings_box.setTitle("Rectangle sélectionné")
            self._render_rect_settings()
        else:
            self.settings_box.setTitle("Écran sélectionné")
            self._render_screen_settings()

    def _render_screen_settings(self):
        ecrans = self._screens()
        if not ecrans:
            self.settings_lay.addWidget(QLabel("(aucun écran)"))
            return
        i = min(self._sel_screen, len(ecrans) - 1)
        ecran = ecrans[i]
        bande = ecran.get("bande", {})
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Bande :"))
        self.cmb_band = QComboBox()
        self.cmb_band.addItems(["haut", "bas", "gauche", "droite"])
        self.cmb_band.setCurrentText(bande.get("position", "haut"))
        self.cmb_band.currentTextChanged.connect(lambda t: self._set_band(i, "position", t))
        r1.addWidget(self.cmb_band, 1)
        self.settings_lay.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Flèches :"))
        self.cmb_arrow = QComboBox()
        self.cmb_arrow.addItems(["extrémités", "début", "fin"])
        self.cmb_arrow.setCurrentText(bande.get("fleches", "extrémités"))
        self.cmb_arrow.currentTextChanged.connect(lambda t: self._set_band(i, "fleches", t))
        r2.addWidget(self.cmb_arrow, 1)
        self.settings_lay.addLayout(r2)
        self.chk_tabs = QCheckBox("Afficher les noms des onglets")
        self.chk_tabs.setChecked(bande.get("onglets_nom", True))
        self.chk_tabs.toggled.connect(lambda c: self._set_band(i, "onglets_nom", c))
        self.settings_lay.addWidget(self.chk_tabs)
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("Couleur onglets :"))
        self.btn_color = QPushButton("…")
        self.btn_color.setFixedWidth(40)
        self.btn_color.setStyleSheet(f"background: {bande.get('couleur', '#35e0c8')};")
        self.btn_color.clicked.connect(lambda: self._pick_color(i))
        r3.addWidget(self.btn_color)
        self.btn_color_all = QPushButton("Tous")
        self.btn_color_all.setToolTip("Appliquer cette couleur à tous les onglets")
        self.btn_color_all.clicked.connect(lambda: self._pick_color(i))
        r3.addWidget(self.btn_color_all)
        r3.addStretch(1)
        self.settings_lay.addLayout(r3)
        r4 = QHBoxLayout()
        r4.addWidget(QLabel("Nom de l'écran :"))
        self.edit_snom = QLineEdit(ecran.get("nom", ""))
        self.edit_snom.editingFinished.connect(lambda: self._set_snom(i))
        r4.addWidget(self.edit_snom, 1)
        self.settings_lay.addLayout(r4)

    def _render_rect_settings(self):
        rects = self._rects()
        if self._sel_rect is None or not (0 <= self._sel_rect < len(rects)):
            self.settings_lay.addWidget(QLabel("(aucun rectangle)"))
            return
        r = rects[self._sel_rect]
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Taille (pouce) :"))
        self.edit_pouce = QLineEdit(str(r.get("pouce", 27)))
        self.edit_pouce.setFixedWidth(60)
        self.edit_pouce.editingFinished.connect(
            lambda: self._set_rect(self._sel_rect, "pouce", self.edit_pouce.text()))
        r1.addWidget(self.edit_pouce)
        r1.addWidget(QLabel("Ratio :"))
        self.cmb_ratio = QComboBox()
        self.cmb_ratio.addItems(["16:9", "4:3", "21:9", "9:16", "1:1"])
        self.cmb_ratio.setEditable(True)
        self.cmb_ratio.setCurrentText(r.get("ratio", "16:9"))
        self.cmb_ratio.currentTextChanged.connect(
            lambda t: self._set_rect(self._sel_rect, "ratio", t))
        r1.addWidget(self.cmb_ratio)
        self.settings_lay.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Orientation :"))
        self.cmb_ori = QComboBox()
        self.cmb_ori.addItems(["paysage", "portrait"])
        self.cmb_ori.setCurrentText(r.get("orientation", "paysage"))
        self.cmb_ori.currentTextChanged.connect(
            lambda t: self._set_rect(self._sel_rect, "orientation", t))
        r2.addWidget(self.cmb_ori, 1)
        self.settings_lay.addLayout(r2)
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("N° écran layout :"))
        self.edit_num = QLineEdit(str(r.get("num_ecran", 1)))
        self.edit_num.setFixedWidth(60)
        self.edit_num.editingFinished.connect(
            lambda: self._set_rect(self._sel_rect, "num_ecran", self.edit_num.text()))
        r3.addWidget(self.edit_num)
        self.btn_dup_rect = QPushButton("⧉ Dupliquer")
        self.btn_dup_rect.clicked.connect(lambda: self._dup_rect(self._sel_rect))
        r3.addWidget(self.btn_dup_rect)
        r3.addStretch(1)
        self.settings_lay.addLayout(r3)
        r4 = QHBoxLayout()
        r4.addWidget(QLabel("Nom :"))
        self.edit_rnom = QLineEdit(r.get("nom", ""))
        self.edit_rnom.editingFinished.connect(
            lambda: self._set_rect(self._sel_rect, "nom", self.edit_rnom.text()))
        r4.addWidget(self.edit_rnom, 1)
        self.settings_lay.addLayout(r4)

    # --- rendu : preview (droite) ---
    def _make_rect(self, i, r, ecrans, grid_pos=None) -> ScreenRect:
        num = r.get("num_ecran", 1)
        ecran = next((e for e in ecrans if e.get("num") == num), None)
        if ecran is None:
            ecran = {"num": num, "nom": f"Écran {num}", "bande": _bande(), "panneaux": []}
        sr = ScreenRect(r, ecran, self.preview, scale=self._zoom,
                        on_action=self._on_rect_action)
        sr._rect_index = i
        sr._zoom = self._zoom
        sr._pan = self._pan
        sr._grid_mode = grid_pos is not None
        sr.installEventFilter(self)
        if grid_pos is not None:
            gx, gy = grid_pos[i]
        else:
            gx, gy = r.get("x", 20), r.get("y", 20)
        sr.move(int(gx * self._zoom + self._pan.x()),
                int(gy * self._zoom + self._pan.y()))
        if i == self._sel_rect:
            sr.setStyleSheet("QFrame#screenRect { border: 3px solid #ffce54; }")
        sr.show()
        return sr

    def _on_rect_action(self, panel: str, e: dict, value=None) -> None:
        self.ctrl.send_action(panel, e, value)

    @staticmethod
    def _logical_size(r: dict):
        """Taille logique (unités de design, zoom 1.0) d'un rectangle."""
        pouce = float(r.get("pouce", 27) or 27)
        ratio = r.get("ratio", "16:9")
        try:
            rw, rh = (float(v) for v in ratio.split(":"))
        except Exception:
            rw, rh = 16.0, 9.0
        w = pouce * 34.0
        h = w * (rh / rw) if rw else w
        if r.get("orientation") == "portrait":
            w, h = h, w
        return w, h

    def _fit_zoom(self, rects, grid_pos=None):
        """Zoom + pan pour que tous les rectangles soient visibles."""
        if not rects:
            self._zoom, self._pan = 1.0, QPoint(10, 10)
            return
        def _pos(i, r):
            return grid_pos[i] if grid_pos is not None else (r.get("x", 20), r.get("y", 20))
        minx = min(_pos(i, r)[0] for i, r in enumerate(rects))
        miny = min(_pos(i, r)[1] for i, r in enumerate(rects))
        maxx = max(_pos(i, r)[0] + self._logical_size(r)[0] for i, r in enumerate(rects))
        maxy = max(_pos(i, r)[1] + self._logical_size(r)[1] for i, r in enumerate(rects))
        cw = max(1.0, maxx - minx)
        ch = max(1.0, maxy - miny)
        avail_w = max(100.0, float(self.preview.width()) - 24)
        avail_h = max(100.0, float(self.preview.height()) - 24)
        self._zoom = max(0.15, min(avail_w / cw, avail_h / ch, 6.0))
        self._pan = QPoint(
            int(12 + (avail_w - cw * self._zoom) / 2 - minx * self._zoom),
            int(12 + (avail_h - ch * self._zoom) / 2 - miny * self._zoom),
        )

    def _update_zoom_label(self):
        self.lbl_zoom.setText(f"{round(self._zoom * 100)} % · "
                              f"{34.0 * self._zoom:.0f} px/pouce")

    def _zoom_step(self, factor: float):
        self._zoom_at(QPoint(self.preview.width() // 2, self.preview.height() // 2), factor)

    def _zoom_at(self, pos: QPoint, factor: float):
        new_zoom = max(0.15, min(6.0, self._zoom * factor))
        factor = new_zoom / self._zoom if self._zoom else 1.0
        self._pan = QPoint(
            int(pos.x() - (pos.x() - self._pan.x()) * factor),
            int(pos.y() - (pos.y() - self._pan.y()) * factor),
        )
        self._zoom = new_zoom
        self._render_preview()

    def _render_preview(self, autofit: bool = False):
        rects = self._rects()
        ecrans = self._screens()
        grid_pos = None
        if self._mode == "grille":
            grid_pos = self._grid_positions(rects)
            autofit = True
        if autofit:
            self._fit_zoom(rects, grid_pos)
        self._update_zoom_label()
        for child in self.preview.findChildren(QWidget):
            child.hide()
            child.setParent(None)
            child.deleteLater()
        for i, r in enumerate(rects):
            self._make_rect(i, r, ecrans, grid_pos)
        self.preview._zoom = self._zoom
        self.preview._pan = self._pan
        self.preview.update()
    def _grid_positions(self, rects):
        """Positions (x, y) en coordonnées logiques — grille 2 colonnes."""
        pos = {}
        x, y, row_h, col = 10, 10, 0.0, 0
        for i, r in enumerate(rects):
            w, h = self._logical_size(r)
            pos[i] = (round(x, 1), round(y, 1))
            x += w + 10
            col += 1
            row_h = max(row_h, h)
            if col == 2:
                x, y, col = 10, y + row_h + 10, 0
                row_h = 0.0
        return pos
    def eventFilter(self, obj, event):
        if event.type() == QEvent.Wheel and obj is self.preview:
            self._zoom_at(event.position().toPoint(),
                          1.25 if event.angleDelta().y() > 0 else 1 / 1.25)
            return True
        # pan : clic droit ou molette centrale (vA.0.7)
        if event.type() == QEvent.MouseButtonPress and event.button() in (Qt.MiddleButton, Qt.RightButton):
            self._panning = event.globalPosition().toPoint()
            return True
        if self._panning is not None and event.type() == QEvent.MouseMove:
            delta = event.globalPosition().toPoint() - self._panning
            self._panning = event.globalPosition().toPoint()
            self._pan = self._pan + QPoint(delta.x(), delta.y())
            self._render_preview()
            return True
        if event.type() == QEvent.MouseButtonRelease and self._panning is not None:
            self._panning = None
            return True
        if event.type() == QEvent.MouseButtonPress:
            if getattr(obj, "_rect_index", None) is not None:
                self._sel_rect = obj._rect_index
                self._sel_screen = -1
                self._render_screens()
                self._render_settings()
                self._update_rect_highlight()
            elif getattr(obj, "_screen_index", None) is not None:
                self._sel_screen = obj._screen_index
                self._sel_rect = None
                self._render_screens()
                self._render_settings()
                self._update_rect_highlight()
        return super().eventFilter(obj, event)

    # --- actions : écrans ---
    def _add_screen(self):
        ecrans = self._screens()
        num = max([e.get("num", 0) for e in ecrans], default=0) + 1
        ecrans.append({"num": num, "nom": f"Écran {num}", "bande": _bande(), "panneaux": []})
        self._sel_screen = len(ecrans) - 1
        self._sel_rect = None
        self._render_screens()
        self._render_preview(autofit=True)
    def _del_screen(self, i):
        ecrans = self._screens()
        if 0 <= i < len(ecrans):
            if ecrans[i].get("panneaux"):
                if QMessageBox.question(self, "Supprimer l'écran",
                                        f"Supprimer l'écran #{ecrans[i]['num']} et ses panneaux ?") != QMessageBox.Yes:
                    return
            ecrans.pop(i)
            self._sel_screen = min(self._sel_screen, max(0, len(ecrans) - 1))
            self._render_screens()
            self._render_preview()

    def _dup_screen(self, i):
        import copy
        ecrans = self._screens()
        if 0 <= i < len(ecrans):
            src = ecrans[i]
            num = max([e.get("num", 0) for e in ecrans], default=0) + 1
            ecrans.append({"num": num, "nom": src.get("nom", "") + " _copie",
                           "bande": copy.deepcopy(src.get("bande", _bande())),
                           "panneaux": list(src.get("panneaux", []))})
            self._render_screens()
            self._render_preview()

    def _add_panel(self, i):
        ecrans = self._screens()
        if not (0 <= i < len(ecrans)):
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Ajouter un panneau")
        dl = QVBoxLayout(dlg)
        dl.addWidget(QLabel("Choisissez un panneau :"))
        cmb = QComboBox()
        cmb.addItems(list(PANELS.keys()))
        dl.addWidget(cmb)
        row = QHBoxLayout()
        b_ok = QPushButton("Ajouter")
        b_ok.clicked.connect(dlg.accept)
        row.addWidget(b_ok)
        b_cancel = QPushButton("Annuler")
        b_cancel.clicked.connect(dlg.reject)
        row.addWidget(b_cancel)
        dl.addLayout(row)
        dlg.resize(340, 130)
        if dlg.exec() == QDialog.Accepted:
            ecrans[i].setdefault("panneaux", []).append(cmb.currentText())
            self._render_screens()
            self._render_preview()

    def _del_panel(self, i, j):
        ecrans = self._screens()
        if 0 <= i < len(ecrans) and 0 <= j < len(ecrans[i].get("panneaux", [])):
            ecrans[i]["panneaux"].pop(j)
            self._render_screens()
            self._render_preview()

    def _move_panel(self, i, j, k):
        ecrans = self._screens()
        if 0 <= i < len(ecrans):
            ps = ecrans[i].get("panneaux", [])
            if 0 <= j < len(ps) and 0 <= k < len(ps):
                ps[j], ps[k] = ps[k], ps[j]
                self._render_screens()
                self._render_preview()

    # --- actions : rectangles ---
    def _add_rect(self):
        rects = self._rects()
        ecrans = self._screens()
        num = max([e.get("num", 0) for e in ecrans], default=1)
        rects.append(_rect(20 + len(rects) * 30, 20 + len(rects) * 30, 27, "16:9",
                           "paysage", num, f"Écran {num}"))
        self._sel_rect = len(rects) - 1
        self._sel_screen = -1
        self._render_settings()
        self._render_preview(autofit=True)
    def _dup_rect(self, i):
        import copy
        rects = self._rects()
        if 0 <= i < len(rects):
            src = rects[i]
            rects.append(copy.deepcopy(src))
            rects[-1]["x"] = src.get("x", 20) + 30
            rects[-1]["y"] = src.get("y", 20) + 30
            rects[-1]["nom"] = src.get("nom", "") + " _copie"
            self._sel_rect = len(rects) - 1
            self._render_settings()
            self._render_preview(autofit=True)
    # --- réglages : écrans ---
    def _set_band(self, i, key, val):
        ecrans = self._screens()
        if 0 <= i < len(ecrans):
            ecrans[i].setdefault("bande", _bande())[key] = val
            self._render_preview()

    def _set_snom(self, i):
        ecrans = self._screens()
        if 0 <= i < len(ecrans):
            ecrans[i]["nom"] = self.edit_snom.text()
            self._render_screens()
            self._render_preview()

    def _pick_color(self, i):
        from PySide6.QtGui import QColor
        from PySide6.QtWidgets import QColorDialog
        ecrans = self._screens()
        if not (0 <= i < len(ecrans)):
            return
        c = QColorDialog.getColor(QColor(ecrans[i].get("bande", {}).get("couleur", "#35e0c8")), self)
        if c.isValid():
            ecrans[i].setdefault("bande", _bande())["couleur"] = c.name()
            self.btn_color.setStyleSheet(f"background: {c.name()};")
            self._render_preview()

    # --- réglages : rectangles ---
    def _set_rect(self, i, key, val):
        rects = self._rects()
        if not (0 <= i < len(rects)):
            return
        if key == "pouce":
            try:
                rects[i]["pouce"] = float(val)
            except Exception:
                return
        elif key == "num_ecran":
            try:
                num = int(val)
            except Exception:
                return
            rects[i]["num_ecran"] = num
            # B-15 : un numéro absent de la liste crée l'écran au lieu de
            # laisser le rectangle orphelin (perçu comme « supprimé »).
            ecrans = self._screens()
            if not any(e.get("num") == num for e in ecrans):
                ecrans.append({"num": num, "nom": f"Écran {num}",
                               "bande": _bande(), "panneaux": []})
        else:
            rects[i][key] = val
        self._render_preview()

    # --- mode placé / grille ---
    def _on_mode(self, checked):
        self._mode = "grille" if checked else "place"
        self.btn_mode.setText("Mode : grille" if checked else "Mode : placé")
        self._render_preview()

    def _reframe(self):
        """Recadrer : ajuste la vue (zoom + pan) sur tous les rectangles,
        sans les déplacer (vA.0.6)."""
        self._render_preview(autofit=True)

    def resizeEvent(self, event):
        """B-12 : la mise à l'échelle suit la page (plein écran, fenêtre)."""
        super().resizeEvent(event)
        if getattr(self, "_rects", None) and self._rects():
            self._render_preview(autofit=True)

    def _update_rect_highlight(self):
        """Met en surbrillance le rectangle dont le menu de réglage est actif (vA.0.7)."""
        for w in self.preview.findChildren(ScreenRect):
            idx = getattr(w, "_rect_index", None)
            if idx == self._sel_rect:
                w.setStyleSheet("QFrame#screenRect { border: 3px solid #ffce54; }")
            else:
                w.setStyleSheet("")
    # --- layout : changer / supprimer / dupliquer / save / save as / dossier ---
    def _on_layout_changed(self, name):
        if name in LAYOUTS:
            import copy
            self._layout_name = name
            self._editor = copy.deepcopy(LAYOUTS.get(name, {"ecrans": [], "rectangles": []}))
            self._sel_screen = 0
            self._sel_rect = None
            self._render_screens()
            self._render_preview(autofit=True)
    def _delete_layout(self):
        if QMessageBox.question(self, "Supprimer le layout",
                                f"Supprimer le layout « {self._layout_name} » ?") == QMessageBox.Yes:
            if self._layout_name in LAYOUTS:
                del LAYOUTS[self._layout_name]
                self._layout_name = list(LAYOUTS.keys())[0] if LAYOUTS else ""
                self.cmb_layout.blockSignals(True)
                self.cmb_layout.clear()
                self.cmb_layout.addItems(list(LAYOUTS.keys()))
                self.cmb_layout.blockSignals(False)
                self._render_screens()
                self._render_preview()
                self.ctrl.window._refresh_layout_lists()

    def _duplicate_layout(self):
        import copy
        nom, ok = QInputDialog.getText(self, "Dupliquer le layout",
                                       "Nom du nouveau layout :",
                                       text=self._layout_name + " _copie")
        if ok and nom and nom not in LAYOUTS:
            # duplique la version DISQUE (pas la preview de l'éditeur)
            LAYOUTS[nom] = copy.deepcopy(LAYOUTS.get(self._layout_name, {"ecrans": [], "rectangles": []}))
            self._persist_layouts()
            self.cmb_layout.blockSignals(True)
            self.cmb_layout.addItem(nom)
            self.cmb_layout.setCurrentText(nom)
            self.cmb_layout.blockSignals(False)
            self._layout_name = nom
            self._editor = copy.deepcopy(LAYOUTS.get(nom, {"ecrans": [], "rectangles": []}))
            self._render_screens()
            self._render_preview()
            self.ctrl.window._refresh_layout_lists()

    def _save(self):
        import copy
        LAYOUTS[self._layout_name] = copy.deepcopy(self._editor)
        self._persist_layouts()
        self.ctrl.window._refresh_layout_lists()
        self.ctrl.notify(f"Layout « {self._layout_name} » enregistré.")

    def _save_as(self):
        import copy
        nom, ok = QInputDialog.getText(self, "Enregistrer sous", "Nom du layout :",
                                       text=self._layout_name + " _copie")
        if ok and nom:
            LAYOUTS[nom] = copy.deepcopy(self._editor)
            if self.cmb_layout.findText(nom) < 0:
                self.cmb_layout.blockSignals(True)
                self.cmb_layout.addItem(nom)
                self.cmb_layout.blockSignals(False)
            self.cmb_layout.blockSignals(True)
            self.cmb_layout.setCurrentText(nom)
            self.cmb_layout.blockSignals(False)
            self._layout_name = nom
            self._persist_layouts()
            self.ctrl.window._refresh_layout_lists()
            self._render_screens()
            self._render_preview()

    def _persist_layouts(self):
        try:
            d = data_dir() / "layouts"
            d.mkdir(parents=True, exist_ok=True)
            for name, data in LAYOUTS.items():
                safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "sans_nom"
                (d / f"{safe}.json").write_text(
                    json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def _open_folder(self):
        d = data_dir() / "layouts"
        d.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(d)))


class PanelDesignerWindow(QMainWindow):
    """Designer de panneaux (point 4B) : un panneau = une liste d'éléments."""

    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(f"{APP_NAME} — Designer de panneaux")
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(920, 640)
        self.setMinimumSize(760, 520)
        self._panel_name = list(PANELS.keys())[0]
        self._sel_elem = -1
        self._build_ui()

    def _panel(self) -> dict:
        return PANELS.get(self._panel_name, {"elements": []})

    def _elements(self) -> list:
        return self._panel().get("elements", [])

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        top = QFrame()
        top.setObjectName("designerTop")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(12, 8, 12, 8)
        tl.setSpacing(8)
        tl.addWidget(QLabel("Panneau :"))
        self.cmb = QComboBox()
        self.cmb.addItems(list(PANELS.keys()))
        self.cmb.currentTextChanged.connect(self._on_changed)
        tl.addWidget(self.cmb, 1)
        b_del = QPushButton("Supprimer")
        b_del.clicked.connect(self._delete)
        tl.addWidget(b_del)
        b_dup = QPushButton("Dupliquer")
        b_dup.clicked.connect(self._duplicate)
        tl.addWidget(b_dup)
        b_save = QPushButton("Enregistrer")
        b_save.clicked.connect(self._save)
        tl.addWidget(b_save)
        b_saveas = QPushButton("Enregistrer sous")
        b_saveas.clicked.connect(self._save_as)
        tl.addWidget(b_saveas)
        b_folder = QPushButton()
        b_folder.setIcon(QIcon(str(assets_dir() / "icon_folder.png")))
        b_folder.setIconSize(QSize(18, 18))
        b_folder.setFixedWidth(36)
        b_folder.setToolTip("Ouvrir le dossier des panneaux")
        b_folder.clicked.connect(self._open_folder)
        tl.addWidget(b_folder)
        outer.addWidget(top)

        body = QWidget()
        bl = QHBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        left = QFrame()
        left.setObjectName("designerLeft")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(12, 12, 12, 12)
        t = QLabel("ÉLÉMENTS")
        t.setObjectName("cardTitle")
        ll.addWidget(t)
        self.container = QVBoxLayout()
        self.container.setSpacing(6)
        ll.addLayout(self.container, 1)
        b_add = QPushButton("+ Ajouter un élément")
        b_add.clicked.connect(self._add_elem)
        ll.addWidget(b_add)
        # détail de l'élément sélectionné (fonction par instance, EX-5)
        self.detail = QFrame()
        self.detail.setObjectName("detailBox")
        self.detail_lay = QVBoxLayout(self.detail)
        self.detail_lay.setContentsMargins(8, 8, 8, 8)
        self.detail_lay.setSpacing(4)
        self.detail.setVisible(False)
        ll.addWidget(self.detail)
        bl.addWidget(left, 1)

        right = QFrame()
        right.setObjectName("designerRight")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(12, 12, 12, 12)
        pt = QLabel("PREVIEW")
        pt.setObjectName("cardTitle")
        rl.addWidget(pt)
        self.preview = QScrollArea()
        self.preview.setWidgetResizable(True)
        self.preview_w = QWidget()
        self.preview_w.setObjectName("previewSurface")
        self.preview.setWidget(self.preview_w)
        rl.addWidget(self.preview, 1)
        bl.addWidget(right, 1)
        outer.addWidget(body, 1)
        self._render()

    def _render(self):
        self._render_list()
        self._render_preview()

    def _render_list(self):
        _clear_layout(self.container)
        for i, e in enumerate(self._elements()):
            row = QHBoxLayout()
            row.setSpacing(4)
            row.setContentsMargins(0, 0, 10, 0)   # B-3
            r = resolve_element(e)
            lbl = QLabel(f"{r.get('type', '?')} : {r.get('nom', '?')}"
                         + ("  (bibliothèque)" if e.get("from") else ""))
            lbl.setStyleSheet("font-weight: 700;")
            row.addWidget(lbl, 1)
            b_up = QPushButton("↑")
            b_up.setFixedSize(22, 22)
            b_up.clicked.connect(lambda _=False, i=i: self._move(i, i - 1))
            row.addWidget(b_up)
            b_dn = QPushButton("↓")
            b_dn.setFixedSize(22, 22)
            b_dn.clicked.connect(lambda _=False, i=i: self._move(i, i + 1))
            row.addWidget(b_dn)
            b_ed = QPushButton("✎")
            b_ed.setFixedSize(22, 22)
            b_ed.setToolTip("Éditer cet élément (fonction par instance)")
            b_ed.clicked.connect(lambda _=False, i=i: self._select(i))
            row.addWidget(b_ed)
            b_del = QPushButton("✕")
            b_del.setFixedSize(22, 22)
            b_del.clicked.connect(lambda _=False, i=i: self._del_elem(i))
            row.addWidget(b_del)
            w = QWidget()
            w.setLayout(row)
            self.container.addWidget(w)
        if not self._elements():
            self.container.addWidget(QLabel("(aucun élément)"))
        # sans stretch, la ligne unique absorberait toute la hauteur (centrage involontaire)
        self.container.addStretch(1)

    def _render_preview(self):
        lay = self.preview_w.layout()
        if lay is None:
            lay = QVBoxLayout(self.preview_w)
            lay.setContentsMargins(12, 12, 12, 12)
            lay.setSpacing(8)
        else:
            _clear_layout(lay)
        # rendu grille (vue contrôle) : le panneau s'adapte à la preview
        grid = PanelGridWidget(self._panel(), cell=46, fit=True, max_cell=64,
                               telemetry=BRIDGE.telemetry_for(
                                   [e.get("fonction") for e in self._elements()
                                    if e.get("fonction")]),
                               on_action=lambda ee, v: self.ctrl.send_action(
                                   self._panel_name, ee, v))
        lay.addWidget(grid, 1)
    def _element_widget(self, e) -> QWidget:
        t = e.get("type", "Label")
        w = QWidget()
        w.setObjectName("elem")
        h = QHBoxLayout(w)
        h.setContentsMargins(8, 6, 8, 6)
        if t == "Bouton":
            h.addWidget(QPushButton(e.get("nom", "Bouton")))
        elif t == "Jauge":
            h.addWidget(QLabel(e.get("nom", "")))
            bar = QProgressBar()
            bar.setValue(65)
            bar.setFixedHeight(18)
            h.addWidget(bar, 1)
        elif t == "Slider":
            h.addWidget(QLabel(e.get("nom", "")))
            s = QSlider(Qt.Horizontal)
            s.setValue(50)
            h.addWidget(s, 1)
        else:
            h.addWidget(QLabel(e.get("nom", t)))
        if e.get("fonction"):
            f = QLabel(f"  → {e['fonction']}")
            f.setStyleSheet("color: #7fd6c4; font-size: 11px;")
            h.addWidget(f)
        return w

    def _add_elem(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Ajouter un élément")
        dl = QVBoxLayout(dlg)
        dl.addWidget(QLabel("Type :"))
        self.cmb_type = QComboBox()
        self.cmb_type.addItems(ELEMENT_TYPES)
        dl.addWidget(self.cmb_type)
        dl.addWidget(QLabel("Nom :"))
        self.edit_nom = QLineEdit("Nouvel élément")
        dl.addWidget(self.edit_nom)
        dl.addWidget(QLabel("Fonction :"))
        self.cmb_fon = QComboBox()
        self.cmb_fon.addItems(FUNCTIONS)
        self.cmb_fon.setEditable(True)
        dl.addWidget(self.cmb_fon)
        dl.addWidget(QLabel("Ou depuis la bibliothèque :"))
        self.cmb_lib = QComboBox()
        self.cmb_lib.addItem("(élément neuf)")
        self.cmb_lib.addItems(sorted(ELEMENTS.keys()))
        dl.addWidget(self.cmb_lib)
        row = QHBoxLayout()
        b_ok = QPushButton("Ajouter")
        b_ok.clicked.connect(dlg.accept)
        row.addWidget(b_ok)
        b_cancel = QPushButton("Annuler")
        b_cancel.clicked.connect(dlg.reject)
        row.addWidget(b_cancel)
        dl.addLayout(row)
        dlg.resize(340, 220)
        if dlg.exec() == QDialog.Accepted:
            src = self.cmb_lib.currentText()
            if src and src in ELEMENTS:
                self._panel().setdefault("elements", []).append({"from": src})
            else:
                self._panel().setdefault("elements", []).append({
                    "type": self.cmb_type.currentText(),
                    "nom": self.edit_nom.text(),
                    "fonction": self.cmb_fon.currentText(),
                    "props": {},
                })
            self._render()

    def _del_elem(self, i):
        els = self._panel().get("elements", [])
        if 0 <= i < len(els):
            els.pop(i)
            if self._sel_elem == i:
                self._sel_elem = -1
            self._render()

    def _select(self, i: int) -> None:
        self._sel_elem = i
        self._render_detail()

    def _render_detail(self) -> None:
        els = self._elements()
        if not (0 <= self._sel_elem < len(els)):
            self._sel_elem = -1
        self.detail.setVisible(self._sel_elem >= 0)
        if self._sel_elem < 0:
            return
        _clear_layout(self.detail_lay)
        e = els[self._sel_elem]
        p = e.get("props", {})
        t = QLabel(f"ÉLÉMENT {self._sel_elem + 1} — {e.get('nom', '?')}")
        t.setObjectName("cardTitle")
        self.detail_lay.addWidget(t)
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Nom :"))
        le = QLineEdit(e.get("nom", ""))
        le.editingFinished.connect(lambda le=le: self._det_set("nom", le.text()))
        r1.addWidget(le, 1)
        r1.addWidget(QLabel("Type :"))
        cb = QComboBox()
        cb.addItems(ELEMENT_TYPES)
        cb.setCurrentText(e.get("type", "Label"))
        cb.currentTextChanged.connect(lambda t: self._det_set("type", t))
        r1.addWidget(cb, 1)
        self.detail_lay.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Fonction :"))
        cf = QComboBox()
        cf.setEditable(True)
        cf.addItems(sorted(bridge_mod.CHANNELS) + sorted(bridge_mod.COMMANDS))
        cf.setCurrentText(e.get("fonction", ""))
        cf.currentTextChanged.connect(lambda f: self._det_set("fonction", f))
        r2.addWidget(cf, 1)
        self.detail_lay.addLayout(r2)
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("Kind :"))
        ck = QComboBox()
        ck.addItems(["", "bar", "bool", "value"])
        ck.setCurrentText(p.get("kind", ""))
        ck.currentTextChanged.connect(lambda k: self._det_prop("kind", k))
        r3.addWidget(ck, 1)
        r3.addWidget(QLabel("Unité :"))
        eu = QLineEdit(p.get("unit", ""))
        eu.setFixedWidth(60)
        eu.editingFinished.connect(lambda eu=eu: self._det_prop("unit", eu.text()))
        r3.addWidget(eu)
        r3.addWidget(QLabel("Couleur :"))
        eco = QLineEdit(p.get("color", ""))
        eco.setFixedWidth(90)
        eco.editingFinished.connect(lambda eco=eco: self._det_prop("color", eco.text()))
        r3.addWidget(eco)
        self.detail_lay.addLayout(r3)
        r4 = QHBoxLayout()
        for key in ("x", "y", "w", "h"):
            r4.addWidget(QLabel(key.upper() + " :"))
            sp = QSpinBox()
            sp.setRange(0, 24)
            sp.setValue(int(p.get(key, 1 if key in ("w", "h") else 0)))
            sp.valueChanged.connect(lambda v, key=key: self._det_prop(key, v))
            r4.addWidget(sp)
        self.detail_lay.addLayout(r4)
        r5 = QHBoxLayout()
        r5.addWidget(QLabel("min :"))
        s1 = QSpinBox()
        s1.setRange(-100000, 100000)
        s1.setValue(int(p.get("min") or 0))
        s1.valueChanged.connect(lambda v: self._det_prop("min", v))
        r5.addWidget(s1)
        r5.addWidget(QLabel("max :"))
        s2 = QSpinBox()
        s2.setRange(-100000, 100000)
        s2.setValue(int(p.get("max") or 100))
        s2.valueChanged.connect(lambda v: self._det_prop("max", v))
        r5.addWidget(s2)
        self.detail_lay.addLayout(r5)

    def _det_set(self, key, value) -> None:
        if 0 <= self._sel_elem < len(self._elements()):
            self._elements()[self._sel_elem][key] = value
            self._render()

    def _det_prop(self, key, value) -> None:
        if 0 <= self._sel_elem < len(self._elements()):
            self._elements()[self._sel_elem].setdefault("props", {})[key] = value
            self._render()

    def _move(self, i, j):
        els = self._panel().get("elements", [])
        if 0 <= i < len(els) and 0 <= j < len(els):
            els[i], els[j] = els[j], els[i]
            self._render()

    def _on_changed(self, name):
        if name in PANELS:
            self._panel_name = name
            self._render()

    def _delete(self):
        if QMessageBox.question(self, "Supprimer",
                                f"Supprimer le panneau « {self._panel_name} » ?") == QMessageBox.Yes:
            if self._panel_name in PANELS:
                del PANELS[self._panel_name]
                if PANELS:
                    self._panel_name = list(PANELS.keys())[0]
                    self.cmb.blockSignals(True)
                    self.cmb.clear()
                    self.cmb.addItems(list(PANELS.keys()))
                    self.cmb.blockSignals(False)
                    self._render()

    def _duplicate(self):
        import copy
        nom, ok = QInputDialog.getText(self, "Dupliquer", "Nom :",
                                       text=self._panel_name + "_copie")
        if ok and nom and nom not in PANELS:
            PANELS[nom] = copy.deepcopy(self._panel())
            self.cmb.blockSignals(True)
            self.cmb.addItem(nom)
            self.cmb.setCurrentText(nom)
            self.cmb.blockSignals(False)
            self._panel_name = nom
            self._render()

    def _save(self):
        self._persist()
        self.ctrl.notify(f"Panneau « {self._panel_name} » enregistré.")

    def _save_as(self):
        import copy
        nom, ok = QInputDialog.getText(self, "Enregistrer sous", "Nom :",
                                       text=self._panel_name + "_copie")
        if ok and nom:
            PANELS[nom] = copy.deepcopy(self._panel())
            if self.cmb.findText(nom) < 0:
                self.cmb.blockSignals(True)
                self.cmb.addItem(nom)
                self.cmb.blockSignals(False)
            self.cmb.blockSignals(True)
            self.cmb.setCurrentText(nom)
            self.cmb.blockSignals(False)
            self._panel_name = nom
            self._persist()
            self._render()

    def _persist(self):
        try:
            d = data_dir() / "panels"
            d.mkdir(parents=True, exist_ok=True)
            for name, data in PANELS.items():
                safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "sans_nom"
                (d / f"{safe}.json").write_text(
                    json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def _open_folder(self):
        d = data_dir() / "panels"
        d.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(d)))


class ElementDesignerWindow(QMainWindow):
    """Designer d'éléments (point 4C) : un élément = type + props + fonction."""

    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(f"{APP_NAME} — Designer d'éléments")
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(980, 680)
        self.setMinimumSize(860, 560)
        self._elem_name = list(ELEMENTS.keys())[0]
        self._build_ui()

    def _elem(self) -> dict:
        return ELEMENTS.get(self._elem_name, {"type": "Label", "fonction": "", "props": {}})

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        top = QFrame()
        top.setObjectName("designerTop")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(12, 8, 12, 8)
        tl.setSpacing(8)
        tl.addWidget(QLabel("Élément :"))
        self.cmb = QComboBox()
        self.cmb.addItems(list(ELEMENTS.keys()))
        self.cmb.currentTextChanged.connect(self._on_changed)
        tl.addWidget(self.cmb, 1)
        b_del = QPushButton("Supprimer")
        b_del.clicked.connect(self._delete)
        tl.addWidget(b_del)
        b_dup = QPushButton("Dupliquer")
        b_dup.clicked.connect(self._duplicate)
        tl.addWidget(b_dup)
        b_save = QPushButton("Enregistrer")
        b_save.clicked.connect(self._save)
        tl.addWidget(b_save)
        b_saveas = QPushButton("Enregistrer sous")
        b_saveas.clicked.connect(self._save_as)
        tl.addWidget(b_saveas)
        b_folder = QPushButton()
        b_folder.setIcon(QIcon(str(assets_dir() / "icon_folder.png")))
        b_folder.setIconSize(QSize(18, 18))
        b_folder.setFixedWidth(36)
        b_folder.setToolTip("Ouvrir le dossier des éléments")
        b_folder.clicked.connect(self._open_folder)
        tl.addWidget(b_folder)
        outer.addWidget(top)

        body = QWidget()
        bl = QHBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        left = QFrame()
        left.setObjectName("designerLeft")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(12, 12, 12, 12)
        t = QLabel("PROPRIÉTÉS")
        t.setObjectName("cardTitle")
        ll.addWidget(t)
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Type :"))
        self.cmb_type = QComboBox()
        self.cmb_type.addItems(ELEMENT_TYPES)
        self.cmb_type.currentTextChanged.connect(self._set_type)
        r1.addWidget(self.cmb_type, 1)
        ll.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Fonction :"))
        self.cmb_fon = QComboBox()
        self.cmb_fon.addItems(FUNCTIONS)
        self.cmb_fon.setEditable(True)
        self.cmb_fon.currentTextChanged.connect(self._set_fon)
        r2.addWidget(self.cmb_fon, 1)
        ll.addLayout(r2)
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("Propriété :"))
        self.edit_prop = QLineEdit()
        self.edit_prop.setPlaceholderText("ex : min=0")
        self.edit_prop.editingFinished.connect(self._set_prop)
        r3.addWidget(self.edit_prop, 1)
        ll.addLayout(r3)
        ll.addStretch(1)
        bl.addWidget(left, 1)

        right = QFrame()
        right.setObjectName("designerRight")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(12, 12, 12, 12)
        pt = QLabel("PREVIEW")
        pt.setObjectName("cardTitle")
        rl.addWidget(pt)
        self.preview = QScrollArea()
        self.preview.setWidgetResizable(True)
        self.preview_w = QWidget()
        self.preview_w.setObjectName("previewSurface")
        self.preview.setWidget(self.preview_w)
        rl.addWidget(self.preview, 1)
        bl.addWidget(right, 1)
        outer.addWidget(body, 1)
        self._load_props()
        self._render_preview()
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._render_preview)
        self._timer.start()

    def _load_props(self):
        e = self._elem()
        self.cmb_type.blockSignals(True)
        self.cmb_fon.blockSignals(True)
        self.cmb_type.setCurrentText(e.get("type", "Label"))
        self.cmb_fon.setCurrentText(e.get("fonction", ""))
        self.cmb_type.blockSignals(False)
        self.cmb_fon.blockSignals(False)
        props = e.get("props", {})
        self.edit_prop.setText(" ".join(f"{k}={v}" for k, v in props.items()))

    def _render_preview(self):
        for child in self.preview_w.findChildren(QWidget):
            child.deleteLater()
        lay = QVBoxLayout(self.preview_w)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.addStretch(1)
        w = self._element_widget(self._elem())
        lay.addWidget(w, 0, Qt.AlignCenter)
        lay.addStretch(1)

    def _element_widget(self, e) -> QWidget:
        t = e.get("type", "Label")
        w = QWidget()
        w.setObjectName("elem")
        h = QHBoxLayout(w)
        h.setContentsMargins(16, 12, 16, 12)
        if t == "Bouton":
            h.addWidget(QPushButton(self._elem_name))
        elif t == "Jauge":
            bar = QProgressBar()
            bar.setValue(int(BRIDGE.value(e.get("fonction") or "") or 65))
            bar.setFixedWidth(220)
            h.addWidget(bar)
        elif t == "Slider":
            s = QSlider(Qt.Horizontal)
            s.setValue(50)
            s.setFixedWidth(220)
            h.addWidget(s)
        else:
            lbl = QLabel(self._elem_name)
            lbl.setStyleSheet("font-size: 16px;")
            h.addWidget(lbl)
        if e.get("fonction"):
            f = QLabel(f"→ {e['fonction']}")
            f.setStyleSheet("color: #7fd6c4;")
            h.addWidget(f)
        return w

    def _set_type(self, t):
        self._elem().setdefault("type", t)
        self._elem()["type"] = t
        self._render_preview()

    def _set_fon(self, f):
        self._elem()["fonction"] = f
        self._render_preview()

    def _set_prop(self):
        props = {}
        for part in self.edit_prop.text().split():
            if "=" in part:
                k, v = part.split("=", 1)
                props[k.strip()] = v.strip()
        self._elem()["props"] = props
        self._render_preview()

    def _on_changed(self, name):
        if name in ELEMENTS:
            self._elem_name = name
            self._load_props()
            self._render_preview()

    def _delete(self):
        if QMessageBox.question(self, "Supprimer",
                                f"Supprimer l'élément « {self._elem_name} » ?") == QMessageBox.Yes:
            if self._elem_name in ELEMENTS:
                del ELEMENTS[self._elem_name]
                if ELEMENTS:
                    self._elem_name = list(ELEMENTS.keys())[0]
                    self.cmb.blockSignals(True)
                    self.cmb.clear()
                    self.cmb.addItems(list(ELEMENTS.keys()))
                    self.cmb.blockSignals(False)
                    self._load_props()
                    self._render_preview()

    def _duplicate(self):
        import copy
        nom, ok = QInputDialog.getText(self, "Dupliquer", "Nom :",
                                       text=self._elem_name + "_copie")
        if ok and nom and nom not in ELEMENTS:
            ELEMENTS[nom] = copy.deepcopy(self._elem())
            self.cmb.blockSignals(True)
            self.cmb.addItem(nom)
            self.cmb.setCurrentText(nom)
            self.cmb.blockSignals(False)
            self._elem_name = nom
            self._load_props()
            self._render_preview()

    def _save(self):
        self._persist()
        self.ctrl.notify(f"Élément « {self._elem_name} » enregistré.")

    def _save_as(self):
        import copy
        nom, ok = QInputDialog.getText(self, "Enregistrer sous", "Nom :",
                                       text=self._elem_name + "_copie")
        if ok and nom:
            ELEMENTS[nom] = copy.deepcopy(self._elem())
            if self.cmb.findText(nom) < 0:
                self.cmb.blockSignals(True)
                self.cmb.addItem(nom)
                self.cmb.blockSignals(False)
            self.cmb.blockSignals(True)
            self.cmb.setCurrentText(nom)
            self.cmb.blockSignals(False)
            self._elem_name = nom
            self._persist()
            self._load_props()
            self._render_preview()

    def _persist(self):
        try:
            d = data_dir() / "elements"
            d.mkdir(parents=True, exist_ok=True)
            for name, data in ELEMENTS.items():
                safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "sans_nom"
                (d / f"{safe}.json").write_text(
                    json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def _open_folder(self):
        d = data_dir() / "elements"
        d.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(d)))
# --------------------------------------------------------------------------- #
# Contrôleur : tray + service + instance unique + connexion + paramètres
# --------------------------------------------------------------------------- #
class Controller:
    def __init__(self, qapp: QApplication):
        self.qapp = qapp
        self.cfg = load_config()
        self.port = int(self.cfg.get("port", PORT))
        self.ip = local_ip()
        self._conn_server = start_connection_server(self.port)
        self.window = MainWindow(self)
        self._layout_designer = None
        self._panel_designer = None
        self._element_designer = None
        self.tray = None
        self.act_min = None
        self._min_syncing = False
        self._icons = {
            True: QIcon(str(assets_dir() / "icon_on.png")),
            False: QIcon(str(assets_dir() / "icon_off.png")),
        }
        self._build_tray()
        self._build_single_instance_server()
        self._set_service(on=True)
        # actions envoyées depuis la page compagnon (web / 2e écran)
        set_action_hook(self._on_deck_action)

        # rafraîchir la liste des appareils connectés périodiquement (B-6)
        self._timer = QTimer(self.qapp)
        self._timer.timeout.connect(self.window.refresh_devices)
        self._timer.start(700)
        # B-6/B-7 : redimensionner un écran PC met les listes à jour aussitôt
        for s in QGuiApplication.screens():
            s.geometryChanged.connect(lambda *a: self.window.refresh_devices())
        # démarrage : page ou minimisé
        if self.cfg.get("start_minimized", False):
            self.window.hide()
        else:
            self.window.show()

    def _on_deck_action(self, act: dict) -> None:
        """Bouton pressé depuis le deck web : notif tray (retour visuel
        côté téléphone géré par la page elle-même)."""
        el = act.get("element", "?")
        pan = act.get("panel", "?")
        self.notify(f"Deck {act.get('ip', '?')} : {pan} › {el}")

    def send_action(self, panel: str, e: dict, value=None) -> None:
        """Action montante depuis une surface Qt (preview, designer) : passe
        par le bridge unique (journal + tray + sink)."""
        act = {"layout": self.cfg.get("layout"), "panel": panel,
               "element": e.get("nom"), "fonction": e.get("fonction") or "",
               "value": value, "ip": "local", "at": time.time()}
        BRIDGE.send(act)

    # --- instance unique : serveur local (un 2e clic -> afficher) ---
    def _build_single_instance_server(self) -> None:
        QLocalServer.removeServer(SINGLE_SERVER)
        self.si_server = QLocalServer(self.qapp)
        self.si_server.newConnection.connect(self._on_si_connection)
        self.si_server.listen(SINGLE_SERVER)

    def _on_si_connection(self) -> None:
        sock = self.si_server.nextPendingConnection()
        if sock is not None:
            self.show_window()  # une nouvelle instance a cliqué -> ouvrir la page
            sock.disconnectFromServer()
            sock.deleteLater()

    # --- tray ---
    def _build_tray(self) -> None:
        self.tray = QSystemTrayIcon(self.qapp)
        self.menu = QMenu()
        act_show = self.menu.addAction("Ouvrir la page")
        act_show.triggered.connect(self.show_window)
        self.menu.addSeparator()
        self.act_min = self.menu.addAction("Démarrer en mode minimisé")
        self.act_min.setCheckable(True)
        self.act_min.setChecked(bool(self.cfg.get("start_minimized", False)))
        self.act_min.toggled.connect(lambda c: self._set_min(c, "tray"))
        self.menu.addSeparator()
        act_stop = self.menu.addAction("Arrêter le service StarCommand")
        act_stop.triggered.connect(self.stop_service)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _on_tray_activated(self, reason) -> None:
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.show_window()

    # --- actions ---
    def show_window(self) -> None:
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()

    def open_layout_designer(self) -> None:
        """Ouvre le designer de layout (point 4A)."""
        if self._layout_designer is None:
            self._layout_designer = LayoutDesignerWindow(self)
        self._layout_designer.show()
        self._layout_designer.raise_()
        self._layout_designer.activateWindow()
        # Ajuste la vue (zoom/pan) une fois la preview dimensionnée.
        QTimer.singleShot(0, self._layout_designer._reframe)

    def open_panel_designer(self) -> None:
        """Ouvre le designer de panneaux (point 4B)."""
        if self._panel_designer is None:
            self._panel_designer = PanelDesignerWindow(self)
        self._panel_designer.show()
        self._panel_designer.raise_()
        self._panel_designer.activateWindow()

    def open_element_designer(self) -> None:
        """Ouvre le designer d'éléments (point 4C)."""
        if self._element_designer is None:
            self._element_designer = ElementDesignerWindow(self)
        self._element_designer.show()
        self._element_designer.raise_()
        self._element_designer.activateWindow()

    def _set_min(self, checked: bool, source: str) -> None:
        if self._min_syncing:
            return
        self._min_syncing = True
        self.cfg["start_minimized"] = bool(checked)
        save_config(self.cfg)
        if source != "tray" and self.act_min is not None:
            self.act_min.setChecked(bool(checked))
        self._min_syncing = False

    def stop_service(self) -> None:
        """Arrêter le service : la page principale et les paramètres se ferment,
        les designers restent ouverts de façon indépendante ; l'app quitte
        seulement quand le dernier designer est fermé (retour user vA.0.3)."""
        self._set_service(on=False)
        self.tray.hide()
        # la page paramétrée est fermée (retour au menu principal puis masquage)
        self.window.stacked.setCurrentIndex(0)
        self.window.hide()
        designers = (
            self._layout_designer,
            getattr(self, "_panel_designer", None),
            getattr(self, "_element_designer", None),
        )
        open_designers = [w for w in designers if w is not None and w.isVisible()]
        if not open_designers:
            self.qapp.quit()
        else:
            for w in open_designers:
                w.destroyed.connect(lambda *_: self._maybe_quit_after_designers())

    def _maybe_quit_after_designers(self) -> None:
        designers = (
            self._layout_designer,
            getattr(self, "_panel_designer", None),
            getattr(self, "_element_designer", None),
        )
        alive = [w for w in designers if w is not None and w.isVisible()]
        if not alive and not self.tray.isVisible():
            self.qapp.quit()

    def confirm_stop(self) -> None:
        """Bouton ⏻ : confirmation puis arrêt du service."""
        reply = QMessageBox.question(
            self.window,
            APP_NAME,
            "Arrêter le service StarCommand ?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            self.stop_service()

    # --- état du service (reflété par l'icône du tray + la page) ---
    def _set_service(self, on: bool) -> None:
        self.tray.setIcon(self._icons[on])
        self.tray.setToolTip(f"{APP_NAME} — service {'actif' if on else 'arrêté'}")
        self.window.status_dot.setStyleSheet(
            "color: #50dc82; font-size: 15px;" if on else "color: #e0533a; font-size: 15px;"
        )
        self.window.status_text.setText("ACTIF" if on else "ARRÊTÉ")

    def notify(self, msg: str) -> None:
        if self.tray is not None and self.tray.isVisible():
            self.tray.showMessage(APP_NAME, msg, self._icons[True], 2500)


def main() -> int:
    # Instance unique : si un StarCommand tourne déjà, on lui demande d'ouvrir
    # sa fenêtre et on quitte (pas de 2e instance).
    if _is_second_instance():
        _signal_existing_instance()
        return 0

    qapp = QApplication(sys.argv)
    qapp.setApplicationName(APP_NAME)
    qapp.setApplicationDisplayName(APP_NAME)
    qapp.setQuitOnLastWindowClosed(False)  # fermer la page ne quitte PAS l'app
    # Palette sombre : les zones sans QSS explicite (viewports de QScrollArea,
    # QGroupBox, items de QComboBox) n'heritent plus du gris clair par defaut.
    from PySide6.QtGui import QPalette, QColor
    pal = qapp.palette()
    pal.setColor(QPalette.Window, QColor("#0b0f14"))
    pal.setColor(QPalette.Base, QColor("#0d131a"))
    pal.setColor(QPalette.AlternateBase, QColor("#10161d"))
    pal.setColor(QPalette.Button, QColor("#14222b"))
    pal.setColor(QPalette.WindowText, QColor("#cfe3e8"))
    pal.setColor(QPalette.Text, QColor("#cfe3e8"))
    pal.setColor(QPalette.ButtonText, QColor("#cfe3e8"))
    pal.setColor(QPalette.Highlight, QColor("#1f3a4a"))
    pal.setColor(QPalette.HighlightedText, QColor("#eafcff"))
    pal.setColor(QPalette.ToolTipBase, QColor("#10161d"))
    pal.setColor(QPalette.ToolTipText, QColor("#cfe3e8"))
    pal.setColor(QPalette.PlaceholderText, QColor("#5f7480"))
    pal.setColor(QPalette.Link, QColor("#ffce54"))
    qapp.setPalette(pal)
    qapp.setStyleSheet(STYLE)
    load_data_from_disk()  # layouts/panneaux/éléments lus depuis le disque (source de vérité)
    Controller(qapp)
    return qapp.exec()


if __name__ == "__main__":
    sys.exit(main())
