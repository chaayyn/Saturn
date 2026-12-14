from __future__ import annotations

from typing import Any

from saturn.i18n import tr
from saturn.module import Module, action


class QuitAppsModule(Module):
    """Réglages seulement : lister et fermer les applis est le travail de l'extension GNOME."""

    async def start(self) -> None:
        self.on_language_changed()

    def on_language_changed(self) -> None:
        if str(self.ctx.env.family) != "gnome":
            self.ctx.set_notice(tr("GNOME only: elsewhere, the desktop does not give the list of open apps."))

    @action()
    def status(self, _params: dict[str, Any]) -> dict[str, Any]:
        return {"keep": list(self.ctx.setting("keep"))}

    def on_setting_changed(self, key: str, value: Any) -> None:
        self.ctx.emit("changed", {})
