"""The design of a clip, read from a stagekit style.toml.

stagekit stays the one source of colors and fonts: a clip names the
style.toml of the decks it belongs with, and this module reads it with
stagekit's own rules (its defaults and its presets from tools/theme.py), so a
change there reaches slides and videos alike. Videos are always dark, so only
[colors] counts; [colors.light] is for pages and print.

The roles keep stagekit's names, with their meaning from its design rules:
white for statements, gray_light for what comes second, gray for headings and
side text, gray_dark for lines held back, blue for references and the lead
color of the area, yellow for what matters right now, green for a check, red
sparingly. Further tables under [colors] (such as [colors.led]) are named
colors: style.color("led-red").
"""
from __future__ import annotations

import importlib.util
import os
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

ROLES = ("background", "white", "gray_light", "gray", "gray_dark", "blue", "green", "yellow", "red")


def stagekit_dir() -> Path:
    """The stagekit repository: $STAGEKIT, else the skill link, else C:/code/stagekit."""
    candidates = [Path(os.environ["STAGEKIT"])] if os.environ.get("STAGEKIT") else []
    candidates += [Path.home() / ".claude" / "skills" / "stagekit", Path("C:/code/stagekit")]
    for folder in candidates:
        if (folder / "tools" / "theme.py").is_file():
            return folder.resolve()
    raise SystemExit("stagekit not found: set STAGEKIT to the folder of the stagekit repository")


@lru_cache(None)
def _theme():
    """stagekit's tools/theme.py, loaded as a module (it runs nothing on import)."""
    spec = importlib.util.spec_from_file_location("stagekit_theme", stagekit_dir() / "tools" / "theme.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@dataclass(frozen=True)
class Style:
    colors: dict[str, str]
    named: dict[str, str] = field(default_factory=dict)
    text_font: str = "Arial"
    code_font: str = "Roboto Mono"
    source: Path | None = None

    def __getattr__(self, name):
        # style.blue, style.gray_light, … as "#rrggbb"
        colors = self.__dict__.get("colors", {})
        if name in colors:
            return colors[name]
        raise AttributeError(name)

    def color(self, name: str) -> str:
        """A role (blue) or a named color (led-red) as #rrggbb."""
        key = name.replace("-", "_")
        if key in self.colors:
            return self.colors[key]
        if name in self.named:
            return self.named[name]
        raise KeyError(f"{name}: no such color in {self.source}")


def hex_color(value: str) -> str:
    value = str(value).strip().lstrip("#")
    if len(value) != 6 or any(c not in "0123456789abcdefABCDEF" for c in value):
        raise ValueError(f"not a color: {value!r}")
    return "#" + value.upper()


def load_style(path: str | Path) -> Style:
    """A Style from a stagekit style.toml, with stagekit's preset and defaults applied."""
    path = Path(path).resolve()
    theme = _theme()
    raw = theme.with_preset(tomllib.loads(path.read_text(encoding="utf-8")), path.parent)
    table = raw.get("colors", {})
    plain = {k: v for k, v in table.items() if not isinstance(v, dict)}
    colors = {k: hex_color(v) for k, v in {**theme.DEFAULTS, **plain}.items() if k in ROLES}
    named = {f"{group}-{k}": hex_color(v) for group, values in table.items()
             if isinstance(values, dict) and group != "light" for k, v in values.items() if not isinstance(v, dict)}
    fonts = {"text": "Arial", "code": "Roboto Mono", **raw.get("fonts", {})}
    return Style(colors, named, fonts["text"], fonts["code"], path)
