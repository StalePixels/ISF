/* The start-up, then the game. */
#include <stdint.h>
#include <arch/zxn.h>
#include <intrinsic.h>

#include "mem/mem.h"
#include "irq/irq.h"
#include "spooge.h"
#include "game/game.h"
#include "game/pages.h"
#include "game/screen.h"

/* Room for the table of 32 bytes, which starts at a multiple of 32. */
static uint8_t vectors[63];

void frame_50(void);
void frame_60(void);

int main(void)
{
    intrinsic_di();
    ZXN_NEXTREG(REG_TURBO_MODE, 0x03);      /* 28 MHz */
    sp_far8(boot_run, SPO_PAGE_BOOT);
    sp_far8(effects_load, PAGE_EFFECTS);
    sp_far8(paint_start, PAGE_PAINT);
    sp_irq_im2_on((void *)(((uint16_t)vectors + 31) & 0xFFE0), sp_video_is_60hz() ? frame_60 : frame_50);
    sp_far16(play_run, SP_BANK16(BANK_PLAY));
    for (;;)
        ;
}
