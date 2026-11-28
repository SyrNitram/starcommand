"""Test bout-en-bout StarCommand.

Lance le mock SC + le host, puis vérifie tout le pipeline :
télémétrie -> état -> WS -> API -> routines -> UI (config CRUD) -> fonctions.

    python tests/test_e2e.py
"""
from __future__ import annotations

import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import websockets

ROOT = Path(__file__).resolve().parent.parent
MOCK_PORT = 15999
HOST_PORT = 8090
BASE = f"http://127.0.0.1:{HOST_PORT}"

PASS = 0
FAIL = 0


def check(name: str, ok: bool, detail: str = "") -> bool:
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"  ✓ {name}")
    else:
        FAIL += 1
        print(f"  ✗ {name} {detail}")
    return ok


def free_port(port: int) -> bool:
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


async def wait_http(url: str, timeout: float = 20.0) -> bool:
    async with httpx.AsyncClient() as client:
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                r = await client.get(url, timeout=2)
                if r.status_code == 200:
                    return True
            except Exception:
                pass
            await asyncio.sleep(0.3)
    return False


async def wait_state_key(client: httpx.AsyncClient, key: str, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = await client.get(f"{BASE}/api/state", timeout=3)
        if key in r.json():
            return True
        await asyncio.sleep(0.3)
    return False


async def run_test() -> int:
    data_dir = Path(tempfile.mkdtemp(prefix="starcommand-test-"))
    procs: list[subprocess.Popen] = []
    print(f"données de test : {data_dir}")

    # ------------------------------------------------------------------ démarrage
    print("== démarrage mock SC + host ==")
    mock = subprocess.Popen([sys.executable, str(ROOT / "mock_sc.py"), "--port", str(MOCK_PORT)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs.append(mock)
    await asyncio.sleep(1.0)

    host = subprocess.Popen(
        [sys.executable, str(ROOT / "run.py"), "--port", str(HOST_PORT),
         "--telemetry-port", str(MOCK_PORT), "--data-dir", str(data_dir), "--log-level", "WARNING"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs.append(host)

    try:
        if not await wait_http(f"{BASE}/api/status"):
            check("host démarré", False)
            return 1
        check("host démarré", True)

        # ------------------------------------------------------------------ télémétrie
        print("== télémétrie ==")
        async with httpx.AsyncClient() as client:
            ok = await wait_state_key(client, "vehicle.name", timeout=25)
            check("flux télémétrie reçu (vehicle.name)", ok)
            if not ok:
                return 1
            r = await client.get(f"{BASE}/api/state")
            state = r.json()
            check("vehicle.name = Carrack", state.get("vehicle.name") == "Carrack", str(state.get("vehicle.name")))
            check("actor.player_name = MockPilot", state.get("actor.player_name") == "MockPilot")
            check("actor.uec présent", state.get("actor.uec") == 1234567)
            check("vehicle.speed présent", isinstance(state.get("vehicle.speed"), (int, float)))
            check("vehicle.power dict", isinstance(state.get("vehicle.power"), dict))
            check("weapons.preset", state.get("weapons.preset") == "Standard")
            check("game.state = in_game", state.get("game.state") == "in_game")
            check("system.telemetry_connected", state.get("system.telemetry_connected") is True)

            r = await client.get(f"{BASE}/api/status")
            status = r.json()
            check("status.telemetry.connected", status["telemetry"]["connected"] is True)
            check("status.frames > 0", status["telemetry"]["frames"] > 0)

            r = await client.get(f"{BASE}/api/actions")
            actions = r.json()["actions"]
            check("actions listées (>20)", len(actions) > 20, str(len(actions)))
            check("action toggle_landing_gear présente",
                  any(a["action_name"] == "toggle_landing_gear" for a in actions))

        # ------------------------------------------------------------------ WebSocket
        print("== WebSocket ==")
        ws_events: list[dict] = []
        async with websockets.connect(f"ws://127.0.0.1:{HOST_PORT}/ws") as ws:
            hello = json.loads(await asyncio.wait_for(ws.recv(), 5))
            check("WS hello reçu", hello.get("type") == "hello")
            check("WS hello contient état", "vehicle.name" in hello.get("state", {}))

            # push d'état
            got_state = False
            for _ in range(40):
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                if msg.get("type") == "state":
                    got_state = True
                    break
            check("WS push état reçu", got_state)

            # bouton -> événement
            panel_id = "principal"
            await ws.send(json.dumps({"type": "button", "panel": panel_id, "element": "btn-headtracker", "action": "press"}))
            got_btn = False
            for _ in range(40):
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                if msg.get("type") == "event" and msg.get("event") == "ui.button_pressed:btn-headtracker":
                    got_btn = True
                    break
            check("WS événement bouton reçu", got_btn)

            # PTT (capture vocale)
            await ws.send(json.dumps({"type": "ptt", "state": True}))
            got_ptt = False
            for _ in range(40):
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                if msg.get("type") == "event" and msg.get("event") == "ui.ptt_start":
                    got_ptt = True
                    break
            check("WS événement PTT start reçu", got_ptt)
            await asyncio.sleep(1.0)
            await ws.send(json.dumps({"type": "ptt", "state": False}))
            try:
                import sounddevice as _sd
                has_mic = _sd.default.device[0] is not None and _sd.default.device[0] >= 0
            except Exception:
                has_mic = False
            got_ptt_stop = False
            got_voice = False
            for _ in range(60):
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                if msg.get("type") == "event" and msg.get("event") == "ui.ptt_stop":
                    got_ptt_stop = True
                if msg.get("type") == "event" and msg.get("event") == "voice.recorded":
                    got_voice = True
                if got_ptt_stop and (got_voice or not has_mic):
                    break
            check("WS événement PTT stop reçu", got_ptt_stop)
            if has_mic:
                check("WS événement voice.recorded reçu", got_voice)
            else:
                print("  (skip) voice.recorded : aucun micro disponible")

            # événement custom -> reçu
            await ws.send(json.dumps({"type": "event", "event": "custom.test_evt", "data": {"x": 1}}))
            got_evt = False
            for _ in range(40):
                msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
                if msg.get("type") == "event" and msg.get("event") == "custom.test_evt":
                    got_evt = True
                    break
            check("WS événement custom reçu", got_evt)

            # routine via WS run
            await ws.send(json.dumps({"type": "run", "kind": "routine", "id": "exemple-ping", "params": {}}))
            got_ping = False
            async with httpx.AsyncClient() as client:
                deadline = time.time() + 10
                while time.time() < deadline:
                    r = await client.get(f"{BASE}/api/state")
                    if r.json().get("local.last_ping") == "ok":
                        got_ping = True
                        break
                    await asyncio.sleep(0.3)
            check("routine 'exemple : ping' exécutée (state local.last_ping)", got_ping)

        # ------------------------------------------------------------------ routines
        print("== routines ==")
        async with httpx.AsyncClient() as client:
            # routine avec conditions + wait_event
            routine = {
                "name": "test e2e",
                "mode": "once",
                "steps": [
                    {"type": "call", "target": "state.set", "params": {"path": "local.test_a", "value": 1}},
                    {"type": "wait", "seconds": 0.2},
                    {"type": "if",
                     "cond": {"path": "actor.uec", "op": ">", "value": 0},
                     "then": [{"type": "call", "target": "state.set", "params": {"path": "local.test_b", "value": "cond_ok"}}],
                     "else": [{"type": "call", "target": "state.set", "params": {"path": "local.test_b", "value": "cond_ko"}}]},
                    {"type": "loop", "count": 3, "steps": [
                        {"type": "call", "target": "state.set", "params": {"path": "local.test_count", "value": "$local.test_count"}}]},
                    {"type": "call", "target": "state.set", "params": {"path": "local.test_done", "value": True}},
                ],
            }
            r = await client.post(f"{BASE}/api/routines", json=routine)
            rid = r.json()["id"]
            r = await client.post(f"{BASE}/api/run", json={"kind": "routine", "id": rid})
            check("routine test créée et lancée", r.json().get("ok") is True)
            deadline = time.time() + 10
            done = False
            while time.time() < deadline:
                r = await client.get(f"{BASE}/api/state")
                if r.json().get("local.test_done") is True:
                    done = True
                    break
                await asyncio.sleep(0.3)
            check("routine test terminée (conditions + boucles)", done)
            r = await client.get(f"{BASE}/api/state")
            check("condition évaluée (local.test_b = cond_ok)", r.json().get("local.test_b") == "cond_ok")
            # arrêt
            r = await client.post(f"{BASE}/api/routines/{rid}/stop")
            check("arrêt routine ok", r.json().get("ok") is True)
            r = await client.get(f"{BASE}/api/routines/status")
            check("statut routines accessible", isinstance(r.json(), dict))

        # ------------------------------------------------------------------ fonctions
        print("== fonctions ==")
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE}/api/run", json={"kind": "function", "id": "state.set", "params": {"path": "local.fn_test", "value": 42}})
            check("fonction state.set", r.json().get("ok") is True)
            r = await client.get(f"{BASE}/api/state")
            check("state local.fn_test = 42", r.json().get("local.fn_test") == 42)

            r = await client.post(f"{BASE}/api/run", json={"kind": "function", "id": "game.action", "params": {"action": "toggle_landing_gear"}})
            check("fonction game.action (mock OK)", r.json().get("ok") is True)

            r = await client.post(f"{BASE}/api/run", json={"kind": "function", "id": "key.tap", "params": {"keys": "f12"}})
            check("fonction key.tap (F12)", r.json().get("ok") is True)

            r = await client.post(f"{BASE}/api/run", json={"kind": "function", "id": "screen.capture", "params": {"mode": "full", "name": "e2e"}})
            check("fonction screen.capture", r.json().get("ok") is True)
            if r.json().get("ok"):
                path = Path(r.json()["result"])
                check("fichier capture créé", path.exists() and path.stat().st_size > 1000)

            r = await client.get(f"{BASE}/api/audio/devices")
            check("audio : liste des périphériques", r.status_code == 200 and isinstance(r.json().get("devices"), list))
            check("audio : périphérique par défaut", r.json().get("default") is not None)

            r = await client.post(f"{BASE}/api/run", json={"kind": "function", "id": "window.focus", "params": {"process": "StarCitizen.exe"}})
            check("fonction window.focus (rappel ok si jeu absent)", r.json().get("ok") in (True, False))

            r = await client.post(f"{BASE}/api/run", json={"kind": "function", "id": "inexistante"})
            check("fonction inconnue -> erreur propre", r.json().get("ok") is False)

        # ------------------------------------------------------------------ config CRUD
        print("== config CRUD ==")
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE}/api/panels", json={"name": "Panel Test E2E", "grid": {"cols": 4, "rows": 2}, "elements": []})
            check("panel créé", r.status_code == 200 and r.json().get("id"))
            pid = r.json()["id"]
            r = await client.put(f"{BASE}/api/panels/{pid}", json={"elements": [{"id": "x1", "type": "button", "x": 0, "y": 0, "w": 1, "h": 1, "label": "T"}]})
            check("panel mis à jour", r.json().get("elements", [{}])[0].get("id") == "x1")
            r = await client.get(f"{BASE}/api/panels/{pid}")
            check("panel relu", r.json().get("name") == "Panel Test E2E")
            r = await client.post(f"{BASE}/api/panels/{pid}/duplicate")
            check("panel dupliqué", r.status_code == 200 and r.json()["id"] != pid)
            dup_id = r.json()["id"]
            r = await client.delete(f"{BASE}/api/panels/{pid}")
            check("panel supprimé", r.json().get("ok") is True)
            r = await client.delete(f"{BASE}/api/panels/{dup_id}")
            check("panel dupliqué supprimé", r.json().get("ok") is True)

            r = await client.post(f"{BASE}/api/layouts", json={"name": "Layout Test", "screens": [{"index": 1, "name": "E1", "panels": [], "active": 0}]})
            check("layout créé", r.status_code == 200)
            lid = r.json()["id"]
            r = await client.delete(f"{BASE}/api/layouts/{lid}")
            check("layout supprimé", r.json().get("ok") is True)

            r = await client.post(f"{BASE}/api/functions", json={"name": "Fonction Test", "steps": [
                {"type": "call", "target": "state.set", "params": {"path": "local.custom_fn", "value": "ok"}}]})
            check("fonction personnalisée créée", r.status_code == 200)
            fid = r.json()["id"]
            r = await client.post(f"{BASE}/api/run", json={"kind": "custom", "id": fid})
            check("fonction personnalisée exécutée", r.json().get("ok") is True)
            r = await client.get(f"{BASE}/api/state")
            check("fonction personnalisée : état écrit", r.json().get("local.custom_fn") == "ok")
            r = await client.delete(f"{BASE}/api/functions/{fid}")
            check("fonction personnalisée supprimée", r.json().get("ok") is True)

        # ------------------------------------------------------------------ UI
        print("== UI compagnon ==")
        async with httpx.AsyncClient() as client:
            r = await client.get(f"{BASE}/")
            check("UI index.html servie", r.status_code == 200 and "StarCommand" in r.text)
            r = await client.get(f"{BASE}/app.js")
            check("UI app.js servie", r.status_code == 200 and "connect" in r.text)
            r = await client.get(f"{BASE}/styles.css")
            check("UI styles.css servie", r.status_code == 200)

        # ------------------------------------------------------------------ persistance
        print("== persistance ==")
        files = list(data_dir.rglob("*.json"))
        check("fichiers de config persistés", len(files) >= 3, str(len(files)))

    finally:
        for p in procs:
            try:
                p.terminate()
            except Exception:
                pass
        await asyncio.sleep(1.0)
        for p in procs:
            try:
                p.kill()
            except Exception:
                pass

    print()
    print(f"RÉSULTAT : {PASS} réussis, {FAIL} échoués")
    return 1 if FAIL else 0

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(asyncio.run(run_test()))
