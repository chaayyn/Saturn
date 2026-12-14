"""Language of the Qt interface: QML ``qsTr`` texts come from the catalogs of :mod:`saturn.i18n`.

No ``.qm`` file (no ``lrelease``): :class:`CatalogTranslator` answers Qt from the JSON
catalogs. A language change re-evaluates every ``qsTr`` binding (``retranslate``) and every
binding that reads ``Qt.uiLanguage`` (numbers and dates, see ``Format.js``).
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Property, QCoreApplication, QObject, QTranslator, Signal
from PySide6.QtQml import QQmlEngine

from saturn import i18n


class CatalogTranslator(QTranslator):
    def translate(self, _context: str, source: str, _disambiguation: str | None = None, n: int = -1) -> str:
        if "|" in source:
            return i18n.plural(source, n)
        return i18n.translated(source)

    def isEmpty(self) -> bool:  # noqa: N802 - Qt API
        return False


_translator: CatalogTranslator | None = None


def install_translator() -> None:
    """Once per application: ``qsTr`` then reads the catalogs of :mod:`saturn.i18n`."""
    global _translator  # noqa: PLW0603
    app = QCoreApplication.instance()
    if _translator is None and app is not None:
        _translator = CatalogTranslator(app)
        app.installTranslator(_translator)


class Language(QObject):
    """``Language`` in QML: current code, its locale, the available languages."""

    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._engines: list[QQmlEngine] = []
        install_translator()

    def attach(self, engine: QQmlEngine) -> None:
        """Follows the language in ``engine`` (``Qt.uiLanguage`` and ``qsTr``)."""
        self._engines.append(engine)
        engine.setUiLanguage(self.locale)

    def apply(self, code: str) -> None:
        """Switches the interface language, without restarting anything."""
        if i18n.language() == i18n.set_language(code) and all(e.uiLanguage() == self.locale for e in self._engines):
            return
        for engine in self._engines:
            engine.setUiLanguage(self.locale)
            engine.retranslate()
        self.changed.emit()

    @Property(str, notify=changed)
    def code(self) -> str:
        return i18n.language()

    @Property(str, notify=changed)
    def locale(self) -> str:
        return str(i18n.catalog(i18n.language())["locale"])

    @Property("QVariantList", notify=changed)
    def languages(self) -> list[dict[str, Any]]:
        return i18n.available()
