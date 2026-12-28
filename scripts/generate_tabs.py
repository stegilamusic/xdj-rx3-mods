#!/usr/bin/env python3
"""Draw every tab picture: KEY and STEMS above, STATUS or SAMPLES and BEAT FX below.

The two strips make one grid of two by two. The frame and the lines between the
tabs are two pixels thick and stay whichever tab is chosen; the chosen one is
filled with one flat grey, two pixels inside them. The five labels are lettered
from the glyph atlas at one height, that of the player's own STATUS. The light
pictures follow from the dark ones (generate_light_tabs.py).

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
# Measured on the player's own pictures of STATUS and BEAT FX.
FRAME, FILL = (0x63, 0x65, 0x63), (0x7b, 0x7d, 0x7b)
CAPITALS, TOP = 13, 18
# The two sides mirror each other, so a half fits whatever stands beside it.
PLATES = {'left': (4, 4, 86, 45), 'right': (93, 4, 175, 45), 'whole': (4, 4, 175, 45)}
# In pixels of the atlas: closer by this much, SAMPLES fits at the common height.
CLOSER = 1
# Scaled down, the strokes come out thinner than the player's: more ink.
INK = 1.25


def asset(owner, name):
    return MODULES / owner / 'assets' / (name + '.rgb565')


class Letters:
    """The atlas's letters at the size of a tab's label."""

    def __init__(self):
        self.atlas = Atlas.load(asset('core', 'glyph-atlas-dark'))
        self.ground = self.atlas.ground(INACTIVE)
        _, self.top, _, bottom = self.coverage('H').getbbox()
        self.scale = CAPITALS / (bottom - self.top)

    def coverage(self, text):
        """The text at the atlas's own size, 0 to 255, with room all round."""
        glyphs = Image.new('RGB', (self.atlas.width(text) + 32, self.atlas.cell_height), self.ground)
        pen = 16
        for character in text:
            self.atlas.draw(glyphs, character, pen, 0, INACTIVE)
            pen += self.atlas.advance(character) - CLOSER
        ink = ImageChops.difference(glyphs, Image.new('RGB', glyphs.size, self.ground)).convert('L')
        peak = max(ink.getextrema()[1], 1)
        room = Image.new('L', (ink.width, ink.height + 16))
        room.paste(ink.point(lambda level: round(level * 255 / peak)), (0, 8))
        return room

    def label(self, text):
        """Two rows of margin above and below the capitals, for the round letters."""
        ink = self.coverage(text)
        left, _, right, _ = ink.getbbox()
        width, height = round((right - left) * self.scale) + 2, CAPITALS + 4
        x, y = left - 1 / self.scale, self.top - 2 / self.scale
        ink = ink.resize((width, height), Image.Resampling.LANCZOS,
                         (x, y, x + width / self.scale, y + height / self.scale))
        return ink.point(lambda level: min(255, round(level * INK)))


def strip(labels, chosen=None):
    """One strip: its labels by plate, and the plate that is filled."""
    picture = Image.new('RGB', (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(picture)
    draw.rectangle((0, 0, WIDTH - 1, HEIGHT - 1), outline=FRAME, width=2)
    if 'whole' not in labels:
        draw.rectangle((HALF - 1, 0, HALF, HEIGHT - 1), fill=FRAME)
    if chosen:
        draw.rectangle(PLATES[chosen], fill=FILL)
    for plate, ink in labels.items():
        left, _, right, _ = PLATES[plate]
        picture.paste((0, 0, 0) if plate == chosen else FILL,
                      ((left + right + 1 - ink.width) // 2, TOP - 2), ink)
    return picture


def write(owner, name, picture):
    asset(owner, name).write_bytes(b''.join(
        struct.pack('<H', round(red * 31 / 255) << 11 | round(green * 63 / 255) << 5 | round(blue * 31 / 255))
        for red, green, blue in picture.get_flattened_data()))


def main():
    letters = Letters()
    key, stems, status, samples, beat_fx = (
        letters.label(text) for text in ('KEY', 'STEMS', 'STATUS', 'SAMPLES', 'BEAT FX'))

    for owner, feature, label in (('core', 'status', status), ('samples', 'samples', samples)):
        for state, chosen in (('selected', 'left'), ('none-selected', None), ('beatfx-selected', 'right')):
            write(owner, f'{feature}-{state}', strip({'left': label, 'right': beat_fx}, chosen))
    for owner, feature, plate, left in (('keyshift', 'key', 'left', 0), ('stems', 'stems', 'right', HALF)):
        for state in ('none', 'selected'):
            both = strip({'left': key, 'right': stems}, plate if state == 'selected' else None)
            write(owner, f'{feature}-tab-{state}', both.crop((left, 0, left + HALF, HEIGHT)))
    # A row alone has the whole strip, with its label in the middle.
    for owner, feature, label in (('keyshift', 'key', key), ('stems', 'stems', stems)):
        for state in ('none', 'selected'):
            write(owner, f'single-{feature}-{state}',
                  strip({'whole': label}, 'whole' if state == 'selected' else None))
    generate_light_tabs.main()


if __name__ == '__main__':
    main()
