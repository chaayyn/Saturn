from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="scratchpad",
    name=N_("Notepad"),
    description=N_("Quick notes in tabs, saved as you type, with a Markdown preview."),
    category=Category.TOOLS,
    entrypoint=".module:ScratchpadModule",
    default_enabled=True,
    icon="note",
    settings=(
        Setting(
            "export_dir",
            SettingType.STRING,
            "~/Documents/Saturn",
            N_("Export folder"),
            N_("Where \"Export\" writes notes as Markdown (.md)."),
        ),
        Setting(
            "font_size",
            SettingType.INT,
            14,
            N_("Text size"),
            N_("In the editor, in pixels."),
            minimum=10,
            maximum=24,
        ),
    ),
)
