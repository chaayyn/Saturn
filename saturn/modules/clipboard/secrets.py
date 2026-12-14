"""Détection des contenus à ne jamais garder dans l'historique."""

from __future__ import annotations

import re
from collections.abc import Iterable

from saturn.i18n import N_

#: Formats posés par les gestionnaires de mots de passe (KeePassXC, Bitwarden…)
#: pour signaler un contenu confidentiel.
SECRET_MIME_HINTS = frozenset(
    {
        "x-kde-passwordmanagerhint",
        "application/x-nspasteboard-concealed-type",
        "x-kde-passwordmanager-hint",
    }
)

_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(pattern))
    for name, pattern in (
        (N_("private key"), r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"),
        (N_("AWS key"), r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
        (N_("GitHub token"), r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b"),
        (N_("GitLab token"), r"\bglpat-[A-Za-z0-9_-]{20,}\b"),
        (N_("Slack token"), r"\bxox[abposr]-[A-Za-z0-9-]{10,}"),
        (N_("API key"), r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}"),
        (N_("Google key"), r"\bAIza[0-9A-Za-z_-]{35}\b"),
        (N_("Stripe key"), r"\b[rs]k_live_[0-9A-Za-z]{20,}\b"),
        ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    )
)


def secret_reason(text: str = "", mimes: Iterable[str] = ()) -> str | None:
    """Raison pour laquelle le contenu est un secret (en anglais, à traduire), ou ``None``."""
    if any(mime.lower() in SECRET_MIME_HINTS for mime in mimes):
        return N_("password manager")
    if text:
        for name, pattern in _PATTERNS:
            if pattern.search(text):
                return name
    return None
