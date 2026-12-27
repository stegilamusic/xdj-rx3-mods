# SPDX-License-Identifier: MPL-2.0
"""The track list's heading band and the rules and rows drawn under it."""
import sys
import unittest

from tests import test_framework as harness

FLAGS = ('-Wno-unused-function', '-Wno-unused-variable')

BAND = r'''
#include "core/api/rx3_label.h"
#include "browse-columns/rx3_browse_header.h"
static uint16_t store[HEADER_WIDTH * (HEADER_HEIGHT + 2)], *band = store + HEADER_WIDTH;
static const uint16_t track[] = {'T','r','a','c','k',0}, artist[] = {'A','r','t','i','s','t',0},
    bpm[] = {'B','P','M',0}, key[] = {'K','e','y',0}, number[] = {'#',0};
static struct header_view view;
static void draw(void) {
    for (unsigned i = 0; i < sizeof(store) / 2; i++) store[i] = 0xf81f;
    header_render(&view, band);
    for (int i = 0; i < HEADER_WIDTH; i++) assert(store[i] == 0xf81f && band[HEADER_WIDTH * HEADER_HEIGHT + i] == 0xf81f);
    for (int i = 0; i < HEADER_WIDTH * HEADER_HEIGHT; i++) assert(band[i] != 0xf81f);
}
static int count(int x1, int x2, uint32_t rgb) {
    int n = 0;
    for (int y = 0; y < HEADER_HEIGHT; y++) for (int x = x1 - LIST_X; x < x2 - LIST_X; x++)
        n += band[y * HEADER_WIDTH + x] == rx3_canvas_pack(rgb);
    return n;
}
/* How wide the accent is on one row of a column. */
static int wide(int x1, int x2, int y, uint32_t rgb) {
    int n = 0;
    for (int x = x1 - LIST_X; x < x2 - LIST_X; x++) n += band[y * HEADER_WIDTH + x] == rx3_canvas_pack(rgb);
    return n;
}
'''

LIST = r'''
#include "core/api/rx3_module_api.h"
#include "browse-columns/rx3_browse_columns_feature.h"
static uint8_t objects[128][84], state[8];
static void *object(void *root, int id) { assert(root == (void *)1 && id >= 0 && id < 128); return objects[id]; }
static unsigned refreshed[128];
static void refresh(void *root, int id) { assert(root == (void *)1); refreshed[id]++; }
static struct rx3_browse_view list = {1, 1, 0, 4, 7, 24};
static struct rx3_browse_view current(void) { return list; }
static const struct rx3_browse_mark tiles = {.count = 3, .colours = {0x22e022, 0xff3030, 0x4060ff}};
static const struct rx3_browse_mark *mark(void) { return &tiles; }
static int light; static int light_active(void) { return light; }
static unsigned frame(const uint16_t *p, unsigned w, unsigned h) { assert(p && h == HEADER_HEIGHT); return w; }
static struct { int box[4]; unsigned id; } picture; static unsigned pictures;
static void image(void *r, const void *m, int x1, int y1, int x2, int y2, uint32_t id) {
    (void)r; assert(m == objects[id == HEADER_WIDTH ? 64 : 67]);
    picture.box[0] = x1; picture.box[1] = y1; picture.box[2] = x2; picture.box[3] = y2; picture.id = id; pictures++;
}
static struct { unsigned x1, y1, x2, y2; } boxes[8]; static unsigned drawn;
static void rectangle(void *render, void *model) {
    (void)render; const uint8_t *m = model; assert(drawn < 8);
    boxes[drawn].x1 = h16(m + 0x18); boxes[drawn].y1 = h16(m + 0x1a);
    boxes[drawn].x2 = h16(m + 0x1c); boxes[drawn++].y2 = h16(m + 0x1e);
}
static const struct rx3_browse_service browse = {.view = current, .mark = mark};
static const struct rx3_screen_service screen = {.draw_image = image, .draw_rectangle = rectangle};
static const struct rx3_image_service images = {.light_active = light_active, .frame = frame};
static const struct rx3_services services = {.browse = &browse, .screen = &screen, .images = &images};
static unsigned root = 1;
static void place(unsigned id, unsigned x1, unsigned y1, unsigned x2, unsigned y2) {
    uint8_t *m = objects[id];
    put16(m + 0x10, 0x801); put16(m + 0x18, x1); put16(m + 0x1a, y1); put16(m + 0x1c, x2); put16(m + 0x1e, y2);
}
/* No scrolling: that part has a test of its own. */
static int hidden(void) { return 0; }
static void setup(void) {
    rx3_framework = &services;
    root_pointer = &root; object_by_id = object; refresh_object = refresh; browser_state = state; state[4] = 38;
    choice.field = 13; choice.caption = field_name(13); choice.x = 1079; choice.right = 1; shown = &choice;
    place(OBJECT_HEADER, 326, 0, 1280, 50); place(OBJECT_PREVIEW, 108, 0, 326, 50);
    place(OBJECT_ROW_RULE, NATIVE_RULE_X, 50, NATIVE_RULE_X + 1, 650);
    place(OBJECT_HEADER_RULE, NATIVE_RULE_X, 0, NATIVE_RULE_X + 1, 50);
    place(64, 379, 0, 500, 50); place(67, 108, 0, 326, 50); place(8, 900, 100, 980, 150); place(20, 0, 0, 9, 9);
    browse_visible = hidden;
}
'''


class BrowseHeaderTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_band_names_every_column_and_lights_the_sorted_one(self):
        self.run_units(BAND + r'''
int main(void) {
    enum { PICK = 1079 };
    view = (struct header_view){.total = 24, .count = 4, .columns = {
        {TITLE_X, 1, track, 1}, {SECOND_X, 2, artist, 0}, {PICK, 4, bpm, 0}, {KEY_X, 12, key, 0}}};
    const uint32_t blue = 0x0080e8u;
    static const int edges[] = {TITLE_X, SECOND_X, PICK, KEY_X, LIST_RIGHT};
    static const unsigned sorts[] = {1, 2, 4, 12};
    for (int light = 0; light < 2; light++) {
        view.light = light; view.sort = 0; draw();
        const struct header_palette *p = &header_palettes[light];
        assert(band[HEADER_WIDTH * 40 + 20] == rx3_canvas_pack(p->ground));
        for (int i = 0; i < 4; i++) {
            /* A rule where the column starts, its name and a grey triangle. */
            assert(band[edges[i] - LIST_X] == rx3_canvas_pack(p->rule));
            assert(count(edges[i], edges[i + 1], p->ink) > 100 && !count(edges[i], edges[i + 1], blue));
        }
        for (int i = 0; i < 4; i++) for (int down = 0; down < 2; down++) {
            view.sort = sorts[i] | (down ? 128u : 0u); draw();
            for (int j = 0; j < 4; j++) assert(!count(edges[j], edges[j + 1], blue) == (i != j));
            /* It points the way the list runs. */
            assert((wide(edges[i] + 60, edges[i + 1], 19, blue) > wide(edges[i] + 60, edges[i + 1], 31, blue)) == down ||
                   i > 1);
        }
    }
    /* The playlist's own number has a name and nothing to sort by. */
    view = (struct header_view){.count = 1, .columns = {{TITLE_X, 0, number, 0}}}; draw();
    assert(count(TITLE_X, SECOND_X, blue) > 0);
    view.columns[0].sort = SORT_NONE; view.sort = SORT_NONE; draw(); assert(!count(TITLE_X, SECOND_X, blue));
    return 0;
}
''', [], FLAGS)

    def test_count_has_four_digits_and_grows_to_five(self):
        self.run_units(BAND + r'''
static int is(unsigned total, const char *text) {
    uint16_t out[8]; unsigned n = header_count_text(total, out);
    for (unsigned i = 0; i < n; i++) if (out[i] != (uint8_t)text[i]) return 0;
    return !text[n] && !out[n];
}
int main(void) {
    assert(is(0, "[0000]") && is(24, "[0024]") && is(9999, "[9999]") && is(10000, "[10000]") && is(65535, "[65535]"));
    /* The widest title still fits before the second column. */
    view = (struct header_view){.total = 65535, .count = 2, .columns = {
        {PLAYLIST_TITLE_X, 1, track, 1}, {SECOND_X, 2, artist, 0}}};
    draw(); assert(!count(SECOND_X - 12, SECOND_X, header_palettes[0].ink));
    static uint16_t preview[PREVIEW_WIDTH * HEADER_HEIGHT + 4];
    header_preview_render(1, preview);
    assert(preview[0] == rx3_canvas_pack(header_palettes[1].ground) && !preview[PREVIEW_WIDTH * HEADER_HEIGHT]);
    return 0;
}
''', [], FLAGS)

    @unittest.skipUnless(sys.platform.startswith('linux'), 'rbp keeps 32-bit pointers: needs a non-PIE Linux build')
    def test_bands_and_rules_stand_in_for_the_players_own(self):
        self.run_units(LIST + r'''
int main(void) {
    setup(); header_shown = 1;
    /* The player's rules are stretched over our columns, once. */
    column_laid_out();
    assert(h16(objects[OBJECT_ROW_RULE] + 0x18) == SECOND_X && h16(objects[OBJECT_ROW_RULE] + 0x1c) == KEY_X + 1);
    assert(refreshed[OBJECT_ROW_RULE] == 1 && refreshed[OBJECT_HEADER_RULE] == 1 && refreshed[OBJECT_HEADER] == 1);
    assert(column_rectangle(0, objects[OBJECT_HEADER], rectangle) && pictures == 1);
    assert(picture.id == HEADER_WIDTH && picture.box[0] == LIST_X && picture.box[2] == LIST_RIGHT && picture.box[3] == 50);
    /* Nothing changed: the band is not asked for again. */
    column_laid_out(); assert(refreshed[OBJECT_ROW_RULE] == 1 && refreshed[OBJECT_HEADER] == 1);
    unsigned turn = header_turn; column_rectangle(0, objects[OBJECT_HEADER], rectangle); assert(header_turn == turn);
    /* Another sort, total or theme: once more, in the other buffer. */
    list.sort = 4; column_laid_out(); assert(refreshed[OBJECT_HEADER] == 2);
    column_rectangle(0, objects[OBJECT_HEADER], rectangle); assert(header_turn != turn);
    list.total = 25; column_laid_out(); assert(refreshed[OBJECT_HEADER] == 3);
    column_rectangle(0, objects[OBJECT_HEADER], rectangle);
    light = 1; column_laid_out(); assert(refreshed[OBJECT_HEADER] == 4);
    column_rectangle(0, objects[OBJECT_HEADER], rectangle);
    /* Between a sort and its page the second field is unknown: keep the last. */
    list.second = 0; column_laid_out(); assert(refreshed[OBJECT_HEADER] == 4);
    assert(column_rectangle(0, objects[OBJECT_PREVIEW], rectangle) && picture.id == PREVIEW_WIDTH);
    /* One rule becomes three; in the band they are part of the picture. */
    assert(column_rectangle(0, objects[OBJECT_ROW_RULE], rectangle) && drawn == 3);
    assert(boxes[0].x1 == SECOND_X && boxes[1].x1 == 1079 && boxes[2].x1 == KEY_X && boxes[2].x2 == KEY_X + 1);
    assert(boxes[0].y1 == 50 && boxes[0].y2 == 650);
    assert(column_rectangle(0, objects[OBJECT_HEADER_RULE], rectangle) && drawn == 3);
    /* A key column of the DJ's choice is the last one: two rules. */
    choice.x = KEY_X; drawn = 0; column_rectangle(0, objects[OBJECT_ROW_RULE], rectangle); assert(drawn == 2);
    choice.x = 1079;
    /* A list that is not tracks gets its own rule and heading back. */
    state[4] = 5; unsigned before = pictures; drawn = 0; column_laid_out();
    assert(h16(objects[OBJECT_ROW_RULE] + 0x18) == NATIVE_RULE_X && h16(objects[OBJECT_ROW_RULE] + 0x1c) == NATIVE_RULE_X + 1);
    assert(!column_rectangle(0, objects[OBJECT_HEADER], rectangle) && !column_rectangle(0, objects[OBJECT_ROW_RULE], rectangle));
    assert(pictures == before && !drawn && !column_hide_image(objects[64]));
    state[4] = 38; assert(column_hide_image(objects[64]) && column_hide_image(objects[8]) && !column_hide_image(objects[20]));
    return 0;
}
''', [], (*FLAGS, '-fno-pie', '-no-pie'))

    @unittest.skipUnless(sys.platform.startswith('linux'), 'rbp keeps 32-bit pointers: needs a non-PIE Linux build')
    def test_a_row_is_cut_into_its_columns_and_carries_the_mark(self):
        self.run_units(LIST + r'''
static struct { char text[32]; unsigned left, right, align; } cells[8]; static unsigned n;
static void text(void *render, void *model) {
    (void)render; const uint8_t *m = model; const uint16_t *s = (void *)(unsigned long)w32(m + 0x34);
    for (unsigned i = 0; i < m[0x38]; i++) cells[n].text[i] = (char)s[i];
    cells[n].text[m[0x38]] = 0; cells[n].left = h16(m + 0x18); cells[n].right = h16(m + 0x1c); cells[n++].align = m[0x3c];
}
static uint8_t scroll[0x74 * 2]; static const unsigned nothing = 99;
static void *row_test(void *unused) {
    (void)unused;
    setup(); scroll_selection = &nothing; scroll_state = scroll;
    static uint8_t entry[600], row[600];
    const char *artist = "Artist";
    put16(entry + 20, 6); for (int i = 0; i < 6; i++) put16(entry + 22 + i * 2, (unsigned)artist[i]);
    const uint16_t value[] = {'1','2','8','.','0',0}, key[] = {'F','#','m',0};
    append(row, entry, value, key, 1);
    static uint8_t model[84]; uint32_t pointer = (uint32_t)(unsigned long)(row + 22);
    memcpy(model + 0x34, &pointer, 4); model[0x38] = (uint8_t)h16(row + 20); model[0x3c] = 1;
    put16(model + 0x18, 745); put16(model + 0x1a, 110); put16(model + 0x1c, 1270); put16(model + 0x1e, 150);
    assert(column_draw_text(0, model, text) && n == 3);
    assert(!strcmp(cells[0].text, "Artist") && cells[0].left == 745 && cells[0].right == 1071 && cells[0].align == 1);
    /* Numbers stand against the right edge of their column. */
    assert(!strcmp(cells[1].text, "128.0") && cells[1].left == 1083 && cells[1].right == 1180 && cells[1].align == 7);
    assert(!strcmp(cells[2].text, "F#m") && cells[2].left == KEY_X + COLUMN_INSET && cells[2].align == 1);
    /* The mark: a bar a colour, inside the row and clear of the key. */
    assert(drawn == 3);
    for (unsigned i = 0; i < 3; i++) {
        assert(boxes[i].x1 >= cells[2].right && boxes[i].x2 <= LIST_RIGHT && boxes[i].y1 > 100 && boxes[i].y2 < 150);
        assert(!i || boxes[i].y1 >= boxes[i - 1].y2);
    }
    /* As much of the row, 100 to 150, above the bars as below them. */
    assert(boxes[0].y1 - 100 == 150 - boxes[2].y2);
    /* Without it, nothing; and the player's own text is left to the player. */
    drawn = n = 0; append(row, entry, value, key, 0); model[0x38] = (uint8_t)h16(row + 20);
    assert(column_draw_text(0, model, text) && n == 3 && !drawn);
    pointer = (uint32_t)(unsigned long)(entry + 22); memcpy(model + 0x34, &pointer, 4); model[0x38] = 6;
    n = 0; assert(!column_draw_text(0, model, text) && !n);
    return 0;
}
/* A cell's text is on the stack, and the record that names it has 32 bits. */
int main(void) {
    static uint8_t stack[1u << 20] __attribute__((aligned(4096)));
    pthread_attr_t low; pthread_t thread;
    assert(!pthread_attr_init(&low) && !pthread_attr_setstack(&low, stack, sizeof(stack)));
    assert(!pthread_create(&thread, &low, row_test, 0) && !pthread_join(thread, 0));
    return 0;
}
''', [], (*FLAGS, '-D_GNU_SOURCE', '-fno-pie', '-no-pie'))

    def test_the_first_client_that_draws_a_rectangle_ends_it(self):
        self.run_units(r'''
#include "core/services/rx3_screen.c"
static unsigned native, first, second; static int take;
static void stock(void *r, void *m) { (void)r; (void)m; native++; }
static int one(void *r, void *m, void (*draw)(void *, void *)) { first++; if (take) draw(r, m); return take; }
static int two(void *r, void *m, void (*draw)(void *, void *)) { (void)r; (void)m; (void)draw; second++; return 0; }
int main(void) {
    static const struct rx3_screen_client a = {.draw_rectangle = one}, b = {.draw_rectangle = two}, c = {0};
    int model;
    rx3_screen.draw_rectangle(0, &model); assert(!native);      /* not bound yet */
    rx3_screen_bind(0, stock, 0); rx3_screen.draw_rectangle(0, &model); assert(native == 1);
    assert(!rx3_screen_draw_rectangle(0, &model, stock));
    assert(rx3_screen.claim(&c) && rx3_screen.claim(&a) && rx3_screen.claim(&b));
    assert(!rx3_screen_draw_rectangle(0, &model, stock) && first == 1 && second == 1 && native == 1);
    take = 1; assert(rx3_screen_draw_rectangle(0, &model, stock) && first == 2 && second == 1 && native == 2);
    rx3_screen_release(&a); assert(!rx3_screen_draw_rectangle(0, &model, stock) && second == 2);
    return 0;
}
''', [], FLAGS)


if __name__ == '__main__':
    unittest.main()
