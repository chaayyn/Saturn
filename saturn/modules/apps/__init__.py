from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="apps",
    name=N_("Applications"),
    description=N_(
        "Available updates and uninstalling (apt, Flatpak, Snap). Each operation shows its "
        "command, asks for confirmation, then opens in a terminal."
    ),
    category=Category.SYSTEM,
    entrypoint=".module:AppsModule",
    default_enabled=True,
    icon="package",
)
