from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="timer",
    name=N_("Timer"),
    description=N_("Timer and stopwatch, with a notification at the end."),
    category=Category.TOOLS,
    entrypoint=".module:TimerModule",
    default_enabled=True,
    icon="timer",
    settings=(
        Setting("sound", SettingType.BOOL, True, N_("Sound at the end"), N_("Requested from the desktop with the notification.")),
        Setting(
            "presets",
            SettingType.STRING_LIST,
            ["1", "5", "10", "25", "45", "60"],
            N_("Suggested durations"),
            N_("In minutes."),
        ),
    ),
)
