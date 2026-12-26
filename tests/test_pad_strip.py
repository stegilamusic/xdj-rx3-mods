# SPDX-License-Identifier: MPL-2.0
"""The STEMS strip: its picture, its lanes and the frames it is drawn from."""
import pathlib
import subprocess
import sys
import unittest

from tests import test_framework as harness

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ('-Wno-unused-function', '-Wno-unused-variable')

STRIP = r'''
#include "core/ui/rx3_pad_strip.h"
#define RED 0xff3030u
#define GREEN 0x22e022u
#define BLUE 0x4060ffu
static const uint16_t title[] = {'S','T','E','M','S',0}, vocal[] = {'V','O','C','A','L',0},
    inst[] = {'I','N','S','T',0}, drums[] = {'D','R','U','M','S',0}, none[] = {'N','O',' ','S','T','E','M','S',0};
/* A row before and after the picture, to see a write outside it. */
static uint16_t store[RX3_STRIP_WIDTH * (RX3_STRIP_HEIGHT + 2)], *out = store + RX3_STRIP_WIDTH;
static uint8_t peaks[RX3_STRIP_SPAN];
static struct rx3_strip_view view;
static struct rx3_pad_cell cells[RX3_PAD_CELL_MAX];
static void role(int i, const uint16_t *label, uint32_t colour) {
    view.cells[i] = (struct rx3_strip_cell){.label = label, .colour = colour, .edge = colour,
        .face = 0x101010u, .on = 1, .level = 100, .peaks = peaks};
}
static void setup(int origin) {
    memset(&view, 0, sizeof(view));
    view.title = title; view.origin = origin; view.playhead = -1; view.count = 3;
    for (unsigned i = 0; i < sizeof(peaks); i++) peaks[i] = (uint8_t)(i & 255u);
    role(0, vocal, GREEN); role(1, inst, RED); role(2, drums, BLUE);
}
static void draw(void) {
    for (unsigned i = 0; i < sizeof(store) / 2; i++) store[i] = 0xf81f;
    rx3_strip_render(&view, out);
    for (int i = 0; i < RX3_STRIP_WIDTH; i++)
        assert(store[i] == 0xf81f && out[RX3_STRIP_WIDTH * RX3_STRIP_HEIGHT + i] == 0xf81f);
    /* Opaque: the picture stands in for the pane behind it. */
    for (int i = 0; i < RX3_STRIP_WIDTH * RX3_STRIP_HEIGHT; i++) assert(out[i] != 0xf81f);
    assert(rx3_strip_cells(view.count, view.origin, cells) == view.count);
}
static uint16_t at(int x, int y) { return out[y * RX3_STRIP_WIDTH + x]; }
static int inside(int x1, int x2, int y1, int y2, uint32_t rgb) {
    int found = 0;
    for (int y = y1; y <= y2; y++) for (int x = x1; x <= x2; x++) found += at(x, y) == rx3_canvas_pack(rgb);
    return found;
}
'''

STEMS = r'''
#include "core/api/rx3_module_api.h"
#include "stems/rx3_stems_decl.h"
#include "stems/rx3_stemwave_decl.h"
/* The player's own waveform of a deck. */
#undef WAVEFORM_STATE_BASE
#undef WAVEFORM_COLUMNS_BASE
static uint8_t deck_state[64] __attribute__((aligned(8)));
static struct waveform_column deck_wave[100]; static uint32_t drawn;
#define WAVEFORM_STATE_BASE ((unsigned long)deck_state)
#define WAVEFORM_COLUMNS_BASE ((unsigned long)deck_wave)
static void shape(uint32_t style, unsigned int offset) {
    const uint32_t *held = &drawn;
    memset(deck_state, 0, sizeof(deck_state)); memcpy(deck_state + WAVEFORM_MODE_OFFSET, &style, 4);
    memcpy(deck_state + offset, &held, sizeof(held));
}
static const struct rx3_services *rx3_framework;
static unsigned int now_ms(void) { return 0; }
static void log_line(const char *text) { (void)text; }
static unsigned int stems_available(const struct stems_deck_context *context) {
    unsigned int bits = 1u;
    for (unsigned int i = 0; i < context->payload_count; i++) bits |= 2u << i;
    return bits;
}
static unsigned int stems_control_bit(unsigned int available, unsigned int control) {
    static const unsigned int order[4] = {2u, 1u, 4u, 0u};
    return control < 4u ? order[control] & available : 0u;
}
/* Stemwave keeps the track's heights while it draws a part over them. */
static const uint8_t *kept; static unsigned int kept_columns;
const uint8_t *stemwave_track_heights(unsigned int unused, unsigned int *count) {
    (void)unused; *count = kept_columns; return kept;
}
#include "stems/rx3_stems_strip.h"
static uint8_t out[64], wave[4096] __attribute__((aligned(8)));
static Short2 pcm[2][6400];
static struct stems_deck_context *deck = &stems_decks[0];
static void loaded(void) {
    deck->reader = deck; deck->armed = 1; deck->status = 2u; deck->payload_count = 2u;
    for (int i = 0; i < 2; i++) {
        deck->payloads[i].data = pcm[i]; deck->payloads[i].format = FORMAT_S16;
        deck->payloads[i].pcm_gain = 1.0f; deck->payloads[i].frames = 6400u;
    }
}
'''


