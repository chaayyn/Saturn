from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="shelf",
    name=N_("Shelf"),
    description=N_("Drop files, text or links on it while dragging, to pick them up later: drag them "
    "elsewhere, copy them, open them."),
    category=Category.TOOLS,
    entrypoint=".module:ShelfModule",
    default_enabled=True,
    icon="shelf",
    settings=(
        Setting("show_on_drag", SettingType.BOOL, True, N_("Show while dragging"),
                N_("On GNOME: the shelf opens at the edge of the screen as soon as you drag something.")),
        Setting("max_items", SettingType.INT, 30, N_("Items kept"), N_("Older ones are removed beyond this."),
                minimum=5, maximum=200),
    ),
)
