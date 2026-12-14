from saturn.i18n import N_
from saturn.module import Category, ModuleInfo
from saturn.settings import Setting, SettingType

MANIFEST = ModuleInfo(
    id="capture",
    name=N_("Screenshot"),
    description=N_("Area, window or screen: copied, saved, or read as text without going through the Internet."),
    category=Category.CAPTURE,
    entrypoint=".module:CaptureModule",
    default_enabled=True,
    icon="crop",
    settings=(
        Setting("copy", SettingType.BOOL, True, N_("Copy the image")),
        Setting("save", SettingType.BOOL, True, N_("Save the image")),
        Setting("editor", SettingType.BOOL, False, N_("Open the editor after a screenshot"),
                N_("To annotate, crop, blur or pin the image before sharing it.")),
        Setting("folder", SettingType.STRING, "", N_("Folder"), N_("Empty: “Screenshots”, in your Pictures.")),
        Setting("languages", SettingType.STRING, "fra+eng", N_("Text languages"), N_("Tesseract codes separated by a +.")),
        Setting("keep_lines", SettingType.BOOL, True, N_("Keep line breaks"), N_("In the text read on screen.")),
    ),
)