class PadStripTests(unittest.TestCase):
    run_units = harness.FrameworkTests.run_units

    def test_faces_are_what_the_scripts_make_of_the_atlas(self):
        for script in ('core/build_label_font.py', 'browse-columns/build_heading_font.py'):
            result = subprocess.run([sys.executable, 'mod/modules/' + script, '--check'],
                                    cwd=ROOT, capture_output=True, text=True)
            if 'No module named' in result.stderr:
                self.skipTest('Pillow required')
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_strip_draws_title_toggles_lanes_and_position(self):
        self.run_units(STRIP + r'''
int main(void) {
    for (int half = 0; half < 2; half++) for (int light = 0; light < 2; light++) {
        setup(half ? 11 : 1); view.light = light; draw();
        const struct rx3_strip_palette *p = &rx3_strip_palettes[light];
        static const uint32_t colours[] = {GREEN, RED, BLUE};
        assert(at(0, 0) == rx3_canvas_pack(p->ground));
        /* The rule crosses the strip and opens for the title. */
        assert(at(view.origin, RX3_STRIP_RULE_Y) == rx3_canvas_pack(p->rule));
        assert(inside(view.origin + 270, view.origin + 350, RX3_STRIP_TITLE_Y, RX3_STRIP_TITLE_Y + 9, p->title) > 10);
        assert(cells[0].x1 == view.origin && cells[2].x2 == view.origin + RX3_STRIP_SPAN - 1);
        for (int i = 0; i < 3; i++) {
            const struct rx3_pad_cell c = cells[i];
            /* An outline all round, a face inside, lettering of the same ink. */
            for (int x = c.x1; x <= c.x2; x++)
                assert(at(x, RX3_STRIP_KEY_Y) == rx3_canvas_pack(colours[i]) &&
                       at(x, RX3_STRIP_KEY_Y + RX3_STRIP_CELL_H - 1) == rx3_canvas_pack(colours[i]));
            assert(at(c.x1 + 2, RX3_STRIP_KEY_Y + 2) == rx3_canvas_pack(0x101010u));
            assert(inside(c.x1 + 4, c.x2 - 4, RX3_STRIP_KEY_Y + 2, RX3_STRIP_KEY_Y + 17, colours[i]) > 20);
            /* A lane in the role's colour, mirrored on its middle. */
            assert(inside(c.x1, c.x2, RX3_STRIP_LANE_Y, RX3_STRIP_LANE_Y + 19, colours[i]) > 600);
            for (int x = c.x1; x <= c.x2; x++) for (int y = 0; y < 10; y++)
                assert(at(x, RX3_STRIP_LANE_Y + y) == at(x, RX3_STRIP_LANE_Y + 19 - y));
        }
        /* The position crosses every lane at the same place. */
        view.playhead = 77; draw();
        for (int i = 0; i < 3; i++) for (int y = 0; y < RX3_STRIP_CELL_H; y++)
            assert(at(cells[i].x1 + 77, RX3_STRIP_LANE_Y + y) == rx3_canvas_pack(p->head));
    }
    return 0;
}
''', [], FLAGS)

    def test_muted_levelled_and_empty_controls(self):
        self.run_units(STRIP + r'''
int main(void) {
    setup(1); view.cells[0].on = 0; draw();
    /* Muted: the shape of the lane stays, without the colour. */
    assert(!inside(cells[0].x1, cells[0].x2, 0, RX3_STRIP_HEIGHT - 1, GREEN));
    assert(inside(cells[0].x1, cells[0].x2, RX3_STRIP_LANE_Y, RX3_STRIP_LANE_Y + 19, rx3_strip_palettes[0].lane_off) > 600);
    /* Turned down: the toggle fills to the level and names it, the lane shrinks. */
    int full = inside(cells[1].x1, cells[1].x2, RX3_STRIP_LANE_Y, RX3_STRIP_LANE_Y + 19, RED);
    view.cells[1].level = 50; view.cells[1].gauge = 1; draw();
    assert(inside(cells[1].x1, cells[1].x2, RX3_STRIP_LANE_Y, RX3_STRIP_LANE_Y + 19, RED) < full * 3 / 4);
    int middle = (cells[1].x1 + cells[1].x2) / 2;
    assert(at(middle - 90, RX3_STRIP_KEY_Y + 3) == rx3_canvas_pack(0x101010u));
    assert(at(middle + 90, RX3_STRIP_KEY_Y + 3) == rx3_canvas_pack(rx3_strip_palettes[0].slot));
    /* No waveform known: an empty lane, and no position in it. */
    view.cells[2].peaks = 0; view.playhead = 5; draw();
    for (int y = 0; y < RX3_STRIP_CELL_H; y++)
        assert(at(cells[2].x1 + 5, RX3_STRIP_LANE_Y + y) == rx3_canvas_pack(rx3_strip_palettes[0].slot));
    /* NO STEMS is written on a plate the whole width, with neither outline nor lane. */
    setup(11); view.count = 1; view.cells[0] = (struct rx3_strip_cell){.label = none, .plain = 1}; draw();
    assert(at(11, RX3_STRIP_KEY_Y) == rx3_canvas_pack(rx3_strip_palettes[0].slot));
    assert(at(11 + RX3_STRIP_SPAN - 1, RX3_STRIP_KEY_Y) == rx3_canvas_pack(rx3_strip_palettes[0].slot));
    assert(at(200, RX3_STRIP_LANE_Y + 10) == rx3_canvas_pack(rx3_strip_palettes[0].ground));
    /* Eight controls still land inside the picture. */
    setup(11); view.count = RX3_PAD_CELL_MAX;
    for (int i = 0; i < RX3_PAD_CELL_MAX; i++) role(i, drums, BLUE);
    draw(); assert(cells[RX3_PAD_CELL_MAX - 1].x2 < RX3_STRIP_WIDTH);
    return 0;
}
''', [], FLAGS)

    def test_quiet_lanes_are_raised_and_silence_is_not(self):
        self.run_units(STRIP + r'''
int main(void) {
    uint8_t lane[4] = {10, 50, 100, 25};
    rx3_strip_normalise(lane, 4);
    assert(lane[2] >= 250 && lane[1] > 120 && lane[1] < 130 && lane[0] >= 24 && lane[0] <= 26);
    uint8_t quiet[3] = {30, 0, 3}; rx3_strip_normalise(quiet, 3);
    assert(quiet[0] == 120 && !quiet[1] && quiet[2] == 12);     /* four times, no more */
    uint8_t silent[3] = {24, 3, 0}; rx3_strip_normalise(silent, 3);
    assert(silent[0] == 24 && silent[1] == 3);
    uint8_t loud[2] = {255, 128}; rx3_strip_normalise(loud, 2); assert(loud[0] == 255 && loud[1] == 128);
    return 0;
}
''', [], FLAGS)

    def test_lanes_come_from_the_package_waveform(self):
        self.run_units(STEMS + r'''
int main(void) {
    static const uint8_t three[] = {3, 200, 40}, blue[] = {0xff}, rgb[] = {0xe0, 0x7c};
    assert(stems_column_height(three, 3) == 200 && stems_column_height(blue, 1) == 255);
    assert(stems_column_height(rgb, 2) == 255);
    assert(!stems_strip_peaks(0, 0, out, 10));               /* nothing loaded */
    loaded();
    /* Version 3: single roles by their bit, one byte a column. */
    struct rx3_wave_header *h = (void *)wave; struct rx3_wave_entry *e = (void *)(wave + 128);
    h->version = 3; h->count = 25; h->stride = 1; h->roles = 7;
    for (int i = 0; i < 7; i++) { e[i].offset = (uint64_t)(1024 + i * 100); memset(wave + e[i].offset, i, 25); }
    wave[e[1].offset + 24] = 31;
    deck->payloads[0].wave = wave;
    assert(stems_strip_peaks(0, 0, out, 10));                 /* VOCAL, bit 2, entry 1 */
    assert(out[0] == 255u / 31u && out[9] == 255);
    assert(stems_strip_peaks(0, 1, out, 10) && out[9] == 0);  /* INST, bit 1, entry 0 */
    assert(stems_strip_peaks(0, 2, out, 10) && out[3] == 3u * 255u / 31u);
    assert(!stems_strip_peaks(0, 3, out, 10));
    assert(!deck->readers_active);
    /* A package without a waveform: the prepared roles are read as sound. */
    deck->payloads[0].wave = 0;
    for (int i = 640; i < 1280; i++) pcm[0][i].left = -16384;
    for (int i = 0; i < 6400; i++) pcm[1][i].right = 32767;
    assert(stems_strip_peaks(0, 0, out, 10) && !out[0] && out[1] == 128 && !out[2]);
    assert(stems_strip_peaks(0, 2, out, 10) && out[0] == 255);
    /* INST is no file: nothing to read it off before the deck has its waveform. */
    assert(!stems_strip_peaks(0, 1, out, 10));
    /* Then it is what the prepared roles leave of the track. */
    drawn = 100; shape(WAVEFORM_BLUE, WAVEFORM_COUNT_FLAT);
    for (int i = 0; i < 6400; i++) pcm[1][i].right = 0;
    for (int i = 0; i < 100; i++) deck_wave[i].amplitude[0] = i < 90 ? 20 : 5;
    deck_wave[25].amplitude[0] = 10;
    assert(stems_strip_peaks(0, 1, out, 10));
    assert(out[0] == 255 && out[1] == 220 && out[2] == 255 && out[9] == 63);
    for (int i = 0; i < 6400; i++) pcm[1][i].left = 32767;
    assert(stems_strip_peaks(0, 1, out, 10) && !out[0] && !out[1] && !out[9]);
    for (int i = 0; i < 6400; i++) pcm[1][i].left = 0;
    /* The three bands of 3BAND stand on each other. */
    shape(WAVEFORM_3BAND, WAVEFORM_COUNT_BLUE);
    for (int i = 0; i < 100; i++) { deck_wave[i].amplitude[0] = i < 50 ? 10 : 20; deck_wave[i].amplitude[1] = deck_wave[i].amplitude[2] = 10; }
    assert(stems_strip_peaks(0, 1, out, 10) && out[0] == 191 && out[9] == 255);
    /* A part drawn over the track changes neither the lane nor its revision. */
    static uint8_t heights[100];
    for (int i = 0; i < 100; i++) heights[i] = i < 50 ? 30 : 40;
    unsigned revision = stems_strip_revision(0);
    kept = heights; kept_columns = 100; memset(deck_wave, 0, sizeof(deck_wave));
    assert(stems_strip_peaks(0, 1, out, 10) && out[0] == 191 && out[9] == 255);
    assert(stems_strip_revision(0) == revision);
    kept = 0; kept_columns = 0;
    /* Fewer columns than asked for, or a count that cannot be, is no waveform. */
    drawn = 9; assert(!stems_strip_peaks(0, 1, out, 10));
    drawn = WAVEFORM_COLUMN_LIMIT + 1u; assert(!stems_strip_peaks(0, 1, out, 10));
    /* A deck being changed answers nothing and leaves no reader counted. */
    deck->armed = 0; assert(!stems_strip_peaks(0, 0, out, 10) && !deck->readers_active);
    return 0;
}
''', [], FLAGS)

    def test_position_and_revision_follow_the_deck(self):
        self.run_units(STEMS + r'''
int main(void) {
    assert(stems_strip_playhead(0, 100) == -1 && !stems_strip_revision(0));
    loaded(); deck->length = 1000000u; deck->selection = 7u;
    unsigned first = stems_strip_revision(0); assert(first);
    /* A toggle changes the picture, not the lanes; a load changes both. */
    deck->selection = 5u; assert(stems_strip_revision(0) == first);
    deck->selection = 0x107u; assert(stems_strip_revision(0) != first);
    deck->selection = 7u;
    /* So does the track's waveform arriving, unless the package has its own. */
    shape(WAVEFORM_RGB, WAVEFORM_COUNT_BANDS); drawn = 100;
    for (int i = 0; i < 100; i++) deck_wave[i].amplitude[0] = (uint8_t)i;
    assert(stems_strip_revision(0) != first);
    deck->payloads[0].wave = wave; assert(stems_strip_revision(0) == first); deck->payloads[0].wave = 0;
    drawn = 0;
    deck->position = -500; assert(!stems_strip_playhead(0, 100));
    deck->position = 500000; assert(stems_strip_playhead(0, 100) == 50);
    deck->position = 2000000; assert(stems_strip_playhead(0, 100) == 99);
    deck->length = 50u; assert(stems_strip_playhead(0, 100) == -1);
    /* Each role has a colour; a status has none. */
    assert(stems_strip_tint(0, 0) == &stems_tints[1] && stems_strip_tint(0, 1) == &stems_tints[0]);
    assert(stems_strip_tint(0, 2) == &stems_tints[2] && !stems_strip_tint(0, 3));
    deck->status = 3u; assert(!stems_strip_tint(0, 0));
    return 0;
}
''', [], FLAGS)

    @unittest.skipUnless(sys.platform.startswith('linux'), 'records hold 32-bit pointers: needs a non-PIE Linux build')
    def test_a_frame_keeps_its_number_and_shows_its_own_buffer(self):
        self.run_units(r'''
#include "core/services/rx3_images.c"
static uint32_t stock[11];
static void *lookup(unsigned id) { assert(id == 0x1598u); return stock; }
static uint16_t first[64], second[64];
int main(void) {
    static const char base[16];
    for (unsigned i = 0; i < 11; i++) stock[i] = 0x01010101u * i;
    unsigned a = rx3_images.frame(first, 8, 8), b = rx3_images.frame(second, 16, 4);
    assert(a && b && a != b && rx3_images.frame(first, 8, 8) == a);
    const uint8_t *r = rx3_image_resolve(a, lookup, base);
    uint16_t w, h; uint32_t offset, pixels;
    memcpy(&w, r + 4, 2); memcpy(&h, r + 6, 2); memcpy(&offset, r + 32, 4); memcpy(&pixels, r + 12, 4);
    assert(w == 8 && h == 8 && r[24] == 1 && !r[25]);
    assert(pixels == (uint32_t)(unsigned long)first);
    assert((uint32_t)(unsigned long)base + offset == (uint32_t)(unsigned long)first);
    /* A record of its own each: composing one never moves the other. */
    const uint8_t *s = rx3_image_resolve(b, lookup, base);
    memcpy(&w, s + 4, 2); assert(s != r && w == 16); memcpy(&w, r + 4, 2); assert(w == 8);
    assert(!rx3_images.frame(0, 8, 8) && !rx3_images.frame(first, 0, 8) && !rx3_images.frame(first, 1281, 8));
    assert(!rx3_image_resolve(a + RX3_IMAGE_FRAMES, lookup, base));
    static uint16_t more[RX3_IMAGE_FRAMES + 1]; unsigned last = 1;
    for (unsigned i = 0; i <= RX3_IMAGE_FRAMES; i++) last = rx3_images.frame(&more[i], 1, 1);
    assert(!last && rx3_images.frame(first, 8, 8) == a);
    return 0;
}
''', [], (*FLAGS, '-fno-pie', '-no-pie'))


if __name__ == '__main__':
    unittest.main()
