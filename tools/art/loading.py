#!/usr/bin/env python3
"""Paints the loading screen, art/packed/loading.png, in the palette `title`.

The light is a spot from the upper left, on the fireman. The boxes here say
only where each thing is; its shape comes from the original's pixels.
"""
import numpy as np

from canvas import Canvas, stretch
from files import write
from original import data, unpack
from palette import TITLE, T

# The original's ink colours, for everything that no part below paints again.
INK = {0: 'grey', 1: 'blue', 2: 'red', 3: 'pink', 4: 'lime', 5: 'aqua', 6: 'gold', 7: 'bone'}


def spread(m, n=1):
    """The mask and its neighbours, n pixels wide."""
    for _ in range(n):
        q = np.pad(m, 1)
        m = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:] \
            | q[:-2, :-2] | q[:-2, 2:] | q[2:, :-2] | q[2:, 2:]
    return m


def filled(bits, box, close=1):
    """The set pixels of a box and what they enclose. Holes in the outline of
    up to 2 x close pixels do not let the outside in."""
    x0, y0, x1, y1 = box
    m = np.zeros((y1 - y0 + 8, x1 - x0 + 8), bool)
    m[4:-4, 4:-4] = bits[y0:y1, x0:x1]
    wall, out, todo = spread(m, close), np.zeros(m.shape, bool), [(0, 0)]
    while todo:
        x, y = todo.pop()
        if 0 <= x < m.shape[1] and 0 <= y < m.shape[0] and not out[y, x] and not wall[y, x]:
            out[y, x] = True
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    full = np.zeros(bits.shape, bool)
    full[y0:y1, x0:x1] = (~spread(out, close) | m)[4:-4, 4:-4]
    return full


def points(m):
    return [(int(x), int(y)) for y, x in zip(*np.nonzero(m))]


def blobs(bits, box):
    """The groups of set pixels in a box."""
    x0, y0, x1, y1 = box
    left = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if bits[y, x]}
    while left:
        todo, group = [left.pop()], []
        while todo:
            x, y = todo.pop()
            group.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (x + dx, y + dy) in left:
                        left.remove((x + dx, y + dy))
                        todo.append((x + dx, y + dy))
        yield group


def ball(p, where, ramp, cx, cy, rx, ry, tones):
    for x, y in where:
        d = (((x - cx) / rx + .36) ** 2 + ((y - cy) / ry + .42) ** 2) ** .5 / 1.52
        p.px[y, x] = p.c(ramp, tones[min(len(tones) - 1, int(d * len(tones)))])


def span(p, box, y):
    on = np.nonzero(p.bits[y, box[0]:box[2]])[0]
    return (box[0] + int(on[0]), box[0] + int(on[-1]) + 1) if len(on) else None


def solid(p, box):
    """The set pixels of a box, and what is between them in each line."""
    m = np.zeros(p.bits.shape, bool)
    for y in range(box[1], box[3]):
        s = span(p, box, y)
        if s:
            m[y, s[0]:s[1]] = True
    return m


def background(p):
    """The dark stage, the pool of light on the wall, and on the floor."""
    p.fill(None, 'grey', 0)
    for y in range(8, 168):
        for x in range(8, 248):
            d = ((x - 136) ** 2 + ((y - 92) * 1.05) ** 2) ** .5
            p.px[y, x] = p.c('glass', 1) if d < 64 else p.c('glass', 0) if d < 90 else p.c('grey', 0)
            f = ((x - 136) / 66) ** 2 + ((y - 164) / 13) ** 2
            if f < 1:
                p.px[y, x] = p.c('blue', 4 if f < .3 else 3 if f < .62 else 2)


def border(p):
    for y in range(176):
        for x in range(256):
            d = min(x, 255 - x, y, 175 - y)
            if d < 8:
                lit = min(x, y) == d
                p.px[y, x] = p.c('blue', (7, 0, 6, 0, 5, 0, 4, 0)[d] - (0 if lit else 2)) if p.bits[y, x] else p.c('blue', 0)


