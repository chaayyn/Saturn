from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="displays",
    name=N_("Displays"),
    description=N_("Brightness of each connected display: through DDC/CI with ddcutil when the display accepts "
    "it, otherwise by software dimming. Custom names."),
    category=Category.ENERGY,
    entrypoint=".module:DisplaysModule",
    default_enabled=True,
    icon="display",
    settings=(
        Setting("names", SettingType.STRING_LIST, [], N_("Display names"),
                N_("One entry per display, as id=name. Easier to set on this page.")),
        Setting("ddc", SettingType.BOOL, True, N_("Use DDC/CI"),
                N_("Sets the display's own backlight with ddcutil, if it is installed and allowed.")),
    ),
)
