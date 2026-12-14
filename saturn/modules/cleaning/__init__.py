from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="cleaning",
    name=N_("Cleaning mode"),
    description=N_("A black screen that locks the keyboard while you clean the screen and keys."),
    category=Category.TOOLS,
    entrypoint=".module:CleaningModule",
    default_enabled=True,
    icon="sparkles",
    settings=(
        Setting(
            "duration",
            SettingType.INT,
            60,
            N_("Maximum duration"),
            N_("In seconds: the mode stops on its own after this time."),
            minimum=10,
            maximum=600,
        ),
        Setting(
            "block_pointer",
            SettingType.BOOL,
            False,
            N_("Lock the mouse too"),
            N_("To clean the touchpad. Only the end of the delay then exits the mode."),
        ),
    ),
)
