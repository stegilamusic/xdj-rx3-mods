# SPDX-License-Identifier: MPL-2.0
"""BEAT FX, SAMPLES and the second pages in one look: flat grounds, grey ruled titles, no blue."""
import unittest

from tests import test_framework as harness

FLAGS = ('-Wno-unused-function', '-Wno-unused-variable')

LOOK = r'''
#include "core/ui/rx3_beatfx_look.h"
static uint16_t p[640 * 80];
static void fill(int n, uint16_t a, uint16_t b) { for (int i = 0; i < n; i++) p[i] = ((i >> 2) & 1) ? a : b; }
static int count(int n, uint16_t v) { int c = 0; for (int i = 0; i < n; i++) c += p[i] == v; return c; }
static int neutral(uint16_t v) {
    int r = v >> 11, g = (v >> 6) & 31, b = v & 31;
    return v == RX3_BEATFX_KEY || (r - g <= 1 && g - r <= 1 && r - b <= 1 && b - r <= 1);
}
static void frame(int w, int h, int x1, int x2, uint16_t v) {
    for (int x = x1; x <= x2; x++) p[x] = p[(h - 1) * w + x] = v;
    for (int y = 0; y < h; y++) p[y * w + x1] = p[y * w + x2] = v;
}
'''

ROW = r'''
#include "core/api/rx3_module_api.h"
#include "core/api/rx3_panel_api.h"
#include "core/ui/rx3_pad_layout.h"
#include "core/services/rx3_images.h"
static const uint16_t text_empty[1];
static volatile unsigned int performance_refresh_pending;
static const void *pad_button_face(void) { return text_empty; }
static void log_line(const char *s) { (void)s; }
static void rx3_log_number(const char *s, unsigned long n) { (void)s; (void)n; }
static unsigned int now_ms(void) { return 0; }
static int light;
int rx3_image_is_light(void) { return light; }
void rx3_image_retouch(uint8_t *t, unsigned int a, unsigned int b,
    int (*f)(unsigned int, uint16_t *, unsigned int, unsigned int)) { (void)t; (void)a; (void)b; (void)f; }
const struct rx3_image_service rx3_images;
#include "core/ui/rx3_pad_atlas.c"
static struct { int x1, y1, x2, y2; uint32_t colour; } boxes[32];
static int drawn;
static void draw_native_box_local(void *r, const void *f, const void *m, uint8_t w, int x1, int y1,
    int x2, int y2, const uint16_t *s, uint32_t a, uint32_t b) {
    (void)r; (void)f; (void)m; (void)w; (void)s; (void)a;
    boxes[drawn].x1 = x1; boxes[drawn].y1 = y1; boxes[drawn].x2 = x2; boxes[drawn].y2 = y2; boxes[drawn++].colour = b;
}
static void draw_native_image_local(void *r, const void *m, uint8_t w, int x1, int y1, int x2, int y2, uint32_t id) {
    (void)r; (void)m; (void)w; (void)x1; (void)y1; (void)x2; (void)y2; (void)id;
}
#include "core/ui/rx3_pad_widgets.c"
static unsigned level = 50;
static const uint16_t *caption(unsigned d, unsigned w, unsigned p) { (void)d; (void)w; (void)p; return text_empty; }
static unsigned get(unsigned d, unsigned w) { (void)d; (void)w; return level; }
static void set(unsigned d, unsigned w, unsigned v, unsigned c) { (void)d; (void)w; (void)c; level = v; }
static void fire(unsigned d, unsigned w, unsigned p) { (void)d; (void)w; (void)p; }
static const struct rx3_pad_widget widgets[2] = {{RX3_PAD_SLIDER, 9}, {RX3_PAD_BUTTON, 1}};
static uint16_t red(unsigned d, unsigned w) { (void)d; (void)w; return 0xf800; }
static struct rx3_pad_row row = {.panel_id = 3, .scope = RX3_PAD_SCOPE_SCREEN, .count = 2, .widgets = widgets,
    .caption = caption, .fire = fire, .slider_get = get, .slider_set = set};
'''


class BeatFxLookTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_the_pane_is_flat_and_grey(self):
        self.run_units(LOOK + r'''
int main(void) {
    /* The ground: one colour, and the two columns the player leaves out stay out. */
    fill(632 * 80, 0x2104, 0x3186);
    for (int y = 0; y < 80; y++) p[y * 632 + 630] = p[y * 632 + 631] = RX3_BEATFX_KEY;
    assert(rx3_beatfx_retouch(RX3_BEATFX_BANK_GROUND, p, 632, 80));
    assert(count(632 * 80, 0) == 630 * 80 && count(632 * 80, RX3_BEATFX_KEY) == 160);
    /* A title: letters in the grey of the strips', nothing behind them. */
    fill(128 * 13, 0x2945, 0x3186);
    assert(rx3_beatfx_retouch(RX3_BEATFX_BANK_TITLE, p, 128, 13));
    assert(!count(128 * 13, 0) && count(128 * 13, RX3_BEATFX_KEY) > 1000);
    assert(count(128 * 13, rx3_canvas_pack(rx3_strip_palettes[0].title)) > 20);
    for (int i = 0; i < 128 * 13; i++) assert(neutral(p[i]));
    /* X-PAD: grey frames all along, one lit cell framed in white. */
    fill(612 * 46, 0x2104, 0x3186);
    for (int y = 0; y < 46; y++) for (int x = 380; x <= 456; x++) p[y * 612 + x] = ((x >> 2) & 1) ? 0x632c : 0x7bef;
    for (int x = 0; x < 608; x += 76) frame(612, 46, x, x + 76, 0x7bef);
    frame(612, 46, 380, 456, 0xffff);
    int frames = 0; for (int x = 0; x < 380; x++) frames += p[x] == 0x7bef;
    assert(rx3_beatfx_retouch(0x14d9, p, 612, 46));
    assert(!count(612 * 46, 0x3186) && count(612 * 46, 0xffff) == 2 * 77 + 2 * 44);
    for (int y = 1; y < 45; y++) for (int x = 381; x < 456; x++) assert(p[y * 612 + x] == 0x632c);
    for (int x = 0; x < 380; x++) frames -= p[x] == 0x7bef;
    assert(!frames && p[20 * 612 + 76] == 0x7bef && p[20 * 612 + 80] == 0x2104);
    /* An empty cell has the face of a saved one. */
    fill(132 * 38, 0, 0); p[0] = RX3_BEATFX_KEY;
    assert(rx3_beatfx_retouch(RX3_BEATFX_CELL_FIRST, p, 132, 38));
    assert(count(132 * 38, 0x2104) == 132 * 38 - 1 && p[0] == RX3_BEATFX_KEY);
    /* To delete: no blue, not in the edges of its lettering either. */
    fill(132 * 38, 0x03fc, 0x0334);
    p[0] = RX3_BEATFX_KEY; p[1] = 0xffff; p[2] = 0x2c9c; p[3] = 0xbe5b; p[4] = 0xf7df;
    assert(rx3_beatfx_retouch(0x159b, p, 132, 38));
    for (int i = 0; i < 132 * 38; i++) assert(neutral(p[i]));
    assert(p[0] == RX3_BEATFX_KEY && p[1] == 0xffff && p[5] == 0x632c && p[2] > 0x632c && p[3] > p[2] && p[4] > p[3]);
    /* The bin that asks for one: white on its own face. */
    fill(32 * 32, 0x03fc, 0x2104); p[0] = RX3_BEATFX_KEY; p[1] = 0x0b36;
    assert(rx3_beatfx_retouch(RX3_BEATFX_BIN_LIT, p, 32, 32));
    for (int i = 0; i < 32 * 32; i++) assert(neutral(p[i]));
    assert(count(32 * 32, 0xffff) > 400 && count(32 * 32, 0x2104) > 400);
    /* Anything else stays the player's: another bin, a neighbour, another size. */
    fill(132 * 38, 0x03fc, 0x3186);
    assert(!rx3_beatfx_retouch(0x159e, p, 32, 32) && !rx3_beatfx_retouch(0x14dd, p, 612, 46));
    assert(!rx3_beatfx_retouch(0x159b, p, 130, 38) && !rx3_beatfx_retouch(RX3_BEATFX_BANK_GROUND, p, 600, 80));
    assert(!rx3_beatfx_retouch(0x1598, p, 88, 48) && !count(132 * 38, 0));
    return 0;
}
''', [], FLAGS)

    def test_the_rules_stand_where_the_strips_have_theirs(self):
        self.run_units(LOOK + r'''
int main(void) {
    static uint16_t strip[RX3_STRIP_WIDTH * RX3_STRIP_HEIGHT];
    for (int xpad = 0; xpad < 2; xpad++) {
        /* The strip of deck 2 starts on its window's first column. */
        struct rx3_strip_view view = {.title = xpad ? rx3_beatfx_xpad_name : rx3_beatfx_bank_name,
            .origin = 11, .playhead = -1};
        rx3_strip_render(&view, strip);
        uint16_t left[4] = {11, 8, 262, 9}, right[4] = {387, 8, 630, 9};
        assert(rx3_beatfx_rule(left, xpad) && rx3_beatfx_rule(right, xpad));
        assert(left[0] == 11 && right[2] == 630);
        assert(left[1] == RX3_STRIP_RULE_Y && left[3] == RX3_STRIP_RULE_Y + 1);
        assert(right[1] == RX3_STRIP_RULE_Y && right[3] == RX3_STRIP_RULE_Y + 1);
        for (int x = 0; x < 630; x++) {
            uint16_t at = strip[RX3_STRIP_RULE_Y * RX3_STRIP_WIDTH + x];
            int ruled = (x >= left[0] && x < left[2]) || (x >= right[0] && x < right[2]);
            if (ruled) assert(at == rx3_canvas_pack(rx3_strip_palettes[0].rule));
            else if (x < 11 || x < left[2] + 8 || x >= right[0] - 8) assert(!at);
        }
    }
    /* The rules of a pad mode, or any other box, are left alone. */
    uint16_t other[3][4] = {{11, 8, 273, 9}, {367, 8, 630, 9}, {11, 20, 262, 40}};
    for (int i = 0; i < 3; i++) {
        uint16_t was[4]; memcpy(was, other[i], sizeof(was));
        assert(!rx3_beatfx_rule(other[i], 0) && !memcmp(was, other[i], sizeof(was)));
    }
    return 0;
}
''', [], FLAGS)

    def test_a_second_page_is_titled_like_the_first(self):
        self.run_units(r'''
#include "core/ui/rx3_pad_titles.h"
static uint16_t p[96 * 13];
/* A word in white with one edge in a half tone, a character 'gap' columns after it, and the player's margin. */
static void title(int gap) {
    memset(p, 0, sizeof(p));
    for (int y = 0; y < 13; y++) {
        if (y > 1 && y < 11) for (int x = 6; x < 78; x++) p[y * 96 + x] = x == 77 ? 0x738e : 0xffff;
        if (y > 1 && y < 11) for (int x = 78 + gap; x < 84 + gap; x++) p[y * 96 + x] = 0xf7be;
        p[y * 96 + 94] = p[y * 96 + 95] = RX3_TITLE_KEY;
    }
}
int main(void) {
    static const unsigned images[2] = {RX3_TITLE_LOOP_2, RX3_TITLE_JUMP_2};
    static const int gaps[2] = {3, 5};
    for (int i = 0; i < 2; i++) {
        title(gaps[i]);
        assert(rx3_title_retouch(images[i], p, 96, 13));
        /* The grey of the first page, edges in proportion, the 2 at one distance. */
        const uint16_t *row = p + 5 * 96;
        assert(row[6] == 0x7bef && row[77] == 0x39c7 && !row[5]);
        for (int x = 78; x < 83; x++) assert(!row[x]);
        for (int x = 83; x < 89; x++) assert(row[x] == 0x7bcf);
        for (int x = 89; x < 94; x++) assert(!row[x]);
        for (int y = 0; y < 13; y++) assert(p[y * 96 + 94] == RX3_TITLE_KEY && p[y * 96 + 95] == RX3_TITLE_KEY);
        for (int x = 0; x < 94; x++) assert(!p[x]);
    }
    /* Anything else stays the player's. An empty picture is no trouble. */
    title(3); assert(!rx3_title_retouch(0x13f8, p, 96, 13) && !rx3_title_retouch(RX3_TITLE_LOOP_2, p, 95, 13));
    assert(p[5 * 96 + 6] == 0xffff);
    memset(p, 0, sizeof(p)); assert(rx3_title_retouch(RX3_TITLE_LOOP_2, p, 96, 13) && !p[5 * 96 + 50]);
    /* Both rules, thick and white, become the thin grey ones. */
    uint16_t rules[2][4] = {{11, 7, 273, 10}, {367, 7, 630, 10}};
    for (int i = 0; i < 2; i++) {
        uint32_t colour = RX3_TITLE_RULE_WHITE; uint16_t x1 = rules[i][0], x2 = rules[i][2];
        assert(rx3_title_rule(rules[i], &colour) && colour == RX3_TITLE_RULE_GREY);
        assert(rules[i][0] == x1 && rules[i][1] == 8 && rules[i][2] == x2 && rules[i][3] == 9);
        assert(!rx3_title_rule(rules[i], &colour));
    }
    /* A thin rule, a box elsewhere, another colour: left alone. */
    uint16_t other[3][4] = {{11, 8, 273, 9}, {11, 7, 262, 10}, {367, 7, 630, 10}};
    for (int i = 0; i < 3; i++) {
        uint32_t colour = i == 2 ? 0xff1f0000u : RX3_TITLE_RULE_WHITE, kept = colour; uint16_t was[4];
        memcpy(was, other[i], sizeof(was));
        assert(!rx3_title_rule(other[i], &colour) && colour == kept && !memcmp(was, other[i], sizeof(was)));
    }
    return 0;
}
''', [], FLAGS)

    def test_a_screen_title_stands_on_the_bar(self):
        self.run_units(r'''
#include "core/ui/rx3_screen_titles.h"
static uint16_t p[132 * 23 + 1];
static void fill(void) { for (unsigned i = 0; i < 132 * 23; i++) p[i] = i % 7 ? RX3_SCREEN_TITLE_PANEL : i % 2 ? 0xffff : 0x39c7; p[132 * 23] = 0x55aa; }
int main(void) {
    static const unsigned titles[3][3] = {{RX3_SCREEN_TITLE_UTILITY, 92, 23}, {RX3_SCREEN_TITLE_SHORTCUT, 132, 23}, {RX3_SCREEN_TITLE_SOURCE, 104, 21}};
    for (int t = 0; t < 3; t++) {
        unsigned count = titles[t][1] * titles[t][2];
        fill(); assert(rx3_screen_title_retouch(titles[t][0], p, titles[t][1], titles[t][2]));
        for (unsigned i = 0; i < count; i++) assert(p[i] == (i % 7 ? 0 : i % 2 ? 0xffff : 0x39c7));
        assert(p[count] == (count == 132 * 23 ? 0x55aa : count % 7 ? RX3_SCREEN_TITLE_PANEL : count % 2 ? 0xffff : 0x39c7));
        /* Another picture, or one of another size, is the player's. */
        fill(); assert(!rx3_screen_title_retouch(titles[t][0], p, titles[t][1] - 1, titles[t][2]));
        assert(!rx3_screen_title_retouch(titles[t][0] + 1, p, titles[t][1], titles[t][2]) && p[1] == RX3_SCREEN_TITLE_PANEL);
    }
    return 0;
}
''', [], FLAGS)

    def test_no_line_over_the_drive_of_the_browser(self):
        self.run_units(r'''
#include "core/ui/rx3_screen_titles.h"
static uint16_t p[104 * 3 + 1];
static void fill(void) { for (unsigned i = 0; i < 104 * 3; i++) p[i] = i % 104 < 101 ? 0x118c : 0xf81f; p[104 * 3] = 0x55aa; }
int main(void) {
    for (unsigned image = 0xcaf; image <= 0xcb9; image++) {
        int line = image >= 0xcb0 && image <= 0xcb8;
        fill(); assert(rx3_drive_line_retouch(image, p, 104, 3) == line);
        for (unsigned i = 0; i < 104 * 3; i++) assert(p[i] == (i % 104 >= 101 ? 0xf81f : line ? 0x2104 : 0x118c));
        assert(p[104 * 3] == 0x55aa);
        fill(); assert(!rx3_drive_line_retouch(image, p, 104, 4) && !rx3_drive_line_retouch(image, p, 103, 3) && p[0] == 0x118c);
        assert(!rx3_screen_title_retouch(image, p, 104, 3) && p[0] == 0x118c);
    }
    return 0;
}
''', [], FLAGS)

    def test_a_row_without_a_colour_is_grey(self):
        self.run_units(ROW + r'''
static void paint(unsigned deck) {
    uint8_t model[0x54] = {0};
    drawn = 0; pad_row_paint(0, model, 0, deck, &row); assert(drawn);
}
static int has(uint32_t colour) { int n = 0; for (int i = 0; i < drawn; i++) n += boxes[i].colour == colour; return n; }
int main(void) {
    for (light = 0; light < 2; light++) for (unsigned deck = 0; deck < 2; deck++) {
        const struct rx3_strip_palette *palette = &rx3_strip_palettes[light];
        row.colour = 0; paint(deck);
        /* The pane first, whole: the ruled title of BEAT FX is under it. */
        assert(boxes[0].y1 == 0 && boxes[0].y2 == 79 && boxes[0].x1 == (deck ? 0 : 10));
        assert(boxes[0].x2 - boxes[0].x1 == 629 && boxes[0].colour == palette->ground);
        for (int i = 0; i < drawn; i++) {
            uint32_t c = boxes[i].colour;
            assert((c & 255u) == ((c >> 8) & 255u) && (c & 255u) == (c >> 16));
        }
        assert(has(palette->slot) == (deck ? 2 : 1));
        row.colour = red; paint(deck);
        assert(has(0xff0000u));
    }
    return 0;
}
''', [], FLAGS)


if __name__ == '__main__':
    unittest.main()
