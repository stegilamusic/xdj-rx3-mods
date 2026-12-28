# SPDX-License-Identifier: MPL-2.0
"""EQ KNOBS: HI, MID and LOW as the player's EQ, or as the volumes of the stems."""
import json
import unittest

from tests import test_runtime_transitions as transitions

FEATURE = transitions.MODULES / "stems/rx3_stems_feature.h"

# A mixer of four inputs and three bands, which counts what reaches it.
HARNESS = r'''
#include <math.h>
typedef struct rx3_stereo Float2;
#include "core/api/rx3_module_api.h"
static const char *choice = "eq";
static const char *value(const char *key) { return strcmp(key, "stems.knobs") ? "echo" : choice; }
static const struct rx3_settings_service settings = {.value = value};
static int deck_bpm(unsigned int deck) { (void)deck; return 12000; }
static const struct rx3_audio_service audio = {.deck_bpm = deck_bpm};
static struct rx3_panel_service panels;
static const struct rx3_services services = {.settings = &settings, .audio = &audio, .panels = &panels};
static const struct rx3_services *rx3_framework = &services;
static void log_line(const char *text) { (void)text; }
#include "stems/rx3_stems_decl.h"
#define TAB_IMAGE_STEMS 0x1601u
static int blink_phase_is_on(void) { return 1; }
static int stems_any_deck_loading(void) { return 0; }
static void stems_blink_idle(void) {}
static unsigned int now_ms(void) { return 0; }
#include "stems/rx3_stems_panel.h"
#include "stems/rx3_stems_echo.h"
#include "stems/rx3_stems_eq.h"
''' + "".join(transitions.function(FEATURE, name) + "\n"
              for name in ("stems_pads_held", "stems_pad_echoes", "stems_pad_bit", "stems_pad",
                           "stems_light")) + r'''
#define FRAMES 3000
static Short2 pcm[2][FRAMES];
static float eq[4][3]; static unsigned route[2], writes;
static void native_set(void *mixer, unsigned input, unsigned band, uint32_t bits) {
    assert(mixer == eq && input < 4 && band < 3); memcpy(&eq[input][band], &bits, 4); writes++;
}
static uint32_t native_get(void *mixer, unsigned input, unsigned band) {
    uint32_t bits; assert(mixer == eq); memcpy(&bits, &eq[input][band], 4); return bits;
}
static unsigned native_route(void *mixer, unsigned input) { assert(mixer == eq); return route[input]; }
static void *kept_mixer = eq;
static struct stems_deck_context *c = &stems_decks[0];
static void ready(unsigned deck, unsigned count) {
    struct stems_deck_context *d = &stems_decks[deck];
    d->payload_count = count; d->selection = count > 1 ? 0x77u : 0x33u;
    d->status = 2; d->armed = 1; d->reader = d;
    for (unsigned i = 0; i < count; i++)
        d->payloads[i] = (struct stem_payload){.data = pcm[i], .frames = FRAMES, .format = FORMAT_S16, .pcm_gain = 1.0f};
    stems_reset_mix(d);
}
static void begin(void) {
    for (unsigned i = 0; i < 4; i++) for (unsigned j = 0; j < 3; j++) eq[i][j] = 0.5f;
    for (unsigned i = 0; i < 2; i++) for (unsigned j = 0; j < 3; j++) stems_knob[i][j] = STEMS_KNOB_UNKNOWN;
    route[0] = 0; route[1] = 1; writes = 0;
    mixer_eq_set = native_set; mixer_eq_get = native_get; mixer_route_get = native_route;
    mixer_kept = &kept_mixer; stems_knobs_ready = 1; stems_knobs_chosen = 0;
    __atomic_store_n(&stems_callbacks_enabled, 1u, __ATOMIC_SEQ_CST);
    stems_page.held[0] = stems_page.up = 1u;
    stems_knobs_tick();
}
enum {HI, MID, LOW};
static void turn(unsigned input, unsigned band, float to) {
    uint32_t bits; memcpy(&bits, &to, 4); stems_knob_turned(eq, input, band, bits);
}
static int tap(unsigned code) {
    struct rx3_pad_event press = {code, 0, 1, 0, 2, 0}, lift = {code, 3, 1, 0, 2, 0};
    int taken = stems_pad(&press); return stems_pad(&lift) && taken;
}
'''


