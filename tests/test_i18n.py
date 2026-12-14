"""Languages: English in the code, one complete catalog per other language.

* every text marked in the code (``tr``, ``trn``, ``N_`` in Python and in the GNOME
  extension, ``qsTr`` in QML) has a French translation, and French has no leftover key;
* placeholders and plural forms match;
* no French text is left in the code itself (comments and docstrings aside);
* the language setting: English by default, saved, applied at once.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

from saturn import i18n
from tests.conftest import call_daemon, needs_dbus

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sorted((ROOT / "saturn").rglob("*.py"))
QML = sorted((ROOT / "saturn/ui/qml").glob("*.qml")) + sorted((ROOT / "saturn/ui/qml").glob("*.js"))
EXTENSION = sorted((ROOT / "gnome-extension/saturn@chaayyn.github.com").glob("*.js"))
LANGUAGES = [lang["id"] for lang in i18n.available() if lang["id"] != i18n.DEFAULT]

#: A line ending with this comment may keep French: text typed by the user (calculator
#: units, French words it understands), never shown.
ALLOW = "i18n: input"
ACCENTS = re.compile(r"[àâäçéèêëîïôöûùüÿœæÀÂÄÇÉÈÊËÎÏÔÖÛÙÜŸŒÆ«»]")
FRENCH_WORDS = re.compile(
    r"(?<![\w/.-])(de|un|le|les|des|une|du|pour|avec|sans|aucun|aucune|dans|sur|est|sont|pas|ou|et|au|aux|"
    r"ce|cette|ces|votre|vos|ici|déjà|fichier|fichiers|dossier|réglage|réglages|fenêtre|fenêtres|"
    r"ouvrir|fermer|copier|coller|effacer|activer|désactiver|minuteur|bureau|écran|son)(?![\w/.-])",
    re.IGNORECASE,
)


def looks_french(text: str) -> bool:
    return bool(ACCENTS.search(text) or FRENCH_WORDS.search(text))


# -- extraction ---------------------------------------------------------------------------


def _unescape(text: str) -> str:
    return json.loads('"' + text.replace("\\'", "'").replace('"', '\\"').replace('\\\\"', '\\"') + '"')


def python_keys() -> dict[str, str]:
    keys: dict[str, str] = {}
    for path in PYTHON:
        for node in ast.walk(ast.parse(path.read_text(), str(path))):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            if name in {"tr", "trn", "N_"}:
                first = node.args[0]
                where = f"{path.relative_to(ROOT)}:{node.lineno}"
                assert isinstance(first, ast.Constant) and isinstance(first.value, str), \
                    f"{where}: {name}() needs a literal text"
                keys.setdefault(first.value, where)
    return keys


QSTR = re.compile(r"""\bqsTr\(\s*(?:"((?:[^"\\\n]|\\.)*)"|'((?:[^'\\\n]|\\.)*)')""")
JSTR = re.compile(r"""(?<![\w.])(?:tr|trn|N_)\(\s*(?:'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)")""")


def pattern_keys(paths: list[Path], pattern: re.Pattern[str]) -> dict[str, str]:
    keys: dict[str, str] = {}
    for path in paths:
        text = path.read_text()
        for match in pattern.finditer(text):
            raw = match.group(1) if match.group(1) is not None else match.group(2)
            line = text.count("\n", 0, match.start()) + 1
            keys.setdefault(_unescape(raw), f"{path.relative_to(ROOT)}:{line}")
    return keys


def all_keys() -> dict[str, str]:
    return {**pattern_keys(EXTENSION, JSTR), **pattern_keys(QML, QSTR), **python_keys()}


# -- catalogs -----------------------------------------------------------------------------


@pytest.mark.parametrize("code", LANGUAGES)
def test_catalog_matches_the_code(code: str) -> None:
    keys = all_keys()
    strings = i18n.catalog(code)["strings"]
    missing = sorted(f"{where}: {key!r}" for key, where in keys.items() if key not in strings)
    unused = sorted(key for key in strings if key not in keys)
    assert not missing, f"{len(missing)} texts without {code} translation:\n" + "\n".join(missing[:60])
    assert not unused, f"{len(unused)} {code} entries no longer in the code:\n" + "\n".join(unused[:60])


PLACEHOLDERS = re.compile(r"\{[a-z_0-9]*(?::[^}]*)?\}|%(?:\d+|n)")


@pytest.mark.parametrize("code", LANGUAGES)
def test_translations_keep_placeholders_and_plurals(code: str) -> None:
    for key, value in i18n.catalog(code)["strings"].items():
        assert isinstance(value, str) and value.strip(), key
        assert sorted(set(PLACEHOLDERS.findall(key))) == sorted(set(PLACEHOLDERS.findall(value))), (key, value)
        assert key.count("|") == value.count("|") <= 1, (key, value)


