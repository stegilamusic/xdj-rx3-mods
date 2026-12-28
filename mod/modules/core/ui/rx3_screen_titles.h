/* SPDX-License-Identifier: MPL-2.0
 *
 * SOURCE, UTILITY and SHORTCUT, on the top left of their screens.
 *
 * The three titles are pictures lettered on the grey of a panel, and the bar
 * they stand on is black: a box shows around each, faint on the dark screen and
 * plain on the light one. Here they take the ground of the bar. Integer
 * arithmetic over plain types, so a test runs it.
 */
#ifndef RX3_SCREEN_TITLES_H
#define RX3_SCREEN_TITLES_H
#include "../api/rx3_platform.h"

#define RX3_SCREEN_TITLE_UTILITY  0x0709u
#define RX3_SCREEN_TITLE_SHORTCUT 0x07cbu
#define RX3_SCREEN_TITLE_SOURCE   0x0d87u
#define RX3_SCREEN_TITLE_PANEL    0x18c3u

/* One of the three, RGB565. 0 leaves the player's. */
static int rx3_screen_title_retouch(unsigned int image, uint16_t *pixels, unsigned int width, unsigned int height)
{
    if (!(image == RX3_SCREEN_TITLE_UTILITY && width == 92u && height == 23u) &&
        !(image == RX3_SCREEN_TITLE_SHORTCUT && width == 132u && height == 23u) &&
        !(image == RX3_SCREEN_TITLE_SOURCE && width == 104u && height == 21u)) return 0;
    for (unsigned int i = 0; i < width * height; i++)
        if (pixels[i] == RX3_SCREEN_TITLE_PANEL) pixels[i] = 0;
    return 1;
}
#endif