class StemEqTests(unittest.TestCase):
    run_c = transitions.RuntimeTransitionTests.run_c

    def test_the_middle_is_whole_and_the_ends_are_silence_and_twice(self):
        self.run_c(HARNESS + r'''
static unsigned volume(float at) { uint32_t bits; memcpy(&bits, &at, 4); return stems_knob_volume(bits); }
int main(void) {
    assert(volume(0.0f) == 0 && volume(0.5f) == STEMS_VOLUME_WHOLE && volume(1.0f) == 255);
    assert(volume(-0.0f) == 0 && volume(-1.0f) == 0 && volume(2.0f) == 255 && volume(NAN) == 0);
    /* The five positions the player reads as flat, and no others. */
    unsigned last = 0;
    for (unsigned step = 0; step < 256; step++) {
        unsigned now = volume((float)step / 255.0f);
        assert(now >= last && now - last <= 2 && (now == STEMS_VOLUME_WHOLE) == (step >= 126 && step <= 130));
        last = now;
    }
    /* In percent, as the panel names it. */
    ready(0, 2); c->volumes = STEMS_VOLUMES_WHOLE; c->knobs = 0xffffffu;
    static const unsigned turned[5] = {0, 64, 128, 192, 255}, percent[5] = {0, 50, 100, 150, 200};
    for (unsigned i = 0; i < 5; i++) {
        stems_set_volume(c, STEMS_VOCAL, turned[i]);
        assert(stems_level(c, 2) == percent[i] && stems_level(c, 1) == 100 && stems_level(c, 4) == 100);
        assert(!(stems_selected(c) & 2u) == !turned[i]);
    }
    stems_set_level(c, 2, 50); assert(stems_level(c, 2) == 100);
    /* A volume no knob is behind counts for nothing. */
    c->knobs = 0; assert(stems_level(c, 2) == 50);
    return 0;
}
''')

    def test_the_knobs_are_the_eq_until_they_are_given_to_the_stems(self):
        self.run_c(HARNESS + r'''
int main(void) {
    begin(); ready(0, 2); ready(1, 2);
    /* Classic, the default: every turn goes to the mixer, and nothing else does. */
    turn(0, HI, 0.25f); turn(1, LOW, 0.0f); turn(3, MID, 0.75f); stems_knobs_tick();
    assert(eq[0][HI] == 0.25f && eq[1][LOW] == 0.0f && eq[3][MID] == 0.75f && writes == 3);
    assert(!c->knobs && stems_level(c, 2) == 100);
    /* Taken: the bands go flat and the parts go where the knobs stand, on both decks. */
    choice = "stems"; stems_knobs_tick();
    for (unsigned i = 0; i < 2; i++) for (unsigned j = 0; j < 3; j++) assert(eq[i][j] == 0.5f);
    assert(c->knobs == 0xffffffu && stems_level(c, 2) == 51 && stems_level(c, 1) == 100 && stems_level(c, 4) == 100);
    assert(stems_level(&stems_decks[1], 4) == 0 && stems_level(&stems_decks[1], 2) == 100);
    /* A turn is heard at once and never reaches the EQ. HI, MID, LOW: VOCAL, INST, DRUMS. */
    writes = 0;
    turn(0, HI, 0.0f); assert(stems_level(c, 2) == 0 && stems_selected(c) == 5u);
    turn(0, MID, 1.0f); assert(stems_level(c, 1) == 200);
    turn(0, LOW, 0.5f); assert(stems_level(c, 4) == 100);
    stems_knobs_tick(); assert(!writes);
    /* The microphone's EQ is its own. */
    turn(3, MID, 0.1f); assert(eq[3][MID] == 0.1f && writes == 1);
    /* Given back: every part whole, every band where its knob stands. */
    choice = "eq"; stems_knobs_tick();
    assert(!c->knobs && stems_level(c, 2) == 100 && stems_level(c, 1) == 100);
    assert(eq[0][HI] == 0.0f && eq[0][MID] == 1.0f && eq[0][LOW] == 0.5f && eq[1][LOW] == 0.0f);
    return 0;
}
''')

    def test_a_knob_with_no_part_to_move_stays_with_the_eq(self):
        self.run_c(HARNESS + r'''
static int flat(void) { return eq[0][HI] == 0.5f && eq[0][MID] == 0.5f && eq[0][LOW] == 0.5f; }
static int turned(void) { return eq[0][HI] == 0.2f && eq[0][MID] == 0.3f && eq[0][LOW] == 0.4f; }
int main(void) {
    choice = "stems"; begin();
    /* A track without stems. */
    turn(0, HI, 0.2f); turn(0, MID, 0.3f); turn(0, LOW, 0.4f); stems_knobs_tick(); assert(turned() && !c->knobs);
    /* They come in, and go again. */
    ready(0, 2); stems_knobs_tick(); assert(flat() && c->knobs == 0xffffffu);
    c->status = 1; stems_knobs_tick(); assert(turned() && !c->knobs);
    c->status = 2; stems_knobs_tick(); assert(flat());
    c->armed = 0; stems_knobs_tick(); assert(turned()); c->armed = 1;
    /* The channel on another input: PHONO, the computer, the other deck. */
    for (unsigned other = 1; other < 10; other++) {
        stems_knobs_tick(); assert(flat());
        route[0] = other; stems_knobs_tick(); assert(turned() && !c->knobs); route[0] = 0;
    }
    /* No DRUMS on this track: LOW is still the EQ's. */
    ready(0, 1); stems_knobs_tick();
    assert(eq[0][HI] == 0.5f && eq[0][MID] == 0.5f && eq[0][LOW] == 0.4f && c->knobs == 0x00ffffu);
    turn(0, LOW, 0.9f); turn(0, HI, 0.9f); assert(eq[0][LOW] == 0.9f && eq[0][HI] == 0.5f);
    /* What a turn left behind while the knobs changed hands is put right. */
    eq[0][HI] = 0.9f; stems_knobs_tick(); assert(eq[0][HI] == 0.5f);
    c->knobs_wanted = 0; stems_knobs_tick(); eq[0][HI] = 0.5f; stems_knobs_tick(); assert(eq[0][HI] == 0.9f);
    /* Without a mixer yet, or on a player that is not this one, nothing is touched. */
    writes = 0; kept_mixer = 0; stems_knobs_tick(); kept_mixer = eq; stems_knobs_ready = 0; stems_knobs_tick(); assert(!writes);
    stems_knobs_ready = 1;
    /* The module goes: the EQ has its knobs back. */
    c->knobs_wanted = 1; stems_knobs_tick(); assert(eq[0][HI] == 0.5f);
    stems_knobs_remove(); assert(eq[0][HI] == 0.9f && !c->knobs && !stems_knobs_ready);
    return 0;
}
''')

    def test_pads_and_knobs_never_hide_each_other(self):
        self.run_c(HARNESS + r'''
int main(void) {
    choice = "stems"; begin(); ready(0, 2);
    /* A part turned down by finger, one cut: on, and off, when the knobs come. */
    stems_set_level(c, 2, 30); stems_set_level(c, 4, 0); stems_knobs_tick();
    assert(stems_level(c, 2) == 100 && stems_level(c, 4) == 0);
    /* The pad cuts, and brings the part back at its knob. */
    turn(0, HI, 0.25f); assert(tap(0x4117u) && stems_level(c, 2) == 0);
    turn(0, HI, 0.75f); assert(stems_level(c, 2) == 0);
    assert(tap(0x4117u) && stems_level(c, 2) == 149);
    /* Silent by its knob alone: the pad leaves it on, so the knob always brings it back. */
    turn(0, HI, 0.0f); assert(tap(0x4117u) && !stems_level(c, 2)); turn(0, HI, 0.5f); assert(stems_level(c, 2) == 100);
    turn(0, HI, 0.0f); assert(tap(0x411bu) && !c->echo_request); turn(0, HI, 0.5f); assert(stems_level(c, 2) == 100);
    /* The panel tells the two apart: 0% for the knob, dark for the pad. */
    turn(0, HI, 0.0f); assert(stems_slider_visible(0, 0) && !stems_slider_get(0, 0) && !stems_is_on(0, 0, 0));
    turn(0, HI, 0.5f); assert(tap(0x4117u) && !stems_slider_visible(0, 0)); assert(tap(0x4117u));
    turn(0, HI, 1.0f); assert(stems_slider_visible(0, 0) && stems_slider_get(0, 0) == 200);
    /* Finger and knob share the volume: the last one to move sets it. */
    stems_slider_set(0, 0, 40, 1); assert(stems_level(c, 2) == 40);
    turn(0, HI, 0.5f); assert(stems_level(c, 2) == 100);
    stems_slider_set(0, 0, 0, 1); assert(stems_level(c, 2) == 0);
    turn(0, HI, 0.6f); assert(stems_level(c, 2) == 0 && tap(0x4117u) && stems_level(c, 2) > 100);
    return 0;
}
''')

    def test_pad_4_and_the_eq_cell_speak_for_one_deck(self):
        self.run_c(HARNESS + r'''
static struct rx3_light look(unsigned control) {
    struct rx3_light light = {RX3_LIGHT_NATIVE, 0u}; stems_light(0, control, &light); return light;
}
static int says(const uint16_t *text, const char *word) {
    while (*word) if (*text++ != (unsigned char)*word++) return 0;
    return !*text;
}
int main(void) {
    begin(); ready(0, 2); ready(1, 1);
    /* The last cell of either deck, whatever parts come before. */
    assert(stems_live_count(0) == 4 && stems_live_count(1) == 3);
    for (unsigned deck = 0; deck < 2; deck++) {
        unsigned widget = 3u - deck;
        assert(says(stems_caption(deck, widget, 0), "EQ") && stems_widget_kind(deck, widget) == RX3_PAD_TOGGLE);
        assert(says(stems_strip_note(deck, widget, 0), "CLASSIC") && !stems_is_on(deck, widget, 0));
        assert(!stems_strip_tint(deck, widget) && !stems_strip_note(deck, 0, 0));
    }
    assert(look(3).state == RX3_LIGHT_DIM && look(3).rgb == 0xffffffu);
    /* Pad 4: this deck alone, and back. */
    assert(tap(0x411au)); stems_knobs_tick();
    assert(c->knobs == 0xffffffu && !stems_decks[1].knobs && stems_selected(c) == 7u);
    assert(says(stems_strip_note(0, 3, 0), "STEMS") && stems_is_on(0, 3, 0) && look(3).state == RX3_LIGHT_ON);
    assert(tap(0x411au)); stems_knobs_tick(); assert(!c->knobs && look(3).state == RX3_LIGHT_DIM);
    /* The cell does the same, and the row is drawn again. */
    while (stems_panel_needs_refresh()) {}
    stems_fire(1, 2, 0); stems_knobs_tick(); assert(stems_panel_needs_refresh() && !stems_panel_needs_refresh());
    assert(stems_decks[1].knobs == 0x00ffffu && !c->knobs);
    /* A knob that moves a part is drawn too. */
    turn(1, HI, 0.75f); assert(stems_panel_needs_refresh());
    /* Utility then speaks for both, but only when it changes. */
    stems_knobs_tick(); assert(stems_decks[1].knobs);
    choice = "stems"; stems_knobs_tick(); assert(c->knobs && stems_decks[1].knobs);
    assert(tap(0x411au)); stems_knobs_tick(); stems_knobs_tick(); assert(!c->knobs && stems_decks[1].knobs);
    /* Pad 8 has nothing to do. No stems, or no way to the mixer: no cell and a dark pad. */
    assert(look(7).state == RX3_LIGHT_DIM && !look(7).rgb && tap(0x411eu) && !c->knobs_wanted);
    stems_knobs_ready = 0;
    assert(stems_live_count(0) == 3 && !look(3).rgb && tap(0x411au) && !c->knobs_wanted);
    stems_knobs_ready = 1; c->status = 0;
    assert(stems_live_count(0) == 1 && says(stems_caption(0, 0, 0), "NO STEMS") && tap(0x411au) && !c->knobs_wanted);
    return 0;
}
''')

    def test_the_middle_plays_the_track_bit_for_bit(self):
        self.run_c(HARNESS + r'''
static Float2 track[FRAMES], out[FRAMES];
static void play(int from, int to) {          /* a window of 25 around every frame */
    for (int at = from; at < to; at++) {
        Float2 window[25]; memcpy(window, track + at, sizeof(window));
        stems_mix(c, at, window, 25); out[at + 12] = window[12];
    }
}
int main(void) {
    for (int i = 0; i < FRAMES; i++) {
        track[i] = (Float2){(float)(i * 7919 % 60013 - 30000) / 32771.0f, (float)(i * 31 % 997 + 1) / 1013.0f};
        for (int j = 0; j < 2; j++) pcm[j][i] = (Short2){(int16_t)(i * (j + 3) % 9000), (int16_t)-(i * (j + 5) % 7000)};
    }
    choice = "stems"; begin(); ready(0, 2); stems_knobs_tick();
    play(0, 200); assert(!memcmp(out + 12, track + 12, 188 * sizeof(Float2)));
    for (unsigned band = 0; band < 3; band++) {
        int at = 200 + (int)band * 900;
        turn(0, band, band == 1 ? 1.0f : 0.1f); play(at, at + 450);
        assert(memcmp(out + at + 400, track + at + 400, 50 * sizeof(Float2)));
        turn(0, band, 0.5f); play(at + 450, at + 900);
        /* 256 frames after the knob is back, not one bit differs. */
        assert(!memcmp(out + at + 750, track + at + 750, 150 * sizeof(Float2)));
    }
    return 0;
}
''')


