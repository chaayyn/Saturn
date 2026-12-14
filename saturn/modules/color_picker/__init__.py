from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="color_picker",
    name=N_("Color picker"),
    description=N_("Picks a color anywhere on the screen and copies it as HEX, RGB or HSL."),
    category=Category.TOOLS,
    entrypoint=".module:ColorPickerModule",
    default_enabled=True,
    icon="pipette",
    settings=(
        Setting(
            "copy_format",
            SettingType.CHOICE,
            "hex",
            N_("Copied format"),
            N_("What goes to the clipboard after a pick."),
            choices=("hex", "rgb", "hsl", "none"),
            choice_labels=("HEX", "RGB", "HSL", N_("Don't copy")),
        ),
        Setting(
            "history_size",
            SettingType.INT,
            12,
            N_("Colors kept"),
            N_("Size of the palette of recent picks."),
            minimum=1,
            maximum=50,
        ),
    ),
)
