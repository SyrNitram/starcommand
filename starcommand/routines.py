"""Moteur de routines : suites d'actions avec timing, conditions, événements, boucles.

Modes de déclenchement :
- once  : un clic démarre, un second clic arrête
- queue : chaque clic met une exécution en file (séquentiel)
- loop  : tourne en boucle jusqu'à un clic d'arrêt

Types de pas :
- {"type":"call","target":"key.tap","params":{...}}        (target : fonction intégrée ou "custom.<id>")
- {"type":"wait","seconds":2}  ou  {"type":"wait","time":"t+5min"}
- {"type":"if","cond":{...},"then":[...],"else":[...]}
- {"type":"while","cond":{...},"steps":[...],"max_iterations":100}
- {"type":"wait_event","event":"vehicle.landed","timeout":30}
- {"type":"loop","count":3,"steps":[...]}

Conditions :
- {"path":"actor.health","op":"<","value":50}   ops : < > <= >= == !=
- {"op":"and","conds":[...]} / {"op":"or","conds":[...]} / {"op":"not","cond":{...}}
- {"op":"exists","path":"local.audio_device"}
"""
from __future__ import annotations

import asyncio
import logging
import time
import uuid
from typing import Any, Optional

from .functions import Context

log = logging.getLogger("starcommand.routines")

_OPS = {
    "<": lambda a, b: a is not None and a < b,
    ">": lambda a, b: a is not None and a > b,
    "<=": lambda a, b: a is not None and a <= b,
    ">=": lambda a, b: a is not None and a >= b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
}


def evaluate_condition(cond: dict, ctx: Context) -> bool:
    op = cond.get("op")
    if op in _OPS:
        value = ctx.state.get(cond.get("path", ""))
        try:
            return bool(_OPS[op](value, cond.get("value")))
        except TypeError:
            return False
    if op == "and":
        return all(evaluate_condition(c, ctx) for c in cond.get("conds", []))
    if op == "or":
        return any(evaluate_condition(c, ctx) for c in cond.get("conds", []))
    if op == "not":
        return not evaluate_condition(cond.get("cond", {}), ctx)
    if op == "exists":
        return ctx.state.get(cond.get("path", "")) is not None
    raise ValueError(f"opérateur de condition inconnu : {op!r}")


class RoutineInstance:
    """Une exécution (task) d'une routine."""

    def __init__(self, engine: "RoutineEngine", routine: dict, instance_id: Optional[str] = None):
        self.engine = engine
        self.routine = routine
        self.id = instance_id or uuid.uuid4().hex[:8]
        self.cancelled = False
        self.started_at = time.time()
        self.task: Optional[asyncio.Task] = None

    def stop(self) -> None:
        self.cancelled = True
        if self.task and not self.task.done():
            self.task.cancel()

    async def run(self) -> None:
        ctx = self.engine.ctx
        mode = self.routine.get("mode", "once")
        try:
            while True:
                if self.cancelled:
                    return
                await execute_steps(self.routine.get("steps", []), ctx, self)
                if self.cancelled:
                    return
                if mode != "loop":
                    return
                # mode loop : petite pause entre cycles pour éviter le spin
                await asyncio.sleep(0.05)
        except asyncio.CancelledError:
            return
        except Exception as exc:
            log.exception("routine %s : erreur", self.routine.get("id"))
            await ctx.log(f"routine {self.routine.get('name')!r} : erreur : {exc}", "error")
            self.engine._set_status(self.routine.get("id"), error=str(exc))
            return
        finally:
            self.engine._instance_finished(self)


async def execute_steps(steps: list[dict], ctx: Context, inst: RoutineInstance) -> None:
    for step in steps:
        if inst.cancelled:
            return
        stype = step.get("type")
        if stype == "call":
            target = step.get("target", "")
            params = step.get("params", {})
            if target.startswith("custom."):
                func = ctx.config.get_function(target[len("custom."):])
                if func is None:
                    raise ValueError(f"fonction personnalisée introuvable : {target}")
                await execute_steps(func.get("steps", []), ctx, inst)
            else:
                fn = ctx.functions.get(target)
                if fn is None:
                    raise ValueError(f"fonction inconnue : {target!r}")
                await fn(params, ctx)
        elif stype == "wait":
            if "time" in step:
                from .functions import _wait_until
                await _wait_until(str(step["time"]))
            else:
                await asyncio.sleep(float(step.get("seconds", 1)))
        elif stype == "if":
            if evaluate_condition(step.get("cond", {}), ctx):
                await execute_steps(step.get("then", []), ctx, inst)
            else:
                await execute_steps(step.get("else", []), ctx, inst)
        elif stype == "while":
            for _ in range(int(step.get("max_iterations", 100))):
                if inst.cancelled:
                    return
                if not evaluate_condition(step.get("cond", {}), ctx):
                    break
                await execute_steps(step.get("steps", []), ctx, inst)
        elif stype == "wait_event":
            pattern = step.get("event", "*")
            timeout = step.get("timeout")
            event = await ctx.events.wait_event(pattern, timeout)
            if event is None and step.get("required", False):
                raise TimeoutError(f"événement attendu absent : {pattern!r}")
        elif stype == "loop":
            for _ in range(int(step.get("count", 1))):
                if inst.cancelled:
                    return
                await execute_steps(step.get("steps", []), ctx, inst)
        else:
            raise ValueError(f"type de pas inconnu : {stype!r}")


