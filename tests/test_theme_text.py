# SPDX-License-Identifier: MPL-2.0
"""Text ink on the light screens, without depending on the player renderer."""
import unittest

from tests import test_framework as harness

THEME = r'''
#include "core/api/rx3_module_api.h"
#include "theme-white/rx3_theme_decl.h"
#include "theme-white/rx3_theme_pixels.h"
static void log_line(const char *text) { (void)text; }
static const struct rx3_services *rx3_framework;
#include "theme-white/rx3_theme_text.h"
static void paint(unsigned layer, unsigned grey, int blue,
                  unsigned left, unsigned top, unsigned right, unsigned bottom) {
    struct rx3_text_ground ground = {0};
    ground.layer = layer;
    ground.red = blue ? 0u : grey; ground.green = blue ? 0x50u : grey;
    ground.blue = blue ? 0xf0u : grey;
    ground.box[0] = (uint16_t)left; ground.box[1] = (uint16_t)top;
    ground.box[2] = (uint16_t)right; ground.box[3] = (uint16_t)bottom;
    theme_field_painted(&ground);
}
static unsigned on(unsigned layer, unsigned left, unsigned top, unsigned right, unsigned bottom) {
    const uint16_t box[4] = {(uint16_t)left, (uint16_t)top, (uint16_t)right, (uint16_t)bottom};
    return theme_on_field(layer, box);
}
/* WCAG contrast of two colours, in hundredths. */
static double channel(unsigned value) {
    double c = value / 255.0;
    if (c <= 0.03928) return c / 12.92;
    /* x to the 2.4 as (x^12)^(1/5), by bisection: no libm in this harness. */
    c = (c + 0.055) / 1.055;
    double power = 1; for (int i = 0; i < 12; i++) power *= c;
    double low = 0, high = 1;
    for (int i = 0; i < 60; i++) {
        double m = (low + high) / 2;
        if (m * m * m * m * m < power) low = m; else high = m;
    }
    return low;
}
static double light_of(uint32_t rgb) {
    return 0.2126 * channel(rgb >> 16 & 255u) + 0.7152 * channel(rgb >> 8 & 255u) +
           0.0722 * channel(rgb & 255u);
}
static double contrast(uint32_t ink, uint32_t ground) {
    double a = light_of(ink) + .05, b = light_of(ground) + .05;
    return a > b ? a / b : b / a;
}
'''
FLAGS = ('-Wno-unused-function', '-Wno-unused-variable')


class ThemeTextTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_only_the_notices_are_asked_for_a_colour(self):
        self.run_units(r'''
#include "core/services/rx3_text.c"
static unsigned asked;
static unsigned int ink(unsigned int native) { asked++; return native ^ 0xffffffu; }
static unsigned int same(const struct rx3_text_draw *draw) { return draw->native_colour; }
static const struct rx3_text_policy plain = {.colour = same}, notices = {.colour = same, .notice = ink};
static const char owner = 0;
int main(void) {
    static const unsigned long writers[] = {0x00194d38, 0x001954a4, 0x00286814, 0x002b085c, 0x00285698};
    assert(rx3_text_notice(writers[0], 0xffffff) == 0xffffff);
    assert(rx3_text_owned.claim(&owner, &notices));
    for (unsigned i = 0; i < 5; i++) assert(rx3_text_notice(writers[i], 0xffffff) == 0);
    /* Whoever else writes with the same call keeps its colour. */
    assert(rx3_text_notice(writers[0] + 4, 0xff0000) == 0xff0000 && rx3_text_notice(0, 0) == 0 && asked == 5);
    rx3_text_owned.release(&owner);
    assert(rx3_text_notice(writers[0], 0xffffff) == 0xffffff);
    assert(rx3_text_owned.claim(&owner, &plain) && rx3_text_notice(writers[1], 7) == 7 && asked == 5);
    return 0;
}
''', [], FLAGS)

    def test_every_style_reads_on_the_light_ground(self):
        self.run_units(THEME + r'''
int main(void) {
    static uint32_t stock[THEME_INK_WORDS];
    static const uint32_t bodies[] = {0xffffff, 0xff2020, 0x00c800, 0xffe000, 0x00a0ff,
                                      0xc6c7c6, 0x404040, 0x0000ff, 0xff8000, 0xff00ff};
    for (unsigned style = 0; style < THEME_INK_STYLES; style++)
        for (unsigned shade = 1; shade <= 3; shade++)
            stock[style * 8 + shade] = bodies[style % 10];
    stock[THEME_INK_WORDS - 1] = 0x123456;
    theme_inks_prepare(stock);
    /* Every stock word stays where the player reads it. */
    assert(!memcmp(theme_inks, stock, THEME_INK_STYLES * 8 * 4));
    assert(theme_inks[THEME_INK_WORDS - 1] == 0x123456);
    for (unsigned style = 0; style < THEME_INK_STYLES; style++) {
        const uint32_t *ink = &theme_inks[(THEME_INK_FIRST + style) * 8];
        assert(contrast(ink[3], 0xdcdcdc) >= 4.4);
        /* Zero is see-through: no shade may be it, in any channel. */
        for (unsigned shade = 1; shade <= 3; shade++)
            for (unsigned i = 0; i < 24; i += 8) assert((ink[shade] >> i & 255) >= THEME_INK_BLACK);
        /* The soft edges fade towards the ground. */
        assert(light_of(ink[1]) > light_of(ink[2]) && light_of(ink[2]) > light_of(ink[3]));
    }
    /* White turns black; a colour keeps its hue. */
    assert(theme_inks[THEME_INK_FIRST * 8 + 3] == 0x080808);
    uint32_t red = theme_inks[(THEME_INK_FIRST + 1) * 8 + 3];
    assert((red >> 16) > 2 * (red >> 8 & 255) && (red >> 16) > 2 * (red & 255));
    uint32_t green = theme_inks[(THEME_INK_FIRST + 2) * 8 + 3];
    assert((green >> 8 & 255) > 2 * (green >> 16) && (green >> 8 & 255) > 2 * (green & 255));
    return 0;
}
''', [], FLAGS)

    def test_ink_words_name_the_light_copy_only_where_it_exists(self):
        self.run_units(THEME + r'''
int main(void) {
    theme_inks_ready = 1;
    assert(theme_text_ink(0u) == THEME_INK_FIRST << 8);
    assert(theme_text_ink(0x200u) == (THEME_INK_FIRST + 2u) << 8);
    /* Black on a bright tag: drawn for a light surface already. */
    assert(theme_text_ink(0x204u) == 0x204u);
    /* Not a style word: neutral ink, never a read past the table. */
    assert(theme_text_ink(0xffe0e0e0u) == THEME_INK_FIRST << 8);
    for (unsigned style = 0; style < 256; style++)
        assert((theme_text_ink(style << 8) >> 8 & 255u) * 8u + 7u < THEME_INK_WORDS);
    /* Without the light copies the player's own dark variants stand in. */
    theme_inks_ready = 0;
    assert(theme_text_ink(0u) == THEME_INK_FALLBACK);
    assert(theme_text_ink(0x300u) == (0x300u | THEME_INK_VARIANT));
    return 0;
}
''', [], FLAGS)

    def test_text_keeps_its_contrast_on_the_colour_painted_last_under_it(self):
        self.run_units(THEME + r'''
int main(void) {
    assert(!on(1, 100, 10, 300, 40));
    paint(1, 0, 0, 0, 0, 1280, 700);
    assert(!theme_field_count);
    paint(1, 0, 1, 0, 0, 734, 52);
    assert(on(1, 100, 10, 300, 40) && !on(1, 100, 60, 300, 90) && !on(2, 100, 10, 300, 40));
    /* Centred text whose box starts outside still stands on it. */
    paint(1, 0, 1, 900, 100, 1000, 140);
    assert(on(1, 880, 100, 1020, 140) && !on(1, 700, 100, 880, 140));
    /* A neutral over a part of it: only the rest is still coloured. */
    paint(1, 0x20, 0, 400, 0, 734, 52);
    assert(on(1, 100, 10, 300, 40) && !on(1, 420, 10, 700, 40));
    /* The colour again, over both: the last one painted counts. */
    paint(1, 0, 1, 0, 0, 734, 52);
    assert(on(1, 420, 10, 700, 40));
    /* The row redrawn neutral forgets it all. */
    paint(1, 0x20, 0, 0, 0, 734, 52);
    assert(!on(1, 100, 10, 300, 40) && !on(1, 420, 10, 700, 40));
    /* A line or a dot is not a field. */
    paint(3, 0, 1, 0, 0, 734, 2); paint(3, 0, 1, 0, 0, 4, 52);
    assert(!on(3, 0, 0, 100, 2));
    theme_forget_fields(); assert(!on(1, 900, 100, 1000, 140));
    /* The memory is bounded, and loses the oldest first. */
    for (unsigned i = 0; i < THEME_FIELDS + 10u; i++) paint(5, 0, 1, i * 20u, 0, i * 20u + 15u, 20);
    assert(theme_field_count == THEME_FIELDS);
    assert(!on(5, 180, 0, 195, 20) && on(5, 200, 0, 215, 20));
    assert(on(5, (THEME_FIELDS + 9u) * 20u, 0, (THEME_FIELDS + 9u) * 20u + 15u, 20));
    return 0;
}
''', [], FLAGS)

    def test_utility_redraws_only_the_name_the_edit_cell_left(self):
        self.run_units(THEME + r'''
int main(void) {
    for (unsigned row = 0; row < 12u; row++) {
        unsigned name = (row << 2) | 1u, value = (row << 2) | 2u;
        assert(theme_utility_name_row(name, value) == row + 1u);
        assert(theme_utility_name_row(value, value) == 0u);
        assert(theme_utility_name_row(value, name) == 0u);
    }
    assert(theme_utility_name_row(1u, (12u << 2) | 2u) == 0u);
    return 0;
}
''', [], FLAGS)


if __name__ == '__main__':
    unittest.main()
