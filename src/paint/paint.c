/* Page paint: the drawing. The screen that it draws on is at 0x0000 (MMU0 and
 * MMU1), 16K at a time, while a function runs. The pictures are at 0xE000 (MMU7).
 * An interrupt can come: it uses neither. */
#include <stdint.h>
#include <string.h>
#include <arch/zxn.h>
#include <intrinsic.h>

#include "mem/mem.h"
#include "dma/dma.h"
#include "palette/palette.h"
#include "sprite/sprite.h"
#include "spooge.h"
#include "game/game.h"
#include "game/pages.h"
#include "game/screen.h"
#include "game/ramps.h"
#include "game/variants.h"

#define PIC_AT          0xE000
#define ROM             0xFF
#define ROOM_ROWS       8       /* the first row under the panel */
#define TILE_PIXELS     64
#define TEXT_MAX        64      /* the longest text of the game has 61 */
#define ARROW_LEFT      47      /* tiles of set a, 2 x 2 */
#define ARROW_RIGHT     51
#define LIVES_X         152
#define LIVES_Y         28

/* The first page of each source, so that a tile's address finds its picture. */
typedef struct {
    uint16_t from, to;          /* addresses of the original */
    uint8_t page;
    uint16_t off;
} tiles_t;

#define TILES           (PIC_TILES_FONT + 1)
static tiles_t tiles[TILES];
#define FRAMES          (PIC_MENU_TITLE - PIC_SPRITES_F1)
static tiles_t pictures[FRAMES];
static pic_t logo, marker, title;

static uint8_t paper;           /* the colour behind the text */
static uint8_t first_frame[THINGS - 1];
static uint8_t pattern[2 * 256];

/* --- the screen in memory --------------------------------------------------*/

/* Maps the 16K that has line y of the screen in `page`, and the pages after it
 * line by line. Returns where pixel (x, y) is. The lines up to 32 more are there. */
static uint8_t *screen_at(uint8_t x, uint8_t y)
{
    uint8_t page = page_to + (y >> 5);

    ZXN_WRITE_MMU0(page);
    ZXN_WRITE_MMU1(page + 1);
    return SP_PTR(((uint16_t)(y & 31) << 8) | x);
}

static void screen_close(void)
{
    ZXN_WRITE_MMU0(ROM);
    ZXN_WRITE_MMU1(ROM);
}

/* 8 x 8 pixels. 227 in the source becomes `behind`. */
static void cell_put(const uint8_t *from, uint8_t *to, uint8_t behind) __naked __preserves_regs(iyl,iyh) __z88dk_callee
{
    (void)from;
    (void)to;
    (void)behind;
__asm
    pop bc
    pop hl                      ; hl = from
    pop de                      ; de = to
    dec sp
    pop af                      ; a = behind
    push bc
    ld c,a
    ld b,8
cell_put_row:
    push de
    REPT 8
    ld a,(hl)
    inc hl
    cp a,PIC_TRANSPARENT
    jr nz,ASMPC+3               ; over the next instruction
    ld a,c
    ld (de),a
    inc e
    ENDR
    pop de
    inc d
    djnz cell_put_row
    ret
__endasm;
}

/*
static void cell_put(const uint8_t *from, uint8_t *to, uint8_t behind)
{
    uint8_t x, y;

    for (y = 0; y < 8; ++y, to += 256)
        for (x = 0; x < 8; ++x, ++from)
            to[x] = *from == PIC_TRANSPARENT ? behind : *from;
}
*/

/* The shape of 8 x 8 pixels in colours of its own: `ink` for the first row, and
 * `step` more for each row after it. Uses the second register set. */
