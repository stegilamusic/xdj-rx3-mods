#!/usr/bin/env python3
"""Make every light tab picture from its dark one, as the LIGHT theme converts it.

KEY, STEMS and SAMPLES stand beside the player's own STATUS and BEAT FX, which
the theme converts on the unit. So this runs the theme's own C rule rather than
a copy of it: run it again after changing the rule or a dark tab.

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


def tabs():
    """Every dark tab and its light one. The glyph atlas is not a tab."""
    for light in sorted(MODULES.glob('*/assets/*-light.rgb565')):
        if light.name != 'glyph-atlas-light.rgb565':
            yield light.with_name(light.name.replace('-light.rgb565', '.rgb565')), light


def main():
    check = '--check' in sys.argv[1:]
    stale = []
    with Converter() as converter:
        for dark, light in tabs():
            made = converter.light(dark.read_bytes())
            if check and light.read_bytes() != made:
                stale.append(str(light.relative_to(ROOT)))
            elif not check:
                light.write_bytes(made)
    if stale:
        sys.exit('not what the theme makes of the dark tab: ' + ', '.join(stale))


if __name__ == '__main__':
    main()
