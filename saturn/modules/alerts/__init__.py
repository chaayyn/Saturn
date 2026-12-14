from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="alerts",
    name=N_("Alerts"),
    description=N_("A notification when the processor, temperature, memory, disk or battery "
    "goes past a threshold."),
    category=Category.SYSTEM,
    entrypoint=".module:AlertsModule",
    default_enabled=False,
    icon="bell-ring",
    settings=(
        Setting("cpu", SettingType.BOOL, True, N_("Processor")),
        Setting("cpu_limit", SettingType.INT, 90, N_("Processor threshold"), N_("In percent, for one minute."), minimum=20, maximum=100),
        Setting("temperature", SettingType.BOOL, True, N_("Temperature")),
        Setting("temperature_limit", SettingType.INT, 90, N_("Temperature threshold"), N_("In degrees."), minimum=40, maximum=110),
        Setting("memory", SettingType.BOOL, True, N_("Memory")),
        Setting("memory_limit", SettingType.INT, 90, N_("Memory threshold"), N_("In percent."), minimum=20, maximum=100),
        Setting("disk", SettingType.BOOL, True, N_("Disk")),
        Setting("disk_limit", SettingType.INT, 10, N_("Minimum free space"), N_("In percent of the disk."), minimum=1, maximum=50),
        Setting("battery", SettingType.BOOL, True, N_("Battery")),
        Setting("battery_limit", SettingType.INT, 15, N_("Low battery"), N_("In percent."), minimum=3, maximum=60),
        Setting("battery_full", SettingType.BOOL, False, N_("Battery charged"), N_("To unplug in time.")),
        Setting("battery_full_limit", SettingType.INT, 80, N_("Charged from"), N_("In percent."), minimum=50, maximum=100),
    ),
)