@pytest.mark.parametrize("code", [*LANGUAGES, i18n.DEFAULT])
def test_catalog_metadata(code: str) -> None:
    data = json.loads((i18n.LOCALES_DIR / f"{code}.json").read_text(encoding="utf-8"))
    assert {"name", "locale", "plural_one", "decimal", "group", "strings"} <= set(data)
    assert data["name"] and re.fullmatch(r"[a-z]{2,3}_[A-Z]{2}", data["locale"])


def test_english_is_the_source() -> None:
    assert i18n.catalog(i18n.DEFAULT)["strings"] == {}, "English texts live in the code"
    assert i18n.available()[0] == {"id": "en", "name": "English"}


# -- no French left in the code -----------------------------------------------------------


def _docstrings(tree: ast.AST) -> set[int]:
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                found.add(id(first.value))
    return found


def _logging_args(tree: ast.AST) -> set[int]:
    """Messages for the log (``log.warning(...)``) are for developers, not translated."""
    found = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id in {"log", "logging", "logger"}):
            for arg in node.args:
                found.update(id(sub) for sub in ast.walk(arg))
    return found


def test_no_french_in_python_texts() -> None:
    found = []
    for path in PYTHON:
        source = path.read_text()
        lines = source.splitlines()
        tree = ast.parse(source)
        skip = _docstrings(tree)
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip
                    and looks_french(node.value) and ALLOW not in lines[node.lineno - 1]):
                found.append(f"{path.relative_to(ROOT)}:{node.lineno}: {node.value[:70]!r}")
    assert not found, f"{len(found)} French texts in Python:\n" + "\n".join(found[:80])


STRING = re.compile(r"""'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`""")
COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)


def _strings_outside_comments(text: str):
    position = 0
    while position < len(text):
        string = STRING.search(text, position)
        comment = COMMENT.search(text, position)
        if string is None:
            return
        if comment is not None and comment.start() < string.start():
            position = comment.end()
            continue
        yield string.group(0)[1:-1], text.count("\n", 0, string.start())
        position = string.end()


@pytest.mark.parametrize("paths", [QML, EXTENSION], ids=["qml", "gnome-extension"])
def test_no_french_in_interface_texts(paths: list[Path]) -> None:
    found = []
    for path in paths:
        text = path.read_text()
        lines = text.splitlines()
        for value, line in _strings_outside_comments(text):
            if looks_french(value) and ALLOW not in lines[line]:
                found.append(f"{path.relative_to(ROOT)}:{line + 1}: {value[:70]!r}")
    assert not found, f"{len(found)} French texts:\n" + "\n".join(found[:80])


def _launcher_texts():
    """Text a user reads outside the windows: script output, launchers, extension metadata."""
    for path in sorted((ROOT / "scripts").glob("*.sh")) + sorted(p for p in (ROOT / "packaging/deb").iterdir() if p.is_file() and not p.name.startswith(".")):
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if not line.lstrip().startswith("#"):
                # Commands inside $(…) are code (du, cut…), not text.
                yield path, number, re.sub(r"\$\([^)]*\)", "", line)
    for path in sorted((ROOT / "assets/desktop").glob("*.desktop")) + sorted((ROOT / "packaging/deb").glob("*.desktop")):
        for number, line in enumerate(path.read_text().splitlines(), 1):
            key = line.split("=", 1)[0]
            # Name[fr]=… is the French translation the desktop picks itself.
            if "=" in line and "[" not in key and not line.startswith("#"):
                yield path, number, line.split("=", 1)[1]
    schema = ROOT / "gnome-extension/saturn@chaayyn.github.com/schemas/org.gnome.shell.extensions.saturn.gschema.xml"
    for number, line in enumerate(schema.read_text().splitlines(), 1):
        for text in re.findall(r"<(?:summary|description)>([^<]*)<", line):
            yield schema, number, text
    metadata = json.loads((ROOT / "gnome-extension/saturn@chaayyn.github.com/metadata.json").read_text())
    for key in ("name", "description"):
        yield ROOT / "gnome-extension/saturn@chaayyn.github.com/metadata.json", key, metadata[key]


def test_no_french_in_scripts_and_launchers() -> None:
    found = [f"{path.relative_to(ROOT)}:{where}: {text.strip()[:70]!r}"
             for path, where, text in _launcher_texts() if looks_french(text)]
    assert not found, f"{len(found)} French texts:\n" + "\n".join(found)


# -- formats ------------------------------------------------------------------------------


