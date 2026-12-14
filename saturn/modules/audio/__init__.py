from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="audio",
    name=N_("Sound"),
    description=N_("Volume, per-app mixer, choice of outputs and mic, through PipeWire or PulseAudio."),
    category=Category.SOUND,
    entrypoint=".module:AudioModule",
    default_enabled=True,
    icon="volume",
    settings=(
        Setting(
            "boost",
            SettingType.INT,
            150,
            N_("Maximum volume per app"),
            N_("In percent. Above 100, sound is amplified and may distort."),
            minimum=100,
            maximum=200,
        ),
        Setting("preferred_mic", SettingType.STRING, "", N_("Preferred mic"), hidden=True),
        Setting("hidden_outputs", SettingType.STRING_LIST, [], N_("Outputs skipped by the shortcut"), hidden=True),
    ),
)
