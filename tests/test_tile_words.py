"""Tile captions never split a word, in every language (quick panel, tools grid, home tiles).

gjs loads the extension's ``wrap.js`` and the bundled Space Grotesk font, lays out every tile
label at the narrowest width a tile gets, and shrinks it the way ``keepWordsWhole`` does.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from saturn.modules.island.catalog import CATALOG

ROOT = Path(__file__).resolve().parents[1]
EXTENSION = ROOT / "gnome-extension/saturn@chaayyn.github.com"
FONT = ROOT / "assets/fonts/SpaceGrotesk[wght].ttf"
LOCALES = ROOT / "saturn/locales"
#: Text scaling factors checked: normal, GNOME's "Large Text" (1.25) and 1.5.
SCALES = (1.0, 1.1, 1.2, 1.25, 1.3, 1.4, 1.5)

pytestmark = pytest.mark.skipif(shutil.which("gjs") is None, reason="gjs absent")

SCRIPT = r"""
import Pango from 'gi://Pango';
import PangoCairo from 'gi://PangoCairo';
import {SHRINK, splitsAWord} from '%(wrap)s';

const [fontFile, casesFile] = ARGV;
const map = PangoCairo.FontMap.new();
map.add_font_file(fontFile);
const context = map.create_context();
const out = [];
for (const {text, width, scale, weight, base} of JSON.parse(new TextDecoder().decode(
        imports.gi.GLib.file_get_contents(casesFile)[1]))) {
    PangoCairo.context_set_resolution(context, 96 * scale);
    const layout = size => {
        const font = Pango.FontDescription.from_string('Space Grotesk');
        font.set_size(size * Pango.SCALE);
        font.set_weight(weight);
        const result = Pango.Layout.new(context);
        result.set_font_description(font);
        result.set_width(Math.floor(width * Pango.SCALE));
        result.set_wrap(Pango.WrapMode.WORD_CHAR);
        result.set_text(text, -1);
        return result;
    };
    const first = splitsAWord(layout(base), text);
    let size = base;
    if (first) {
        const fits = SHRINK.find(step => !splitsAWord(layout(base * step), text));
        size = base * (fits ?? SHRINK[SHRINK.length - 1]);
    }
    const family = map.load_font(context, layout(size).get_font_description()).describe().get_family();
    out.push({text, width, scale, first, size, split: splitsAWord(layout(size), text), family});
}
print(JSON.stringify(out));
"""


def _number(pattern: str, text: str) -> float:
    found = re.search(pattern, text, re.S)
    assert found, f"not found: {pattern}"
    return float(found.group(1))


def widths() -> dict[str, float]:
    """Room for a caption, in pixels, from the extension's own sizes (narrowest case)."""
    island = (EXTENSION / "island.js").read_text()
    css = (EXTENSION / "stylesheet.css").read_text()
    panel = _number(r"panel: (\d+)", island) - 30 - _number(r"SCROLLBAR_WIDTH = (\d+)", (EXTENSION / "ui.js").read_text())
    spacing = _number(r"\.saturn-panel-row \{\s*spacing: (\d+)px", css)
    tile = re.search(r"\.saturn-panel-tile \{[^}]*padding: \d+px (\d+)px", css, re.S)
    inset = 2 * float(tile.group(1)) + 2  # padding left and right, 1 px border each side
    tool = _number(r"\.saturn-tool-grid \{\s*width: (\d+)px", css) - 2 * _number(r"\.saturn-tool \{[^}]*padding: \d+px (\d+)px", css)
    columns = int(_number(r"PANEL_COLUMNS = (\d+)", island))
    limits = [float(x) for x in re.search(r"PANEL_LARGE_TEXT = \[([^\]]*)\]", island).group(1).split(",")]
    # Home page: up to 5 tiles side by side across the page, inside its side padding.
    home = _number(r"home: (\d+)", island) - 2 * _number(r"\.saturn-island-page \{\s*padding: \d+px (\d+)px", css)
    most = int(_number(r"TILE_COLUMNS = (\d+)", island))
    tile_limits = [float(x) for x in re.search(r"TILE_LARGE_TEXT = \[([^\]]*)\]", island).group(1).split(",")]
    padding = 2 * _number(r"\.saturn-tool \{[^}]*padding: \d+px (\d+)px", css)
    result = {"tool": tool}
    for scale in SCALES:
        result[f"tile {scale}"] = home / (most - sum(scale > limit for limit in tile_limits)) - padding
    for scale in SCALES:
        count = columns - sum(scale > limit for limit in limits)
        result[f"panel {scale}"] = (panel - spacing * (count - 1)) / count - inset
    return result


def labels() -> list[tuple[str, str, frozenset[str]]]:
    """Every tile caption, in English and in each translation, with the places it shows in."""
    found = []
    catalogs = {"en": {}} | {path.stem: json.loads(path.read_text()).get("strings", {})
                             for path in sorted(LOCALES.glob("*.json"))}
    for item in CATALOG:
        places = item.places & {"tile", "panel", "tool"}
        for strings in catalogs.values():
            if places and (item.label in strings or not strings):
                found.append((item.label, strings.get(item.label, item.label), places))
    return found


def run(tmp_path: Path, cases: list[dict]) -> list[dict]:
    script = tmp_path / "fit.js"
    script.write_text(SCRIPT % {"wrap": (EXTENSION / "wrap.js").as_uri()})
    data = tmp_path / "cases.json"
    data.write_text(json.dumps(cases))
    done = subprocess.run(["gjs", "-m", str(script), str(FONT), str(data)], capture_output=True, text=True,
                          timeout=120, check=True)
    return json.loads(done.stdout)


def test_no_tile_caption_splits_a_word(tmp_path: Path) -> None:
    room = widths()
    cases = []
    for _source, text, places in labels():
        for scale in SCALES:
            if "panel" in places:
                cases.append({"text": text, "width": room[f"panel {scale}"], "scale": scale, "weight": 600, "base": 9})
            # Home tiles and tools grid of the island: .saturn-island .saturn-tool-label, 9.5 pt.
            if "tile" in places:
                cases.append({"text": text, "width": room[f"tile {scale}"], "scale": scale, "weight": 600, "base": 9.5})
            if "tool" in places:
                cases.append({"text": text, "width": room["tool"], "scale": scale, "weight": 600, "base": 9.5})
    results = run(tmp_path, cases)
    assert {r["family"] for r in results} == {"Space Grotesk"}, "the bundled font was not used"
    broken = [f"{r['text']!r} at {r['width']:.0f} px, text ×{r['scale']}" for r in results if r["split"]]
    assert not broken, "captions that still split a word:\n" + "\n".join(broken)


def test_home_row_matches_the_daemon_limit() -> None:
    """The extension lays out as many home tiles per row as the daemon allows on the home page."""
    island = (EXTENSION / "island.js").read_text()
    most = re.search(r'"tiles": \(TILE, (\d+)\)', (ROOT / "saturn/modules/island/catalog.py").read_text()).group(1)
    assert _number(r"TILE_COLUMNS = (\d+)", island) == int(most)


def test_the_old_cut_is_detected(tmp_path: Path) -> None:
    """At 9 pt, "Temperatures" is one pixel too wide for a quick panel tile when the panel scrolls."""
    room = widths()["panel 1.0"]
    [result] = run(tmp_path, [{"text": "Temperatures", "width": room, "scale": 1.0, "weight": 600, "base": 9}])
    assert result["first"] and not result["split"] and result["size"] == 8.5
