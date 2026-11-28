"""Fonctions intégrées (simples) de StarCommand.

Chaque fonction est `async def fn(params, ctx) -> result`.
Elles sont appelées par les boutons, les routines et les fonctions personnalisées.
"""
from __future__ import annotations

import asyncio
import logging
import subprocess
import time
from typing import Any, Callable, Coroutine, Optional

log = logging.getLogger("starcommand.functions")

# --------------------------------------------------------------------------- clavier
_SPECIAL_KEYS = {
    "ctrl": "ctrl", "control": "ctrl", "shift": "shift", "alt": "alt",
    "win": "cmd", "super": "cmd", "meta": "cmd", "esc": "esc", "escape": "esc",
    "space": "space", "tab": "tab", "enter": "enter", "return": "enter",
    "backspace": "backspace", "delete": "delete", "del": "delete",
    "insert": "insert", "home": "home", "end": "end",
    "page_up": "page_up", "pageup": "page_up", "page_down": "page_down", "pagedown": "page_down",
    "up": "up", "down": "down", "left": "left", "right": "right",
    "caps_lock": "caps_lock", "num_lock": "num_lock", "scroll_lock": "scroll_lock",
    "print_screen": "print_screen", "pause": "pause", "menu": "menu",
}
for _i in range(1, 13):
    _SPECIAL_KEYS[f"f{_i}"] = f"f{_i}"


def _parse_keys(keys: Any) -> list[str]:
    """'ctrl+shift+f' ou ['ctrl','shift','f'] -> liste de noms normalisés."""
    if isinstance(keys, str):
        parts = keys.replace(" ", "").split("+")
    else:
        parts = list(keys)
    out: list[str] = []
    for p in parts:
        p = p.strip().lower()
        if not p:
            continue
        if p in _SPECIAL_KEYS:
            out.append(_SPECIAL_KEYS[p])
        elif len(p) == 1:
            out.append(p)
        else:
            raise ValueError(f"touche inconnue : {p!r}")
    return out


class KeyController:
    """Enveloppe pynput exécutée en thread (pynput n'est pas async)."""

    def __init__(self) -> None:
        self._kb: Optional[Any] = None

    def _get(self):
        if self._kb is None:
            from pynput.keyboard import Controller
            self._kb = Controller()
        return self._kb

    @staticmethod
    def _to_pynput(keys: list[str]) -> list:
        """Noms normalisés -> objets pynput (str pour les caractères, Key.xxx sinon)."""
        from pynput.keyboard import Key
        out = []
        for k in keys:
            if len(k) == 1:
                out.append(k)
            else:
                out.append(getattr(Key, k))
        return out

    def tap(self, keys: list[str], hold_ms: int = 0) -> None:
        kb = self._get()
        pkeys = self._to_pynput(keys)
        if hold_ms <= 0:
            for k in reversed(pkeys):
                kb.press(k)
            for k in pkeys:
                kb.release(k)
        else:
            for k in reversed(pkeys):
                kb.press(k)
            time.sleep(hold_ms / 1000.0)
            for k in pkeys:
                kb.release(k)

    def press(self, keys: list[str]) -> None:
        kb = self._get()
        for k in reversed(self._to_pynput(keys)):
            kb.press(k)

    def release(self, keys: list[str]) -> None:
        kb = self._get()
        for k in self._to_pynput(keys):
            kb.release(k)


# --------------------------------------------------------------------------- audio
class AudioController:
    """Périphériques audio Windows via pycaw (exécuté en thread)."""

    def list_devices(self) -> list[dict]:
        from pycaw.pycaw import AudioUtilities, EDataFlow, ERole
        devices = []
        for dev in AudioUtilities.GetAllDevices():
            try:
                devices.append({
                    "id": dev.id,
                    "name": dev.FriendlyName,
                    "state": "active" if dev.state == 0 else "inactive",
                })
            except Exception:
                continue
        return devices

    def default_device(self) -> Optional[dict]:
        from pycaw.pycaw import AudioUtilities
        try:
            dev = AudioUtilities.GetSpeakers()
            return {"id": dev.id, "name": dev.FriendlyName}
        except Exception:
            return None

    def set_default(self, device: str) -> None:
        """device : nom d'appareil (ou id), ou 'default' pour le périphérique par défaut système."""
        from pycaw.pycaw import AudioUtilities, ERole
        if device in ("", "default", "system"):
            return
        for dev in AudioUtilities.GetAllDevices():
            if dev.id == device or dev.FriendlyName == device:
                AudioUtilities.SetDefaultDevice(dev.id, roles=[ERole.eConsole, ERole.eMultimedia, ERole.eCommunications])
                return
        raise ValueError(f"périphérique audio introuvable : {device!r}")


