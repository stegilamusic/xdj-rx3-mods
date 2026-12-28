# SPDX-License-Identifier: MPL-2.0
"""The tabs make one grid: the same lines, margins, fill and lettering in every state."""
import pathlib
import struct
import unittest

MODULES = pathlib.Path(__file__).resolve().parents[1] / 'mod/modules'
FRAME, FILL = 0x632c, 0x7bef
LEFT, RIGHT, WHOLE = (4, 86), (93, 175), (4, 175)


def read(owner, name):
    data = (MODULES / owner / 'assets' / (name + '.rgb565')).read_bytes()
    width = len(data) // 100
    pixels = struct.unpack(f'<{width * 50}H', data)
    return [pixels[row * width:(row + 1) * width] for row in range(50)]


def strips(light=''):
    """Every strip the core can show, with the plate that is filled and its two labels."""
    def pair(key, stems):
        return [a + b for a, b in zip(read('keyshift', f'key-tab-{key}{light}'),
                                      read('stems', f'stems-tab-{stems}{light}'))]
    yield pair('selected', 'none'), LEFT, ('KEY', 'STEMS')
    yield pair('none', 'selected'), RIGHT, ('KEY', 'STEMS')
    yield pair('none', 'none'), None, ('KEY', 'STEMS')
    for owner, feature, label in (('core', 'status', 'STATUS'), ('samples', 'samples', 'SAMPLES')):
        for state, plate in (('selected', LEFT), ('beatfx-selected', RIGHT), ('none-selected', None)):
            yield read(owner, f'{feature}-{state}{light}'), plate, (label, 'BEAT FX')


def edge(x, y, lines):
    """How far a pixel is from the nearest line of the grid, 0 on its outside."""
    return min(x, 179 - x, y, 49 - y, *(((abs(2 * x - 179) + 1) // 2,) if lines else ()))


def ink_columns(rows, plate):
    """Every column of a plate that holds a part of its label."""
    ground = rows[5][plate[0] + 1]
    return [x for x in range(plate[0], plate[1] + 1) if any(rows[y][x] != ground for y in range(5, 45))]


def capital_rows(rows, plate):
    """The rows a straight capital covers: the strongest upright stroke of the label."""
    ground = rows[5][plate[0] + 1] >> 5 & 0x3f
    best = max(range(plate[0], plate[1] + 1),
               key=lambda x: sum(abs((rows[y][x] >> 5 & 0x3f) - ground) for y in range(8, 42)))
    levels = {y: abs((rows[y][best] >> 5 & 0x3f) - ground) for y in range(8, 42)}
    strong = [y for y, level in levels.items() if level * 2 > max(levels.values())]
    return strong[0], strong[-1]


class TabPictureTests(unittest.TestCase):
    def check(self, rows, plate, lines, label):
        for y, row in enumerate(rows):
            for x, pixel in enumerate(row):
                if edge(x, y, lines) < 2:
                    self.assertEqual(pixel, FRAME, (label, x, y))
                elif edge(x, y, lines) < 4:
                    self.assertEqual(pixel, 0, (label, x, y))
        filled = {x for x in range(4, 176) if all(rows[y][x] == FILL for y in (4, 8, 41, 45))}
        self.assertEqual(filled, set(range(plate[0], plate[1] + 1)) if plate else set(), label)

    def test_every_tab_keeps_the_same_lines_and_margins(self):
        for rows, plate, labels in strips():
            self.check(rows, plate, True, labels)
        for owner, feature in (('keyshift', 'key'), ('stems', 'stems')):
            self.check(read(owner, f'single-{feature}-selected'), WHOLE, False, feature)
            self.check(read(owner, f'single-{feature}-none'), None, False, feature)

    def test_every_label_has_the_same_height_and_stands_in_the_middle(self):
        for light in ('', '-light'):
            for rows, _, labels in strips(light):
                for plate, label in zip((LEFT, RIGHT), labels):
                    self.assertEqual(capital_rows(rows, plate), (18, 30), (label, light))
                    columns = ink_columns(rows, plate)
                    margins = columns[0] - plate[0], plate[1] - columns[-1]
                    self.assertLessEqual(abs(margins[0] - margins[1]), 2, (label, light, margins))
                    self.assertGreaterEqual(min(margins), 2, (label, light, margins))

    def test_choosing_a_tab_changes_nothing_around_it(self):
        for light in ('', '-light'):
            none = {labels: rows for rows, plate, labels in strips(light) if plate is None}
            for rows, plate, labels in strips(light):
                if plate is None:
                    continue
                for y in range(50):
                    for x in range(180):
                        if not (plate[0] <= x <= plate[1] and 4 <= y <= 45):
                            self.assertEqual(rows[y][x], none[labels][y][x], (labels, plate, light, x, y))
            # One grey for the lines of the whole grid.
            grid = {rows[y][x] for rows in none.values() for y in range(50) for x in range(180)
                    if edge(x, y, True) < 2}
            self.assertEqual(len(grid), 1, light)


if __name__ == '__main__':
    unittest.main()
