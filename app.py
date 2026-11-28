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
from PySide6.QtCore import QCoreApplication, Qt, QTimer
from PySide6.QtGui import QIcon, QImage, QPixmap, QIntValidator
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
    QSpinBox,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "StarCommand"
SUBTITLE = "mock-up · étape 2 — menu principal"
VERSION = "A.0.2"
PORT = 8090
SINGLE_MUTEX = "StarCommand_SingleInstance_Mutex"
SINGLE_SERVER = "StarCommand_instance"
DEVICE_TTL = 15  # secondes avant de considérer un appareil déconnecté
# Mock data : layouts (écran -> liste de panneaux)
LAYOUTS = {
    "Cockpit": [
        {"num": 1, "nom": "MFD principal", "panneaux": ["MFD puissance", "MFD Shield", "MFD Configuration"]},
        {"num": 2, "nom": "MFD secondaire", "panneaux": ["MFD puissance", "MFD Shield", "MFD Configuration"]},
    ],
    "Cockpit 3 écrans": [
        {"num": 1, "nom": "MFD principal", "panneaux": ["MFD puissance"]},
        {"num": 2, "nom": "MFD secondaire", "panneaux": ["MFD Shield"]},
        {"num": 3, "nom": "TPS", "panneaux": ["Contrôle caméra", "État santé et mission"]},
    ],
}

# Mock data : appareils connus (partagés menu principal + paramètres)
KNOWN_DEVICES = [
    {"ip": "192.168.1.50", "nom": "Pixel 8", "orientation": "portrait", "numero": 1, "taille": '6,1"', "format": "1080×2400"},
    {"ip": "192.168.1.51", "nom": "Galaxy Tab", "orientation": "portrait", "numero": 2, "taille": '11"', "format": "1600×2560"},
    {"ip": "192.168.1.61", "nom": "Écran PC", "orientation": "landscape", "numero": 2, "taille": '27"', "format": "2560×1440"},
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
        base = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "StarCommand"
    else:
        base = Path(__file__).resolve().parent
    base.mkdir(parents=True, exist_ok=True)
    return base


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
                "ua": q.get("ua", [""])[0],
                "last_seen": time.time(),
            }
            self._send(204, "")
        elif u.path == "/api/devices":
            now = time.time()
            items = [
                {"ip": k, **v} for k, v in DEVICES.items() if now - v["last_seen"] < DEVICE_TTL
            ]
            self._send(200, json.dumps(items), "application/json")
        else:
            self._send(200, PHONE_PAGE)


