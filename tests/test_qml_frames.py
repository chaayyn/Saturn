"""Fenêtre des outils médias : marges dans chaque carte, rien de coupé, pas de vide en bas.

Hors écran, sans démon : un faux « Saturn » donne l'état. Les deux onglets, avec et sans carte
de résultat, en anglais et en français, en texte normal et agrandi.
"""

from __future__ import annotations

import os
from typing import Any

import pytest

pytest.importorskip("PySide6.QtQuick")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_PLATFORMTHEME", "")

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot  # noqa: E402
from PySide6.QtGui import QFont, QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlComponent, QQmlEngine  # noqa: E402

from saturn import i18n  # noqa: E402
from saturn.ui.language import Language  # noqa: E402
from saturn.ui.theme import Theme  # noqa: E402
from tests.qml_frames import problems  # noqa: E402
from tests.test_qml_widths import QML  # noqa: E402


class FakeSaturn(QObject):
    statesRevisionChanged = Signal()

    def __init__(self, states: dict[str, Any]) -> None:
        super().__init__()
        self.states = states

    @Property(int, notify=statesRevisionChanged)
    def statesRevision(self) -> int:
        return 1

    @Slot(str, int, result="QVariant")
    def state(self, module_id: str, _revision: int) -> Any:
        return self.states.get(module_id, {})

    @Slot(str)
    def loadState(self, _module_id: str) -> None:
        pass

    @Slot(bool, result="QStringList")
    def pickFiles(self, _many: bool) -> list[str]:
        return []

    @Slot(str, str, "QVariantMap")
    def ask(self, *_args: Any) -> None:
        pass

    @Slot(str)
    def revealFile(self, _path: str) -> None:
        pass


@pytest.fixture
def qt_app() -> QGuiApplication:
    return QGuiApplication.instance() or QGuiApplication([])


def pump(app: QGuiApplication) -> None:
    for _ in range(30):
        app.processEvents()


@pytest.mark.parametrize("language", ["en", "fr"])
@pytest.mark.parametrize("scale", [1.0, 1.5])
@pytest.mark.parametrize("result", [False, True])
@pytest.mark.parametrize("tab", ["video", "images"])
def test_media_tools_cards_have_margins(qt_app, tab: str, result: bool, scale: float, language: str) -> None:
    font = QFont(qt_app.font())
    font.setPointSizeF(max(1.0, font.pointSizeF()) * scale)
    qt_app.setFont(font)
    engine = QQmlEngine()
    theme = Theme(engine)
    words = Language()
    words.attach(engine)
    words.apply(language)
    states = {"media_tools": {"results": ["/tmp/Recording from December 7 trimmed.webm"]} if result else {},
              "recorder": {"last": "/tmp/Recording from December 7.mkv"}}
    saturn = FakeSaturn(states)
    for name, value in (("Theme", theme), ("Saturn", saturn), ("Language", words)):
        engine.rootContext().setContextProperty(name, value)
    component = QQmlComponent(engine, QUrl.fromLocalFile(str(QML / "MediaToolsWindow.qml")))
    window = component.create()
    assert window is not None, component.errorString()
    try:
        window.setProperty("tab", tab)
        window.setProperty("video", "/tmp/A very long video name recorded during the team meeting.mkv")
        window.setProperty("pictures", ["/tmp/Home mockup.png", "/tmp/Quarterly chart.png"])
        window.show()
        pump(qt_app)
        assert problems(window.contentItem()) == []
        # La hauteur suit le contenu : la dernière carte finit à la marge du bas, sans vide dessous.
        content = window.contentItem().childItems()[0].childItems()[-1]
        bottom = content.mapToItem(window.contentItem(), 0, content.height()).y()
        assert window.height() - bottom == pytest.approx(16, abs=1)
    finally:
        window.close()
        window.deleteLater()
        pump(qt_app)
        qt_app.setFont(QFont())
        i18n.set_language("en")
