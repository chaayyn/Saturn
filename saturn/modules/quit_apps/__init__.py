from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="quit_apps",
    name=N_("Quit apps"),
    description=N_(
        "Open apps, to close one by one, all of them, or all but the one in front. "
        "A normal close request, never a forced stop. On GNOME."
    ),
    category=Category.WINDOWS,
    entrypoint=".module:QuitAppsModule",
    default_enabled=True,
    icon="power",
    settings=(
        Setting("keep", SettingType.STRING_LIST, [], N_("Apps never closed in bulk"),
                N_("App IDs (for example org.gnome.Terminal) skipped by \"Quit all\".")),
    ),
)
