from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="radial",
    name=N_("Radial menu"),
    description=N_(
        "A wheel around the pointer: apps, files, links, keyboard shortcuts and tools, your choice. "
        "One profile per app if you like. GNOME only (Super+Shift+A)."
    ),
    category=Category.TOOLS,
    entrypoint=".module:RadialModule",
    default_enabled=True,
    icon="radial",
)
