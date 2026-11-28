#!/usr/bin/env python3
"""StarCommand — mock-up · Étape 1 : Allumage de l'app.

Mock-up sans back-end, pour faire avancer le user journey et l'architecture
visuelle de l'app. Cette version implémente UNIQUEMENT l'étape 1 de la doc :

  1. L'app démarre depuis une icône unique.
  2. Elle affiche une page (fenêtre) qui peut être FERMÉE sans fermer l'app.
  3. L'app reste présente dans la zone de notification (tray, bas-droite).
  4. Réglage « Démarrer en mode minimisé » : au démarrage, ne pas afficher la
     page, rester seulement dans la zone de notification.
  5. L'icône du tray indique l'état d'allumage du service (actif / arrêté).
  6. Le menu du tray donne accès à l'app : ouvrir la page + arrêter le service.

Lancement :  python app.py        (dev)
              StarCommand.exe      (package, icône unique)
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QPushButton,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtNetwork import QLocalServer, QLocalSocket

APP_NAME = "StarCommand"
SUBTITLE = "mock-up · étape 1 — allumage"
SINGLE_MUTEX = "StarCommand_SingleInstance_Mutex"
SINGLE_SERVER = "StarCommand_instance"

# --------------------------------------------------------------------------- #
# Chemins (gère le mode « gelé » PyInstaller : assets packés vs config stable)
# --------------------------------------------------------------------------- #
def _frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def assets_dir() -> Path:
    """Icônes / ressources en lecture seule."""
    if _frozen():
        return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "assets"
    return Path(__file__).resolve().parent / "assets"


def data_dir() -> Path:
    """Emplacement stable et écriture pour la config."""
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
# Styles (architecture visuelle : cockpit sombre, accent cyan)
# --------------------------------------------------------------------------- #
STYLE = """
* { color: #cfe3e8; font-family: "Segoe UI", "Inter", sans-serif; font-size: 13px; }
QMainWindow, QWidget#root { background: #0b0f14; }
QLabel#title { font-size: 20px; font-weight: 700; color: #eafcff; letter-spacing: 3px; }
QLabel#subtitle { font-size: 11px; color: #5f7480; letter-spacing: 1px; }
QLabel#statusText { font-size: 11px; color: #7fd6c4; letter-spacing: 2px; font-weight: 600; }
QLabel#cardTitle { color: #35e0c8; font-size: 12px; letter-spacing: 4px; font-weight: 700; }
QLabel#cardSub { color: #8aa0ab; font-size: 13px; }
QLabel#footNote { color: #4d5f6a; font-size: 11px; }
QFrame#hline { max-height: 1px; min-height: 1px; background: #1c2530; border: none; }
QFrame#card { background: #10161d; border: 1px solid #1f2a35; border-radius: 10px; }
QPushButton#btnGhost {
    background: transparent; border: 1px solid #26313d; border-radius: 8px;
    padding: 8px 14px; color: #cfe3e8;
}
QPushButton#btnGhost:hover { background: #141c24; border-color: #35e0c8; }
QMenu { background: #10161d; border: 1px solid #1f2a35; }
QMenu::item { padding: 6px 20px; }
QMenu::item:selected { background: #16222c; }
QMenu::separator { height: 1px; background: #1c2530; margin: 4px 8px; }
QCheckBox { color: #cfe3e8; padding: 3px 0px; }
"""


# --------------------------------------------------------------------------- #
# Fenêtre principale (« la page »)
# --------------------------------------------------------------------------- #
class MainWindow(QMainWindow):
    def __init__(self, controller: "Controller"):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(assets_dir() / "icon_window.png")))
        self.resize(460, 560)
        self.setMinimumSize(380, 460)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(22, 20, 22, 18)
        lay.setSpacing(12)

        # --- en-tête : nom + état du service ---
        header = QHBoxLayout()
        header.setSpacing(10)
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
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #50dc82; font-size: 15px;")
        self.status_text = QLabel("SERVICE ACTIF")
        self.status_text.setObjectName("statusText")
        header.addWidget(self.status_dot)
        header.addWidget(self.status_text)
        lay.addLayout(header)

        line = QFrame()
        line.setObjectName("hline")
        lay.addWidget(line)

        # --- carte centrale : placeholder « premier menu » ---
        card = QFrame()
        card.setObjectName("card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(18, 22, 18, 22)
        card_lay.setSpacing(10)
        card_title = QLabel("PREMIER MENU")
        card_title.setObjectName("cardTitle")
        card_sub = QLabel(
            "Contenu à définir — étape suivante du user journey.\n\n"
            "Cette page est le point d'entrée de l'app. Son contenu sera\n"
            "itéré étape par étape, selon tes consignes."
        )
        card_sub.setObjectName("cardSub")
        card_sub.setWordWrap(True)
        card_lay.addWidget(card_title)
        card_lay.addWidget(card_sub)
        card_lay.addStretch(1)
        lay.addWidget(card, 1)

        # --- pied : note + action ---
        note = QLabel("Fermer la page la replie dans la zone de notification.")
        note.setObjectName("footNote")
        lay.addWidget(note)
        footer = QHBoxLayout()
        footer.setSpacing(10)
        btn_close = QPushButton("Fermer (tray)")
        btn_close.setObjectName("btnGhost")
        btn_close.setToolTip("Ferme la page — l'app reste actif dans le tray.")
        btn_close.clicked.connect(self.hide_to_tray)
        footer.addWidget(btn_close)
        footer.addStretch(1)
        lay.addLayout(footer)

    def hide_to_tray(self) -> None:
        self.hide()
        self.ctrl.notify("Page fermée — StarCommand reste actif dans la zone de notification.")

    def closeEvent(self, event) -> None:  # fermer la page ≠ fermer l'app
        event.ignore()
        self.hide_to_tray()


# --------------------------------------------------------------------------- #
# Contrôleur : tray + service + réglages
# --------------------------------------------------------------------------- #
class Controller:
    def __init__(self, qapp: QApplication):
        self.qapp = qapp
        self.cfg = load_config()
        self.window = MainWindow(self)
        self._icons = {
            True: QIcon(str(assets_dir() / "icon_on.png")),
            False: QIcon(str(assets_dir() / "icon_off.png")),
        }
        self._build_tray()
        self._build_server()
        self._set_service(on=True)
        # comportement au démarrage : page ou minimisé
        if self.cfg.get("start_minimized", False):
            self.window.hide()
        else:
            self.window.show()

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
        self.act_min.toggled.connect(self._on_min_toggled)

        self.menu.addSeparator()

        act_stop = self.menu.addAction("Arrêter le service StarCommand")
        act_stop.triggered.connect(self.stop_service)

        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _on_tray_activated(self, reason) -> None:
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.show_window()

    # --- instance unique : serveur local (un 2e clic -> afficher) ---
    def _build_server(self) -> None:
        QLocalServer.removeServer(SINGLE_SERVER)  # nettoie un pipe stale (crash)
        self.server = QLocalServer(self.qapp)
        self.server.newConnection.connect(self._on_new_connection)
        self.server.listen(SINGLE_SERVER)

    def _on_new_connection(self) -> None:
        sock = self.server.nextPendingConnection()
        if sock is not None:
            self.show_window()  # une nouvelle instance a cliqué -> ouvrir la page
            sock.disconnectFromServer()
            sock.deleteLater()

    # --- actions ---
    def show_window(self) -> None:
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()

    def _on_min_toggled(self, checked: bool) -> None:
        self.cfg["start_minimized"] = bool(checked)
        save_config(self.cfg)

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
        self.window.status_text.setText("SERVICE ACTIF" if on else "SERVICE ARRÊTÉ")

    def notify(self, msg: str) -> None:
        if self.tray.isVisible():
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
