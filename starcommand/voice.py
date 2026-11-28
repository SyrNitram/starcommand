"""Capture vocale PTT : enregistre le micro vers un fichier WAV.

C'est la moitié « entrée » de la commande vocale. La moitié « compréhension »
(STT + LLM) est volontairement en dehors du périmètre actuel : l'événement
``voice.recorded`` (porteur du chemin du fichier) est le point d'extension.
"""
from __future__ import annotations

import asyncio
import logging
import time
import wave
from pathlib import Path
from typing import Optional

log = logging.getLogger("starcommand.voice")


class VoiceCapture:
    """Enregistre le périphérique d'entrée par défaut pendant un PTT.

    Utilisation :
        await voice.start()          # au PTT start
        path = await voice.stop()    # au PTT stop -> chemin WAV (ou None)
    """

    def __init__(self, out_dir: str | Path, channels: int = 1) -> None:
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.channels = channels
        self._sd = None
        self._np = None
        self._recorder = None
        self._frames: list = []
        self._recording = False
        self._samplerate = 44100
        self._started_at = 0.0
        self._lock = asyncio.Lock()

    # ------------------------------------------------------------------ helpers
    def _libs(self):
        if self._sd is None:
            import sounddevice as sd
            import numpy as np
            self._sd, self._np = sd, np
        return self._sd, self._np

    def _input_device(self):
        sd, _ = self._libs()
        try:
            dev = sd.default.device[0]
            if dev is None or dev < 0:
                return None
            return dev
        except Exception:
            return None

    # ------------------------------------------------------------------ API
    async def start(self) -> bool:
        """Démarre l'enregistrement. Retourne False si impossible (pas de micro)."""
        async with self._lock:
            if self._recording:
                return False
            try:
                sd, _ = self._libs()
            except Exception as exc:  # sounddevice absent
                log.warning("capture vocale indisponible (sounddevice) : %s", exc)
                return False
            dev = self._input_device()
            if dev is None:
                log.warning("capture vocale : aucun périphérique d'entrée")
                return False
            try:
                self._samplerate = int(sd.query_devices(dev, "input").get("default_samplerate", 44100))
            except Exception:
                self._samplerate = 44100
            self._frames = []
            self._recorder = sd.InputStream(
                samplerate=self._samplerate,
                channels=self.channels,
                device=dev,
                dtype="int16",
                callback=self._callback,
            )
            self._recorder.start()
            self._recording = True
            self._started_at = time.time()
            log.info("capture vocale démarrée (%d Hz, %d ch)", self._samplerate, self.channels)
            return True

    def _callback(self, indata, frames, time_info, status) -> None:
        self._frames.append(indata.copy())

    async def stop(self) -> Optional[str]:
        """Arrête l'enregistrement et écrit le WAV. Retourne le chemin (ou None)."""
        async with self._lock:
            if not self._recording:
                return None
            self._recording = False
            rec = self._recorder
            self._recorder = None
            _, np = self._libs()
            await asyncio.to_thread(rec.stop)
            await asyncio.to_thread(rec.close)
            if self._frames:
                data = np.concatenate(self._frames)
            else:
                data = np.zeros(0, dtype="int16")
            self._frames = []
            duration = max(0.0, time.time() - self._started_at)
            ts = time.strftime("%Y%m%d-%H%M%S")
            path = self.out_dir / f"voice-{ts}-{int(time.time() * 1000) % 100000}.wav"
            await asyncio.to_thread(self._write_wav, path, data)
            log.info("capture vocale : %s (%.1fs)", path.name, duration)
            return str(path)

    def _write_wav(self, path: Path, data) -> None:
        with wave.open(str(path), "wb") as w:
            w.setnchannels(self.channels)
            w.setsampwidth(2)  # int16
            w.setframerate(self._samplerate)
            w.writeframes(data.tobytes())

    async def close(self) -> None:
        """Arrête proprement (shutdown)."""
        await self.stop()
