/* SPDX-License-Identifier: MPL-2.0
 *
 * The strip: the pad row's second look, for a row that sets `strip`.
 *
 * A ruled title, one thin outlined toggle per control and, under each toggle,
 * the whole track as that control hears it with the deck's position across it.
 * It stands exactly where the player prints HOT CUE and its two rows of cells,
 * so leaving a pad mode for a strip moves nothing on the screen. The look
 * follows the stems page of the XDJ-AZ mods; the code is this project's own.
 *
 * The strip is one RGB565 picture rather than fifty native fills: a lane is a
 * bar per column, and one image draw costs the renderer the same whatever it
 * holds. Everything here is integer arithmetic over plain types, with no
 * player call and no signed division, so a test renders it on a computer.
 */
#ifndef RX3_PAD_STRIP_H
#define RX3_PAD_STRIP_H
#include "rx3_pad_layout.h"
#include "rx3_label_font.h"

/* The pane backdrop the picture replaces, and the screen row it starts on. */
#define RX3_STRIP_WIDTH     630
#define RX3_STRIP_HEIGHT     80
#define RX3_STRIP_SCREEN_Y  495
/* The player's own cells: 619 px from screen x 11 and 651, on rows 518 and
   548, under a caption whose capitals stand on row 500. */
#define RX3_STRIP_SPAN      619
#define RX3_STRIP_GAP         9
#define RX3_STRIP_TITLE_Y     5
#define RX3_STRIP_RULE_Y      9
#define RX3_STRIP_TITLE_GAP  10
#define RX3_STRIP_KEY_Y      23
#define RX3_STRIP_LANE_Y     53
#define RX3_STRIP_CELL_H     20
/* A finger is wider than a 20 px cell: a control owns both of its rows, the
   space between them and a margin around. */
#define RX3_STRIP_TOUCH_TOP    (RX3_STRIP_SCREEN_Y + RX3_STRIP_KEY_Y - 6)
#define RX3_STRIP_TOUCH_BOTTOM (RX3_STRIP_SCREEN_Y + RX3_STRIP_LANE_Y + RX3_STRIP_CELL_H + 4)

/* RGB888. `light` is the picture on the light theme, whose ground is the
   theme's own: see DM_GROUND in the theme-white module. */
struct rx3_strip_palette {
    uint32_t ground, rule, title, slot, off, lane_off, head;
};
static const struct rx3_strip_palette rx3_strip_palettes[2] = {
    {0x000000u, 0x232323u, 0x7d7d7du, 0x232323u, 0x8a8a8au, 0x404040u, 0xffffffu},
    {0xdcdcdcu, 0xefefefu, 0x707070u, 0xefefefu, 0x606060u, 0xb4b4b4u, 0x000000u},
};

struct rx3_strip_cell {
    const uint16_t *label;
    uint32_t colour, edge, face;       /* wave, outline and label, lit ground */
    unsigned char on, pressed, plain;  /* plain: a status, with no outline */
    unsigned char gauge;               /* show the level in the toggle */
    unsigned int level;                /* 0 to 100 */
    const uint8_t *peaks;              /* one per lane column, or null */
};
struct rx3_strip_view {
    const uint16_t *title;
    int light, origin, playhead;       /* playhead: lane column, or -1 */
    int count;
    struct rx3_strip_cell cells[RX3_PAD_CELL_MAX];
};

static void rx3_strip_fill(uint16_t *out, int x, int y, int width, int height, uint32_t rgb)
{
    const struct rx3_canvas canvas = {out, RX3_STRIP_WIDTH, RX3_STRIP_HEIGHT};
    rx3_canvas_fill(&canvas, x, y, width, height, rgb);
}

static void rx3_strip_text(uint16_t *out, const struct rx3_label_face *face, const uint16_t *text,
                           unsigned int pen, int y, unsigned int tracking, uint32_t rgb)
{
    const struct rx3_canvas canvas = {out, RX3_STRIP_WIDTH, RX3_STRIP_HEIGHT};
    rx3_label_draw(&canvas, face, text, pen, y, tracking, rgb);
}

/* The controls of one deck, in the picture's own columns. */
static int rx3_strip_cells(int count, int origin, struct rx3_pad_cell *cells)
{
    static const unsigned char even[RX3_PAD_CELL_MAX];
    return rx3_pad_spread(even, count, origin, RX3_STRIP_SPAN, RX3_STRIP_GAP, cells);
}

/* A quiet role would be a flat line in ten pixels. Each lane is drawn against
   its own loudest column, up to four times, and near-silence stays small. */
static void rx3_strip_normalise(uint8_t *peaks, unsigned int columns)
{
    unsigned int highest = 0;
    for (unsigned int i = 0; i < columns; i++) if (peaks[i] > highest) highest = peaks[i];
    if (highest <= 24u) return;
    unsigned int gain = 255u * 16u / highest;
    if (gain > 64u) gain = 64u;
    for (unsigned int i = 0; i < columns; i++) {
        unsigned int value = (peaks[i] * gain + 8u) >> 4;
        peaks[i] = (uint8_t)(value > 255u ? 255u : value);
    }
}

