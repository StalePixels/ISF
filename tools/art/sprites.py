#!/usr/bin/env python3
"""Paints the moving things: the fireman and the enemies, art/sprites/*.png.

One function for each set of four frames, named by its first frame. It gets a
canvas of one frame and the number of the frame, 0 to 3. The light comes from
the upper left in every frame, also when a thing turns.
"""
import json
import os

import numpy as np

from canvas import Canvas
from files import write
from original import ROOT, bits, data
from palette import CLEAR, SPRITE, S


def frame(n):
    raw = data('sprites/all') + data('sprites/last') + data('objects/all')[:32]
    return bits(raw[48 * n:48 * n + 48], 2)


def runs(p, y):
    """The runs of set pixels in a line, as (first, end)."""
    out, x = [], 0
    while x < p.w:
        if p.bits[y, x]:
            a = x
            while x < p.w and p.bits[y, x]:
                x += 1
            out.append((a, x))
        x += 1
    return out


def inside(p, box=None):
    """The clear pixels that an outline closes in."""
    x0, y0, x1, y1 = p.box(box)
    seen = np.zeros((p.h, p.w), bool)
    todo = [(x, y) for x in range(x0, x1) for y in range(y0, y1) if x in (x0, x1 - 1) or y in (y0, y1 - 1)]
    while todo:
        x, y = todo.pop()
        if x0 <= x < x1 and y0 <= y < y1 and not seen[y, x] and not p.bits[y, x]:
            seen[y, x] = True
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [(x, y) for y in range(y0, y1) for x in range(x0, x1) if not seen[y, x] and not p.bits[y, x]]


def ball(p, points, ramp, cx, cy, r, tones='7765543322'):
    """A sphere in bands. tones go from the lit side to the far edge."""
    for x, y in points:
        d = ((x - cx + r * .38) ** 2 + (y - cy + r * .42) ** 2) ** .5 / (r * 1.5)
        p.px[y, x] = p.c(ramp, tones[min(len(tones) - 1, int(d * len(tones)))])


def on(p, box=None):
    x0, y0, x1, y1 = p.box(box)
    return [(x, y) for y in range(y0, y1) for x in range(x0, x1) if p.bits[y, x]]


# --- the fireman --------------------------------------------------------------

