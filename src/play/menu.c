/* The menu, and the choice of the keys. */
#include <stdint.h>

#include "game/game.h"

#define TEXT_LINES      (ORG_TEXT_GAME + 0x44)
#define TEXT_LABELS     (ORG_TEXT_GAME + 0x90)
#define LABEL_LEN       10
#define TEXT_WRITTEN    (ORG_TEXT_GAME + 0xC2), 7
#define TEXT_AUTHOR     (ORG_TEXT_GAME + 0xC9), 10
#define TEXT_AUTHOR_2   (ORG_TEXT_GAME + 0xD3), 6
#define TEXT_CREDIT     (ORG_TEXT_GAME + 0xDC), 20

#define LINES           6
#define FIRST_ROW       10      /* define keys. The five controls are under it */
#define NUMBER_COLUMN   2
#define KEY_COLUMN      12

/* The logo goes from -1 to 225 and back, one pixel in a tick. */
#define LOGO_LEFT       255
#define LOGO_RIGHT      225
#define CREDIT_TICKS    3
#define FLASH           16      /* ticks for each half of a flash */

static const uint8_t line_len[LINES] = { 15, 12, 12, 15, 11, 11 };
static const uint8_t line_control[LINES] = {
    0, CONTROL_KEYS, CONTROL_KEMPSTON, CONTROL_SINCLAIR, CONTROL_CURSOR, CONTROL_FULLER
};
/* The keys that are asked for, one after the other, as places in `keys`:
 * left, right, up, down, fire. */
/* WORKAROUND(z88dk bank-array-integer-range): the plain form is
 * static const uint8_t asked_keys[5] = { 1, 0, 2, 4, 3 }; */
static const uint8_t asked_list[5] = { 1, 0, 2, 4, 3 };
static const uint8_t *asked_keys = asked_list;

static uint8_t logo_x, logo_left;
static uint8_t credit_count, flash_count;

/* What flashes: one character. */
static uint8_t flash_row, flash_column, flash_char;

static void flash_draw(uint8_t colour)
{
    draw_char(flash_row, flash_column, flash_char, colour);
}

static void flash_set(uint8_t row, uint8_t column, uint8_t c)
{
    flash_row = row;
    flash_column = column;
    flash_char = c;
}

static void logo_step(void)
{
    if (logo_x == LOGO_LEFT)
        logo_left = 0;
    else if (logo_x == LOGO_RIGHT)
        logo_left = 1;
    if (logo_left)
        --logo_x;
    else
        ++logo_x;
    draw_logo(logo_x);
}

static void menu_tick(void)
{
    tick();
    logo_step();
    if (++credit_count == CREDIT_TICKS) {
        credit_count = 0;
        live_colour((noise() + 1) & 7);
    }
    if (!(++flash_count & (FLASH - 1)))
        flash_draw(flash_count & FLASH ? TEXT_NEGATIVE : TEXT_WHITE);
}

static void lines_draw(void)
{
    uint16_t text = TEXT_LINES;
    uint8_t i;

    for (i = 0; i < LINES; ++i) {
        draw_text(FIRST_ROW + i, NUMBER_COLUMN, text, line_len[i], TEXT_WHITE);
        text += line_len[i];
    }
}

static void control_choose(uint8_t line)
{
    flash_draw(TEXT_WHITE);
    control = line_control[line];
    flash_set(FIRST_ROW + line, NUMBER_COLUMN, '1' + line);
}

static uint8_t key_name(uint8_t key)
{
    return org(ORG_KEY_NAMES + key);
}

/* The code of the one key that is down, or 0xFF. */
static uint8_t key_one(void)
{
    uint8_t row, bit, down, found = 0xFF;

    for (row = 0; row < 8; ++row) {
        down = key_row(row);
        for (bit = 0; bit < 5; ++bit, down >>= 1) {
            if (down & 1) {
                if (found != 0xFF)
                    return 0xFF;
                found = (uint8_t)((4 - bit) << 3) + (7 - row);
            }
        }
    }
    return found;
}

static void keys_define(void)
{
    uint8_t i, j, key;

    flash_draw(TEXT_WHITE);
    for (i = 0; i < 5; ++i)
        for (j = 0; j < 15; ++j)
            draw_char(FIRST_ROW + i, NUMBER_COLUMN + j, ' ', TEXT_WHITE);
    for (i = 0; i < 5; ++i) {
        draw_text(FIRST_ROW + 1 + i, NUMBER_COLUMN, TEXT_LABELS + i * LABEL_LEN, LABEL_LEN, TEXT_WHITE);
        draw_char(FIRST_ROW + 1 + i, KEY_COLUMN, key_name(keys[asked_keys[i]]), TEXT_WHITE);
    }
    sound(S2);
    sound(S5);
    for (i = 0; i < 5; ++i) {
        flash_set(FIRST_ROW + 1 + i, KEY_COLUMN, key_name(keys[asked_keys[i]]));
        for (;;) {
            menu_tick();
            key = key_one();
            if (key == 0xFF)
                continue;
            for (j = 0; j < i && keys[asked_keys[j]] != key; ++j)
                ;
            if (j == i)
                break;
            /* the key has a use already */
            sound(S6);
            sound(S4);
        }
        keys[asked_keys[i]] = key;
        flash_char = key_name(key);
        flash_draw(TEXT_WHITE);
        sound(S1);
    }
    control_choose(1);
    lines_draw();
}

static uint8_t key_down(uint8_t row, uint8_t bit)
{
    return key_row(row) & bit;
}

void menu(void)
{
    border_next(0);
    screen_new(SCREEN_BLACK);
    draw_menu();
    lines_draw();
    draw_text(10, 22, TEXT_WRITTEN, TEXT_WHITE);
    draw_char(11, 24, 'B', TEXT_WHITE);
    draw_char(11, 25, 'Y', TEXT_WHITE);
    draw_char(11, 26, ':', TEXT_WHITE);
    draw_text(13, 21, TEXT_AUTHOR, TEXT_WHITE);
    draw_char(14, 25, '&', TEXT_WHITE);
    draw_text(15, 23, TEXT_AUTHOR_2, TEXT_WHITE);
    live_colour(7);
    draw_text(18, 6, TEXT_CREDIT, TEXT_LIVE);
    logo_x = 0;
    logo_left = 1;
    screen_show();
    draw_logo(logo_x);
    flash_set(FIRST_ROW + 1, NUMBER_COLUMN, '2');
    control_choose(1);
    machine_now();
    for (;;) {
        menu_tick();
        if (key_down(3, 0x01))
            keys_define();
        else if (key_down(3, 0x02))
            control_choose(1);
        else if (key_down(3, 0x04))
            control_choose(2);
        else if (key_down(3, 0x08))
            control_choose(3);
        else if (key_down(3, 0x10))
            control_choose(4);
        else if (key_down(4, 0x10))
            control_choose(5);
        else if (key_down(1, 0x02))
            return;
    }
}
