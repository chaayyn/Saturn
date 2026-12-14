from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="brightness",
    name=N_("Brightness"),
    description=N_("Built-in screen brightness and keyboard backlight, through systemd-logind."),
    category=Category.ENERGY,
    entrypoint=".module:BrightnessModule",
    default_enabled=True,
    icon="sun",
)
