"""Barres de défilement de l'îlot et du menu : visibles, dans leur gouttière, et utilisables à la souris.

Sous GNOME, toute zone qui défile passe par scrollView() (ui.js) : pas de barre « superposée »
dessinée sur le contenu. Sous Qt, le panneau rapide et le tableau de bord des agents se chargent
hors écran avec assez de contenu pour défiler ; on vérifie la gouttière, la poignée et le glissement.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXTENSION = ROOT / "gnome-extension/saturn@chaayyn.github.com"


def test_gnome_scroll_views_have_a_gutter() -> None:
    for path in EXTENSION.glob("*.js"):
        text = path.read_text()
        assert "overlay_scrollbars: true" not in text, path.name
        if path.name != "ui.js":
            assert "new St.ScrollView" not in text, f"{path.name} : utiliser scrollView() de ui.js"
    ui = (EXTENSION / "ui.js").read_text()
    width = int(re.search(r"export const SCROLLBAR_WIDTH = (\d+);", ui).group(1))
    css = (EXTENSION / "stylesheet.css").read_text()
    bar = re.search(r"\.saturn-scroll StScrollBar \{(.*?)\}", css, re.S).group(1)
    handle = re.search(r"\.saturn-scroll StScrollBar > \.vhandle \{(.*?)\}", css, re.S).group(1)
    gap = int(re.search(r"padding: 0 0 0 (\d+)px", bar).group(1))
    grip = int(re.search(r"min-width: (\d+)px", handle).group(1))
    assert gap + grip == width
    assert grip >= 10, "poignée trop fine pour la souris"
    assert re.search(r"border: 0;", handle), "la bordure transparente de GNOME réduirait la poignée"
    for state in ("hover", "active"):
        assert f".saturn-scroll StScrollBar > .vhandle:{state}" in css


pytest.importorskip("PySide6.QtQuick")
# Off screen even when this file runs alone: never the real display.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_PLATFORMTHEME", "")

from PySide6.QtCore import QEvent, QPointF, Qt, QUrl  # noqa: E402
from PySide6.QtGui import QFont, QGuiApplication, QMouseEvent  # noqa: E402
from PySide6.QtQml import QQmlComponent, QQmlEngine  # noqa: E402

import saturn.ui.camera_view  # noqa: E402,F401  (type Saturn.Camera de l'îlot)
from saturn.modules.island.catalog import CATALOG, PANEL  # noqa: E402
from saturn.ui.language import Language  # noqa: E402
from saturn.ui.theme import Theme  # noqa: E402
from tests.test_qml_widths import QML, STATES, FakeSaturn  # noqa: E402


def island_states() -> dict:
    states = json.loads(STATES.read_text())
    items = [{"id": i.id, "label": i.label, "icon": i.icon, "kind": i.kind, "target": i.target,
              "places": sorted(i.places), "shortcut": ""} for i in CATALOG]
    states["island"] = {"items": items, "left": [], "right": [], "bottom": [], "tiles": [], "tools": [], "sliders": [],
                        "panel": [i["id"] for i in items if PANEL in i["places"]], "media": False, "scale": 1,
                        "trigger": "click"}
    return states


def pump(app: QGuiApplication, seconds: float) -> None:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.processEvents()
        time.sleep(0.01)


def mouse(window, kind, point: QPointF, held: bool) -> None:
    button = Qt.MouseButton.LeftButton if kind != QEvent.Type.MouseMove else Qt.MouseButton.NoButton
    buttons = Qt.MouseButton.LeftButton if held else Qt.MouseButton.NoButton
    QGuiApplication.sendEvent(window, QMouseEvent(kind, point, point, window.mapToGlobal(point), button, buttons,
                                                  Qt.KeyboardModifier.NoModifier))


def descendants(item) -> list:
    found = []
    for child in item.childItems():
        found.append(child)
        found.extend(descendants(child))
    return found


@pytest.fixture
def island():
    app = QGuiApplication.instance() or QGuiApplication([])
    app.setFont(QFont())
    engine = QQmlEngine()
    theme = Theme(engine)
    saturn = FakeSaturn(island_states())
    engine.rootContext().setContextProperty("Theme", theme)
    engine.rootContext().setContextProperty("Saturn", saturn)
    words = Language()
    words.attach(engine)
    engine.rootContext().setContextProperty("Language", words)
    component = QQmlComponent(engine)
    component.setData(f'import QtQuick\nimport QtQuick.Window\nimport "file:{QML}"\n'
                      f'Window {{ width: 720; height: 640; visible: true\n'
                      f'  IslandView {{ objectName: "island"; x: 60; y: 10; width: 600 }} }}'.encode(),
                      QUrl.fromLocalFile(str(QML / "harness.qml")))
    window = component.create()
    assert window is not None, component.errorString()
    yield app, window, window.findChild(object, "island")
    window.close()
    pump(app, 0.05)
    del window, component, engine, theme, saturn, words


def gutter_bar(window):
    bars = [item for item in descendants(window.contentItem())
            if item.metaObject().className().startswith("GutterScrollBar") and item.isVisible()
            and (item.property("size") or 1) < 1]
    assert len(bars) == 1, "une seule zone défile, avec sa barre"
    return bars[0]


def scrolled(bar):
    """La zone que fait défiler la barre : le Flickable qui la porte, ou celui d'un ScrollView."""
    item = bar.parentItem()
    while True:
        name = item.metaObject().className()
        if "ScrollView" in name:
            return item.property("contentItem")
        if "Flickable" in name:
            return item
        item = item.parentItem()


@pytest.mark.parametrize("page", ["panel", "agents"])
def test_qt_island_scrollbar_sits_in_its_gutter(island, page: str) -> None:
    app, window, view = island
    view.setProperty("page", page)
    pump(app, 1.5)  # fin de l'animation de changement de page
    bar = gutter_bar(window)
    handle = bar.property("contentItem")
    assert handle.width() >= 10 and handle.property("color").alphaF() >= 0.3, "poignée visible"
    left = handle.mapToScene(handle.boundingRect().topLeft()).x()
    content = scrolled(bar).property("contentItem")
    for item in descendants(content):
        if item.isVisible() and item.width() > 0 and not item.childItems():
            right = item.mapToScene(item.boundingRect().topRight()).x()
            assert right <= left + 0.5, f"{item.metaObject().className()} passe sous la barre"


def test_qt_island_scrollbar_reacts_and_drags(island) -> None:
    app, window, view = island
    view.setProperty("page", "panel")
    pump(app, 1.5)
    bar = gutter_bar(window)
    handle = bar.property("contentItem")
    idle = handle.property("color").alphaF()
    start = handle.mapToScene(handle.boundingRect().center())
    mouse(window, QEvent.Type.MouseMove, start, False)
    pump(app, 0.3)
    assert bar.property("hovered")
    mouse(window, QEvent.Type.MouseButtonPress, start, True)
    for step in range(1, 9):
        mouse(window, QEvent.Type.MouseMove, QPointF(start.x(), start.y() + step * 12), True)
        pump(app, 0.02)
    pump(app, 0.3)
    assert bar.property("pressed")
    assert handle.property("color").alphaF() > idle
    assert scrolled(bar).property("contentY") > 100, "glisser la poignée fait défiler"
    mouse(window, QEvent.Type.MouseButtonRelease, QPointF(start.x(), start.y() + 96), False)
    pump(app, 0.1)
