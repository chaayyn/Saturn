"""Raccourcis clavier de Saturn : la table, leur écriture et les conflits.

Chaque raccourci est un réglage (type ``shortcut``) du module qu'il commande : il paraît dans la page
du module, se sauve avec les autres réglages et part avec les profils exportés. Sous GNOME,
l'extension recopie la valeur dans sa clé GSettings (même nom que ``gkey``) et GNOME la prend en
compte tout de suite. Ailleurs, Saturn ne peut pas poser de raccourci global : il donne la commande
à lier dans les réglages clavier du bureau.

Les combinaisons s'écrivent comme dans GNOME (``<Super><Shift>r``) ; une chaîne vide = aucun.
"""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from saturn.i18n import N_, tr, translated

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Shortcut:
    gkey: str  # clé du schéma GSettings de l'extension
    module: str
    key: str  # réglage du module
    label: str
    default: str
    command: str = ""  # à lier ailleurs que sous GNOME ; vide = GNOME seulement


def _windows(*rows: tuple[str, str, str]) -> tuple[Shortcut, ...]:
    return tuple(Shortcut(f"window-{name}", "windows", f"shortcut_{name.replace('-', '_')}", label, default)
                 for name, label, default in rows)


SHORTCUTS: tuple[Shortcut, ...] = (
    Shortcut("island", "island", "shortcut", N_("Open or close the island"), "<Super><Shift>i", "saturn --island"),
    Shortcut("command-bar", "command_bar", "shortcut", N_("Open the command bar"), "<Super><Shift>k",
             "saturn --command"),
    Shortcut("clipboard-history", "clipboard", "shortcut", N_("Open the history"), "<Super><Shift>v", "saturn --clipboard"),
    Shortcut("paste-plain", "paste_plain", "shortcut", N_("Paste as plain text"), "<Super><Alt>v", "saturn --paste-plain"),
    Shortcut("paste-image", "paste_plain", "shortcut_image", N_("Save the copied image"), "<Super><Alt>i",
             "saturn --call paste_plain.save_image"),
    Shortcut("scratchpad", "scratchpad", "shortcut", N_("Open the scratchpad"), "<Super><Shift>n", "saturn --scratchpad"),
    Shortcut("shelf", "shelf", "shortcut", N_("Open the shelf"), "<Super><Shift>f", "saturn --open shelf"),
    Shortcut("color-picker", "color_picker", "shortcut", N_("Pick a color"), "<Super><Shift>c", "saturn --pick"),
    Shortcut("capture-area", "capture", "shortcut_area", N_("Capture an area"), "<Super><Shift>s",
             "saturn --call capture.area"),
    Shortcut("capture-window", "capture", "shortcut_window", N_("Capture a window"), "", "saturn --call capture.window"),
    Shortcut("capture-screen", "capture", "shortcut_screen", N_("Capture the whole screen"), "", "saturn --call capture.screen"),
    Shortcut("capture-text", "capture", "shortcut_text", N_("Copy text on screen"), "<Super><Shift>t",
             "saturn --call capture.text"),
    Shortcut("record-screen", "recorder", "shortcut", N_("Record the screen, or stop"), "<Super><Shift>r",
             "saturn --call recorder.toggle"),
    Shortcut("record-area", "recorder", "shortcut_area", N_("Record an area"), "", "saturn --call recorder.area"),
    Shortcut("next-output", "audio", "shortcut_next_output", N_("Next audio output"), "<Super><Shift>o",
             "saturn --call audio.next_output"),
    Shortcut("keep-awake", "keep_awake", "shortcut", N_("Keep awake, or stop"), "", "saturn --call keep_awake.toggle"),
    Shortcut("cleaning", "cleaning", "shortcut", N_("Start cleaning mode"), "", "saturn --clean"),
    Shortcut("radial", "radial", "shortcut", N_("Open the radial menu"), "<Super><Shift>a"),
    Shortcut("window-switcher", "windows", "shortcut_switcher", N_("Window switcher"), "<Super><Shift>w"),
    *_windows(
        ("left", N_("Left half"), "<Control><Super>Left"),
        ("right", N_("Right half"), "<Control><Super>Right"),
        ("maximize", N_("Maximize"), "<Control><Super>Up"),
        ("center", N_("Center"), "<Control><Super>Down"),
        ("top-left", N_("Top left quarter"), "<Control><Super>u"),
        ("top-right", N_("Top right quarter"), "<Control><Super>i"),
        ("bottom-left", N_("Bottom left quarter"), "<Control><Super>j"),
        ("bottom-right", N_("Bottom right quarter"), "<Control><Super>k"),
        ("third-left", N_("Left third"), "<Control><Super>e"),
        ("third-center", N_("Center third"), "<Control><Super>r"),
        ("third-right", N_("Right third"), "<Control><Super>t"),
        ("restore", N_("Restore the window"), "<Control><Super>BackSpace"),
        ("next-monitor", N_("Next display"), "<Control><Super>n"),
    ),
)


