# SPDX-License-Identifier: MPL-2.0
"""What the light theme makes of a stock picture, a fill and the waveform pane."""
import pathlib
import subprocess
import sys
import unittest

from tests import test_framework as harness
from tests.test_runtime_transitions import function

ROOT = pathlib.Path(__file__).resolve().parents[1]
FEATURE = ROOT / 'mod/modules/theme-white/rx3_theme_feature.h'
FLAGS = ('-Wno-unused-function', '-Wno-unused-variable')
THEME = r'''
#include "core/api/rx3_module_api.h"
#include "theme-white/rx3_theme_decl.h"
#include "theme-white/rx3_theme_pixels.h"
static void log_line(const char *text) { (void)text; }
static const struct rx3_services *rx3_framework;
static uint16_t pixels[256 * 256], out[256 * 256];
static struct theme_picture picture;
static unsigned width, height;
static uint16_t grey(unsigned level) { return theme_pack(level, level, level); }
static void sheet(unsigned w, unsigned h, uint16_t colour) {
    width = w; height = h;
    for (unsigned i = 0; i < w * h; i++) pixels[i] = colour;
}
static void block(unsigned x, unsigned y, unsigned w, unsigned h, uint16_t colour) {
    for (unsigned j = y; j < y + h; j++) for (unsigned i = x; i < x + w; i++) pixels[j * width + i] = colour;
}
static void convert(void) {
    theme_read_begin(&picture, pixels, width, height);
    for (unsigned y = 0; y < height; y++) theme_read_row(&picture, y);
    theme_read_end(&picture);
    for (unsigned y = 0; y < height; y++) theme_light_row(&picture, y, out + y * width);
}
static uint16_t at(unsigned x, unsigned y) { return out[y * width + x]; }
static unsigned level(uint16_t pixel) {
    unsigned r, g, b; theme_unpack(pixel, &r, &g, &b); return theme_luma(r, g, b);
}
'''


class ThemePixelTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_surfaces_keep_their_order_and_never_become_the_key(self):
        self.run_units(THEME + function(FEATURE, 'theme_fill') + r'''
int main(void) {
    /* Black is the ground; what is raised above it gets lighter, up to white. */
    assert(theme_surface(0) == THEME_GROUND && theme_surface(THEME_SURFACE_TOP) == 0xff);
    for (unsigned i = 1; i <= THEME_SURFACE_TOP; i++) assert(theme_surface(i) >= theme_surface(i - 1));
    /* Highlights are greys apart from every surface; past them, ink. */
    for (unsigned i = THEME_SURFACE_TOP + 1; i <= THEME_HIGHLIGHT_TOP; i++)
        assert(theme_surface(i) < THEME_GROUND && theme_surface(i) >= 0xa0);
    for (unsigned i = THEME_HIGHLIGHT_TOP + 2; i < 256; i++) assert(theme_surface(i) <= theme_surface(i - 1));
    assert(!theme_surface(255));
    for (unsigned i = 0; i < 256; i++) assert(theme_neutral_ink(i) <= THEME_INK_LIGHTEST);
    /* The key passes through every rule, and no colour turns into it. */
    sheet(256, 256, 0);
    for (unsigned i = 0; i < 65536; i++) pixels[i] = (uint16_t)i;
    convert();
    for (unsigned i = 0; i < 65536; i++) {
        assert((out[i] == COLOUR_KEY) == (i == COLOUR_KEY));
        assert((theme_pixel_dark((uint16_t)i) == COLOUR_KEY) == (i == COLOUR_KEY));
    }
    for (unsigned r = 0; r < 256; r += 8) for (unsigned b = 0; b < 256; b += 8)
        assert(theme_pack(r, 0, b) != COLOUR_KEY);
    /* A fill lands where the same grey lands in a picture; a colour stays. */
    for (unsigned i = 0; i < 32; i++) {
        unsigned fill = i << 16 | (i << 1 | i >> 4) << 8 | i, made = theme_fill(fill, 1, 1);
        uint16_t pixel = (uint16_t)(made >> 16 << 11 | (made >> 8 & 63) << 5 | (made & 31));
        sheet(40, 40, (uint16_t)(i << 11 | (i << 1 | i >> 4) << 5 | i)); convert();
        assert(pixel == at(5, 5));
    }
    assert(theme_fill(0x1f0000u, 1, 1) == 0x1f0000u && theme_fill(0x00001fu, 1, 1) == 0x00001fu);
    return 0;
}
''', [], FLAGS)

    def test_a_label_joins_the_panel_it_stands_on(self):
        self.run_units(THEME + r'''
int main(void) {
    /* Grey lettering on black, with one step of soft edge. */
    sheet(90, 30, 0);
    for (unsigned x = 10; x < 70; x += 8) { block(x, 8, 3, 14, grey(0xc8)); block(x + 3, 8, 1, 14, grey(0x60)); }
    convert();
    assert(level(at(0, 0)) == level(grey(THEME_GROUND)));
    assert(level(at(11, 12)) <= THEME_INK_LIGHTEST);
    assert(level(at(13, 12)) > level(at(11, 12)) && level(at(13, 12)) < level(at(0, 0)));
    /* The same lettering on a raised panel: the panel goes where a fill does. */
    sheet(90, 30, grey(0x28));
    for (unsigned x = 10; x < 70; x += 8) block(x, 8, 3, 14, 0xffff);
    convert();
    assert(at(0, 0) == grey(theme_surface(0x28)) && level(at(11, 12)) < 16);
    /* Lettering that floats on nothing. */
    sheet(90, 30, COLOUR_KEY);
    for (unsigned x = 10; x < 70; x += 8) block(x, 8, 3, 14, 0xffff);
    convert();
    assert(at(0, 0) == COLOUR_KEY && !at(11, 12));
    /* A pressed key: dark on a mid grey, light on dark once converted. */
    sheet(90, 30, grey(0x80));
    for (unsigned x = 10; x < 70; x += 8) block(x, 8, 3, 14, 0);
    convert();
    assert(level(at(11, 12)) > level(at(0, 0)) + 0x40);
    return 0;
}
''', [], FLAGS)

    def test_coloured_tags_keep_what_stands_on_them(self):
        self.run_units(THEME + r'''
int main(void) {
    /* A pad: a dark panel with a coloured tag and a black letter on it. */
    sheet(60, 40, grey(0x20));
    block(8, 6, 20, 16, 0xfd20); block(14, 9, 3, 10, 0); block(40, 9, 3, 10, 0xffff);
    convert();
    assert(picture.boxes == 1);
    for (unsigned y = 6; y < 22; y++) for (unsigned x = 8; x < 28; x++) assert(at(x, y) == pixels[y * 60 + x]);
    assert(level(at(0, 0)) > 0xd0 && level(at(41, 12)) < 16);
    /* An outline is no tag: what it surrounds is converted. */
    sheet(60, 40, 0);
    block(8, 6, 30, 1, 0xf800); block(8, 27, 30, 1, 0xf800); block(8, 6, 1, 22, 0xf800); block(37, 6, 1, 22, 0xf800);
    convert(); assert(!picture.boxes && level(at(20, 15)) > 0xd0);
    /* A row icon painted on a colour from edge to edge is one tag. */
    sheet(28, 26, 0x02bf); block(10, 0, 6, 26, 0xffff);
    convert(); assert(picture.boxes == 1);
    for (unsigned i = 0; i < 28u * 26u; i++) assert(out[i] == pixels[i]);
    /* More tags than one picture can hold: the rest are plain colour. */
    sheet(200, 40, 0);
    for (unsigned i = 0; i < 12; i++) block(2 + i * 16, 4, 12, 12, 0xf800);
    convert(); assert(picture.boxes == THEME_BOXES);
    return 0;
}
''', [], FLAGS)

    def test_coloured_lettering_is_darkened_and_loses_its_black_rim(self):
        self.run_units(THEME + r'''
int main(void) {
    /* Thin yellow strokes over black, with half-covered edges. */
    sheet(90, 30, 0);
    for (unsigned x = 10; x < 70; x += 8) { block(x, 8, 3, 14, 0xffe0); block(x + 3, 8, 1, 14, 0x7be0); }
    convert();
    assert(!picture.solid);
    unsigned r, g, b; theme_unpack(at(11, 12), &r, &g, &b);
    assert(r > 0x40 && r < 0xa0 && g > 0x40 && g < 0xa0 && b < 0x20);
    unsigned er, eg, eb; theme_unpack(at(13, 12), &er, &eg, &eb);
    assert(er > r && eg > g && eb > b && er < THEME_GROUND);
    /* A level bar or a triangle is a shape: it keeps its colour. */
    sheet(90, 30, 0); block(10, 8, 20, 14, 0x07e0);
    sheet(90, 30, 0); block(10, 5, 7, 20, 0x07e0);
    convert(); assert(picture.solid && at(12, 12) == 0x07e0);
    return 0;
}
''', [], FLAGS)

    def test_waveform_pane_turns_neutrals_and_keeps_the_colours(self):
        self.run_units(THEME + '#include "theme-white/rx3_theme_pane.h"\n' + r'''
static uint16_t pane[4096], strip[THEME_PANE_STRIDE * THEME_PANE_MARK_ROWS];
int main(void) {
    theme_pane_prepare();
    theme_pane_fill(pane, 4096);
    for (unsigned i = 0; i < 4096; i++) assert(pane[i] == THEME_PANE_GROUND);
    static const uint16_t colours[] = {0xf800, 0x07e0, 0x001f, 0xfd20, 0x02bf, 0xffe0};
    memcpy(pane, colours, sizeof(colours));
    pane[10] = 0xffff; pane[11] = 0; pane[12] = grey(0x20); pane[13] = THEME_PANE_MARKED; pane[14] = 0x000a | 10u << 5;
    theme_pane_convert(pane, 4096);
    for (unsigned i = 0; i < 6; i++) assert(pane[i] == colours[i]);
    /* The white band and the beat ticks turn dark, a dim stretch stays dim. */
    assert(pane[10] == 0 && pane[11] == grey(THEME_GROUND));
    assert(level(pane[12]) < THEME_GROUND && level(pane[12]) > 0xa0);
    assert(pane[13] == THEME_PANE_MARKED_LIGHT && pane[14] == (0x000a | 10u << 5));
    assert(pane[100] == THEME_PANE_GROUND);
    /* A cue mark's letter is black, which the strips call empty. */
    for (unsigned y = 2; y < 16; y++) for (unsigned x = 100; x < 118; x++) strip[y * THEME_PANE_STRIDE + x] = 0x07e0;
    for (unsigned y = 5; y < 12; y++) strip[y * THEME_PANE_STRIDE + 108] = 0;
    theme_pane_letters(strip);
    for (unsigned y = 5; y < 12; y++) assert(strip[y * THEME_PANE_STRIDE + 108] == THEME_PANE_MARK_INK);
    /* Outside the mark, and in the open space over it, nothing is painted. */
    assert(!strip[8 * THEME_PANE_STRIDE + 99] && !strip[8 * THEME_PANE_STRIDE + 118] && !strip[108]);
    /* Two marks side by side are not one mark with a hole. */
    memset(strip, 0, sizeof(strip));
    for (unsigned y = 2; y < 16; y++) for (unsigned x = 0; x < 6; x++) {
        strip[y * THEME_PANE_STRIDE + 200 + x] = 0xf800; strip[y * THEME_PANE_STRIDE + 210 + x] = 0xf800; }
    theme_pane_letters(strip);
    for (unsigned y = 0; y < 16; y++) for (unsigned x = 206; x < 210; x++) assert(!strip[y * THEME_PANE_STRIDE + x]);
    return 0;
}
''', [], FLAGS)

    def test_the_shade_behind_the_wave_is_left_out_and_put_back(self):
        self.run_units(THEME + r'''
static uint32_t code[2]; static unsigned writes;
static int write_guarded(unsigned long address, const void *held, const void *wanted, unsigned length) {
    if (length != 4 || memcmp((void *)address, held, 4)) return 0;
    memcpy((void *)address, wanted, 4); writes++; return 1;
}
#undef THEME_PANE_SHADE_BLUE
#undef THEME_PANE_SHADE_RGB
#define THEME_PANE_SHADE_BLUE ((unsigned long)&code[0])
#define THEME_PANE_SHADE_RGB ((unsigned long)&code[1])
static const struct rx3_services services = {.write_guarded = write_guarded};
#include "theme-white/rx3_theme_pane.h"
int main(void) {
    rx3_framework = &services;
    code[0] = code[1] = THEME_PANE_SHADE_DRAWN;
    assert(theme_pane_flat(1) && writes == 2 && code[0] == THEME_PANE_SHADE_NONE && code[1] == code[0]);
    assert(theme_pane_flat(1) && writes == 2);
    assert(theme_pane_flat(0) && writes == 4 && code[0] == THEME_PANE_SHADE_DRAWN && code[1] == code[0]);
    /* A player that holds something else there is left alone. */
    code[1] = 0xe1a00000; assert(!theme_pane_flat(1) && code[1] == 0xe1a00000 && theme_pane_flat(0) == 0);
    return 0;
}
''', [], FLAGS)

    def test_small_waveforms_keep_their_white_band_as_ink(self):
        self.run_units(THEME + '#include "theme-white/rx3_theme_pane.h"\n' + r'''
int main(void) {
    theme_pane_prepare();
    static const uint16_t row[] = {0, 0xffff, 0x02bc, 0xfd20, 0xf800, 0x2945};
    uint16_t copy[8] = {0}, kept[6];
    memcpy(kept, row, sizeof(kept)); copy[6] = 0x1234;
    theme_preview_convert(copy, row, 6);
    /* Zero is where the row shows through: the band turns dark, never zero. */
    assert(!copy[0] && copy[1] && level(copy[1]) < 0x20);
    assert(copy[2] == 0x02bc && copy[3] == 0xfd20 && copy[4] == 0xf800);
    assert(copy[5] != 0x2945 && copy[6] == 0x1234 && !memcmp(kept, row, sizeof(kept)));
    /* Each word loads white into the register the ink goes to. */
    for (unsigned i = 0; i < THEME_SMALL_WAVE_WORDS; i++) {
        assert((theme_small_wave[i].white >> 12 & 15u) == (theme_small_wave[i].ink >> 12 & 15u));
        assert((theme_small_wave[i].ink & 0xfffu) == (THEME_PANE_MARK_INK & 0xfffu));
    }
    return 0;
}
''', [], FLAGS)

    def test_utility_ground_is_one_rectangle_over_the_whole_menu(self):
        self.run_units(THEME + r'''
#define THEME_LIST_FIRST_SLOT 20u
#define THEME_LIST_NEXT_SLOT 18u
#define THEME_CONTROL_CHILDREN_SLOT 17u
#define THEME_CHILD_REFRESH_LIMIT 64u
static uint32_t rule[THEME_RECTANGLE_WORDS], label[THEME_RECTANGLE_WORDS];
static void *menu_table[32], *list_table[32], *menu = menu_table, *list = list_table;
static unsigned step, drawn;
static void *children(void *self) { assert(self == &menu); return &list; }
static void *first(void *self) { assert(self == &list); step = 0; return label; }
static void *next(void *self) { (void)self; return !step++ ? rule : 0; }
static void draw_rectangle(void *render, void *model) {
    const uint32_t *r = model; const uint16_t *box = (const uint16_t *)((const uint8_t *)model + 0x18);
    assert(!render && r != rule && ((const uint8_t *)r)[4] == THEME_RECTANGLE_TYPE);
    assert(!box[0] && !box[1] && box[2] == 1280 && box[3] == THEME_UTILITY_ROWS_HEIGHT && !r[10]);
    assert(r[4] == 0x801u); drawn++;
}
static const struct rx3_screen_service screen = {.draw_rectangle = draw_rectangle};
static const struct rx3_services services = {.screen = &screen};
''' + function(FEATURE, 'theme_utility_ground') + r'''
int main(void) {
    rx3_framework = &services;
    menu_table[17] = (void *)children; list_table[20] = (void *)first; list_table[18] = (void *)next;
    ((uint8_t *)rule)[4] = THEME_RECTANGLE_TYPE; rule[4] = 0x801u; rule[10] = 7u; ((uint8_t *)label)[4] = 1u;
    uint32_t before[THEME_RECTANGLE_WORDS]; memcpy(before, rule, sizeof(rule));
    theme_utility_ground(&menu);
    assert(drawn == 1 && !memcmp(before, rule, sizeof(rule)));
    ((uint8_t *)rule)[4] = 1u; theme_utility_ground(&menu); assert(drawn == 1);
    return 0;
}
''', [], FLAGS)

    @unittest.skipUnless(sys.platform.startswith('linux'), 'the script builds with the system compiler')
    def test_light_tabs_are_the_dark_tabs_as_the_theme_converts_them(self):
        # Otherwise KEY / STEMS / SAMPLES no longer look like STATUS / BEAT FX in LIGHT.
        lights = [path for path in (ROOT / 'mod/modules').glob('*/assets/*-light.rgb565')
                  if path.name != 'glyph-atlas-light.rgb565']
        self.assertGreaterEqual(len(lights), 11)
        result = subprocess.run([sys.executable, 'scripts/generate_light_tabs.py', '--check'],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
