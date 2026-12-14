from saturn.i18n import N_
from saturn.module import Category, ModuleInfo, Requirement
from saturn.settings import Setting, SettingType

# Sous Wayland, seuls les compositeurs avec le protocole data-control (KDE,
# wlroots…) laissent un programme en arrière-plan lire le presse-papiers via
# wl-clipboard. GNOME passe par l'extension Saturn, X11 par Gtk.
_WL = {"sessions": ("wayland",), "families": ("kde", "wlroots", "other")}

MANIFEST = ModuleInfo(
    id="clipboard",
    name=N_("Clipboard"),
    description=N_("Local clipboard history: text, images and files, with search and favorites."),
    category=Category.CLIPBOARD,
    entrypoint=".module:ClipboardModule",
    default_enabled=False,
    icon="clipboard",
    requirements=(
        Requirement.binary("wl-paste", "wl-clipboard", **_WL),
        Requirement.binary("wl-copy", "wl-clipboard", **_WL),
    ),
    settings=(
        Setting(
            "max_items",
            SettingType.INT,
            500,
            N_("Number of items kept"),
            N_("The oldest are deleted beyond that. Favorites don't count."),
            minimum=10,
            maximum=10000,
        ),
        Setting(
            "max_age_days",
            SettingType.INT,
            30,
            N_("Keep for (days)"),
            N_("0 = no limit. Favorites are never deleted."),
            minimum=0,
            maximum=3650,
        ),
        Setting("store_images", SettingType.BOOL, True, N_("Keep images")),
        Setting("store_files", SettingType.BOOL, True, N_("Keep copied files")),
        Setting(
            "ignore_secrets",
            SettingType.BOOL,
            True,
            N_("Ignore secrets"),
            N_("Passwords from a password manager, private keys, API tokens."),
        ),
        Setting(
            "clean_links",
            SettingType.BOOL,
            False,
            N_("Clean copied links"),
            N_("Removes tracking from links as soon as they are copied (needs the Clean URL module)."),
        ),
    ),
)
