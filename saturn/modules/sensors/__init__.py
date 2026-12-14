from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="sensors",
    name=N_("Temperatures"),
    description=N_("Temperatures and fans reported by the machine. Only measures while you look."),
    category=Category.SYSTEM,
    entrypoint=".module:SensorsModule",
    default_enabled=True,
    icon="thermometer",
)
