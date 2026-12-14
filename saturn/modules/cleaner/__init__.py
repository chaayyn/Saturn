from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="cleaner",
    name=N_("Cleaner"),
    description=N_(
        "Space taken by caches, and a way to free it. Nothing is deleted without confirmation; your "
        "documents are never touched."
    ),
    category=Category.SYSTEM,
    entrypoint=".module:CleanerModule",
    default_enabled=True,
    icon="brush-cleaning",
)
