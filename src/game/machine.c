/* The machine for the rules: time, controls, the original's bytes, and the way
 * to the pages that draw. In main memory. */
#include <stdint.h>
#include <string.h>
#include <arch/zxn.h>
#include <intrinsic.h>
#include <z80.h>

#include "mem/mem.h"
#include "input/input.h"
#include "sprite/sprite.h"
#include "spooge.h"
#include "game/game.h"
#include "game/pages.h"
#include "game/screen.h"

const uint8_t zx_colours[8] = { 0x00, 0x02, 0xA0, 0xA2, 0x14, 0x16, 0xB4, 0xB6 };

uint8_t page_front = PAGE_SCREEN_A;
uint8_t page_to = PAGE_SCREEN_A;
draw_t draw;

/* The packed loading screen, at the start only. */
orig_read_t loading_request = { 0, 759, 5224, PAGE_LOADING, 0 };

/* --- time ------------------------------------------------------------------*/

volatile uint8_t frames;
static volatile uint8_t ticks;          /* fiftieths that nothing has waited for */
static uint8_t part;                    /* of a fiftieth */

/* The interrupt. The rules run 50 times a second at 60 Hz too: a frame is then
 * 5 sixths of a step. */
void frame_50(void)
{
    ++frames;
    ++ticks;
}

void frame_60(void)
{
    ++frames;
    if (++part == 6)
        part = 0;
    else
        ++ticks;
}

void machine_wait(void)
{
    while (!ticks)
        ;
    intrinsic_di();
    --ticks;
    intrinsic_ei();
}

uint8_t machine_ticked(void)
{
    if (!ticks)
        return 0;
    machine_wait();
    return 1;
}

void machine_now(void)
{
    ticks = 0;
}

/* --- the original ----------------------------------------------------------
 *
 * Two pages at 0xC000 hold any 8K of it. The caller's memory can be there too,
 * so the bytes go through a buffer in main memory. */

static uint8_t buffer[48];
static uint8_t old6, old7;

static uint8_t *org_open(uint16_t a)
{
    uint8_t page;

    a -= ORG_FIRST;
    page = DATA_GAME + (uint8_t)(a >> 13);
    old6 = ZXN_READ_MMU6();
    old7 = ZXN_READ_MMU7();
    ZXN_WRITE_MMU6(page);
    ZXN_WRITE_MMU7(page + 1);
    return SP_PTR(0xC000 + (a & 0x1FFF));
}

static void org_close(void)
{
    ZXN_WRITE_MMU6(old6);
    ZXN_WRITE_MMU7(old7);
}

uint8_t org(uint16_t a)
{
    uint8_t v = *org_open(a);

    org_close();
    return v;
}

uint16_t orgw(uint16_t a)
{
    uint16_t v = *(uint16_t *)org_open(a);

    org_close();
    return v;
}

void org_put(uint16_t a, uint8_t v)
{
    *org_open(a) = v;
    org_close();
}

void org_copy(void *to, uint16_t a, uint16_t n)
{
    uint8_t *p = to;
    uint8_t part_n;

    while (n) {
        part_n = n > sizeof(buffer) ? sizeof(buffer) : (uint8_t)n;
        memcpy(buffer, org_open(a), part_n);
        org_close();
        memcpy(p, buffer, part_n);
        p += part_n;
        a += part_n;
        n -= part_n;
    }
}

void org_move(uint16_t to, uint16_t a, uint16_t n)
{
    uint8_t part_n;

    while (n) {
        part_n = n > sizeof(buffer) ? sizeof(buffer) : (uint8_t)n;
        memcpy(buffer, org_open(a), part_n);
        org_close();
        memcpy(org_open(to), buffer, part_n);
        org_close();
        to += part_n;
        a += part_n;
        n -= part_n;
    }
}

/* --- keys and controls -----------------------------------------------------*/

static const uint8_t half_rows[8] = { 0xFE, 0xFD, 0xFB, 0xF7, 0xEF, 0xDF, 0xBF, 0x7F };

uint8_t key_row(uint8_t row)
{
    return ~z80_inp(((uint16_t)half_rows[row] << 8) | 0xFE) & 0x1F;
}

uint8_t key_any(void)
{
    return ~z80_inp(0x00FE) & 0x1F;
}

uint8_t key_menu(void)
{
    return key_row(0) & key_row(7) & 0x01;
}

static uint8_t key_code(uint8_t code)
{
    return key_row(7 - (code & 7)) & (0x10 >> (code >> 3));
}

/* The control that each bit of `bits` is, from bit 0. */
static uint8_t bits_to(uint8_t bits, const uint8_t *to)
{
    uint8_t c = 0;

    for (; bits; bits >>= 1, ++to)
        if (bits & 1)
            c |= *to;
    return c;
}

static const uint8_t to_kempston[5] = { RIGHT, LEFT, DOWN, UP, FIRE };
static const uint8_t to_sinclair[5] = { FIRE, UP, DOWN, RIGHT, LEFT };
static const uint8_t to_cursor[5] = { FIRE, 0, RIGHT, UP, DOWN };
static const uint8_t to_fuller[4] = { UP, DOWN, LEFT, RIGHT };
static const uint8_t to_keys[5] = { RIGHT, LEFT, UP, FIRE, DOWN };

static uint8_t kempston(void)
{
    uint8_t modes = ZXN_READ_REG(REG_PERIPHERAL_1), one = SP_JOY_MODE_1(modes), two = SP_JOY_MODE_2(modes);

    /* the port has a stick only in these modes */
    if (one == SP_JOY_KEMPSTON1 || one == SP_JOY_MD1 || two == SP_JOY_KEMPSTON1 || two == SP_JOY_MD1)
        return sp_joy1_read() & 0x1F;
    return 0;
}

