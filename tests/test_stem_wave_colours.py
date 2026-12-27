# SPDX-License-Identifier: MPL-2.0
"""The deck's waveform in the shape and the colour of the parts that play."""
import math
import re
import unittest

from app.stems import wave_dsp
from tests import test_runtime_transitions as transitions

BANDS = r'''
#include <stdlib.h>
#include <sys/mman.h>
#include "core/api/rx3_module_api.h"
#include "stems/rx3_stems_decl.h"
static const struct rx3_services *rx3_framework;
#include "stems/rx3_stems_bands.h"
#define FRAMES (294u * 60u)
static Short2 pcm[FRAMES];
static uint8_t out[60 * STEMS_BAND_BYTES];
static struct stem_payload part = {.data = pcm, .format = FORMAT_S16, .pcm_gain = 1.0f, .frames = FRAMES};
static void tone(double cosine, double sine, double level) {
    double x = level, y = 0;            /* a point that turns, one step a frame */
    for (unsigned i = 0; i < FRAMES; i++) {
        double next = x * cosine - y * sine;
        pcm[i].left = pcm[i].right = (int16_t)y;
        y = x * sine + y * cosine; x = next;
    }
}
''' + "".join(f"#define HZ_{hertz} {math.cos(math.tau * hertz / 44100)!r}, {math.sin(math.tau * hertz / 44100)!r}\n"
                 for hertz in (80, 600, 6000))

# The player's memory, small, and the routines the module calls.
DECK = r'''
#include <stdlib.h>
#include "core/api/rx3_module_api.h"
#include "stems/rx3_stemwave_render.h"
#undef WAVEFORM_STATE_BASE
#undef WAVEFORM_COLUMNS_BASE
#undef WAVEFORM_REQUEST_RENEW
static uint8_t state_of_player[64] __attribute__((aligned(8)));
static struct waveform_column shown[1024];
static uint32_t held = 1024;
static unsigned requests, renewing;
static void request(unsigned int deck, unsigned int kind) { assert(!deck && kind == 1u); requests++; }
#define WAVEFORM_STATE_BASE ((unsigned long)state_of_player)
#define WAVEFORM_COLUMNS_BASE ((unsigned long)shown)
#define WAVEFORM_REQUEST_RENEW ((unsigned long)request)
static void quiet(const char *text) { (void)text; }
static const struct rx3_services services = {.log_line = quiet};
static const struct rx3_services *rx3_framework = &services;
typedef int (*ex_wave_renew_check_fn)(unsigned int);
static ex_wave_renew_check_fn original_ex_wave_renew_check;
static void *rx3_no_hook(void) { return 0; }
#define rx3_hook(...) rx3_no_hook()
#define EX_WAVE_RENEW_CHECK 0ul
static const uint8_t ex_wave_renew_guard[8], window_lock_guard[8], window_unlock_guard[8];
typedef void (*small_wave_fn)(unsigned int);
#define SMALL_WAVE_ROUTINES 5u
static const struct { unsigned long address; const uint8_t *guard; } small_wave_routines[5];
static uint16_t window_pixels[37 * 520]; static int window_locks, no_window;
static int lock(void *window, void *pixels, int *pitch) {
    if (no_window || !window) return 1;
    *(uint16_t **)pixels = window_pixels; *pitch = 520 * 2; window_locks++; return 0;
}
static int unlock(void *window) { (void)window; window_locks--; return 0; }
#define WINDOW_LOCK ((unsigned long)lock)
#define WINDOW_UNLOCK ((unsigned long)unlock)
static struct stems_mix_state mix = {3, 3, 1};
struct stems_mix_state stems_mix_read(unsigned int deck) { (void)deck; return mix; }
static unsigned package;
unsigned int stems_wave_read(unsigned d, unsigned m, unsigned f, uint8_t *o, unsigned n) {
    (void)d; (void)f;
    if (!package) return 0xfffffffeu;
    for (unsigned i = 0; i < n; i++) { o[i * 3] = (uint8_t)(10 * m); o[i * 3 + 1] = 0; o[i * 3 + 2] = 0; }
    return n;
}
static unsigned measured = 1;
unsigned int stems_wave_derive(unsigned d, unsigned m, unsigned f, uint8_t *c, unsigned n) {
    (void)d; (void)m;
    if (!measured) return 0;
    for (unsigned i = 0; i < n * (f == 3u ? 3u : 1u); i++) c[i] /= 2;
    return n;
}
#include "stems/rx3_stemwave_feature.h"
/* The player fills the columns when asked to, or for reasons of its own. */
static void fill(void) {
    for (unsigned i = 0; i < 1024; i++) {
        shown[i] = (struct waveform_column){{0}, 0, {0}};
        shown[i].amplitude[1] = 20; shown[i].colour[1] = 0xb341; /* low and mid */
        shown[i].amplitude[2] = 40; shown[i].colour[2] = 0x02bc; /* the low above it */
    }
}
static int renew(unsigned int deck) { (void)deck; if (!renewing) return 0; renewing = 0; fill(); return 1; }
static void settle(void) {
    unsigned before = requests;
    for (int i = 0; i < 4; i++) {
        hooked_ex_wave_renew_check(0);
        if (requests != before) { before = requests; renewing = 1; }
    }
}
static void deck(void) {
    static const uint32_t *pointer = &held; uint32_t style = WAVEFORM_3BAND;
    memcpy(state_of_player + WAVEFORM_MODE_OFFSET, &style, 4); memcpy(state_of_player + WAVEFORM_COUNT_BLUE, &pointer, sizeof(pointer));
    original_ex_wave_renew_check = renew; fill(); stemwave_feature_track_did_load(0, 0, 0);
}
static int mostly(uint32_t pixel, int which) {
    int c[3] = {(int)(pixel >> 11) * 2, (int)(pixel >> 5 & 63), (int)(pixel & 31) * 2};
    return c[which] > c[(which + 1) % 3] + 8 && c[which] > c[(which + 2) % 3] + 8;
}
'''


