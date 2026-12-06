"""Point d'entrée StarCommand : assemble le host et lance tout."""
from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path
import uvicorn
import webbrowser
import time

from . import __version__
from .api import build_api
from .config import ConfigStore
from .events import EventBus
from .functions import Context, register_builtins
from .routines import RoutineEngine
from .state import StateStore
from .telemetry_client import TelemetryClient
from .voice import VoiceCapture

log = logging.getLogger("starcommand")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="starcommand", description="StarCommand — assistant Star Citizen")
    p.add_argument("--host", default="0.0.0.0", help="adresse d'écoute de l'API (défaut 0.0.0.0)")
    p.add_argument("--port", type=int, default=8090, help="port de l'API (défaut 8090)")
    p.add_argument("--telemetry-host", default="127.0.0.1", help="adresse gRPC de Star Citizen")
    p.add_argument("--telemetry-port", type=int, default=15000, help="port gRPC de Star Citizen")
    p.add_argument("--data-dir", default=str(Path(__file__).resolve().parent.parent / "data"),
                   help="dossier de données (config, captures)")
    p.add_argument("--log-level", default="INFO")
    p.add_argument("--no-browser", action="store_true", help="ne pas ouvrir automatiquement le navigateur")
    return p.parse_args(argv)


class StarCommand:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        data_dir = Path(args.data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)

        self.state = StateStore()
        self.events = EventBus()
        self.config = ConfigStore(data_dir)

        self.functions: dict = {}
        register_builtins(self.functions)

        self.telemetry = TelemetryClient(
            state=self.state,
            events=self.events,
            host=args.telemetry_host,
            port=args.telemetry_port,
        )
        self.ctx = Context(self.state, self.events, self.telemetry, self.config,
                           broadcast=None, functions=self.functions)
        self.routines = RoutineEngine(self.ctx)
        self.app = build_api(self.ctx, self.telemetry, self.routines, self.config)

        self.events.subscribe("*", self._on_event)

        self.voice = VoiceCapture(data_dir / "voice")
        self.events.subscribe("ui.ptt_start", self._on_ptt_start)
        self.events.subscribe("ui.ptt_stop", self._on_ptt_stop)

    async def _on_event(self, event) -> None:
        if event.name.startswith(("ui.", "routine.")):
            return
        data = f" {event.data}" if event.data else ""
        await self.ctx.log(f"événement : {event.name}{data}")

    async def _on_ptt_start(self, event) -> None:
        ok = await self.voice.start()
        if not ok:
            await self.ctx.log("PTT : capture vocale indisponible (pas de micro ?)", level="warning")

    async def _on_ptt_stop(self, event) -> None:
        path = await self.voice.stop()
        if path:
            self.state.set("local.voice_last", path)
            self.events.publish("voice.recorded", {"path": path})
            await self.ctx.log(f"voix : enregistrement {Path(path).name}")

    async def run(self) -> None:
        config = uvicorn.Config(self.app, host=self.args.host, port=self.args.port,
                                log_level="warning", lifespan="on")
        server = uvicorn.Server(config)
        telemetry_task = asyncio.create_task(self.telemetry.run(), name="telemetry")
        try:
            task = asyncio.create_task(server.serve())
            # Attendre que le serveur soit prêt, puis ouvrir le navigateur
            while not server.started:
                await asyncio.sleep(0.05)
            if not self.args.no_browser:
                webbrowser.open(f"http://{self.args.host}:{self.args.port}/qr")
            await task
        finally:
            self.telemetry.stop()
            await self.voice.close()
            telemetry_task.cancel()
            try:
                await telemetry_task
            except asyncio.CancelledError:
                pass


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)-7s %(name)s : %(message)s",
        datefmt="%H:%M:%S",
    )
    app = StarCommand(args)
    log.info("StarCommand v%s — API sur %s:%s, télémétrie %s:%s",
             __version__, args.host, args.port, args.telemetry_host, args.telemetry_port)
    try:
        asyncio.run(app.run())
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
