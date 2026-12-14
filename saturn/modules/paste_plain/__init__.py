from saturn.i18n import N_
from saturn.module import Category, ModuleInfo, Requirement
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="paste_plain",
    name=N_("Paste as plain text"),
    description=N_("Pastes without formatting, then puts the original content back in the clipboard."),
    category=Category.CLIPBOARD,
    entrypoint=".module:PastePlainModule",
    default_enabled=True,
    icon="paste-text",
    requirements=(
        Requirement.binary("xdotool", "xdotool", sessions=("x11",)),
        Requirement.binary("wl-copy", "wl-clipboard", sessions=("wayland",), families=("kde", "wlroots", "other")),
        Requirement.binary("wl-paste", "wl-clipboard", sessions=("wayland",), families=("kde", "wlroots", "other")),
    ),
    settings=(
        Setting(
            "restore_delay",
            SettingType.INT,
            500,
            N_("Delay before restoring the original"),
            N_("In milliseconds. Increase it if a slow app still pastes the formatting."),
            minimum=100,
            maximum=3000,
        ),
        Setting(
            "terminals",
            SettingType.STRING_LIST,
            [
                "terminal", "ptyxis", "konsole", "kitty", "alacritty", "foot", "wezterm",
                "ghostty", "tilix", "terminator", "xterm", "console",
            ],
            N_("Terminals"),
            N_("In these apps, Saturn sends Ctrl+Shift+V instead of Ctrl+V (GNOME and X11)."),
        ),
        Setting("image_folder", SettingType.STRING, "", N_("Folder for pasted images"),
                N_("For “Save the copied image”. Empty: “Pasted images”, in your Pictures.")),
    ),
)
