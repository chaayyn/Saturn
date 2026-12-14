from saturn.i18n import N_
from saturn.module import Category, ModuleInfo, Requirement
from saturn.settings import Setting, SettingType

_WL = {"sessions": ("wayland",), "families": ("kde", "wlroots", "other")}

MANIFEST = ModuleInfo(
    id="clipboard_clear",
    name=N_("Auto clear"),
    description=N_("Clears the clipboard after a delay, on lock and on sleep. "
    "The history is kept."),
    category=Category.CLIPBOARD,
    entrypoint=".module:ClipboardClearModule",
    default_enabled=False,
    icon="timer-off",
    requirements=(
        Requirement.binary("wl-paste", "wl-clipboard", **_WL),
        Requirement.binary("wl-copy", "wl-clipboard", **_WL),
    ),
    settings=(
        Setting(
            "delay",
            SettingType.INT,
            60,
            N_("Clear after (seconds)"),
            N_("Counted from the last copy. 0 = never."),
            minimum=0,
            maximum=86400,
        ),
        Setting("on_lock", SettingType.BOOL, True, N_("Clear on lock")),
        Setting("on_sleep", SettingType.BOOL, True, N_("Clear on sleep")),
    ),
)
