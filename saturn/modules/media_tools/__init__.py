from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="media_tools",
    name=N_("Media tools"),
    description=N_("Trim or compress a video, turn it into a GIF, convert images in batches, add a watermark. "
    "Everything happens on this computer."),
    category=Category.CAPTURE,
    entrypoint=".module:MediaToolsModule",
    default_enabled=True,
    icon="sliders",
    settings=(
        Setting("watermark", SettingType.STRING, "", N_("Watermark text"), N_("For example your name or your website.")),
    ),
)
