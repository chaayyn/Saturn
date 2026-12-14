from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

_TRI = ("system", "on", "off")

MANIFEST = ModuleInfo(
    id="mouse",
    name=N_("Mouse"),
    description=N_("Scroll direction, pointer acceleration and speed, middle click, scrolling while holding a "
                   "button. Each setting stays the system's until you change it, and comes back when turned off."),
    category=Category.INPUT,
    entrypoint=".module:MouseModule",
    default_enabled=False,
    icon="mouse",
    settings=(
        Setting("scroll", SettingType.CHOICE, "system", N_("Mouse scroll direction"),
                N_("The touchpad keeps its own."),
                choices=("system", "natural", "classic"),
                choice_labels=(N_("System"), N_("Natural: content follows the wheel"), N_("Classic"))),
        Setting("accel", SettingType.CHOICE, "system", N_("Pointer acceleration"),
                N_("Without acceleration, the pointer always travels the same distance for the same gesture."),
                choices=("system", "flat", "adaptive"),
                choice_labels=(N_("System"), N_("Off: linear movement"), N_("Adaptive"))),
        Setting("speed", SettingType.CHOICE, "system", N_("Pointer speed"),
                choices=("system", "-60", "-30", "0", "30", "60"),
                choice_labels=(N_("System"), N_("Very slow"), N_("Slow"), N_("Medium"), N_("Fast"), N_("Very fast"))),
        Setting("middle_emulation", SettingType.CHOICE, "system", N_("Middle click with left + right"),
                N_("Pressing both buttons together makes a middle click. For a mouse without a clickable wheel."),
                choices=_TRI, choice_labels=(N_("System"), N_("On"), N_("Off"))),
        Setting("middle_paste", SettingType.CHOICE, "system", N_("Paste the selection with middle click"),
                N_("Selected text is pasted where you click with the middle button. GNOME only."),
                choices=_TRI, choice_labels=(N_("System"), N_("On"), N_("Off"))),
        Setting("scroll_button", SettingType.CHOICE, "system", N_("Scroll while holding a button"),
                N_("While holding this button, moving the mouse scrolls; a short press stays a click. Giving side "
                   "buttons another action isn't cleanly possible under Wayland: GNOME passes the click to the app "
                   "even if an extension intercepts it (it would take a system service like input-remapper)."),
                choices=("system", "off", "8", "9", "2"),
                choice_labels=(N_("System"), N_("No"), N_("Back side button"), N_("Forward side button"),
                               N_("Middle button"))),
    ),
)
