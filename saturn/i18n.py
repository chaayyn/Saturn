"""Languages of Saturn: English is the source, other languages are JSON catalogs.

Texts are written in English in the code and looked up, at display time, in
``saturn/locales/<code>.json``. Adding a language means adding one file there:
no code changes, no build tool. A catalog looks like::

    {
      "name": "Français",            # shown in the language list, in its own language
      "locale": "fr_FR",             # dates and month names (Qt, Intl)
      "plural_one": [0, 1],          # counts that take the first plural form
      "decimal": ",", "group": " ",
      "strings": {"Settings": "Réglages", "{n} file|{n} files": "{n} fichier|{n} fichiers"}
    }

* ``tr("Settings")`` translates now, in the current language; ``tr("Hi {name}", name=x)``
  also fills placeholders.
* ``trn("{n} file|{n} files", n)`` picks the singular or plural form (``|``).
* ``N_("Settings")`` only marks a text that is translated later (manifests, tables).

The same keys are used by the Qt interface (``qsTr``, through :class:`saturn.ui` 's
translator) and by the GNOME extension, which gets the catalog from the daemon.
"""

from __future__ import annotations

import json
import logging
import math
from functools import cache
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)

LOCALES_DIR = Path(__file__).resolve().parent / "locales"
DEFAULT = "en"

_current = DEFAULT


# -- catalogs -----------------------------------------------------------------------------


@cache
def catalog(code: str) -> dict[str, Any]:
    """The catalog of ``code`` (cached). An unknown or broken one falls back to English."""
    path = LOCALES_DIR / f"{code}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("strings", {}), dict):
            raise ValueError("expected an object with a \"strings\" object")
    except (OSError, ValueError) as exc:
        if code != DEFAULT:
            log.warning("Language %r unusable (%s), English is used", code, exc)
            return catalog(DEFAULT)
        data = {}
    data.setdefault("name", code)
    data.setdefault("strings", {})
    data.setdefault("plural_one", [1])
    data.setdefault("decimal", ".")
    data.setdefault("group", ",")
    data.setdefault("locale", "en_US")
    return data


def available() -> list[dict[str, str]]:
    """Languages with a catalog, English first: ``id`` and ``name`` (in that language)."""
    codes = sorted(path.stem for path in LOCALES_DIR.glob("*.json"))
    codes.sort(key=lambda code: code != DEFAULT)
    return [{"id": code, "name": str(catalog(code)["name"])} for code in codes]


def is_available(code: str) -> bool:
    return isinstance(code, str) and code.isidentifier() and (LOCALES_DIR / f"{code}.json").is_file()


def set_language(code: str) -> str:
    """Switches the language of this process. Returns the language in use."""
    global _current  # noqa: PLW0603
    _current = code if is_available(code) else DEFAULT
    return _current


def language() -> str:
    return _current


def strings(code: str | None = None) -> dict[str, str]:
    return catalog(code or _current)["strings"]


# -- translation --------------------------------------------------------------------------


def N_(text: str) -> str:  # noqa: N802 - the usual name of this marker
    """Marks ``text`` for translation without translating it (translated where shown)."""
    return text


def tr(text: str, /, **values: Any) -> str:
    """``text`` in the current language, with ``{placeholders}`` filled from ``values``."""
    translated = strings().get(text) or text
    return translated.format(**values) if values else translated


def trn(text: str, count: float, /, **values: Any) -> str:
    """Plural: ``text`` is "singular|plural"; ``{n}`` is replaced by ``count``."""
    return _format(plural(text, count), n=number(count), **values)


def plural(text: str, count: float, code: str | None = None) -> str:
    """The form of "singular|plural" ``text`` for ``count``, translated in ``code``."""
    data = catalog(code or _current)
    forms = (data["strings"].get(text) or text).split("|")
    one = count in data["plural_one"]
    return forms[0] if one or len(forms) == 1 else forms[1]


def translated(text: str, code: str | None = None) -> str:
    """Like :func:`tr` without placeholders, in any language."""
    return strings(code).get(text) or text


def _format(text: str, **values: Any) -> str:
    try:
        return text.format(**values)
    except (KeyError, IndexError, ValueError):
        log.warning("Translation with wrong placeholders: %r", text)
        return text


def folder(parent: Path, name: str) -> Path:
    """A folder Saturn creates by default (``name`` marked with ``N_``), in the current language.

    One that already exists under its name in another language is kept: changing the language
    never sends new files somewhere else.
    """
    codes = [_current] + [lang["id"] for lang in available() if lang["id"] != _current]
    for code in codes:
        candidate = parent / translated(name, code)
        if candidate.is_dir():
            return candidate
    return parent / translated(name)


# -- numbers and units --------------------------------------------------------------------


def number(value: float, decimals: int | None = None) -> str:
    """``value`` with the decimal mark and digit grouping of the language."""
    data = catalog(_current)
    if decimals is None:
        decimals = 0 if float(value).is_integer() else 1
    text = f"{value:,.{decimals}f}" if math.isfinite(value) else str(value)
    return text.replace(",", "\0").replace(".", data["decimal"]).replace("\0", data["group"])


def size(byte_count: float) -> str:
    """A file size: "1.5 MB" in English, "1,5 Mo" in French."""
    units = (N_("B"), N_("kB"), N_("MB"), N_("GB"), N_("TB"))
    value = float(byte_count)
    for unit in units:
        if abs(value) < 1000 or unit == units[-1]:
            decimals = 0 if unit == units[0] or abs(value) >= 100 else 1
            return f"{number(value, decimals)} {translated(unit)}"
        value /= 1000
    raise AssertionError  # pragma: no cover


def compact(value: float) -> str:
    """A large count: "1.6M", "2B" in English, "1,6 M", "2 Md" in French."""
    units = ((1e12, N_("{n}T")), (1e9, N_("{n}B")), (1e6, N_("{n}M")), (1e3, N_("{n}k")))
    for scale, unit in units:
        if abs(value) >= scale:
            scaled = value / scale
            return _format(translated(unit), n=number(scaled, 0 if abs(scaled) >= 100 or scaled.is_integer() else 1))
    return number(value, 0)


def ago(seconds: float) -> str:
    """How long ago: "just now", "5 min ago", "3 h ago", "2 days ago"."""
    seconds = max(0.0, seconds)
    if seconds < 60:
        return tr("just now")
    if seconds < 3600:
        return tr("{n} min ago", n=int(seconds // 60))
    if seconds < 86400:
        return tr("{n} h ago", n=int(seconds // 3600))
    return trn("{n} day ago|{n} days ago", int(seconds // 86400))


def duration(seconds: float) -> str:
    """A short duration: "45 s", "12 min", "1 h 10"."""
    seconds = max(0, round(seconds))
    if seconds < 60:
        return tr("{n} s", n=seconds)
    if seconds < 3600:
        return tr("{n} min", n=seconds // 60)
    hours, rest = divmod(seconds // 60, 60)
    return tr("{h} h {m:02d}", h=hours, m=rest) if rest else tr("{h} h", h=hours)
