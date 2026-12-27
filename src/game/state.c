/* The state of the game, and a rule that the drawing needs too. */
#include "game/game.h"

thing_t things[THINGS];
uint8_t room;
uint8_t exits[4];
uint8_t pockets[POCKETS];
uint8_t energy, lives;
uint8_t running;
uint8_t control;
uint8_t keys[5];
uint16_t play_ticks;
uint8_t asked;

/* The original works out 3 x frame in 8 bits, so the frames from 86 up are not
 * at their own place: the enemies of rooms 2, 3 and 6 have the end of one
 * picture over the start of the next. A fault that a player sees. */
uint16_t frame_place(uint8_t frame)
{
    return ORG_FRAMES + ((uint16_t)(uint8_t)(frame * 3) << 4);
}