def for_module(module_id: str) -> list[Shortcut]:
    return [s for s in SHORTCUTS if s.module == module_id]


def find(module_id: str, key: str) -> Shortcut | None:
    return next((s for s in SHORTCUTS if s.module == module_id and s.key == key), None)


@cache
def _action_shortcut() -> type:
    from saturn.settings import Setting  # noqa: PLC0415 - évite une importation circulaire

    class ActionShortcut(Setting):
        """One of several shortcuts of a module: "Shortcut: capture an area", in the current language."""

        def describe(self) -> dict:
            info = super().describe()
            action = translated(self.label)
            info["label"] = tr("Shortcut: {action}", action=action[:1].lower() + action[1:])
            return info

    return ActionShortcut


def settings_for(module_id: str) -> tuple:
    """Les réglages ``shortcut`` d'un module, à ajouter à son manifeste."""
    from saturn.settings import Setting, SettingType  # noqa: PLC0415 - évite une importation circulaire

    ActionShortcut = _action_shortcut()  # noqa: N806
    rows = for_module(module_id)
    if len(rows) == 1:
        return tuple(Setting(s.key, SettingType.SHORTCUT, s.default, N_("Shortcut"), s.label) for s in rows)
    return tuple(ActionShortcut(s.key, SettingType.SHORTCUT, s.default, s.label) for s in rows)


# -- écriture ------------------------------------------------------------------------------------------

ACCELERATOR = re.compile(r"(?:<[A-Za-z0-9_]+>)*[A-Za-z0-9_]+")
_ALIASES = {"primary": "control", "ctrl": "control", "ctl": "control", "mod1": "alt", "mod4": "super",
            "meta": "super", "hyper": "super"}
_MOD_ORDER = ("control", "super", "alt", "shift")
_MOD_LABELS = {"control": "Ctrl", "super": "Super", "alt": "Alt", "shift": N_("Shift")}
_KEY_LABELS = {
    "left": "←", "right": "→", "up": "↑", "down": "↓", "backspace": N_("Backspace"), "return": N_("Enter"),
    "space": N_("Space"), "tab": "Tab", "escape": N_("Esc"), "delete": N_("Del"), "insert": N_("Ins"),
    "home": N_("Home"), "end": N_("End"), "page_up": N_("Page Up"), "page_down": N_("Page Down"),
    "print": N_("Print Screen"),
    "minus": "-", "equal": "=", "comma": ",", "period": ".", "slash": "/", "semicolon": ";",
    "apostrophe": "'", "bracketleft": "[", "bracketright": "]", "backslash": "\\", "grave": "`",
}
#: Sans touche de modification, seules ces touches peuvent servir de raccourci.
_ALONE = re.compile(r"f\d{1,2}|print|pause|scroll_lock")


def is_valid(accel: str) -> bool:
    return accel == "" or (len(accel) <= 64 and ACCELERATOR.fullmatch(accel) is not None)


def parse(accel: str) -> tuple[frozenset[str], str] | None:
    """``(modificateurs, touche)`` en minuscules, alias ramenés ; ``None`` si vide ou mal écrit."""
    if not accel or not is_valid(accel):
        return None
    mods = re.findall(r"<([A-Za-z0-9_]+)>", accel)
    key = accel[accel.rfind(">") + 1:].lower()
    return frozenset(_ALIASES.get(m.lower(), m.lower()) for m in mods), key


