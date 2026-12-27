# SPDX-License-Identifier: MPL-2.0
"""Every tab picture has the margins and the flat fill of the player's own tabs."""
import pathlib
import struct
import unittest

MODULES = pathlib.Path(__file__).resolve().parents[1] / 'mod/modules'
FRAME, FILL = 0x632c, 0x7bef
LEFT, RIGHT, WHOLE = (4, 89), (90, 175), (4, 175)


def read(owner, name):
    data = (MODULES / owner / 'assets' / (name + '.rgb565')).read_bytes()
    width = len(data) // 100
    pixels = struct.unpack(f'<{width * 50}H', data)
    return [pixels[row * width:(row + 1) * width] for row in range(50)]


def pair(left, right):
    return [a + b for a, b in zip(left, right)]


class TabPictureTests(unittest.TestCase):
    def check(self, rows, plate, label):
        for y, row in enumerate(rows):
            for x, pixel in enumerate(row):
                edge = min(x, 179 - x, y, 49 - y)
                if edge < 2:
                    self.assertEqual(pixel, FRAME, (label, x, y))
                elif edge < 4:
                    self.assertEqual(pixel, 0, (label, x, y))
        filled = {x for x in range(4, 176) if all(rows[y][x] == FILL for y in (4, 8, 41, 45))}
        self.assertEqual(filled, set(range(plate[0], plate[1] + 1)) if plate else set(), label)

    def test_every_tab_keeps_the_same_margins(self):
        key, stems = (lambda s: read('keyshift', 'key-tab-' + s)), (lambda s: read('stems', 'stems-tab-' + s))
        self.check(pair(key('selected'), stems('none')), LEFT, 'KEY')
        self.check(pair(key('none'), stems('selected')), RIGHT, 'STEMS')
        self.check(pair(key('none'), stems('none')), None, 'KEY and STEMS')
        self.check(read('samples', 'samples-selected'), LEFT, 'SAMPLES')
        self.check(read('samples', 'samples-beatfx-selected'), RIGHT, 'BEAT FX')
        self.check(read('samples', 'samples-none-selected'), None, 'SAMPLES and BEAT FX')
        self.check(read('core', 'status-none-selected'), None, 'STATUS and BEAT FX')
        for owner, feature in (('keyshift', 'key'), ('stems', 'stems')):
            self.check(read(owner, f'single-{feature}-selected'), WHOLE, feature)
            self.check(read(owner, f'single-{feature}-none'), None, feature)


if __name__ == '__main__':
    unittest.main()
