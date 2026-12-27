/* The rules of the rooms: the player, the enemies, the exits and the objects.
 * docs/map.md describes them. */
#include <setjmp.h>
#include <stdint.h>
#include <string.h>

#include "game/game.h"

#define P (&things[PLAYER])

#define FLOOR_LINE      185
#define TOP_LINE        64      /* the first line of the room */
#define LINES           192
#define FOOT            25      /* from y to the line under the feet */

#define X_LEFT          3       /* less than this is the left edge */
#define X_RIGHT         0xF0
#define Y_UP            0x46
#define Y_DOWN          0xA2

#define ENERGY          20
#define ENEMY_STEP      5       /* ticks */
#define TOUCH           16

/* The ticks that the original takes to unpack the panel. The enemies move
 * meanwhile, and the player cannot. It is one more when there are enemies to
 * draw. */
#define PANEL_TICKS     4

/* What the original's code takes apart from its drawing (cost.c). */
#define COST_TICK       60      /* an interrupt */
#define COST_STEP       155     /* the step of the enemies */
#define COST_HIT        440
#define COST_SHORT      20
#define COST_PASS       30      /* the end of a pass */
#define COST_CONTROLS   200     /* reading them, up to a move */
#define COST_MOVE       50      /* from one move to the next */

/* One bit for each pixel of the screen that stands still. The panel is in it
 * too: from high furniture, the player gets so far up. */
#define BITS            (LINES * 32)
#define ROOM_BITS       (TOP_LINE * 32)         /* where the room starts */
/* WORKAROUND(z88dk bank-array-integer-range): the plain form is
 * static uint8_t bits[LINES][32]; */
static uint8_t bit_space[BITS];
static uint8_t (*bits)[32] = (uint8_t (*)[32])bit_space;

/* The two enemies: how long they go on, and their pictures. */
typedef struct {
    uint8_t turn_x, turn_y;     /* steps until dx and dy change their sign */
    uint8_t len_x, len_y;
    uint8_t first;              /* of four frames */
    uint8_t frame;
    uint8_t pictures[4 * ORG_FRAME_LEN];
} enemy_t;
/* WORKAROUND(z88dk bank-array-integer-range): the plain form is
 * static enemy_t enemies[THINGS - 1]; */
static enemy_t enemy_space[THINGS - 1];
static enemy_t *enemies = enemy_space;
static uint8_t enemy_count;

static uint8_t moving;          /* the player moves in the next tick */
static uint8_t ticked;          /* a tick ran in this pass */
static uint8_t player_frame;    /* what the next move shows */
static uint8_t ring[2];         /* the frame of the last step right, and left */

/* The one way out of a pass, however deep the move is that ends it. */
static jmp_buf pass_out;
static jmp_buf game_out;

static void pass_end(void)
{
    longjmp(pass_out, 1);
}

void to_menu(void)
{
    longjmp(game_out, 1);
}

uint8_t pocket_has(uint8_t object)
{
    return memchr(pockets, object, POCKETS) != 0;
}

/* --- the picture of the room as bits ---------------------------------------*/

static void bits_cell(uint8_t row, uint8_t column, uint16_t tile)
{
    uint8_t cell[8], i;
    uint8_t *to = &bits[(uint8_t)(row << 3)][column];

    org_copy(cell, tile, 8);
    for (i = 0; i < 8; ++i) {
        *to = cell[i];
        to += 32;
    }
}

static void bits_block(uint8_t row, uint8_t column, uint16_t block, uint16_t tiles)
{
    uint8_t c, n, x = column;

    while ((c = org(block++)) != 0xFE) {
        if (c == 0xFC) {
            ++block;
            continue;
        }
        if (c == 0xFD) {
            /* n times, and then the tile stays in the string for once more */
            n = org(block++);
            c = org(block);
            do
                bits_cell(row, x++, tiles + ((uint16_t)c << 3));
            while (--n);
            continue;
        }
        bits_cell(row, x++, tiles + ((uint16_t)(c & 0x7F) << 3));
        if (c & 0x80) {
            ++row;
            x = column;
        }
    }
}

#define ARROW_LEFT      47      /* tiles of set a, 2 x 2, and where they are */
#define ARROW_RIGHT     51
#define LIVES_LINE      28
#define LIVES_COLUMN    19

/* The panel, as the original unpacks it: 0 and 255 have a count after them. The
 * arrows are always there, black when there is no exit. */
