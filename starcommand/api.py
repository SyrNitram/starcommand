"""API du host StarCommand : WebSocket (temps réel) + HTTP (config/actions) + UI compagnon."""
from __future__ import annotations

import asyncio
import json
import logging
import time
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse

from . import __version__
from .config import ENTITIES, ConfigStore
from .functions import Context
from .routines import RoutineEngine
from .telemetry_client import TelemetryClient

log = logging.getLogger("starcommand.api")

COMPANION_DIR = Path(__file__).parent / "companion"
PUSH_INTERVAL = 0.1  # 10 Hz


class Client:
    def __init__(self, ws: WebSocket, name: str = "") -> None:
        self.ws = ws
        self.name = name
        self.connected_at = time.time()
        self._send_lock = asyncio.Lock()

    async def send(self, payload: dict) -> None:
        try:
            async with self._send_lock:
                await self.ws.send_text(json.dumps(payload, ensure_ascii=False))
        except Exception:
            pass


def build_api(
    ctx: Context,
    telemetry: TelemetryClient,
    routines: RoutineEngine,
    config: ConfigStore,
) -> FastAPI:
    app = FastAPI(title="StarCommand", version=__version__)
    clients: set[Client] = set()

    async def broadcast(payload: dict) -> None:
        for client in list(clients):
            await client.send(payload)

    ctx.broadcast = broadcast

    def on_event_ws(event) -> None:
        asyncio.ensure_future(broadcast({"type": "event", "event": event.name,
                                        "data": event.data, "ts": event.ts}))

    ctx.events.subscribe("*", on_event_ws)

    def on_config_change(entity: str, item_id: str) -> None:
        asyncio.ensure_future(broadcast({"type": "config_changed", "entity": entity, "id": item_id}))

    config.on_change = on_config_change

    async def state_push_loop() -> None:
        last: dict[str, Any] = {}
        while True:
            await asyncio.sleep(PUSH_INTERVAL)
            snap = ctx.state.snapshot()
            if snap != last:
                last = snap
                snap["__host"] = {
                    "clients": len(clients),
                    "telemetry_connected": telemetry.connected,
                    "frames": telemetry.frames_received,
                }
                await broadcast({"type": "state", "data": snap})

    @app.on_event("startup")
    async def startup() -> None:
        asyncio.ensure_future(state_push_loop())
        await ctx.log(f"StarCommand v{__version__} démarré — UI : http://<ip-pc>:8090/")

    # ------------------------------------------------------------------ WebSocket
    @app.websocket("/ws")
    async def ws_endpoint(ws: WebSocket) -> None:
        await ws.accept()
        client = Client(ws)
        clients.add(client)
        ctx.state.set("system.clients", len(clients))
        snap = ctx.state.snapshot()
        snap["__host"] = {"clients": len(clients), "telemetry_connected": telemetry.connected,
                          "frames": telemetry.frames_received}
        await client.send({"type": "hello", "state": snap, "version": __version__})
        try:
            while True:
                raw = await ws.receive_text()
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                await handle_client_message(client, msg)
        except WebSocketDisconnect:
            pass
        finally:
            clients.discard(client)
            ctx.state.set("system.clients", len(clients))

    async def handle_client_message(client: Client, msg: dict) -> None:
        mtype = msg.get("type")
        if mtype == "hello":
            client.name = msg.get("name", "")
            return
        if mtype == "button":
            await handle_button(client, msg)
            return
        if mtype == "ptt":
            name = "ui.ptt_start" if msg.get("state") else "ui.ptt_stop"
            ctx.events.publish(name, {"client": client.name})
            await ctx.log(f"PTT {'démarré' if msg.get('state') else 'arrêté'} ({client.name})")
            return
        if mtype == "run":
            result = await run_target(msg.get("kind", "function"), msg.get("id", ""),
                                      msg.get("params") or {})
            await client.send({"type": "run_result", "ok": result.get("ok", False),
                               "result": result.get("result"), "error": result.get("error")})
            return
        if mtype == "event":
            ctx.events.publish(msg.get("event", "custom.ping"), msg.get("data") or {})
            return

    async def handle_button(client: Client, msg: dict) -> None:
        panel_id = msg.get("panel")
        element_id = msg.get("element")
        action = msg.get("action", "press")
        panel = config.get_panel(panel_id) if panel_id else None
        element = None
        if panel:
            for el in panel.get("elements", []):
                if el.get("id") == element_id:
                    element = el
                    break
        event_name = f"ui.button_pressed:{element_id}" if action == "press" else f"ui.button_released:{element_id}"
        bind = (element or {}).get("bind") or {}
        ctx.events.publish(event_name, {"panel": panel_id, "element": element_id,
                                        "bind": bind, "client": client.name})
        if element and element.get("ptt"):
            if action == "press":
                ctx.events.publish("ui.ptt_start", {"client": client.name, "element": element_id})
            else:
                ctx.events.publish("ui.ptt_stop", {"client": client.name, "element": element_id})
            return
        if action != "press":
            return
        if not bind or not bind.get("kind"):
            return
        kind = bind.get("kind")
        target_id = bind.get("id", "")
        params = bind.get("params") or {}
        if kind == "routine":
            result = routines.trigger(target_id)
            await ctx.log(f"bouton {element_id!r} -> routine {target_id!r} : {result.get('action')}")
        else:
            asyncio.ensure_future(run_target(kind, target_id, params))

    async def run_target(kind: str, target_id: str, params: dict) -> dict:
        try:
            if kind == "routine":
                return {"ok": True, "result": routines.trigger(target_id)}
            if kind == "custom":
                func = config.get_function(target_id)
                if func is None:
                    return {"ok": False, "error": f"fonction personnalisée introuvable : {target_id}"}
                from .routines import RoutineInstance, execute_steps
                inst = RoutineInstance(routines, {"id": target_id, "name": func.get("name"), "mode": "once"})
                await execute_steps(func.get("steps", []), ctx, inst)
                return {"ok": True, "result": None}
            fn = ctx.functions.get(target_id)
            if fn is None:
                return {"ok": False, "error": f"fonction inconnue : {target_id!r}"}
            result = await fn(params, ctx)
            return {"ok": True, "result": result}
        except Exception as exc:
            log.exception("run %s:%s", kind, target_id)
            return {"ok": False, "error": str(exc)}

    # ------------------------------------------------------------------ HTTP : statut
    @app.get("/api/status")
    async def api_status() -> JSONResponse:
        return JSONResponse({
            "version": __version__,
            "uptime": time.time() - ctx.started_at,
            "telemetry": {"connected": telemetry.connected, "host": telemetry.host,
                          "port": telemetry.port, "frames": telemetry.frames_received},
            "clients": len(clients),
            "state_keys": len(ctx.state.snapshot()),
        })

    @app.get("/api/state")
    async def api_state() -> JSONResponse:
        return JSONResponse(ctx.state.snapshot())

    @app.get("/api/actions")
    async def api_actions(refresh: bool = False) -> JSONResponse:
        return JSONResponse({"actions": await telemetry.list_actions(refresh=refresh)})

    @app.get("/api/audio/devices")
    async def api_audio_devices() -> JSONResponse:
        devices = await asyncio.to_thread(ctx.audio.list_devices)
        default = await asyncio.to_thread(ctx.audio.default_device)
        return JSONResponse({"devices": devices, "default": default})

    # ------------------------------------------------------------------ HTTP : config CRUD
    def _entity_routes(entity: str) -> None:
        prefix = f"/api/{entity}"

        @app.get(prefix)
        async def list_items() -> JSONResponse:
            return JSONResponse(config.list(entity))

        @app.post(prefix)
        async def create_item(body: dict) -> JSONResponse:
            name = body.get("name") or body.get("id") or "nouveau"
            data = {k: v for k, v in body.items() if k not in ("name", "id")}
            item = config.create(entity, name, data)
            return JSONResponse(item)

        @app.get(prefix + "/{item_id}")
        async def get_item(item_id: str) -> JSONResponse:
            item = config.get_item(entity, item_id)
            if item is None:
                return JSONResponse({"error": "introuvable"}, status_code=404)
            return JSONResponse(item)

        @app.put(prefix + "/{item_id}")
        async def update_item(item_id: str, body: dict) -> JSONResponse:
            item = config.update(entity, item_id, body)
            if item is None:
                return JSONResponse({"error": "introuvable"}, status_code=404)
            return JSONResponse(item)

        @app.delete(prefix + "/{item_id}")
        async def delete_item(item_id: str) -> JSONResponse:
            ok = config.delete(entity, item_id)
            return JSONResponse({"ok": ok})

        @app.post(prefix + "/{item_id}/duplicate")
        async def duplicate_item(item_id: str) -> JSONResponse:
            item = config.duplicate(entity, item_id)
            if item is None:
                return JSONResponse({"error": "introuvable"}, status_code=404)
            return JSONResponse(item)

    for entity in ENTITIES:
        _entity_routes(entity)

    @app.get("/api/mfd/layouts")
    async def api_mfd_layouts() -> JSONResponse:
        return JSONResponse(config.list("mfds"))

    @app.get("/api/settings")
    async def api_settings() -> JSONResponse:
        return JSONResponse(config.settings)

    @app.put("/api/settings")
    async def api_settings_put(body: dict) -> JSONResponse:
        config.settings.update(body)
        config.save_settings()
        return JSONResponse(config.settings)

    # ------------------------------------------------------------------ HTTP : exécution
    @app.post("/api/run")
    async def api_run(body: dict) -> JSONResponse:
        result = await run_target(body.get("kind", "function"), body.get("id", ""),
                                  body.get("params") or {})
        return JSONResponse(result)

    @app.post("/api/routines/{item_id}/stop")
    async def api_routine_stop(item_id: str) -> JSONResponse:
        return JSONResponse(routines.stop(item_id))

    @app.get("/api/routines/status")
    async def api_routines_status() -> JSONResponse:
        return JSONResponse(routines.status_snapshot())

    @app.post("/api/events")
    async def api_events(body: dict) -> JSONResponse:
        name = body.get("event")
        if not name:
            return JSONResponse({"error": "'event' requis"}, status_code=400)
        ctx.events.publish(name, body.get("data") or {})
        return JSONResponse({"ok": True})

    @app.post("/api/screen/capture")
    async def api_capture(body: Optional[dict] = None) -> JSONResponse:
        body = body or {}
        path = await asyncio.to_thread(ctx.screen.capture, body.get("mode", "full"),
                                      body.get("region"), body.get("name"))
        return JSONResponse({"ok": True, "path": path})

    # ------------------------------------------------------------------ UI compagnon
    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(COMPANION_DIR / "index.html")

    @app.get("/app.js")
    async def app_js() -> FileResponse:
        return FileResponse(COMPANION_DIR / "app.js")

    @app.get("/styles.css")
    async def styles() -> FileResponse:
        return FileResponse(COMPANION_DIR / "styles.css")

    @app.get("/icons/{name}")
    async def icon(name: str) -> FileResponse:
        safe = Path(name).name
        path = COMPANION_DIR / "icons" / safe
        if path.exists():
            return FileResponse(path)
        return JSONResponse({"error": "icon introuvable"}, status_code=404)

    @app.get("/qr")
    async def qr_page() -> HTMLResponse:
        """Page affichant le QR code vers l'URL de l'API compagnon."""
        html = """<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>StarCommand — Connexion</title></head>
<body style="font-family: system-ui, sans-serif; padding: 2rem; text-align: center;">
<h1>StarCommand Companion</h1>
<p>Scannez le QR code ou copiez l'adresse :</p>
<img src="https://api.qrserver.com/v1/create-qr-code/?size=180x180&data=http%3A%2F%2F127.0.0.1%3A8090%2F" alt="QR Code" style="width:180px;">
<p><code>http://127.0.0.1:8090/</code></p>
<button onclick="window.location.href='http://127.0.0.1:8090/'">Ouvrir l'interface</button>
</body>
</html>"""
        return HTMLResponse(content=html, status_code=200)

    return app