static void shape_put(const uint8_t *from, uint8_t *to, uint8_t behind, uint8_t ink, uint8_t step) __naked __preserves_regs(iyl,iyh) __z88dk_callee
{
    (void)from;
    (void)to;
    (void)behind;
    (void)ink;
    (void)step;
__asm
    pop bc                      ; the return address
    pop hl                      ; hl = from
    pop de                      ; de = to
    exx
    pop de                      ; e2 = behind, d2 = ink
    dec sp
    pop af                      ; a = step
    ld b,a                      ; b2 = step
    exx
    push bc
    ld b,8
shape_put_row:
    exx
    ld a,d
    exx
    ld c,a                      ; c = the ink of this row
    push de
    REPT 8
    ld a,(hl)
    inc hl
    cp a,PIC_TRANSPARENT
    ld a,c
    jr nz,ASMPC+5               ; over the next three instructions
    exx
    ld a,e
    exx
    ld (de),a
    inc e
    ENDR
    pop de
    inc d
    exx
    ld a,d
    add a,b
    ld d,a
    exx
    djnz shape_put_row
    ret
__endasm;
}

/*
static void shape_put(const uint8_t *from, uint8_t *to, uint8_t behind, uint8_t ink, uint8_t step)
{
    uint8_t x, y;

    for (y = 8; y; --y) {
        for (x = 0; x < 8; ++x)
            to[x] = *from++ == PIC_TRANSPARENT ? behind : ink;
        to += 256;
        ink += step;
    }
}
*/

/* Maps the picture of the tile at an address of the original. */
static const uint8_t *tile_at(uint16_t a)
{
    const tiles_t *t = tiles;

    while (a < t->from || a >= t->to)
        ++t;
    ZXN_WRITE_MMU7(t->page);
    return SP_PTR(PIC_AT + t->off + ((a - t->from) << 3));
}

static const uint8_t *pic_at(const pic_t *pic)
{
    ZXN_WRITE_MMU7(pic->page);
    return SP_PTR(PIC_AT + pic->off);
}

/* --- the start -------------------------------------------------------------*/

static void tiles_find(tiles_t *t, uint8_t n, uint8_t pic, uint8_t line_bytes)
{
    pic_t p;

    for (; n; --n, ++t, ++pic) {
        pic_get(pic, &p);
        t->from = ORG_FIRST + p.src;
        t->to = t->from + p.h * line_bytes;
        t->page = p.page;
        t->off = p.off;
    }
}

#define INK_NONE        255
static const uint8_t inks[8] = SPRITE_INKS;
static const uint8_t mains[FRAMES] = SPRITE_MAINS;

/* Changes the pixels of the ramp `from` to the ramp `to`, in a row of 16. */
static void row_ink(uint8_t *row, uint8_t from, uint8_t to) __naked __preserves_regs(iyl,iyh) __z88dk_callee
{
    (void)row; (void)from; (void)to;
__asm
    pop hl
    pop bc              ; row
    pop de              ; E = from, D = to
    push hl
    ld h,b
    ld l,c
    ld b,16
row_ink_pixel:
    ld a,(hl)
    ld c,a
    and 0xf8
    cp e
    jr nz,row_ink_next
    ld a,c
    and 7
    or d
    ld (hl),a
row_ink_next:
    inc hl
    djnz row_ink_pixel
    ret
__endasm;
}
/*
static void row_ink(uint8_t *row, uint8_t from, uint8_t to)
{
    uint8_t n;

    for (n = 16; n; --n, ++row)
        if ((*row & 0xF8) == from)
            *row = *row & 7 | to;
}
*/

/* The two patterns of a frame: 24 rows, and 8 that are transparent. Its main
 * colour changes to the ramp `ink`. */
static void frame_load(uint8_t frame, uint8_t to, uint8_t ink)
{
    uint16_t a = frame_place(frame);
    const tiles_t *t = pictures;
    uint8_t *p = pattern;
    uint8_t y, from;

    memset(pattern + 24 * 16, PIC_TRANSPARENT, 8 * 16);
    for (y = 0; y < 24; ++y, a += 2, p += 16) {
        while (a < t->from || a >= t->to)
            ++t;
        ZXN_WRITE_MMU7(t->page);
        memcpy(p, SP_PTR(PIC_AT + t->off + ((a - t->from) << 3)), 16);
        if (ink == INK_NONE)
            continue;
        from = mains[(uint8_t)(t - pictures)];
        if (from != ink)
            row_ink(p, from, ink);
    }
    sp_spr_8bpp_pattern_upload(to, 2, pattern);
}

