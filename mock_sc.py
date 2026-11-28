"""Serveur mock de la télémétrie Star Citizen (GameTelemetryService).

Permet de tester StarCommand bout-en-bout sans le jeu :
    python mock_sc.py --port 15999

Simule un pilote dans un vaisseau avec des valeurs qui évoluent, des événements
(spawn, entrée en siège, impacts) et répond aux TriggerGameAction.
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import grpc  # noqa: E402
from grpc import aio as grpc_aio  # noqa: E402

from starcommand import telemetry_pb2 as pb  # noqa: E402
from starcommand import telemetry_pb2_grpc as pb_grpc  # noqa: E402

log = logging.getLogger("mock_sc")

ACTIONS = [
    ("toggle_landing_gear", "vehicle", False),
    ("deploy_landing_gear", "vehicle", False),
    ("retract_landing_gear", "vehicle", False),
    ("toggle_lights", "vehicle", False),
    ("toggle_engines", "vehicle", False),
    ("toggle_weapons", "vehicle", False),
    ("toggle_shields", "vehicle", False),
    ("toggle_coolers", "vehicle", False),
    ("toggle_life_support", "vehicle", False),
    ("toggle_gravity", "vehicle", False),
    ("toggle_sensors", "vehicle", False),
    ("boost_engage", "vehicle", True),
    ("boost_disengage", "vehicle", False),
    ("master_mode_nav", "vehicle", False),
    ("master_mode_scm", "vehicle", False),
    ("master_mode_stealth", "vehicle", False),
    ("vtol_deploy", "vehicle", False),
    ("vtol_retract", "vehicle", False),
    ("toggle_doors", "vehicle", False),
    ("open_doors", "vehicle", False),
    ("close_doors", "vehicle", False),
    ("weapons_preset_next", "weapons", False),
    ("weapons_preset_prev", "weapons", False),
    ("turret_light_amplify", "weapons", False),
    ("eject", "vehicle", False),
    ("toggle_hud", "hud", False),
    ("toggle_map", "hud", False),
    ("toggle_comms", "hud", False),
    ("toggle_inventory", "hud", False),
    ("toggle_options", "hud", False),
    ("screenshot", "hud", False),
]


class MockSC(pb_grpc.GameTelemetryServiceServicer):
    def __init__(self) -> None:
        self.triggered: list[tuple[str, int, float]] = []
        self.start = time.time()

    async def TelemetryStream(self, request, context):
        seq = 0
        t0 = time.time()
        while True:
            t = time.time() - t0
            seq += 1
            frame = pb.TelemetryStreamResponse()
            frame.header.sequence = seq
            frame.header.game_time_unix_ms = int(t * 1000)

            # ---- jeu
            frame.game.state = pb.GameState.GAME_STATE_IN_GAME
            frame.game.menu_open = False
            frame.game.game_mode = "persistent_universe"
            frame.game.debug.fps = 140.0
            frame.game.debug.frame_time_ms = 7.1
            frame.game.debug.universe_time_unix_ms = int(t * 1000)
            frame.game.debug.shard_name = "Mockverse"

            # ---- acteur
            a = frame.actor
            a.vitals.health.current = 100.0
            a.vitals.health.max = 100.0
            a.vitals.oxygen.current = 100.0
            a.vitals.oxygen.max = 100.0
            a.vitals.hunger.current = 80.0
            a.vitals.thirst.current = 70.0
            a.vitals.body_temperature.current = 37.0
            a.vitals.heart_rate = 72.0 + 8 * math.sin(t / 3)
            a.vitals.gravity = 1.0
            a.vitals.pressure = 101.3
            a.environment.external_temperature = -270.0
            a.environment.breathable_atmosphere = True
            a.state.locomotion = pb.ActorLocomotionState.ACTOR_LOCOMOTION_STATE_SEATED if t > 2 else pb.ActorLocomotionState.ACTOR_LOCOMOTION_STATE_ON_FOOT
            a.state.crew_role = pb.ActorCrewRole.ACTOR_CREW_ROLE_PILOT
            a.state.seat_name = "Pilot" if t > 2 else ""
            a.state.uec_balance = 1234567
            a.state.player_name = "MockPilot"
            a.state.operator_mode = pb.ActorOperatorMode.ACTOR_OPERATOR_MODE_FLIGHT
            a.state.location.hierarchy.add(id="pyro", display_name="Pyro")
            a.state.location.hierarchy.add(id="station", display_name="Micro Station")
            a.state.location.jurisdiction.id = "pirate"
            a.state.location.jurisdiction.display_name = "Pirate"
            a.state.tracked_contract.details.contract_id = "C-1234"
            a.state.tracked_contract.details.title = "Livraison de fret"
            a.state.tracked_contract.details.objectives_completed = 1
            a.state.tracked_contract.details.objectives_total = 3
            a.state.tracked_contract.details.current_objective.text = "Atteindre le point de livraison"

            # ---- vaisseau
            v = frame.vehicle.state
            v.name = "Carrack"
            v.class_name = "Carrack"
            v.manufacturer = "Aegis Dynamics"
            v.type = pb.VehicleType.VEHICLE_TYPE_SPACESHIP
            v.lights_enabled = True
            v.doors.open_state = pb.VehicleDoorState.DOOR_OPEN_STATE_CLOSED
            v.doors.lock_state = pb.VehicleDoorState.DOOR_LOCK_STATE_UNLOCKED
            for key in ("pwr", "wpn", "thr", "shld", "cool", "qdrv", "radr", "prox", "hit", "misl"):
                setattr(v.annunciators, key, pb.VehicleAnnunciator.ANNUNCIATOR_STATE_NOMINAL)
            f = v.flight
            f.state.is_landed = t < 5 or (t > 60 and t < 65)
            f.state.gear = pb.VehicleComponentDeploymentState.VEHICLE_COMPONENT_DEPLOYMENT_STATE_DEPLOYED if t < 5 else pb.VehicleComponentDeploymentState.VEHICLE_COMPONENT_DEPLOYMENT_STATE_RETRACTED
            f.instruments.speed = max(0.0, 400 * math.sin(t / 10)) if t > 5 else 0.0
            f.instruments.hydrogen_fuel = max(0.0, 100 - t * 0.1)
            f.instruments.quantum_fuel = 100.0
            f.instruments.g_meter.current = 1.0
            f.instruments.g_meter.max = 10.0
            f.instruments.boost.engaged = False
            f.instruments.boost.output = 0.0
            f.instruments.boost.reserves = 100.0
            f.instruments.boost.critical = False
            f.instruments.altitude = 1000.0 + 500 * math.sin(t / 7)
            f.instruments.radar_altitude = 1000.0
            f.instruments.vertical_speed_indicator = 50 * math.cos(t / 7)
            f.instruments.atmospheric_density = 0.5
            f.instruments.heading = (t * 10) % 360
            for key in ("powerplants", "engines", "weapons", "coolers", "life_support",
                        "gravity_generators", "sensors", "shield_generators", "shield_emitters"):
                setattr(v.power, key, True)
            v.shields.level = 100.0
            v.health = 100.0 if int(t) % 30 != 29 else 95.0
            v.master_mode.mode = pb.VehicleMasterMode.VEHICLE_MASTER_MODE_NAVIGATION
            v.master_mode.spooled = True
            v.quantum_travel.state = pb.QuantumTravelState.QUANTUM_TRAVEL_STATE_OFF

            # ---- armes
            w = frame.weapons
            w.preset_index = 1
            w.preset_name = "Standard"
            for name in ("PDC", "PDC", "Autocannon"):
                wpn = w.weapons.add()
                wpn.name = name
                wpn.is_powered = True
                wpn.ready_to_fire = True
            cm = w.countermeasures.add()
            cm.type = pb.Countermeasures.COUNTERMEASURE_TYPE_DECOY
            cm.amount = 4

            # ---- événements
            if seq == 1:
                frame.events.events.add(type=pb.GameEvent.GAME_EVENT_TYPE_ACTOR_SPAWN)
            if seq == 21:  # ~2 s
                frame.events.events.add(type=pb.GameEvent.GAME_EVENT_TYPE_ACTOR_ENTER_SEAT)
            if seq % 500 == 0:  # toutes les ~50 s
                frame.events.events.add(type=pb.GameEvent.GAME_EVENT_TYPE_ACTOR_SPAWN)

            await context.write(frame)
            await asyncio.sleep(0.1)

    async def TriggerGameAction(self, request, context):
        self.triggered.append((request.action_name, request.hold_ms, time.time()))
        log.info("TriggerGameAction : %s (hold %sms)", request.action_name, request.hold_ms)
        known = {a for a, _, _ in ACTIONS}
        if request.action_name not in known:
            return pb.TriggerGameActionResponse(
                status=pb.TriggerGameActionStatus.TRIGGER_GAME_ACTION_STATUS_UNKNOWN_ACTION,
                message=f"action inconnue : {request.action_name}")
        return pb.TriggerGameActionResponse(
            status=pb.TriggerGameActionStatus.TRIGGER_GAME_ACTION_STATUS_OK, message="ok")

    async def ListTriggerableActions(self, request, context):
        resp = pb.ListTriggerableActionsResponse()
        for name, category, holdable in ACTIONS:
            resp.actions.add(action_name=name, category=category, holdable=holdable)
        return resp


async def serve(port: int) -> None:
    server = grpc_aio.server()
    mock = MockSC()
    pb_grpc.add_GameTelemetryServiceServicer_to_server(mock, server)
    server.add_insecure_port(f"127.0.0.1:{port}")
    await server.start()
    log.info("mock SC télémétrie sur 127.0.0.1:%s", port)
    await server.wait_for_termination()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=15999)
    args = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s")
    asyncio.run(serve(args.port))


if __name__ == "__main__":
    main()