static void rx3_strip_key(uint16_t *out, const struct rx3_strip_palette *palette,
                          const struct rx3_strip_cell *cell, struct rx3_pad_cell box)
{
    int width = box.x2 - box.x1 + 1, lit = cell->on ? width : 0;
    uint32_t ink = cell->on ? cell->edge : palette->off;
    uint16_t text[24];
    unsigned int length = 0;

    while (cell->label && cell->label[length] && length < sizeof(text) / sizeof(*text) - 6u) {
        text[length] = cell->label[length];
        length++;
    }
    if (cell->gauge) {
        unsigned int level = cell->level > 100u ? 100u : cell->level;
        lit = (int)((unsigned int)width * level / 100u);
        text[length++] = ' ';
        if (level == 100u) text[length++] = '1';
        if (level >= 10u) text[length++] = (uint16_t)('0' + level / 10u % 10u);
        text[length++] = (uint16_t)('0' + level % 10u);
        text[length++] = '%';
        ink = cell->edge;
    }
    text[length] = 0;
    if (cell->plain) {
        rx3_strip_fill(out, box.x1, RX3_STRIP_KEY_Y, width, RX3_STRIP_CELL_H, palette->slot);
    } else {
        int border = cell->pressed ? 2 : 1;
        rx3_strip_fill(out, box.x1, RX3_STRIP_KEY_Y, width, RX3_STRIP_CELL_H, ink);
        rx3_strip_fill(out, box.x1 + border, RX3_STRIP_KEY_Y + border, width - 2 * border,
                       RX3_STRIP_CELL_H - 2 * border, palette->slot);
        if (lit > 2 * border)
            rx3_strip_fill(out, box.x1 + border, RX3_STRIP_KEY_Y + border, lit - 2 * border,
                           RX3_STRIP_CELL_H - 2 * border, cell->face);
    }
    unsigned int span = (unsigned int)width << 4;
    unsigned int wide = rx3_label_width(&rx3_label_face, text, 0u);
    rx3_strip_text(out, &rx3_label_face, text,
                   ((unsigned int)box.x1 << 4) + (span > wide ? (span - wide) >> 1 : 0u),
                   RX3_STRIP_KEY_Y + ((RX3_STRIP_CELL_H - rx3_label_face.capitals + 1) >> 1),
                   0u, ink);
}

static void rx3_strip_lane(uint16_t *out, const struct rx3_strip_palette *palette,
                           const struct rx3_strip_cell *cell, struct rx3_pad_cell box, int playhead)
{
    int width = box.x2 - box.x1 + 1, middle = RX3_STRIP_LANE_Y + RX3_STRIP_CELL_H / 2;
    unsigned int half = RX3_STRIP_CELL_H / 2 - 1;
    /* A muted role keeps its shape in grey: what comes back is on screen. */
    unsigned int level = cell->on && cell->level < 100u ? cell->level : 100u;

    rx3_strip_fill(out, box.x1, RX3_STRIP_LANE_Y, width, RX3_STRIP_CELL_H, palette->slot);
    if (!cell->peaks) return;
    for (int column = 0; column < width; column++) {
        int height = (int)(cell->peaks[column] * half * level / 25500u);
        if (height < 1) height = 1;
        rx3_strip_fill(out, box.x1 + column, middle - height, 1, height * 2,
                       cell->on ? cell->colour : palette->lane_off);
    }
    if (playhead >= 0 && playhead < width)
        rx3_strip_fill(out, box.x1 + playhead, RX3_STRIP_LANE_Y, 1, RX3_STRIP_CELL_H, palette->head);
}

static void rx3_strip_render(const struct rx3_strip_view *view, uint16_t *out)
{
    const struct rx3_strip_palette *palette = &rx3_strip_palettes[view->light ? 1 : 0];
    struct rx3_pad_cell cells[RX3_PAD_CELL_MAX];
    int count = rx3_strip_cells(view->count, view->origin, cells);
    unsigned int title = rx3_label_width(&rx3_title_face, view->title, 16u);
    unsigned int centre = ((unsigned int)view->origin << 4) + (RX3_STRIP_SPAN << 3);

    rx3_strip_fill(out, 0, 0, RX3_STRIP_WIDTH, RX3_STRIP_HEIGHT, palette->ground);
    rx3_strip_fill(out, view->origin, RX3_STRIP_RULE_Y, RX3_STRIP_SPAN, 1, palette->rule);
    if (title) {
        unsigned int left = centre - (title >> 1);
        rx3_strip_fill(out, (int)(left >> 4) - RX3_STRIP_TITLE_GAP, RX3_STRIP_RULE_Y,
                       (int)(title >> 4) + 2 * RX3_STRIP_TITLE_GAP, 1, palette->ground);
        rx3_strip_text(out, &rx3_title_face, view->title, left, RX3_STRIP_TITLE_Y, 16u, palette->title);
    }
    for (int i = 0; i < count; i++) {
        rx3_strip_key(out, palette, &view->cells[i], cells[i]);
        if (!view->cells[i].plain)
            rx3_strip_lane(out, palette, &view->cells[i], cells[i], view->playhead);
    }
}
#endif