void *paint_start(void)
{
    uint8_t n, x, y, i;
    const uint8_t *from;

    tiles_find(tiles, TILES, PIC_TILES_A, 1);
    tiles_find(pictures, FRAMES, PIC_SPRITES_F1, 2);
    pic_get(PIC_TILES_LOGO, &logo);
    pic_get(PIC_TILES_MARKER, &marker);
    pic_get(PIC_MENU_TITLE, &title);
    for (n = 1; n <= 8; ++n)
        frame_load(n, PATTERN_PLAYER + ((n - 1) << 1), INK_NONE);

    /* the logo is 3 x 3 tiles: 4 patterns of 2 x 2, with transparent edges */
    for (n = 0; n < 4; ++n) {
        memset(pattern, PIC_TRANSPARENT, 256);
        for (i = 0; i < 4; ++i) {
            x = ((n & 1) << 1) + (i & 1);
            y = (n & 2) + (i >> 1);
            if (x == 3 || y == 3)
                continue;
            from = pic_at(&logo) + (uint16_t)(y * 3 + x) * TILE_PIXELS;
            for (y = 0; y < 8; ++y, from += 8)
                memcpy(pattern + ((uint16_t)((i & 2) << 2) + y) * 16 + ((i & 1) << 3), from, 8);
        }
        sp_spr_8bpp_pattern_upload(PATTERN_LOGO + n, 1, pattern);
    }
    return 0;
}

/* --- screens ---------------------------------------------------------------*/

/* A new screen, on the one that does not show. */
void *paint_new(void)
{
    uint8_t n = 0;

    page_to = page_front == PAGE_SCREEN_A ? PAGE_SCREEN_B : PAGE_SCREEN_A;
    paper = 0;
    if (draw.n == SCREEN_WINDOW) {
        paper = INDEX_WINDOW;
        for (; n < 2; ++n) {
            ZXN_WRITE_MMU7(page_front + n);
            ZXN_WRITE_MMU0(page_to + n);
            sp_dma_copy(SP_PTR(PIC_AT), SP_PTR(0), 0x2000);
        }
    }
    for (; n < 6; ++n) {
        ZXN_WRITE_MMU0(page_to + n);
        sp_dma_fill(SP_PTR(0), 0x2000, paper);
    }
    screen_close();
    return 0;
}

void *paint_block(void)
{
    const variant_t *v = variants;
    uint16_t at = draw.at, a;
    uint8_t row = draw.row, x = draw.column, cell = 0, again = 0, c;
    const uint8_t *from;
    pic_t pic;

    while (v->block && v->block != at)
        ++v;
    for (;;) {
        c = org(at);
        if (c == 0xFE)
            break;
        if (c == 0xFC) {
            at += 2;
            continue;
        }
        if (c == 0xFD) {
            /* the next tile so many times more */
            again = org(at + 1);
            at += 2;
            continue;
        }
        a = draw.tiles + ((uint16_t)(again ? c : c & 0x7F) << 3);
        if (v->block == draw.at && v->cell == cell) {
            pic_get(v->pic, &pic);
            from = pic_at(&pic);
            ++v;
        } else {
            from = tile_at(a);
        }
        cell_put(from, screen_at(x << 3, row << 3), 0);
        ++x;
        ++cell;
        if (again) {
            --again;
            continue;
        }
        if (c & 0x80) {
            ++row;
            x = draw.column;
        }
        ++at;
    }
    screen_close();
    return 0;
}

static void box_fill(uint8_t x, uint8_t y, uint8_t w, uint8_t h, uint8_t colour)
{
    for (; h; --h, ++y)
        memset(screen_at(x, y), colour, w);
}

void *paint_hole(void)
{
    box_fill(draw.column << 3, draw.row << 3, 24, 8, 0);
    screen_close();
    return 0;
}

