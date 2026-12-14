"""Ce que l'îlot, le panneau rapide et la grille d'outils savent montrer.

Une seule liste, dans le démon : les interfaces l'affichent et exécutent ce
qu'elle dit. Un élément dont le module ne tourne pas n'existe nulle part.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from saturn.i18n import N_

#: Où un élément peut apparaître.
BUTTON, TILE, PANEL, TOOL = "button", "tile", "panel", "tool"


@dataclass(frozen=True)
class Item:
    id: str
    #: En anglais, marqué N_ : traduit là où il est montré (``tr(item.label)``).
    label: str
    icon: str
    #: page (de l'îlot), open (fenêtre), call (action d'un module), quick (raccourci
    #: rapide), awake (bascule), mute (bascule), settings (page des Réglages).
    kind: str
    target: str
    places: frozenset[str]
    #: Au moins un de ces modules doit tourner (aucun : toujours là).
    modules: tuple[str, ...] = ()
    #: Clé du raccourci (voir saturn.shortcuts) ; la combinaison affichée suit les Réglages.
    shortcut: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def _item(id_: str, label: str, icon: str, kind: str, target: str, places: str, *modules: str, key: str = "") -> Item:
    return Item(id_, label, icon, kind, target, frozenset(places.split()), modules, key)


CATALOG: tuple[Item, ...] = (
    _item("command", N_("Command bar"), "command", "open", "command", "button tile panel tool", "command_bar",
          key="command-bar"),
    _item("panel", N_("Quick panel"), "grid", "page", "panel", "button"),
    _item("home", N_("Controls"), "sliders", "page", "home", "panel"),
    _item("media", N_("Now playing"), "music", "page", "media", "button tile panel", "media"),
    _item("clipboard", N_("Clipboard"), "copy", "page", "clipboard", "button tile panel tool", "clipboard",
          key="clipboard-history"),
    _item("system", N_("System"), "gauge", "page", "system", "button tile panel", "monitor"),
    _item("tools", N_("Tools"), "wand", "page", "tools", "button tile panel"),
    _item("awake", N_("Stay awake"), "coffee", "awake", "", "button tile panel tool", "keep_awake"),
    _item("volume", N_("Mute sound"), "volume", "mute", "", "button tile panel tool", "audio"),
    _item("mixer", N_("Mixer"), "mixer", "page", "mixer", "button tile panel", "audio"),
    _item("next_output", N_("Next output"), "speaker", "call", "audio.next_output", "button tile panel tool", "audio",
          key="next-output"),
    _item("timer", N_("Timer"), "timer", "page", "timer", "button tile panel tool", "timer"),
    _item("calendar", N_("Calendar"), "calendar", "page", "calendar", "button tile panel", "calendar"),
    _item("agents", N_("AI agents"), "agents", "page", "agents", "button tile panel", "agents"),
    _item("camera", N_("Mirror"), "camera", "page", "camera", "button tile panel tool", "camera"),
    _item("network", N_("Network"), "network", "page", "network", "button tile panel", "network"),
    _item("sensors", N_("Temperatures"), "thermometer", "page", "sensors", "button tile panel", "sensors"),
    _item("pipette", N_("Color picker"), "pipette", "call", "color_picker.pick", "button tile panel tool", "color_picker",
          key="color-picker"),
    _item("capture_area", N_("Capture an area"), "crop", "call", "capture.area", "button tile panel tool", "capture", key="capture-area"),
    _item("capture_window", N_("Capture the window"), "app-window", "call", "capture.window", "button tile panel tool", "capture"),
    _item("capture_screen", N_("Capture the screen"), "display", "call", "capture.screen", "button tile panel tool", "capture"),
    _item("record_screen", N_("Record the screen"), "video", "call", "recorder.toggle", "button tile panel tool", "recorder",
          key="record-screen"),
    _item("record_area", N_("Record an area"), "video", "call", "recorder.area", "panel tool", "recorder"),
    _item("media_tools", N_("Media tools"), "sliders", "open", "media", "panel tool", "media_tools"),
    _item("capture_edit", N_("Annotate the capture"), "wand", "call", "capture.edit", "panel tool", "capture"),
    _item("capture_text", N_("Copy the text"), "scan-text", "call", "capture.text", "button tile panel tool", "capture", key="capture-text"),
    _item("cleaning", N_("Cleaning"), "sparkles", "call", "cleaning.start", "button tile panel tool", "cleaning"),
    _item("save_image", N_("Copied image as PNG"), "download", "call", "paste_plain.save_image", "button panel tool",
          "paste_plain", key="paste-image"),
    _item("notes", N_("Notepad"), "note", "open", "scratchpad", "button tile panel tool", "scratchpad",
          key="scratchpad"),
    _item("shelf", N_("Shelf"), "shelf", "open", "shelf", "button tile panel tool", "shelf", key="shelf"),
    _item("paste_plain", N_("Paste plain"), "paste-text", "call", "paste_plain.paste", "button tile panel tool",
          "paste_plain", key="paste-plain"),
    _item("clear", N_("Clear the clipboard"), "timer-off", "call", "clipboard_clear.clear", "button tile panel tool",
          "clipboard_clear"),
    _item("dark_theme", N_("Dark theme"), "contrast", "quick", "dark_theme", "button tile panel tool", "quick_actions"),
    _item("dnd", N_("Do not disturb"), "bell-off", "quick", "dnd", "button tile panel tool", "quick_actions"),
    _item("night_light", N_("Night light"), "night", "quick", "night_light", "button tile panel tool",
          "quick_actions"),
    _item("mic_mute", N_("Mute the microphone"), "mic-off", "quick", "mic_mute", "button tile panel tool", "quick_actions"),
    _item("lock", N_("Lock"), "lock", "quick", "lock", "button tile panel tool", "quick_actions"),
    # Sous GNOME seulement : les autres interfaces ne connaissent ni cette page ni ce sélecteur.
    _item("windows", N_("Layout"), "layout", "page", "windows", "button tile panel", "windows"),
    _item("quit_apps", N_("Quit apps"), "power", "page", "quit", "button tile panel", "quit_apps"),
    _item("switcher", N_("Windows"), "layout-grid", "open", "switcher", "button tile panel tool", "windows", key="window-switcher"),
    _item("apps", N_("Applications"), "package", "settings", "apps", "button tile panel tool", "apps"),
    _item("cleaner", N_("Cleaner"), "brush-cleaning", "settings", "cleaner", "button tile panel tool", "cleaner"),
    _item("ports", N_("Listening ports"), "plug", "settings", "ports", "button tile panel tool", "ports"),
    _item("settings", N_("Settings"), "settings", "open", "settings", "button tile"),
)
#: L'extension seule sait le faire.
GNOME_ONLY = {"windows", "switcher", "quit_apps"}
BY_ID = {item.id: item for item in CATALOG}

#: Zones de la disposition : (ce qu'elles acceptent, nombre maximal).
ZONES = {"left": (BUTTON, 4), "right": (BUTTON, 4), "bottom": (BUTTON, 6), "tiles": (TILE, 5)}
SLIDERS = ("volume", "display", "keyboard")


def clean_zone(zone: str, ids: list[str]) -> list[str]:
    """Ne garde que des éléments connus, permis dans cette zone, sans doublon ni surnombre."""
    place, limit = ZONES[zone]
    known = [i for i in dict.fromkeys(ids) if i in BY_ID and place in BY_ID[i].places]
    return known[:limit]