static void bits_panel(void)
{
    uint16_t at = ORG_PANEL;
    uint8_t cell = 0, line, value = 0, run = 0, i;

    do {
        for (line = 0; line < 8; ++line) {
            if (run) {
                --run;
            } else {
                value = org(at++);
                if (value == 0 || value == 0xFF)
                    run = org(at++) - 1;
            }
            bits[(uint8_t)((cell >> 2 & 0x38) | line)][cell & 31] = value;
        }
    } while (++cell);
    for (i = 0; i < 4; ++i) {
        bits_cell(3 + (i >> 1), 4 + (i & 1), ORG_TILES_A + ((uint16_t)(ARROW_LEFT + i) << 3));
        bits_cell(3 + (i >> 1), 26 + (i & 1), ORG_TILES_A + ((uint16_t)(ARROW_RIGHT + i) << 3));
    }
}

static void bits_lives(void)
{
    uint8_t i;

    for (i = 0; i < 8; ++i)
        bits[LIVES_LINE + i][LIVES_COLUMN] = org(ORG_FONT + ((uint16_t)('0' + lives) << 3) + i);
}

/* --- the room --------------------------------------------------------------
 *
 * The original has a routine for each room that calls one for each block. This
 * reads those calls as a list. */

#define OP_NOP      0x00
#define OP_PLACE    0x01        /* column, row */
#define OP_WITH     0x3E        /* object, then 6 bytes that test the pockets */
#define OP_CALL     0xCD
#define OP_TILES    0x21        /* in a block's routine: the string, or the tiles */

#define HOLE        0xC987
#define ROOM_WON    13
#define PARTS_FIRST 20
#define PARTS_LAST  24

/* What a block's routine names: at + 1 of an OP_TILES is an address. */
static void block_draw(uint8_t row, uint8_t column, uint16_t routine)
{
    uint16_t tiles, block;

    if (org(routine) == OP_CALL) {
        /* the tiles by a routine that several blocks share */
        tiles = orgw(orgw(routine + 1) + 1);
        block = orgw(routine + 4);
    } else {
        tiles = orgw(routine + 1);
        block = orgw(routine + 7);
    }
    bits_block(row, column, block, tiles);
    draw_block(row, column, block, tiles);
}

static void hole_draw(uint8_t row, uint8_t column)
{
    uint8_t i;

    for (i = 0; i < 3; ++i)
        bits_cell(row, column + i, ORG_FONT + (' ' << 3));
    draw_hole(row, column);
}

static void room_draw(uint16_t at)
{
    uint8_t row = 0, column = 0, op;
    uint16_t to;

    for (;;) {
        op = org(at);
        if (op == OP_PLACE) {
            column = org(at + 1);
            row = org(at + 2);
            at += 3;
        } else if (op == OP_CALL) {
            to = orgw(at + 1);
            if (to == HOLE)
                hole_draw(row, column);
            else if (org(to) == OP_PLACE)
                room_draw(to);
            else
                block_draw(row, column, to);
            at += 3;
        } else if (op == OP_WITH) {
            /* without the object, the hole after the test is not there */
            at += pocket_has(org(at + 1)) ? 8 : 14;
        } else if (op == OP_NOP) {
            ++at;
        } else {
            return;
        }
    }
}

/* Room 13 is the end with the five parts, and says what is there without them. */
static void room_plant(void)
{
    uint8_t i;

    for (i = PARTS_FIRST; i <= PARTS_LAST; ++i) {
        if (!pocket_has(i)) {
            for (i = 0; i < 20; ++i)
                bits_cell(10, 6 + i, ORG_FONT + ((uint16_t)org(ORG_TEXT_PLANT + i) << 3));
            draw_text(10, 6, ORG_TEXT_PLANT, 20, TEXT_YELLOW);
            return;
        }
    }
    game_won();
}

/* --- objects ---------------------------------------------------------------*/

uint16_t places(void)
{
    return orgw(ORG_OBJECTS + ((uint16_t)room << 1));
}

static void objects_draw(void)
{
    uint16_t at = places();
    uint8_t n, i, x, y;

    for (n = PLACES; n; --n, at += 3) {
        if (!org(at))
            continue;
        x = org(at + 1);
        y = org(at + 2);
        for (i = 0; i < 7; ++i)
            bits[(uint8_t)(y + 8 - i)][x >> 3] = org(ORG_MARKER + i);
        draw_marker(x & 0xF8, y);
    }
}

