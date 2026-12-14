from __future__ import annotations

import asyncio
from typing import Any

from saturn import paths
from saturn.desktop import Desktop
from saturn.i18n import N_, tr, translated
from saturn.managed import ManagedSettings
from saturn.module import Module, action
from saturn.modules.mouse.backends import GnomeMouse, HyprlandMouse, NoMouse, SwayMouse

LABELS = {"natural_scroll": N_("scroll direction"), "accel_profile": N_("acceleration"), "speed": N_("speed"),
          "middle_emulation": N_("middle click with left + right"), "middle_paste": N_("paste with middle click"),
          "scroll_button": N_("scrolling while holding a button")}
ELSEWHERE = N_("On this desktop, Saturn can't set up the mouse: use the desktop's settings "
               "(on KDE, System Settings › Mouse).")


class MouseModule(Module):
    async def start(self) -> None:
        desktop = self.ctx.env.desktop
        if str(self.ctx.env.family) == "gnome":
            backend: Any = GnomeMouse()
        elif desktop is Desktop.SWAY:
            backend = SwayMouse()
        elif desktop is Desktop.HYPRLAND:
            backend = HyprlandMouse()
        else:
            backend = NoMouse()
        self._managed = ManagedSettings(paths.state_dir() / "mouse-settings.json", backend)
        self._unsupported: list[str] = []
        self._lock = asyncio.Lock()
        self._tasks: set[asyncio.Task[None]] = set()
        await self._sync()

    async def stop(self) -> None:
        # Arrêt de Saturn ou de la fonction : chaque réglage reprend sa valeur d'origine.
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
        async with self._lock:
            await self._managed.restore()

    def _wanted(self) -> dict[str, Any]:
        s = self.ctx.settings
        tri = {"on": True, "off": False}
        return {
            "natural_scroll": {"natural": True, "classic": False}.get(s["scroll"]),
            "accel_profile": None if s["accel"] == "system" else s["accel"],
            "speed": None if s["speed"] == "system" else int(s["speed"]) / 100,
            "middle_emulation": tri.get(s["middle_emulation"]),
            "middle_paste": tri.get(s["middle_paste"]),
            "scroll_button": None if s["scroll_button"] == "system" else
            (0 if s["scroll_button"] == "off" else int(s["scroll_button"])),
        }

    async def _sync(self) -> None:
        async with self._lock:
            self._unsupported = await self._managed.apply(self._wanted())
        self._notice()

    def _notice(self) -> None:
        lines = []
        if not self._managed.backend.names():
            lines.append(translated(ELSEWHERE))
        elif self._unsupported:
            lines.append(tr("Can't be set on this desktop: {settings}.",
                            settings=", ".join(translated(LABELS[n]) for n in self._unsupported)))
        self.ctx.set_notice("\n".join(lines))

    def on_language_changed(self) -> None:
        self._notice()

    def on_setting_changed(self, key: str, value: Any) -> None:
        task = asyncio.get_running_loop().create_task(self._sync())
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    @action()
    async def status(self, _params: dict[str, Any]) -> dict[str, Any]:
        return {"changed": self._managed.changed(), "supported": sorted(self._managed.backend.names()),
                "unsupported": list(self._unsupported)}
