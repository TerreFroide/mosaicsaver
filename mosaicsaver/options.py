# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Structure de toutes les options (les textes sont dans locales/*.py :
clés opt.<id>.label et opt.<id>.help, tab.<nom>.title et tab.<nom>.desc)."""
from dataclasses import dataclass, field

from .i18n import tr


@dataclass
class Opt:
    section: str | None      # table TOML (None = racine)
    key: str
    kind: str                # dirs | bool | int | float | list | choice | enum
    min: float = 0
    max: float = 100
    step: float = 1
    choices: list = field(default_factory=list)
    unit: str = ""           # clé de traduction de l'unité (unit.s, unit.px...)

    @property
    def id(self):
        return f"{self.section}.{self.key}" if self.section else self.key

    @property
    def label(self):
        return tr(f"opt.{self.id}.label")

    @property
    def help(self):
        return tr(f"opt.{self.id}.help")

    def choice_label(self, value):
        return tr(f"opt.{self.id}.{value}")

    @property
    def suffix(self):
        return " " + tr(self.unit) if self.unit else ""


TABS = [
    ("images", [
        Opt(None, "directories", "dirs"),
        Opt(None, "recursive", "bool"),
        Opt(None, "extensions", "list"),
    ]),
    ("display", [
        Opt("display", "hold_seconds", "float", 0, 600, 0.5, unit="unit.s"),
        Opt("display", "zoom_seconds", "float", 2, 600, 0.5, unit="unit.s"),
        Opt("display", "grid_size", "int", 16, 512, 8, unit="unit.cells"),
        Opt("display", "fps", "int", 15, 240, 5, unit="unit.fps"),
        Opt("display", "multi_monitor", "enum", choices=["mosaic", "black", "primary"]),
        Opt("display", "pixel_visible", "float", 2, 100, 1, unit="unit.px"),
        Opt("display", "tiles_start", "float", 4, 400, 1, unit="unit.px"),
        Opt("display", "tiles_full", "float", 5, 800, 1, unit="unit.px"),
    ]),
    ("mosaic", [
        Opt("mosaic", "max_tiles", "int", 10, 5000, 10),
        Opt("mosaic", "adaptive", "bool"),
        Opt("mosaic", "tile_resolution", "int", 64, 1024, 32, unit="unit.px"),
        Opt("mosaic", "candidates", "int", 1, 50, 1),
        Opt("mosaic", "recent_exclusion", "int", 0, 1000, 1),
        Opt("mosaic", "min_color_jump", "float", 0, 80, 1),
        Opt("mosaic", "prefer_detail", "float", 0, 1, 0.05),
        Opt("mosaic", "min_contrast", "float", 0, 80, 1),
        Opt("mosaic", "escape_stuck", "bool"),
        Opt("mosaic", "loader_threads", "int", 1, 32, 1),
    ]),
    ("color", [
        Opt("color", "tolerance", "float", 0, 100, 0.5),
        Opt("color", "correction", "float", 0, 1, 0.05),
        Opt("color", "fade_seconds", "float", 0, 60, 0.5, unit="unit.s"),
    ]),
    ("index", [
        Opt("index", "workers", "int", 0, 256, 1),
        Opt("index", "aspect", "choice",
            choices=["auto", "16:9", "16:10", "21:9", "32:9", "4:3", "3:2"]),
        Opt("index", "thumb_size", "int", 64, 2048, 32, unit="unit.px"),
        Opt("index", "auto_hours", "float", 0, 720, 1, unit="unit.h"),
    ]),
    ("startup", [
        Opt("daemon", "idle_minutes", "float", 0.5, 240, 0.5, unit="unit.min"),
        Opt("daemon", "lock_on_exit", "bool"),
    ]),
]

ALL = [o for _, opts in TABS for o in opts]
BY_ID = {o.id: o for o in ALL}


def help_html():
    """Référence de toutes les options, en HTML, dans la langue courante."""
    out = []
    for name, opts in TABS:
        out.append(f"<h3>{tr(f'tab.{name}.title')}</h3>"
                   f"<p><i>{tr(f'tab.{name}.desc')}</i></p><dl>")
        for o in opts:
            out.append(f"<dt><b>{o.label}</b> <code>{o.id}</code></dt><dd>{o.help}</dd>")
        out.append("</dl>")
    return "\n".join(out)