class StemWaveColourTests(unittest.TestCase):
    def run_c(self, body):
        return transitions.RuntimeTransitionTests.run_c(self, body)

    def test_the_measured_bands_use_the_players_filters(self):
        source = (transitions.MODULES / "stems/rx3_stems_bands.h").read_text()
        table = source[source.index("stems_band_filters[3][5]"):]
        rows = re.findall(r"\{([^{}]+)\}", table[:table.index("};")])
        for row, (frequency, high) in zip(rows, ((300, False), (250, True), (1200, False)), strict=True):
            exact = dict(re.findall(r"([ab]\d)=([-.\de]+)", wave_dsp.biquad(frequency, high, 7350)))
            expected = [float(exact[k]) / float(exact["a0"]) for k in ("b0", "b1", "b2", "a1", "a2")]
            for value, wanted in zip(row.split(","), expected, strict=True):
                self.assertAlmostEqual(float(value.strip().rstrip("f")), wanted, places=6)
        kept = re.search(r"stems_band_release\[3\] = \{([^}]+)\}", source).group(1).split(",")
        for value, decay in zip(kept, (.99, .98, .97), strict=True):
            self.assertAlmostEqual(float(value.strip().rstrip("f")), decay ** (1000 / 150), places=5)

    def test_each_tone_lands_in_its_band(self):
        self.run_c(BANDS + r'''
int main(void) {
    assert(stems_bands_measure(&part, out, 60, 0));
    for (unsigned i = 0; i < sizeof(out); i++) assert(!out[i]);
    const uint8_t *last = out + 59 * STEMS_BAND_BYTES;
    tone(HZ_80, 20000); assert(stems_bands_measure(&part, out, 60, 0));
    assert(last[0] > 140 && last[0] < 160 && last[1] < 30 && last[2] < 3 && last[3] > 150 && last[3] < 158);
    tone(HZ_600, 20000); assert(stems_bands_measure(&part, out, 60, 0));
    assert(last[1] > 130 && last[1] > 3 * last[0] && last[2] < 6);
    tone(HZ_6000, 20000); assert(stems_bands_measure(&part, out, 60, 0));
    assert(last[2] > 100 && last[0] < 5 && last[1] < 25);
    /* A gain of the file counts, and nothing leaves the byte. */
    part.format = FORMAT_S16_GAIN; part.pcm_gain = 8.0f;
    tone(HZ_80, 20000); assert(stems_bands_measure(&part, out, 60, 0) && last[0] == 255 && last[3] == 255);
    part.format = FORMAT_S16;
    /* A level falls with its release, not at once. */
    tone(HZ_80, 20000); memset(pcm + 294 * 40, 0, 294 * 20 * sizeof(Short2));
    assert(stems_bands_measure(&part, out, 60, 0));
    assert(out[45 * 4] < out[39 * 4] && out[45 * 4] > out[39 * 4] / 3 && !out[45 * 4 + 3]);
    return 0;
}
''')

    def test_a_cancelled_or_refused_measure_leaves_the_set_without(self):
        self.run_c(BANDS + r'''
static int room = 1, kept, given;
static int reserve(const void *o, unsigned long b, unsigned long f) { (void)o; (void)b; (void)f; return room; }
static void settle(const void *o, unsigned long b) { (void)o; (void)b; kept++; }
static void abandon(const void *o, unsigned long b) { (void)o; (void)b; given++; }
static const struct rx3_memory_service memory = {.reserve = reserve, .settle = settle, .abandon = abandon};
static const struct rx3_services services = {.memory = &memory};
static int stop(const void *unused) { (void)unused; return 1; }
int main(void) {
    struct stem_payload set[3] = {part, part, part}; struct stems_io io = {stop, 0};
    struct rx3_wave_header wave = {.version = 3};
    rx3_framework = &services;
    stems_bands_load(set, 1, &io); assert(!set[0].bands && given == 1 && !kept);
    room = 0; stems_bands_load(set, 1, 0); assert(!set[0].bands && given == 1);
    room = 1; stems_bands_load(set, 0, 0); assert(!set[0].bands);
    /* A package that draws every display needs none; one display is not enough. */
    set[0].wave = (const uint8_t *)&wave; stems_bands_load(set, 2, 0); assert(!set[0].bands && !kept);
    wave.version = 4; stems_bands_load(set, 2, 0); assert(set[0].bands && kept == 1);
    munmap(set[0].bands, set[0].bands_size);
    /* The bass of an old set plays with INST: two parts at most. */
    stems_bands_load(set, 3, 0);
    assert(set[0].band_columns == 60 && set[0].bands_size == 60 * 2 * STEMS_BAND_BYTES && !set[1].bands);
    munmap(set[0].bands, set[0].bands_size);
    return 0;
}
''')

    def test_parts_and_the_rest_add_up_to_the_track(self):
        self.run_c(BANDS + r'''
#define N 200u
static uint8_t bands[2 * N * STEMS_BAND_BYTES], track[N * 3], made[N * 3 + 1];
static void play(unsigned mask, unsigned format, unsigned count) {
    memcpy(made, track, sizeof(track)); made[N * 3] = 99;
    stems_bands_apply(bands, 2, N, mask, format, made, count);
    assert(made[N * 3] == 99);
}
int main(void) {
    /* VOCAL alone in the first half, DRUMS alone in the second; gains 2 and 1,
       and a part of INST everywhere in the highs. */
    for (unsigned i = 0; i < N; i++) {
        uint8_t *vocal = bands + i * 4, *drums = bands + (N + i) * 4;
        for (unsigned b = 0; b < 2; b++) {
            vocal[b] = i < 100 ? 60 : 0; drums[b] = i < 100 ? 0 : 60;
            track[i * 3 + b] = b ? 30 : 60;
        }
        track[i * 3 + 2] = 50;
    }
    play(2, 3, N); assert(made[0] >= 58 && made[1] >= 29 && !made[2] && !made[150 * 3]);
    play(4, 3, N); assert(!made[0] && made[150 * 3] >= 58 && made[150 * 3 + 1] >= 29);
    play(6, 3, N); assert(made[0] >= 58 && made[150 * 3] >= 58 && !made[2]);
    play(1, 3, N); assert(made[0] < 16 && made[150 * 3] < 16 && made[2] == 50);
    play(3, 3, N); assert(made[0] == 60 && made[2] == 50 && made[150 * 3] < 16);
    for (unsigned i = 0; i < N * 3; i++) assert(made[i] <= track[i]);
    /* A few columns more than were measured: silence for a part, the track for INST. */
    stems_bands_apply(bands, 2, N - 4, 2, 3, memcpy(made, track, N * 3), N); assert(!made[(N - 1) * 3]);
    stems_bands_apply(bands, 2, N - 4, 1, 3, memcpy(made, track, N * 3), N); assert(made[(N - 1) * 3] == 60);
    /* One height: a square, raised until the part's loudest point is at the top. */
    for (unsigned i = 0; i < N; i++) { track[i] = 77; bands[i * 4 + 3] = i < 50 ? 128 : 64; bands[(N + i) * 4 + 3] = 0; }
    play(2, 0, N); assert(made[0] == 77 && made[60] == 19);
    play(1, 1, N); assert(made[60] == 77 && made[0] == 61);
    /* What is almost silent is not blown up. */
    for (unsigned i = 0; i < N; i++) bands[i * 4 + 3] = 10;
    play(2, 0, N); assert(made[0] < 3);
    play(4, 0, N); assert(!made[0]);
    return 0;
}
''')

    def test_a_part_alone_gives_its_colour(self):
        self.run_c(DECK + r'''
int main(void) {
    struct { unsigned selected, available, channel; } alone[] = {{1, 7, 0}, {2, 7, 1}, {4, 7, 2}, {1, 3, 0}, {2, 3, 1}, {9, 15, 0}};
    for (unsigned i = 0; i < 6; i++) {
        uint32_t tint = stemwave_tint_for((struct stemwave_selection){alone[i].selected, alone[i].available});
        assert(mostly(stemwave_pixel_of(tint), (int)alone[i].channel));
    }
    assert(stemwave_tint_for((struct stemwave_selection){0, 3}) == STEMWAVE_COLOUR_SILENT);
    assert(!stemwave_tint_for((struct stemwave_selection){3, 3}) && !stemwave_tint_for((struct stemwave_selection){6, 7}));
    assert(!stemwave_tint_for((struct stemwave_selection){3, 7}) && !stemwave_tint_for((struct stemwave_selection){5, 7}));
    assert(stemwave_pixel_of(STEMS_COLOUR_VOCAL) == 0x2704 && stemwave_pixel_of(0xffffff) == 0xffff);
    /* One flat colour: lows, mids, highs and an empty column alike, in every style. */
    static const unsigned shapes[3] = {WAVEFORM_BLUE, WAVEFORM_RGB, WAVEFORM_3BAND};
    for (unsigned s = 0; s < 3; s++) {
        struct waveform_column columns[8];
        for (unsigned i = 0; i < 8; i++) {
            columns[i] = (struct waveform_column){{0}, 0, {0}};
            for (unsigned l = 0; l < 3; l++) { columns[i].amplitude[l] = (uint8_t)(i * 5); columns[i].colour[l] = stemwave_bands_palette[(i + l) & 7]; }
        }
        stemwave_tint_columns(columns, 8, shapes[s], STEMS_COLOUR_DRUMS);
        for (unsigned i = 0; i < 8; i++) for (unsigned l = 0; l < (shapes[s] == WAVEFORM_3BAND ? 3u : 1u); l++)
            assert(columns[i].colour[l] == stemwave_pixel_of(STEMS_COLOUR_DRUMS) &&
                   columns[i].amplitude[l] == (i ? i * 5 : shapes[s] == WAVEFORM_3BAND && !l));
    }
    return 0;
}
''')

    def test_columns_read_back_into_their_bands(self):
        self.run_c(DECK + r'''
int main(void) {
    struct waveform_column column; uint8_t back[3];
    for (unsigned l = 0; l < 6; l++) for (unsigned m = 0; m < 6; m++) for (unsigned h = 0; h < 6; h++) {
        uint8_t bands[3] = {(uint8_t)(l * 9), (uint8_t)(m * 9), (uint8_t)(h * 9)};
        stemwave_decode_pwv7(&column, bands, 1);
        stemwave_read_columns(&column, back, 1, WAVEFORM_3BAND);
        assert(!memcmp(bands, back, 3));
    }
    fill(); stemwave_read_columns(shown, back, 1, WAVEFORM_3BAND);  /* an empty first step */
    assert(back[0] == 60 && back[1] == 20 && !back[2]);
    column.amplitude[0] = 17; stemwave_read_columns(&column, back, 1, WAVEFORM_RGB); assert(back[0] == 17);
    return 0;
}
''')

    def test_the_deck_follows_the_selection_and_gives_the_track_back(self):
        self.run_c(DECK + r'''
int main(void) {
    unsigned count = 7;
    deck(); settle();
    /* The full mix is the player's: no redraw for a load or drums that arrive. */
    assert(!requests); mix = (struct stems_mix_state){7, 7, 1}; settle(); assert(!requests);
    mix = (struct stems_mix_state){3, 3, 1};
    assert(!stemwave_track_heights(0, &count) && !count && !stemwave_track_heights(2, &count));
    /* VOCAL alone: half the height here, in green, and the track's heights kept. */
    mix.selected = 2; settle(); assert(requests == 1);
    assert(shown[5].amplitude[0] + shown[5].amplitude[1] + shown[5].amplitude[2] == 30);
    for (int i = 0; i < 3; i++) assert(shown[5].colour[i] == stemwave_pixel_of(STEMS_COLOUR_VOCAL));
    const uint8_t *heights = stemwave_track_heights(0, &count);
    assert(heights && count == 1024 && heights[0] == 60 && stemwave_decks[0].left[100] == 127);
    settle(); assert(requests == 1);
    /* The other part is painted again, from the track. */
    mix.selected = 1; settle(); assert(requests == 2 && mostly(shown[9].colour[1], 0));
    assert(stemwave_track_heights(0, &count)[0] == 60);
    /* Nothing playing: the whole track, in grey. */
    mix.selected = 0; settle();
    assert(shown[5].amplitude[1] == 20 && shown[5].amplitude[2] == 40 && stemwave_decks[0].left[0] == 255);
    unsigned grey = shown[5].colour[2]; assert((grey >> 11) == (grey & 31) && (grey >> 11) == (grey >> 6 & 31));
    /* Without a measured shape only the colour follows. */
    measured = 0; mix.selected = 2; settle(); assert(shown[5].amplitude[2] == 40 && mostly(shown[5].colour[2], 1));
    /* A package's own waveform comes first. */
    package = 1; mix.selected = 1; settle(); assert(shown[5].amplitude[0] == 10 && mostly(shown[5].colour[0], 0));
    /* Two parts of three keep the player's colours. */
    mix = (struct stems_mix_state){6, 7, 1}; settle(); assert(shown[5].amplitude[0] == 60 && shown[5].colour[0] == 0x02bc);
    /* Back to the full mix, and to the player's drawing. */
    mix = (struct stems_mix_state){7, 7, 1}; settle();
    assert(shown[5].colour[2] == 0x02bc && shown[5].amplitude[2] == 40 && !stemwave_track_heights(0, &count));
    /* While a set loads, whatever the last mix was, the track shows. */
    unsigned before = requests; mix = (struct stems_mix_state){1, 3, 0}; settle(); assert(requests == before);
    return 0;
}
''')

    def test_the_small_waveform_is_lowered_and_coloured(self):
        self.run_c(DECK + r'''
#define AT(x, y) window_pixels[(36 - (y)) * 520 + (x)]
int main(void) {
    void *windows[2] = {&held, 0};
    deck();
    for (unsigned x = 0; x < 512; x++) for (unsigned y = 0; y < 20; y++) AT(x, y) = y < 10 ? 0x02bc : 0xfd20;
    for (unsigned y = 0; y < 37; y++) { AT(7, y) = 0; AT(8, y) = AT(9, y) = SMALL_WAVE_CUE; AT(10, y) = 0; AT(512, y) = 0x1234; }
    uint16_t before[37 * 520]; memcpy(before, window_pixels, sizeof(before));
    /* The track as it is: the window is not even opened. */
    stemwave_small(0, (unsigned long)windows, 512); assert(!memcmp(before, window_pixels, sizeof(before)));
    struct stemwave_deck *state = &stemwave_decks[0];
    state->columns = 1024; state->tint = STEMS_COLOUR_VOCAL;
    memset(state->left, 128, 256); memset(state->left + 256, 0, 256);
    stemwave_small(0, (unsigned long)windows, 512);
    assert(mostly(AT(0, 0), 1) && mostly(AT(0, 9), 1) && !AT(0, 10) && !AT(0, 19));
    assert(AT(0, 0) == AT(0, 9) && AT(0, 0) == stemwave_pixel_of(STEMS_COLOUR_VOCAL));
    assert(!AT(300, 0) && !AT(300, 19));
    /* The position mark, its margins and what is beside the waveform stay. */
    assert(!AT(7, 0) && AT(8, 0) == SMALL_WAVE_CUE && AT(9, 36) == SMALL_WAVE_CUE && !AT(10, 3) && AT(512, 5) == 0x1234);
    /* Two parts of three: lower, in the player's colours. */
    memcpy(window_pixels, before, sizeof(before)); state->tint = 0;
    stemwave_small(0, (unsigned long)windows, 512); assert(AT(0, 0) == 0x02bc && AT(0, 9) == 0xfd20 && !AT(0, 10));
    /* BROWSE's strip is narrower: the same track over fewer columns. */
    memcpy(window_pixels, before, sizeof(before));
    stemwave_small(0, (unsigned long)windows, 400); assert(AT(199, 0) && !AT(200, 0) && AT(400, 0) == 0x02bc);
    assert(!window_locks); no_window = 1; stemwave_small(0, (unsigned long)windows, 512);
    stemwave_small(1, (unsigned long)windows, 512); stemwave_small(5, (unsigned long)windows, 512);
    return 0;
}
''')


if __name__ == "__main__":
    unittest.main()
