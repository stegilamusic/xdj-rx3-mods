#!/usr/bin/env python3
"""Make every light tab picture from its dark one, as the LIGHT theme converts it.

The rest of the screen is converted on the unit, so this runs the theme's own C
rule rather than a copy of it: run it again after changing the rule or a dark
tab. The rule reads a picture as a whole, and a filled tab makes it lighten the
frame and the other label. Only the filled tab is taken from there: around it,
everything is as it is with no tab chosen.

    python3 scripts/generate_light_tabs.py [--check]
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / 'mod/modules'
HEIGHT = 50
CONVERT = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "theme-white/rx3_theme_decl.h"
#include "theme-white/rx3_theme_pixels.h"
int main(int count, char **values) {
    static uint16_t in[180 * 50], out[180];
    static struct theme_picture picture;
    unsigned int width = count > 1 ? (unsigned int)atoi(values[1]) : 0u;
    unsigned int height = count > 2 ? (unsigned int)atoi(values[2]) : 0u;
    if (!width || width > 180u || !height || height > 50u ||
        fread(in, 2, width * height, stdin) != width * height) return 1;
    theme_read_begin(&picture, in, width, height);
    for (unsigned int y = 0; y < height; y++) theme_read_row(&picture, y);
    theme_read_end(&picture);
    for (unsigned int y = 0; y < height; y++) {
        theme_light_row(&picture, y, out);
        if (fwrite(out, 2, width, stdout) != width) return 1;
    }
    return 0;
}
'''


class Converter:
    """The theme's rule, compiled once."""

    def __enter__(self):
        self.temp = tempfile.TemporaryDirectory()
        source = Path(self.temp.name) / 'convert.c'
        self.binary = source.with_suffix('')
        source.write_text(CONVERT)
        compiler = shutil.which('clang') or 'cc'
        subprocess.run([compiler, '-std=c11', '-O2', '-Wno-unused-function', '-I', str(MODULES),
                        str(source), '-o', str(self.binary)], check=True)
        return self

    def __exit__(self, *error):
        self.temp.cleanup()

    def light(self, dark: bytes) -> bytes:
        width = len(dark) // 2 // HEIGHT
        return subprocess.run([str(self.binary), str(width), str(HEIGHT)], input=dark,
                              capture_output=True, check=True).stdout


def around(name):
    """The same tabs with none chosen: samples-beatfx-selected, samples-none-selected."""
    for ending in ('-beatfx-selected', '-selected'):
        if name.endswith(ending) and not name.endswith('-none-selected'):
            stem = name[:-len(ending)]
            return stem + ('-none' if stem.startswith('single-') or stem.endswith('-tab') else '-none-selected')
    return None


def keep_around(light, dark, none_light, none_dark):
    """`light` where the two dark pictures differ, inside that box, else `none_light`."""
    row = len(dark) // HEIGHT
    changed = [at for at in range(0, len(dark), 2) if dark[at:at + 2] != none_dark[at:at + 2]]
    left, right = min(at % row for at in changed), max(at % row for at in changed) + 2
    top, bottom = changed[0] // row, changed[-1] // row
    made = bytearray(none_light)
    for y in range(top, bottom + 1):
        made[y * row + left:y * row + right] = light[y * row + left:y * row + right]
    return bytes(made)


def convert(converter, dark):
    made = converter.light(dark.read_bytes())
    name = around(dark.stem)
    if not name:
        return made
    none = dark.with_name(name + dark.suffix).read_bytes()
    return keep_around(made, dark.read_bytes(), converter.light(none), none)


def tabs():
    """Every dark tab and its light one. The glyph atlas is not a tab."""
    for dark in sorted(MODULES.glob('*/assets/*.rgb565')):
        if not dark.stem.startswith('glyph-atlas') and not dark.stem.endswith('-light'):
            yield dark, dark.with_name(dark.stem + '-light.rgb565')


def main():
    check = '--check' in sys.argv[1:]
    stale = []
    with Converter() as converter:
        for dark, light in tabs():
            made = convert(converter, dark)
            if check and (not light.is_file() or light.read_bytes() != made):
                stale.append(str(light.relative_to(ROOT)))
            elif not check:
                light.write_bytes(made)
    if stale:
        sys.exit('not what the theme makes of the dark tab: ' + ', '.join(stale))


if __name__ == '__main__':
    main()
