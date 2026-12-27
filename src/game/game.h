/* What the parts of the game share. The rules and the menus (src/play/) know
 * the machine only through "The machine" below, so test/rules/ runs them on
 * another computer beside the original. */
#ifndef GAME_H
#define GAME_H

#include <stdint.h>

/* --- the original ----------------------------------------------------------
 *
 * Addresses are those of the original, 0x61A8 to 0xFFFE. docs/map.md and
 * tools/map/map.json say what is there. */

#define ORG_FIRST       0x61A8
#define ORG_TILES_A     0x61A8  /* starting points in the tiles of the rooms */
#define ORG_FONT        0x7530  /* 8 bytes for each character code */
#define ORG_PANEL       0x8476  /* packed */
#define ORG_PLACES_KEPT 0xB090  /* the object places as a new game has them */
#define ORG_KEYS        0xC1DA  /* the keys: right, left, up, fire, down */
#define ORG_RINGS       0xC1D4  /* the frame of the last step right, and left */
#define ORG_JUMP        0xC957
#define ORG_JUMP_DOWN   11      /* the second half starts here */
#define ORG_JUMP_STEPS  21
#define ORG_TEXT_FULL   0xCFBF
#define ORG_TEXT_POCKETS 0xD0EB
#define ORG_TEXT_FIRE   0xD12D
#define ORG_ROOMS       0xD143  /* less one entry: rooms start at 1 */
#define ORG_EXITS       0xD199
#define ORG_LOCKS       0xD25D
#define ORG_ENEMIES     0xD319
#define ORG_OBJECTS     0xD6ED
#define ORG_PLACES      0xD74F
#define ORG_PLACES_LEN  720
#define ORG_TEXT_WON    0xDBE9
#define ORG_TEXT_PLANT  0xDCAA
#define ORG_KEY_NAMES   0xDF40
#define ORG_TEXT_GAME   0xDF68
#define ORG_NAMES       0xE1D9
#define ORG_TEXT_OVER   0xEC0C
#define ORG_MARKER      0xED14
#define ORG_FRAMES      0x9C40
#define ORG_FRAME_LEN   48

uint8_t org(uint16_t a);
uint16_t orgw(uint16_t a);
void org_put(uint16_t a, uint8_t v);
void org_copy(void *to, uint16_t a, uint16_t n);
void org_move(uint16_t to, uint16_t a, uint16_t n);     /* not to one 8K from it */

/* --- the state -------------------------------------------------------------
 *
 * In main memory (src/game/state.c), where every bank and the tests see it. */

typedef struct {
    uint8_t x, y;               /* top left corner of 16 x 24 pixels */
    uint8_t dx, dy;             /* signed */
    uint8_t frame;              /* what is on the screen. 0: nothing */
} thing_t;

#define PLAYER          0
#define THINGS          3       /* the player and two enemies */

#define POCKETS         5
#define PLACES          5       /* for objects in a room, 3 bytes each */

#define PLAYER_FRAME    2       /* after each entry */

extern thing_t things[THINGS];
extern uint8_t room;            /* 1 to 42 */
extern uint8_t exits[4];        /* of the room: left, right, up, down */
extern uint8_t pockets[POCKETS];        /* objects. 0: empty */
extern uint8_t energy, lives;
extern uint8_t running;         /* the enemies move */
extern uint8_t control;         /* CONTROL_* */
extern uint8_t keys[5];         /* key codes, in the order of ORG_KEYS */
extern uint16_t play_ticks;     /* ticks with the enemies moving, since the menu */
extern uint8_t asked;           /* ASK_*: what reads the controls now */

#define CONTROL_KEYS     1
#define CONTROL_KEMPSTON 2
#define CONTROL_SINCLAIR 3
#define CONTROL_FULLER   4
#define CONTROL_CURSOR   5

/* --- the machine -----------------------------------------------------------*/

/* Waits for the next fiftieth of a second. */
void machine_wait(void);
/* Is there a fiftieth of a second that nothing has waited for? Takes it. */
uint8_t machine_ticked(void);
/* Forgets the time since the last wait. */
void machine_now(void);

/* The controls, as bits. */
#define LEFT    0x01
#define RIGHT   0x02
#define UP      0x04
#define DOWN    0x08
#define FIRE    0x10

