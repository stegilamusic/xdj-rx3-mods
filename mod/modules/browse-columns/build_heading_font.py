#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Write the lettering of the BROWSE headings, at build time.

The headings read "Track", "Artist", "Key": mixed case, 13 px capitals. The
shipped glyph atlas has capitals only, so the capitals, digits and brackets it
holds are scaled down from it and the small letters are drawn here, each as the
few strokes a sans-serif letter is made of. No font file is read, and none is
distributed.

Units: capitals stand 100 high on the line, small letters 73; y grows upwards.

    python3 mod/modules/browse-columns/build_heading_font.py          rewrite the header
    python3 mod/modules/browse-columns/build_heading_font.py --check  compare only
"""

from __future__ import annotations

import importlib.util
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
HEADER = HERE / "rx3_heading_font.h"

CAPITALS, BELOW = 13, 5
STROKE = 13
OVERSAMPLE = 16
FROM_ATLAS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# character: (advance, side bearing already inside the strokes, strokes)
STROKES = {
    "a": (77, "M12 53 C14 64 24 68 37 68 C53 68 60 61 60 50 L60 13 C60 6 63 5 70 6",
              "M60 42 C50 37 11 43 11 20 C11 9 20 5 30 5 C47 5 60 16 60 30"),
    "b": (77, "M12 0 L12 100", "M12 36 C12 16 23 5 39 5 C56 5 67 17 67 36 C67 56 56 68 39 68 C23 68 12 56 12 36"),
    "c": (69, "M61 48 C59 61 50 68 38 68 C20 68 10 56 10 36 C10 17 20 5 38 5 C50 5 60 12 61 25"),
    "d": (77, "M65 0 L65 100", "M65 36 C65 16 54 5 38 5 C21 5 10 17 10 36 C10 56 21 68 38 68 C54 68 65 56 65 36"),
    "e": (77, "M10 38 L66 38 C66 56 55 68 39 68 C21 68 10 56 10 36 C10 17 21 5 39 5 C52 5 62 11 65 23"),
    "g": (77, "M65 73 L65 -2 C65 -17 56 -24 38 -24 C24 -24 15 -19 13 -8",
              "M65 37 C65 18 54 7 38 7 C21 7 10 18 10 37 C10 56 21 68 38 68 C54 68 65 56 65 37"),
    "i": (31, "M15.5 0 L15.5 73", "M15.5 87 L15.5 100"),
    "k": (69, "M12 0 L12 100", "M61 73 L12 27", "M29 43 L63 0"),
    "l": (31, "M15.5 0 L15.5 100"),
    "m": (116, "M12 0 L12 73", "M12 44 C13 60 23 68 35 68 C49 68 58 62 58 48 L58 0",
               "M58 44 C59 60 69 68 81 68 C95 68 104 62 104 48 L104 0"),
    "n": (77, "M12 0 L12 73", "M12 42 C13 59 24 68 38 68 C55 68 64 60 64 46 L64 0"),
    "o": (77, "M10 36 C10 17 21 5 38.5 5 C56 5 67 17 67 36 C67 56 56 68 38.5 68 C21 68 10 56 10 36"),
    "p": (77, "M12 -27 L12 73", "M12 36 C12 16 23 5 39 5 C56 5 67 17 67 36 C67 56 56 68 39 68 C23 68 12 56 12 36"),
    "r": (46, "M12 0 L12 73", "M12 38 C13 58 24 69 44 66"),
    "s": (69, "M58 51 C57 63 48 68 35 68 C21 68 12 62 12 52 C12 41 23 40 35 37 C50 34 60 31 60 20 C60 10 50 5 36 5 C20 5 11 11 10 23"),
    "t": (39, "M18 92 L18 18 C18 7 24 5 36 6", "M2 68 L36 68"),
    "u": (77, "M64 0 L64 73", "M64 31 C63 14 52 5 38 5 C21 5 12 13 12 27 L12 73"),
    "v": (69, "M5 73 L34.5 3 L64 73"),
    "w": (100, "M5 73 L28 3 L50 70 L72 3 L95 73"),
    "x": (69, "M7 73 L62 0", "M62 73 L7 0"),
    "y": (69, "M5 73 L36 3", "M64 73 L35 -6 C29 -22 23 -25 10 -23"),
    "#": (77, "M20 -2 L32 102", "M45 -2 L57 102", "M6 67 L73 67", "M4 33 L71 33"),
    "[": (39, "M34 106 L15 106 L15 -22 L34 -22"),
    "]": (39, "M5 106 L24 106 L24 -22 L5 -22"),
    ".": (39, "M19 0 L19 13"),
    "-": (46, "M6 41 L40 41"),
}


def core_script():
    spec = importlib.util.spec_from_file_location(
        "rx3_build_label_font", HERE.parent / "core/build_label_font.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def flatten(path):
    """An SVG-like path (absolute M, L, C) as one polyline."""
    points, tokens = [], re.findall(r"[MLC]|-?[\d.]+", path)
    index = 0
    while index < len(tokens):
        command = tokens[index]
        count = 6 if command == "C" else 2
        numbers = [float(token) for token in tokens[index + 1:index + 1 + count]]
        index += 1 + count
        if command != "C":
            points.append((numbers[0], numbers[1]))
            continue
        (ax, ay), (bx, by, cx, cy, dx, dy) = points[-1], numbers
        for step in range(1, 25):
            t = step / 24
            u = 1 - t
            points.append((u**3 * ax + 3 * u * u * t * bx + 3 * u * t * t * cx + t**3 * dx,
                           u**3 * ay + 3 * u * u * t * by + 3 * u * t * t * cy + t**3 * dy))
    return points


def stroked(core, character):
    """A letter from its strokes: (character, width, advance, rows of 0..15)."""
    from PIL import Image, ImageDraw

    advance, *paths = STROKES[character]
    unit = CAPITALS / 100
    width = int(advance * unit + 0.999) + 3
    rows = core.ABOVE + CAPITALS + BELOW
    large = Image.new("L", (width * OVERSAMPLE, rows * OVERSAMPLE), 0)
    draw = ImageDraw.Draw(large)
    for path in paths:
        line = [((1 + x * unit) * OVERSAMPLE,
                 (core.ABOVE + CAPITALS - y * unit) * OVERSAMPLE) for x, y in flatten(path)]
        draw.line(line, fill=255, width=round(STROKE * unit * OVERSAMPLE), joint="curve")
    width, lines = core.quantise(large.resize((width, rows), Image.BOX), 1.0)
    return character, width, round(advance * unit * 16), lines


def render() -> str:
    core = core_script()
    atlas = core.shipped_atlas()
    glyphs = [core.capital(atlas, character, CAPITALS, 1.15, BELOW) for character in FROM_ATLAS]
    glyphs += [stroked(core, character) for character in sorted(STROKES)]
    face = ("heading", core.ABOVE + CAPITALS + BELOW, CAPITALS, round(38 * CAPITALS / 100 * 16), glyphs)
    return core.render([face], "RX3_HEADING_FONT_H", "../core/api/rx3_label.h", "build_heading_font.py")


def main(argv: list[str] | None = None) -> int:
    return core_script().write_or_check(HEADER, render(), argv, __doc__.splitlines()[0])


if __name__ == "__main__":
    raise SystemExit(main())