/* The first object near the player. At x 3 and 4 the original's x - 5 wraps,
 * and nothing is near. */
uint8_t near(void)
{
    uint16_t at = places();
    uint8_t n, x, y, object, found = NEAR_EMPTY;
    uint8_t x0 = P->x - 5, y0 = P->y - 5;

    for (n = PLACES; n; --n, at += 3) {
        object = org(at);
        if (!object)
            continue;
        found = NEAR_FAR;
        x = org(at + 1);
        y = org(at + 2);
        if (x >= x0 && x < (uint8_t)(x0 + 0x1A) && y >= y0 && y < (uint8_t)(y0 + 0x22))
            return object;
    }
    return found;
}

/* --- enemies ---------------------------------------------------------------*/

static void enemies_start(void)
{
    uint16_t at = orgw(ORG_ENEMIES + ((uint16_t)room << 1));
    uint8_t n, r[9];
    thing_t *t;

    for (n = 0; n < THINGS - 1; ++n, at += 9) {
        org_copy(r, at, 9);
        t = &things[n + 1];
        /* the original draws an empty picture here, and that moves it once */
        t->x = r[0] + r[2];
        t->y = r[1] + r[3];
        t->dx = r[2];
        t->dy = r[3];
        t->frame = 0;
        enemies[n].turn_x = enemies[n].len_x = r[6];
        enemies[n].turn_y = enemies[n].len_y = r[7];
        enemies[n].first = enemies[n].frame = r[8];
        org_copy(enemies[n].pictures, frame_place(r[8]), 4 * ORG_FRAME_LEN);
    }
    enemy_count = ENEMY_STEP;
    things_load();
}

static uint8_t distance(uint8_t a, uint8_t b)
{
    a -= b;
    return a & 0x80 ? (uint8_t)-a : a;
}

static void life_lose(void)
{
    uint8_t n;

    running = 0;
    energy = ENERGY;
    if (lives == 1)
        game_over();
    --lives;
    sound(S2);
    sound(S6);
    for (n = 0; n < 3; ++n)
        effect_life();
    sound(S2);
    sound(S5);
    sound(S1);
    draw_lives();
    /* the original takes the player off the screen with a move */
    P->x += P->dx;
    P->y += P->dy;
    enter();
}

/* The sound of a touch switches the interrupts on, in the middle of one. The
 * next can then come at once, and the original forgets the player's picture: he
 * has that of the second enemy until his next step. */
static void hit_time(uint16_t cost)
{
    uint16_t rest;

    if (clock_spend(cost, SPEND_HIT)) {
        rest = clock_rest();
        tick();
        clock_hold(rest);
        player_frame = enemies[1].frame;
    }
}

static void enemies_step(void)
{
    uint8_t n;
    thing_t *t;

    enemy_count = ENEMY_STEP;
    clock_hold(COST_STEP);
    for (n = 0; n < THINGS - 1; ++n) {
        t = &things[n + 1];
        if (!--enemies[n].turn_x) {
            t->dx = -t->dx;
            enemies[n].turn_x = enemies[n].len_x;
        }
        if (!--enemies[n].turn_y) {
            t->dy = -t->dy;
            enemies[n].turn_y = enemies[n].len_y;
        }
    }
    for (n = 0; n < THINGS - 1; ++n) {
        t = &things[n + 1];
        if (enemies[n].frame++ == (uint8_t)(enemies[n].first + 3))
            enemies[n].frame = enemies[n].first;
        if (t->x | t->y) {
            clock_hold(draw_cost(t->x, t->y, t->dx, t->dy));
            t->x += t->dx;
            t->y += t->dy;
            t->frame = enemies[n].frame;
        }
    }
    things_show();
    for (n = 1; n < THINGS; ++n) {
        if (distance(things[n].x, P->x) <= TOUCH && distance(things[n].y, P->y) <= TOUCH) {
            sound(S_HIT);
            hit_time(COST_HIT);
            if (!--energy)
                life_lose();
            hit_time(COST_SHORT);
        }
    }
}

/* --- time ------------------------------------------------------------------*/

static void player_move(void)
{
    P->x += P->dx;
    P->y += P->dy;
    P->frame = player_frame;
    things_show();
}

