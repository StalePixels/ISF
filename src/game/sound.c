/* The sounds of the beeper. The original stops for each, and so does the game.
 * Each turns the speaker over a number of times, with a wait in between, and
 * counts T-states at 3.5 MHz. In the comments, w is the wait. The interrupts
 * stay on, as in the original, where they are a part of the sound. In main
 * memory, which the ULA does not slow. */
#include <stdint.h>
#include <arch/zxn.h>

#include "game/game.h"

#define SLOW    0       /* 3.5 MHz */
#define FAST    3       /* 28 MHz */

static uint8_t start, step, count;
static uint8_t waits[128];

/* Every 33 + 13w T-states, w from `start`, one less each time, to 1. */
static void falling(void) __naked
{
__asm
    ld a,(_start)
    ld c,a
    xor a,a
falling_turn:
    out (0xFE),a                ; 11
    xor a,0x10                  ; 7
    ld b,c                      ; 4
falling_wait:
    djnz falling_wait           ; 13w - 5
    dec c                       ; 4
    jr nz,falling_turn          ; 12
    ret
__endasm;
}

/* The same with w from 1 up to 255. */
static void rising(void) __naked
{
__asm
    ld c,1
    xor a,a
rising_turn:
    out (0xFE),a
    xor a,0x10
    ld b,c
rising_wait:
    djnz rising_wait
    inc c
    jr nz,rising_turn
    ret
__endasm;
}

/* `count` times (0 is 256), every 56 + 13w T-states: w starts with `start`, and
 * `step` is added each time. */
static void stepping(void) __naked
{
__asm
    ld a,(_count)
    ld d,a
    ld a,(_start)
    ld e,a
    ld hl,_step
    xor a,a
stepping_turn:
    out (0xFE),a                ; 11
    xor a,0x10                  ; 7
    ld b,e                      ; 4
stepping_wait:
    djnz stepping_wait          ; 13w - 5
    ld c,a                      ; 4
    ld a,e                      ; 4
    add a,(hl)                  ; 7
    ld e,a                      ; 4
    ld a,c                      ; 4
    dec d                       ; 4
    jr nz,stepping_turn         ; 12
    ret
__endasm;
}

/* 128 times, every 141 + 16w T-states, w from the table. */
static void listed(void) __naked
{
__asm
    ld hl,_waits
    ld c,128
    xor a,a
listed_turn:
    out (0xFE),a                ; 11
    xor a,0x10                  ; 7
    ld b,6                      ; 7
listed_fill:
    djnz listed_fill            ; 73
    ld b,0                      ; 7
    ld b,(hl)                   ; 7
    inc hl                      ; 6
    inc de                      ; 6
    inc de                      ; 6
listed_wait:
    dec b                       ; 16w - 5
    jr nz,listed_wait
    dec c                       ; 4
    jr nz,listed_turn           ; 12
    ret
__endasm;
}

/* The touch: 22 half waves of the ROM's beeper, of 158 T-states. */
/* "inc b" only takes its 4 T-states. */
static void touch(void) __naked
{
__asm
    ld c,22
    ld a,0x18
touch_turn:
    out (0xFE),a                ; 11
    xor a,0x10                  ; 7
    ld b,9                      ; 7
touch_wait:
    djnz touch_wait             ; 112
    inc b                       ; 4
    dec c                       ; 4
    jr nz,touch_turn            ; 12
    ret
__endasm;
}

static void waits_make(void)
{
    uint8_t i, w = 0;
    uint16_t v;

    for (i = 0; i < 128; ++i) {
        /* w = (254 * (w + 1) mod 257) - 1, and 254 is -3 */
        v = 771 - 3 * ((uint16_t)w + 1);
        while (v >= 257)
            v -= 257;
        w = (uint8_t)(v - 1);
        waits[i] = w;
    }
}

static void tone(uint8_t first, uint8_t add, uint8_t turns)
{
    start = first;
    step = add;
    count = turns;
    stepping();
}

void sound(uint8_t n)
{
    if (n == S3)
        waits_make();
    if (n != S_HIT)
        border(0);
    ZXN_WRITE_REG(REG_TURBO_MODE, SLOW);
    switch (n) {
    case S1:
        start = 0;
        falling();
        break;
    case S2:
        rising();
        break;
    case S3:
        listed();
        break;
    case S4:
        tone(255, 0x80, 255);
        break;
    case S5:
        tone(255, 0x20, 255);
        break;
    case S6:
        tone(0, 4, 0);
        break;
    case S7:
        start = 200;
        falling();
        break;
    case S_HIT:
        touch();
        break;
    }
    ZXN_WRITE_REG(REG_TURBO_MODE, FAST);
    /* nothing waits for the time that a sound took */
    if (n != S_HIT)
        machine_now();
}