def same(a: str, b: str) -> bool:
    left, right = parse(a), parse(b)
    return left is not None and left == right


def usable(accel: str) -> bool:
    """Une lettre seule ou Maj+lettre volerait la frappe à toutes les applis."""
    parsed = parse(accel)
    if parsed is None:
        return accel == ""
    mods, key = parsed
    return bool(mods - {"shift"}) or _ALONE.fullmatch(key) is not None


def display(accel: str) -> str:
    """« Super + Maj + R » ; vide si aucun."""
    parsed = parse(accel)
    if parsed is None:
        return ""
    mods, key = parsed
    names = [translated(_MOD_LABELS.get(m, m.capitalize())) for m in _MOD_ORDER if m in mods]
    names += sorted(m.capitalize() for m in mods if m not in _MOD_LABELS)
    names.append(translated(_KEY_LABELS.get(key, key.upper() if len(key) == 1 else key.replace("_", " ").title())))
    return " + ".join(names)


# -- touches Qt -> nom GNOME ------------------------------------------------------------------------------

_QT_SHIFT, _QT_CONTROL, _QT_ALT, _QT_META = 0x02000000, 0x04000000, 0x08000000, 0x10000000
_QT_KEYS = {
    0x01000001: "Tab", 0x01000003: "BackSpace", 0x01000004: "Return", 0x01000005: "Return", 0x01000006: "Insert",
    0x01000007: "Delete", 0x01000008: "Pause", 0x01000009: "Print", 0x01000010: "Home", 0x01000011: "End",
    0x01000012: "Left", 0x01000013: "Up", 0x01000014: "Right", 0x01000015: "Down", 0x01000016: "Page_Up",
    0x01000017: "Page_Down", 0x01000026: "Scroll_Lock", 0x20: "space", 0x2D: "minus", 0x3D: "equal", 0x2C: "comma",
    0x2E: "period", 0x2F: "slash", 0x3B: "semicolon", 0x27: "apostrophe", 0x5B: "bracketleft",
    0x5D: "bracketright", 0x5C: "backslash", 0x60: "grave",
}
#: Touches de modification seules : on attend la suite.
_QT_MODIFIER_KEYS = {0x01000020, 0x01000021, 0x01000022, 0x01000023, 0x01000053, 0x01000054, 0x01001103}


def from_qt(key: int, modifiers: int) -> str | None:
    """Combinaison GNOME pour une touche Qt ; ``None`` = touche de modification seule (attendre),
    ``""`` = touche que Saturn ne sait pas nommer."""
    if key in _QT_MODIFIER_KEYS:
        return None
    if 0x41 <= key <= 0x5A or 0x30 <= key <= 0x39:
        name = chr(key).lower()
    elif 0x01000030 <= key <= 0x0100003B + 12:
        name = f"F{key - 0x01000030 + 1}"
    else:
        name = _QT_KEYS.get(key, "")
    if not name:
        return ""
    mods = ""
    for flag, text in ((_QT_CONTROL, "<Control>"), (_QT_META, "<Super>"), (_QT_ALT, "<Alt>"), (_QT_SHIFT, "<Shift>")):
        if modifiers & flag:
            mods += text
    return mods + name


# -- conflits ------------------------------------------------------------------------------------------------

#: Schémas de GNOME qui tiennent des raccourcis (lus seulement).
GNOME_SCHEMAS = (
    "org.gnome.desktop.wm.keybindings", "org.gnome.shell.keybindings", "org.gnome.mutter.keybindings",
    "org.gnome.mutter.wayland.keybindings", "org.gnome.settings-daemon.plugins.media-keys",
)
CUSTOM_SCHEMA = "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding"
OWN_SCHEMA = "org.gnome.shell.extensions.saturn"


@dataclass(frozen=True)
class Binding:
    accel: str
    owner: str  # « GNOME : Changer d'espace de travail » ou « Extension Dash to Dock »


def _values(settings, key: str) -> list[str]:
    value = settings.get_value(key)
    kind = value.get_type_string()
    if kind == "as":
        return [v for v in value.unpack() if isinstance(v, str)]
    if kind == "s":
        return [value.unpack()]
    return []