void *paint_floor(void)
{
    uint8_t *p = screen_at(0, 185);

    p[0] = INDEX_WHITE;
    memcpy(p + 1, p, 255);
    screen_close();
    return 0;
}

/* The marker's picture has the bottom line first, as the original's. */
void *paint_marker(void)
{
    const uint8_t *from = pic_at(&marker);
    uint8_t *to;
    uint8_t i, x;

    for (i = 0; i < 7; ++i) {
        to = screen_at(draw.column, draw.row + 8 - i);
        for (x = 8; x; --x, ++from)
            *to++ = *from == PIC_TRANSPARENT ? 0 : *from;
    }
    screen_close();
    return 0;
}

static void arrow_put(uint8_t tile, uint8_t column, uint8_t plain)
{
    const uint8_t *from;
    uint8_t *to;
    uint8_t i;

    for (i = 0; i < 4; ++i) {
        from = tile_at(ORG_TILES_A + ((uint16_t)(tile + i) << 3));
        to = screen_at((column + (i & 1)) << 3, 24 + ((i & 2) << 2));
        if (plain)
            shape_put(from, to, 0, INDEX_PANEL, 0);
        else
            cell_put(from, to, 0);
    }
}

static void lives_put(uint8_t ink, uint8_t step)
{
    shape_put(tile_at(ORG_FONT + ((uint16_t)('0' + lives) << 3)), screen_at(LIVES_X, LIVES_Y), 0, ink, step);
}

void *paint_lives(void)
{
    lives_put(RAMP_YELLOW, 1);
    screen_close();
    return 0;
}

void *paint_panel(void)
{
    uint8_t n;

    for (n = 0; n < 2; ++n) {
        ZXN_WRITE_MMU7(PAGE_PANEL + n);
        ZXN_WRITE_MMU0(page_to + n);
        sp_dma_copy(SP_PTR(PIC_AT), SP_PTR(0), 0x2000);
    }
    if (exits[0])
        arrow_put(ARROW_LEFT, 4, 0);
    if (exits[1])
        arrow_put(ARROW_RIGHT, 26, 0);
    return paint_lives();
}

/* The original has both arrows on the panel always, black when there is no
 * exit. When it gives the whole panel one colour, they show. */
void *paint_panel_plain(void)
{
    arrow_put(ARROW_LEFT, 4, 1);
    arrow_put(ARROW_RIGHT, 26, 1);
    lives_put(INDEX_PANEL, 0);
    screen_close();
    return 0;
}

/* --- text ------------------------------------------------------------------*/

static const uint8_t ramps[4] = { RAMP_WHITE, RAMP_YELLOW, RAMP_RED, INDEX_LIVE };

/* Draws n letters. The font is in one page, from the space on. */
static void letters_put(const uint8_t *text, uint8_t n)
{
    const uint8_t *font = tile_at(ORG_FONT + (' ' << 3)), *from;
    uint8_t row = draw.row, column = draw.column;
    uint8_t *to;

    for (; n; --n) {
        from = font + ((uint16_t)(uint8_t)(*text++ - ' ') << 6);
        to = screen_at(column << 3, row << 3);
        if (draw.colour == TEXT_NEGATIVE)
            shape_put(from, to, INDEX_WHITE, 0, 0);
        else
            shape_put(from, to, paper, ramps[draw.colour], 1);
        if (++column == 32) {
            column = 0;
            ++row;
        }
    }
    screen_close();
}

void *paint_text(void)
{
    static uint8_t text[TEXT_MAX];

    org_copy(text, draw.at, draw.n);
    letters_put(text, draw.n);
    return 0;
}

void *paint_char(void)
{
    letters_put(&draw.n, 1);
    return 0;
}

/* The cursor moves by one line, so a line over it and one under it go too. */
void *paint_cursor(void)
{
    box_fill(9 << 3, draw.row - 1, 8, 1, paper);
    shape_put(tile_at(ORG_FONT + ('>' << 3)), screen_at(9 << 3, draw.row), paper, RAMP_YELLOW, 1);
    box_fill(9 << 3, draw.row + 8, 8, 1, paper);
    screen_close();
    return 0;
}

