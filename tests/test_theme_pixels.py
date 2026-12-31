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
    for (unsigned i = 0; i < 65536; i++) assert((out[i] == COLOUR_KEY) == (i == COLOUR_KEY));
    for (unsigned r = 0; r < 256; r += 8) for (unsigned b = 0; b < 256; b += 8)
        assert(theme_pack(r, 0, b) != COLOUR_KEY);
    /* A fill lands where the same grey lands in a picture; a colour stays. */
    for (unsigned i = 0; i < 32; i++) {
        unsigned fill = i << 16 | (i << 1 | i >> 4) << 8 | i, made = theme_fill(fill, 40, 40);
        uint16_t pixel = (uint16_t)(made >> 16 << 11 | (made >> 8 & 63) << 5 | (made & 31));
        sheet(40, 40, (uint16_t)(i << 11 | (i << 1 | i >> 4) << 5 | i)); convert();
        assert(pixel == at(5, 5));
    }
    assert(theme_fill(0x1f0000u, 1, 1) == 0x1f0000u && theme_fill(0x00001fu, 1, 1) == 0x00001fu);
    /* A thin rule is as dark as a frame, whichever way it runs: as a surface it
       would be lost on the ground. Darker or lighter, it is any other fill. */
    unsigned rule = 9u << 16 | 18u << 8 | 9u, frame = theme_fill(rule, 1, 40);
    assert(frame == theme_fill(rule, 200, 2) && frame != theme_fill(rule, 200, 3));
    assert((frame >> 16) * 8 < THEME_GROUND - 40);
    assert(theme_fill(4u << 16 | 8u << 8 | 4u, 1, 40) == theme_fill(4u << 16 | 8u << 8 | 4u, 40, 40));
    assert(theme_fill(0x1f3f1fu, 1, 40) == 0);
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
    static const uint16_t rest[] = {0xffff, 0, THEME_PANE_DIM, THEME_PANE_MARKED, 0x000a | 10u << 5, 0x4208, 0xff9a, 0xd6ff, 0xf75a};
    for (unsigned style = 0; style < 3; style++) {
        for (unsigned i = 0; i < 6; i++) pane[i] = colours[i];
        memcpy(pane + 10, rest, sizeof(rest));
        theme_pane_convert(pane, 4096, style);
        for (unsigned i = 0; i < 6; i++) assert(pane[i] == colours[i]);
        /* The white band and the beat ticks turn dark, black is the ground, and
           the stretch the player marks behind the wave is a shadow on it. */
        assert(level(pane[10]) < 0x10 && pane[11] == THEME_PANE_GROUND);
        assert(level(pane[12]) < THEME_GROUND && level(pane[12]) > 0xa0);
        assert(pane[13] == THEME_PANE_MARKED_LIGHT && pane[14] == (0x000a | 10u << 5));
        /* A dark grey column is not that stretch: it stays as dark as it is. */
        assert(pane[15] == 0x4208 && pane[100] == THEME_PANE_GROUND);
        /* White over a band of 3BAND has names of its own; elsewhere the same
           pixels are pale colours of the wave. Dark in any case. */
        for (unsigned n = 0; n < 3; n++) {
            assert(rest[6 + n] == theme_pane_crossing[n].stock);
            assert((pane[16 + n] == theme_pane_crossing[n].light) == (style == THEME_PANE_3BAND));
            assert(level(pane[16 + n]) < 0x80);
        }
    }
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
    assert(copy[5] == 0x2945 && copy[6] == 0x1234 && !memcmp(kept, row, sizeof(kept)));
    /* Each word loads white into the register the ink goes to. */
    for (unsigned i = 0; i < THEME_SMALL_WAVE_WORDS; i++) {
        assert((theme_small_wave[i].white >> 12 & 15u) == (theme_small_wave[i].ink >> 12 & 15u));
        assert((theme_small_wave[i].ink & 0xfffu) == (THEME_PANE_MARK_INK & 0xfffu));
    }
    /* The playheads too: a register and a condition stay, only the colour goes. */
    for (unsigned i = 0; i < THEME_PLAYHEAD_WORDS; i++)
        assert((theme_playhead[i].stock >> 12 & 15u) == (theme_playhead[i].light >> 12 & 15u) &&
               theme_playhead[i].stock >> 28 == theme_playhead[i].light >> 28);
    return 0;
}
''', [], FLAGS)

    def test_a_pale_wave_gives_up_its_white_and_keeps_its_hue(self):
        self.run_units(THEME + '#include "theme-white/rx3_theme_pane.h"\n' + r'''