/* What the original's interrupt does. */
static void tick_run(void)
{
    ticked = 1;
    clock_start(COST_TICK);
    if (moving) {
        moving = 0;
        clock_hold(draw_cost(P->x, P->y, P->dx, P->dy));
        player_move();
    }
    if (running) {
        ++play_ticks;
        if (!--enemy_count)
            enemies_step();
    }
    if (key_menu())
        to_menu();
}

void tick(void)
{
    machine_wait();
    tick_run();
}

/* The main program takes some time. When that is too long, a tick comes in
 * which the player does not move. */
static void spend(uint16_t cost, uint8_t place)
{
    uint16_t rest;

    if (clock_spend(cost, place)) {
        rest = clock_rest();
        tick();
        clock_hold(rest);
    }
}

/* Moves in the next tick. */
static void move(void)
{
    spend(COST_MOVE, SPEND_MOVE);
    moving = 1;
    tick();
}

/* Moves without a wait. */
static void move_now(void)
{
    spend(draw_cost(P->x, P->y, P->dx, P->dy), SPEND_MOVE);
    player_move();
}

/* The same with the interrupts off. */
static void move_held(void)
{
    spend(COST_SHORT, SPEND_MOVE);
    clock_hold(draw_cost(P->x, P->y, P->dx, P->dy));
    player_move();
}

/* --- the player ------------------------------------------------------------*/

/* The 8 pixels of an enemy that the byte `column` of a line has. */
static uint8_t enemy_byte(uint8_t n, uint8_t line, uint8_t column)
{
    thing_t *t = &things[n + 1];
    uint8_t row = line - t->y, shift = t->x & 7, first = t->x >> 3;
    const uint8_t *p;
    uint8_t v = 0;

    if (!t->frame || row >= 24)
        return 0;
    p = enemies[n].pictures + (uint16_t)(uint8_t)(t->frame - enemies[n].first) * ORG_FRAME_LEN + (uint8_t)(row << 1);
    column -= first;
    if (column < 2)
        v = p[column] >> shift;
    if (column == 1 || column == 2)
        v |= p[(uint8_t)(column - 1)] << (8 - shift);
    return v;
}

/* Is there something under the feet? The line has the room, the objects and the
 * enemies, but not the player. A line under the screen is among the colours,
 * which are never 0. */
static uint8_t on_ground(void)
{
    uint8_t line = P->y + FOOT, column = P->x >> 3, i, v;

    if (line >= LINES)
        return 1;
    for (i = 0; i < 2; ++i, ++column) {
        v = bits[line][column & 31];
        v ^= enemy_byte(0, line, column) ^ enemy_byte(1, line, column);
        if (v)
            return 1;
    }
    return 0;
}

static void leave(void)
{
    spend(COST_SHORT, SPEND_MOVE);
    running = 0;
    P->dx = P->dy = 0;
}

static void edge(void)
{
    uint8_t side, to, lock;

    if (P->x < X_LEFT)
        side = 0;
    else if (P->x >= X_RIGHT)
        side = 1;
    else
        return;
    to = exits[side];
    if (!to)
        pass_end();
    lock = org(ORG_LOCKS + ((uint16_t)room << 2) + side);
    if (lock && !pocket_has(lock))
        pass_end();
    leave();
    room = to;
    P->x = side ? X_LEFT : X_RIGHT - 1;
    enter();
}

static void exit_up(void)
{
    if (!exits[2])
        return;
    leave();
    room = exits[2];
    P->y = 0xA0;
    enter();
}

static void exit_down(void)
{
    if (!exits[3])
        return;
    leave();
    room = exits[3];
    P->y = 0x43;
    enter();
}

/* The next frame of the walk. */
static void walk_frame(void)
{
    if (!P->dx)
        return;
    if (P->dx & 0x80) {
        ring[1] = (ring[1] + 1) & 3;
        player_frame = ring[1] + 5;
    } else {
        ring[0] = (ring[0] + 1) & 3;
        player_frame = ring[0] + 1;
    }
}

/* Two pixels down, one in the next tick and one at once. 0 when there is
 * something under the feet. */
static uint8_t fall_step(void)
{
    if (on_ground())
        return 0;
    P->dy = 1;
    P->dx = 0;
    move();
    if (on_ground())
        return 0;
    move_now();
    return 1;
}

static void fall(void)
{
    do {
        if (P->y >= Y_DOWN)
            exit_down();
        edge();
    } while (fall_step());
}

