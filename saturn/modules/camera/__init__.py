from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="camera",
    name=N_("Mirror"),
    description=N_(
        "A quick look at the camera before a call. It is only on while the mirror is "
        "shown; nothing is recorded."
    ),
    category=Category.CAPTURE,
    entrypoint=".module:CameraModule",
    default_enabled=True,
    icon="camera",
    settings=(
        Setting("mirror", SettingType.BOOL, True, N_("Flip like a mirror")),
        Setting("device", SettingType.STRING, "", N_("Preferred camera"), hidden=True),
    ),
)
