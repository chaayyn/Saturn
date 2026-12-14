from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="windows",
    name=N_("Windows"),
    description=N_("Window switcher with previews, layout in halves, thirds and quarters, dock previews and "
                   "clicks, protection against accidental closing. On GNOME."),
    category=Category.WINDOWS,
    entrypoint=".module:WindowsModule",
    default_enabled=True,
    icon="app-window",
    settings=(
        Setting("gap", SettingType.INT, 8, N_("Gap between windows"), N_("In pixels."), minimum=0, maximum=48),
        Setting("cycle", SettingType.BOOL, True, N_("Repeat to change size"),
                N_("The same shortcut goes from half to a third, then to two thirds.")),
        Setting("drag", SettingType.BOOL, False, N_("Snap to edges"),
                N_("When moving a window with the mouse. Leave off if another extension already does it.")),
        Setting("drag_key", SettingType.CHOICE, "none", N_("Key to hold to snap"),
                N_("With a key, the window is placed by the screen zone under the pointer, and only "
                   "while the key is held down."),
                choices=("none", "ctrl", "shift", "super"),
                choice_labels=(N_("None: near the edges"), "Ctrl", N_("Shift"), "Super")),
        Setting("all_workspaces", SettingType.BOOL, True, N_("Switcher: all workspaces")),
        Setting("dock_previews", SettingType.BOOL, True, N_("Previews on dock hover"),
                N_("The app's windows, on all workspaces, to activate, minimize, place or close.")),
        Setting("dock_click", SettingType.CHOICE, "default", N_("Click on the active app in the dock"),
                choices=("default", "minimize", "hide", "cycle"),
                choice_labels=(N_("Dock behavior"), N_("Minimize its window"), N_("Minimize all its windows"),
                               N_("Go to its next window"))),
        Setting("protect", SettingType.CHOICE, "off", N_("Protection against Ctrl+Q"),
                N_("For the apps in the list below."),
                choices=("off", "double", "hold"),
                choice_labels=(N_("Off"), N_("Press twice"), N_("Hold down"))),
        Setting("protect_close", SettingType.BOOL, False, N_("Also protect Ctrl+W"), N_("Closing a tab or window.")),
        Setting("protect_apps", SettingType.STRING_LIST, [], N_("Protected apps"),
                N_("App IDs (for example firefox-esr). Also from the dock preview.")),
        Setting("quit_apps", SettingType.STRING_LIST, [], N_("Quit when the last window closes"),
                N_("IDs of apps that otherwise stay in the background. Also from the dock preview.")),
        Setting("fixed_workspaces", SettingType.BOOL, False, N_("Fixed workspaces"),
                N_("Their number and order no longer change when a workspace empties. GNOME's previous setting "
                   "comes back when turned off.")),
        Setting("workspace_count", SettingType.INT, 4, N_("Number of fixed workspaces"), minimum=1, maximum=12),
    ),
)
