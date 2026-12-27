/* The colours of the text: the first of 8 indexes in a row of the palette
 * `common`, one for each row of a glyph from the top. tools/art/palette.py
 * writes this file. */
#ifndef RAMPS_H
#define RAMPS_H

#define RAMP_WHITE 168
#define RAMP_YELLOW 176
#define RAMP_RED 184
#define RAMP_GREEN 192
#define RAMP_CYAN 200
#define RAMP_BLUE 208
#define RAMP_MAGENTA 216

/* Of the palette `sprites`: the ramp of each ink of the original, 255 for none,
 * and the main ramp of each picture from PIC_SPRITES_F1 on. */
#define SPRITE_INKS { 255, 64, 24, 152, 56, 192, 168, 200 }
#define SPRITE_MAINS { 176, 176, 56, 144, 72, 216, 24, 40, 24, 200, 8, 104, 48, 192, 216, 176, 208, 56 }

#endif
