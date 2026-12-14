from saturn.i18n import N_
from saturn.module import Category, ModuleInfo, Requirement
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="calendar",
    name=N_("Calendar"),
    description=N_("Your upcoming events, read-only. GNOME calendars (online accounts included) or .ics files."),
    category=Category.TOOLS,
    entrypoint=".module:CalendarModule",
    default_enabled=True,
    icon="calendar",
    requirements=(Requirement.python("dateutil", "python3-dateutil"),),
    settings=(
        Setting("days", SettingType.INT, 7, N_("Days ahead"), N_("Today included."), minimum=1, maximum=60),
        Setting(
            "files",
            SettingType.STRING_LIST,
            [],
            N_(".ics files and folders"),
            N_("On top of the calendars found on their own. A folder synced with CalDAV (vdirsyncer) works."),
        ),
    ),
)
