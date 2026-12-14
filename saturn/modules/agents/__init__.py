from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="agents",
    name=N_("AI agents"),
    description=N_(
        "Sessions, tokens and limits of Claude Code, Codex and Gemini CLI, read from their local "
        "files. No network, no conversation read."
    ),
    category=Category.TOOLS,
    entrypoint=".module:AgentsModule",
    default_enabled=True,
    icon="agents",
    settings=(
        Setting("notify", SettingType.BOOL, True, N_("Notify at the end of a long task")),
        Setting("long_task", SettingType.INT, 2, N_("Long from"), N_("In minutes."), minimum=1, maximum=120),
        Setting("names", SettingType.BOOL, True, N_("Show session names"), N_("Otherwise, only their folder.")),
    ),
)
