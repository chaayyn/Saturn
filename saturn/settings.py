"""Description typée des réglages d'un module, avec validation."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from saturn.errors import InvalidSettingError
from saturn.i18n import N_, tr, translated


class SettingType(StrEnum):
    BOOL = "bool"
    INT = "int"
    FLOAT = "float"
    STRING = "string"
    CHOICE = "choice"
    STRING_LIST = "string_list"
    #: Combinaison de touches façon GNOME (« <Super><Shift>r ») ; vide = aucune.
    SHORTCUT = "shortcut"


#: Signature D-Bus de chaque type, utilisée pour sérialiser les valeurs.
DBUS_SIGNATURES: dict[SettingType, str] = {
    SettingType.BOOL: "b",
    SettingType.INT: "x",
    SettingType.FLOAT: "d",
    SettingType.STRING: "s",
    SettingType.CHOICE: "s",
    SettingType.STRING_LIST: "as",
    SettingType.SHORTCUT: "s",
}


@dataclass(frozen=True)
class Setting:
    """Un réglage exposé par un module.

    ``default`` est validé à la création : un manifeste incohérent échoue
    immédiatement plutôt qu'au premier accès.
    """

    key: str
    type: SettingType
    default: Any
    label: str
    description: str = ""
    choices: tuple[str, ...] = ()
    #: Libellés affichés, dans le même ordre (les valeurs par défaut).
    choice_labels: tuple[str, ...] = ()
    #: Réglé autrement que par une ligne de réglage (éditeur visuel).
    hidden: bool = False
    minimum: float | None = None
    maximum: float | None = None
    _normalized_default: Any = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.key.isidentifier():
            raise ValueError(f"Invalid setting key: {self.key!r}")
        if self.type is SettingType.CHOICE and not self.choices:
            raise ValueError(f"Setting {self.key!r} of type choice has no choices")
        try:
            normalized = self.validate(self.default)
        except InvalidSettingError as exc:
            raise ValueError(f"Invalid default value for {self.key!r}: {exc}") from exc
        object.__setattr__(self, "_normalized_default", normalized)

    @property
    def dbus_signature(self) -> str:
        return DBUS_SIGNATURES[self.type]

    def default_value(self) -> Any:
        """Copie de la valeur par défaut (les listes ne sont jamais partagées)."""
        value = self._normalized_default
        return list(value) if isinstance(value, list) else value

    def validate(self, value: Any) -> Any:
        """Retourne ``value`` normalisée, ou lève :class:`InvalidSettingError`."""
        match self.type:
            case SettingType.BOOL:
                if not isinstance(value, bool):
                    raise self._error(value, N_("a boolean"))
                return value
            case SettingType.INT:
                if isinstance(value, bool) or not isinstance(value, int):
                    raise self._error(value, N_("an integer"))
                self._check_range(value)
                return value
            case SettingType.FLOAT:
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise self._error(value, N_("a number"))
                value = float(value)
                if not math.isfinite(value):
                    raise self._error(value, N_("a finite number"))
                self._check_range(value)
                return value
            case SettingType.STRING:
                if not isinstance(value, str):
                    raise self._error(value, N_("text value"))
                return value
            case SettingType.CHOICE:
                if value not in self.choices:
                    raise self._error(value, tr("one of {values}", values=", ".join(self.choices)))
                return value
            case SettingType.STRING_LIST:
                if not isinstance(value, (list, tuple)) or not all(
                    isinstance(item, str) for item in value
                ):
                    raise self._error(value, N_("a list of texts"))
                return list(value)
            case SettingType.SHORTCUT:
                from saturn import shortcuts  # noqa: PLC0415 - shortcuts importe ce module

                if not isinstance(value, str) or not shortcuts.is_valid(value) or not shortcuts.usable(value):
                    raise self._error(value, N_("a combination with Super, Ctrl or Alt (“<Super><Shift>r”), or nothing"))
                return value
        raise AssertionError(f"Unhandled setting type: {self.type}")  # pragma: no cover

    def describe(self) -> dict[str, Any]:
        """Description sérialisable (pour l'interface)."""
        info: dict[str, Any] = {
            "key": self.key,
            "type": str(self.type),
            "label": translated(self.label),
            "description": translated(self.description) if self.description else "",
            "default": self.default_value(),
        }
        if self.hidden:
            info["hidden"] = True
        if self.choices:
            info["choices"] = list(self.choices)
            info["choice_labels"] = [translated(label) for label in self.choice_labels or self.choices]
        if self.minimum is not None:
            info["minimum"] = float(self.minimum)
        if self.maximum is not None:
            info["maximum"] = float(self.maximum)
        return info

    def _check_range(self, value: float) -> None:
        if self.minimum is not None and value < self.minimum:
            raise InvalidSettingError(tr("{key}: {value} is below the minimum {minimum}", key=self.key, value=value, minimum=self.minimum))
        if self.maximum is not None and value > self.maximum:
            raise InvalidSettingError(tr("{key}: {value} is above the maximum {maximum}", key=self.key, value=value, maximum=self.maximum))

    def _error(self, value: Any, expected: str) -> InvalidSettingError:
        return InvalidSettingError(
            tr("{key}: {value} is invalid, expected {expected}", key=self.key, value=repr(value), expected=translated(expected))
        )
