"""Outils médias : un travail à la fois, hors de la boucle ; le résultat arrive par ``done``."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from saturn.errors import ActionError
from saturn.i18n import tr
from saturn.module import Module, action

#: Compression : (largeur maximale, débit vidéo en bit/s).
QUALITY = {"light": (1920, 4_000_000), "medium": (1280, 1_500_000), "strong": (854, 600_000)}
MAX_FILES = 200


VIDEOS = {".mkv", ".webm", ".mp4", ".mov", ".avi", ".ogv", ".m4v"}


def _video(value: Any) -> Path:
    path = _file(value)
    if path.suffix.lower() not in VIDEOS:
        raise ActionError(tr("Not a video: {name}", name=path.name))
    return path


def _file(value: Any) -> Path:
    path = Path(str(value or "")).expanduser()
    if not path.is_file():
        raise ActionError(tr("File not found: {name}", name=path.name or value))
    return path


def _gst():
    """GStreamer n'est chargé qu'au premier traitement vidéo : au repos, le démon reste léger."""
    from saturn.media import gst

    return gst


def _images():
    from saturn.modules.media_tools import images

    return images


class MediaToolsModule(Module):
    async def start(self) -> None:
        self._task: asyncio.Task[None] | None = None
        self._job = ""
        self._results: list[str] = []
        self._error = ""

    @action()
    def status(self, _params: dict[str, Any]) -> dict[str, Any]:
        return {"busy": self._busy, "job": self._job, "results": self._results, "error": self._error,
                "qualities": list(QUALITY)}

    @property
    def _busy(self) -> bool:
        return self._task is not None and not self._task.done()

    def _run(self, job: str, work) -> dict[str, Any]:
        if self._busy:
            raise ActionError(tr("A task is already running"))
        self._job, self._results, self._error = job, [], ""
        self.ctx.emit("changed", self.status({}))

        async def runner() -> None:
            try:
                produced = await asyncio.to_thread(work)
                self._results = [str(path) for path in produced]
            except (RuntimeError, OSError, ValueError) as exc:  # MediaError hérite de RuntimeError
                self._error = str(exc)
            finally:
                self.ctx.emit("done", {"job": job, "results": self._results, "error": self._error})
                self.ctx.emit("changed", self.status({}))

        self._task = asyncio.get_running_loop().create_task(runner())
        return {"started": True}

    # -- vidéo ---------------------------------------------------------------------------

    @action()
    def trim(self, params: dict[str, Any]) -> dict[str, Any]:
        source = _video(params.get("path"))
        start, end = float(params.get("start", 0) or 0), float(params.get("end", 0) or 0)
        target = _gst().free_name(source.parent, tr("{name} trimmed", name=source.stem), ".mkv" if source.suffix == ".mkv" else ".webm")
        return self._run("trim", lambda: [_gst().transcode(source, target, start=start or None, end=end or None)])

    @action()
    def compress(self, params: dict[str, Any]) -> dict[str, Any]:
        source = _video(params.get("path"))
        quality = str(params.get("quality", "medium"))
        if quality not in QUALITY:
            raise ActionError(tr("Unknown quality: {quality}", quality=quality))
        width, bitrate = QUALITY[quality]
        target = _gst().free_name(source.parent, tr("{name} compressed", name=source.stem), ".webm")
        return self._run("compress", lambda: [_gst().transcode(source, target, width=width, bitrate=bitrate)])

    @action()
    def gif(self, params: dict[str, Any]) -> dict[str, Any]:
        source = _video(params.get("path"))
        start, end = float(params.get("start", 0) or 0), float(params.get("end", 0) or 0)
        width = int(params.get("width", 640) or 640)
        target = _gst().free_name(source.parent, source.stem, ".gif")
        return self._run("gif", lambda: [_gst().to_gif(source, target, width=max(120, min(width, 1280)),
                                                    start=start or None, end=end or None)])

    # -- images --------------------------------------------------------------------------

    def _images(self, params: dict[str, Any]) -> list[Path]:
        paths = [_file(each) for each in params.get("paths", [])][:MAX_FILES]
        if not paths:
            raise ActionError(tr("No image chosen"))
        return paths

    @action()
    def convert(self, params: dict[str, Any]) -> dict[str, Any]:
        paths = self._images(params)
        kind = str(params.get("format", "png"))
        if kind not in _images().FORMATS:
            raise ActionError(tr("Unknown format: {format}", format=kind))
        width = int(params.get("max_width", 0) or 0)
        return self._run("convert", lambda: [_images().convert(path, kind, width) for path in paths])

    @action()
    def watermark(self, params: dict[str, Any]) -> dict[str, Any]:
        paths = self._images(params)
        text = str(params.get("text") or self.ctx.setting("watermark")).strip()
        if not text:
            raise ActionError(tr("Enter the watermark text"))
        position = str(params.get("position", "bottom-right"))
        if position not in _images().POSITIONS:
            raise ActionError(tr("Unknown position: {position}", position=position))
        return self._run("watermark", lambda: [_images().watermark(path, text, position) for path in paths])
