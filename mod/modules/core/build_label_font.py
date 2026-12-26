#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Derive the compact label faces from the shipped glyph atlas, at build time.

The pad row's atlas letters a 39 px button with 16 px capitals. A strip control
is 20 px tall, like the player's own HOT CUE cells, so its label needs capitals
of 11 px and its title of 9. Both are the atlas's own white-on-black glyphs,
scaled down: no other font is involved, so a strip and a button never show two
typefaces.

The result is a C header rather than a file on the drive. It is under 6 KB, it
holds 4-bit coverage instead of colours, and the strip blends it over whatever
it has already painted.

    python3 mod/modules/core/build_label_font.py          rewrite the header
    python3 mod/modules/core/build_label_font.py --check  compare only
"""

from __future__ import annotations

import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEADER = HERE / "ui/rx3_label_font.h"

ATLAS_CAPITALS = 16
ABOVE, BELOW = 1, 3
# name, capital height, stroke weight, characters
FACES = (
    ("label", 11, 1.0, "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ+-.:/%()"),
    ("title", 9, 1.35, "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ+-"),
)


def shipped_atlas():
    sys.path.insert(0, str(ROOT))
    from app.preview.atlas import Atlas

    return Atlas.load(HERE / "assets/glyph-atlas-dark.rgb565")


def coverage(atlas, character):
    """One atlas capital as an 8-bit mask."""
    from PIL import Image
    from app.preview.atlas import PRESSED

    key = ((atlas.colour_key >> 8) & 0xF8, (atlas.colour_key >> 3) & 0xFC,
           (atlas.colour_key << 3) & 0xF8)
    cell = atlas.cell(character, PRESSED)
    raw = cell.tobytes()
    pixels = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
    values = [0 if pixel == key else pixel[1] for pixel in pixels]
    mask = Image.new("L", cell.size)
    mask.putdata([min(255, value * 255 // 252) for value in values])
    return mask


def quantise(glyph, weight):
    """4-bit rows of a mask, without the empty columns at its right."""
    width, rows = glyph.size
    values = [min(15, int(value * weight / 255 * 15 + 0.5)) for value in glyph.tobytes()]
    while width > 1 and not any(values[width - 1::width]):
        values = [value for index, value in enumerate(values) if index % width != width - 1]
        width -= 1
    return width, [values[row * width:(row + 1) * width] for row in range(rows)]


def capital(atlas, character, capitals, weight, below=BELOW):
    """An atlas capital scaled to `capitals` pixels: (character, width, advance, rows)."""
    from PIL import Image

    scale = capitals / ATLAS_CAPITALS
    rows = ABOVE + capitals + below
    top = coverage(atlas, "H").getbbox()[1]
    source = coverage(atlas, character)
    # Room for the box below to reach outside the cell.
    padded = Image.new("L", (source.width + 16, source.height + 16), 0)
    padded.paste(source, (8, 8))
    width = int(source.width * scale + 0.999) + 1
    left = 8 + atlas.ink_left - 1 / scale
    above = 8 + top - ABOVE / scale
    glyph = padded.resize(
        (width, rows), Image.LANCZOS,
        box=(left, above, min(left + width / scale, padded.width),
             min(above + rows / scale, padded.height)))
    width, lines = quantise(glyph, weight)
    return character, width, round(atlas.advance(character) * scale * 16), lines


def faces():
    """Every face as (name, rows, capitals, space, [(character, width, advance, rows of 0..15)])."""
    atlas = shipped_atlas()
    for name, capitals, weight, characters in FACES:
        yield (name, ABOVE + capitals + BELOW, capitals,
               round(atlas.space_advance * capitals / ATLAS_CAPITALS * 16),
               [capital(atlas, character, capitals, weight) for character in characters])


def render(faces, guard, include, script) -> str:
    out = ["/* SPDX-License-Identifier: MPL-2.0 */",
           f"/* Written by {script}. Do not edit. */",
           f"#ifndef {guard}", f"#define {guard}", f'#include "{include}"', ""]
    for name, rows, capitals, space, glyphs in faces:
        data, entries = bytearray(), []
        for character, width, advance, lines in glyphs:
            entries.append(f"{{{ord(character)}, {width}, {advance}, {len(data)}}}")
            for line in lines:
                line = line + [0] * (len(line) % 2)
                data += bytes(line[i] << 4 | line[i + 1] for i in range(0, len(line), 2))
        out.append(f"static const struct rx3_label_glyph rx3_{name}_glyphs[{len(entries)}] = {{")
        out += ["    " + ", ".join(entries[i:i + 4]) + "," for i in range(0, len(entries), 4)]
        out.append("};")
        out.append(f"static const uint8_t rx3_{name}_coverage[{len(data)}] = {{")
        out += ["    " + ",".join(str(value) for value in data[i:i + 24]) + ","
                for i in range(0, len(data), 24)]
        out.append("};")
        out.append(f"static const struct rx3_label_face rx3_{name}_face = "
                   f"{{{rows}, {capitals}, {space}, {len(entries)}, rx3_{name}_glyphs, rx3_{name}_coverage}};")
        out.append("")
    out.append("#endif")
    return "\n".join(out) + "\n"


def write_or_check(header, text, argv, description) -> int:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--check", action="store_true", help="fail when the header is out of date")
    arguments = parser.parse_args(argv)
    if arguments.check:
        return 0 if header.read_text(encoding="utf-8") == text else 1
    header.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(text)} characters -> {header}")
    return 0


def main(argv: list[str] | None = None) -> int:
    text = render(faces(), "RX3_LABEL_FONT_H", "../api/rx3_label.h", "build_label_font.py from the glyph atlas")
    return write_or_check(HEADER, text, argv, __doc__.splitlines()[0])


if __name__ == "__main__":
    raise SystemExit(main())
