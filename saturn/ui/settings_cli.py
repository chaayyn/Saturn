"""``saturn --export-settings`` / ``--import-settings`` : réglages en fichier, pour les dotfiles."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, TextIO

from gi.repository import Gio, GLib

from saturn import BUS_NAME, INTERFACE, OBJECT_PATH, i18n
from saturn.i18n import tr, trn

MAX_BYTES = 1_000_000


def _call(connection: Gio.DBusConnection, method: str, args: GLib.Variant | None) -> Any:
    reply = connection.call_sync(BUS_NAME, OBJECT_PATH, INTERFACE, method, args, None,
                                 Gio.DBusCallFlags.NONE, 60000, None)
    return reply.unpack()[0]


def follow_language(connection: Gio.DBusConnection) -> None:
    """Prints in the language chosen in Saturn (English if the daemon cannot tell)."""
    try:
        i18n.set_language(str(_call(connection, "GetLanguage", None)))
    except GLib.Error:
        pass


def _error(exc: GLib.Error) -> str:
    return Gio.DBusError.strip_remote_error(exc) or exc.message


def export_settings(connection: Gio.DBusConnection, target: str, out: TextIO = sys.stdout) -> int:
    try:
        text = _call(connection, "ExportSettings", None)
    except GLib.Error as exc:
        print(tr("Export failed: {error}", error=_error(exc)), file=sys.stderr)
        return 1
    if target == "-":
        out.write(text)
        return 0
    try:
        Path(target).expanduser().write_text(text, encoding="utf-8")
    except OSError as exc:
        print(tr("Export failed: {error}", error=exc.strerror), file=sys.stderr)
        return 1
    print(tr("Settings exported to {file}", file=target), file=out)
    return 0


def describe(summary: dict[str, Any]) -> list[str]:
    lines = []
    if summary["enable"]:
        lines.append("  " + tr("turned on: {features}", features=", ".join(summary["enable"])))
    if summary["disable"]:
        lines.append("  " + tr("turned off: {features}", features=", ".join(summary["disable"])))
    if summary["settings"]:
        lines.append("  " + tr("changed settings: {count}", count=summary["settings"]))
    lines += ["  " + tr("skipped: {item}", item=item) for item in summary["skipped"]]
    return lines


def import_settings(connection: Gio.DBusConnection, source: str, *, yes: bool, out: TextIO = sys.stdout,
                    ask: Any = input, interactive: bool | None = None) -> int:
    """Montre d'abord ce qui changera ; applique avec ``--yes`` ou après confirmation."""
    try:
        handle = sys.stdin.buffer if source == "-" else open(Path(source).expanduser(), "rb")
        with handle:
            text = handle.read(MAX_BYTES + 1).decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(tr("Unreadable file: {error}", error=getattr(exc, "strerror", None) or exc), file=sys.stderr)
        return 1
    try:
        preview = _call(connection, "ImportSettings", GLib.Variant("(sb)", (text, False)))
    except GLib.Error as exc:
        print(tr("Import failed: {error}", error=_error(exc)), file=sys.stderr)
        return 1
    print(trn("{n} change|{n} changes", int(preview["changes"])), file=out)
    for line in describe(preview):
        print(line, file=out)
    if not preview["changes"]:
        return 0
    if not yes:
        if interactive is None:
            interactive = sys.stdin.isatty() and source != "-"
        if not interactive:
            print(tr("Nothing is applied without --yes."), file=out)
            return 2
        if ask(tr("Apply? [y/N] ")).strip().lower() not in ("o", "oui", "y", "yes"):  # i18n: input
            print(tr("Cancelled."), file=out)
            return 2
    try:
        done = _call(connection, "ImportSettings", GLib.Variant("(sb)", (text, True)))
    except GLib.Error as exc:
        print(tr("Import failed: {error}", error=_error(exc)), file=sys.stderr)
        return 1
    print(trn("{n} change applied|{n} changes applied", int(done["changes"])), file=out)
    return 0
