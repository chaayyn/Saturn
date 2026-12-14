from saturn.i18n import N_
from saturn.module import Category, ModuleInfo, Requirement
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="ports",
    name=N_("Listening ports"),
    description=N_("Programs waiting for connections, and those visible from the network."),
    category=Category.SYSTEM,
    entrypoint=".module:PortsModule",
    default_enabled=True,
    icon="plug",
    requirements=(Requirement.binary("ss", "iproute2"),),
    settings=(Setting("udp", SettingType.BOOL, False, N_("Show UDP too")),),
)
