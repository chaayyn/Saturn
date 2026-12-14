from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="menubar",
    name=N_("Menu bar"),
    description=N_("Values next to the Saturn icon, in the GNOME top bar."),
    category=Category.ESSENTIAL,
    entrypoint=".module:MenubarModule",
    default_enabled=True,
    icon="menubar",
    settings=(
        Setting("cpu", SettingType.BOOL, True, N_("CPU")),
        Setting("memory", SettingType.BOOL, True, N_("Memory")),
        Setting("network", SettingType.BOOL, False, N_("Network"), N_("Download and upload speeds.")),
        Setting("battery", SettingType.BOOL, False, N_("Battery")),
        Setting("timer", SettingType.BOOL, True, N_("Timer"), N_("The time left, while it runs.")),
        Setting("agents", SettingType.BOOL, True, N_("AI agents"), N_("The number of sessions at work.")),
        Setting("interval", SettingType.INT, 3, N_("Refresh"), N_("In seconds."), minimum=1, maximum=60),
    ),
)