class FadeTests(unittest.TestCase):
    """A change of levels as it is heard, not as it is read."""
    run_c = transitions.RuntimeTransitionTests.run_c

    def test_a_change_takes_256_frames_of_sound_whatever_the_reads(self):
        self.run_c(HARNESS + r'''
static float heard(int at, int step) {        /* one frame out of a window of 25 */
    static float last; (void)step;
    Float2 window[25]; for (int i = 0; i < 25; i++) window[i] = (Float2){1.0f, -1.0f};
    stems_mix(c, at - 12, window, 25);
    for (int i = 0; i < 25; i++) assert(window[i].left == -window[i].right);
    last = window[12].left; return last;
}
int main(void) {
    for (int i = 0; i < FRAMES; i++) pcm[0][i] = (Short2){16384, -16384};
    ready(0, 1);
    /* Forwards, backwards, and at a DJ's speeds: never a step, always an end. */
    for (int step = -3; step <= 3; step++) {
        if (!step) continue;
        int at = step > 0 ? 500 : 2500, changing = 0;
        stems_set_mask(c, 7u); for (int i = 0; i < 400; i++) heard(at += step, step);
        float was = heard(at, step); assert(was == 1.0f);
        stems_set_level(c, 2, 0);
        for (int i = 0; i < 400; i++) {
            float now = heard(at += step, step), move = was - now;
            assert(move >= 0.0f && move <= 0.51f * 4.0f / 256.0f);
            changing += move != 0.0f; was = now;
        }
        int size = step < 0 ? -step : step;
        assert(was == 0.5f && changing >= 250 / size && changing <= 260 / size + 1);
    }
    /* A knob turned quickly: one new volume every few frames, still no step. */
    int at = 500; c->volumes = STEMS_VOLUMES_WHOLE; c->knobs = 0xffffffu; stems_set_mask(c, 7u);
    for (int i = 0; i < 400; i++) heard(at++, 1);
    float was = 1.0f;
    for (int i = 0; i < 1200; i++) {
        if (!(i % 7)) stems_set_volume(c, STEMS_VOCAL, (unsigned)(i < 900 ? 128 - i / 7 : 0));
        float now = heard(at++, 1); assert(now <= was + 1e-6f && was - now < 0.01f); was = now;
    }
    assert(was == 0.5f);
    return 0;
}
''')

    def test_a_loop_shorter_than_the_fade_still_ends_it(self):
        self.run_c(HARNESS + r'''
int main(void) {
    for (int i = 0; i < FRAMES; i++) pcm[0][i] = (Short2){16384, -16384};
    ready(0, 1);
    static const int lengths[4] = {100, 200, 345, 700}, blocks[3] = {25, 25, 64};
    for (int l = 0; l < 4; l++) for (int b = 0; b < 3; b++) for (int press = 0; press < lengths[l]; press += 13) {
        int hop = b ? blocks[b] : 1;
        float low = 1.0f;
        stems_set_mask(c, 7u); stems_reset_mix(c);
        for (int pass = 0; pass < 40; pass++) for (int at = 1000; at < 1000 + lengths[l]; at += hop) {
            if (pass > 1 || (pass == 1 && at - 1000 >= press)) stems_set_level(c, 2, 0);
            Float2 window[64]; for (int i = 0; i < blocks[b]; i++) window[i] = (Float2){1.0f, -1.0f};
            stems_mix(c, at, window, (unsigned)blocks[b]);
            /* Never back towards the part that was cut, on any pass. */
            float now = window[0].left; assert(now <= low + 1e-6f); low = now;
            if (pass > 35) assert(now < 0.5002f && window[blocks[b] - 1].left < 0.5002f);
        }
    }
    return 0;
}
''')


class SettingTests(unittest.TestCase):
    def test_utility_offers_the_choice_live_and_starts_on_the_eq(self):
        manifest = json.loads((transitions.MODULES / "stems/manifest.json").read_text(encoding="utf-8"))
        row = next(s for s in manifest["settings"] if s["key"] == "knobs")
        self.assertEqual([word for word, _ in row["choices"]], ["eq", "stems"])
        self.assertTrue(row["live"])


if __name__ == "__main__":
    unittest.main()
