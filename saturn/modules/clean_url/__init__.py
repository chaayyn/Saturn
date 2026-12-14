from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="clean_url",
    name=N_("Clean URL"),
    description=N_("Removes tracking parameters from links (utm_*, fbclid, gclid…)."),
    category=Category.CLIPBOARD,
    entrypoint=".module:CleanUrlModule",
    default_enabled=True,
    icon="link",
    settings=(
        Setting(
            "extra_params",
            SettingType.STRING_LIST,
            default=[],
            label=N_("Extra parameters to remove"),
            description=N_("Exact names or patterns with * (e.g. ref_*)."),
        ),
        Setting(
            "keep_params",
            SettingType.STRING_LIST,
            default=[],
            label=N_("Parameters to always keep"),
            description=N_("Take priority over the built-in tracking list."),
        ),
    ),
)
