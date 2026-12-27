/* Page effects: what happens at the start, and what the original does with the
 * colours of the screen and the border when a life or the game is lost. */
#include <stdint.h>
#include <string.h>
#include <arch/zxn.h>
#include <intrinsic.h>
#include <z80.h>

#include "mem/mem.h"
#include "copper/copper.h"
#include "dma/dma.h"
#include "file/file.h"
#include "palette/palette.h"
#include "sprite/sprite.h"
#include "layer2/layer2.h"
#include "spooge.h"
#include "game/game.h"
#include "game/pages.h"
#include "game/screen.h"

#define PIC_AT          0xE000
#define ROM             0xFF

/* --- packed pictures -------------------------------------------------------*/

#define LOADING_CELLS   768
#define PANEL_CELLS     256

/* The masks of the two, in the NEX before the data of SPO/OGE: tools/own.py. */
#define OWN_LOADING     49152UL
#define OWN_PANEL       16384UL

extern orig_read_t loading_request;

/* Unpacks cells of 8 bytes, 32 to a row, onto pixels. A pixel that is set
 * turns all bits of what is there over. With `plain`, the pixels become 0 and
 * `plain`. The source is mapped at 0xE000. */
static void unpack(const uint8_t *from, uint16_t cells, uint8_t page, uint8_t plain)
{
    uint8_t value = 0, run = 0, x = 0, y = 0, line, bits, i;
    uint8_t *to;

    while (cells--) {
        ZXN_WRITE_MMU0(page + (y >> 5));
        for (line = 0; line < 8; ++line) {
            if (run) {
                --run;
            } else {
                value = *from++;
                if (value == 0 || value == 0xFF)
                    run = *from++ - 1;
            }
            bits = value;
            to = SP_PTR(((uint16_t)((y & 31) + line) << 8) | x);
            if (plain) {
                for (i = 8; i; --i, bits <<= 1)
                    *to++ = bits & 0x80 ? plain : 0;
            } else {
                for (; bits; bits <<= 1) {
                    if (bits & 0x80)
                        *to = ~*to;
                    ++to;
                }
            }
        }
        x += 8;
        if (!x)
            y += 8;
    }
    ZXN_WRITE_MMU0(ROM);
}

static void panel_unpack(uint8_t page, uint8_t plain)
{
    ZXN_WRITE_MMU7(DAT_PAGE(DATA_GAME, DAT_PANEL_PIXELS));
    unpack(SP_PTR(PIC_AT + DAT_OFS(DAT_PANEL_PIXELS)), PANEL_CELLS, page, plain);
}

/* Reads pages of masks from the card. MMU3 is free after the start-up. */
static void own_read(uint32_t back, uint8_t page, uint8_t pages)
{
    uint8_t old = ZXN_READ_MMU3();

    while (sp_nex_data_seek(0UL - back))
        ;
    for (; pages; --pages, ++page) {
        ZXN_WRITE_MMU3(page);
        sp_nex_data_read(SP_PTR(0x6000), 0x2000);
    }
    ZXN_WRITE_MMU3(old);
}

/* The second sprite palette has the colours of Layer 2, for the logo. */
static void logo_palette(void)
{
    uint8_t c[64], i = 0;

    do {
        sp_pal_9bit_save(RPC_SELECT_LAYER_2_PALETTE_0, i, c, 32);
        sp_pal_9bit_load(RPC_SELECT_SPRITES_PALETTE_1, i, c, 32);
        i += 32;
    } while (i);
}

/* --- colours that turn -----------------------------------------------------*/

/* For each palette entry: how light it is, 0 to 7, times 8, and the nearest of
 * the Spectrum's colours. */
static uint8_t hues_2[256], hues_s[256];
static uint8_t hue_high[64], hue_low[64];       /* the two bytes of such a colour */
static uint8_t inks[512];       /* of the cells of the room */

static void colours_learn(uint8_t select, uint8_t *hues)
{
    uint8_t c[2], r, g, b, most, half, i = 0, v;

    do {
        sp_pal_9bit_save(select, i, c, 1);
        r = c[0] >> 5;
        g = (c[0] >> 2) & 7;
        b = (uint8_t)((c[0] & 3) << 1) | (c[1] & 1);
        most = r > g ? r : g;
        if (b > most)
            most = b;
        half = (most + 1) >> 1;
        v = most << 3;
        if (most) {
            if (b > half || b == most)
                v |= 1;
            if (r > half || r == most)
                v |= 2;
            if (g > half || g == most)
                v |= 4;
        }
        *hues++ = v;
    } while (++i);
}

