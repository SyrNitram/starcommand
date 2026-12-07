# -*- coding: utf-8 -*-
"""Bridge écran <-> jeu : télémétrie descendante + actions montantes.

EX-2 / EX-7 : l'app expose un bridge explicite. Deux interfaces :

  - ``TelemetrySource`` : canal (str) -> valeur courante.
      * ``SimTelemetry``  : backend simulé (dérive lisse déterministe par
        canal) — couvre 100 % du TESTS sans le jeu.
      * ``GrpcTelemetry`` : adaptateur réel prévu pour ``sc.game.telemetry.v1``
        (non testable hors jeu ; renvoie None tant qu'aucun flux n'est branché).
  - ``ActionSink`` : action (dict) -> effet.
      * ``LogSink``  : journalise (RECENT_ACTIONS) + notifie l'UI (tray).
      * ``GameSink`` : adaptateur réel prévu (envoi vers le jeu).

``Bridge`` agrège une source et un sink et expose :
  - ``telemetry_for(channels)`` : {canal: valeur} pour l'affichage ;
  - ``send(action)``            : enregistre + dispatche l'action montante.

Aucune surface (page PC, preview Qt, page web) ne contient de logique
télémétrie ou action elle-même : tout passe par ici (cohérence EX-6).
"""
from __future__ import annotations

import math
import time
from typing import Callable, Dict, Iterable, List, Optional