static unsigned top(unsigned r, unsigned g, unsigned b) { return r >= g && r >= b ? 0 : g >= b ? 1 : 2; }
int main(void) {
    theme_pane_prepare();
    assert(theme_wave_light(0) == 0 && theme_wave_light(0xffff) && level(theme_wave_light(0xffff)) < 0x20);
    for (unsigned i = 1; i < 65536; i++) {
        unsigned r, g, b, nr, ng, nb, red = i >> 11, green = i >> 6 & 31, blue = i & 31;
        uint16_t made = theme_wave_light((uint16_t)i);
        assert(made);
        theme_unpack((uint16_t)i, &r, &g, &b); theme_unpack(made, &nr, &ng, &nb);
        unsigned least = red < green ? red : green; if (blue < least) least = blue;
        /* A deep colour is the one the DJ knows, to the bit. */
        if (least <= THEME_WAVE_DEEP) { assert(made == i); continue; }
        /* A pale one ends well under the ground, whatever its hue. */
        assert(nr <= r && ng <= g && nb <= b);
        assert(least < 18 || theme_luma(nr, ng, nb) < THEME_GROUND - 20);
        if (red == blue && green == red) { assert(theme_spread(nr, ng, nb) <= 8); continue; }
        assert(top(red, green, blue) == top(nr >> 3, ng >> 3, nb >> 3));
        assert(theme_spread(nr, ng, nb) + 8 >= theme_spread(r, g, b));
    }
    /* Paler is deeper: what stood out most over black does over the ground. */
    for (unsigned i = THEME_WAVE_DEEP; i < 31; i++) {
        uint16_t soft = theme_wave_light((uint16_t)(31u << 11 | (2 * i) << 5 | i));
        uint16_t paler = theme_wave_light((uint16_t)(31u << 11 | (2 * i + 2) << 5 | (i + 1)));
        assert(i == 30 || level(paler) <= level(soft) + 2);
    }
    /* A list's playhead: a dark edge on both sides, the rest as it was. */
    static uint16_t head[THEME_STRIP_HEAD_ROWS * 8 + 8];
    for (unsigned i = 0; i < THEME_STRIP_HEAD_ROWS * 8 + 8; i++) head[i] = i % 8 == 1 || i % 8 == 2 ? 0xffff : 0xf81f;
    theme_strip_head_edge(head, 8);
    for (unsigned y = 0; y < THEME_STRIP_HEAD_ROWS; y++) for (unsigned x = 0; x < 8; x++)
        assert(head[y * 8 + x] == (x == 0 || x == 3 ? 0 : x == 1 || x == 2 ? 0xffff : 0xf81f));
    assert(head[THEME_STRIP_HEAD_ROWS * 8] == 0xf81f);
    return 0;
}
''', [], FLAGS)

    def test_a_ring_of_the_colour_filter_keeps_its_hue(self):
        self.run_units(THEME + r'''
