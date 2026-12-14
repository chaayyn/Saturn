"""Profils de départ, export et import des réglages.

Un profil choisit les fonctions actives parmi celles qui sont actives par défaut. Les fonctions
qui changent un comportement habituel (désactivées par défaut) ne sont jamais touchées par un
profil : elles restent comme l'utilisateur les a laissées.

L'export est un fichier JSON lisible, à garder dans ses dotfiles : l'état de chaque fonction et
les seuls réglages modifiés. L'import est d'abord simulé (``apply=False``) pour montrer ce qui
changera, puis appliqué.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from saturn.errors import InvalidSettingError, SaturnError
from saturn.i18n import N_, tr, translated

if TYPE_CHECKING:
    from saturn.manager import ModuleManager

FORMAT = "saturn-settings"
VERSION = 1
#: Garde-fou : un fichier de réglages n'a aucune raison d'être plus gros.
MAX_BYTES = 1_000_000

_BASE = ("island", "menubar", "command_bar", "monitor", "audio", "media", "brightness", "quick_actions",
         "keep_awake", "timer", "calendar")


@dataclass(frozen=True)
class Preset:
    id: str
    name: str
    description: str
    modules: frozenset[str]


PRESETS = (
    Preset("essential", N_("Essentials"), N_("The menu, the island, sound, display and the command bar. The rest is off."),
           frozenset(_BASE)),
    Preset("developer", N_("Development"),
           N_("Essentials, plus AI agents, ports, notes, snippets, plain text paste, windows and capture."),
           frozenset(_BASE + ("agents", "ports", "network", "sensors", "scratchpad", "snippets", "paste_plain",
                              "clean_url", "windows", "quit_apps", "shelf", "capture"))),
    Preset("creative", N_("Creative"),
           N_("Essentials, plus capture and its editor, screen recording, media tools, the color picker, "
              "the camera mirror and the shelf."),
           frozenset(_BASE + ("capture", "recorder", "media_tools", "color_picker", "camera", "shelf", "windows"))),
    Preset("everything", N_("Everything"), N_("Every feature that is on by default."), frozenset()),
)


class ProfileError(SaturnError):
    dbus_name = "org.saturn.Error.InvalidArgs"


def presets(manager: ModuleManager) -> list[dict[str, Any]]:
    return [{"id": p.id, "name": translated(p.name), "description": translated(p.description),
             "modules": sorted(_preset_modules(manager, p))} for p in PRESETS]


def _preset_modules(manager: ModuleManager, preset: Preset) -> set[str]:
    usual = {mid for mid, info in manager.registry.infos.items() if info.default_enabled}
    return usual if not preset.modules else usual & preset.modules


async def apply_preset(manager: ModuleManager, preset_id: str, *, apply: bool) -> dict[str, Any]:
    preset = next((p for p in PRESETS if p.id == preset_id), None)
    if preset is None:
        raise ProfileError(tr("Unknown preset: {preset}", preset=preset_id))
    wanted = _preset_modules(manager, preset)
    target = {mid: mid in wanted for mid, info in manager.registry.infos.items() if info.default_enabled}
    return await _switch(manager, target, {}, [], apply=apply)


# -- export / import -------------------------------------------------------------------------


def export_settings(manager: ModuleManager) -> str:
    modules: dict[str, Any] = {}
    for module_id, info in sorted(manager.registry.infos.items()):
        entry: dict[str, Any] = {"enabled": manager.is_enabled(module_id)}
        stored = manager.config.module_settings(module_id)
        values = manager.settings(module_id)
        custom = {s.key: values[s.key] for s in info.settings if s.key in stored}
        if custom:
            entry["settings"] = custom
        modules[module_id] = entry
    return json.dumps({"format": FORMAT, "version": VERSION, "modules": modules}, indent=2, ensure_ascii=False,
                      sort_keys=True) + "\n"


def _parse(text: str) -> dict[str, Any]:
    if len(text.encode("utf-8", "replace")) > MAX_BYTES:
        raise ProfileError(tr("File too large for settings"))
    try:
        raw = json.loads(text)
    except ValueError as exc:
        raise ProfileError(tr("This file is not valid JSON")) from exc
    if not isinstance(raw, dict) or raw.get("format") != FORMAT or not isinstance(raw.get("modules"), dict):
        raise ProfileError(tr("This file is not a Saturn settings export"))
    if not isinstance(raw.get("version"), int) or raw["version"] > VERSION:
        raise ProfileError(tr("Exported by a newer version of Saturn"))
    return raw["modules"]


async def import_settings(manager: ModuleManager, text: str, *, apply: bool) -> dict[str, Any]:
    modules = _parse(text)
    target: dict[str, bool] = {}
    values: dict[tuple[str, str], Any] = {}
    skipped: list[str] = []
    for module_id, entry in modules.items():
        info = manager.registry.infos.get(module_id) if isinstance(module_id, str) else None
        if info is None or not isinstance(entry, dict):
            skipped.append(tr("{module}: unknown feature", module=module_id))
            continue
        if isinstance(entry.get("enabled"), bool):
            target[module_id] = entry["enabled"]
        settings = entry.get("settings", {})
        if not isinstance(settings, dict):
            skipped.append(tr("{module}: unreadable settings", module=translated(info.name)))
            continue
        for key, value in settings.items():
            setting = next((s for s in info.settings if s.key == key), None)
            if setting is None:
                skipped.append(tr("{module}: unknown setting “{key}”", module=translated(info.name), key=key))
                continue
            try:
                checked = setting.validate(value)
            except InvalidSettingError:
                skipped.append(tr("{module}: value refused for “{setting}”", module=translated(info.name),
                                   setting=translated(setting.label)))
                continue
            if manager.settings(module_id)[key] != checked:
                values[(module_id, key)] = checked
    return await _switch(manager, target, values, skipped, apply=apply)


async def _switch(manager: ModuleManager, target: dict[str, bool], values: dict[tuple[str, str], Any],
                  skipped: list[str], *, apply: bool) -> dict[str, Any]:
    enable, disable = [], []
    for module_id, enabled in sorted(target.items()):
        if enabled == manager.is_enabled(module_id):
            continue
        state = manager.state(module_id)
        if enabled and state.missing:
            skipped.append(tr("{module}: missing {missing}", module=translated(state.info.name),
                               missing=", ".join(state.missing)))
            continue
        (enable if enabled else disable).append(module_id)
    if apply:
        for (module_id, key), value in values.items():
            manager.set_setting(module_id, key, value)
        for module_id in disable:
            await manager.set_enabled(module_id, False)
        for module_id in enable:
            await manager.set_enabled(module_id, True)
    name = lambda mid: translated(manager.registry.info(mid).name)  # noqa: E731
    return {"enable": [name(m) for m in enable], "disable": [name(m) for m in disable],
            "settings": len(values), "skipped": skipped, "applied": apply,
            "changes": len(enable) + len(disable) + len(values)}
