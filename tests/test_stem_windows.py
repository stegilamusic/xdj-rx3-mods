# SPDX-License-Identifier: MPL-2.0
"""The stems mix as the player asks for it: a window of 25 frames for every frame played."""
import unittest

from tests import test_runtime_transitions as transitions

WINDOWS = r'''
#include <stdlib.h>
#include "stems/rx3_stems_decl.h"
#include "stems/rx3_stems_audio.h"
#define FRAMES 6000
#define WINDOW 25
static Short2 pcm[3][FRAMES];
static struct rx3_stereo track[FRAMES], window[FRAMES];
static struct stems_deck_context *c = &stems_decks[0];
static unsigned seed = 7u;
static unsigned any(void) { seed = seed * 1103515245u + 12345u; return seed >> 8; }

static void load(unsigned parts, int gained) {
    for (unsigned i = 0; i < FRAMES; i++) {
        track[i].left = track[i].right = 0.0f;
        for (unsigned j = 0; j < 3u; j++) {
            pcm[j][i] = (Short2){(int16_t)(any() % 20000u - 10000u), (int16_t)(any() % 20000u - 10000u)};
            track[i].left += pcm[j][i].left / 40000.0f; track[i].right += pcm[j][i].right / 40000.0f;
        }
        if (any() % 50u < 2u) track[i] = (struct rx3_stereo){0.0f, -0.0f};
        if (any() % 50u < 2u) track[i].left = 0.0f;
    }
    c->selection = 0xffu; c->payload_count = parts;
    for (unsigned j = 0; j < parts; j++)
        c->payloads[j] = (struct stem_payload){.data = pcm[j], .frames = FRAMES - 100u,
            .format = gained ? FORMAT_S16_GAIN : FORMAT_S16, .pcm_gain = gained ? 1.25f : 1.0f};
    stems_reset_mix(c);
}

/* What one window has to be: every part at its own level, silence left alone. */
static void check(int position, unsigned frames, const float level[4]) {
    for (unsigned i = 0; i < frames; i++) {
        int at = position + (int)i;
        window[i] = at >= 0 && at < FRAMES ? track[at] : (struct rx3_stereo){0.5f, -0.5f};
    }
    stems_mix(c, position, window, frames);
    for (unsigned i = 0; i < frames; i++) {
        int at = position + (int)i;
        struct rx3_stereo want = at >= 0 && at < FRAMES ? track[at] : (struct rx3_stereo){0.5f, -0.5f};
        if (at >= 0 && at < FRAMES - 100 && (want.left != 0.0f || want.right != 0.0f)) {
            want.left *= level[0]; want.right *= level[0];
            for (unsigned j = 0; j < c->payload_count; j++) {
                float gain = (level[j + 1u] - level[0]) * c->payloads[j].pcm_gain / 32768.0f;
                want.left += pcm[j][at].left * gain; want.right += pcm[j][at].right * gain;
            }
        }
        float left = window[i].left - want.left, right = window[i].right - want.right;
        assert(left < 1e-6f && left > -1e-6f && right < 1e-6f && right > -1e-6f);
    }
}

static void levels(const unsigned wanted[4], float level[4]) {
    for (unsigned j = 0; j < 4u; j++) {
        stems_set_level(c, 1u << j, wanted[j]);
        level[j] = (float)wanted[j] * 0.01f;
    }
    level[3] = c->payload_count == 3u ? level[0] : level[3];  /* legacy bass follows INST */
    for (unsigned i = 0; i < 512u; i++) window[i] = (struct rx3_stereo){0.5f, 0.5f};
    stems_mix(c, 0, window, 512u);                             /* past the fade */
    stems_mix(c, 512, window, 1u);
    assert(!c->fading);
}
'''


class StemWindowTests(unittest.TestCase):
    run_c = transitions.RuntimeTransitionTests.run_c

    def test_overlapping_windows_equal_a_direct_mix(self):
        self.run_c(WINDOWS + r'''
int main(void) {
    static const unsigned steps[8][4] = {{100,100,100,100}, {100,0,100,100}, {0,100,0,0}, {0,0,0,0},
                                         {100,0,0,0}, {60,100,20,0}, {100,100,0,100}, {100,37,100,100}};
    for (unsigned parts = 1; parts <= 3u; parts++) for (int gained = 0; gained < 2; gained++) {
        load(parts, gained);
        for (unsigned s = 0; s < 8u; s++) {
            float level[4]; levels(steps[s], level);
            for (int at = -40; at < 900; at++) check(at, WINDOW, level);          /* played */
            for (int at = 900; at > 100; at -= 3) check(at, WINDOW, level);       /* backwards */
            for (int at = FRAMES - 200; at < FRAMES + 10; at++) check(at, WINDOW, level);   /* past the parts */
            for (unsigned i = 0; i < 400u; i++)                                   /* jumps, any size */
                check((int)(any() % (FRAMES + 100u)) - 50, 1u + any() % 700u, level);
        }
    }
    return 0;
}
''')

    def test_a_window_works_out_only_the_frames_new_to_it(self):
        self.run_c(WINDOWS + r'''
int main(void) {
    load(2u, 0);
    float level[4]; levels((const unsigned[4]){100, 0, 100, 0}, level);
    check(1000, WINDOW, level);
    assert(c->kept.from == 1000 && c->kept.to == 1000 + WINDOW);
    /* Spoil the parts under the frames already read: what is kept must not look again. */
    Short2 kept = pcm[0][1010]; pcm[0][1010].left = (int16_t)(kept.left + 9000);
    window[0] = track[1010]; stems_mix(c, 1010, window, 1u);
    float left = window[0].left - (track[1010].left - kept.left / 32768.0f);
    assert(track[1010].left == 0.0f || (left < 1e-6f && left > -1e-6f));
    pcm[0][1010] = kept;
    /* The player reads something else there: a track fills in as it loads. */
    for (unsigned i = 1000; i < 1100u; i++) track[i] = (struct rx3_stereo){0.0f, 0.0f};
    check(1003, WINDOW, level);
    for (unsigned i = 1000; i < 1100u; i++) track[i] = (struct rx3_stereo){0.25f, 0.125f + (float)i / 4096.0f};
    check(1004, WINDOW, level); check(1005, WINDOW, level);
    /* A new level, a new set: nothing kept from before is used again. */
    levels((const unsigned[4]){100, 50, 100, 0}, level); check(1000, WINDOW, level);
    pcm[0][1010].left = (int16_t)(kept.left / 2); stems_reset_mix(c);
    levels((const unsigned[4]){100, 50, 100, 0}, level); check(1000, WINDOW, level);
    return 0;
}
''')

    def test_all_on_leaves_the_track_bit_for_bit(self):
        self.run_c(WINDOWS + r'''
int main(void) {
    load(2u, 1);
    for (int at = 0; at < 2000; at += 7) {
        memcpy(window, track + at, WINDOW * sizeof(track[0]));
        stems_mix(c, at, window, WINDOW);
        assert(!memcmp(window, track + at, WINDOW * sizeof(track[0])));
    }
    return 0;
}
''')


if __name__ == "__main__":
    unittest.main()
