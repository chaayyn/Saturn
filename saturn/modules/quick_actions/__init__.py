from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="quick_actions",
    name=N_("Quick actions"),
    description=N_("Theme, Do not disturb, night light, mic, lock, trash and disks."),
    category=Category.TOOLS,
    entrypoint=".module:QuickActionsModule",
    default_enabled=True,
    icon="toggles",
)