# --------------------------------------------------------------------------- capture écran
class ScreenController:
    """Capture d'écran sans Alt+Tab (mss, sans changement de focus)."""

    def __init__(self, out_dir: str) -> None:
        self.out_dir = out_dir

    def capture(self, mode: str = "full", region: Optional[list] = None,
                name: Optional[str] = None) -> str:
        import os
        import mss
        os.makedirs(self.out_dir, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{name or 'capture'}_{stamp}.png"
        path = os.path.join(self.out_dir, filename)
        with mss.mss() as sct:
            if mode == "region" and region and len(region) == 4:
                x, y, w, h = (int(v) for v in region)
                shot = sct.grab({"left": x, "top": y, "width": w, "height": h})
            else:
                shot = sct.grab(sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0])
            mss.tools.to_png(shot.rgb, shot.size, output=path)
        return path


# --------------------------------------------------------------------------- fenêtre
def focus_window(process: str = "StarCitizen.exe") -> bool:
    """Ramène la fenêtre du processus au premier plan (Windows)."""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    found: list[int] = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum_cb(hwnd, lparam):
        length = user32.GetWindowTextLengthW(hwnd)
        if length > 0:
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
        pid = wintypes.DWORD()
        kernel32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        # nom d'image du processus
        try:
            hproc = kernel32.OpenProcess(0x1000, False, pid.value)  # QUERY_LIMIT
            if hproc:
                name_buf = ctypes.create_unicode_buffer(260)
                size = wintypes.DWORD(260)
                if kernel32.QueryFullProcessImageNameW(hproc, 0, name_buf, ctypes.byref(size)):
                    if name_buf.value.lower().endswith(process.lower()):
                        if user32.IsWindowVisible(hwnd):
                            found.append(hwnd)
                kernel32.CloseHandle(hproc)
        except Exception:
            pass
        return True

    user32.EnumWindows(enum_cb, 0)
    if not found:
        return False
    hwnd = found[0]
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    return True


# --------------------------------------------------------------------------- contexte
class Context:
    """Contexte partagé par toutes les fonctions et routines."""

    def __init__(self, state, events, telemetry, config, broadcast, functions=None) -> None:
        self.state = state
        self.events = events
        self.telemetry = telemetry
        self.config = config
        self.broadcast = broadcast  # async callable(dict)
        self.functions = functions or {}
        self.keys = KeyController()
        self.audio = AudioController()
        self.screen = ScreenController(str(config.data_dir / "screenshots"))
        self.started_at = time.time()

    async def log(self, message: str, level: str = "info") -> None:
        getattr(log, level if level in ("debug", "info", "warning", "error") else "info")(message)
        await self.broadcast({"type": "log", "level": level, "message": message,
                              "ts": time.time()})

    async def toast(self, message: str, duration: float = 3.0) -> None:
        await self.broadcast({"type": "toast", "message": message, "duration": duration})


# --------------------------------------------------------------------------- fonctions intégrées
async def _wait_until(spec: str) -> None:
    """Attend une heure cible : 't+5min', 't+30s', '21:30' (HH:MM)."""
    spec = spec.strip().lower()
    now = time.time()
    if spec.startswith("t+"):
        num = spec[2:].strip()
        unit = num[-1]
        value = float(num[:-1] or 0)
        mult = {"s": 1, "m": 60, "min": 60, "h": 3600, "d": 86400}.get(unit, 1)
        if unit not in "smd" and not unit.isalpha():
            mult = 1
        delay = value * mult
        await asyncio.sleep(max(0.0, delay))
        return
    try:
        hh, mm = spec.split(":")
        target = time.mktime((time.localtime().tm_year, time.localtime().tm_mon,
                              time.localtime().tm_mday, int(hh), int(mm), 0, 0, 0, -1))
        await asyncio.sleep(max(0.0, target - now))
    except Exception:
        raise ValueError(f"heure invalide : {spec!r}")


