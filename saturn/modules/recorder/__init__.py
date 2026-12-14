from saturn.i18n import N_
from saturn.module import Category, ModuleInfo, Requirement
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="recorder",
    name=N_("Screen recording"),
    description=N_("Video of the screen or an area, with system sound and the mic on separate tracks, "
    "then trim and GIF. On GNOME, through the desktop's recording service."),
    category=Category.CAPTURE,
    entrypoint=".module:RecorderModule",
    default_enabled=True,
    icon="video",
    requirements=(Requirement.binary("pw-record", "pipewire-bin"),),
    settings=(
        Setting("system_audio", SettingType.BOOL, True, N_("System sound"), N_("What you hear, on its own track.")),
        Setting("microphone", SettingType.BOOL, False, N_("Microphone"), N_("On another track, to adjust both separately.")),
        Setting("cursor", SettingType.BOOL, True, N_("Show the pointer")),
        Setting("framerate", SettingType.INT, 30, N_("Frames per second"), minimum=10, maximum=60),
        Setting("gif", SettingType.BOOL, False, N_("Also make a GIF"), N_("The first 30 seconds, at 10 frames per second.")),
        Setting("folder", SettingType.STRING, "", N_("Folder"), N_("Empty: \"Screen recordings\", in your Videos folder.")),
    ),
)