static void hues_make(void)
{
    uint8_t i, light, v;

    for (i = 0; i < 64; ++i) {
        light = i >> 3;
        v = i & 2 ? light << 5 : 0;
        if (i & 4)
            v |= light << 2;
        if (i & 1)
            v |= light >> 1;
        hue_high[i] = v;
        hue_low[i] = i & 1 ? light & 1 : 0;
    }
}

/* The next entry of the palette that is selected: a hue, some colours on. */
#define HUE_WRITE(hue, on) do { \
        t = ((hue) & 0x38) | (((hue) + (on)) & 7); \
        ZXN_NEXTREGA(REG_PALETTE_VALUE_16, hue_high[t]); \
        ZXN_NEXTREGA(REG_PALETTE_VALUE_16, hue_low[t]); \
    } while (0)

/* Over the panel the usual colours, and the second palette from the room on. */
#define TURN_WRITE      (RPC_SELECT_LAYER_2_PALETTE_1 | RPC_ENABLE_SPRITES_PALETTE_1)
#define TURN_WRITE_S    (RPC_SELECT_SPRITES_PALETTE_1 | RPC_ENABLE_SPRITES_PALETTE_1)
static const uint16_t turn_list[] = {
    SP_COPPER_MOVE(0x43, TURN_WRITE),
    SP_COPPER_WAIT(63, 40),
    SP_COPPER_MOVE(0x43, TURN_WRITE | RPC_ENABLE_LAYER_2_PALETTE_1),
    SP_COPPER_HALT
};

#define PASSES          16
/* A cell takes 101 T-states of the original. These fill that up, for the first
 * and the second cell of a pair. */
#define DELAY_1         24
#define DELAY_2         17

static void wait_a_bit(uint8_t n) __naked __z88dk_fastcall __preserves_regs(c,d,e,iyl,iyh)
{
    (void)n;
__asm
    ld b,l
wait_a_bit_loop:
    djnz wait_a_bit_loop
    ret
__endasm;
}

/* The room goes 16 times through all colours, from the top to the bottom each
 * time, and the border with it. */
void *effects_life(void)
{
    uint16_t cell;
    uint8_t pass, c, i, t, seen;
    uint8_t *p = inks;
    const uint8_t *hue;

    z80_outp(0xFE, 0);
    for (cell = 0; cell < 512; ++cell) {
        c = (uint8_t)(cell >> 5) + 8;
        ZXN_WRITE_MMU7(page_front + (c >> 2));
        i = *SP_PTR(PIC_AT + ((uint16_t)(((c & 3) << 3) + 3) << 8) + (uint8_t)((uint8_t)cell << 3) + 3);
        *p++ = i ? hues_2[i] & 7 : 7;
    }
    sp_copper_mode(SP_COPPER_STOP);
    sp_copper_load(0, turn_list, sizeof(turn_list) / 2);
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, TURN_WRITE);
    sp_copper_mode(SP_COPPER_FRAME);

    seen = frames;
    for (pass = 1; pass <= PASSES; ++pass) {
        p = inks;
        hue = hues_2;
        i = 0;
        ZXN_NEXTREGA(REG_PALETTE_INDEX, 0);
        do {
            c = (*p++ + pass) & 7;
            ZXN_NEXTREGA(REG_FALLBACK_COLOR, zx_colours[c]);
            wait_a_bit(DELAY_1);
            c = (*p++ + pass) & 7;
            ZXN_NEXTREGA(REG_FALLBACK_COLOR, zx_colours[c]);
            HUE_WRITE(*hue, pass);
            ++hue;
            wait_a_bit(DELAY_2);
            if (seen != frames) {
                /* the picture is over and the copper writes nothing, so the
                 * things have a turn */
                seen = frames;
                ZXN_WRITE_REG(REG_PALETTE_CONTROL, TURN_WRITE_S | RPC_ENABLE_LAYER_2_PALETTE_1);
                ZXN_NEXTREGA(REG_PALETTE_INDEX, 0);
                c = 0;
                do
                    HUE_WRITE(hues_s[c], pass);
                while (++c);
                ZXN_WRITE_REG(REG_PALETTE_CONTROL, TURN_WRITE | RPC_ENABLE_LAYER_2_PALETTE_1);
                ZXN_NEXTREGA(REG_PALETTE_INDEX, i + 1);
            }
        } while (++i);
    }
    sp_copper_mode(SP_COPPER_STOP);
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, 0);
    logo_palette();
    border(0);
    return 0;
}

