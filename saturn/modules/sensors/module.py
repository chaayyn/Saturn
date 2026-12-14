from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from saturn.i18n import tr
from saturn.module import Module, action
from saturn.modules.sensors import readings


class SensorsModule(Module):
    root = Path("/")  # remplaçable dans les tests

    async def start(self) -> None:
        self._none = not await asyncio.to_thread(readings.temperatures, self.root)
        self.on_language_changed()

    def on_language_changed(self) -> None:
        if self._none:
            self.ctx.set_notice(tr("This machine reports no temperature."))

    @action()
    async def status(self, _params: dict[str, Any]) -> dict[str, Any]:
        # Lire un capteur peut réveiller un périphérique et prendre quelques millisecondes.
        temperatures = await asyncio.to_thread(readings.temperatures, self.root)
        return {"temperatures": temperatures, "fans": await asyncio.to_thread(readings.fans, self.root)}