static void walk(uint8_t dx)
{
    /* at the edge that it walks away from, the player still walks */
    if (dx == 1 ? P->x >= X_RIGHT : P->x < X_LEFT)
        edge();
    P->dx = dx;
    P->dy = 0;
    walk_frame();
    move();
    fall();
    P->dy = 0;
    move();
    fall();
    P->dy = 0;
}

/* The end of a jump: 3 pixels down in two ticks, and one of them has the
 * jump's step to the side. The first tick moves nothing: the original sets the
 * move and does not ask for it. */
static void drop(void)
{
    uint8_t dx = P->dx;

    for (;;) {
        if (on_ground())
            return;
        spend(COST_MOVE, SPEND_MOVE);
        tick();
        edge();
        if (on_ground())
            return;
        P->dx = dx;
        P->dy = 1;
        move();
        edge();
        if (on_ground())
            return;
        P->dx = 0;
        P->dy = 1;
        move_held();
        edge();
        if (on_ground())
            return;
        move_held();
        edge();
    }
}

static void jump(void)
{
    uint8_t n;

    if (P->x < 6 || P->x >= 0xED)
        pass_end();
    P->dx <<= 1;
    for (n = 0; n < ORG_JUMP_STEPS; ++n) {
        P->dy = org(ORG_JUMP + n);
        edge();
        walk_frame();
        move();
        if (P->y < Y_UP) {
            exit_up();
            n = ORG_JUMP_DOWN - 1;
        }
        if (n >= 9 && on_ground())
            pass_end();
    }
    drop();
}

/* --- passes ----------------------------------------------------------------*/

void enter(void)
{
    uint8_t i = PANEL_TICKS;

    org_copy(exits, ORG_EXITS + ((uint16_t)room << 2), 4);
    memset(bit_space + ROOM_BITS, 0, BITS - ROOM_BITS);
    memset(bits[FLOOR_LINE], 0xFF, 32);
    bits_lives();
    screen_new(SCREEN_BLACK);
    draw_floor();
    if (room == ROOM_WON)
        room_plant();
    else
        room_draw(orgw(ORG_ROOMS + ((uint16_t)room << 1)));
    objects_draw();
    draw_panel();
    enemies_start();
    P->frame = 0;
    player_frame = PLAYER_FRAME;
    screen_show();
    machine_now();
    running = 1;
    move();
    if (things[1].x | things[1].y | things[2].x | things[2].y)
        ++i;
    do
        tick();
    while (--i);
    pass_end();
}

static void pass(void)
{
    uint8_t c;

    P->dx = P->dy = 0;
    spend(COST_PASS, SPEND_PASS);
    c = controls(ASK_PASS);
    if ((c & (LEFT | RIGHT)) == (LEFT | RIGHT))
        return;
    if (c)
        spend(COST_CONTROLS, SPEND_MOVE);
    if (c & RIGHT)
        walk(1);
    if (c & LEFT)
        walk(0xFF);
    if (c & UP)
        jump();
    if (c & FIRE)
        options();
    while (fall_step())
        ;
    fall();
}

void game_start(void)
{
    border_next(0);
    screen_new(SCREEN_BLACK);
    screen_show();
    room = 1;
    sound(S2);
    P->x = 0x0A;
    P->y = 0x9F;
    P->dx = P->dy = 0;
    P->frame = 0;
    tick();
    sound(S5);
    sound(S4);
    if (!setjmp(pass_out))
        enter();
    for (;;) {
        ticked = 0;
        if (!setjmp(pass_out))
            pass();
        /* standing still, the original goes round and does not wait */
        if (!ticked)
            clock_start(0);
        if (machine_ticked())
            tick_run();
    }
}

static void game_reset(void)
{
    running = moving = 0;
    energy = ENERGY;
    lives = 4;
    play_ticks = 0;
    memset(pockets, 0, sizeof(pockets));
    memset(things, 0, sizeof(things));
    org_move(ORG_PLACES, ORG_PLACES_KEPT, ORG_PLACES_LEN);
}

void *play_run(void)
{
    org_move(ORG_PLACES_KEPT, ORG_PLACES, ORG_PLACES_LEN);
    org_copy(keys, ORG_KEYS, sizeof(keys));
    org_copy(ring, ORG_RINGS, sizeof(ring));
    bits_panel();
    border(0);
    sound(S1);
    sound(S6);
    /* every way back to the menu ends here */
    setjmp(game_out);
    for (;;) {
        game_reset();
        menu();
        game_start();
    }
}