def _from_schema(source, schema_id: str, owner, path: str | None = None) -> Iterator[Binding]:
    from gi.repository import Gio  # noqa: PLC0415

    schema = source.lookup(schema_id, True) if source else None
    if schema is None:
        return
    settings = Gio.Settings.new_full(schema, None, path)
    for key in schema.list_keys():
        for accel in _values(settings, key):
            parsed = parse(accel)
            if parsed is not None and parsed[0]:
                yield Binding(accel, owner(schema.get_key(key), settings))


def system_bindings(extension_dirs: Iterable[Path] | None = None) -> list[Binding]:
    """Raccourcis de GNOME et des autres extensions actives, lus dans GSettings (sans rien écrire)."""
    from gi.repository import Gio  # noqa: PLC0415

    found: list[Binding] = []
    source = Gio.SettingsSchemaSource.get_default()
    try:
        for schema_id in GNOME_SCHEMAS:
            found += _from_schema(source, schema_id, lambda key, _s: tr("GNOME: {action}", action=key.get_summary() or key.get_name()))
        media = source.lookup("org.gnome.settings-daemon.plugins.media-keys", True) if source else None
        if media is not None and media.has_key("custom-keybindings"):
            for path in Gio.Settings.new("org.gnome.settings-daemon.plugins.media-keys").get_strv("custom-keybindings"):
                custom = source.lookup(CUSTOM_SCHEMA, True)
                if custom is None:
                    break
                settings = Gio.Settings.new_full(custom, None, path)
                accel = settings.get_string("binding")
                if parse(accel) is not None:
                    found.append(Binding(accel, tr("Custom shortcut: {name}", name=settings.get_string("name"))))
        found += _extension_bindings(source, extension_dirs)
    except Exception:  # noqa: BLE001 - un schéma mal formé ne doit pas casser les Réglages
        log.exception("Lecture des raccourcis du système")
    return found


def _extension_bindings(source, extension_dirs: Iterable[Path] | None) -> list[Binding]:
    from gi.repository import Gio, GLib  # noqa: PLC0415

    shell = source.lookup("org.gnome.shell", True) if source else None
    enabled = set(Gio.Settings.new("org.gnome.shell").get_strv("enabled-extensions")) if shell else set()
    if extension_dirs is None:
        extension_dirs = [Path(GLib.get_user_data_dir()) / "gnome-shell/extensions",
                          *(Path(d) / "gnome-shell/extensions" for d in GLib.get_system_data_dirs())]
    found: list[Binding] = []
    seen: set[str] = set()
    for root in extension_dirs:
        for folder in sorted(root.glob("*")) if root.is_dir() else ():
            if folder.name not in enabled or folder.name in seen or folder.name.startswith("saturn@"):
                continue
            seen.add(folder.name)
            try:
                name = json.loads((folder / "metadata.json").read_text()).get("name", folder.name)
            except (OSError, ValueError):
                name = folder.name
            schemas = folder / "schemas"
            local = None
            if (schemas / "gschemas.compiled").is_file():
                try:
                    local = Gio.SettingsSchemaSource.new_from_directory(str(schemas), source, False)
                except Exception:  # noqa: BLE001
                    local = None
            ids = local.list_schemas(False)[0] if local is not None else []
            for schema_id in ids:
                if schema_id != OWN_SCHEMA:
                    found += _from_schema(local, schema_id, lambda _k, _s, n=name: tr("{name} extension", name=n))
    return found


def conflicts(values: dict[tuple[str, str], str], system: Iterable[Binding] = ()) -> dict[tuple[str, str], list[str]]:
    """Pour chaque raccourci de Saturn : qui d'autre utilise la même combinaison."""
    system = list(system)
    found: dict[tuple[str, str], list[str]] = {}
    for shortcut in SHORTCUTS:
        mine = values.get((shortcut.module, shortcut.key), shortcut.default)
        if not mine:
            continue
        who = [tr("Saturn: {action}", action=translated(other.label)) for other in SHORTCUTS
               if other is not shortcut and same(mine, values.get((other.module, other.key), other.default))]
        who += sorted({b.owner for b in system if same(mine, b.accel)})
        if who:
            found[(shortcut.module, shortcut.key)] = who
    return found
