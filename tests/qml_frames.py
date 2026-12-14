"""Marges des cadres Qt : un texte ne touche pas le bord de sa carte, rien n'en sort.

Un « cadre » est un rectangle bordé et arrondi (carte, champ, bouton, puce). Dans chacun, les
textes gardent un retrait minimal par rapport au bord, et aucun élément ne dépasse le cadre
(un bouton coupé par le bord droit, par exemple). Utilisé par les tests et par le banc d'essai.
"""

from __future__ import annotations

from PySide6.QtQml import QQmlProperty
from PySide6.QtQuick import QQuickItem

#: Retrait minimal d'un texte par rapport au bord gauche / droit / haut d'un cadre.
INSET_X = 6.0
INSET_Y = 3.0
#: Un cadre plus bas que ceci est une puce ou un bouton : seul le débordement compte.
ROW_HEIGHT = 28.0


def _is_frame(item: QQuickItem) -> bool:
    if not item.inherits("QQuickRectangle"):
        return False
    width = QQmlProperty(item, "border.width").read()
    return bool(width) and width >= 1 and (item.property("radius") or 0) >= 6 and item.width() >= 40


def _is_text(item: QQuickItem) -> bool:
    return any(item.inherits(kind) for kind in ("QQuickText", "QQuickTextInput", "QQuickTextEdit"))


def _label(item: QQuickItem) -> str:
    text = item.property("text") or item.property("placeholderText") or ""
    return f"{item.metaObject().className().split('_')[0]} {str(text)[:40]!r}"


def problems(root: QQuickItem) -> list[str]:
    """Textes collés au bord de leur cadre et éléments qui en sortent, sous ``root``."""
    found: list[str] = []

    def shown(item: QQuickItem) -> bool:
        return item.isVisible() and item.opacity() > 0 and item.width() > 0 and item.height() > 0

    def inside(frame: QQuickItem, item: QQuickItem, clipped: bool = False) -> None:
        """``clipped`` : un élément entre le cadre et ici coupe déjà ce qui dépasse (liste défilante)."""
        for child in item.childItems():
            if not shown(child):
                continue
            corner = child.mapToItem(frame, 0, 0)
            x, y, w, h = corner.x(), corner.y(), child.width(), child.height()
            if not clipped and (x < -0.5 or y < -0.5 or x + w > frame.width() + 0.5 or y + h > frame.height() + 0.5):
                found.append(f"{_label(child)} sort de son cadre : {x:.0f},{y:.0f} {w:.0f}×{h:.0f} "
                             f"dans {frame.width():.0f}×{frame.height():.0f}")
            if _is_text(child) and not clipped and frame.height() >= ROW_HEIGHT \
                    and (child.property("text") or child.property("placeholderText")):
                drawn = min(w, child.property("contentWidth") or w)
                right = frame.width() - (x + drawn)
                if x < INSET_X or right < INSET_X - 2 or y < INSET_Y:
                    found.append(f"{_label(child)} touche le bord : gauche {x:.0f}, droite {right:.0f}, haut {y:.0f}")
            if _is_frame(child):
                inside(child, child)
            else:
                inside(frame, child, clipped or child.clip())

    def walk(item: QQuickItem) -> None:
        for child in item.childItems():
            if not shown(child):
                continue
            if _is_frame(child):
                inside(child, child)
            else:
                walk(child)

    walk(root)
    return found
