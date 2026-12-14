from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="monitor",
    name=N_("Monitor"),
    description=N_("CPU, memory, battery, network, disk, GPU and power. Only measures while you look."),
    category=Category.ESSENTIAL,
    entrypoint=".module:MonitorModule",
    default_enabled=True,
    icon="gauge",
)
