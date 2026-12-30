#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""make-icons.py - the program's icon, written next to this file. Needs Pillow.

A white shape on a colour of its own, for the whole family: the console on blue for the emulator, the USB drive on orange for the mods,
the crate with a record on green for the toolkit. The small sizes have a drawing of their own, on the pixel grid.
"""
import math
import os

from PIL import Image, ImageColor, ImageDraw

S = 8  # drawn this many times larger, then reduced
CORNER = 61 / 256


# Every shape is (kind, 1 white or 0 cut out, numbers). A half is the upper half of a disc.
def box(c, x, y, w, h, r=0):
    return "box", c, (x, y, w, h, r)


def disc(c, x, y, r):
    return "disc", c, (x, y, r)


def half(c, x, y, r):
    return "half", c, (x, y, r)


TOP, BOTTOM = "#ffa52b", "#ff3d4a"

# The USB drive: the plug with its contacts, four pads on the body.
FULL = [box(1, 98, 42, 60, 46, 10), box(0, 111, 57, 11, 16, 3), box(0, 134, 57, 11, 16, 3), box(1, 82, 96, 92, 118, 25)]
FULL += [box(0, x, y, 23, 23, 6) for x in (100, 133) for y in (127, 160)]
SMALL = {
    16: [box(1, 6, 2, 4, 3, .5), box(1, 4, 6, 8, 8, 2)] + [box(0, x, y, 2, 2) for x in (5, 9) for y in (8, 11)],
    20: [box(1, 6, 2, 8, 4, 1), box(1, 5, 7, 10, 11, 2.5), box(0, 8, 3, 1, 2), box(0, 11, 3, 1, 2)]
        + [box(0, x, y, 3, 3, .5) for x in (6, 11) for y in (9, 13)],
    24: [box(1, 8, 3, 8, 5, 1.5), box(1, 7, 9, 10, 12, 2.5), box(0, 9, 4, 2, 2), box(0, 13, 4, 2, 2)]
        + [box(0, x, y, 3, 3, .5) for x in (8, 13) for y in (12, 16)],
    32: [box(1, 12, 5, 8, 6, 1.5), box(1, 10, 12, 12, 15, 3), box(0, 13, 7, 2, 2), box(0, 17, 7, 2, 2)]
        + [box(0, x, y, 3, 3, .5) for x in (12, 17) for y in (16, 21)],
}


def tile_outline(size=256.0):
    """The tile on `size` units: straight sides, corners a little fuller than a quarter of a circle."""
    c = CORNER * size
    angles = [math.pi / 2 * k / 40 for k in range(41)]
    corner = [(c * (1 - math.cos(a) ** .95), c * (1 - math.sin(a) ** .95)) for a in angles]
    points = []
    for turn in range(4):
        for x, y in corner:
            for _ in range(turn):
                x, y = size - y, x
            points.append((x, y))
    return points


def icon(size):
    """The tile with the mark, `size` pixels wide."""
    n = size * S
    shapes, unit = (SMALL[size], S) if size in SMALL else (FULL, n / 256)
    mark = Image.new("L", (n, n))
    draw = ImageDraw.Draw(mark)
    for kind, white, numbers in shapes:
        x, y, *rest = [v * unit for v in numbers]
        fill = 255 * white
        if kind == "box":
            w, h, r = rest
            draw.rounded_rectangle([x, y, x + w - 1, y + h - 1], r, fill=fill)
        elif kind == "disc":
            draw.ellipse([x - rest[0], y - rest[0], x + rest[0] - 1, y + rest[0] - 1], fill=fill)
        else:
            draw.pieslice([x - rest[0], y - rest[0], x + rest[0] - 1, y + rest[0] - 1], 180, 360, fill=fill)
    top, bottom = ImageColor.getrgb(TOP), ImageColor.getrgb(BOTTOM)
    column = Image.new("RGB", (1, n))
    column.putdata([tuple(round(a + (b - a) * y / (n - 1)) for a, b in zip(top, bottom)) for y in range(n)])
    tile = column.resize((n, n))
    tile.paste("white", (0, 0), mark)
    mask = Image.new("L", (n, n))
    ImageDraw.Draw(mask).polygon([(x * S, y * S) for x, y in tile_outline(size)], fill=255)
    small = tile.resize((size, size), Image.LANCZOS).convert("RGBA")
    small.putalpha(mask.resize((size, size), Image.LANCZOS))
    return small


def svg():
    """The same drawing as a vector."""
    out = []
    for kind, white, numbers in FULL:
        fill = "#fff" if white else "#000"
        if kind == "box":
            out.append('<rect x="{:g}" y="{:g}" width="{:g}" height="{:g}" rx="{:g}" fill="{}"/>'.format(*numbers, fill))
        elif kind == "disc":
            out.append('<circle cx="{:g}" cy="{:g}" r="{:g}" fill="{}"/>'.format(*numbers, fill))
        else:
            x, y, r = numbers
            out.append(f'<path d="M{x - r:g} {y:g}a{r:g} {r:g} 0 0 1 {2 * r:g} 0z" fill="{fill}"/>')
    outline = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in tile_outline()) + "Z"
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs><linearGradient id="g" x2="0" y2="1">'
            f'<stop stop-color="{TOP}"/><stop offset="1" stop-color="{BOTTOM}"/></linearGradient><mask id="m">{"".join(out)}</mask></defs>'
            f'<path d="{outline}" fill="url(#g)"/><path d="M0 0h256v256H0z" fill="#fff" mask="url(#m)"/></svg>\n')


def framed(width, height, content, color=(0, 0, 0, 0)):
    """The icon with some room around it."""
    im = Image.new("RGBA", (width, height), color)
    im.alpha_composite(icon(content), ((width - content) // 2, (height - content) // 2))
    return im


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    sizes = (16, 20, 24, 32, 40, 48, 64, 128, 256)
    icon(256).save(os.path.join(out, "icon.ico"), sizes=[(s, s) for s in sizes], append_images=[icon(s) for s in sizes[:-1]])
    framed(1024, 1024, 824).save(os.path.join(out, "icon.icns"))  # the margin macOS's own icons have
    with open(os.path.join(out, "icon.svg"), "w", encoding="utf-8", newline="\n") as file:
        file.write(svg())
