# SPDX-License-Identifier: MPL-2.0
"""DECK 1 and DECK 2: one frame that closes round each box, no blue line there, and no line over the track titles."""
import re
import unittest

from tests import test_framework as harness

FLAGS = ('-Wno-unused-function', '-Wno-unused-variable')
SOURCE = harness.MODULES / 'core/ui/rx3_deck_box.c'

# The player's memory and its window calls, at addresses a computer can use.
PLAYER = r'''
#include "core/api/rx3_platform.h"
struct window { int x, y, width, height; uint32_t colour; uint16_t pixels[620 * 3]; int moves, fills; };
static struct window made[8], lines[2];
static void *kept_windows[8], *kept_lines[2];
static uint32_t kept_shown[2];
static uint32_t literals[3];
static uint32_t code[3][2] = {{0xe92d4070u, 0xe24dd008u}, {0xe59f3140u, 0xe92d4030u}, {0xe92d4030u, 0xe24dd014u}};
static int light, logged, refuse;
static unsigned long hooked[3];
static int hooks;
int rx3_image_is_light(void) { return light; }
void log_line(const char *s) { (void)s; logged++; }
static void window_move(void *w, int x, int y) { struct window *v = w; v->moves += v->x != x || v->y != y; v->x = x; v->y = y; }
static void window_colour(void *w, unsigned int which, uint32_t c) { assert(which == 1); ((struct window *)w)->colour = c; }
static void window_fill(void *w, int x, int y, uint32_t size) {
    struct window *v = w; int width = (int)(size & 0xffffu), height = (int)(size >> 16);
    assert(x >= 0 && y >= 0 && x + width <= v->width && y + height <= v->height && width && height);
    for (int i = y; i < y + height; i++) for (int j = x; j < x + width; j++)
        v->pixels[i * v->width + j] = (uint16_t)(1 + (v->colour & 31u));
    v->fills++;
}
'''


def built():
    """The unit, with the player's calls and memory replaced by the ones above."""
    text = SOURCE.read_text(encoding='utf-8')
    text = re.sub(r'#include "\.\./services/rx3_(hooks|images|log)\.h"\n', '', text)
    text = text.replace('#include "rx3_deck_box.h"', '#include "core/ui/rx3_deck_box.h"')
    for name, call in (('MOVE', 'void *, int, int'), ('COLOUR', 'void *, unsigned int, uint32_t'),
                       ('FILL', 'void *, int, int, uint32_t')):
        cast = f'((int (*)({call}))DECK_WINDOW_{name})'
        assert cast in text, name
        text = text.replace(cast, f'window_{name.lower()}')
    for name, place in (('DECK_FRAME_SHOWN_LITERAL', '&literals[0]'), ('DECK_FRAME_WINDOWS_LITERAL', '&literals[1]'),
                        ('DECK_FRAME_SHOWN', 'kept_shown'), ('DECK_FRAME_WINDOWS', 'kept_windows'),
                        ('STRIP_KEPT_LITERAL', '&literals[2]'), ('STRIP_LINE_WINDOWS', 'kept_lines'),
                        ('DECK_WINDOW_MOVE', 'code[0]'), ('DECK_WINDOW_COLOUR', 'code[1]'),
                        ('DECK_WINDOW_FILL', 'code[2]')):
        text, count = re.subn(rf'#define {name}\s+\(\(unsigned long\)0x[0-9a-f]+\)',
                              f'#define {name} ((unsigned long){place})', text)
        assert count == 1, name
    hooks = r'''
struct installed_hook { int on; };
static void *install_hook(struct installed_hook *h, unsigned long a, const uint8_t g[8], void *r, void **o) {
    (void)g; if (refuse) return 0; hooked[hooks++ % 3] = a; h->on = 1; *o = r; return r; }
static int uninstall_hook(struct installed_hook *h) { h->on = 0; return 1; }
'''
    return PLAYER + hooks + text


SCREEN = r'''
/* What the player makes: bottom, right, left and top, a pair each, all grey. */
static void player_makes(int deck) {
    int top = 57 + 221 * deck;
    int place[4][4] = {{10, top + 206, 172, 1}, {182, top, 1, 206}, {10, top, 1, 206}, {10, top, 172, 1}};
    for (int i = 0; i < 4; i++) {
        struct window *w = &made[i * 2 + deck];
        memset(w, 0, sizeof(*w));
        w->x = place[i][0]; w->y = place[i][1]; w->width = place[i][2]; w->height = place[i][3];
        for (int p = 0; p < w->width * w->height; p++) w->pixels[p] = 26;
        kept_windows[i * 2 + deck] = w;
    }
    kept_shown[deck] = 1;
}
static uint16_t at(int x, int y) {
    uint16_t seen = 0;
    for (int i = 0; i < 8; i++) {
        struct window *w = &made[i];
        if (x < w->x || y < w->y || x >= w->x + w->width || y >= w->y + w->height) continue;
        uint16_t p = w->pixels[(y - w->y) * w->width + x - w->x];
        if (p != 1 + 31) seen = p;
    }
    return seen;
}
/* The box is 168 by 202 at 11,58: the frame touches it all round and nothing else is painted. */
static void framed(int deck, uint16_t ink) {
    int top = 57 + 221 * deck;
    for (int y = top - 4; y < top + 210; y++) for (int x = 4; x < 190; x++) {
        int out = x < 10 || x > 179 || y < top || y > top + 203;
        int in = x > 10 && x < 179 && y > top && y < top + 203;
        assert(at(x, y) == (out || in ? 0 : ink));
    }
}
static int fills(void) { int n = 0; for (int i = 0; i < 8; i++) n += made[i].fills; return n; }
'''


class DeckBoxTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_both_boxes_have_a_whole_frame(self):
        self.run_units(built() + SCREEN + r'''
int main(void) {
    literals[0] = (uint32_t)DECK_FRAME_SHOWN; literals[1] = (uint32_t)DECK_FRAME_WINDOWS; literals[2] = (uint32_t)STRIP_KEPT;
    assert(rx3_deck_box_install() && !logged);
    player_makes(0); player_makes(1);
    original_deck_frame(0, 0); original_deck_frame(1, 1);
    framed(0, 1 + 12); framed(1, 1 + 25);
    /* Nothing is painted twice: the player asks on every update. */
    int painted = fills();
    original_deck_frame(0, 0); original_deck_frame(1, 1); assert(fills() == painted);
    /* The other deck in use, then another display mode. */
    original_deck_frame(0, 1); original_deck_frame(1, 0); framed(0, 1 + 25); framed(1, 1 + 12);
    painted = fills(); light = 1;
    original_deck_frame(0, 1); original_deck_frame(1, 0); assert(fills() == painted + painted / 2);
    framed(0, 1 + 25); framed(1, 1 + 12);
    /* Coming back to the screen the player makes its windows again. */
    player_makes(0); original_deck_frame(0, 1); framed(0, 1 + 25);
    /* A window it could not make is no trouble. */
    kept_windows[4] = 0; kept_shown[0] = 1; original_deck_frame(0, 0);
    assert(rx3_deck_box_remove() && !original_deck_frame);
    return 0;
}
''', [], FLAGS)

    def test_only_the_blue_line_turns_grey(self):
        self.run_units(built() + r'''
int main(void) {
    static const uint32_t chosen[7] = {0xff101a00u, 0xff001d00u, 0xff001211u, 0xff140914u, 0xff11000cu, 0xff000012u, 0xff011e11u};
    uint16_t line[2][4] = {{11, 46, 179, 49}, {11, 267, 179, 270}};
    uint32_t colour = 0xff100700u;
    /* Before the frame is ours, the line is the player's too. */
    assert(!rx3_deck_box_line(0x1101, line[0], &colour) && colour == 0xff100700u);
    refuse = 1; assert(!rx3_deck_box_install() && logged == 2);
    literals[0] = (uint32_t)DECK_FRAME_SHOWN; literals[1] = (uint32_t)DECK_FRAME_WINDOWS; literals[2] = (uint32_t)STRIP_KEPT;
    assert(!rx3_deck_box_install() && logged == 4);
    refuse = 0; assert(rx3_deck_box_install());
    for (int deck = 0; deck < 2; deck++) {
        colour = 0xff100700u;
        assert(rx3_deck_box_line(0x1101, line[deck], &colour) && colour == 0xff0c190cu);
        /* A colour chosen in rekordbox stays. */
        for (int i = 0; i < 7; i++) { colour = chosen[i]; assert(!rx3_deck_box_line(0x1101, line[deck], &colour) && colour == chosen[i]); }
    }
    /* Another window, another place, another size. */
    uint16_t other[3][4] = {{11, 47, 179, 50}, {11, 46, 180, 49}, {11, 46, 179, 50}};
    colour = 0xff100700u;
    assert(!rx3_deck_box_line(0x1601, line[0], &colour));
    for (int i = 0; i < 3; i++) assert(!rx3_deck_box_line(0x1101, other[i], &colour));
    assert(colour == 0xff100700u);
    return 0;
}
''', [], FLAGS)

    def test_a_row_painted_again_gets_its_line_back(self):
        self.run_units(built() + r'''
int main(void) {
    static const uint16_t top[4] = {46, 88, 132, 176}, thick[4] = {3, 2, 2, 2}, row[4] = {46, 89, 133, 177};
    literals[0] = (uint32_t)DECK_FRAME_SHOWN; literals[1] = (uint32_t)DECK_FRAME_WINDOWS; literals[2] = (uint32_t)STRIP_KEPT;
    assert(rx3_deck_box_install());
    for (unsigned deck = 0; deck < 2; deck++) for (unsigned i = 0; i < 4; i++) {
        uint16_t y = (uint16_t)(deck * 221), line[4] = {11, (uint16_t)(top[i] + y), 179, (uint16_t)(top[i] + y + thick[i])};
        uint16_t paint[4] = {11, (uint16_t)(row[i] + y), 179, (uint16_t)(row[i] + y + 40)}, box[4];
        /* A line nobody has painted yet is not invented. */
        uint32_t colour = 0xff030603u, own = i ? 0xff040804u : 0xff100700u, wanted = i ? own : 0xff0c190cu;
        memcpy(box, paint, sizeof(box)); assert(!rx3_deck_box_row(0x1101, box, &colour) && !memcmp(box, paint, sizeof(box)));
        /* Only the one under the name can be the drive's blue. */
        assert(rx3_deck_box_line(0x1101, line, &own) == !i && own == wanted);
        assert(!rx3_deck_box_row(0x1601, box, &colour));
        assert(rx3_deck_box_row(0x1101, box, &colour) && !memcmp(box, line, sizeof(box)) && colour == wanted);
        /* A line is not a row, and follows the colour it was last given. */
        assert(!rx3_deck_box_row(0x1101, line, &colour));
        own = 0xff001211u; assert(!rx3_deck_box_line(0x1101, line, &own));
        memcpy(box, paint, sizeof(box)); assert(rx3_deck_box_row(0x1101, box, &colour) && colour == 0xff001211u);
        if (i) { own = 0xff100700u; assert(!rx3_deck_box_line(0x1101, line, &own) && own == 0xff100700u); }
    }
    /* Taken out, and in again: what was painted before is forgotten. */
    assert(rx3_deck_box_remove() && rx3_deck_box_install());
    uint16_t box[4] = {11, 89, 179, 130}; uint32_t colour = 1; assert(!rx3_deck_box_row(0x1101, box, &colour) && colour == 1);
    return 0;
}
''', [], FLAGS)

    def test_no_line_over_the_track_titles(self):
        self.run_units(built() + SCREEN + r'''
static uint16_t line_at(int deck, int x, int y) { struct window *w = &lines[deck]; return w->pixels[y * 620 + x - w->x]; }
/* What the player does with a new line: the colour it asked for, over all of it. */
static void player_line(int deck) {
    uint32_t colour = 0x00100700u;
    struct window *w = &lines[deck];
    memset(w, 0, sizeof(*w)); w->x = 10 + 640 * deck; w->y = 581; w->width = 620; w->height = 3;
    original_strip_colour[0](0, &colour); w->colour = colour; kept_lines[deck] = w;
    window_fill(w, 0, 0, 620u | 3u << 16);
}
/* The block under it: ground at 10 and 629, the cell of DECK 1 from 11, the title from 106. */
static void continues(int deck) {
    for (int y = 0; y < 3; y++) for (int x = 0; x < 620; x++)
        assert(line_at(deck, 10 + 640 * deck + x, y) == 1 + (x == 0 || x == 619 ? 0 : x < 96 ? 3 : 4));
}
int main(void) {
    literals[0] = (uint32_t)DECK_FRAME_SHOWN; literals[1] = (uint32_t)DECK_FRAME_WINDOWS;
    /* Kept elsewhere: the player's lines are left alone. */
    assert(!rx3_deck_box_install() && hooks == 1 && logged == 1 && !original_strip_colour[0]);
    literals[2] = (uint32_t)STRIP_KEPT; hooks = 0;
    assert(rx3_deck_box_install() && hooks == 3 && logged == 1);
    assert(hooked[0] == 0x00285c88u && hooked[1] == 0x002afea8u);
    /* Over a list, the ground, whatever colour the drive has in rekordbox. */
    for (unsigned int drive = 0; drive < 11; drive++) {
        uint32_t colour = 0x00100700u;
        original_strip_colour[1](drive, &colour); assert(!colour);
    }
    original_strip_colour[0](0, 0); original_strip_colour[1](0, 0);
    /* On the main screen it continues the block up to the frame. */
    player_makes(0); player_makes(1); player_line(0); player_line(1);
    original_deck_frame(0, 0); original_deck_frame(1, 1);
    continues(0); continues(1); framed(0, 1 + 12); framed(1, 1 + 25);
    /* Painted once, and again when the player makes a line again. */
    int painted = lines[0].fills;
    original_deck_frame(0, 1); original_deck_frame(0, 0); assert(lines[0].fills == painted);
    player_line(0); original_deck_frame(0, 0); continues(0);
    /* A line that is not there yet waits for the next update. */
    player_line(1); kept_lines[1] = 0; original_deck_frame(1, 1);
    kept_lines[1] = &lines[1]; original_deck_frame(1, 1); continues(1);
    assert(rx3_deck_box_remove() && !original_strip_colour[0] && !original_strip_colour[1]);
    return 0;
}
''', [], FLAGS)


if __name__ == '__main__':
    unittest.main()