def register_builtins(registry: dict[str, Callable]) -> None:
    """Enregistre toutes les fonctions intégrées dans le registre."""

    async def key_tap(params, ctx: Context):
        keys = _parse_keys(params.get("keys", ""))
        if not keys:
            raise ValueError("key.tap : 'keys' vide")
        await asyncio.to_thread(ctx.keys.tap, keys, int(params.get("hold_ms", 0)))
        return keys

    async def key_press(params, ctx: Context):
        keys = _parse_keys(params.get("keys", ""))
        await asyncio.to_thread(ctx.keys.press, keys)
        return keys

    async def key_release(params, ctx: Context):
        keys = _parse_keys(params.get("keys", ""))
        await asyncio.to_thread(ctx.keys.release, keys)
        return keys

    async def game_action(params, ctx: Context):
        action = params.get("action") or params.get("action_name")
        if not action:
            raise ValueError("game.action : 'action' requis")
        result = await ctx.telemetry.trigger_action(action, int(params.get("hold_ms", 0)))
        if not result["ok"]:
            await ctx.log(f"game.action {action!r} : {result['status']} {result.get('message','')}", "warning")
        return result

    async def state_set(params, ctx: Context):
        path = params.get("path")
        if not path:
            raise ValueError("state.set : 'path' requis")
        value = params.get("value")
        if isinstance(value, str) and value.startswith("$"):
            value = ctx.state.get(value[1:])
        ctx.state.set(path, value)
        return value

    async def state_clear(params, ctx: Context):
        path = params.get("path")
        if path:
            ctx.state.clear_prefix(path)
        return None

    async def audio_set_default(params, ctx: Context):
        device = params.get("device", "default")
        await asyncio.to_thread(ctx.audio.set_default, device)
        ctx.state.set("local.audio_device", device)
        await ctx.log(f"audio : périphérique par défaut -> {device}")
        return device

    async def audio_list(params, ctx: Context):
        devices = await asyncio.to_thread(ctx.audio.list_devices)
        ctx.state.set("local.audio_devices", [d["name"] for d in devices])
        return devices

    async def screen_capture(params, ctx: Context):
        mode = params.get("mode", "full")
        region = params.get("region")
        name = params.get("name")
        path = await asyncio.to_thread(ctx.screen.capture, mode, region, name)
        ctx.state.set("local.last_screenshot", path)
        await ctx.toast(f"Capture : {path}")
        return path

    async def wait(params, ctx: Context):
        if "time" in params:
            await _wait_until(str(params["time"]))
        else:
            await asyncio.sleep(float(params.get("seconds", 1)))
        return None

    async def event_emit(params, ctx: Context):
        name = params.get("event")
        if not name:
            raise ValueError("event.emit : 'event' requis")
        ctx.events.publish(name, params.get("data") or {})
        return name

    async def log_fn(params, ctx: Context):
        await ctx.log(params.get("message", ""), params.get("level", "info"))
        return None

    async def toast_fn(params, ctx: Context):
        await ctx.toast(params.get("message", ""), float(params.get("duration", 3)))
        return None

    async def window_focus(params, ctx: Context):
        ok = await asyncio.to_thread(focus_window, params.get("process", "StarCitizen.exe"))
        return ok

    async def app_launch(params, ctx: Context):
        command = params.get("command")
        if not command:
            raise ValueError("app.launch : 'command' requis")
        args = params.get("args") or []
        await asyncio.to_thread(subprocess.Popen,
                                [command, *args] if args else command,
                                shell=isinstance(command, str) and not args)
        return command

    async def noop(params, ctx: Context):
        return None

    registry["key.tap"] = key_tap
    registry["key.press"] = key_press
    registry["key.release"] = key_release
    registry["game.action"] = game_action
    registry["state.set"] = state_set
    registry["state.clear"] = state_clear
    registry["audio.set_default"] = audio_set_default
    registry["audio.list"] = audio_list
    registry["screen.capture"] = screen_capture
    registry["wait"] = wait
    registry["event.emit"] = event_emit
    registry["log"] = log_fn
    registry["toast"] = toast_fn
    registry["window.focus"] = window_focus
    registry["app.launch"] = app_launch
    registry["noop"] = noop
