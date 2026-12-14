from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="media",
    name=N_("Media"),
    description=N_("What is playing now: title, cover and controls, for all MPRIS players."),
    category=Category.SOUND,
    entrypoint=".module:MediaModule",
    default_enabled=True,
    icon="music",
    settings=(
        Setting(
            "remote_art",
            SettingType.BOOL,
            False,
            N_("Download covers online"),
            N_("Some players (Spotify…) only give a web address. When off, only local covers are shown."),
        ),
    ),
)