def fireman(p, n, left):
    # helmet: comb, crown, brim
    p.cone((0, 0, 16, 6), 'helmet', '3566654433')
    p.ink((0, 0, 16, 1), 'helmet', 7)
    p.glint((0, 1, 16, 6), 'helmet', 7)
    if left:                    # the lit side of the crown is still the left one
        p.glint((9, 1, 16, 6), 'helmet', 3)
        for y in range(1, 6):
            a = runs(p, y)[0][0]
            p.px[y, a + 1] = p.c('helmet', 7)
    p.fill((3, 6, 13, 7), 'red', x='3554443322')              # band
    x = 6 if left else 8                                      # badge
    p.dots('frost', 7, (x, 4), (x, 5))
    p.dots('frost', 5, (x + 1, 4), (x + 1, 5), (x, 6), (x + 1, 6))
    p.cone((0, 7, 16, 8), 'helmet', '57766554443')
    # face, with the shadow of the brim
    p.fill((3, 8, 13, 9), 'skin', x='2344444332')
    p.fill((3, 9, 13, 10), 'skin', x='5666655554')
    p.fill((4, 10, 12, 11), 'skin', x='56665554')
    # two eyes that look ahead; in one frame they are shut
    shut = not any(p.bits[9, 4:12])
    for x in ((5, 8) if left else (6, 9)):
        look, white = (x, x + 1) if left else (x + 1, x)
        p.px[9, look] = p.c('skin', 2) if shut else p.c('blue', 0)
        p.px[9, white] = p.c('skin', 2) if shut else p.c('bone', 7)
    p.px[10, 4 if left else 11] = p.c('skin', 6 if left else 5)
    for x in ((6, 7) if left else (8, 9)):                    # mouth
        p.px[10, x] = p.c('skin', 3)
    # tunic: collar, two rows of silver buttons, belt; the arms at the sides
    p.fill((4, 11, 12, 12), 'tunic', x='45554332')
    p.dots('red', 5, (7, 11), (8, 11))
    p.fill((3, 12, 13, 13), 'tunic', x='4444433322')
    for y in range(13, 18):
        parts = runs(p, y)
        a, b = parts[0][0], parts[-1][1]
        for i, s in zip(range(a, b), '6543' + '3' * 20):
            p.px[y, i] = p.c('tunic', s)
        if y < 17 and len(parts) == 3:
            (_, l1), (t0, t1), (r0, _) = parts
            for i in range(l1, t0):
                p.px[y, i] = p.c('tunic', 1)
            for i in range(t1, r0):
                p.px[y, i] = p.c('tunic', 1)
            for i, s in zip(range(t0, t1), '4433'):
                p.px[y, i] = p.c('tunic', s)
            if y in (13, 15):
                p.px[y, t0], p.px[y, t1 - 1] = p.c('frost', 7), p.c('frost', 5)
            for i in range(r0, b):
                p.px[y, i] = p.c('tunic', 3 if i < b - 1 else 2)
        elif y == 17:
            l1, r0 = parts[0][1], parts[-1][0]
            for i in range(l1, r0):
                p.px[y, i] = p.c('frost', 4)                  # belt
            p.dots('helmet', 6, ((l1 + r0) // 2 - 1, y), ((l1 + r0) // 2, y))
            for i in range(a, min(l1, a + 3)):                # hands
                p.px[y, i] = p.c('skin', 5)
            for i in range(max(r0, b - 3), b):
                p.px[y, i] = p.c('skin', 4)
    p.fill((1, 18, 15, 19), 'tunic', x='35555444433322')
    p.fill((4, 19, 12, 20), 'tunic', 1)
    # yellow leggings and black boots
    for y in range(20, 24):
        parts = runs(p, y)
        for k, (a, b) in enumerate(parts):
            ramp = 'helmet' if y < 22 else 'rubber'
            for i in range(a, b):
                p.px[y, i] = p.c(ramp, (5 if i == a else 4) if y == 20 else (4 if i == a else 3) if y == 21
                                 else (7 if i == a else 5) if y == 22 else 4)
        for (_, a), (b, _) in zip(parts, parts[1:]):
            if b - a == 1:
                p.px[y, a] = p.c('rubber', 1)


def f1(p, n):
    fireman(p, n, False)


def f5(p, n):
    fireman(p, n, True)


# --- the enemies ----------------------------------------------------------------

def f9(p, n):                   # a green rubber ball
    ball(p, on(p) + inside(p), 'green', 7.5, 7.5, 7)
    p.glint(None, 'green', 7)


def f13(p, n):                  # a light bulb that turns
    glass = [(x, y) for y in range(1, 11) for a, b in [(runs(p, y)[0][0], runs(p, y)[-1][1])] for x in range(a, b)]
    ball(p, glass, 'glow', 7.5, 4.5, 4.6 if n < 2 else 3.6 if n == 2 else 3, '7777666554')
    p.light((0, 0, 16, 9), 0, -2)
    if n < 3:                   # filament and its wires
        for x, y in on(p, (5, 3, 11, 12)):
            if p.bits[y, x] and 4 <= x < 12 and not (y > 7 and (x < 6 or x > 9)):
                if n == 0 or (n == 1 and 6 <= x < 10) or (n == 2 and 6 <= x < 10):
                    p.px[y, x] = p.c('orange', 3 if y > 5 else 5)
    a, b = {0: (5, 11), 1: (5, 11), 2: (5, 11), 3: (6, 10)}[n]
    p.ink((a, 9, b, 11), 'glow', x='4543')
    p.cone((0, 11, 16, 16), 'gold', '37754')
    p.cone((0, 13, 16, 14), 'gold', '25642')
    p.ink((0, 15, 16, 16), 'steel', 4)


def f17(p, n):                  # a small blue book that tumbles
    p.cone(None, 'teal', '5555444')
    p.light(None, 2, -2)
    p.glint(None, 'cream', 7)
    if n == 3:                  # the front, with the title
        p.fill((3, 2, 13, 14), 'teal', x='6555544443')
        p.fill((3, 2, 13, 3), 'teal', x='7776666655')
        p.fill((3, 13, 13, 14), 'teal', x='4333332222')
        p.gap((3, 4, 13, 12), 'cream', 7)
        p.fill((3, 4, 4, 13), 'teal', 7)


def f21(p, n):                  # a hand that grabs, with a white cuff
    p.ink((0, 0, 16, 12), 'skin', 4)
    for x in range(5, 14):      # the back of the hand, inside its outline
        for y in range(2, 11):
            if not p.bits[y, x] and any(p.bits[y, k] for k in range(x + 1, 16)) and any(p.bits[k, x] for k in range(0, y)) \
                    and x + y >= 10 and (n < 2 or x < 12):
                p.px[y, x] = p.c('skin', 5)
    for x, y in inside(p):
        p.px[y, x] = p.c('skin', 5)
    p.light((0, 0, 16, 10), 2, -1)
    for y in range(7, 16):      # cuff
        for a, b in runs(p, y):
            for x in range(a, b):
                if x < 9 and x - y < 1:
                    s = 7 if x + y < 12 else 6 if x + y < 15 else 5 if x + y < 17 else 4
                    p.px[y, x] = p.c('frost', s)
    p.glint((2, 8, 5, 10), 'gold', 6)


def f25(p, n):                  # a toaster, and the toast comes up
    for y in range(0, 7):
        for a, b in runs(p, y):
            for x, s in zip(range(a, b), '64433'):
                p.px[y, x] = p.c('rust', s)
            p.px[y, a] = p.c('rust', 7)
            p.px[y, b - 1] = p.c('rust', 3)
    for y in range(1, 7):
        for a, b in runs(p, y):
            if not p.bits[y - 1, a + 1]:
                for x in range(a, b):
                    p.px[y, x] = p.c('rust', 7 if x < b - 1 else 5)
    p.fill((0, 7, 15, 8), 'steel', x='7776666555544433'[:15])
    p.fill((0, 8, 15, 14), 'steel', x='656555444444332')
    p.fill((1, 8, 14, 9), 'steel', x='7777766655554')
    p.fill((3, 9, 5, 12), 'steel', 7)
    p.fill((9, 9, 10, 12), 'steel', 6)
    p.fill((1, 12, 14, 13), 'red', x='6555554444433')         # a red band
    p.fill((1, 13, 14, 14), 'steel', x='5444433333322')
    p.ink((0, 14, 16, 15), 'rubber', x='76*54')
    p.ink((0, 15, 16, 16), 'rubber', x='54*32')
    for y in range(8, 14):      # the lever
        if p.bits[y, 15]:
            p.px[y, 15] = p.c('hot', 5)
            if p.bits[y, 14]:
                p.px[y, 14] = p.c('steel', 3)


def f29(p, n):                  # an axe that turns
    blade = inside(p)
    for x, y in on(p):
        # the handle is 2 or 3 pixels wide in each line, along a diagonal
        d = x + y if n in (0, 2) else x - y
        mid = {0: 17, 1: 0, 2: 17, 3: -1}[n]
        if abs(d - mid) <= 1:
            low = d > mid if n in (0, 2) else d < mid
            p.px[y, x] = p.c('wood', 3 if low else 6 if d == mid else 7)
        else:
            p.px[y, x] = p.c('steel', 7)
    for x, y in blade:
        p.px[y, x] = p.c('steel', 5 if (x + y) % 12 < 8 else 4)
    p.light(None, 0, -1)
    if n == 0 and p.bits[5, 15]:
        p.px[5, 15] = p.c('steel', 6)


def f33(p, n):                  # road signs
    p.ink(None, 'red', 5)
    p.light(None, 1, -1)
    for x, y in inside(p):
        p.px[y, x] = p.c('bone', 7 if y < 12 else 6)
    deep = range(6, 12)
    for y in deep:              # figures
        for a, b in runs(p, y):
            for x in range(a, b):
                edge = runs(p, y)[0][0] == a or runs(p, y)[-1][1] == b
                if not edge:
                    p.px[y, x] = p.c('rubber', 1)
    if n == 1:
        p.ink((5, 9, 11, 11), 'rubber', 1)


def f37(p, n):                  # skull and crossbones
    for x, y in inside(p):
        p.px[y, x] = p.c('bone', 6)
    p.ink(None, 'bone', 3)
    for x, y in inside(p):
        if y < 12 and x + y < 13:
            p.px[y, x] = p.c('bone', 7)
        elif y < 12 and x > 10:
            p.px[y, x] = p.c('bone', 5)
    p.light(None, 1, -1)
    for y in range(6, 9):       # eyes and nose
        for a, b in runs(p, y):
            for x in range(a, b):
                if 4 < x < 11 and p.bits[y, x]:
                    p.px[y, x] = p.c('hot', 3) if (x, y) in ((5, 7), (10, 7)) else p.c('rubber', 1)
    p.fill((7, 8, 9, 9), 'rubber', 1)
    p.ink((6, 11, 10, 12), 'rubber', 1)
    if n in (1, 3):
        p.ink((7, 12, 9, 13), 'rubber', 1)


def f41(p, n):                  # a flying saucer
    for x, y in inside(p, (0, 0, 16, 8)):
        p.px[y, x] = p.c('lime', 6 if x < 8 else 4)
    p.fill((5, 5, 11, 8), 'lime', x='675443')
    for x, y in on(p, (5, 6, 11, 7)):
        p.px[y, x] = p.c('lime', 1)
    p.ink((0, 2, 16, 4), 'hot', 5)
    p.dots('hot', 7, (7, 2))
    p.cone((0, 4, 16, 5), 'steel', '467765543')
    p.ink((4, 5, 5, 8), 'steel', 6)
    p.ink((11, 5, 12, 8), 'steel', 4)
    if n == 2:                  # the lamp swings over
        p.ink((8, 2, 14, 3), 'hot', x='677655')
    p.cone((0, 8, 16, 13), 'steel', '456766554433')
    p.fill((2, 9, 14, 10), 'steel', x='345555443332')
    p.fill((1, 10, 15, 11), 'blue', 1)
    p.ink((1, 10, 15, 11), 'glow', 6)
    p.ink((0, 10, 1, 12), 'steel', 6)
    p.ink((15, 10, 16, 12), 'steel', 3)
    p.cone((0, 12, 16, 15), 'steel', '3455443322')
    p.cone((0, 14, 16, 15), 'orange', '4676543')


def f45(p, n):                  # the wheel of a valve
    p.ink(None, 'steel', 6)
    for x, y in on(p):
        d = (x - 7.5) ** 2 + (y - 8.5) ** 2
        if d > 6.2 ** 2:
            t = (x - 7.5) + (y - 8.5)
            p.px[y, x] = p.c('orange', 7 if t < -8 else 6 if t < -3 else 5 if t < 3 else 4 if t < 8 else 3)
        elif d < 2.7:
            p.px[y, x] = p.c('gold', 7 if x + y < 16 else 5)
        else:
            p.px[y, x] = p.c('steel', 7 if (x < 8) != (y < 8) and y < 8 or x + y < 14 else 5)


def f49(p, n):                  # a clock
    face = on(p) + inside(p)
    for x, y in face:
        d = ((x - 7.5) ** 2 + (y - 8.5) ** 2) ** .5
        t = (x - 7.5) + (y - 8.5)
        if d > 6.4:
            p.px[y, x] = p.c('gold', 7 if t < -6 else 6 if t < 0 else 4 if t < 7 else 3)
        else:
            p.px[y, x] = p.c('bone', 7 if t < 4 else 6)
    p.dots('rust', 3, (7, 3), (8, 3), (2, 8), (13, 8), (7, 14), (8, 14), (2, 9), (13, 9))
    for y in range(2, 16):      # hands
        for x in range(1, 15):
            if not p.bits[y, x] and p.px[y, x] != CLEAR:
                p.px[y, x] = p.c('blue', 1)
    p.dots('red', 5, (8, 9))


def f53(p, n):                  # a ghost
    p.cone((0, 0, 16, 17), 'aqua', '5677665554443')
    p.light((0, 0, 16, 8), 1, 0)
    p.ink((2, 14, 14, 15), 'aqua', x='56655544433')
    p.shift((0, 15, 16, 17), -1)
    for a, b in ((3, 8), (8, 13)):                            # eyes, with a point of light
        eye = [(x, y) for y in range(7, 10) for x in range(a, b) if not p.bits[y, x]]
        for x, y in eye:
            p.px[y, x] = p.c('blue', 1)
        p.px[eye[0][1], eye[0][0]] = p.c('bone', 7)


def f57(p, n):                  # a dish aerial that turns
    if n == 1:
        for x, y in on(p, (0, 1, 16, 15)) + inside(p, (0, 1, 16, 16)):
            d = ((x - 7.5) ** 2 + (y - 8.5) ** 2) ** .5
            t = (x - 7.5) + (y - 8.5)
            p.px[y, x] = p.c('frost', 7 if t < -8 else 5 if d > 6 and t < 4 else 4 if d > 6 else
                             3 if t < -4 else 4 if t < 2 else 5 if t < 6 else 6)
        for x, y in inside(p, (0, 1, 16, 16)):
            if (x - 7.5) ** 2 + (y - 8.5) ** 2 > 22:
                p.px[y, x] = p.c('frost', 1)
        p.glint((4, 5, 12, 13), 'frost', 1)
        p.fill((7, 8, 9, 9), 'hot', x='64')
    elif n == 3:
        ball(p, on(p, (0, 1, 16, 15)) + inside(p, (0, 1, 16, 15)), 'frost', 7.5, 8, 8, '7766554433')
        p.glint((1, 2, 8, 9), 'frost', 7)
    else:
        for y in range(1, 15):
            for a, b in runs(p, y):
                if b - a > 3 or (y < 3):
                    for x, s in zip(range(a, b), ('355443' if n == 0 else '766543')):
                        p.px[y, x] = p.c('frost', s)
                else:
                    for x in range(a, b):
                        p.px[y, x] = p.c('hot', 5) if y < 12 else p.c('steel', 4)
        p.ink((0, 5, 6, 12) if n == 0 else (10, 5, 16, 12), 'hot', 5)
    stand = [(x, y) for x, y in on(p, (0, 13, 16, 17)) if p.px[y, x] == CLEAR or y > 14 or (n in (0, 2) and (x < 4 or x > 11))]
    for x, y in stand:
        p.px[y, x] = p.c('steel', 5 if x < 8 else 3)
    base = 16 if n in (0, 2) else 17
    p.ink((0, base, 16, base + 1), 'steel', x='76*543')
    p.ink((0, 16, 16, 17), 'steel', x='65*43')


def f61(p, n):                  # a bomb with a fuse
    if n == 3:                  # it goes off
        for x, y in on(p):
            d = ((x - 7.5) ** 2 + (y - 11) ** 2) ** .5
            p.px[y, x] = p.c(*(('glow', 7) if d < 3 else ('glow', 5) if d < 5 else ('hot', 6) if d < 6.6 else ('hot', 3)))
        return
    top = next(y for y in range(5, 9) if len(runs(p, y)) == 1 and runs(p, y)[0][1] - runs(p, y)[0][0] == 6)
    body = [(x, y) for x, y in on(p) if y >= top]
    ball(p, body, 'tunic', 7.5, top + 5.5, 6.5, '7665544333')
    p.glint((5, top + 1, 11, top + 11), 'bone', 7)
    p.ink((6, top - 1, 10, top), 'gold', x='1654')
    p.ink((7, 3, 12, top - 1), 'wood', 6)
    p.ink((7, 4, 9, top), 'gold', x='64')
    if n == 0:                  # the spark
        p.ink((11, 2, 16, 4), 'glow', 6)
        p.ink((13, 2, 14, 4), 'hot', 6)
    elif n == 1:
        p.ink((9, 2, 12, 4), 'glow', 6)
        p.dots('hot', 6, (9, 2))
    else:
        p.dots('glow', 7, (8, 4))


def chip(p, n):                 # a circuit board, with gold pins at its edge
    p.ink(None, 'green', 5)
    for x, y in inside(p):
        p.px[y, x] = p.c('green', 2)
    for x, y in on(p):
        near = sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                   if 0 <= x + dx < 16 and p.px[y + dy, x + dx] == CLEAR)
        side = {0: x + y > 17, 1: y - x > 1, 2: x + y > 17, 3: y - x > 1}[n]
        if side and near > 2:
            p.px[y, x] = p.c('gold', 6)
    p.light(None, 1, 0)


def f73(p, n):                  # an onion; its last frame is the circuit board
    if n == 3:
        return chip(p, 0)
    body = on(p, (0, 11, 16, 20)) + inside(p, (0, 11, 16, 20))
    ball(p, body, 'rust', 7.5, 15, 6 if n != 1 else 5, '7766554432')
    p.glint((0, 12, 8, 16), 'rust', 7)
    c = 7.5
    for x, y in body:           # the lines of the skin meet at the top and the foot
        w = 1 - ((y - 15) / 5.0) ** 2
        for k in (-.45, .4):
            if w > .1 and int(c + k * 11 * w ** .5) == x and p.px[y, x] % 8 > 2:
                p.move(x, y, -1)
    p.ink((0, 7, 16, 10), 'lime', 5)
    p.dots('lime', 7, (7, 7), (6, 8))
    p.ink((10, 12, 16, 13), 'rust', 4)
    p.ink((6, 11, 10, 12), 'lime', x='4532')
    p.ink((6, 19, 10, 20), 'cream', 3)


def f77(p, n):                  # a circuit board that turns, and a floppy disk
    if n < 3:
        return chip(p, (1, 2, 3)[n])
    p.fill((0, 4, 16, 20), 'tunic', 3)
    p.fill((0, 4, 16, 5), 'tunic', 6)
    p.fill((0, 5, 1, 20), 'tunic', 5)
    p.fill((0, 19, 16, 20), 'tunic', 2)
    p.fill((15, 5, 16, 20), 'tunic', 2)
    p.gap((1, 5, 6, 7), 'cream', 7)                           # label and notch
    p.gap((13, 5, 15, 6), 'rubber', 0)
    p.fill((5, 9, 11, 15), 'tunic', 5)                        # hub
    p.fill((6, 9, 10, 10), 'frost', 6)
    p.fill((5, 10, 6, 14), 'frost', 6)
    p.fill((10, 10, 11, 14), 'frost', 3)
    p.fill((6, 14, 10, 15), 'frost', 3)
    p.gap((5, 9, 11, 15), 'rubber', 0)
    p.fill((7, 16, 9, 19), 'rust', x='53')                    # the opening for the head


def main():
    for i in json.load(open(os.path.join(ROOT, 'gfx', 'pictures.json')))['pictures']:
        group, name = i['id'].split('/')
        if group != 'sprites':
            continue
        first, out = int(name[1:]), []
        for n in range(4):
            p = Canvas(frame(first + n), S)
            globals()[name](p, n)
            out.append(p.px)
        write(i['id'], np.concatenate(out), SPRITE)


if __name__ == '__main__':
    main()