#define ASK_PASS        0       /* the main loop */
#define ASK_WINDOW      1       /* the lines of the options */
#define ASK_DROP        2       /* the list of objects */
#define ASK_FIRE        3       /* a text waits for fire */
#define ASK_NONE        4       /* a wait until nothing is down */
uint8_t controls(uint8_t ask);

/* Keys: a half row of the keyboard, 1 for a key that is down. Row 0 is CAPS
 * SHIFT to V, row 7 is SPACE to B. Bit 0 is the outer key. */
uint8_t key_row(uint8_t row);
uint8_t key_any(void);          /* any of the 40 keys */
uint8_t key_menu(void);         /* CAPS SHIFT and SPACE */
uint8_t noise(void);            /* random, for colours only */

#define S1 0
#define S2 1
#define S3 2
#define S4 3
#define S5 4
#define S6 5
#define S7 6
#define S_HIT 7
void sound(uint8_t n);

void border(uint8_t colour);
void border_next(uint8_t colour);        /* at the next screen_show */

/* The screen. Rows and columns are character cells. What screen_new starts is
 * hidden until screen_show. */
#define SCREEN_BLACK    0
#define SCREEN_WINDOW   1       /* the panel stays, and the rest is blue */
void screen_new(uint8_t kind);
void screen_show(void);         /* the things are hidden then */

/* A block of tiles: its string, and the first of its tiles. */
void draw_block(uint8_t row, uint8_t column, uint16_t block, uint16_t tiles);
void draw_hole(uint8_t row, uint8_t column);
void draw_floor(void);
void draw_marker(uint8_t x, uint8_t y);
void draw_panel(void);          /* with the lives and the arrows of the room */
void draw_lives(void);

#define TEXT_WHITE      0
#define TEXT_YELLOW     1
#define TEXT_RED        2
#define TEXT_LIVE       3       /* in the colours of live_colour */
#define TEXT_NEGATIVE   4       /* black on white */
/* n characters from an address of the original. The text goes on in the next row. */
void draw_text(uint8_t row, uint8_t column, uint16_t text, uint8_t n, uint8_t colour);
void draw_char(uint8_t row, uint8_t column, uint8_t c, uint8_t colour);
void draw_cursor(uint8_t y);
void live_colour(uint8_t ink);

void draw_menu(void);           /* the picture and the box */
void draw_logo(uint8_t x);      /* 255 is one pixel out at the left */

void things_load(void);         /* the pictures of the enemies of this room */
void things_show(void);         /* the three things, as they are now */

void effect_life(void);         /* one of three: the colours of the room turn */
void effect_panel(void);        /* the panel flashes */
void effect_panel_out(void);    /* the panel goes out to the left */

/* --- bank play -------------------------------------------------------------*/

void *play_run(void);           /* never returns */

/* Inside the bank. */
void tick(void);                /* one fiftieth of a second of the game */
void enter(void);               /* the room. It ends the pass */
void game_start(void);          /* never returns */
void game_over(void);           /* never returns: it goes to the menu */
void game_won(void);            /* the same */
void options(void);             /* ends the pass */
void to_menu(void);             /* the way out of the game, from anywhere */
void menu(void);                /* returns to start a game */
uint8_t pocket_has(uint8_t object);

/* The original's clock (cost.c), in units of 8 T-states. */
void clock_start(uint16_t cost);
void clock_hold(uint16_t cost);
uint8_t clock_spend(uint16_t cost, uint8_t place);
uint16_t clock_rest(void);
uint16_t draw_cost(uint8_t x, uint8_t y, uint8_t dx, uint8_t dy);

/* The places of clock_spend. */
#define SPEND_PASS      0       /* before it reads the controls */
#define SPEND_MOVE      1
#define SPEND_HIT       2       /* in the interrupt, after the sound of a touch */

/* Prints letter by letter, with a sound for each. The text ends with 0. */
void text_typed(uint8_t row, uint8_t column, uint16_t text, uint8_t colour);

#define NEAR_EMPTY  0xFF        /* nothing in the room */
#define NEAR_FAR    0xFE        /* nothing near the player */
uint8_t near(void);
uint16_t frame_place(uint8_t frame);    /* the address of its 48 bytes */
uint16_t places(void);          /* where the objects of the room are */

#endif
