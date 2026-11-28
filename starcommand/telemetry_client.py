"""Client gRPC de la télémétrie Star Citizen (service GameTelemetryService).

- TelemetryStream : flux de frames (~17-20 Hz) -> store d'état + détection d'événements
- TriggerGameAction : envoie une commande au jeu
- ListTriggerableActions : liste les actions déclençables
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Optional

import grpc

from . import telemetry_pb2 as pb
from . import telemetry_pb2_grpc as pb_grpc
from .events import EventBus
from .state import StateStore

log = logging.getLogger("starcommand.telemetry")

# --------------------------------------------------------------------------- helpers
_ENUM_PREFIXES = {
    "GameState": "GAME_STATE_",
    "VehicleType": "VEHICLE_TYPE_",
    "VehicleMasterMode": "VEHICLE_MASTER_MODE_",
    "ActorLocomotionState": "ACTOR_LOCOMOTION_STATE_",
    "ActorCrewRole": "ACTOR_CREW_ROLE_",
    "ActorOperatorMode": "ACTOR_OPERATOR_MODE_",
    "QuantumTravelState": "QUANTUM_TRAVEL_STATE_",
    "VehicleComponentDeploymentState": "VEHICLE_COMPONENT_DEPLOYMENT_STATE_",
    "DoorOpenState": "DOOR_OPEN_STATE_",
    "DoorLockState": "DOOR_LOCK_STATE_",
    "AnnunciatorState": "ANNUNCIATOR_STATE_",
    "CountermeasureType": "COUNTERMEASURE_TYPE_",
    "GameEventType": "GAME_EVENT_TYPE_",
}


def _enum_name(value: int, enum_cls) -> str:
    """GAME_STATE_IN_GAME -> in_game (l'enum est passé explicitement)."""
    try:
        name = enum_cls.Name(value)
    except (ValueError, AttributeError):
        return str(value)
    try:
        simple = enum_cls._enum_type.name.split(".")[-1]
    except AttributeError:
        simple = ""
    prefix = _ENUM_PREFIXES.get(simple, "")
    if prefix and name.startswith(prefix):
        return name[len(prefix):].lower()
    return name.lower()


ANNUNCIATOR_KEYS = ("pwr", "wpn", "thr", "shld", "cool", "qdrv", "radr", "prox", "hit", "misl")
POWER_KEYS = ("powerplants", "engines", "weapons", "coolers", "life_support",
              "gravity_generators", "sensors", "shield_generators", "shield_emitters")

EVENT_MAP = {
    pb.GameEvent.GameEventType.GAME_EVENT_TYPE_ACTOR_SPAWN: "actor.spawn",
    pb.GameEvent.GameEventType.GAME_EVENT_TYPE_ACTOR_DEAD: "actor.dead",
    pb.GameEvent.GameEventType.GAME_EVENT_TYPE_ACTOR_ENTER_SEAT: "actor.enter_seat",
    pb.GameEvent.GameEventType.GAME_EVENT_TYPE_ACTOR_LEAVE_SEAT: "actor.leave_seat",
    pb.GameEvent.GameEventType.GAME_EVENT_TYPE_ACTOR_RESPAWN: "actor.respawn",
    pb.GameEvent.GameEventType.GAME_EVENT_TYPE_ACTOR_DOWNED: "actor.downed",
}


def frame_to_state(resp: pb.TelemetryStreamResponse) -> dict[str, Any]:
    """Convertit une frame télémétrie en mapping plat de chemins pointés."""
    s: dict[str, Any] = {}
    s["sc.sequence"] = resp.header.sequence
    s["sc.game_time"] = resp.header.game_time_unix_ms

    if resp.HasField("game"):
        g = resp.game
        s["game.state"] = _enum_name(g.state, pb.GameState)
        s["game.menu_open"] = g.menu_open
        s["game.mode"] = g.game_mode
        if g.HasField("debug"):
            d = g.debug
            s["game.fps"] = d.fps
            s["game.frame_ms"] = d.frame_time_ms
            s["game.universe_time"] = d.universe_time_unix_ms
            s["game.shard"] = d.shard_name or d.shard_id or ""

    if resp.HasField("actor"):
        a = resp.actor
        s["actor.health"] = a.vitals.health.current
        s["actor.health_max"] = a.vitals.health.max
        s["actor.oxygen"] = a.vitals.oxygen.current
        s["actor.oxygen_max"] = a.vitals.oxygen.max
        s["actor.hunger"] = a.vitals.hunger.current
        s["actor.thirst"] = a.vitals.thirst.current
        s["actor.body_temp"] = a.vitals.body_temperature.current
        s["actor.heart_rate"] = a.vitals.heart_rate
        s["actor.gravity"] = a.vitals.gravity
        s["actor.pressure"] = a.vitals.pressure
        s["actor.intoxication"] = a.vitals.intoxication_level
        s["actor.env_temp"] = a.environment.external_temperature
        s["actor.radiation"] = a.environment.ambient_radiation_rate
        s["actor.breathable"] = a.environment.breathable_atmosphere
        st = a.state
        s["actor.locomotion"] = _enum_name(st.locomotion, pb.ActorLocomotionState)
        s["actor.crew_role"] = _enum_name(st.crew_role, pb.ActorCrewRole)
        s["actor.seat_name"] = st.seat_name
        s["actor.uec"] = st.uec_balance
        s["actor.player_name"] = st.player_name
        s["actor.crime_stat"] = st.crime_stat
        if st.HasField("operator_mode"):
            s["actor.operator_mode"] = _enum_name(st.operator_mode, pb.ActorOperatorMode)
        if st.HasField("location"):
            loc = st.location
            s["actor.location"] = " > ".join(l.display_name for l in loc.hierarchy)
            s["actor.armistice"] = loc.armistice_zone
            if loc.HasField("jurisdiction"):
                s["actor.jurisdiction"] = loc.jurisdiction.display_name
        if st.HasField("tracked_contract") and st.tracked_contract.HasField("details"):
            det = st.tracked_contract.details
            s["actor.contract_title"] = det.title
            s["actor.contract_progress"] = f"{det.objectives_completed}/{det.objectives_total}"
            if det.HasField("current_objective"):
                s["actor.contract_objective"] = det.current_objective.text

    if resp.HasField("vehicle"):
        v = resp.vehicle.state
        s["vehicle.name"] = v.name
        s["vehicle.class"] = v.class_name
        s["vehicle.manufacturer"] = v.manufacturer
        s["vehicle.type"] = _enum_name(v.type, pb.VehicleType)
        s["vehicle.lights"] = v.lights_enabled
        if v.HasField("doors"):
            s["vehicle.doors_open"] = _enum_name(v.doors.open_state, pb.VehicleDoorState.DoorOpenState)
            s["vehicle.doors_locked"] = _enum_name(v.doors.lock_state, pb.VehicleDoorState.DoorLockState)
        if v.HasField("annunciators"):
            ann = v.annunciators
            s["vehicle.annunciators"] = {
                k: _enum_name(getattr(ann, k), pb.VehicleAnnunciator.AnnunciatorState) for k in ANNUNCIATOR_KEYS
            }
        if v.HasField("flight"):
            f = v.flight
            s["vehicle.landed"] = f.state.is_landed
            if f.state.HasField("gear"):
                s["vehicle.gear"] = _enum_name(f.state.gear, pb.VehicleComponentDeploymentState)
            if f.state.HasField("vtol"):
                s["vehicle.vtol"] = _enum_name(f.state.vtol, pb.VehicleComponentDeploymentState)
            ins = f.instruments
            s["vehicle.speed"] = ins.speed
            s["vehicle.h2_fuel"] = ins.hydrogen_fuel
            if ins.HasField("quantum_fuel"):
                s["vehicle.q_fuel"] = ins.quantum_fuel
            if ins.HasField("g_meter"):
                s["vehicle.g_force"] = ins.g_meter.current
            s["vehicle.boost_engaged"] = ins.boost.engaged
            s["vehicle.boost_output"] = ins.boost.output
            s["vehicle.boost_reserves"] = ins.boost.reserves
            s["vehicle.boost_critical"] = ins.boost.critical
            if ins.HasField("altitude"):
                s["vehicle.altitude"] = ins.altitude
            s["vehicle.radar_altitude"] = ins.radar_altitude
            s["vehicle.vertical_speed"] = ins.vertical_speed_indicator
            s["vehicle.atmos_density"] = ins.atmospheric_density
            s["vehicle.heading"] = ins.heading
        if v.HasField("power"):
            p = v.power
            s["vehicle.power"] = {k: getattr(p, k) for k in POWER_KEYS}
        if v.HasField("shields"):
            s["vehicle.shields"] = v.shields.level
        if v.HasField("health"):
            s["vehicle.health"] = v.health
        if v.HasField("master_mode"):
            s["vehicle.master_mode"] = _enum_name(v.master_mode.mode, pb.VehicleMasterMode)
        if v.HasField("quantum_travel"):
            s["vehicle.quantum_state"] = _enum_name(v.quantum_travel.state, pb.QuantumTravelState)
            if v.quantum_travel.HasField("eta_seconds"):
                s["vehicle.quantum_eta"] = v.quantum_travel.eta_seconds

    if resp.HasField("weapons"):
        w = resp.weapons
        s["weapons.preset"] = w.preset_name
        s["weapons.preset_index"] = w.preset_index
        s["weapons.weapons"] = [
            {"name": x.name, "powered": x.is_powered, "ready": x.ready_to_fire}
            for x in w.weapons
        ]
        s["weapons.countermeasures"] = [
            {"type": _enum_name(c.type, pb.Countermeasures.CountermeasureType), "amount": c.amount} for c in w.countermeasures
        ]

    if resp.HasField("force_feedback"):
        s["feedback.gunfire"] = resp.force_feedback.gunfire
        s["feedback.stick_shaker"] = resp.force_feedback.stick_shaker

    return s


class TelemetryClient:
    def __init__(
        self,
        state: StateStore,
        events: EventBus,
        host: str = "127.0.0.1",
        port: int = 15000,
        broadcast: Optional[Any] = None,
    ) -> None:
        self.host = host
        self.port = port
        self.state = state
        self.events = events
        self.broadcast = broadcast  # async callable(dict) -> pousse aux WS
        self.channel: Optional[grpc.aio.Channel] = None
        self.stub: Optional[pb_grpc.GameTelemetryServiceStub] = None
        self.connected = False
        self.frames_received = 0
        self._prev: dict[str, Any] = {}
        self._actions_cache: Optional[list[dict]] = None
        self._stop = asyncio.Event()

    # ------------------------------------------------------------------ connexion
    async def _connect(self) -> None:
        self.channel = grpc.aio.insecure_channel(f"{self.host}:{self.port}")
        self.stub = pb_grpc.GameTelemetryServiceStub(self.channel)
        self.connected = True
        self.state.set("system.telemetry_connected", True)
        log.info("télémétrie connectée à %s:%s", self.host, self.port)

    async def _disconnect(self) -> None:
        if self.channel is not None:
            try:
                await self.channel.close()
            except Exception:
                pass
        self.channel = None
        self.stub = None
        self.connected = False
        self.state.set("system.telemetry_connected", False)

    # ------------------------------------------------------------------ boucle principale
    async def run(self) -> None:
        """Boucle de streaming avec reconnexion automatique."""
        backoff = 1.0
        while not self._stop.is_set():
            try:
                await self._connect()
                backoff = 1.0
                await self._stream()
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                log.warning("télémétrie : %s (reconnexion dans %.0fs)", exc, backoff)
            finally:
                await self._disconnect()
            if self._stop.is_set():
                break
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 30.0)

    async def _stream(self) -> None:
        assert self.stub is not None
        request = pb.TelemetryStreamRequest()
        async for frame in self.stub.TelemetryStream(request):
            self.frames_received += 1
            self._process(frame)

    def _process(self, resp: pb.TelemetryStreamResponse) -> None:
        data = frame_to_state(resp)
        prev = self._prev
        self._prev = data
        self.state.update(data)

        # ---- événements du jeu (EventsFrame)
        if resp.HasField("events"):
            for ev in resp.events.events:
                name = EVENT_MAP.get(ev.type)
                if name:
                    self.events.publish(name, {"sequence": resp.header.sequence})

        # ---- événements dérivés (deltas)
        if prev:
            if prev.get("game.state") != data.get("game.state"):
                self.events.publish("game.state_changed", {
                    "from": prev.get("game.state"), "to": data.get("game.state")})
            if prev.get("vehicle.landed") is False and data.get("vehicle.landed") is True:
                self.events.publish("vehicle.landed", {})
            if prev.get("vehicle.landed") is True and data.get("vehicle.landed") is False:
                self.events.publish("vehicle.took_off", {})
            h0, h1 = prev.get("vehicle.health"), data.get("vehicle.health")
            if isinstance(h0, (int, float)) and isinstance(h1, (int, float)) and h1 < h0:
                self.events.publish("vehicle.damaged", {"amount": h0 - h1, "health": h1})
            if prev.get("vehicle.boost_critical") is False and data.get("vehicle.boost_critical") is True:
                self.events.publish("vehicle.boost_critical", {})
            a0, a1 = prev.get("actor.health"), data.get("actor.health")
            if isinstance(a0, (int, float)) and isinstance(a1, (int, float)) and a1 < a0:
                self.events.publish("actor.damaged", {"amount": a0 - a1, "health": a1})

    # ------------------------------------------------------------------ actions
    async def trigger_action(self, action_name: str, hold_ms: int = 0) -> dict:
        if self.stub is None:
            return {"ok": False, "status": "not_connected", "message": "télémétrie non connectée"}
        try:
            req = pb.TriggerGameActionRequest(action_name=action_name, hold_ms=hold_ms)
            resp = await self.stub.TriggerGameAction(req)
            status = pb.TriggerGameActionStatus.Name(resp.status).lower().replace(
                "trigger_game_action_status_", "")
            return {"ok": status == "ok", "status": status, "message": resp.message}
        except grpc.aio.AioRpcError as exc:
            return {"ok": False, "status": "error", "message": str(exc.code())}

    async def list_actions(self, refresh: bool = False) -> list[dict]:
        if self._actions_cache is not None and not refresh:
            return self._actions_cache
        if self.stub is None:
            return []
        try:
            resp = await self.stub.ListTriggerableActions(pb.ListTriggerableActionsRequest())
            self._actions_cache = [
                {"action_name": a.action_name, "category": a.category, "holdable": a.holdable}
                for a in resp.actions
            ]
            return self._actions_cache
        except grpc.aio.AioRpcError as exc:
            log.warning("ListTriggerableActions : %s", exc.code())
            return self._actions_cache or []

    def stop(self) -> None:
        self._stop.set()
