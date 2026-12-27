#!/usr/bin/env python3
"""Draw every tab picture the way the player draws STATUS and BEAT FX.

A frame two pixels thick, a black gap of two inside it, and the chosen tab
filled with one flat grey, so KEY, STEMS and SAMPLES stand beside the player's
own tabs with the same margins. The lettering is read back from the pictures
with no tab chosen, and SAMPLES comes from the glyph atlas. The light pictures
follow from the dark ones (generate_light_tabs.py).

    python3 scripts/generate_tabs.py
"""
from pathlib import Path
import struct
import sys

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.preview.atlas import Atlas, INACTIVE  # noqa: E402
import generate_light_tabs  # noqa: E402

MODULES = ROOT / 'mod/modules'
WIDTH, HEIGHT, HALF = 180, 50, 90
# Measured on the player's own pictures.
FRAME, FILL = (0x63, 0x65, 0x63), (0x7b, 0x7d, 0x7b)
PLATES = {'left': (4, 4, 89, 45), 'right': (90, 4, 175, 45), 'whole': (4, 4, 175, 45)}


def asset(owner, name):
    return MODULES / owner / 'assets' / (name + '.rgb565')


def lettering(owner, name, box):
    """How much ink each pixel of a tab's label holds, 0 to 255."""
    data = asset(owner, name).read_bytes()
    picture = Image.frombytes('RGB', (len(data) // 2 // HEIGHT, HEIGHT), data, 'raw', 'BGR;16').crop(box)
    ink = Image.new('L', picture.size)
    # Green alone: the finest channel, so a picture read back gives the same ink.
    ink.putdata([min(255, round(green * 255 / FILL[1])) for _, green, _ in picture.get_flattened_data()])
    return ink


def samples():
    atlas = Atlas.load(asset('core', 'glyph-atlas-dark'))
    ground = atlas.ground(INACTIVE)
    glyphs = Image.new('RGB', (atlas.width('SAMPLES') + 16, atlas.cell_height), ground)
    atlas.draw(glyphs, 'SAMPLES', 8, 0, INACTIVE)
    ink = ImageChops.difference(glyphs, Image.new('RGB', glyphs.size, ground)).convert('L')
    ink = ink.crop(ink.getbbox()).resize((76, 15), Image.Resampling.LANCZOS)
    # Narrowed to fit, its strokes come out thinner than the player's: more ink.
    peak = max(ink.getextrema()[1], 1)
    return ink.point(lambda level: min(255, round(level * 1.5 * 255 / peak)))


def strip(labels, chosen=None):
    """One strip: labels as (ink, left, top, plate), and the plate that is filled."""
    picture = Image.new('RGB', (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(picture)
    draw.rectangle((0, 0, WIDTH - 1, HEIGHT - 1), outline=FRAME, width=2)
    if chosen:
        draw.rectangle(PLATES[chosen], fill=FILL)
    for ink, left, top, plate in labels:
        picture.paste((0, 0, 0) if plate == chosen else FILL, (left, top), ink)
    return picture


def write(owner, name, picture):
    asset(owner, name).write_bytes(b''.join(
        struct.pack('<H', round(red * 31 / 255) << 11 | round(green * 63 / 255) << 5 | round(blue * 31 / 255))
        for red, green, blue in picture.get_flattened_data()))


def main():
    key = (lettering('keyshift', 'key-tab-none', (6, 8, 86, 42)), 6, 8, 'left')
    stems = (lettering('stems', 'stems-tab-none', (4, 8, 84, 42)), HALF + 4, 8, 'right')
    status = (lettering('core', 'status-none-selected', (6, 8, 86, 42)), 6, 8, 'left')
    beat_fx = (lettering('core', 'status-none-selected', (HALF + 4, 8, HALF + 84, 42)), HALF + 4, 8, 'right')
    sample = (samples(), 9, 17, 'left')

    write('core', 'status-none-selected', strip([status, beat_fx]))
    for name, chosen in (('samples-selected', 'left'), ('samples-none-selected', None),
                         ('samples-beatfx-selected', 'right')):
        write('samples', name, strip([sample, beat_fx], chosen))
    for owner, feature, plate, left in (('keyshift', 'key', 'left', 0), ('stems', 'stems', 'right', HALF)):
        for state in ('none', 'selected'):
            half = strip([key, stems], plate if state == 'selected' else None)
            write(owner, f'{feature}-tab-{state}', half.crop((left, 0, left + HALF, HEIGHT)))
    # A row alone has the whole strip, with its label in the middle.
    for owner, feature, ink in (('keyshift', 'key', key[0]), ('stems', 'stems', stems[0])):
        ink = ink.crop((ink.getbbox()[0], 0, ink.getbbox()[2], ink.height))
        for state in ('none', 'selected'):
            write(owner, f'single-{feature}-{state}',
                  strip([(ink, (WIDTH - ink.width) // 2, 8, 'whole')], 'whole' if state == 'selected' else None))
    generate_light_tabs.main()


if __name__ == '__main__':
    main()
