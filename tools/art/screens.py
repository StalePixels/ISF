#!/usr/bin/env python3
"""Paints the font, the marker, the menu and the panel.

It writes art/tiles/font.png, logo.png and marker.png, art/menu/title.png and
art/packed/panel.png, all in the palette `common`.
"""
import numpy as np

from canvas import Canvas
from files import write
from original import bits, data, unpack
from palette import CLEAR, COMMON, C


def font():
    p = Canvas(bits(data('tiles/font')), C)
    for y in range(p.h):
        p.px[y][p.bits[y]] = C['WHITE'] + y % 8
    return p.px


def marker():
    """A gold spark. The original has the bottom line first."""
    p = Canvas(bits(data('objects/marker')), C)
    for y in range(p.h):
        for x in range(p.w):
            if p.bits[y, x]:
                d = abs(x - 3) + abs(y - 3)
                # y goes up here, so the lit side has the high lines
                p.px[y, x] = p.c('glow', 7 if d < 2 else (6 if x - y < -1 else 5 if x - y < 2 else 4) if d < 3 else
                                 5 if x - y < 1 else 3)
    return p.px


def logo():
    """3 x 3 cells: two rules, a large letter, and small ones."""
    tiles = np.array(bits(data('tiles/logo')))
    grid = np.block([[tiles[8 * (3 * r + c):8 * (3 * r + c) + 8] for c in range(3)] for r in range(3)])
    p = Canvas(grid, C)
    p.ink(None, 'enamel', y='7' * 14 + '7777766555')
    p.ink((0, 0, 24, 2), 'red', y='64')
    p.ink((0, 22, 24, 24), 'red', y='53')
    p.ink((2, 3, 10, 12), 'gold', y='776655443')
    p.ink((10, 6, 24, 12), 'enamel', y='777665')
    return np.concatenate([p.px[8 * r:8 * r + 8, 8 * c:8 * c + 8] for r in range(3) for c in range(3)])


def letters(p, box, ramp, tones):
    """Letters with a colour for each line, a lit left edge and a dark right one."""
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        r, s = ramp[y - y0], int(tones[y - y0])
        for x in range(x0, x1):
            if p.bits[y, x]:
                left, right = not p.bits[y, x - 1], not p.bits[y, x + 1]
                k = 1 if left else -1 if right else 0
                if not p.bits[y - 1, x]:
                    k = 2
                elif not p.bits[y + 1, x]:
                    k = -2
                p.px[y, x] = p.c(r, min(7, max(1, s + k)))


