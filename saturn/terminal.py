"""Ouvrir un terminal sur une commande, pour ce qui demande ``sudo``.

Saturn n'élève jamais ses propres droits : l'utilisateur voit la commande, son résultat,
et donne lui-même son mot de passe.
"""

from __future__ import annotations

import shutil
import subprocess

from saturn.i18n import tr

#: (programme, arguments placés avant la commande).
TERMINALS = (
    ("ptyxis", ("--new-window", "--")), ("kgx", ("--",)), ("gnome-terminal", ("--",)), ("konsole", ("-e",)),
    ("xfce4-terminal", ("-x",)), ("kitty", ()), ("alacritty", ("-e",)), ("foot", ()), ("wezterm", ("start", "--")),
    ("tilix", ("-e",)), ("qterminal", ("-e",)), ("xdg-terminal-exec", ()), ("x-terminal-emulator", ("-e",)), ("xterm", ("-e",)),
)
#: « "$@" » : les arguments ne sont jamais interprétés par le shell. ``$1`` : le message de fin,
#: un format ``printf`` où ``%s`` reçoit le code de sortie.
SCRIPT = (
    'done_text=$1; shift; printf "\\033[1m%s\\033[0m\\n\\n" "$*"; "$@"; code=$?; '
    'printf "\\n$done_text" "$code"; read -r _; exit $code'
)


def _done_text() -> str:
    text = tr("Done (code {code}). Press Enter to close.", code="\0")
    return text.replace("\\", "\\\\").replace("%", "%%").replace("\0", "%s")


def find() -> tuple[str, tuple[str, ...]] | None:
    for name, before in TERMINALS:
        path = shutil.which(name)
        if path:
            return path, before
    return None


def command_line(command: list[str]) -> list[str] | None:
    found = find()
    if found is None:
        return None
    return [found[0], *found[1], "/bin/sh", "-c", SCRIPT, "saturn", _done_text(), *command]


def run(command: list[str]) -> bool:
    """``False`` si aucun terminal n'est installé."""
    line = command_line(command)
    if line is None:
        return False
    subprocess.Popen(line, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return True
