from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="keyboard",
    name=N_("Keyboard"),
    description=N_("Debounce for keys that repeat on their own, another key that acts as Super, and what "
    "pressing Super alone does. On GNOME. Nothing changes until you choose, and everything is restored when "
    "turned off."),
    category=Category.INPUT,
    entrypoint=".module:KeyboardModule",
    default_enabled=False,
    icon="keyboard",
    settings=(
        Setting("bounce", SettingType.CHOICE, "off", N_("Key debounce"),
                N_("A second press of the same key that comes before this delay is ignored: for a keyboard that "
                   "doubles letters. GNOME accessibility feature: its icon shows in the top bar."),
                choices=("off", "50", "100", "200", "300", "500"),
                choice_labels=(N_("Off"), "50 ms", "100 ms", "200 ms", "300 ms", "500 ms")),
        Setting("super_key", SettingType.CHOICE, "none", N_("Extra Super key"),
                N_("This key becomes one more Super key: shortcuts, and pressing it alone below."),
                choices=("none", "caps", "menu", "rctrl", "ralt"),
                choice_labels=(N_("No key"), N_("Caps Lock"), "Menu", N_("Right Ctrl"),
                               N_("Right Alt (AltGr): @ # € … can no longer be typed"))),
        Setting("replace_options", SettingType.BOOL, False, N_("Replace a conflicting keyboard option"),
                N_("If a keyboard option already uses this key (Caps Lock as Escape…), it is set aside while "
                   "the feature is on, then restored.")),
        Setting("tap_action", SettingType.CHOICE, "overview", N_("Pressing Super alone"),
                N_("Applies to all Super keys: GNOME doesn't say which one was pressed."),
                choices=("overview", "apps", "command", "island", "radial", "none"),
                choice_labels=(N_("Overview (like GNOME)"), N_("App list"), N_("Saturn command bar"),
                               N_("Island"), N_("Radial menu"), N_("Nothing"))),
    ),
)
