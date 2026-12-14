from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="command_bar",
    name=N_("Command bar"),
    description=N_("Apps, windows, files, history, snippets, calculations and conversions, from the keyboard. "
                   "Everything is searched on this computer."),
    category=Category.ESSENTIAL,
    entrypoint=".module:CommandBarModule",
    default_enabled=True,
    icon="command",
    settings=(
        Setting("files", SettingType.BOOL, True, N_("Search files"), N_("By name, in the home folder.")),
        Setting("folders", SettingType.STRING_LIST, [], N_("Folders to search"), N_("Empty: the home folder.")),
        Setting("clipboard", SettingType.BOOL, True, N_("Search the clipboard history")),
        Setting("learn", SettingType.BOOL, True, N_("Rank what you open often first")),
    ),
)
