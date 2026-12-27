/* The options: pick up, examine and drop. They open over the room with fire,
 * and the enemies stand still meanwhile. */
#include <stdint.h>

#include "game/game.h"

/* Texts of the original, and their lengths: they run on into each other. */
#define TEXT_TITLE      ORG_TEXT_GAME, 17
#define TEXT_DROP       (ORG_TEXT_GAME + 0x11), 11
#define TEXT_PICK_UP    (ORG_TEXT_GAME + 0x1C), 14
#define TEXT_BACK       (ORG_TEXT_GAME + 0x2A), 12
#define TEXT_EXAMINE    (ORG_TEXT_GAME + 0x36), 14
#define TEXT_NO_PICK    (ORG_TEXT_GAME + 0xF0), 52
#define TEXT_FAR_PICK   (ORG_TEXT_GAME + 0x125), 52
#define TEXT_PICKED     (ORG_TEXT_GAME + 0x15A), 24
#define TEXT_FAR_LOOK   (ORG_TEXT_GAME + 0x179), 57
#define TEXT_NO_LOOK    (ORG_TEXT_GAME + 0x1B9), 53
#define TEXT_FOUND      (ORG_TEXT_GAME + 0x1EE), 24
#define TEXT_CARRIED    (ORG_TEXT_GAME + 0x209), 16
#define TEXT_NOTHING    (ORG_TEXT_GAME + 0x219), 31
#define TEXT_NUMBER     (ORG_TEXT_GAME + 0x239), 29
#define TEXT_RETURN     (ORG_TEXT_GAME + 0x259), 24

/* The lines, from the bottom. The cursor's value goes from 0x2E at the bottom
 * to 0x60 at the top. */
#define LINE_BACK       0
#define LINE_DROP       1
#define LINE_EXAMINE    2
#define LINE_PICK_UP    3
#define CURSOR_TOP      0x60
#define CURSOR_BOTTOM   0x2E
#define CURSOR_Y        96

static uint8_t cursor;

/* The line that is red. It stays from one time to the next, and the original
 * then does not make it red again until the cursor comes to another line: a
 * fault that a player sees. */
static uint8_t chosen = 0xFF;

static void menu_keys(void)
{
    if (key_menu())
        to_menu();
}

static void wait_none(void)
{
    do
        menu_keys();
    while (controls(ASK_NONE));
}

/* The end of each text. */
static void wait_fire(void)
{
    draw_text(20, 5, ORG_TEXT_FIRE, 22, TEXT_YELLOW);
    screen_show();
    /* a key that is still down from the choice counts, as in the original */
    do
        menu_keys();
    while (!(controls(ASK_FIRE) & FIRE));
}

static void line_draw(uint8_t line, uint8_t colour)
{
    if (line == LINE_PICK_UP)
        draw_text(12, 11, TEXT_PICK_UP, colour);
    else if (line == LINE_EXAMINE)
        draw_text(14, 11, TEXT_EXAMINE, colour);
    else if (line == LINE_DROP)
        draw_text(16, 11, TEXT_DROP, colour);
    else if (line == LINE_BACK)
        draw_text(18, 11, TEXT_BACK, colour);
}

static void choose(void)
{
    uint8_t line;

    if (cursor < 0x3E)
        line = LINE_BACK;
    else if (cursor < 0x4E)
        line = LINE_DROP;
    else if (cursor < 0x5E)
        line = LINE_EXAMINE;
    else
        line = LINE_PICK_UP;
    if (line == chosen)
        return;
    line_draw(chosen, TEXT_YELLOW);
    chosen = line;
    line_draw(line, TEXT_RED);
}

static void name_draw(uint8_t row, uint8_t column, uint8_t object)
{
    uint16_t text = orgw(ORG_NAMES + ((uint16_t)object << 1));
    uint8_t n = 0;

    while (org(text + n))
        ++n;
    draw_text(row, column, text, n, TEXT_YELLOW);
}

/* --- the choices -----------------------------------------------------------*/

static void pick_up(void)
{
    uint8_t object, n;
    uint16_t at;

    wait_none();
    object = near();
    screen_new(SCREEN_WINDOW);
    if (object == NEAR_EMPTY) {
        draw_text(12, 1, TEXT_NO_PICK, TEXT_YELLOW);
        screen_show();
        sound(S2);
        sound(S6);
    } else if (object == NEAR_FAR) {
        draw_text(12, 1, TEXT_FAR_PICK, TEXT_YELLOW);
        screen_show();
        sound(S1);
    } else {
        for (n = 0; n < POCKETS && pockets[n]; ++n)
            ;
        if (n == POCKETS) {
            draw_text(12, 0, ORG_TEXT_POCKETS, 61, TEXT_YELLOW);
        } else {
            pockets[n] = object;
            sound(S4);
            draw_text(12, 3, TEXT_PICKED, TEXT_YELLOW);
            name_draw(14, 3, object);
            for (at = places(); org(at) != object; at += 3)
                ;
            org_put(at, 0);
            org_put(at + 1, 0);
            org_put(at + 2, 0);
            screen_show();
            sound(S2);
        }
    }
    wait_fire();
}

