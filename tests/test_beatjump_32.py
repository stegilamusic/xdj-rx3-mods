# SPDX-License-Identifier: MPL-2.0
"""Beat Jump pads 7 and 8 read 32 between their own arrows, and never 8."""

import unittest

from tests import test_runtime_transitions as transitions


class BeatJumpPictureTests(unittest.TestCase):
    run_c = transitions.RuntimeTransitionTests.run_c

    def test_only_the_two_jump_pads_get_their_arrows_back(self):
        self.run_c(r"""
#include "beatjump-32bars/rx3_beatjump_module.c"
static unsigned int splices, claims, taken, drawn;
static int ready = 1, room = 4;
static int splice(unsigned int image, unsigned int from, unsigned int x, unsigned int width) {
    assert(image == 0x13f2u + splices && from == 0x1403u + (splices & 1u) && x == 60u && width == 30u);
    return (int)splices++ < room;
}
static int spliced(unsigned int image) { return ready && image >= 0x13f2u && image <= 0x13f5u; }
static int claim(const struct rx3_screen_client *client) { claims++; return client == &jump_screen; }
static void draw(void *render, const void *model, int x1, int y1, int x2, int y2, uint32_t image) {
    (void)render; (void)model; assert(x1 == 482 && y1 == 53 && x2 == 630 && y2 == 73); drawn = image;
}
static const struct rx3_image_service images = {.splice = splice, .spliced = spliced};
static const struct rx3_screen_service screen = {.claim = claim, .draw_image = draw};
static const struct rx3_services services = {.images = &images, .screen = &screen};
/* What the pad ends up showing. */
static unsigned int shows(uint16_t layer, uint16_t number, uint32_t picture) {
    uint8_t record[0x54] = {0};
    uint16_t box[4] = {482, 53, 630, 73};
    memcpy(record + 6, &number, 2); memcpy(record + 0x10, &layer, 2);
    memcpy(record + 0x18, box, 8); memcpy(record + 0x44, &picture, 4);
    drawn = 0;
    return jump_draw(record, record) ? drawn : picture;
}
int main(void) {
    rx3_framework = &services;
    assert(jump_start() && splices == 4 && claims == 1);
    assert(shows(0x1701, 0x15a, 0x1403) == 0x13f2 && shows(0x1701, 0x159, 0x1404) == 0x13f3);
    assert(shows(0x1701, 0x157, 0x1403) == 0x13f4 && shows(0x1701, 0x156, 0x1404) == 0x13f5);
    assert(shows(0x1801, 0x66, 0x1403) == 0x13f2 && shows(0x1801, 0x62, 0x1404) == 0x13f5);
    /* BEAT LOOP's own 32, the other deck's numbers, another window. */
    assert(shows(0x1701, 0x1ca, 0x1403) == 0x1403 && shows(0x1801, 0xd6, 0x1403) == 0x1403);
    assert(shows(0x1801, 0x157, 0x1403) == 0x1403 && shows(0x0301, 0x157, 0x1403) == 0x1403);
    assert(shows(0x1701, 0x157, 0x13de) == 0x13de);
    /* No table with the new pictures: the plain 32 stays, never the 8. */
    ready = 0; assert(shows(0x1701, 0x157, 0x1403) == 0x1403);
    splices = 0; room = 2; assert(!jump_start() && claims == 1);
    return 0;
}
""")


if __name__ == '__main__':
    unittest.main()
