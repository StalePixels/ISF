/* The two ends of a game. Both go back to the menu. */
#include <stdint.h>

#include "game/game.h"

#define TEXT_OVER_LEN   9
#define OVER_ROW        4
#define OVER_COLUMN     11
#define OVER_TICKS      620     /* the original's loop, without a key */

void text_typed(uint8_t row, uint8_t column, uint16_t text, uint8_t colour)
{
    uint8_t c;

    for (; (c = org(text)) != 0; ++text) {
        draw_char(row, column, c, colour);
        if (++column == 32) {
            column = 0;
            ++row;
        }
        sound(S7);
        border(noise() & 7);
    }
    border(0);
}

void game_over(void)
{
    uint16_t left = OVER_TICKS;

    sound(S1);
    sound(S2);
    sound(S4);
    sound(S5);
    effect_panel();
    sound(S2);
    sound(S3);
    effect_panel_out();
    text_typed(OVER_ROW, OVER_COLUMN, ORG_TEXT_OVER, TEXT_WHITE);
    live_colour(7);
    draw_text(OVER_ROW, OVER_COLUMN, ORG_TEXT_OVER, TEXT_OVER_LEN, TEXT_LIVE);
    machine_now();
    while (left && !key_any()) {
        live_colour(noise() & 7);
        if (machine_ticked())
            --left;
    }
    to_menu();
}

void game_won(void)
{
    screen_new(SCREEN_BLACK);
    screen_show();
    text_typed(0, 0, ORG_TEXT_WON, TEXT_WHITE);
    while (!key_any())
        ;
    to_menu();
}
