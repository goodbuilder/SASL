from __future__ import annotations

import colorsys
import re
from pathlib import Path

from Workstation.workstation_core import theme


HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{6}")


def _is_neutral_or_red(value: str) -> bool:
    red, green, blue = (int(value[index : index + 2], 16) for index in (1, 3, 5))
    hue, saturation, _value = colorsys.rgb_to_hsv(red / 255, green / 255, blue / 255)
    return saturation < 0.04 or hue < 0.04 or hue > 0.96


def _hex_colors_under(root: Path) -> set[str]:
    return {
        match.group(0).lower()
        for source_path in root.rglob("*.py")
        # Scientific figure generators under docs have their own publication
        # palettes; this gate protects the application UI's color contract.
        if not {"tests", "tools", "docs", ".venv", "__pycache__"}.intersection(
            source_path.relative_to(root).parts
        )
        for match in HEX_COLOR_RE.finditer(source_path.read_text(encoding="utf-8"))
    }


def test_workstation_theme_palette_is_neutral_or_red() -> None:
    palette = {
        name: value
        for name, value in vars(theme).items()
        if name.isupper() and isinstance(value, str) and value.startswith("#")
    }

    assert palette
    assert all(_is_neutral_or_red(value) for value in palette.values()), palette


def test_workstation_python_color_literals_are_neutral_or_red() -> None:
    workstation_root = Path(__file__).resolve().parents[1]
    colors = _hex_colors_under(workstation_root)

    assert colors
    assert all(_is_neutral_or_red(value) for value in colors), sorted(colors)


def test_theme_scan_excludes_paper_figures_but_keeps_application_colors(tmp_path) -> None:
    figures = tmp_path / "docs" / "papers"
    figures.mkdir(parents=True)
    (figures / "plot.py").write_text("COLOR = '#0072B2'\n", encoding="utf-8")
    application = tmp_path / "workspace_views"
    application.mkdir()
    widget = application / "widget.py"
    widget.write_text("COLOR = '#202020'\n", encoding="utf-8")
    assert _hex_colors_under(tmp_path) == {"#202020"}
    widget.write_text("COLOR = '#0072B2'\n", encoding="utf-8")
    assert not all(_is_neutral_or_red(value) for value in _hex_colors_under(tmp_path))
