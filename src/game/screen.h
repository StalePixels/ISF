/* Inside the drawing: what pages paint and effects share with main memory. */
#ifndef SCREEN_H
#define SCREEN_H

#include <stdint.h>

/* Colours of Layer 2 that the program writes (the set `program`). */
#define INDEX_LIVE      240     /* 8, from the top row of a letter */
#define INDEX_WINDOW    248
#define INDEX_PANEL     249
#define INDEX_WHITE     7       /* of `common` */

/* Sprite patterns: two for each frame, the upper 16 rows and the lower 8. */
#define PATTERN_PLAYER  0       /* frames 1 to 8 */
#define PATTERN_ENEMIES 16      /* 4 frames for each */
#define PATTERN_LOGO    32

/* The Spectrum's colours, not bright. */
extern const uint8_t zx_colours[8];

/* The page of the screen that shows, and of the one that is drawn on. They are
 * the same when nothing new is on its way. */
extern uint8_t page_front, page_to;

extern volatile uint8_t frames; /* counts every interrupt */

/* What a call from another bank gives to a function of these pages. */
typedef struct {
    uint8_t row, column;
    uint16_t at, tiles;
    uint8_t n, colour;
} draw_t;
extern draw_t draw;

/* Page paint. */
void *paint_start(void);        /* after the pictures are there */
void *paint_new(void);
void *paint_block(void);
void *paint_hole(void);
void *paint_floor(void);
void *paint_marker(void);
void *paint_panel(void);
void *paint_lives(void);
void *paint_panel_plain(void);  /* the arrows and the lives in INDEX_PANEL */
void *paint_text(void);
void *paint_char(void);
void *paint_cursor(void);
void *paint_live(void);
void *paint_menu(void);
void *paint_logo(void);
void *paint_things_load(void);
void *paint_things(void);

/* Page effects. */
void *effects_load(void);       /* everything from the card, and the loading screen */
void *effects_life(void);
void *effects_panel_bits(void); /* the panel's pixels in INDEX_PANEL */
void *effects_panel(void);
void *effects_panel_out(void);

#endif
