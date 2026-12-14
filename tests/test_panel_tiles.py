"""Tuiles du panneau rapide de l'îlot (extension GNOME) : le raccourci doit se lire en entier."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

EXTENSION = Path(__file__).resolve().parents[1] / "gnome-extension/saturn@chaayyn.github.com"
needs_gjs = pytest.mark.skipif(shutil.which("gjs") is None, reason="gjs absent")


def gjs(tmp_path: Path, body: str) -> dict:
    script = tmp_path / "run.js"
    script.write_text(body)
    done = subprocess.run(["gjs", "-m", str(script)], capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@needs_gjs
def test_compact_shortcut_breaks_only_after_plus(tmp_path: Path) -> None:
    data = gjs(tmp_path, f"""
import {{compactShortcut}} from 'file://{EXTENSION}/shortcuts.js';
print(JSON.stringify(['Super + Maj + R', 'Ctrl + Alt + Suppr', 'F12', '', null, 'Super + +'].map(compactShortcut)));
""")
    assert data == ["Super+​Maj+​R", "Ctrl+​Alt+​Suppr", "F12", "", "", "Super+​+"]


def _constant(name: str) -> str:
    match = re.search(rf"^const {name} = (.+?);$", (EXTENSION / "island.js").read_text(), re.M | re.S)
    assert match, name
    return match.group(1)


@needs_gjs
def test_shortcut_fits_its_tile_at_every_text_size(tmp_path: Path) -> None:
    """Le raccourci le plus large tient sur une ligne, à chaque taille de texte où chaque nombre de colonnes s'applique."""
    if subprocess.run(["fc-list", "JetBrains Mono"], capture_output=True, text=True).stdout.strip() == "":
        pytest.skip("police JetBrains Mono absente")
    css = (EXTENSION / "stylesheet.css").read_text()
    tile = re.search(r"\.saturn-panel-tile \{(.*?)\}", css, re.S).group(1)
    padding = [int(value) for value in re.search(r"padding: (\d+)px (\d+)px", tile).groups()][1]
    spacing = int(re.search(r"\.saturn-panel-row \{\s*spacing: (\d+)px", css).group(1))
    size = float(re.search(r"\.saturn-panel-shortcut \{.*?font-size: ([\d.]+)pt", css, re.S).group(1))
    panel = int(re.search(r"panel: (\d+)", _constant("WIDTHS")).group(1))
    room = int(re.search(r"export const SCROLLBAR_WIDTH = (\d+);", (EXTENSION / "ui.js").read_text()).group(1))
    columns = int(_constant("PANEL_COLUMNS"))
    limits = json.loads(_constant("PANEL_LARGE_TEXT"))
    # Pour chaque nombre de colonnes, la plus grande taille de texte qui l'utilise.
    cases = [(columns - k, limit) for k, limit in enumerate(limits)] + [(columns - len(limits), 2.0)]
    data = gjs(tmp_path, f"""
import Pango from 'gi://Pango';
import PangoCairo from 'gi://PangoCairo';
import {{compactShortcut}} from 'file://{EXTENSION}/shortcuts.js';
const context = PangoCairo.FontMap.get_default().create_context();
PangoCairo.context_set_resolution(context, 96);
const out = {{}};
for (const [columns, scale] of {json.dumps(cases)}) {{
    const width = ({panel} - 30 - {room} - (columns - 1) * {spacing}) / columns - 2 * {padding} - 2;
    const layout = Pango.Layout.new(context);
    layout.set_font_description(Pango.FontDescription.from_string(`JetBrains Mono ${{{size} * scale}}`));
    layout.set_text(compactShortcut('Super + Maj + W'), -1);
    const [, logical] = layout.get_pixel_extents();
    out[`${{columns}}@${{scale}}`] = [logical.width, Math.floor(width)];
}}
print(JSON.stringify(out));
""")
    for case, (needed, available) in data.items():
        assert needed <= available, f"{case} : {needed} px pour {available} px"