class RoutineEngine:
    def __init__(self, ctx: Context) -> None:
        self.ctx = ctx
        self.running: dict[str, RoutineInstance] = {}   # routine_id -> instance active
        self.queues: dict[str, list[dict]] = {}          # routine_id -> routines en attente
        self.status: dict[str, dict] = {}                # routine_id -> {running, queued, last_error, runs}
        self.ctx.events.subscribe("ui.button_pressed:*", self._on_button)
        self.ctx.events.subscribe("custom.*", lambda e: None)  # no-op, garde le bus chaud

    # ------------------------------------------------------------------ statut
    def _set_status(self, routine_id: str, **fields) -> None:
        st = self.status.setdefault(routine_id, {"running": False, "queued": 0, "runs": 0, "error": None})
        st.update(fields)
        self.ctx.broadcast({"type": "routine_status", "id": routine_id, "status": st})

    def _instance_finished(self, inst: RoutineInstance) -> None:
        rid = inst.routine.get("id")
        self.running.pop(rid, None)
        self._set_status(rid, running=False)
        # file d'attente
        queue = self.queues.get(rid, [])
        if queue:
            next_routine = queue.pop(0)
            self._set_status(rid, queued=len(queue))
            self._start(next_routine)

    # ------------------------------------------------------------------ déclenchement
    def trigger(self, routine_id: str, params: Optional[dict] = None) -> dict:
        routine = self.ctx.config.get_routine(routine_id)
        if routine is None:
            return {"ok": False, "error": f"routine introuvable : {routine_id}"}
        mode = routine.get("mode", "once")
        inst = self.running.get(routine_id)
        if mode == "once":
            if inst and not inst.cancelled:
                inst.stop()
                return {"ok": True, "action": "stopped"}
            self._start(routine)
            return {"ok": True, "action": "started"}
        if mode == "loop":
            if inst and not inst.cancelled:
                inst.stop()
                return {"ok": True, "action": "stopped"}
            self._start(routine)
            return {"ok": True, "action": "started"}
        if mode == "queue":
            self.queues.setdefault(routine_id, []).append(routine)
            self._set_status(routine_id, queued=len(self.queues[routine_id]))
            if not (inst and not inst.cancelled):
                queue = self.queues.get(routine_id, [])
                if queue:
                    self._set_status(routine_id, queued=len(queue) - 1)
                    self._start(queue.pop(0))
            return {"ok": True, "action": "queued"}
        return {"ok": False, "error": f"mode inconnu : {mode}"}

    def _start(self, routine: dict) -> None:
        rid = routine.get("id")
        inst = RoutineInstance(self, routine)
        self.running[rid] = inst
        st = self.status.setdefault(rid, {"running": False, "queued": 0, "runs": 0, "error": None})
        st["runs"] = st.get("runs", 0) + 1
        st["running"] = True
        st["error"] = None
        self.ctx.broadcast({"type": "routine_status", "id": rid, "status": st})
        self.ctx.events.publish("routine.started", {"id": rid, "name": routine.get("name")})
        inst.task = asyncio.ensure_future(inst.run())

    def stop(self, routine_id: str) -> dict:
        inst = self.running.get(routine_id)
        if inst:
            inst.stop()
            return {"ok": True, "action": "stopped"}
        # vide aussi la file
        self.queues.pop(routine_id, None)
        self._set_status(routine_id, queued=0)
        return {"ok": True, "action": "none"}

    def stop_all(self) -> None:
        for inst in list(self.running.values()):
            inst.stop()

    # ------------------------------------------------------------------ déclenchement par bouton
    def _on_button(self, event) -> None:
        """Un bouton lié à une routine (bind kind=routine) la déclenche."""
        data = event.data or {}
        bind = data.get("bind") or {}
        if bind.get("kind") == "routine":
            self.trigger(bind.get("id"))

    def status_snapshot(self) -> dict:
        return {rid: dict(st) for rid, st in self.status.items()}