/* The colours of TEXT_LIVE: one of the Spectrum's, darker from row to row. */
void *paint_live(void)
{
    static const uint8_t levels[8] = { 7, 7, 7, 6, 6, 5, 5, 4 };
    uint8_t i, v, ink = draw.colour;

    for (i = 0; i < 8; ++i) {
        v = levels[i];
        sp_pal_9bit_set(RPC_SELECT_LAYER_2_PALETTE_0, INDEX_LIVE + i,
                        sp_rgb333_to_9bit(ink & 2 ? v : 0, ink & 4 ? v : 0, ink & 1 ? v : 0));
    }
    return 0;
}

/* --- the menu --------------------------------------------------------------*/

void *paint_menu(void)
{
    uint8_t n;

    for (n = 0; n < 2; ++n) {
        ZXN_WRITE_MMU7(title.page + n);
        ZXN_WRITE_MMU0(page_to + n);
        sp_dma_copy(SP_PTR(PIC_AT), SP_PTR(0), 0x2000);
    }
    box_fill(8, 72, 137, 1, INDEX_WHITE);
    box_fill(8, 136, 137, 1, INDEX_WHITE);
    box_fill(8, 72, 1, 65, INDEX_WHITE);
    box_fill(144, 72, 1, 65, INDEX_WHITE);
    screen_close();
    return 0;
}

#define LOGO_Y          168
#define SPRITE_LOGO     8       /* the numbers of the sprites: things have 0 to 5 */

void *paint_logo(void)
{
    uint16_t x = 32 + draw.column;
    uint8_t n;

    if (draw.column == 0xFF)
        x = 31;
    for (n = 0; n < 4; ++n)
        sp_spr_attr4_set(SPRITE_LOGO + n, x + ((n & 1) << 4), 32 + LOGO_Y + ((n & 2) << 3), PATTERN_LOGO + n,
                         SP_SPR_VISIBLE);
    return 0;
}

/* --- the moving things -----------------------------------------------------*/

void *paint_things_load(void)
{
    uint8_t n, i, first, ink;
    uint16_t at = orgw(ORG_ENEMIES + ((uint16_t)room << 1)) + 8;

    for (n = 0; n < THINGS - 1; ++n, at += 9) {
        first = first_frame[n] = org(at);
        ink = inks[org(at - 4) & 7];
        for (i = 0; i < 4; ++i)
            frame_load(first + i, PATTERN_ENEMIES + (n << 3) + (i << 1), ink);
    }
    return 0;
}

static uint8_t pattern_of(uint8_t n)
{
    uint8_t frame = things[n].frame;

    if (n == PLAYER) {
        if (frame <= 8)
            return PATTERN_PLAYER + ((frame - 1) << 1);
        n = 2;                  /* he can have the picture of the second enemy */
    }
    return PATTERN_ENEMIES + ((n - 1) << 3) + ((frame - first_frame[n - 1]) << 1);
}

/* The player has the lowest numbers, and those are on top. The original XORs its
 * pictures, so two enemies with one picture at one place cannot be seen, and
 * still hurt. Room 31 has them. This is a fault of the original. */
void *paint_things(void)
{
    uint8_t n, p, slot = 0;
    uint8_t gone = things[1].x == things[2].x && things[1].y == things[2].y && things[1].frame == things[2].frame;
    uint16_t x;
    thing_t *t = things;

    for (n = 0; n < THINGS; ++n, ++t, slot += 2) {
        if (!t->frame || (gone && n != PLAYER)) {
            sp_spr_hide(slot);
            sp_spr_hide(slot + 1);
            continue;
        }
        p = pattern_of(n);
        x = 32 + t->x;
        sp_spr_attr4_set(slot, x, 32 + t->y, p, SP_SPR_VISIBLE);
        sp_spr_attr4_set(slot + 1, x, 48 + t->y, p + 1, SP_SPR_VISIBLE);
    }
    return 0;
}
