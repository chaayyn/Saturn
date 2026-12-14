from __future__ import annotations

import asyncio
import os
import re
import shutil
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from saturn import terminal
from saturn.errors import ActionError
from saturn import i18n
from saturn.i18n import N_, tr, translated, trn
from saturn.module import Module, action
from saturn.modules.apps.sources import output

MAX_ENTRIES = 400_000


@dataclass(frozen=True)
class Cache:
    """Dossier de cache connu, refait tout seul par l'application."""

    id: str
    name: str
    path: str
    #: Programmes à fermer d'abord : leur cache est ouvert.
    programs: tuple[str, ...] = ()


#: Seulement des caches connus. Le reste de ~/.cache n'est pas proposé : certaines
#: applications y rangent des téléchargements longs à refaire.
CACHES = (
    Cache("thumbnails", N_("Image thumbnails"), "thumbnails"),
    Cache("firefox", "Firefox", "mozilla/firefox", ("firefox", "firefox-esr")),
    Cache("chromium", "Chromium", "chromium", ("chromium",)),
    Cache("chrome", "Google Chrome", "google-chrome", ("chrome",)),
    Cache("brave", "Brave", "BraveSoftware", ("brave",)),
    Cache("edge", "Microsoft Edge", "microsoft-edge", ("msedge",)),
    Cache("shaders", N_("Graphics cache"), "mesa_shader_cache"),
    Cache("pip", "Python (pip)", "pip", ("pip", "pip3")),
    Cache("yarn", "Yarn", "yarn", ("yarn",)),
    Cache("go", "Go", "go-build", ("go",)),
)
SYSTEM = {
    "apt": (N_("Downloaded packages (apt)"), ["sudo", "apt", "clean"]),
    "orphans": (N_("Packages no longer needed"), ["sudo", "apt", "autoremove"]),
    "flatpak": (N_("Unused Flatpak runtimes"), ["flatpak", "uninstall", "--unused"]),
    "journal": (N_("System logs"), ["sudo", "journalctl", "--vacuum-size=200M"]),
}
JOURNAL_SIZE = re.compile(r"take up ([\d.]+)([KMGT]?)", re.IGNORECASE)


def size_of(root: Path) -> tuple[int, int]:
    """(octets sur le disque, fichiers). Les liens ne sont pas suivis."""
    total = count = 0
    stack = [str(root)]
    while stack and count < MAX_ENTRIES:
        try:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    try:
                        info = entry.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    if stat.S_ISDIR(info.st_mode):
                        stack.append(entry.path)
                    else:
                        total += info.st_blocks * 512
                        count += 1
        except OSError:
            continue
    return total, count


def empty(root: Path) -> int:
    """Vide un dossier sans le retirer. Renvoie le nombre d'éléments de premier niveau effacés."""
    removed = 0
    for entry in list(os.scandir(root)):
        try:
            if entry.is_dir(follow_symlinks=False):
                shutil.rmtree(entry.path)  # ne suit pas les liens
            else:
                os.unlink(entry.path)
            removed += 1
        except OSError:
            continue
    return removed


def running_programs(proc: Path = Path("/proc")) -> set[str]:
    names = set()
    for path in proc.glob("[0-9]*/comm"):
        try:
            names.add(path.read_text().strip())
        except OSError:
            continue
    return names


class CleanerModule(Module):
    proc = Path("/proc")  # remplaçable dans les tests

    @property
    def _root(self) -> Path:
        return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")

    @action()
    async def scan(self, _params: dict[str, Any]) -> dict[str, Any]:
        """Mesure seulement."""
        caches, programs = await asyncio.gather(asyncio.to_thread(self._measure), asyncio.to_thread(running_programs, self.proc))
        for cache in caches:
            cache["open"] = sorted(programs & set(cache.pop("programs")))
        return {"caches": caches, "system": await self._system(), "total": float(sum(c["size"] for c in caches))}

    @action()
    async def clean(self, params: dict[str, Any]) -> dict[str, Any]:
        """Vide un cache connu (``id``), après confirmation."""
        cache = next((c for c in CACHES if c.id == params.get("id")), None)
        if cache is None:
            raise ActionError(tr("Unknown cache"))
        if params.get("confirm") is not True:
            raise ActionError(tr("Confirmation required"))
        opened = await asyncio.to_thread(running_programs, self.proc) & set(cache.programs)
        if opened:
            raise ActionError(tr("Close {name} first", name=translated(cache.name)))
        target = self._path(cache)
        if target is None:
            raise ActionError(tr("Nothing to clean"))
        before, _ = await asyncio.to_thread(size_of, target)
        await asyncio.to_thread(empty, target)
        after, _ = await asyncio.to_thread(size_of, target)
        self.ctx.log.info("Cleaner: %s, %d bytes freed", cache.id, before - after)
        return {"freed": float(max(0, before - after)), **await self.scan({})}

    @action()
    def system(self, params: dict[str, Any]) -> dict[str, Any]:
        """Nettoyage qui demande des droits : ouvert dans un terminal, après confirmation."""
        entry = SYSTEM.get(str(params.get("id") or ""))
        if entry is None:
            raise ActionError(tr("Unknown cleanup"))
        if params.get("confirm") is not True:
            raise ActionError(tr("Confirmation required"))
        if not terminal.run(entry[1]):
            raise ActionError(tr("No terminal found. Command: {command}", command=" ".join(entry[1])))
        return {"started": True}

    # -- interne ------------------------------------------------------------------------------

    def _path(self, cache: Cache) -> Path | None:
        """Dossier réel du cache : jamais un lien, toujours sous le dossier des caches."""
        root = self._root
        target = root / cache.path
        try:
            if not target.is_dir() or target.resolve() != root.resolve() / cache.path:
                return None
            if target.stat().st_uid != os.getuid():
                return None
        except OSError:
            return None
        return target

    def _measure(self) -> list[dict[str, Any]]:
        found = []
        for cache in CACHES:
            target = self._path(cache)
            if target is None:
                continue
            size, files = size_of(target)
            if size >= 1_000_000:
                found.append({"id": cache.id, "name": translated(cache.name), "size": float(size), "files": files, "programs": cache.programs})
        return sorted(found, key=lambda entry: -entry["size"])

    async def _system(self) -> list[dict[str, Any]]:
        found = []

        def add(entry_id: str, size: float, detail: str = "") -> None:
            name, command = SYSTEM[entry_id]
            found.append({"id": entry_id, "name": translated(name), "size": float(size), "detail": detail, "command": " ".join(command)})

        if shutil.which("apt"):
            size, files = await asyncio.to_thread(size_of, Path("/var/cache/apt/archives"))
            if size > 1_000_000:
                add("apt", size, trn("{n} file|{n} files", files))
            orphans = [line for line in (await output("apt-get", "-s", "autoremove")).splitlines() if line.startswith("Remv ")]
            if orphans:
                add("orphans", 0, trn("{n} package|{n} packages", len(orphans)))
        if shutil.which("journalctl"):
            match = JOURNAL_SIZE.search(await output("journalctl", "--disk-usage"))
            if match:
                size = float(match[1]) * 1024 ** ("KMGT".find(match[2].upper()) + 1 if match[2] else 0)
                if size > 300 * 1024**2:
                    add("journal", size, tr("keeps the newest {size}", size=i18n.size(200_000_000)))
        if shutil.which("flatpak"):
            add("flatpak", 0, tr("the list is shown before removal"))
        return found
