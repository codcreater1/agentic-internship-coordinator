"""Draw the README figures: python3 scripts/draw_readme.py

Plain animated SVG in a light and a dark version, without dependencies.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

Theme = dict[str, Any]
Colors = tuple[str, str, str]
Point = Sequence[float]

OUT = Path(__file__).resolve().parents[1] / "docs" / "images"
FONT = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES: dict[str, Theme] = {
    "light": {
        "sky": ("#cddcfa", "#f3f7ff"),
        "grid": "#b7c9ee",
        "surface": "#ffffff",
        "ink": "#14203a",
        "muted": "#4c5b78",
        "hairline": "#dfe4ec",
        "accent": "#257de0",
        "trace": "#94abd8",
        "tile": ("#ffffff", "#d5dff2", "#bccae6"),
        "off": ("#e6ecf7", "#c9d4e8", "#b3c0d8"),
    },
    "dark": {
        "sky": ("#111a30", "#0d1117"),
        "grid": "#1d2946",
        "surface": "#0d1117",
        "ink": "#f0f4ff",
        "muted": "#a3b1cc",
        "hairline": "#2a2f37",
        "accent": "#338ced",
        "trace": "#3d5a8f",
        "tile": ("#24335a", "#1a2646", "#131d37"),
        "off": ("#33425f", "#27334d", "#1e283f"),
    },
}
# top, front, side
BLUE = ("#7db4f7", "#338ced", "#1f62b0")
NAVY = ("#4a5f8c", "#33466e", "#243353")
WHITE = ("#ffffff", "#f3f6fc", "#c9d3e6")
GREEN = ("#7fe0a0", "#2fb85f", "#1f8a44")
ORANGE = ("#ffb38a", "#f47230", "#bb4f18")
VIOLET = ("#b3a2f7", "#7c5fe8", "#5a40bd")
RED = ("#ffb1ad", "#e5534b", "#b3352e")
PAPER_INK, PAPER_MUTED = "#1b2333", "#5c6880"


class Scene:
    """Boxes in a fixed parallel projection: x runs right, y towards the reader, z up."""

    def __init__(
        self,
        origin: tuple[float, float],
        x: tuple[float, float] = (46, 8),
        y: tuple[float, float] = (-26, 22),
        z: float = 44,
    ) -> None:
        self.origin, self.x, self.y, self.z = origin, x, y, z

    def at(self, x: float, y: float, z: float = 0.0) -> tuple[float, float]:
        ox, oy = self.origin
        return (
            round(ox + x * self.x[0] + y * self.y[0], 1),
            round(oy + x * self.x[1] + y * self.y[1] - z * self.z, 1),
        )

    def face(self, corners: Sequence[Point], fill: str, extra: str = "") -> str:
        points = " ".join("{},{}".format(*self.at(*c)) for c in corners)
        return f'<polygon points="{points}" fill="{fill}"{extra}/>'

    def box(self, x: Point, y: Point, z: Point, colors: Colors) -> str:
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        top, front, side = colors
        return (
            self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top)
            + self.face([(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)], side)
            + self.face([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], front)
        )

    def write(
        self,
        x: float,
        y: float,
        z: float,
        words: str,
        size: float,
        fill: str,
        weight: int = 400,
        anchor: str = "start",
    ) -> str:
        """Text lying on a front face."""
        px, py = self.at(x, y, z)
        slope = round(self.x[1] / self.x[0], 3)
        return (
            f'<text transform="matrix(1 {slope} 0 1 {px} {py})" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{words}</text>'
        )

    def line(self, points: Sequence[Point], stroke: str, width: float = 2, extra: str = "") -> str:
        path = "M" + "L".join("{} {}".format(*self.at(*p)) for p in points)
        return (
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round"{extra}/>'
        )

    def trace(self, points: Sequence[Point], color: str, light: str, delay: float = 0.0) -> str:
        """A line on the floor with a light running along it."""
        pulse = (
            f' class="pulse" style="animation-delay:-{delay}s" pathLength="100" '
            'stroke-dasharray="10 90"'
        )
        return self.line(points, color, 6) + self.line(points, light, 6, pulse)


def label(point: tuple[float, float], name: str, note: str, t: Theme) -> str:
    """Upright text over an object."""
    x, y = point
    return (
        f'<text x="{x}" y="{y}" font-size="22" font-weight="700" fill="{t["ink"]}" '
        f'text-anchor="middle">{name}</text>'
        f'<text x="{x}" y="{y + 22}" font-size="17" fill="{t["muted"]}" '
        f'text-anchor="middle">{note}</text>'
    )


def person(s: Scene, x: float, y: float, colors: Colors) -> str:
    """A figure made of a box and a ball."""
    px, py = s.at(x, y, 2.05)
    return (
        s.box((x - 0.42, x + 0.42), (y - 0.3, y + 0.3), (0, 1.5), colors)
        + f'<circle cx="{px}" cy="{py}" r="19" fill="#f2c6a0"/>'
        f'<path d="M{px - 19} {py}a19 19 0 0 1 38 0q-19 -12 -38 0" fill="#4b3326"/>'
    )


STYLE = (
    ".pulse{animation:pulse 3.2s linear infinite}"
    "@keyframes pulse{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
    ".blink{animation:blink 2.4s ease-in-out infinite alternate}"
    "@keyframes blink{from{opacity:.3}to{opacity:1}}"
    ".hover{animation:hover 3s ease-in-out infinite alternate}"
    "@keyframes hover{from{transform:translateY(3px)}to{transform:translateY(-6px)}}"
)


def svg(width: float, height: int, words: str, body: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{words}" font-family="{FONT}"><style>{style}'
        "@media (prefers-reduced-motion:reduce){*{animation-play-state:paused!important}}"
        f"</style>\n{body}\n</svg>\n"
    )


def stage(t: Theme, s: Scene, height: int, parts: list[str], words: str, style: str = "") -> str:
    """A scene on a grid floor inside a rounded frame."""
    floor = []
    for i in range(-22, 23, 2):
        floor.append(s.line([(i, -13, -0.6), (i, 13, -0.6)], t["grid"], 1))
    for i in range(-13, 14, 2):
        floor.append(s.line([(-22, i, -0.6), (22, i, -0.6)], t["grid"], 1))
    body = [
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop stop-color="{t["sky"][0]}"/><stop offset="1" stop-color="{t["sky"][1]}"/>'
        f'</linearGradient><clipPath id="frame"><rect width="1200" height="{height}" rx="18"/>'
        "</clipPath></defs>",
        f'<g clip-path="url(#frame)"><rect width="1200" height="{height}" fill="url(#sky)"/>',
        *floor,
        *parts,
        "</g>",
    ]
    return svg(1200, height, words, "\n".join(body), STYLE + style)


def save(figures: dict[str, Callable[[Theme], str]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in figures.items():
        for theme, colors in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(draw(colors), encoding="utf-8")


LANES = [
    (-6.3, "INTERVIEW", "score 70+, agreement drafted", GREEN),
    (-2.1, "NEEDS INFO", "asks for exactly what is missing", BLUE),
    (2.1, "UNDER REVIEW", "score 50 to 69, or model down", ORANGE),
    (6.3, "REJECTED", "score under 50, or outside the EEA", RED),
]


def letter(s: Scene, x: float, y: float) -> str:
    """An envelope lying on the belt."""
    z = 0.12
    flap = [(x - 0.75, y - 0.5, z), (x, y + 0.1, z), (x + 0.75, y - 0.5, z)]
    return s.box((x - 0.75, x + 0.75), (y - 0.5, y + 0.5), (0, z), WHITE) + s.line(
        flap, "#8fa0be", 2.5
    )


def machine(s: Scene) -> str:
    return (
        s.box((-2.4, 0.8), (-7.2, 7.2), (-0.4, 1.5), VIOLET)
        + s.box((-1.7, 0.1), (-6.2, 6.2), (1.5, 1.8), VIOLET)
        + s.write(-0.8, 7.2, 0.62, "LangGraph", 21, "#ffffff", 800, "middle")
        + s.write(-0.8, 7.2, 0.1, "workflow", 17, "#e6e0ff", 600, "middle")
    )


def hero(t: Theme) -> str:
    s = Scene((420, 262))
    rail = ("#46526b", "#2f394e", "#263044")
    parts = [s.box((-10.5, -2.4), (-0.8, 0.8), (-0.4, 0), rail)]
    for delay in (3, 1.5, 0):
        parts.append(
            f'<g class="arrive" style="animation-delay:-{delay}s">{letter(s, -9.6, 0)}</g>'
        )
    parts.append(machine(s))
    for i, (y, name, note, colors) in enumerate(LANES):
        parts.append(s.box((0.8, 11.4), (y - 0.8, y + 0.8), (-0.4, 0), rail))
        for delay in (i * 1.1 + 0.9, i * 1.1 + 4.4):
            parts.append(
                f'<g class="leave" style="animation-delay:-{delay:.1f}s">{letter(s, 1.6, y)}</g>'
            )
        parts.append(s.box((11.0, 12.6), (y - 1.0, y + 1.0), (-0.4, 0.4), colors))
        words = f'<tspan font-weight="800">{name}</tspan>&#160;&#160;{note}'
        parts.append(s.write(1.3, y + 0.8, -0.94, words, 18, t["ink"]))
    style = (
        ".arrive{animation:arrive 4.5s linear infinite}.leave{animation:leave 7s linear infinite}"
        "@keyframes arrive{0%{transform:translate(0,0);opacity:0}10%,85%{opacity:1}"
        f"100%{{transform:translate({6.9 * s.x[0]:.0f}px,{6.9 * s.x[1]:.0f}px);opacity:0}}}}"
        "@keyframes leave{0%{transform:translate(0,0);opacity:0}8%,88%{opacity:1}"
        f"100%{{transform:translate({8.9 * s.x[0]:.0f}px,{8.9 * s.x[1]:.0f}px);opacity:0}}}}"
    )
    words = "Applications enter a workflow that sorts them into four outcomes. " + " ".join(
        f"{name.capitalize()}: {note}." for _, name, note, _ in LANES
    )
    return stage(t, s, 545, parts, words, style)


if __name__ == "__main__":
    save({"readme-hero": hero})
