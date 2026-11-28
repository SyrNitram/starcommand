"""Bus d'événements : publication/abonnement avec motifs ("actor.*", "ui.button_pressed:x").

Les événements sont aussi diffusés aux compagnons via WebSocket.
"""
from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from typing import Any, Callable, Optional

log = logging.getLogger("starcommand.events")

Subscriber = Callable[["Event"], Any]


class Event:
    __slots__ = ("name", "data", "ts")

    def __init__(self, name: str, data: Optional[dict] = None, ts: Optional[float] = None):
        self.name = name
        self.data = data or {}
        self.ts = ts if ts is not None else asyncio.get_event_loop().time()

    def __repr__(self) -> str:  # pragma: no cover
        return f"Event({self.name!r}, {self.data!r})"


def _match(pattern: str, name: str) -> bool:
    if pattern == name:
        return True
    if pattern.endswith(".*"):
        return name.startswith(pattern[:-1])  # "actor.*" -> "actor."
    if pattern == "*":
        return True
    return False


class EventBus:
    def __init__(self) -> None:
        self._subs: dict[str, list[Subscriber]] = defaultdict(list)
        self._waiters: list[tuple[str, asyncio.Future]] = []
        self.history: list[Event] = []  # dernières N pour diagnostic
        self._max_history = 200

    # ------------------------------------------------------------------ abonnement
    def subscribe(self, pattern: str, callback: Subscriber) -> Callable[[], None]:
        self._subs[pattern].append(callback)

        def unsubscribe() -> None:
            try:
                self._subs[pattern].remove(callback)
            except ValueError:
                pass

        return unsubscribe

    # ------------------------------------------------------------------ publication
    def publish(self, name: str, data: Optional[dict] = None) -> Event:
        event = Event(name, data)
        self.history.append(event)
        if len(self.history) > self._max_history:
            self.history = self.history[-self._max_history :]
        for pattern, subs in list(self._subs.items()):
            if _match(pattern, name):
                for cb in list(subs):
                    try:
                        result = cb(event)
                        if asyncio.iscoroutine(result):
                            asyncio.ensure_future(result)
                    except Exception:
                        log.exception("subscriber error for %s", name)
        # réveil des waiters
        still: list[tuple[str, asyncio.Future]] = []
        for pattern, fut in self._waiters:
            if not fut.done() and _match(pattern, name):
                fut.set_result(event)
            elif not fut.done():
                still.append((pattern, fut))
        self._waiters = still
        return event

    # ------------------------------------------------------------------ attente
    async def wait_event(self, pattern: str, timeout: Optional[float] = None) -> Optional[Event]:
        """Attend un événement correspondant au motif. None si timeout."""
        loop = asyncio.get_event_loop()
        fut: asyncio.Future = loop.create_future()
        self._waiters.append((pattern, fut))
        try:
            return await asyncio.wait_for(fut, timeout)
        except asyncio.TimeoutError:
            return None
        finally:
            try:
                self._waiters.remove((pattern, fut))
            except ValueError:
                pass