static void ring(uint16_t colour, unsigned side) {
    sheet(side, side, grey(0x18));
    for (unsigned y = 2; y < side - 2; y++) for (unsigned x = 2; x < side - 2; x++) {
        int dx = 2 * (int)x + 1 - (int)side, dy = 2 * (int)y + 1 - (int)side;
        unsigned far = (unsigned)(dx * dx + dy * dy), out_side = side - 4, in_side = side - 8;
        if (far <= out_side * out_side && far >= in_side * in_side) pixels[y * side + x] = colour;
    }
}
int main(void) {
    static const uint16_t colours[] = {0xf810, 0xf800, 0xfc60, 0xffe0, 0x07e0, 0x067f, 0x001f, 0x881f};
    unsigned seen[8][3];
    for (unsigned n = 0; n < 8; n++) {
        ring(colours[n], THEME_RING_SIDE); convert();
        assert(picture.ring && at(18, 18) == at(0, 0) && level(at(0, 0)) > 0xd0);
        unsigned x = 0; while (at(x, 18) == at(0, 0)) x++;
        unsigned r, g, b, sr, sg, sb; theme_unpack(at(x + 1, 18), &r, &g, &b); theme_unpack(colours[n], &sr, &sg, &sb);
        seen[n][0] = r; seen[n][1] = g; seen[n][2] = b;
        /* The same channels, in the same shares: only darker, if it was too light. */
        unsigned high = r > g ? r : g, was = sr > sg ? sr : sg; if (b > high) high = b; if (sb > was) was = sb;
        assert(high > 0x80);
        assert((int)(r * was / high) - (int)sr < 16 && (int)sr - (int)(r * was / high) < 16);
        assert((int)(g * was / high) - (int)sg < 16 && (int)sg - (int)(g * was / high) < 16);
        assert((r * r * THEME_LUMA_RED + g * g * THEME_LUMA_GREEN + b * b * THEME_LUMA_BLUE) >> 8 <= THEME_RING_LIGHT + 500);
    }
    for (unsigned a = 0; a < 8; a++) for (unsigned c = 0; c < a; c++)
        assert(theme_spread(seen[a][0] > seen[c][0] ? seen[a][0] - seen[c][0] : seen[c][0] - seen[a][0],
                            seen[a][1] > seen[c][1] ? seen[a][1] - seen[c][1] : seen[c][1] - seen[a][1],
                            seen[a][2] > seen[c][2] ? seen[a][2] - seen[c][2] : seen[c][2] - seen[a][2]) > 24);
    /* Another size, or something in the middle: an icon like the others. */
    ring(0xffe0, 34); convert(); assert(!picture.ring);
    ring(0xffe0, THEME_RING_SIDE); block(16, 16, 4, 4, 0xffe0); convert(); assert(!picture.ring);
    return 0;
}
''', [], FLAGS)

    def test_a_title_band_and_thin_lettering_are_told_apart(self):
        self.run_units(THEME + r'''
int main(void) {
    /* The band of a title, a tenth of its picture: a surface, like a fill. */
    sheet(160, 200, grey(0x10)); block(0, 0, 160, 22, grey(0x30));
    for (unsigned x = 20; x < 90; x += 8) block(x, 6, 3, 10, 0xffff);
    convert();
    assert(at(2, 2) == grey(theme_surface(level(grey(0x30)))) && level(at(21, 9)) < 16);
    assert(at(2, 100) == grey(theme_surface(level(grey(0x10)))) && at(2, 2) != at(2, 100));
    /* One row of the same grey is an edge, not a band. */
    sheet(160, 200, grey(0x10)); block(0, 0, 160, 1, grey(0x30));
    for (unsigned x = 20; x < 90; x += 8) block(x, 6, 3, 10, 0xffff);
    convert();
    assert(picture.across[level(grey(0x30))] == 1 && at(2, 0) != grey(theme_surface(level(grey(0x30)))));
    /* Thin dim lettering on a wide key, a hundredth of it: still ink. */
    sheet(256, 40, grey(0x18));
    for (unsigned x = 100; x < 124; x += 8) block(x, 12, 1, 16, grey(0xa0));
    convert(); assert(level(at(100, 20)) <= THEME_INK_LIGHTEST);
    /* A dim point or plus, as dark as a panel, is a sign and not its ground. */
    sheet(8, 8, 0); block(2, 2, 4, 4, grey(0x30)); convert();
    assert(level(at(0, 0)) == level(grey(THEME_GROUND)) && level(at(3, 3)) < THEME_GROUND);
    /* A rail tile on the player's navy is grey like the tiles beside it. */
    sheet(THEME_RAIL_WIDTH, THEME_RAIL_HEIGHT, THEME_RAIL_NAVY); block(40, 20, 20, 6, 0xffff);
    convert();
    assert(at(1, 1) == grey(theme_surface(level(grey(THEME_RAIL_GREY)))) && level(at(45, 22)) < 16);
    sheet(THEME_RAIL_WIDTH, THEME_RAIL_HEIGHT, 0x02bf); block(40, 20, 20, 6, 0xffff);
    convert(); assert(at(1, 1) == 0x02bf);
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