def test_numbers_units_and_plurals_follow_the_language() -> None:
    try:
        i18n.set_language("en")
        assert (i18n.size(1_536_000), i18n.compact(1_600_000), i18n.number(12345.5)) == ("1.5 MB", "1.6M", "12,345.5")
        assert (i18n.trn("{n} day ago|{n} days ago", 1), i18n.trn("{n} day ago|{n} days ago", 0)) == ("1 day ago", "0 days ago")
        i18n.set_language("fr")
        assert (i18n.size(1_536_000), i18n.compact(2e9), i18n.number(12345.5)) == ("1,5 Mo", "2 Md", "12 345,5")
        assert (i18n.trn("{n} day ago|{n} days ago", 1), i18n.trn("{n} day ago|{n} days ago", 0)) == \
            ("il y a 1 jour", "il y a 0 jour")
        assert i18n.set_language("xx") == "en", "an unknown language falls back to English"
    finally:
        i18n.set_language("en")


# -- the setting --------------------------------------------------------------------------


def test_config_without_language_means_english(tmp_path: Path) -> None:
    from saturn.config import Config

    path = tmp_path / "config.json"
    path.write_text(json.dumps({"version": 1, "modules": {"clean_url": {"enabled": False}}}))
    config = Config.load(path)
    assert config.language == ""
    assert i18n.set_language(config.language) == "en"
    config.language = "fr"
    config.save()
    saved = json.loads(path.read_text())
    assert saved["language"] == "fr" and saved["modules"] == {"clean_url": {"enabled": False}}
    i18n.set_language("en")


@needs_dbus
def test_language_over_dbus(daemon) -> None:
    from gi.repository import GLib

    language, languages = call_daemon(daemon, "GetLanguage")
    assert language == "en", "English by default, even on a French system"
    assert languages[0] == {"id": "en", "name": "English"} and {"id": "fr", "name": "Français"} in languages
    (modules,) = call_daemon(daemon, "ListModules")
    english = {module["id"]: module["name"] for module in modules}

    received = []
    daemon.signal_subscribe(None, "org.saturn.Daemon1", "LanguageChanged", None, None, 0,
                            lambda *args: received.append(args[-1].unpack()[0]))
    call_daemon(daemon, "SetLanguage", ("fr",), "(s)")
    context = GLib.MainContext.default()
    for _ in range(100):
        if received:
            break
        context.iteration(False)
        __import__("time").sleep(0.01)
    assert received == ["fr"]
    assert call_daemon(daemon, "GetLanguage")[0] == "fr"
    (modules,) = call_daemon(daemon, "ListModules")
    french = {module["id"]: module["name"] for module in modules}
    assert french["timer"] != english["timer"] and french["timer"] == i18n.translated(english["timer"], "fr")
    (catalog,) = call_daemon(daemon, "GetTranslations", ("fr",), "(s)")
    assert json.loads(catalog)["strings"] == i18n.catalog("fr")["strings"]
    with pytest.raises(GLib.Error, match="InvalidSetting"):
        call_daemon(daemon, "SetLanguage", ("xx",), "(s)")
    call_daemon(daemon, "SetLanguage", ("en",), "(s)")


@pytest.mark.skipif(__import__("shutil").which("gjs") is None, reason="gjs absent")
@pytest.mark.parametrize("code", ["en", "fr"])
def test_extension_formats_like_the_daemon(tmp_path: Path, code: str) -> None:
    """The extension gets the catalog from the daemon and formats numbers the same way."""
    import subprocess

    extension = ROOT / "gnome-extension/saturn@chaayyn.github.com"
    values = [0, 1, 2, 12345.5, 1_536_000, 999, 7200, 3 * 86400]
    script = tmp_path / "run.js"
    script.write_text(f"""
import * as I from 'file://{extension}/i18n.js';
I.setCatalog({json.dumps(code)}, {json.dumps(i18n.catalog(code), ensure_ascii=False)});
const v = {json.dumps(values)};
print(JSON.stringify({{number: v.map(x => I.number(x)), size: v.map(x => I.size(x)), compact: v.map(x => I.compact(x)),
    ago: v.map(x => I.ago(x)), duration: v.map(x => I.duration(x)),
    plural: v.slice(0, 3).map(x => I.trn('{{n}} day ago|{{n}} days ago', x))}}));
""")
    done = subprocess.run(["gjs", "-m", str(script)], capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    try:
        i18n.set_language(code)
        expected = {"number": [i18n.number(x) for x in values], "size": [i18n.size(x) for x in values],
                    "compact": [i18n.compact(x) for x in values], "ago": [i18n.ago(x) for x in values],
                    "duration": [i18n.duration(x) for x in values],
                    "plural": [i18n.trn("{n} day ago|{n} days ago", x) for x in values[:3]]}
    finally:
        i18n.set_language("en")
    assert json.loads(done.stdout) == expected