def stool(p):
    """The leg of a stool, as large as a tower for the small fireman."""
    for y, s in zip(range(40, 49), '776554322'):              # cushion
        p.ink((8, y, 48, y + 1), 'pink', int(s))
    p.shift((43, 40, 48, 48), -1, 'ink', 1)
    p.ink((10, 42, 30, 43), 'pink', 7)
    for y, s in zip(range(49, 64), '766555544443321'):        # seat
        p.ink((8, y, 48, y + 1), 'red', int(s))
    p.shift((44, 49, 48, 64), -1, 'ink', 1)
    for x, y, n in ((8, 53, 14), (26, 55, 16), (12, 58, 20), (34, 59, 9), (8, 61, 11)):
        p.shift((x, y, x + n, y + 1), -1, 'ink')
    leg = (24, 65, 47, 168)
    before = 0
    for y in range(65, 168):
        s = span(p, leg, y)
        for x, t in zip(range(*s), stretch('34566776655544433322', s[1] - s[0])):
            p.px[y, x] = p.c('red', t)
        if before and before - (s[1] - s[0]) > 1:             # a step in the turned wood
            for k, by in ((-3, -1), (-2, 1), (-1, -2), (0, -2), (1, -1)):
                p.shift((s[0] - 2, y + k, s[1] + 2, y + k + 1), by, 'ink', 1)
        before = s[1] - s[0]
    p.shift((24, 65, 48, 67), -3, 'ink', 1)
    p.shift((24, 67, 48, 69), -1, 'ink', 1)
    for x, y, n in ((30, 90, 18), (38, 98, 12), (34, 124, 20), (40, 136, 9), (32, 152, 12), (37, 70, 10)):
        for k in range(n):
            if p.bits[y + k, x]:
                p.move(x, y + k, -1, 1)
    for y, s in zip(range(112, 128), '7665555444433321'):     # the rung
        p.ink((8, y, 26, y + 1), 'red', int(s))
    p.shift((22, 112, 26, 128), -1, 'ink', 1)