def start_connection_server(port: int = PORT):
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), _Handler)
    except OSError:
        return None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def connected_devices() -> list:
    now = time.time()
    return [
        {"ip": k, **v} for k, v in DEVICES.items() if now - v["last_seen"] < DEVICE_TTL
    ]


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
QLabel#link { color: #5ad1ff; font-size: 14px; font-weight: 600; }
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
QMenu { background: #10161d; border: 1px solid #1f2a35; }
QMenu::item { padding: 6px 20px; }
QMenu::item:selected { background: #16222c; }
QMenu::separator { height: 1px; background: #1c2530; margin: 4px 8px; }
QCheckBox { color: #cfe3e8; padding: 3px 0px; }
QGroupBox { color: #cfe3e8; font-weight: 600; border: 1px solid #1f2a35; border-radius: 8px; margin-top: 12px; padding-top: 10px; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; left: 10px; padding: 0 4px; color: #35e0c8; }
QLabel#panel { background: #14222b; border: 1px solid #1f3a4a; border-radius: 6px; padding: 2px 8px; color: #7fd6c4; font-size: 12px; }
QFrame#designerLeft { background: #0d131a; border-right: 1px solid #1f2a35; }
QFrame#designerRight { background: #0b0f14; }
QWidget#previewSurface { background: #080b0f; border: 1px solid #1f2a35; border-radius: 8px; }
QFrame#screenRect { background: #0e1a22; border: 2px solid #35e0c8; border-radius: 6px; }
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
        self.resize(440, 620)
        self.setMinimumSize(380, 520)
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
        self.btn_settings = QPushButton("⚙")
        self.btn_settings.setObjectName("btnIcon")
        self.btn_settings.setFixedWidth(40)
        self.btn_settings.setToolTip("Paramètres")
        self.btn_settings.clicked.connect(self.ctrl.open_settings)
        header.addWidget(self.btn_settings)
        lay.addLayout(header)

        line = QFrame()
        line.setObjectName("hline")
        lay.addWidget(line)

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
        link = QLabel(f'<a href="{url}">{url}</a>')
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
        lay.addWidget(conn)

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
        dev_lay.addStretch(1)
        lay.addWidget(dev, 1)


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
        self.cmb_layout_main.setFixedWidth(170)
        self.cmb_layout_main.currentIndexChanged.connect(self._render_layout_main)
        lay_title_row.addWidget(self.cmb_layout_main)
        lay_card_lay.addLayout(lay_title_row)
        self.layout_container = QVBoxLayout()
        self.layout_container.setSpacing(4)
        lay_card_lay.addLayout(self.layout_container)
        lay.addWidget(lay_card)
        self._render_layout_main()
        self.refresh_devices()

    def refresh_devices(self) -> None:
        while self.dev_container.count():
            item = self.dev_container.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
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
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(8)
            known = next((k for k in KNOWN_DEVICES if k["ip"] == d["ip"]), None)
            spin = QSpinBox()
            spin.setRange(0, 99)
            spin.setValue(known["numero"] if known else 0)
            spin.setFixedWidth(64)
            spin.setToolTip("Numéro d'écran (éditable)")
            row.addWidget(spin)
            nom = QLabel(known["nom"] if known else d["ip"])
            nom.setObjectName("dev")
            nom.setMinimumWidth(90)
            row.addWidget(nom, 1)
            info = QLabel(f"{d['w']}×{d['h']} · {d['o']}")
            info.setObjectName("dev")
            row.addWidget(info)
            self.dev_container.addWidget(row_w)

    def _render_layout_main(self, *args) -> None:
        """Rend la carte LAYOUT (n° -> nom écran -> panneaux)."""
        while self.layout_container.count():
            item = self.layout_container.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        layout = LAYOUTS.get(self.cmb_layout_main.currentText(), [])
        for ecran in layout:
            row_w = QWidget()
            row = QHBoxLayout(row_w)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(6)
            lbl = QLabel(f'{ecran["num"]} → "{ecran["nom"]}"')
            lbl.setObjectName("dev")
            row.addWidget(lbl)
            for p in ecran["panneaux"]:
                chip = QLabel(f" {p} ")
                chip.setObjectName("panel")
                row.addWidget(chip)
            row.addStretch(1)
            self.layout_container.addWidget(row_w)

    def hide_to_tray(self) -> None:
        self.hide()
        self.ctrl.notify("Page fermée — StarCommand reste actif dans la zone de notification.")

    def closeEvent(self, event) -> None:  # fermer la page ≠ fermer l'app
        event.ignore()
        self.hide_to_tray()


# --------------------------------------------------------------------------- #
# Fenêtre de paramètres (point 3 — minimal pour l'instant)
# --------------------------------------------------------------------------- #
class SettingsWindow(QMainWindow):
    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(f"{APP_NAME} — Paramètres")
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(560, 700)
        self.setMinimumSize(500, 620)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(12)

        title = QLabel("PARAMÈTRES")
        title.setObjectName("title")
        lay.addWidget(title)
        sub = QLabel("point 3 du user journey")
        sub.setObjectName("subtitle")
        lay.addWidget(sub)

        line = QFrame()
        line.setObjectName("hline")
        lay.addWidget(line)

        # — Paramètres : minimisé, port, layout par défaut, designers —
        grp_gen = QGroupBox("Paramètres")
        lay_gen = QVBoxLayout(grp_gen)
        self.chk_min = QCheckBox("Démarrer en mode minimisé")
        self.chk_min.setChecked(bool(self.ctrl.cfg.get("start_minimized", False)))
        self.chk_min.toggled.connect(lambda c: self.ctrl._set_min(c, "settings"))
        lay_gen.addWidget(self.chk_min)
        row_port = QHBoxLayout()
        row_port.addWidget(QLabel("Port utilisé :"))
        self.edit_port = QLineEdit()
        self.edit_port.setValidator(QIntValidator(1, 65535))
        self.edit_port.setText(str(self.ctrl.cfg.get("port", PORT)))
        self.edit_port.setFixedWidth(90)
        btn_test = QPushButton("Tester")
        btn_test.setFixedWidth(70)
        btn_test.clicked.connect(self._test_port)
        btn_apply = QPushButton("Appliquer")
        btn_apply.setFixedWidth(80)
        btn_apply.clicked.connect(self._apply_port)
        row_port.addWidget(self.edit_port)
        row_port.addWidget(btn_test)
        row_port.addWidget(btn_apply)
        row_port.addStretch(1)
        lay_gen.addLayout(row_port)
        self.port_result = QLabel(
            "Port actuellement utilisé : " + str(self.ctrl.cfg.get("port", PORT))
        )
        self.port_result.setObjectName("hint")
        self.port_result.setWordWrap(True)
        lay_gen.addWidget(self.port_result)
        row_lay = QHBoxLayout()
        row_lay.addWidget(QLabel("Layout par défaut à l'allumage :"))
        self.cmb_default_layout = QComboBox()
        self.cmb_default_layout.addItems(list(LAYOUTS.keys()))
        row_lay.addWidget(self.cmb_default_layout, 1)
        lay_gen.addLayout(row_lay)
        lay.addWidget(grp_gen)

        # — Appareils connus : ##, nom, format, taille, orient —
        grp_dev = QGroupBox("Appareils connus")
        self._dev_layout = QVBoxLayout(grp_dev)
        self._dev_layout.setSpacing(6)
        self._known_devices = [dict(d) for d in KNOWN_DEVICES]
        self._render_known_devices()
        lay.addWidget(grp_dev)

        # — Personnalisation : éditeurs —
        grp_pers = QGroupBox("Personnalisation")
        lay_pers = QVBoxLayout(grp_pers)
        btn_panels = QPushButton("Ouvrir l'éditeur de panneaux")
        btn_layouts = QPushButton("Ouvrir l'éditeur de layouts")
        btn_layouts.clicked.connect(self.ctrl.open_layout_designer)
        btn_elements = QPushButton("Ouvrir l'éditeur d'éléments")
        lay_pers.addWidget(btn_panels)
        lay_pers.addWidget(btn_layouts)
        lay_pers.addWidget(btn_elements)
        lay.addWidget(grp_pers)

        lay.addStretch(1)

    def _render_known_devices(self) -> None:
        """Rend la liste des appareils connus (##, nom, format, taille, orient)."""
        lay = self._dev_layout
        while lay.count():
            item = lay.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        if not self._known_devices:
            empty = QLabel("Aucun appareil connu.")
            empty.setObjectName("empty")
            lay.addWidget(empty)
            return
        for i, dev in enumerate(self._known_devices):
            row_w = QWidget()
            row = QHBoxLayout(row_w)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(6)
            spin_num = QSpinBox()
            spin_num.setRange(0, 99)
            spin_num.setValue(dev["numero"])
            spin_num.setFixedWidth(64)
            spin_num.setToolTip("Numéro d'écran")
            row.addWidget(spin_num)
            edit_nom = QLineEdit(dev["nom"])
            edit_nom.setPlaceholderText("nom familier")
            edit_nom.setToolTip(f"ID fixe : {dev['ip']}")
            row.addWidget(edit_nom, 1)
            fmt = QLabel(dev.get("format", "—"))
            fmt.setObjectName("dev")
            fmt.setFixedWidth(84)
            row.addWidget(fmt)
            taille = QLabel(dev.get("taille", "—"))
            taille.setObjectName("dev")
            taille.setFixedWidth(40)
            row.addWidget(taille)
            cmb_ori = QComboBox()
            cmb_ori.addItems(["portrait", "landscape"])
            cmb_ori.setCurrentText(dev["orientation"])
            row.addWidget(cmb_ori)
            btn_oublier = QPushButton("Oublier")
            btn_oublier.setFixedWidth(72)
            btn_oublier.clicked.connect(lambda _=False, idx=i: self._forget_device(idx))
            row.addWidget(btn_oublier)
            lay.addWidget(row_w)

    def _forget_device(self, idx: int) -> None:
        """Oublier un appareil connu (le retire de la liste)."""
        if 0 <= idx < len(self._known_devices):
            self._known_devices.pop(idx)
            self._render_known_devices()

    def _test_port(self) -> None:
        """Teste la disponibilité du port choisi."""
        txt = self.edit_port.text().strip()
        if not txt:
            self.port_result.setText("Saisissez un port.")
            return
        port = int(txt)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("0.0.0.0", port))
            ok = True
        except OSError:
            ok = False
        finally:
            s.close()
        if ok:
            self.port_result.setText(f"Port {port} : disponible ✓")
        else:
            self.port_result.setText(
                f"Port {port} : occupé ✗ (port actuel : {self.ctrl.cfg.get('port', PORT)})"
            )

    def _apply_port(self) -> None:
        """Sauvegarde le nouveau port (appliqué au prochain lancement)."""
        txt = self.edit_port.text().strip()
        if not txt:
            self.port_result.setText("Saisissez un port.")
            return
        port = int(txt)
        self.ctrl.cfg["port"] = port
        save_config(self.ctrl.cfg)
        self.port_result.setText(
            f"Port {port} sauvegardé — relancez l'app pour l'appliquer."
        )



# --------------------------------------------------------------------------- #
# Designer de layout (point 4A)
# --------------------------------------------------------------------------- #
class ScreenRect(QFrame):
    """Rectangle d'écran dans la preview (déplaçable à la souris)."""

    def __init__(self, screen: dict, parent=None):
        super().__init__(parent)
        self.screen = screen
        self.setObjectName("screenRect")
        self._drag = None
        w, h = 220, 130
        fmt = screen.get("format", "16:9")
        try:
            fw, fh = (int(x) for x in fmt.split(":"))
            if fh > 0:
                h = max(70, min(300, int(w * fh / fw)))
        except Exception:
            pass
        self.setFixedSize(w, h)
        self._build_content()

    def _build_content(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(4)
        nom = QLabel(self.screen.get("nom", "?"))
        nom.setStyleSheet("color: #eafcff; font-weight: 700; font-size: 13px;")
        lay.addWidget(nom)
        band = QHBoxLayout()
        band.setSpacing(3)
        for p in self.screen.get("panneaux", []):
            tab = QLabel(f" {p} ")
            tab.setStyleSheet(
                "color: #7fd6c4; background: #14222b; border-radius: 4px; "
                "padding: 1px 4px; font-size: 11px;"
            )
            band.addWidget(tab)
        band.addStretch(1)
        lay.addLayout(band)
        lay.addStretch(1)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag = event.position().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag is None:
            return
        delta = event.position().toPoint() - self._drag
        self._drag = event.position().toPoint()
        parent = self.parentWidget()
        if parent is not None:
            x = max(0, min(self.x() + delta.x(), parent.width() - self.width()))
            y = max(0, min(self.y() + delta.y(), parent.height() - self.height()))
            self.move(x, y)
        event.accept()

    def mouseReleaseEvent(self, event):
        self._drag = None


class LayoutDesignerWindow(QMainWindow):
    """Designer de layout (point 4A) : créer / modifier / supprimer des layouts."""

    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(f"{APP_NAME} — Designer de layout")
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(1100, 720)
        self.setMinimumSize(900, 600)
        self._layout_name = list(LAYOUTS.keys())[0]
        self._selected = 0
        self._build_ui()

    def _screens(self) -> list:
        return LAYOUTS.get(self._layout_name, [])

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        main_lay = QHBoxLayout(root)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        # --- gauche : LAYOUT (liste écrans/panneaux) + ECRAN (settings) ---
        left = QFrame()
        left.setObjectName("designerLeft")
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(12, 12, 12, 12)
        left_lay.setSpacing(10)

        title = QLabel("LAYOUT DESIGNER")
        title.setObjectName("title")
        left_lay.addWidget(title)

        row_name = QHBoxLayout()
        row_name.addWidget(QLabel("Layout :"))
        self.edit_layout_name = QLineEdit(self._layout_name)
        self.edit_layout_name.editingFinished.connect(self._on_layout_name)
        row_name.addWidget(self.edit_layout_name, 1)
        left_lay.addLayout(row_name)

        self.screens_container = QVBoxLayout()
        self.screens_container.setSpacing(8)
        left_lay.addLayout(self.screens_container)

        btn_add = QPushButton("+ Ajouter un écran")
        btn_add.clicked.connect(self._add_screen)
        left_lay.addWidget(btn_add)

        grp = QGroupBox("Écran sélectionné")
        gl = QVBoxLayout(grp)
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Bande :"))
        self.cmb_band = QComboBox()
        self.cmb_band.addItems(["haut", "bas", "gauche", "droite"])
        self.cmb_band.currentTextChanged.connect(self._on_band)
        r1.addWidget(self.cmb_band, 1)
        gl.addLayout(r1)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Flèches :"))
        self.cmb_arrow = QComboBox()
        self.cmb_arrow.addItems(["extrémités", "début", "fin"])
        self.cmb_arrow.currentTextChanged.connect(self._on_arrow)
        r2.addWidget(self.cmb_arrow, 1)
        gl.addLayout(r2)
        self.chk_tabs = QCheckBox("Afficher les noms des onglets")
        self.chk_tabs.setChecked(True)
        self.chk_tabs.toggled.connect(self._on_tabs)
        gl.addWidget(self.chk_tabs)
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("Couleur onglets :"))
        self.btn_color = QPushButton("…")
        self.btn_color.setFixedWidth(40)
        self.btn_color.clicked.connect(self._pick_color)
        r3.addWidget(self.btn_color)
        r3.addStretch(1)
        gl.addLayout(r3)
        r4 = QHBoxLayout()
        r4.addWidget(QLabel("Nom de l'écran :"))
        self.edit_snom = QLineEdit()
        self.edit_snom.editingFinished.connect(self._on_snom)
        r4.addWidget(self.edit_snom, 1)
        gl.addLayout(r4)
        left_lay.addWidget(grp)
        left_lay.addStretch(1)
        main_lay.addWidget(left, 1)

        # --- droite : PREVIEW ---
        right = QFrame()
        right.setObjectName("designerRight")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(12, 12, 12, 12)
        rl.setSpacing(10)
        pt = QLabel("PREVIEW")
        pt.setObjectName("cardTitle")
        rl.addWidget(pt)
        self.preview = QWidget()
        self.preview.setObjectName("previewSurface")
        rl.addWidget(self.preview, 1)
        main_lay.addWidget(right, 2)

        self._render_screens()
        self._render_preview()

    # --- rendu ---
    def _render_screens(self):
        while self.screens_container.count():
            item = self.screens_container.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        for i, scr in enumerate(self._screens()):
            card = QFrame()
            card.setObjectName("card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(8, 8, 8, 8)
            cl.setSpacing(4)
            row = QHBoxLayout()
            lbl = QLabel(f'Écran {scr["num"]}')
            lbl.setStyleSheet("font-weight: 700; color: #35e0c8;")
            row.addWidget(lbl)
            row.addStretch(1)
            b_add = QPushButton("+")
            b_add.setFixedWidth(28)
            b_add.setToolTip("Ajouter un panneau")
            b_add.clicked.connect(lambda _=False, idx=i: self._add_panel(idx))
            row.addWidget(b_add)
            b_del = QPushButton("✕")
            b_del.setFixedWidth(28)
            b_del.setToolTip("Supprimer l'écran")
            b_del.clicked.connect(lambda _=False, idx=i: self._del_screen(idx))
            row.addWidget(b_del)
            cl.addLayout(row)
            for j, p in enumerate(scr.get("panneaux", [])):
                prow = QHBoxLayout()
                plbl = QLabel(f"  {j + 1}. {p}")
                plbl.setObjectName("dev")
                prow.addWidget(plbl, 1)
                b_up = QPushButton("↑")
                b_up.setFixedWidth(24)
                b_up.clicked.connect(lambda _=False, si=i, pj=j: self._move_panel(si, pj, -1))
                prow.addWidget(b_up)
                b_dn = QPushButton("↓")
                b_dn.setFixedWidth(24)
                b_dn.clicked.connect(lambda _=False, si=i, pj=j: self._move_panel(si, pj, 1))
                prow.addWidget(b_dn)
                b_dp = QPushButton("✕")
                b_dp.setFixedWidth(24)
                b_dp.clicked.connect(lambda _=False, si=i, pj=j: self._del_panel(si, pj))
                prow.addWidget(b_dp)
                cl.addLayout(prow)
            self.screens_container.addWidget(card)
        self._sync_selected()

    def _sync_selected(self):
        screens = self._screens()
        if not screens:
            return
        self._selected = min(self._selected, len(screens) - 1)
        scr = screens[self._selected]
        self.cmb_band.blockSignals(True)
        self.cmb_arrow.blockSignals(True)
        self.chk_tabs.blockSignals(True)
        self.cmb_band.setCurrentText(scr.get("bande", "haut"))
        self.cmb_arrow.setCurrentText(scr.get("fleches", "extrémités"))
        self.chk_tabs.setChecked(scr.get("onglets", True))
        self.edit_snom.setText(scr.get("nom", ""))
        self.cmb_band.blockSignals(False)
        self.cmb_arrow.blockSignals(False)
        self.chk_tabs.blockSignals(False)

    def _render_preview(self):
        for child in self.preview.findChildren(QFrame):
            child.setParent(None)
            child.deleteLater()
        for i, scr in enumerate(self._screens()):
            r = ScreenRect(scr, self.preview)
            r.move(20 + (i % 3) * 240, 20 + (i // 3) * 170)
            r.show()

    # --- actions ---
    def _on_layout_name(self):
        new = self.edit_layout_name.text().strip()
        if not new:
            return
        old = self._layout_name
        if new != old:
            if old in LAYOUTS:
                LAYOUTS[new] = LAYOUTS.pop(old)
            self._layout_name = new
        self._render_screens()
        self._render_preview()

    def _add_screen(self):
        screens = self._screens()
        num = max([s["num"] for s in screens], default=0) + 1
        screens.append({"num": num, "nom": f"Écran {num}", "panneaux": [], "format": "16:9"})
        self._render_screens()
        self._render_preview()

    def _del_screen(self, idx):
        screens = self._screens()
        if 0 <= idx < len(screens):
            if screens[idx].get("panneaux"):
                reply = QMessageBox.question(
                    self, APP_NAME,
                    "Supprimer cet écran et ses panneaux ?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
                )
                if reply != QMessageBox.Yes:
                    return
            screens.pop(idx)
            self._selected = min(self._selected, max(0, len(screens) - 1))
            self._render_screens()
            self._render_preview()

    def _add_panel(self, idx):
        screens = self._screens()
        if 0 <= idx < len(screens):
            screens[idx].setdefault("panneaux", []).append("Nouveau panneau")
            self._render_screens()
            self._render_preview()

    def _del_panel(self, si, pj):
        screens = self._screens()
        if 0 <= si < len(screens):
            panels = screens[si].get("panneaux", [])
            if 0 <= pj < len(panels):
                panels.pop(pj)
                self._render_screens()
                self._render_preview()

    def _move_panel(self, si, pj, delta):
        screens = self._screens()
        if 0 <= si < len(screens):
            panels = screens[si].get("panneaux", [])
            nj = pj + delta
            if 0 <= nj < len(panels):
                panels[pj], panels[nj] = panels[nj], panels[pj]
                self._render_screens()
                self._render_preview()

    def _on_band(self, txt):
        self._set_screen_field("bande", txt)

    def _on_arrow(self, txt):
        self._set_screen_field("fleches", txt)

    def _on_tabs(self, checked):
        self._set_screen_field("onglets", checked)

    def _on_snom(self):
        self._set_screen_field("nom", self.edit_snom.text())

    def _set_screen_field(self, key, value):
        screens = self._screens()
        if screens:
            screens[self._selected][key] = value
            self._render_preview()

    def _pick_color(self):
        from PySide6.QtGui import QColor
        from PySide6.QtWidgets import QColorDialog
        c = QColorDialog.getColor(QColor("#35e0c8"), self)
        if c.isValid():
            self.btn_color.setStyleSheet(f"background: {c.name()};")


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
        self.settings = None
        self._layout_designer = None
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
        # rafraîchir la liste des appareils connectés périodiquement
        self._timer = QTimer(self.qapp)
        self._timer.timeout.connect(self.window.refresh_devices)
        self._timer.start(2000)
        # démarrage : page ou minimisé
        if self.cfg.get("start_minimized", False):
            self.window.hide()
        else:
            self.window.show()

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

    def open_settings(self) -> None:
        if self.settings is None:
            self.settings = SettingsWindow(self)
        self.settings.show()
        self.settings.raise_()
        self.settings.activateWindow()

    def open_layout_designer(self) -> None:
        """Ouvre le designer de layout (point 4A)."""
        if self._layout_designer is None:
            self._layout_designer = LayoutDesignerWindow(self)
        self._layout_designer.show()
        self._layout_designer.raise_()
        self._layout_designer.activateWindow()

    def _set_min(self, checked: bool, source: str) -> None:
        if self._min_syncing:
            return
        self._min_syncing = True
        self.cfg["start_minimized"] = bool(checked)
        save_config(self.cfg)
        if source != "tray" and self.act_min is not None:
            self.act_min.setChecked(bool(checked))
        if (
            source != "settings"
            and self.settings is not None
            and self.settings.chk_min is not None
        ):
            self.settings.chk_min.setChecked(bool(checked))
        self._min_syncing = False

    def stop_service(self) -> None:
        """Arrêter le service = éteindre l'app (l'icône disparaît du tray)."""
        self._set_service(on=False)
        self.tray.hide()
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
    qapp.setStyleSheet(STYLE)
    Controller(qapp)
    return qapp.exec()


if __name__ == "__main__":
    sys.exit(main())
