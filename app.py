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
from PySide6.QtGui import QIcon, QImage, QPixmap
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
    QPushButton,
    QSpinBox,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "StarCommand"
SUBTITLE = "mock-up · étape 2 — menu principal"
PORT = 8090
SINGLE_MUTEX = "StarCommand_SingleInstance_Mutex"
SINGLE_SERVER = "StarCommand_instance"
DEVICE_TTL = 15  # secondes avant de considérer un appareil déconnecté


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


def start_connection_server():
    try:
        server = ThreadingHTTPServer(("0.0.0.0", PORT), _Handler)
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
    img = qrcode.make(url).convert("RGB")
    qimg = QImage(img.tobytes(), img.width, img.height, QImage.Format_RGB888)
    return QPixmap.fromImage(qimg).scaled(
        size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation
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
        title = QLabel(APP_NAME)
        title.setObjectName("title")
        subtitle = QLabel(SUBTITLE)
        subtitle.setObjectName("subtitle")
        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        header.addLayout(title_block)
        header.addStretch(1)
        self.btn_settings = QPushButton("⚙")
        self.btn_settings.setObjectName("btnIcon")
        self.btn_settings.setFixedWidth(40)
        self.btn_settings.setToolTip("Paramètres")
        self.btn_settings.clicked.connect(self.ctrl.open_settings)
        header.addWidget(self.btn_settings)
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #50dc82; font-size: 15px;")
        self.status_text = QLabel("ACTIF")
        self.status_text.setObjectName("statusText")
        header.addWidget(self.status_dot)
        header.addWidget(self.status_text)
        lay.addLayout(header)

        line = QFrame()
        line.setObjectName("hline")
        lay.addWidget(line)

        # --- carte : démarrage rapide (lien + QR) ---
        conn = QFrame()
        conn.setObjectName("card")
        conn_lay = QVBoxLayout(conn)
        conn_lay.setContentsMargins(16, 16, 16, 16)
        conn_lay.setSpacing(10)
        conn_title = QLabel("DÉMARRAGE RAPIDE")
        conn_title.setObjectName("cardTitle")
        conn_lay.addWidget(conn_title)

        url = f"http://{self.ctrl.ip}:{PORT}/"
        link = QLabel(f'<a href="{url}">{url}</a>')
        link.setObjectName("link")
        link.setTextFormat(Qt.RichText)
        link.setOpenExternalLinks(True)
        link.setTextInteractionFlags(Qt.TextBrowserInteraction)
        conn_lay.addWidget(link)

        qr_row = QHBoxLayout()
        qr_row.setSpacing(12)
        qr_wrap = QFrame()
        qr_wrap.setObjectName("qrframe")
        qr_wrap_lay = QVBoxLayout(qr_wrap)
        qr_wrap_lay.setContentsMargins(6, 6, 6, 6)
        qr_label = QLabel()
        qr_label.setPixmap(make_qr_pixmap(url))
        qr_wrap_lay.addWidget(qr_label)
        qr_row.addWidget(qr_wrap, 0, Qt.AlignTop)
        hint = QLabel("Scannez ce QR avec un appareil\npour le connecter, ou ouvrez le lien.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        qr_row.addWidget(hint, 1)
        conn_lay.addLayout(qr_row)
        lay.addWidget(conn)

        # --- carte : appareils connectés ---
        dev = QFrame()
        dev.setObjectName("card")
        dev_lay = QVBoxLayout(dev)
        dev_lay.setContentsMargins(16, 16, 16, 16)
        dev_lay.setSpacing(8)
        self.dev_title = QLabel("APPAREILS CONNECTÉS (0)")
        self.dev_title.setObjectName("cardTitle")
        dev_lay.addWidget(self.dev_title)
        self.dev_container = QVBoxLayout()
        self.dev_container.setSpacing(4)
        dev_lay.addLayout(self.dev_container)
        dev_lay.addStretch(1)
        lay.addWidget(dev, 1)

        self.refresh_devices()

    def refresh_devices(self) -> None:
        while self.dev_container.count():
            item = self.dev_container.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        devs = connected_devices()
        self.dev_title.setText(f"APPAREILS CONNECTÉS ({len(devs)})")
        if not devs:
            empty = QLabel("Aucun appareil connecté pour l'instant.")
            empty.setObjectName("empty")
            self.dev_container.addWidget(empty)
            return
        for d in devs:
            row = QLabel(f"{d['ip']}   ·   {d['w']}×{d['h']}   ·   {d['o']}")
            row.setObjectName("dev")
            self.dev_container.addWidget(row)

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
        self.resize(540, 600)
        self.setMinimumSize(480, 540)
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

        # — Général : démarrer en mode minimisé (câblé) —
        grp_gen = QGroupBox("Général")
        lay_gen = QVBoxLayout(grp_gen)
        self.chk_min = QCheckBox("Démarrer en mode minimisé")
        self.chk_min.setChecked(bool(self.ctrl.cfg.get("start_minimized", False)))
        self.chk_min.toggled.connect(lambda c: self.ctrl._set_min(c, "settings"))
        lay_gen.addWidget(self.chk_min)
        lay.addWidget(grp_gen)

        # — Layout : sélection du layout actif + designers —
        grp_lay = QGroupBox("Layout")
        lay_lay = QVBoxLayout(grp_lay)
        row_layout = QHBoxLayout()
        row_layout.addWidget(QLabel("Layout actif :"))
        self.cmb_layout = QComboBox()
        self.cmb_layout.addItems(["Layout 1 — 2 écrans", "Layout 2 — 3 écrans"])
        row_layout.addWidget(self.cmb_layout, 1)
        lay_lay.addLayout(row_layout)
        row_des = QHBoxLayout()
        btn_layouts = QPushButton("Ouvrir le designer de layouts")
        btn_panels = QPushButton("Ouvrir le designer de panneaux")
        row_des.addWidget(btn_layouts)
        row_des.addWidget(btn_panels)
        lay_lay.addLayout(row_des)
        lay.addWidget(grp_lay)

        # — Appareils connus : nom, orientation, n° écran, oublier —
        grp_dev = QGroupBox("Appareils connus")
        self._dev_layout = QVBoxLayout(grp_dev)
        self._dev_layout.setSpacing(6)
        self._known_devices = [
            {"nom": "Pixel 8", "orientation": "portrait", "numero": 1},
            {"nom": "Galaxy Tab", "orientation": "landscape", "numero": 2},
        ]
        self._render_known_devices()
        lay.addWidget(grp_dev)

        lay.addStretch(1)

    def _render_known_devices(self) -> None:
        """Rend la liste des appareils connus (nom, orientation, n° écran, oublier)."""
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
            row.setSpacing(8)
            edit_nom = QLineEdit(dev["nom"])
            edit_nom.setPlaceholderText("nom familier")
            cmb_ori = QComboBox()
            cmb_ori.addItems(["portrait", "landscape"])
            cmb_ori.setCurrentText(dev["orientation"])
            spin_num = QSpinBox()
            spin_num.setRange(0, 99)
            spin_num.setValue(dev["numero"])
            spin_num.setFixedWidth(56)
            btn_oublier = QPushButton("Oublier")
            btn_oublier.setFixedWidth(72)
            btn_oublier.clicked.connect(lambda _=False, idx=i: self._forget_device(idx))
            row.addWidget(edit_nom, 1)
            row.addWidget(cmb_ori)
            row.addWidget(spin_num)
            row.addWidget(btn_oublier)
            lay.addWidget(row_w)

    def _forget_device(self, idx: int) -> None:
        """Oublier un appareil connu (le retire de la liste)."""
        if 0 <= idx < len(self._known_devices):
            self._known_devices.pop(idx)
            self._render_known_devices()


# --------------------------------------------------------------------------- #
# Contrôleur : tray + service + instance unique + connexion + paramètres
# --------------------------------------------------------------------------- #
class Controller:
    def __init__(self, qapp: QApplication):
        self.qapp = qapp
        self.cfg = load_config()
        self.ip = local_ip()
        self._conn_server = start_connection_server()
        self.window = MainWindow(self)
        self.settings = None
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
