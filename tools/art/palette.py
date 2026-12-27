#!/usr/bin/env python3
"""The palettes: named ramps of 8 colours, from dark to light.

A colour is three digits, the levels 0 to 7 of red, green and blue. A ramp has
8 indexes in a row, so `index + 1` is one step lighter. `common` is for the
menu and the rooms, `sprites` for the hardware sprites, `title` for the
loading screen. Run as a program, it writes src/game/ramps.h.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAR = 227

MATERIALS = [
    ('grey', '000 111 222 333 444 555 666 777'),
    ('steel', '001 112 223 334 445 556 667 777'),
    ('enamel', '112 223 334 445 556 667 677 777'),
    ('red', '100 200 300 400 500 610 721 743'),
    ('mahog', '100 200 210 310 420 521 632 754'),
    ('wood', '100 210 320 421 531 642 753 765'),
    ('gold', '110 210 320 430 540 650 761 775'),
    ('green', '010 020 031 041 152 263 465 676'),
    ('blue', '001 002 003 114 125 236 347 567'),
    ('teal', '011 012 022 033 144 255 466 677'),
    ('glass', '001 002 012 113 124 235 346 567'),
    ('cream', '211 322 432 543 654 765 776 777'),
    ('skin', '210 311 421 532 643 754 765 776'),
    ('orange', '200 300 410 520 630 741 752 764'),
    ('violet', '101 102 203 304 415 526 637 757'),
    ('prim', '320 430 541 651 762 773 775 776'),
    ('rubber', '000 001 111 112 222 333 334 445'),
    ('leaf', '110 120 231 341 452 563 564 675'),
    ('glow', '210 430 540 651 762 773 775 777'),
    ('pink', '101 201 302 403 514 625 736 757'),
    ('lime', '020 030 140 250 360 471 573 675'),
]
# One colour for each row of a glyph, from the top.
TEXT = [
    ('WHITE', '777 777 777 667 667 556 445 334'),
    ('YELLOW', '777 776 775 773 762 751 640 530'),
    ('RED', '754 743 732 721 710 610 500 400'),
    ('GREEN', '676 575 474 363 262 151 040 030'),
    ('CYAN', '777 677 577 466 366 255 144 033'),
    ('BLUE', '677 567 467 357 247 136 025 014'),
    ('MAGENTA', '767 757 747 737 627 516 405 304'),
]
SPRITES = [
    ('helmet', '320 430 540 650 760 772 774 776'),
    ('tunic', '001 002 113 114 125 236 347 457'),
    ('hot', '300 400 500 600 710 720 740 764'),
    ('aqua', '012 023 034 145 256 367 477 677'),
    ('bone', '221 332 443 554 665 775 776 777'),
    ('rust', '100 210 310 410 520 630 741 753'),
    ('frost', '113 124 235 346 457 567 677 777'),
]
# The original colours an enemy by the room. Its main ramp then changes to the one
# of that ink, 0 to 7. An enemy with ink 0 keeps its own.
INKS = [None, 'blue', 'red', 'pink', 'green', 'aqua', 'helmet', 'bone']
# The main ramp of each picture in sprites/, in the order of gfx/pictures.json.
MAINS = [
    (1, 'tunic'), (5, 'tunic'), (9, 'green'), (13, 'glow'), (17, 'teal'), (21, 'frost'), (25, 'red'), (29, 'wood'),
    (33, 'red'), (37, 'bone'), (41, 'steel'), (45, 'orange'), (49, 'gold'), (53, 'aqua'), (57, 'frost'), (61, 'tunic'),
    (73, 'rust'), (77, 'green'),
]


def table(ramps):
    """256 colours, and the first index of each ramp."""
    colours, first = [(0, 0, 0)] * 256, {}
    for n, (name, steps) in enumerate(ramps):
        steps = steps.split()
        assert len(steps) == 8 and 8 * n < 224, name
        first[name] = 8 * n
        for i, c in enumerate(steps):
            rgb = tuple(int(d) for d in c)
            assert not (rgb[0] == 7 and rgb[1] == 0 and rgb[2] > 5), name
            colours[8 * n + i] = rgb
    colours[CLEAR] = (7, 0, 7)
    return colours, first


COMMON, C = table(MATERIALS + TEXT)
SPRITE, S = table(MATERIALS + SPRITES)
TITLE, T = table(MATERIALS + SPRITES)


def rgb(colours):
    """The palette as 768 bytes for a PNG."""
    return bytes(round(v * 255 / 7) for c in colours for v in c)


if __name__ == '__main__':
    with open(os.path.join(ROOT, 'src', 'game', 'ramps.h'), 'w') as f:
        f.write('/* The colours of the text: the first of 8 indexes in a row of the palette\n'
                ' * `common`, one for each row of a glyph from the top. tools/art/palette.py\n'
                ' * writes this file. */\n#ifndef RAMPS_H\n#define RAMPS_H\n\n')
        for name, _ in TEXT:
            f.write('#define RAMP_%s %d\n' % (name, C[name]))
        f.write('\n/* Of the palette `sprites`: the ramp of each ink of the original, 255 for none,\n'
                ' * and the main ramp of each picture from PIC_SPRITES_F1 on. */\n')
        f.write('#define SPRITE_INKS { %s }\n' % ', '.join(str(S[n]) if n else '255' for n in INKS))
        f.write('#define SPRITE_MAINS { %s }\n' % ', '.join(str(S[n]) for _, n in MAINS))
        f.write('\n#endif\n')