uint8_t controls(uint8_t ask)
{
    uint8_t c = 0, i;

    asked = ask;
    switch (control) {
    case CONTROL_KEMPSTON:
        return bits_to(kempston(), to_kempston);
    case CONTROL_SINCLAIR:
        return bits_to(key_row(4), to_sinclair);
    case CONTROL_CURSOR:
        return bits_to(key_row(4), to_cursor) | (key_row(3) & 0x10 ? LEFT : 0);
    case CONTROL_FULLER:
        return bits_to(~z80_inp(0x007F) & 0x0F, to_fuller);
    }
    for (i = 0; i < 5; ++i)
        if (key_code(keys[i]))
            c |= to_keys[i];
    return c;
}

static uint8_t refresh(void) __naked __preserves_regs(b,c,d,e,h,iyl,iyh)
{
__asm
    ld a,r
    ld l,a
    ret
__endasm;
}

/* The original takes the refresh register alone. Here that can keep step with
 * the frame and give one value for a long time, so a sequence goes with it. */
uint8_t noise(void)
{
    static uint8_t seed;

    seed = seed * 137 + 113;
    return (seed >> 3) ^ refresh();
}

/* --- the screen ------------------------------------------------------------*/

static uint8_t border_now;

void border(uint8_t colour)
{
    border_now = colour;
    z80_outp(0xFE, colour);
    ZXN_WRITE_REG(REG_FALLBACK_COLOR, zx_colours[colour]);
}

#define BORDER_KEEP 255
static uint8_t border_due = BORDER_KEEP;

void border_next(uint8_t colour)
{
    border_due = colour;
    z80_outp(0xFE, border_now);         /* the speaker rests now, as in the original */
}

/* Calls a page for bank play. The pages use MMU7 for the pictures, and the bank
 * has its second half there. */
#define PAGE_CALL(fn, page) do { \
        sp_far8(fn, page); \
        ZXN_WRITE_MMU7(SP_BANK16(BANK_PLAY) + 1); \
    } while (0)

/* NextReg 0x43: the menu has another sprite palette. */
static uint8_t palettes;

void screen_new(uint8_t kind)
{
    palettes = 0;
    draw.n = kind;
    PAGE_CALL(paint_new, PAGE_PAINT);
}

void screen_show(void)
{
    uint8_t now;

    if (page_to == page_front)
        return;
    now = frames;
    while (frames == now)
        ;
    sp_spr_hide_all(0, 0);
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, palettes);
    page_front = page_to;
    ZXN_WRITE_REG(REG_LAYER_2_RAM_BANK, page_front >> 1);
    if (border_due != BORDER_KEEP) {
        border(border_due);
        border_due = BORDER_KEEP;
    }
}

void draw_block(uint8_t row, uint8_t column, uint16_t block, uint16_t tiles)
{
    draw.row = row;
    draw.column = column;
    draw.at = block;
    draw.tiles = tiles;
    PAGE_CALL(paint_block, PAGE_PAINT);
}

void draw_hole(uint8_t row, uint8_t column)
{
    draw.row = row;
    draw.column = column;
    PAGE_CALL(paint_hole, PAGE_PAINT);
}

void draw_floor(void)
{
    PAGE_CALL(paint_floor, PAGE_PAINT);
}

void draw_marker(uint8_t x, uint8_t y)
{
    draw.column = x;
    draw.row = y;
    PAGE_CALL(paint_marker, PAGE_PAINT);
}

void draw_panel(void)
{
    PAGE_CALL(paint_panel, PAGE_PAINT);
}

void draw_lives(void)
{
    PAGE_CALL(paint_lives, PAGE_PAINT);
}

void draw_text(uint8_t row, uint8_t column, uint16_t text, uint8_t n, uint8_t colour)
{
    draw.row = row;
    draw.column = column;
    draw.at = text;
    draw.n = n;
    draw.colour = colour;
    PAGE_CALL(paint_text, PAGE_PAINT);
}

void draw_char(uint8_t row, uint8_t column, uint8_t c, uint8_t colour)
{
    draw.row = row;
    draw.column = column;
    draw.n = c;
    draw.colour = colour;
    PAGE_CALL(paint_char, PAGE_PAINT);
}

void draw_cursor(uint8_t y)
{
    draw.row = y;
    PAGE_CALL(paint_cursor, PAGE_PAINT);
}

void live_colour(uint8_t ink)
{
    draw.colour = ink;
    PAGE_CALL(paint_live, PAGE_PAINT);
}

void draw_menu(void)
{
    palettes = RPC_ENABLE_SPRITES_PALETTE_1;
    PAGE_CALL(paint_menu, PAGE_PAINT);
}

void draw_logo(uint8_t x)
{
    draw.column = x;
    PAGE_CALL(paint_logo, PAGE_PAINT);
}

void things_load(void)
{
    PAGE_CALL(paint_things_load, PAGE_PAINT);
}

void things_show(void)
{
    PAGE_CALL(paint_things, PAGE_PAINT);
}

void effect_life(void)
{
    PAGE_CALL(effects_life, PAGE_EFFECTS);
}

void effect_panel(void)
{
    PAGE_CALL(effects_panel_bits, PAGE_EFFECTS);
    PAGE_CALL(paint_panel_plain, PAGE_PAINT);
    PAGE_CALL(effects_panel, PAGE_EFFECTS);
}

void effect_panel_out(void)
{
    PAGE_CALL(effects_panel_out, PAGE_EFFECTS);
}