def ghost(p, colour):
    where = solid(p, (47, 83, 80, 151))
    for y in range(83, 95):                                   # the dust touches its head
        end = next(x for x in range(50, 90) if not p.bits[y, x])
        where[y, end:] = False
    where[83:91, 72:] &= np.arange(72, 256) < 74
    for y in range(144, 151):
        where[y] &= p.bits[y]
    for x, y in points(where):
        a, b = span(p, (47, 83, 80, 151), y)
        if y > 143:
            a, b = 47, 80
        b = min(b, 74) if y < 91 else b
        t = stretch('5677776666555554444333', b - a)[x - a]
        up = 1 if y < 87 else 0
        p.px[y, x] = p.c('aqua', min(7, max(1, t + up - (1 if y > 143 else 0))))
    for x, y0, by in ((57, 122, -1), (58, 126, 1), (67, 118, -1), (68, 124, 1), (74, 130, -1)):   # folds
        for y in range(y0, 144):
            p.move(x, y, by, 1)
    for y in range(80, 120):                                  # the eyes are cells with white paper
        for x in range(48, 80):
            a = colour[y // 8 * 32 + x // 8]
            if a >> 3 & 7 == 7:
                if not p.bits[y, x]:
                    p.px[y, x] = p.c('bone', 7)
                elif a & 7 == 0:
                    p.px[y, x] = p.c('blue', 1)
    for x in (48, 64):
        whites = [(i, j) for j in range(88, 116) for i in range(x, x + 9) if p.px[j, i] == p.c('bone', 7)]
        low, high = min(j for _, j in whites), max(j for _, j in whites)
        for i, j in whites:
            if j < low + 2:
                p.px[j, i] = p.c('frost', 4)
            elif j > high - 1 or p.px[j, i + 1] // 8 == T['aqua'] // 8:
                p.px[j, i] = p.c('frost', 5)
        pupil = [(i, j) for j in range(88, 116) for i in range(x, x + 9) if p.px[j, i] == p.c('blue', 1)]
        px, py = min(i for i, _ in pupil), min(j for _, j in pupil)
        for i, j in pupil:
            if j > py + 7:
                p.px[j, i] = p.c('blue', 3)
        p.fill((px + 1, py + 2, px + 3, py + 5), 'bone', 7)


def saucer(p):
    box = (80, 114, 100, 140)
    for x, y in points(solid(p, box)):
        a, b = span(p, box, y)
        t = stretch('5665544433', b - a)[x - a]
        base = 1 if y in (118, 119, 126, 127, 128) else 0
        p.px[y, x] = p.c('pink', max(1, t + base)) if p.bits[y, x] else p.c('violet', 0)
    for y in (136, 137, 138):
        p.shift((80, y, 100, y + 1), 135 - y, 'ink', 1)
    for x, y in ((80, 120), (83, 119)):
        p.ink((x, y, x + 1, y + 1), 'pink', 7)
    for group in blobs(p.bits, box):                          # a lamp in each window
        if len(group) == 1:
            p.px[group[0][1], group[0][0]] = p.c('glow', 6)


def key(p):
    for x, y in points(p.bits[:165, :112]):
        if x > 88 and y > 142 and not (x > 107):
            t = x + y
            p.px[y, x] = p.c('gold', 7 if not p.bits[y - 1, x] and not p.bits[y, x - 1] else
                             6 if not p.bits[y, x - 1] or not p.bits[y - 1, x] else
                             3 if not p.bits[y + 1, x] or not p.bits[y, x + 1] else 5)


def signs(p):
    """The question mark and the exclamation marks."""
    for box in ((86, 78, 106, 110), (165, 78, 179, 106)):
        x0, y0, x1, y1 = box
        for y in range(y0, y1):
            for x in range(x0, x1):
                if not p.bits[y, x] or (x > 103 and x < 110 and y < 76):
                    continue
                up, left = not p.bits[y - 1, x], not p.bits[y, x - 1]
                down, right = not p.bits[y + 1, x], not p.bits[y, x + 1]
                ramp = 'glow'
                p.px[y, x] = p.c(ramp, 7 if up or left else 3 if down or right else 5)


def globe(p):
    box = (160, 8, 217, 62)
    where = [(x, y) for y in range(8, 62) for x in range(160, 217)
             if ((x - 188.5) / 27) ** 2 + ((y - 34.8) / 26.8) ** 2 <= 1.0 or (p.bits[y, x] and x > 163)]
    where = [(x, y) for x, y in where if span(p, box, y) and x < span(p, (170, 8, 217, 62), y)[1]
             and ((x - 188.5) / 28.5) ** 2 + ((y - 34.8) / 28) ** 2 <= 1.0]
    ball(p, where, 'green', 188.5, 35, 27, 27, '66555544443332221')
    for x, y in where:
        # light from below on the dark edge
        d = ((x - 188.5) / 27) ** 2 + ((y - 35) / 27) ** 2
        if d > .84 and x + y > 238:
            p.px[y, x] = p.c('green', 3)
        # the shine, near the lit edge, and a bright spot
        if not p.bits[y, x] and x < 186 and y < 44:
            p.px[y, x] = p.c('green', 7)
        if ((x - 180) / 5.5) ** 2 + ((y - 22) / 3.8) ** 2 < 1:
            p.px[y, x] = p.c('green', 7)


def hand(p):
    m = filled(p.bits, (179, 69, 209, 103), 1)
    for x, y in points(m):
        if p.bits[y, x]:
            edge = not m[y - 1, x] or not m[y, x - 1]
            p.px[y, x] = p.c('skin', 7 if edge else 4 if not m[y + 1, x] or not m[y, x + 1] else 2)
        else:
            t = (x - 180) + (y - 70)
            p.px[y, x] = p.c('skin', 6 if t < 18 else 5 if (x - 180) - (y - 70) * .4 < 14 else 4)
    # the cuff goes down to the right; bands across it make it round
    cuff = (190, 93, 214, 116)
    c = solid(p, cuff)
    for x, y in points(c):
        if y < 100 and x < 200 and not p.bits[y, x]:
            continue
        if y < 101 and x + y < 294 and m[y, x] and not (p.bits[y, x] and p.bits[y, x + 1]):
            continue
        if y > 103 and x > 197 and not p.bits[y, 197:x + 1].all():
            continue                                          # dust beside it
        k = (y - 93) - (x - 208) * -.55
        p.px[y, x] = p.c('frost', 7 if k < 4.5 else 6 if k < 9 else 5 if k < 12.5 else 4 if k < 15.5 else 3)
        if not p.bits[y, x]:
            p.px[y, x] = p.c('blue', 2)
    for x, y in points(c):
        if p.bits[y, x] and p.bits[y, x - 1:x + 2].sum() == 1 and x < 196 and y > 103:
            p.px[y, x] = p.c('gold', 6)                       # the button


def door(p):
    """A door of red planks, with a brass hinge."""
    for y in range(8, 119):
        x = 216
        while x < 248:
            if not p.bits[y, x]:
                p.px[y, x] = p.c('red', 0)
                x += 1
                continue
            a = x
            while x < 248 and p.bits[y, x]:
                x += 1
            for i in range(a, x):
                s = 6 if i == a and x - a > 2 else 3 if i == x - 1 else 4 if i - a > (x - a) * .55 else 5
                p.px[y, i] = p.c('red', s)
    for x, y, n in ((218, 12, 26), (218, 60, 40), (223, 30, 34), (225, 74, 30), (230, 14, 30), (231, 50, 20), (235, 22, 30),
                    (238, 60, 38), (239, 12, 20), (243, 34, 44), (217, 44, 10), (224, 9, 12), (236, 110, 8), (242, 90, 14)):
        for j in range(y, y + n):
            if p.bits[j, x]:
                p.move(x, j, -1, 1)
    for x, y in ((219, 50), (225, 22), (238, 48), (243, 82), (224, 112)):     # knots
        p.fill((x - 1, y, x + 1, y + 3), 'red', y='232', where='ink')
    p.fill((228, 76, 237, 109), 'gold', 0)
    for y in range(76, 109):
        for x, t in zip(range(229, 236), '4677543'):
            if p.bits[y, x]:
                up, down = not p.bits[y - 1, x], not p.bits[y + 1, x]
                p.px[y, x] = p.c('gold', int(t) + (0 if not down else -2) if not up else min(7, int(t) + 1))
    p.shift((216, 116, 248, 119), -1, 'ink', 1)


def lamp(p):
    """The spotlight: a ribbed drum, and a red foot with a row of bulbs."""
    box = (190, 120, 236, 144)
    for y in range(120, 144):
        s = span(p, box, y)
        for x in range(*s):
            t = (x - s[0]) / (s[1] - s[0])
            if p.bits[y, x]:
                k = 5 if t < .12 else 6 if t < .3 else 7 if t < .42 else 6 if t < .55 else 5 if t < .72 else 4 if t < .9 else 3
                p.px[y, x] = p.c('blue', k)
            else:
                p.px[y, x] = p.c('blue', 1 if t < .15 or t > .7 else 3 if .3 < t < .5 else 2)
    p.ink((190, 120, 236, 121), 'steel', 6)
    p.ink((190, 143, 236, 144), 'steel', 5)
    for y in range(145, 151):
        for x in range(191, 234):
            edge = y in (145, 150)
            if p.bits[y, x]:
                p.px[y, x] = p.c('red', 6 if y == 145 else 2 if y == 150 else 4)
            else:
                p.px[y, x] = p.c('red', 0)
    for group in blobs(p.bits, (192, 147, 233, 149)):
        if len(group) <= 2 and all(not p.bits[146, x] for x, _ in group):
            for x, y in group:
                p.px[y, x] = p.c('glow', 7 if y == 147 else 5)
                for i in (x - 1, x + 1):
                    if not p.bits[y, i]:
                        p.px[y, i] = p.c('orange', 2)


def words(p, box, tones, shadow=None):
    """Letters with a colour for each line. tones: (ramp, steps), from the top."""
    x0, y0, x1, y1 = box
    lines = [(r, int(c)) for r, t in tones for c in t]
    on = p.bits[y0:y1, x0:x1].copy()
    for x, y in points(on):
        if shadow is not None and y + 1 < on.shape[0] + 1 and not p.bits[y0 + y + 1, x0 + x + 1]:
            p.px[y0 + y + 1, x0 + x + 1] = shadow
    for x, y in points(on):
        r, s = lines[min(y, len(lines) - 1)]
        p.px[y0 + y, x0 + x] = p.c(r, s)


def helmet(p):
    box = (103, 32, 169, 80)
    m = solid(p, box)
    m[:64, :115] = False
    m[:64, 158:] = False
    for y in range(32, 41):
        for x in range(103, 169):
            if m[y, x] and not (132 <= x < 140) and y < 38:
                m[y, x] = False
        if y > 37:                                            # single dots of the dust are not the helmet
            m[y, :114] = m[y, 159:] = False
    for x, y in points(p.bits & m):
        if p.bits[y - 1:y + 2, x - 1:x + 2].sum() == 1 and not 129 < x < 144:
            m[y, x] = False
    for y in range(38, 64):
        row = [x for x in range(112, 160) if m[y, x] and p.bits[y, x] and (p.bits[y, x - 1] or p.bits[y, x + 1])]
        m[y, :min(row)] = False
        m[y, max(row) + 1:] = False
    crown = [(x, y) for x, y in points(m) if y < 64]
    ball(p, [(x, y) for x, y in crown if y > 37], 'helmet', 136, 62, 24, 26, '7766655554444332')
    ball(p, [(x, y) for x, y in crown if y < 41 and 131 < x < 141 and p.bits[y, x]], 'helmet', 136, 37, 5, 6, '77665543')
    for x, y in points(m):
        if y >= 64:
            a, b = span(p, box, y)
            t = stretch('45667766555554444333', b - a)[x - a]
            line = [k for k in range(70, y) if not p.bits[k, x] and p.bits[y, x]]
            p.px[y, x] = p.c('helmet', t if y < 70 or not line else max(1, t - 2))
            if line and not p.bits[y - 1, x]:
                p.px[y, x] = p.c('helmet', min(7, t + 1))
    for x, y in points(m & ~p.bits):                          # the folds between crown, band and brim
        if y > 57 or (y > 37 and y < 44 and 130 < x < 142):
            p.px[y, x] = p.c('rust', 1)
    for x, y in points(m & p.bits):                           # and the lit edge under each fold
        if y > 58 and not p.bits[y - 1, x] and m[y - 1, x] and x < 150:
            p.px[y, x] = p.c('helmet', 7 if x < 140 else 5)
    for k, x0 in enumerate((123, 149)):                       # ridges of the crown
        for y in range(43, 60):
            x = int(x0 + (1 if k else -1) * (y - 43) ** 1.3 / 11)
            p.move(x, y, 1)
            p.move(x + 1, y, -1)
    # badge: a silver star on red, in a dark ring
    for y in range(51, 66):
        for x in range(129, 144):
            d = ((x - 136) ** 2 + (y - 58) ** 2) ** .5
            if d > 6.9:
                continue
            if d > 5.6:
                p.px[y, x] = p.c('steel', 6 if x + y < 191 else 4 if x + y < 198 else 2)
            elif p.bits[y, x]:
                p.px[y, x] = p.c('frost', 7 if x + y < 194 else 5)
            else:
                p.px[y, x] = p.c('red', 3 if x + y < 194 else 2)


def face(p):
    box = (112, 79, 160, 95)
    m = solid(p, box)
    m[79] &= False
    where = [(x, y) for x, y in points(m) if y < 95]
    ball(p, where, 'skin', 136, 80, 25, 17, '77776666555554443')
    for x, y in where:                                        # the shadow of the brim
        if y < 82:
            p.move(x, y, -2, 3)
    for x, y in where:
        if y > 90 and not m[y + 1, x]:
            p.move(x, y, -1, 2)
    for x0 in (120, 146):                                     # eyes and brows
        p.stamp(x0, 81, '.ssss. wbkkbw wbkwbw .wbbw.', s='skin3', w='bone7', b='blue5', k='blue0')
    for x in range(125, 128):
        p.px[80, x] = p.px[80, 271 - x] = p.c('mahog', 1)
    p.dots('mahog', 1, (123, 81), (124, 81), (122, 81), (147, 81), (148, 81), (149, 81), (121, 82), (150, 82))
    for y in range(83, 86):                                   # nose
        for x in range(133, 139):
            if not p.bits[y, x]:
                p.px[y, x] = p.c('skin', 3)
    p.dots('skin', 7, (135, 86), (134, 86), (135, 85))
    p.dots('skin', 2, (137, 86), (138, 86))
    for y in range(88, 94):                                   # mouth
        for x in range(130, 142):
            if not p.bits[y, x] and m[y, x]:
                p.px[y, x] = p.c('red', 0 if y < 91 else 1)
    p.fill((133, 93, 139, 94), 'skin', 3)
    for x0 in (118, 150):
        p.stamp(x0, 88, '.pp. pppp .pp.', p='red7')


def tunic(p):
    box = (100, 95, 170, 136)
    for y in range(95, 136):
        s = span(p, box, y)
        if not s:
            continue
        a, b = s
        if y < 106:
            b = min(b, 165)
        if y < 100:
            a = max(a, 109 if y > 97 else 112)
        on = [x for x in range(a, b) if p.bits[y, x]]
        left = [x for x in on if 114 <= x <= 121]
        right = [x for x in on if 150 <= x <= 154]
        cut0 = left[0] if left and y > 105 else 118 if y < 106 else 117
        cut1 = right[0] if right and y > 104 else 152
        if y > 128:
            a, b = max(a, 116), min(b, 154)
        for x in range(a, b):
            if x < cut0:
                t = 4 if x < 110 else 3 if x < 115 else 2
            elif x > cut1:
                t = 3 if x < 158 else 2 if x < 163 else 1
            else:
                u = x - cut0
                t = 4 if 4 < u < 11 else 3 if u < 21 else 2
            if t < 5 and y < 108 - (x - 104) // 4:
                t += 1
            if p.bits[y, x]:
                t = 7 if x < 118 and y < 112 else 6 if x < 136 else 5
            p.px[y, x] = p.c('tunic', t)
    # collar
    for y in range(92, 100):
        s = span(p, (117, 92, 154, 100), y)
        if y > 94 and s:
            for x in range(max(s[0], 121), min(s[1], 150)):
                p.px[y, x] = p.c('tunic', 6 if p.bits[y, x] else 2)
    for y in (94, 95):
        for x in range(121, 150):
            if p.bits[y, x]:
                p.px[y, x] = p.c('tunic', 6)
    # the opening of the coat, and folds
    for y in range(100, 128):
        p.px[y, 136] = p.c('tunic', 1)
        p.px[y, 137] = p.c('tunic', 5)
    for x, y0, y1 in ((121, 118, 127), (123, 122, 127), (150, 116, 127), (148, 121, 127), (158, 106, 116), (161, 110, 120)):
        for y in range(y0, y1):
            if not p.bits[y, x]:
                p.move(x, y, -1)
                p.move(x - 1, y, 1)
    # belt and buckle
    for y, t in zip(range(128, 132), '5321'):
        for x in range(117, 153):
            if not p.bits[y, x] or 130 < x < 141:
                p.px[y, x] = p.c('rubber', int(t))
    for y in range(127, 133):
        for x in range(130, 142):
            if p.bits[y, x]:
                p.px[y, x] = p.c('gold', 7 if x + y < 262 else 5 if x + y < 268 else 3)
    # brass buttons
    for group in blobs(p.bits, (121, 104, 151, 128)):
        if 6 < len(group) < 17:
            gx, gy = min(x for x, _ in group), min(y for _, y in group)
            for x, y in group:
                k = x - gx + y - gy
                p.px[y, x] = p.c('gold', 7 if k < 3 else 5 if k < 5 else 3)
                q = (x + 1, y + 1)
                if q not in group:
                    p.px[y + 1, x + 1] = p.c('tunic', 1)
    # the fist, with a silver ring at the cuff
    for y in range(109, 129):
        for x in range(100, 119):
            d = (((x - 109) / 9) ** 2 + ((y - 118.5) / 9.6) ** 2) ** .5
            if d < 1.02 and not (x > 115 and y > 110):
                if p.bits[y, x] and d > .72:
                    p.px[y, x] = p.c('frost', 7 if x + y < 224 else 5 if x + y < 232 else 3)
                elif d > .72:
                    p.px[y, x] = p.c('tunic', 3 if x < 108 else 2)
                elif p.bits[y, x]:
                    p.px[y, x] = p.c('skin', 6 if x < 109 else 5)
                else:
                    p.px[y, x] = p.c('skin', 3)


def legs(p):
    box = (115, 136, 155, 161)
    m = solid(p, box)
    for x, y in points(m):
        t = 6 if x < 120 else 5 if x < 128 else 4 if x < 137 else 6 if x < 142 else 5 if x < 149 else 4 if x < 152 else 3
        if y < 138:
            t -= 2
        p.px[y, x] = p.c('helmet', t if p.bits[y, x] else 1)
    for x, y in points(m & p.bits):                           # the cloth is light under each fold
        if y > 138 and not p.bits[y - 1, x] and x > 136:
            p.move(x, y, 1)
    # the boot in front shows its sole
    for y in range(144, 168):
        s = span(p, (120, 144, 136, 168), y)
        if not s:
            continue
        for x in range(120 if y < 160 else s[0], 136 if y < 160 else s[1]):
            sole = y > 147 and 121 < x < 134
            if p.bits[y, x]:
                p.px[y, x] = p.c('rubber', 7 if x < 124 else 6 if x < 131 else 5)
            else:
                p.px[y, x] = p.c('rubber', 1 if sole else 3 if x < 124 else 2)
    for x in range(122, 134):
        for y in (159, 160):
            if p.bits[y, x]:
                p.px[y, x] = p.c('steel', 6 if x < 128 else 4)
    toe = solid(p, (137, 160, 153, 168))
    for x, y in points(toe):
        t = 5 if x + y < 303 else 4 if x + y < 309 else 3 if x + y < 314 else 2
        p.px[y, x] = p.c('rubber', 7 if p.bits[y, x] and x < 146 else 5 if p.bits[y, x] else t)
    p.fill((140, 160, 150, 161), 'rubber', 1)
    p.dots('rubber', 7, (141, 162), (142, 162), (141, 163))


def main():
    p = Canvas(unpack('loading/pixels'), T)
    colour = data('loading/colours') + b'\0'
    background(p)
    for x, y in points(p.bits):                               # the dust and all that is not below
        a = colour[y // 8 * 32 + x // 8] & 7
        s = 6 if (x * 7 + y * 5) % 4 == 0 else 5 if (x + y) % 3 else 4
        p.px[y, x] = p.c(INK[a], s)
    border(p)
    words(p, (8, 8, 160, 24), (('pink', '77665554'), ('lime', '77665544')), p.c('grey', 0))
    words(p, (52, 24, 104, 40), (('aqua', '7777766655554433'),), p.c('grey', 0))
    stool(p)
    ghost(p, colour)
    saucer(p)
    key(p)
    signs(p)
    globe(p)
    hand(p)
    door(p)
    lamp(p)
    words(p, (176, 120, 192, 128), (('bone', '77765544'),))
    words(p, (232, 120, 248, 128), (('bone', '77765544'),))
    words(p, (183, 128, 191, 136), (('helmet', '77765544'),))
    words(p, (232, 128, 243, 136), (('helmet', '77765544'),))
    words(p, (176, 152, 185, 160), (('aqua', '77665544'),))
    words(p, (187, 152, 228, 160), (('pink', '77665544'),))
    words(p, (208, 160, 247, 168), (('lime', '77665544'),))
    words(p, (8, 162, 25, 168), (('bone', '776554'),))
    legs(p)
    tunic(p)
    face(p)
    helmet(p)
    write('packed/loading', p.px, TITLE)


if __name__ == '__main__':
    main()