static void examine(void)
{
    uint8_t object = near();

    screen_new(SCREEN_WINDOW);
    if (object == NEAR_EMPTY) {
        draw_text(11, 0, TEXT_NO_LOOK, TEXT_YELLOW);
        screen_show();
        sound(S1);
        sound(S2);
    } else if (object == NEAR_FAR) {
        draw_text(11, 1, TEXT_FAR_LOOK, TEXT_YELLOW);
        screen_show();
        sound(S6);
        sound(S1);
    } else {
        draw_text(10, 0, TEXT_FOUND, TEXT_YELLOW);
        name_draw(12, 2, object);
        screen_show();
        sound(S1);
        sound(S5);
    }
    wait_fire();
}

/* The number of a key from 1 to 5 that is down, or 0. */
static uint8_t digit(void)
{
    uint8_t down = key_row(3), n;

    for (n = 1; n <= 5; ++n, down >>= 1)
        if (down & 1)
            return n;
    return 0;
}

static void drop_list(uint16_t place)
{
    uint8_t n, i, count = 0;

    screen_new(SCREEN_WINDOW);
    draw_text(10, 8, TEXT_CARRIED, TEXT_YELLOW);
    for (i = 0; i < POCKETS; ++i) {
        if (pockets[i]) {
            draw_char(12 + count, 5, '1' + count, TEXT_YELLOW);
            name_draw(12 + count, 7, pockets[i]);
            ++count;
        }
    }
    draw_text(20, 0, TEXT_NUMBER, TEXT_YELLOW);
    draw_text(21, 0, TEXT_RETURN, TEXT_YELLOW);
    screen_show();
    for (;;) {
        menu_keys();
        asked = ASK_DROP;
        n = digit();
        /* a number past the list does nothing. The original writes to its own
         * code then */
        if (n && n <= count)
            break;
        if (controls(ASK_DROP) & FIRE)
            return;
    }
    for (i = 0; !pockets[i] || --n; ++i)
        ;
    org_put(place, pockets[i]);
    org_put(place + 1, things[PLAYER].x);
    org_put(place + 2, things[PLAYER].y + 16);
    pockets[i] = 0;
    sound(S2);
}

static void drop_object(void)
{
    uint8_t n, any = 0;
    uint16_t place = places();

    wait_none();
    screen_new(SCREEN_WINDOW);
    screen_show();
    sound(S4);
    sound(S6);
    for (n = 0; n < POCKETS; ++n)
        any |= pockets[n];
    if (!any) {
        draw_text(12, 0, TEXT_NOTHING, TEXT_YELLOW);
        wait_fire();
        return;
    }
    for (n = PLACES; n && org(place); --n)
        place += 3;
    if (n) {
        drop_list(place);
        return;
    }
    sound(S2);
    draw_text(14, 10, ORG_TEXT_FULL, 9, TEXT_YELLOW);
    wait_none();
    wait_fire();
}

void options(void)
{
    uint8_t c;

    tick();
    running = 0;
    sound(S3);
    border_next(1);
    screen_new(SCREEN_WINDOW);
    draw_text(9, 8, TEXT_TITLE, TEXT_YELLOW);
    for (c = 0; c < 4; ++c)
        line_draw(c, TEXT_YELLOW);
    cursor = CURSOR_TOP;
    draw_cursor(CURSOR_Y);
    screen_show();
    wait_none();
    machine_now();
    for (;;) {
        choose();
        tick();
        c = controls(ASK_WINDOW);
        if (c & DOWN) {
            if (cursor == CURSOR_BOTTOM)
                continue;
            --cursor;
        } else if (c & UP) {
            if (cursor == CURSOR_TOP)
                continue;
            ++cursor;
        } else if (c & FIRE) {
            break;
        } else {
            continue;
        }
        draw_cursor(CURSOR_Y + CURSOR_TOP - cursor);
    }
    if (chosen == LINE_DROP)
        drop_object();
    else if (chosen == LINE_EXAMINE)
        examine();
    else if (chosen == LINE_PICK_UP)
        pick_up();
    sound(S2);
    border_next(0);
    enter();
}
