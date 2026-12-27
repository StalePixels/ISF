/* The RAM of the game, in 8K pages. src/spooge.h has the pages of the start-up,
 * gfx/pictures.json those of the original and of the pictures. */
#ifndef PAGES_H
#define PAGES_H

/* 18 to 23    Layer 2, one of the two screens
 * 31          code page paint (banks.mk)
 * 32, 33      code bank play (banks.mk)
 * 34 to 39    Layer 2, the other screen
 * 43          code page effects (banks.mk)
 * 44, 45      the panel, 256 x 64 pixels
 * 46          the packed loading screen, at the start only
 * 48 to 52    the original from 0x61A8, as the game changes it
 * 53 and up   the pictures, as gfx/pictures.json says */
#define PAGE_SCREEN_A   18
#define PAGE_PAINT      31
#define BANK_PLAY       16
#define PAGE_SCREEN_B   34
#define PAGE_EFFECTS    43
#define PAGE_PANEL      44
#define PAGE_LOADING    46

#endif
