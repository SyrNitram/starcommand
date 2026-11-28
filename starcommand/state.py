"""Store d'état central : dictionnaire plat à chemins pointés ("actor.health").

Toutes les sources (télémétrie, fonctions, host) écrivent ici ; l'API pousse
les changements vers les compagnons.
"""
from __future__ import annotations

import time
from typing import Any, Optional


class StateStore:
    def __init__(self) -> None:
        self._data: dict[str, Any] = {}
        self._last_update: float = 0.0

    # ------------------------------------------------------------------ écriture
    def set(self, path: str, value: Any) -> bool:
        """Set une clé. Retourne True si la valeur a changé."""
        if self._data.get(path) == value:
            return False
        self._data[path] = value
        self._last_update = time.time()
        return True

    def update(self, mapping: dict[str, Any]) -> list[str]:
        """Set plusieurs clés. Retourne la liste des chemins changés."""
        changed: list[str] = []
        for path, value in mapping.items():
            if self.set(path, value):
                changed.append(path)
        return changed

    def clear_prefix(self, prefix: str) -> None:
        for key in [k for k in self._data if k.startswith(prefix)]:
            del self._data[key]

    # ------------------------------------------------------------------ lecture
    def get(self, path: str, default: Any = None) -> Any:
        return self._data.get(path, default)

    def snapshot(self) -> dict[str, Any]:
        return dict(self._data)

    def diff(self, last: dict[str, Any]) -> dict[str, Any]:
        """Clés dont la valeur a changé depuis `last` (nouvelle valeur)."""
        out: dict[str, Any] = {}
        for key, value in self._data.items():
            if last.get(key) != value:
                out[key] = value
        return out

    @property
    def last_update(self) -> float:
        return self._last_update
