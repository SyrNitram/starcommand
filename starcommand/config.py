"""Store de configuration : panels, layouts, fonctions personnalisées, routines, réglages.

Tout est persisté en JSON sous data/ (un fichier par entité). Les changements
notifient l'API qui diffuse `config_changed` aux compagnons.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Optional

log = logging.getLogger("starcommand.config")

ENTITIES = ("panels", "layouts", "functions", "routines", "mfds")


def _slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or uuid.uuid4().hex[:8]


class ConfigStore:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = Path(data_dir)
        self.panels: dict[str, dict] = {}
        self.layouts: dict[str, dict] = {}
        self.functions: dict[str, dict] = {}
        self.routines: dict[str, dict] = {}
        self.mfds: dict[str, dict] = {}
        self.settings: dict[str, Any] = {}
        self.on_change: Optional[Callable[[str, str], None]] = None  # (entity, id)
        self._load_all()

    # ------------------------------------------------------------------ persistance
    def _entity_dir(self, entity: str) -> Path:
        return self.data_dir / entity

    def _load_all(self) -> None:
        for entity in ENTITIES:
            d = self._entity_dir(entity)
            store = getattr(self, entity)
            if d.is_dir():
                for f in d.glob("*.json"):
                    try:
                        item = json.loads(f.read_text(encoding="utf-8"))
                        store[item.get("id", f.stem)] = item
                    except Exception:
                        log.warning("config : fichier illisible %s", f)
        settings_file = self.data_dir / "settings.json"
        if settings_file.exists():
            try:
                self.settings = json.loads(settings_file.read_text(encoding="utf-8"))
            except Exception:
                self.settings = {}
        if not self.panels and not self.layouts:
            self._seed_defaults()
        if not self.mfds:
            self._seed_default_mfds()

    def _save(self, entity: str, item: dict) -> None:
        d = self._entity_dir(entity)
        d.mkdir(parents=True, exist_ok=True)
        path = d / f"{item['id']}.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    def _delete_file(self, entity: str, item_id: str) -> None:
        path = self._entity_dir(entity) / f"{item_id}.json"
        if path.exists():
            path.unlink()

    def save_settings(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "settings.json").write_text(
            json.dumps(self.settings, ensure_ascii=False, indent=2), encoding="utf-8")

    def _notify(self, entity: str, item_id: str) -> None:
        if self.on_change:
            self.on_change(entity, item_id)

    # ------------------------------------------------------------------ CRUD générique
    def _get_store(self, entity: str) -> dict:
        return getattr(self, entity)

    def list(self, entity: str) -> list[dict]:
        return sorted(self._get_store(entity).values(), key=lambda x: x.get("name", ""))

    def get_item(self, entity: str, item_id: str) -> Optional[dict]:
        return self._get_store(entity).get(item_id)

    def create(self, entity: str, name: str, data: Optional[dict] = None) -> dict:
        store = self._get_store(entity)
        item_id = _slug(name)
        base = item_id
        n = 2
        while item_id in store:
            item_id = f"{base}-{n}"
            n += 1
        item = {"id": item_id, "name": name, "created": time.time(), **(data or {})}
        store[item_id] = item
        self._save(entity, item)
        self._notify(entity, item_id)
        return item

    def update(self, entity: str, item_id: str, data: dict) -> Optional[dict]:
        store = self._get_store(entity)
        item = store.get(item_id)
        if item is None:
            return None
        item.update(data)
        self._save(entity, item)
        self._notify(entity, item_id)
        return item

    def delete(self, entity: str, item_id: str) -> bool:
        store = self._get_store(entity)
        if item_id in store:
            del store[item_id]
            self._delete_file(entity, item_id)
            self._notify(entity, item_id)
            return True
        return False

    def duplicate(self, entity: str, item_id: str) -> Optional[dict]:
        src = self._get_store(entity).get(item_id)
        if src is None:
            return None
        store = self._get_store(entity)
        new_id = _slug(src.get("name", item_id) + " (copie)")
        base = new_id
        n = 2
        while new_id in store:
            new_id = f"{base}-{n}"
            n += 1
        import copy
        item = copy.deepcopy(src)
        item["id"] = new_id
        item["name"] = src.get("name", item_id) + " (copie)"
        store[new_id] = item
        self._save(entity, item)
        self._notify(entity, new_id)
        return item

    # ------------------------------------------------------------------ accès typés
    def get_panel(self, panel_id: str) -> Optional[dict]:
        return self.panels.get(panel_id)

    def get_layout(self, layout_id: str) -> Optional[dict]:
        return self.layouts.get(layout_id)

    def get_function(self, func_id: str) -> Optional[dict]:
        return self.functions.get(func_id)

    def get_routine(self, routine_id: str) -> Optional[dict]:
        return self.routines.get(routine_id)

    def all_panels(self) -> list[dict]:
        return self.list("panels")

    def all_layouts(self) -> list[dict]:
        return self.list("layouts")

    def all_functions(self) -> list[dict]:
        return self.list("functions")

    def all_routines(self) -> list[dict]:
        return self.list("routines")

    # ------------------------------------------------------------------ seed initial
    def _seed_default_mfds(self) -> None:
        self.create("mfds", "MFD Navigation", {
            "screens": [{
                "index": 1,
                "name": "Navigation",
                "panels": ["ind-ship", "ind-altitude", "ind-heading", "btn-nav-next"],
                "active": 0,
                "nav": {"orientation": "horizontal", "show_arrows": True, "show_tabs": True},
            }],
        })
        self.create("mfds", "MFD Energy", {
            "screens": [{
                "index": 1,
                "name": "Énergie",
                "panels": ["ind-power", "ind-h2-fuel", "ind-q-fuel", "ind-boost", "ind-shields"],
                "active": 0,
                "nav": {"orientation": "horizontal", "show_arrows": True, "show_tabs": True},
            }],
        })
        self.create("mfds", "MFD Armement", {
            "screens": [{
                "index": 1,
                "name": "Armement",
                "panels": ["btn-weapons", "btn-countermeasures", "ind-weapons-preset", "ind-shields-level"],
                "active": 0,
                "nav": {"orientation": "horizontal", "show_arrows": True, "show_tabs": True},
            }],
        })
        self.create("mfds", "MFD Crew", {
            "screens": [{
                "index": 1,
                "name": "Équipage",
                "panels": ["ind-health", "ind-oxygen", "ind-heart-rate", "ind-player-name"],
                "active": 0,
                "nav": {"orientation": "horizontal", "show_arrows": True, "show_tabs": True},
            }],
        })

    def _seed_defaults(self) -> None:
        panel = self.create("panels", "Principal", {
            "grid": {"cols": 8, "rows": 4},
            "elements": [
                {"id": "btn-headtracker", "type": "button", "x": 0, "y": 0, "w": 2, "h": 1,
                 "label": "Head tracker", "icon": "🎯", "color": "#4fc3f7",
                 "bind": {"kind": "function", "id": "key.tap", "params": {"keys": "f9"}}},
                {"id": "btn-capture", "type": "button", "x": 2, "y": 0, "w": 2, "h": 1,
                 "label": "Capture", "icon": "📷", "color": "#81c784",
                 "bind": {"kind": "function", "id": "screen.capture", "params": {"mode": "full"}}},
                {"id": "btn-focus", "type": "button", "x": 4, "y": 0, "w": 2, "h": 1,
                 "label": "Focus jeu", "icon": "🖥️", "color": "#ffb74d",
                 "bind": {"kind": "function", "id": "window.focus", "params": {}}},
                {"id": "btn-ptt", "type": "button", "x": 6, "y": 0, "w": 2, "h": 1,
                 "label": "PTT", "icon": "🎙️", "color": "#e57373", "ptt": True, "bind": {}},
                {"id": "ind-health", "type": "indicator", "kind": "bar", "x": 0, "y": 1, "w": 4, "h": 1,
                 "label": "Santé", "path": "actor.health", "min": 0, "max": 100, "unit": ""},
                {"id": "ind-speed", "type": "indicator", "kind": "value", "x": 4, "y": 1, "w": 2, "h": 1,
                 "label": "Vitesse", "path": "vehicle.speed", "decimals": 0, "unit": "m/s"},
                {"id": "ind-fuel", "type": "indicator", "kind": "bar", "x": 6, "y": 1, "w": 2, "h": 1,
                 "label": "H2", "path": "vehicle.h2_fuel", "min": 0, "max": 100, "unit": ""},
                {"id": "ind-ship", "type": "indicator", "kind": "value", "x": 0, "y": 2, "w": 4, "h": 1,
                 "label": "Vaisseau", "path": "vehicle.name", "decimals": 0, "unit": ""},
                {"id": "ind-uec", "type": "indicator", "kind": "value", "x": 4, "y": 2, "w": 4, "h": 1,
                 "label": "UEC", "path": "actor.uec", "decimals": 0, "unit": " ¢"},
            ],
        })
        layout = self.create("layouts", "Layout 1 écran", {
            "screens": [
                {"index": 1, "name": "Principale", "panels": [panel["id"]], "active": 0,
                 "nav": {"orientation": "horizontal", "show_arrows": True, "show_tabs": True,
                         "swipe": True, "arrow_position": "ends",
                         "tab_color": "#1e88e5", "arrow_color": "#1e88e5"}},
            ],
        })
        self.create("routines", "Exemple : ping", {
            "mode": "once",
            "steps": [
                {"type": "call", "target": "log", "params": {"message": "routine ping démarrée"}},
                {"type": "wait", "seconds": 0.5},
                {"type": "call", "target": "toast", "params": {"message": "Ping !", "duration": 2}},
                {"type": "call", "target": "state.set", "params": {"path": "local.last_ping", "value": "ok"}},
            ],
        })
        self.save_settings()
        log.info("config : configuration par défaut créée")