/* --- the panel at the end of a game ----------------------------------------*/

#define FLASHES         1275
#define FLASH_DELAY     13      /* for the original's 6700 T-states */
#define FLASH_REST      100
#define OUT_STEPS       256
#define OUT_LATE        16      /* a step of the original is longer than a frame */

/* All that is on the panel in one colour, and that colour many times another. */
void *effects_panel(void)
{
    uint16_t n;
    uint8_t i;

    for (n = 0; n < FLASHES; ++n) {
        sp_pal_8bit_fill(RPC_SELECT_LAYER_2_PALETTE_0, INDEX_PANEL, zx_colours[(noise() & 7) | 2], 1);
        for (i = FLASH_DELAY; i; --i)
            wait_a_bit(0);
        wait_a_bit(FLASH_REST);
    }
    return 0;
}

void *effects_panel_out(void)
{
    uint16_t n;
    uint8_t y, now, late = OUT_LATE;

    ZXN_WRITE_MMU0(page_front);
    ZXN_WRITE_MMU1(page_front + 1);
    for (n = 0; n < OUT_STEPS; ++n) {
        now = frames;
        while (frames == now)
            ;
        if (!--late) {
            late = OUT_LATE;
            now = frames;
            while (frames == now)
                ;
        }
        sp_dma_copy(SP_PTR(1), SP_PTR(0), 0x3FFF);
        for (y = 0; y < 64; ++y)
            *SP_PTR(((uint16_t)y << 8) | 0xFF) = 0;
    }
    ZXN_WRITE_MMU0(ROM);
    ZXN_WRITE_MMU1(ROM);
    return 0;
}

void *effects_panel_bits(void)
{
    panel_unpack(page_front, INDEX_PANEL);
    return 0;
}

/* --- the start -------------------------------------------------------------*/

/* Interrupts are off. The loading screen shows until a key is down, as in the
 * original, and the rest loads meanwhile. It has the second palette of Layer 2,
 * so it stays right until the menu shows. */
void *effects_load(void)
{
    ZXN_WRITE_REG(REG_FALLBACK_COLOR, 0);
    z80_outp(0xFE, 0);
    own_read(OWN_LOADING + OWN_PANEL, PAGE_SCREEN_A, 6);
    own_read(OWN_PANEL, PAGE_PANEL, 2);
    while (sp_far8_ptr(orig_read, &loading_request, SPO_PAGE_DISK) != SPO_OK)
        ;
    ZXN_WRITE_MMU7(PAGE_LOADING);
    unpack(SP_PTR(PIC_AT), LOADING_CELLS, PAGE_SCREEN_A, 0);
    load_palette(SET_TITLE, RPC_SELECT_LAYER_2_PALETTE_1);
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, RPC_ENABLE_LAYER_2_PALETTE_1);
    sp_l2_show();
    while (load_group(GROUP_GAME) != SPO_OK)
        ;
    panel_unpack(PAGE_PANEL, 0);
    load_palette(SET_COMMON, RPC_SELECT_LAYER_2_PALETTE_0);
    sp_pal_8bit_fill(RPC_SELECT_LAYER_2_PALETTE_0, INDEX_WINDOW, zx_colours[1], 1);
    logo_palette();
    load_palette(SET_SPRITES, RPC_SELECT_SPRITES_PALETTE_0);
    hues_make();
    colours_learn(RPC_SELECT_LAYER_2_PALETTE_0, hues_2);
    colours_learn(RPC_SELECT_SPRITES_PALETTE_0, hues_s);
    sp_spr_transparency_set(PIC_TRANSPARENT);
    sp_spr_clip_set(0, 255, 0, 191);
    sp_spr_hide_all(0, 0);
    /* sprite 0 on top, and sprites over Layer 2 */
    sp_spr_layers_set(RSLS_SPRITES_VISIBLE | RSLS_LAYER_PRIORITY_SLU | 0x40);
    while (!key_any())
        ;
    return 0;
}
