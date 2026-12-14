from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="network",
    name=N_("Network"),
    description=N_("Live traffic, local address and gateway. No request is sent."),
    category=Category.SYSTEM,
    entrypoint=".module:NetworkModule",
    default_enabled=True,
    icon="network",
    settings=(
        Setting("virtual", SettingType.BOOL, False, N_("Virtual interfaces"), N_("Bridges, containers and virtual machines.")),
    ),
)
