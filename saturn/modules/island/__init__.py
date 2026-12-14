from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType


def _zone(key: str, label: str, *default: str) -> Setting:
    return Setting(key, SettingType.STRING_LIST, list(default), label, hidden=True)


MANIFEST = ModuleInfo(
    id="island",
    name=N_("Island"),
    description=N_("Your music, controls and everyday tools, together at the top of the screen. "
                   "Optional: without it, everything stays in the menu."),
    category=Category.ESSENTIAL,
    entrypoint=".module:IslandModule",
    default_enabled=True,
    icon="island",
    settings=(
        _zone("left", N_("Left"), "panel", "media", "agents"),
        _zone("right", N_("Right"), "system", "tools", "clipboard"),
        _zone("bottom", N_("Below"), "settings", "awake"),
        _zone("tiles", N_("Tiles"), "mixer", "awake", "timer", "calendar"),
        Setting("scale", SettingType.INT, 100, N_("Size"), N_("In percent. Also with the preview's handle."),
                minimum=80, maximum=140),
        Setting(
            "trigger",
            SettingType.CHOICE,
            "hover",
            N_("Opening"),
            N_("From the tab at the top of the screen, or only with Super + Shift + I."),
            choices=("hover", "click", "shortcut"),
            choice_labels=(N_("On hover"), N_("On click"), N_("Shortcut only")),
        ),
        Setting("sliders", SettingType.BOOL, True, N_("Volume and brightness sliders")),
        Setting("media", SettingType.BOOL, True, N_("Media card")),
    ),
)