# --------------------------------------------------------------------------- #
# Catalogue de canaux de télémétrie (inspiré des MFD de Star Citizen)
# kind : "value" (afficheur), "bool" (voyant), "bar" (jauge), "cmd" (contrôle)
# --------------------------------------------------------------------------- #
CHANNELS: Dict[str, dict] = {
    # physique / navigation
    "vehicle.physics.speed":        {"kind": "value", "unit": "m/s",  "min": 0,    "max": 200,  "nom": "Vitesse"},
    "vehicle.physics.altitude":     {"kind": "value", "unit": "m",    "min": 0,    "max": 3000, "nom": "Altitude"},
    "vehicle.physics.heading":      {"kind": "value", "unit": "°",    "min": 0,    "max": 360,  "nom": "Cap"},
    "vehicle.physics.pitch":        {"kind": "value", "unit": "°",    "min": -90,  "max": 90,   "nom": "Tangage"},
    "vehicle.physics.roll":         {"kind": "value", "unit": "°",    "min": -180, "max": 180,  "nom": "Roulis"},
    "vehicle.physics.gforce":       {"kind": "value", "unit": "g",    "min": 0,    "max": 5,    "nom": "G"},
    "vehicle.physics.vertical_speed": {"kind": "value", "unit": "m/s", "min": -500, "max": 500, "nom": "Vitesse verticale"},
    "vehicle.radar.altitude":       {"kind": "value", "unit": "m",    "min": 0,    "max": 500,  "nom": "Altitude radar"},
    "vehicle.atmos.density":        {"kind": "value", "unit": "",     "min": 0,    "max": 2,    "nom": "Densité atmosphère"},
    "vehicle.mode":                 {"kind": "value", "unit": "",     "min": 0,    "max": 3,    "nom": "Mode"},
    "vehicle.position.x":           {"kind": "value", "unit": "m",    "min": -1e6, "max": 1e6,  "nom": "X"},
    "vehicle.position.y":           {"kind": "value", "unit": "m",    "min": -1e6, "max": 1e6,  "nom": "Y"},
    "vehicle.position.z":           {"kind": "value", "unit": "m",    "min": -1e6, "max": 1e6,  "nom": "Z"},
    # puissance / réacteurs
    "vehicle.fuel.quantum":         {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Carburant quantique"},
    "vehicle.fuel.main":            {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Carburant principal"},
    "vehicle.fuel.boost":           {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Réserve de boost"},
    "vehicle.power.output":         {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Puissance sortie"},
    "vehicle.power.shields":        {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Puissance boucliers"},
    "vehicle.power.weapons":        {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Puissance armes"},
    "vehicle.power.engines":        {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Puissance moteurs"},
    "vehicle.heat":                 {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Température"},
    "vehicle.throttle":             {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Des gaz"},
    # boucliers
    "vehicle.shields.front":        {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Bouclier avant"},
    "vehicle.shields.back":         {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Bouclier arrière"},
    "vehicle.shields.left":         {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Bouclier gauche"},
    "vehicle.shields.right":        {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Bouclier droit"},
    "vehicle.shields.top":          {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Bouclier haut"},
    "vehicle.shields.bottom":       {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Bouclier bas"},
    # vitalité / coque
    "vehicle.hull":                 {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Coque"},
    "vehicle.health":               {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Santé"},
    # armement
    "vehicle.weapons.ammo.laser1":  {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Laser I"},
    "vehicle.weapons.ammo.laser2":  {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Laser II"},
    "vehicle.weapons.ammo.missile": {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Missiles"},
    "vehicle.weapons.ammo.ballistic": {"kind": "bar", "unit": "%",   "min": 0,    "max": 100,  "nom": "Balistiques"},
    # announceurs (voyants)
    "vehicle.annunciators.gear":    {"kind": "bool", "nom": "Train"},
    "vehicle.annunciators.vtol":    {"kind": "bool", "nom": "VTOL"},
    "vehicle.annunciators.boost":   {"kind": "bool", "nom": "Boost"},
    "vehicle.annunciators.at_terrain": {"kind": "bool", "nom": "Au sol"},
    "vehicle.annunciators.radar":   {"kind": "bool", "nom": "Radar"},
    "vehicle.annunciators.atmos":   {"kind": "bool", "nom": "Atmosphère"},
    "vehicle.annunciators.pwr":     {"kind": "bool", "nom": "Alimentation"},
    "vehicle.annunciators.wpn":     {"kind": "bool", "nom": "Armes"},
    "vehicle.annunciators.thr":     {"kind": "bool", "nom": "Réacteurs"},
    "vehicle.annunciators.lights":  {"kind": "bool", "nom": "Feux"},
    # combinaison / à pied
    "suit.oxygen":                  {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Oxygène"},
    "suit.energy":                  {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Énergie ACS"},
    "suit.hydration":               {"kind": "bar",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Hydratation"},
    # commandes (contrôles montants, valeur courante renvoyée)
    "vehicle.controls.throttle":    {"kind": "cmd",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Des gaz"},
    "vehicle.controls.shield_dist": {"kind": "cmd",  "unit": "%",    "min": 0,    "max": 100,  "nom": "Distribution boucliers"},
}

# Actions montantes (commandes) — nom -> description (documenté, exécuté par GameSink)
COMMANDS: Dict[str, str] = {
    "vehicle.actions.boost.toggle":      "Boost (afterburner) on/off",
    "vehicle.actions.boost.off":         "Couper le boost",
    "vehicle.actions.shields.recharge":  "Recharger les boucliers",
    "vehicle.actions.visor.toggle":      "Visière de combinaison on/off",
    "vehicle.actions.gear.toggle":       "Sortir / ranger le train",
    "vehicle.actions.vtol.toggle":       "Mode VTOL on/off",
    "vehicle.actions.lights.toggle":     "Feux de navigation on/off",
    "vehicle.actions.throttle.set":      "Régler les des gaz (valeur)",
    "vehicle.actions.shield_dist.set":   "Régler la distribution des boucliers (valeur)",
    "vehicle.actions.weapon.cycle":      "Changer d'arme",
    "vehicle.actions.weapon.fire":       "Tirer",
    "vehicle.actions.mode.cycle":        "Changer de mode (vol / à pied)",
    "vehicle.actions.quantum.start":     "Lancer la saut quantique",
}


# --------------------------------------------------------------------------- #
# Sources de télémétrie
# --------------------------------------------------------------------------- #
class TelemetrySource:
    """Interface : canal -> valeur courante (None si inconnu / non branché)."""

    def value(self, channel: str):
        raise NotImplementedError

    def snapshot(self, channels: Iterable[str]) -> Dict[str, object]:
        return {c: self.value(c) for c in channels}


class SimTelemetry(TelemetrySource):
    """Backend simulé : dérive lisse et déterministe par canal.

    Chaque canal a une phase et une amplitude dérivées de son nom (hash),
    plus une lente variation sinusoïdale dans le temps : les afficheurs
    bougent comme de vraies valeurs sans jeu branché.
    """

    def __init__(self, t0: Optional[float] = None):
        self._t0 = t0 if t0 is not None else time.time()

    def _params(self, channel: str):
        h = 2166136261
        for c in channel:
            h ^= ord(c)
            h = (h * 16777619) & 0xFFFFFFFF
        r = (h & 0xFFFFFFFF) / 4294967295.0
        meta = CHANNELS.get(channel, {"kind": "value", "min": 0, "max": 100})
        lo, hi = float(meta.get("min", 0)), float(meta.get("max", 100))
        return r, lo, hi, float(meta.get("max", 100)) - float(meta.get("min", 0))

    def value(self, channel: str):
        meta = CHANNELS.get(channel)
        if meta is None:
            return None
        kind = meta.get("kind", "value")
        r, lo, hi, span = self._params(channel)
        t = time.time() - self._t0
        if kind == "bool":
            # bascule lentement : un voyant sur deux clignote périodiquement
            period = 8.0 + r * 20.0
            return (math.sin(2 * math.pi * t / period + r * 6.28) > 0)
        if kind == "cmd":
            return round(lo + (0.35 + 0.3 * math.sin(t / 7.0 + r * 6.28)) * span, 1)
        # value / bar : dérive bornée
        mid = (lo + hi) / 2.0
        amp = span * (0.18 + 0.22 * r)
        v = mid + amp * math.sin(t / (5.0 + r * 9.0) + r * 6.28)
        v += amp * 0.4 * math.sin(t / (1.7 + r * 2.3) + r * 3.1)
        return round(max(lo, min(hi, v)), 1)


class GrpcTelemetry(TelemetrySource):
    """Adaptateur réel prévu : gRPC ``sc.game.telemetry.v1``.

    Non testable hors jeu (EX-7). Tant qu'aucun flux n'est branché, renvoie
    None ; ``Bridge`` retombe alors sur la source simulée pour l'affichage.
    """

    def __init__(self):
        self._values: Dict[str, object] = {}

    def value(self, channel: str):
        return self._values.get(channel)

    def push(self, channel: str, value) -> None:
        """Appelé par le flux gRPC quand une valeur arrive du jeu."""
        self._values[channel] = value


# --------------------------------------------------------------------------- #
# Sinks d'actions
# --------------------------------------------------------------------------- #
class ActionSink:
    """Interface : action (dict) -> effet."""

    def dispatch(self, action: dict) -> None:
        raise NotImplementedError


class LogSink(ActionSink):
    """Journalise l'action et notifie l'UI (tray). Sink par défaut."""

    def __init__(self, record: Callable[[dict], None], hook: Callable[[dict], None]):
        self._record = record
        self._hook = hook

    def dispatch(self, action: dict) -> None:
        self._record(action)
        if self._hook:
            try:
                self._hook(action)
            except Exception:
                pass


class GameSink(ActionSink):
    """Adaptateur réel prévu : envoi des commandes vers le jeu.

    Non testable hors jeu (EX-7). Documente la commande envoyée ; un
    branchement réel remplacerait le corps de ``dispatch``.
    """

    def __init__(self, log: Callable[[dict], None]):
        self._log = log

    def dispatch(self, action: dict) -> None:
        cmd = action.get("fonction") or ""
        self._log({"command": cmd, "value": action.get("value"),
                   "element": action.get("element"), "panel": action.get("panel")})


# --------------------------------------------------------------------------- #
# Bridge
# --------------------------------------------------------------------------- #
class Bridge:
    """Agrège une source de télémétrie et un sink d'actions."""

    def __init__(self, source: TelemetrySource, sink: ActionSink,
                 fallback: Optional[TelemetrySource] = None):
        self.source = source
        self.sink = sink
        self.fallback = fallback

    def value(self, channel: str):
        v = self.source.value(channel)
        if v is None and self.fallback is not None:
            v = self.fallback.value(channel)
        return v

    def telemetry_for(self, channels: Iterable[str]) -> Dict[str, object]:
        return {c: self.value(c) for c in channels}

    def send(self, action: dict) -> dict:
        """Action montante : enregistre (via le sink) et renvoie l'action."""
        self.sink.dispatch(action)
        return action


def make_bridge(record: Callable[[dict], None],
                hook: Callable[[dict], None]) -> Bridge:
    """Bridge par défaut : télémétrie simulée + journal/tray.

    Le branchement jeu réel se fait en remplaçant ``bridge.source`` par un
    ``GrpcTelemetry`` branché et ``bridge.sink`` par un ``GameSink``.
    """
    sim = SimTelemetry()
    return Bridge(source=sim, sink=LogSink(record, hook), fallback=sim)