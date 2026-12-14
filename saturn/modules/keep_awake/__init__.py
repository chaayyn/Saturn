from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="keep_awake",
    name=N_("Keep awake"),
    description=N_("Prevents sleep for a chosen time or until you turn it off."),
    category=Category.ENERGY,
    entrypoint=".module:KeepAwakeModule",
    default_enabled=True,
    icon="moon",
    settings=(
        Setting(
            "default_duration",
            SettingType.INT,
            0,
            N_("Default duration"),
            N_("In minutes, when turned on without choosing a duration. 0 = until turned off."),
            minimum=0,
            maximum=1440,
        ),
        Setting(
            "keep_display_on",
            SettingType.BOOL,
            True,
            N_("Keep the screen on"),
            N_("Otherwise only sleep is prevented: the screen can still turn off and lock."),
        ),
        Setting(
            "prevent_lid_sleep",
            SettingType.BOOL,
            False,
            N_("Ignore closing the lid"),
            N_("Closing a laptop's lid no longer puts it to sleep (via systemd-logind)."),
        ),
        Setting(
            "battery_threshold",
            SettingType.INT,
            10,
            N_("Stop on low battery"),
            N_("On battery, in percent: below this level, the mode stops. 0 = never."),
            minimum=0,
            maximum=50,
        ),
        Setting(
            "activate_on_start",
            SettingType.BOOL,
            False,
            N_("Turn on at startup"),
            N_("Starts the mode each time saturnd starts, for the default duration."),
        ),
    ),
)
