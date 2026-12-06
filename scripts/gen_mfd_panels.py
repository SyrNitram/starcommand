"""Génère les panneaux MFD StarCommand (format app compagnon) dans data/.

Inspiré des MFD du jeu (Navigation, Power Management, Shields, Self Status,
Configuration…) et des clés de télémétrie exposées par telemetry_client.py.

Usage :
    python scripts/gen_mfd_panels.py            # écrit dans ./data
    python scripts/gen_mfd_panels.py --data-dir X
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------- palette MFD
CYAN = "#4fc3f7"
TEAL = "#26c6da"
AMBER = "#ffb74d"
RED = "#e57373"
GREEN = "#81c784"
PURPLE = "#b39ddb"

NAV = {
    "orientation": "horizontal",
    "show_arrows": True,
    "show_tabs": True,
    "swipe": True,
    "arrow_position": "ends",
    "tab_color": CYAN,
    "arrow_color": CYAN,
}


def ind(eid: str, label: str, path: str, kind: str = "value",
        x: int = 0, y: int = 0, w: int = 2, h: int = 1,
        min: float = 0, max: float = 100,
        decimals: int = 0, unit: str = "", color: str = CYAN) -> dict:
    el = {"id": eid, "type": "indicator", "kind": kind,
          "x": x, "y": y, "w": w, "h": h, "label": label, "path": path}
    if kind == "bar":
        el.update({"min": min, "max": max, "unit": unit})
    elif kind == "value":
        el.update({"decimals": decimals, "unit": unit})
    if color:
        el["color"] = color
    return el


def btn(eid: str, label: str, icon: str, x: int, y: int,
        w: int = 2, h: int = 1, color: str = CYAN,
        action: str | None = None, ptt: bool = False,
        func: str | None = None, params: dict | None = None) -> dict:
    el = {"id": eid, "type": "button", "x": x, "y": y, "w": w, "h": h,
          "label": label, "icon": icon, "color": color, "ptt": ptt}
    if ptt:
        el["bind"] = {}
    elif action:
        el["bind"] = {"kind": "function", "id": "game.action",
                      "params": {"action": action}}
    elif func:
        el["bind"] = {"kind": "function", "id": func, "params": params or {}}
    else:
        el["bind"] = {}
    return el


def panel(pid: str, name: str, cols: int, rows: int, elements: list[dict]) -> dict:
    return {"id": pid, "name": name, "created": time.time(),
            "grid": {"cols": cols, "rows": rows}, "elements": elements}


# ------------------------------------------------------------------- panneaux
def build_panels() -> list[dict]:
    P: list[dict] = []

    # ------------------------------------------------ MFD Navigation (vol)
    P.append(panel("mfd-navigation", "MFD Navigation", 8, 5, [
        ind("nav-speed", "VITESSE", "vehicle.speed", "value", 0, 0, 4, 1,
            unit=" m/s", color=CYAN),
        ind("nav-alt", "ALT", "vehicle.altitude", "value", 4, 0, 2, 1,
            unit=" m", color=AMBER),
        ind("nav-hdg", "HDG", "vehicle.heading", "value", 6, 0, 2, 1,
            unit="°", color=AMBER),
        ind("nav-vs", "VS", "vehicle.vertical_speed", "value", 0, 1, 2, 1,
            unit=" m/s", color=CYAN),
        ind("nav-g", "G", "vehicle.g_force", "value", 2, 1, 2, 1,
            decimals=1, unit=" G", color=AMBER),
        ind("nav-h2", "H2", "vehicle.h2_fuel", "bar", 4, 1, 2, 1, color=GREEN),
        ind("nav-q", "Q", "vehicle.q_fuel", "bar", 6, 1, 2, 1, color=PURPLE),
        ind("nav-boostres", "BOOST", "vehicle.boost_reserves", "bar", 0, 2, 2, 1,
            color=AMBER),
        ind("nav-boost", "BOOST", "vehicle.boost_engaged", "bool", 2, 2, 2, 1,
            color=AMBER),
        ind("nav-gear", "TRAINES", "vehicle.gear", "value", 4, 2, 2, 1, color=CYAN),
        ind("nav-vtol", "VTOL", "vehicle.vtol", "value", 6, 2, 2, 1, color=CYAN),
        ind("nav-landed", "AT TERRAIN", "vehicle.landed", "bool", 0, 3, 2, 1,
            color=GREEN),
        ind("nav-mode", "MODE", "vehicle.master_mode", "value", 2, 3, 2, 1,
            color=CYAN),
        ind("nav-radalt", "RADAR", "vehicle.radar_altitude", "value", 4, 3, 2, 1,
            unit=" m", color=CYAN),
        ind("nav-atmos", "ATMOS", "vehicle.atmos_density", "value", 6, 3, 2, 1,
            decimals=2, color=CYAN),
        btn("nav-btn-boost", "BOOST", "⚡", 0, 4, color=AMBER,
            action="boost_engage"),
        btn("nav-btn-boostoff", "BOOST OFF", "⚡", 2, 4, color=RED,
            action="boost_disengage"),
        btn("nav-btn-gear", "TRAINES", "🛬", 4, 4, color=CYAN,
            action="toggle_landing_gear"),
        btn("nav-btn-lights", "PHARES", "💡", 6, 4, color=AMBER,
            action="toggle_lights"),
    ]))

    # ------------------------------------------------ MFD Puissance
    P.append(panel("mfd-puissance", "MFD Puissance", 8, 5, [
        ind("pwr-shields", "BOUCLIER", "vehicle.shields", "bar", 0, 0, 4, 1,
            color=CYAN),
        ind("pwr-health", "STRUCTURE", "vehicle.health", "bar", 4, 0, 4, 1,
            color=GREEN),
        ind("pwr-plants", "RÉACTEURS", "vehicle.power.powerplants", "bool",
            0, 1, 2, 1, color=CYAN),
        ind("pwr-engines", "MOTEURS", "vehicle.power.engines", "bool",
            2, 1, 2, 1, color=CYAN),
        ind("pwr-weapons", "ARMES", "vehicle.power.weapons", "bool",
            4, 1, 2, 1, color=CYAN),
        ind("pwr-coolers", "REFROID.", "vehicle.power.coolers", "bool",
            6, 1, 2, 1, color=CYAN),
        ind("pwr-life", "VIE", "vehicle.power.life_support", "bool",
            0, 2, 2, 1, color=GREEN),
        ind("pwr-grav", "GRAVITÉ", "vehicle.power.gravity_generators", "bool",
            2, 2, 2, 1, color=CYAN),
        ind("pwr-sensors", "CAPTEURS", "vehicle.power.sensors", "bool",
            4, 2, 2, 1, color=CYAN),
        ind("pwr-shgen", "BCL GEN", "vehicle.power.shield_generators", "bool",
            6, 2, 2, 1, color=CYAN),
        ind("pwr-shem", "BCL ÉMT", "vehicle.power.shield_emitters", "bool",
            0, 3, 2, 1, color=CYAN),
        ind("pwr-ann-pwr", "AN PWR", "vehicle.annunciators.pwr", "value",
            2, 3, 2, 1, color=AMBER),
        ind("pwr-ann-wpn", "AN WPN", "vehicle.annunciators.wpn", "value",
            4, 3, 2, 1, color=AMBER),
        ind("pwr-ann-thr", "AN THR", "vehicle.annunciators.thr", "value",
            6, 3, 2, 1, color=AMBER),
        btn("pwr-btn-engines", "MOTEURS", "🔥", 0, 4, color=CYAN,
            action="toggle_engines"),
        btn("pwr-btn-coolers", "REFROID.", "❄️", 2, 4, color=CYAN,
            action="toggle_coolers"),
        btn("pwr-btn-life", "VIE", "❤️", 4, 4, color=GREEN,
            action="toggle_life_support"),
        btn("pwr-btn-grav", "GRAVITÉ", "🌀", 6, 4, color=CYAN,
            action="toggle_gravity"),
    ]))

    # ------------------------------------------------ MFD Boucliers
    P.append(panel("mfd-boucliers", "MFD Boucliers", 8, 4, [
        ind("shd-shields", "BOUCLIER", "vehicle.shields", "bar", 0, 0, 4, 1,
            color=CYAN),
        ind("shd-health", "STRUCTURE", "vehicle.health", "bar", 4, 0, 4, 1,
            color=GREEN),
        ind("shd-ann-shld", "AN SHLD", "vehicle.annunciators.shld", "value",
            0, 1, 2, 1, color=AMBER),
        ind("shd-ann-cool", "AN COOL", "vehicle.annunciators.cool", "value",
            2, 1, 2, 1, color=AMBER),
        ind("shd-gunfire", "TIR", "feedback.gunfire", "bool", 4, 1, 2, 1,
            color=RED),
        ind("shd-shaker", "SEC.", "feedback.stick_shaker", "bool", 6, 1, 2, 1,
            color=RED),
        ind("shd-qstate", "QDRIVE", "vehicle.quantum_state", "value",
            0, 2, 2, 1, color=PURPLE),
        ind("shd-qeta", "ETA Q", "vehicle.quantum_eta", "value", 2, 2, 2, 1,
            unit=" s", color=PURPLE),
        ind("shd-ann-qdrv", "AN QDRV", "vehicle.annunciators.qdrv", "value",
            4, 2, 2, 1, color=AMBER),
        ind("shd-boostcrit", "BOOST CRIT", "vehicle.boost_critical", "bool",
            6, 2, 2, 1, color=RED),
        btn("shd-btn-shields", "BOUCLIER", "🛡️", 0, 3, color=CYAN,
            action="toggle_shields"),
        btn("shd-btn-boost", "BOOST", "⚡", 2, 3, color=AMBER,
            action="boost_engage"),
        btn("shd-btn-boostoff", "BOOST OFF", "⚡", 4, 3, color=RED,
            action="boost_disengage"),
        btn("shd-btn-eject", "ÉJECTION", "🪂", 6, 3, color=RED, action="eject"),
    ]))

    # ------------------------------------------------ MFD Armement
    P.append(panel("mfd-armement", "MFD Armement", 8, 4, [
        ind("wpn-preset", "PRÉSET", "weapons.preset", "value", 0, 0, 4, 1,
            color=AMBER),
        ind("wpn-presetidx", "PRÉSET #", "weapons.preset_index", "value",
            4, 0, 2, 1, color=AMBER),
        ind("wpn-pwr", "ARMES", "vehicle.power.weapons", "bool", 6, 0, 2, 1,
            color=CYAN),
        ind("wpn-ann-wpn", "AN WPN", "vehicle.annunciators.wpn", "value",
            0, 1, 2, 1, color=AMBER),
        ind("wpn-ann-hit", "AN HIT", "vehicle.annunciators.hit", "value",
            2, 1, 2, 1, color=RED),
        ind("wpn-ann-misl", "AN MISL", "vehicle.annunciators.misl", "value",
            4, 1, 2, 1, color=RED),
        ind("wpn-ann-prox", "AN PROX", "vehicle.annunciators.prox", "value",
            6, 1, 2, 1, color=AMBER),
        ind("wpn-ann-radr", "AN RADR", "vehicle.annunciators.radr", "value",
            0, 2, 2, 1, color=AMBER),
        ind("wpn-ann-qdrv", "AN QDRV", "vehicle.annunciators.qdrv", "value",
            2, 2, 2, 1, color=AMBER),
        ind("wpn-ann-cool", "AN COOL", "vehicle.annunciators.cool", "value",
            4, 2, 2, 1, color=AMBER),
        ind("wpn-ann-pwr", "AN PWR", "vehicle.annunciators.pwr", "value",
            6, 2, 2, 1, color=AMBER),
        btn("wpn-btn-weapons", "ARMES", "🔫", 0, 3, color=AMBER,
            action="toggle_weapons"),
        btn("wpn-btn-next", "PRÉSET +", "➡️", 2, 3, color=CYAN,
            action="weapons_preset_next"),
        btn("wpn-btn-prev", "PRÉSET −", "⬅️", 4, 3, color=CYAN,
            action="weapons_preset_prev"),
        btn("wpn-btn-turret", "TURR.", "🎯", 6, 3, color=CYAN,
            action="turret_light_amplify"),
    ]))

    # ------------------------------------------------ MFD Alertes
    P.append(panel("mfd-alertes", "MFD Alertes", 8, 4, [
        ind("alr-pwr", "PWR", "vehicle.annunciators.pwr", "value", 0, 0, 2, 1,
            color=AMBER),
        ind("alr-wpn", "WPN", "vehicle.annunciators.wpn", "value", 2, 0, 2, 1,
            color=AMBER),
        ind("alr-thr", "THR", "vehicle.annunciators.thr", "value", 4, 0, 2, 1,
            color=AMBER),
        ind("alr-shld", "SHLD", "vehicle.annunciators.shld", "value", 6, 0, 2, 1,
            color=AMBER),
        ind("alr-cool", "COOL", "vehicle.annunciators.cool", "value", 0, 1, 2, 1,
            color=AMBER),
        ind("alr-qdrv", "QDRV", "vehicle.annunciators.qdrv", "value", 2, 1, 2, 1,
            color=AMBER),
        ind("alr-radr", "RADR", "vehicle.annunciators.radr", "value", 4, 1, 2, 1,
            color=AMBER),
        ind("alr-prox", "PROX", "vehicle.annunciators.prox", "value", 6, 1, 2, 1,
            color=AMBER),
        ind("alr-hit", "HIT", "vehicle.annunciators.hit", "value", 0, 2, 2, 1,
            color=RED),
        ind("alr-misl", "MISL", "vehicle.annunciators.misl", "value", 2, 2, 2, 1,
            color=RED),
        ind("alr-gunfire", "TIR", "feedback.gunfire", "bool", 4, 2, 2, 1,
            color=RED),
        ind("alr-shaker", "SEC.", "feedback.stick_shaker", "bool", 6, 2, 2, 1,
            color=RED),
        ind("alr-boostcrit", "BOOST CRIT", "vehicle.boost_critical", "bool",
            0, 3, 2, 1, color=RED),
        ind("alr-menu", "MENU", "game.menu_open", "bool", 2, 3, 2, 1,
            color=CYAN),
        ind("alr-tel", "TÉLÉMÉTRIE", "system.telemetry_connected", "bool",
            4, 3, 2, 1, color=GREEN),
        ind("alr-fps", "FPS", "game.fps", "value", 6, 3, 2, 1, color=CYAN),
    ]))

    # ------------------------------------------------ MFD Vitalité
    P.append(panel("mfd-vitals", "MFD Vitalité", 8, 5, [
        ind("vit-health", "SANTÉ", "actor.health", "bar", 0, 0, 4, 1,
            color=GREEN),
        ind("vit-oxygen", "OXYGÈNE", "actor.oxygen", "bar", 4, 0, 4, 1,
            color=CYAN),
        ind("vit-hr", "PULS.", "actor.heart_rate", "value", 0, 1, 2, 1,
            unit=" bpm", color=RED),
        ind("vit-temp", "TEMP", "actor.body_temp", "value", 2, 1, 2, 1,
            decimals=1, unit=" °C", color=AMBER),
        ind("vit-grav", "GRAV.", "actor.gravity", "value", 4, 1, 2, 1,
            decimals=2, unit=" g", color=CYAN),
        ind("vit-pres", "PRES.", "actor.pressure", "value", 6, 1, 2, 1,
            decimals=1, unit=" kPa", color=CYAN),
        ind("vit-hunger", "FAIM", "actor.hunger", "bar", 0, 2, 2, 1,
            color=AMBER),
        ind("vit-thirst", "SOIF", "actor.thirst", "bar", 2, 2, 2, 1,
            color=CYAN),
        ind("vit-intox", "INTOX.", "actor.intoxication", "value", 4, 2, 2, 1,
            decimals=1, color=RED),
        ind("vit-envtemp", "TEMP EXT", "actor.env_temp", "value", 6, 2, 2, 1,
            unit=" °C", color=CYAN),
        ind("vit-rad", "RADIATION", "actor.radiation", "value", 0, 3, 2, 1,
            decimals=1, color=RED),
        ind("vit-breath", "AIR", "actor.breathable", "bool", 2, 3, 2, 1,
            color=GREEN),
        ind("vit-loco", "DÉPLAC.", "actor.locomotion", "value", 4, 3, 2, 1,
            color=CYAN),
        ind("vit-role", "RÔLE", "actor.crew_role", "value", 6, 3, 2, 1,
            color=CYAN),
        ind("vit-seat", "SIÈGE", "actor.seat_name", "value", 0, 4, 4, 1,
            color=CYAN),
        ind("vit-opmode", "MODE", "actor.operator_mode", "value", 4, 4, 4, 1,
            color=CYAN),
    ]))

    # ------------------------------------------------ MFD À Pied
    P.append(panel("mfd-pied", "MFD À Pied", 8, 5, [
        ind("ft-health", "SANTÉ", "actor.health", "bar", 0, 0, 4, 1,
            color=GREEN),
        ind("ft-oxygen", "OXYGÈNE", "actor.oxygen", "bar", 4, 0, 4, 1,
            color=CYAN),
        ind("ft-hr", "PULS.", "actor.heart_rate", "value", 0, 1, 2, 1,
            unit=" bpm", color=RED),
        ind("ft-temp", "TEMP", "actor.body_temp", "value", 2, 1, 2, 1,
            decimals=1, unit=" °C", color=AMBER),
        ind("ft-grav", "GRAV.", "actor.gravity", "value", 4, 1, 2, 1,
            decimals=2, unit=" g", color=CYAN),
        ind("ft-pres", "PRES.", "actor.pressure", "value", 6, 1, 2, 1,
            decimals=1, unit=" kPa", color=CYAN),
        ind("ft-envtemp", "TEMP EXT", "actor.env_temp", "value", 0, 2, 2, 1,
            unit=" °C", color=CYAN),
        ind("ft-rad", "RADIATION", "actor.radiation", "value", 2, 2, 2, 1,
            decimals=1, color=RED),
        ind("ft-breath", "AIR", "actor.breathable", "bool", 4, 2, 2, 1,
            color=GREEN),
        ind("ft-loco", "DÉPLAC.", "actor.locomotion", "value", 6, 2, 2, 1,
            color=CYAN),
        ind("ft-hunger", "FAIM", "actor.hunger", "bar", 0, 3, 2, 1,
            color=AMBER),
        ind("ft-thirst", "SOIF", "actor.thirst", "bar", 2, 3, 2, 1,
            color=CYAN),
        ind("ft-intox", "INTOX.", "actor.intoxication", "value", 4, 3, 2, 1,
            decimals=1, color=RED),
        ind("ft-role", "RÔLE", "actor.crew_role", "value", 6, 3, 2, 1,
            color=CYAN),
        btn("ft-btn-ptt", "PTT", "🎙️", 0, 4, color=RED, ptt=True),
        btn("ft-btn-capture", "CAPTURE", "📷", 2, 4, color=GREEN,
            func="screen.capture", params={"mode": "full"}),
        btn("ft-btn-focus", "FOCUS", "🖥️", 4, 4, color=AMBER,
            func="window.focus"),
        btn("ft-btn-headtrk", "HEADTRK", "🎯", 6, 4, color=CYAN,
            func="key.tap", params={"keys": "f9"}),
    ]))

    # ------------------------------------------------ MFD Position
    P.append(panel("mfd-position", "MFD Position", 8, 4, [
        ind("pos-loc", "POSITION", "actor.location", "value", 0, 0, 8, 1,
            color=CYAN),
        ind("pos-jur", "JURIDICTION", "actor.jurisdiction", "value", 0, 1, 4, 1,
            color=AMBER),
        ind("pos-armistice", "ARMISTICE", "actor.armistice", "value", 4, 1, 4, 1,
            color=AMBER),
        ind("pos-contract", "CONTRAT", "actor.contract_title", "value",
            0, 2, 4, 1, color=GREEN),
        ind("pos-progress", "PROGRESSION", "actor.contract_progress", "value",
            4, 2, 4, 1, color=GREEN),
        ind("pos-objective", "OBJECTIF", "actor.contract_objective", "value",
            0, 3, 8, 1, color=CYAN),
    ]))

    # ------------------------------------------------ MFD Système
    P.append(panel("mfd-systeme", "MFD Système", 8, 4, [
        ind("sys-name", "VAISSEAU", "vehicle.name", "value", 0, 0, 4, 1,
            color=CYAN),
        ind("sys-class", "CLASSE", "vehicle.class", "value", 4, 0, 4, 1,
            color=CYAN),
        ind("sys-type", "TYPE", "vehicle.type", "value", 0, 1, 2, 1,
            color=CYAN),
        ind("sys-manuf", "FABRIQUANT", "vehicle.manufacturer", "value",
            2, 1, 4, 1, color=CYAN),
        ind("sys-lights", "PHARES", "vehicle.lights", "bool", 6, 1, 2, 1,
            color=AMBER),
        ind("sys-doors", "PORTES", "vehicle.doors_open", "value", 0, 2, 2, 1,
            color=CYAN),
        ind("sys-locked", "VERROU", "vehicle.doors_locked", "value",
            2, 2, 2, 1, color=CYAN),
        ind("sys-mode", "MODE", "vehicle.master_mode", "value", 4, 2, 2, 1,
            color=CYAN),
        ind("sys-qstate", "QDRIVE", "vehicle.quantum_state", "value",
            6, 2, 2, 1, color=PURPLE),
        btn("sys-btn-doors", "PORTES", "🚪", 0, 3, color=CYAN,
            action="toggle_doors"),
        btn("sys-btn-lights", "PHARES", "💡", 2, 3, color=AMBER,
            action="toggle_lights"),
        btn("sys-btn-nav", "NAV", "🧭", 4, 3, color=CYAN,
            action="master_mode_nav"),
        btn("sys-btn-stealth", "STEALTH", "🌫️", 6, 3, color=PURPLE,
            action="master_mode_stealth"),
    ]))

    return P


def build_layouts() -> list[dict]:
    def screen(idx: int, name: str, panels: list[str]) -> dict:
        return {"index": idx, "name": name, "panels": panels,
                "active": 0, "nav": dict(NAV)}

    return [
        {"id": "layout-mfd-vaisseau", "name": "MFD Vaisseau",
         "created": time.time(),
         "screens": [
             screen(1, "Vol", ["mfd-navigation", "mfd-systeme", "mfd-puissance"]),
             screen(2, "Combat", ["mfd-boucliers", "mfd-armement", "mfd-alertes"]),
         ]},
        {"id": "layout-mfd-pied", "name": "MFD À Pied",
         "created": time.time(),
         "screens": [
             screen(1, "Casque", ["mfd-pied", "mfd-vitals"]),
             screen(2, "Terrain", ["mfd-position", "mfd-alertes"]),
         ]},
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(Path(__file__).resolve().parent.parent / "data"))
    args = ap.parse_args()
    data = Path(args.data_dir)

    for item in build_panels():
        d = data / "panels"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{item['id']}.json").write_text(
            json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"panel  : {item['id']} ({len(item['elements'])} éléments)")

    for item in build_layouts():
        d = data / "layouts"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{item['id']}.json").write_text(
            json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"layout : {item['id']} ({len(item['screens'])} écrans)")


if __name__ == "__main__":
    main()
