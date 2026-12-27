/* The time that the original takes, in units of 8 T-states of its 3.5 MHz.
 *
 * It draws its moving things in the interrupt, and with the player and two
 * enemies to draw that takes more than a frame. So it loses a frame at most
 * steps of the enemies while the player moves, and the game is slower then.
 * Sometimes the interrupt just fits, and the next one comes before the main
 * program has asked for its move: then a tick passes without the player. Both
 * are a part of how fast the game plays, so they are here too. */
#include <stdint.h>

#include "game/game.h"

#define FRAME           8736    /* 69888 T-states */

/* A drawing: the time that each has, and what the shifts, the move and the
 * colours of the cells add. */
#define DRAW            2211
#define DRAW_MOVED      28      /* up or down */
#define DRAW_SHIFT      120     /* a pixel of shift, for the old and the new place */
#define DRAW_ROW        19
#define DRAW_CELL       10
#define DRAW_COLUMN     65      /* the first cell is another one */
#define DRAW_UP         21

static uint16_t clock;          /* since the last interrupt that was due */

void clock_start(uint16_t cost)
{
    clock = cost;
}

/* The original spends this with interrupts off. A frame that ends meanwhile is
 * lost: nothing happens in it. */
void clock_hold(uint16_t cost)
{
    clock += cost;
    if (clock >= FRAME) {
        clock -= FRAME;
        machine_wait();
    }
}

/* The original's main program spends this. Is there an interrupt meanwhile?
 * The caller then runs the tick, and gives the rest of the time back. */
uint8_t clock_spend(uint16_t cost, uint8_t place)
{
    (void)place;
    clock += cost;
    return clock >= FRAME;
}

uint16_t clock_rest(void)
{
    return clock - FRAME;
}

uint16_t draw_cost(uint8_t x, uint8_t y, uint8_t dx, uint8_t dy)
{
    uint16_t cost = DRAW;
    uint8_t new_x = x + dx, rows = (uint8_t)(y + dy) & 7 ? 4 : 3;

    if (dy) {
        cost += DRAW_MOVED;
        if (dy & 0x80) {
            dy = -dy;
            cost += DRAW_UP;
        }
        cost += dy * 11 >> 1;
    }
    cost += (uint16_t)(uint8_t)((x & 7) + (new_x & 7)) * DRAW_SHIFT;
    if ((x ^ new_x) & 0xF8)
        cost += DRAW_COLUMN;
    cost += rows * DRAW_ROW + (uint8_t)(rows * (new_x & 7 ? 3 : 2)) * DRAW_CELL;
    return cost;
}
