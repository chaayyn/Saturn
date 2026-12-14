from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="snippets",
    name=N_("Text snippets"),
    description=N_("Your frequent texts, to insert from the command bar or the menu. "
    "{date}, {time} and {day} are replaced."),
    category=Category.CLIPBOARD,
    entrypoint=".module:SnippetsModule",
    default_enabled=True,
    icon="text-quote",
)