def title():
    """The name of the game in a wooden rack, with its screw and its crank."""
    raw = data('menu/pixels')
    grid = [[raw[((y & 7) << 8 | (y & 56) << 2) + x // 8] >> (7 - x % 8) & 1 for x in range(256)] for y in range(64)]
    p = Canvas(grid, C)
    p.fill(None, 'grey', 0)
    for x in (41, 193):                                       # posts
        p.cone((x, 0, x + 14, 64), 'blue', '34675554443322')
        p.cone((x, 0, x + 14, 2), 'blue', '45776665554433')
        p.shift((x, 62, x + 14, 64), -1, low=1)
        for y in (3, 25, 45, 61):                             # iron bands
            p.fill((x, y, x + 14, y + 2), 'steel', x='35765554443221')
            p.shift((x, y + 1, x + 14, y + 2), -1, low=1)
        for y in (13, 35):                                    # bolts
            p.stamp(x + 5, y, '.66. 6753 6432 .32.', on='steel')
    letters(p, (57, 2, 193, 8), ['pink'] * 6, '665555')
    letters(p, (57, 8, 193, 16), ['green'] * 8, '66555544')
    letters(p, (57, 16, 193, 24), ['teal'] * 8, '66555544')
    letters(p, (57, 27, 193, 45), ['glow'] * 4 + ['orange'] * 5 + ['red'] * 9, '554465443' + '655544433')
    # the screw, and its other end behind the post
    for x0, x1 in ((55, 193), (207, 215)):
        p.fill((x0, 48, x1, 62), 'steel', 1)
        for y, s in zip(range(48, 62), '35676655544332'):
            p.ink((x0, y, x1, y + 1), 'steel', int(s))
    for y0, y1, tones in ((48, 62, '45677766554432'),):       # the ball at the left end
        for y in range(y0, y1):
            on = [x for x in range(30, 41) if p.bits[y, x]]
            for k, x in enumerate(on):
                s = int(tones[y - y0]) - (0 if k < 3 else 1 if k < 6 else 2)
                p.px[y, x] = p.c('cream', max(1, s))
    # the crank: a wooden grip, an iron arm, the hub
    p.fill((216, 3, 232, 8), 'grey', 0)
    p.ink((214, 2, 232, 8), 'wood', y='7765432')
    p.glint((227, 3, 232, 8), 'wood', 2)
    p.fill((219, 9, 228, 44), 'grey', 0)
    for y in range(9, 44):
        p.ink((219, y, 225, y + 1), 'steel', x='467543')
        p.gap((224, y, 226, y + 1), 'steel', 1)
        p.ink((225, y, 229, y + 1), 'steel', 2)
    for y in range(45, 64):
        on = [x for x in range(215, 234) if p.bits[y, x]]
        for x in range(on[0], on[-1] + 1):
            d = ((x - 220) ** 2 + (y - 51) ** 2) ** .5
            p.px[y, x] = p.c('blue', max(1, 7 - int(d / 2.4)))
        for x in range(on[0] + 6, on[-1]):
            if not p.bits[y, x]:
                p.px[y, x] = p.c('blue', 7 if x < 222 else 1)
    p.stamp(220, 52, '.565. 56643 66432 54321 .321.', on='steel')
    return p.px


def panel():
    p = Canvas(unpack('panel/pixels'), C)
    p.fill(None, 'grey', 0)
    for ty in range(0, 64, 8):                                # the border of beads
        for tx in range(0, 256, 8):
            if tx in (0, 248) or ty in (0, 56):
                for y in range(8):
                    for x in range(8):
                        if not p.bits[ty + y, tx + x]:
                            continue
                        t = x + y
                        s = 7 if t < 5 else 6 if t < 7 else 5 if t < 9 else 4 if t < 11 else 3
                        near = abs(x - 3.5) + abs(y - 3.5) < 2.5
                        p.px[ty + y, tx + x] = p.c('gold' if near else 'red', s - (0 if near else 1))
    for x0, x1, ramp in ((16, 64, 'blue'), (80, 176, 'green'), (192, 240, 'blue')):
        box = [x0, 16, x1, 48]
        for y in range(16, 48):                               # nested frames, step by step into the dark
            for x in range(x0, x1):
                d = min(x - x0, x1 - 1 - x, y - 16, 47 - y)
                if d > 7 or p.px[y, x] != 0 and not p.bits[y, x]:
                    continue
                lit = min(x - x0, y - 16) == d
                if p.bits[y, x]:
                    s = (7, 6, 5, 5, 5, 4, 4, 3)[d] - (0 if lit else 3)
                    p.px[y, x] = p.c(ramp, max(1, s))
                elif d > 1 and d < 7:
                    p.px[y, x] = p.c(ramp, 1 if lit else 0)
    for x0, x1 in ((16, 64), (80, 176), (192, 240)):          # nothing outside the round corners
        for x, y in ((x0, 16), (x1 - 1, 16), (x0, 47), (x1 - 1, 47)):
            p.px[y, x] = 0
    for y in range(28, 36):
        for x in range(90, 166):
            if p.bits[y, x]:
                p.px[y, x] = C['YELLOW'] + y - 28
    return p.px


def main():
    write('tiles/font', font(), COMMON)
    write('tiles/marker', marker(), COMMON)
    write('tiles/logo', logo(), COMMON)
    write('menu/title', title(), COMMON)
    write('packed/panel', panel(), COMMON)


if __name__ == '__main__':
    main()
