#!/usr/bin/env python3
"""Sheets to look at, in build/art/: the original beside the finished picture.

usage: sheets.py blocks [NAME ...] | rooms [N ...] | sprites | menu | font | packed
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from original import ITEMS, ROOT, bits, cells, data, tile, unpack
from palette import CLEAR, COMMON, SPRITE

OUT = os.path.join(ROOT, 'build', 'art')
BACK = (52, 52, 84)
ZX = [(0, 0, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 255, 255)]


def true(px, colours, clear=(0, 0, 0)):
    lut = np.array([[round(v * 255 / 7) for v in c] for c in colours], np.uint8)
    lut[CLEAR] = clear
    return lut[px]


def big(a, n):
    return Image.fromarray(np.repeat(np.repeat(np.asarray(a, np.uint8), n, 0), n, 1))


def pack(items, width, name):
    """Pastes images with labels in rows."""
    x = y = high = 0
    places = []
    for label, im in items:
        if x and x + im.width > width:
            x, y, high = 0, y + high + 18, 0
        places.append((x, y, label, im))
        x, high = x + im.width + 12, max(high, im.height)
    sheet = Image.new('RGB', (width, y + high + 18), BACK)
    d = ImageDraw.Draw(sheet)
    for x, y, label, im in places:
        d.text((x, y), label, (255, 255, 255))
        sheet.paste(im, (x, y + 13))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.png')
    sheet.save(path)
    print(path, sheet.size)


def blocks(names, scale=5):
    import tiles
    items = []
    for name in names or [b for b in tiles.BLOCKS if b not in tiles.UNUSED]:
        p = tiles.paint(name)
        old = np.zeros((p.h, p.w, 3), np.uint8)
        for row, x, _, ink in cells(name):
            cell = p.bits[row * 8:row * 8 + 8, x * 8:x * 8 + 8]
            old[row * 8:row * 8 + 8, x * 8:x * 8 + 8][cell] = ZX[ink & 7]
        new = true(p.px, COMMON)
        side = np.concatenate([old, np.full((p.h, 3, 3), 60, np.uint8), new], 1)
        items.append((name, big(side, scale)))
    pack(items, max(1500, max(i.width for _, i in items)), 'blocks' if not names else 'blocks-some')


class Tiles:
    """The finished tiles as the game takes them: sets and variants."""

    def __init__(self):
        import json
        import re
        from files import read
        self.sets = {n: read('tiles/' + n) for n in ('a', 'b', 'c', 'd', 'e', 'f', 'g', 'pole')}
        self.marker = read('tiles/marker') if os.path.exists(os.path.join(ROOT, 'art/tiles/marker.png')) else None
        text = open(os.path.join(ROOT, 'src/game/variants.h')).read()
        self.variants = {(int(a, 16), int(c)): read('tiles/x' + n)
                         for a, c, n in re.findall(r'\{ (0x\w+), (\d+), PIC_TILES_X(\d+) \}', text)}

    def cell(self, block, n, t):
        item = ITEMS['block/' + block]
        v = self.variants.get((int(item['address'], 16), n))
        return self.sets[item['tiles']][t * 8:t * 8 + 8] if v is None else v


def room(r, art):
    """Rows 8 to 23 of a room, original and finished, with the enemies."""
    it = ITEMS['room/%d' % r]
    new = np.full((192, 256), CLEAR, np.uint8)
    old = np.zeros((192, 256, 3), np.uint8)
    new[185], old[185] = 7, 255
    for step in it['draws']:
        if 'hole' in step:
            row, x = step['hole']
            new[row * 8:row * 8 + 8, x * 8:x * 8 + 24] = CLEAR
            old[row * 8:row * 8 + 8, x * 8:x * 8 + 24] = 0
            continue
        r0, x0 = step['at']
        set_ = ITEMS['block/' + step['block']]['tiles']
        for n, (row, x, t, ink) in enumerate(cells(step['block'])):
            at = np.s_[(r0 + row) * 8:(r0 + row) * 8 + 8, (x0 + x) * 8:(x0 + x) * 8 + 8]
            new[at] = art.cell(step['block'], n, t)
            old[at] = 0
            old[at][np.array(tile(set_, t), bool)] = ZX[ink & 7]
    first = int(ITEMS['objects/all']['address'], 16)
    objects = data('objects/all')[int(it['objects'], 16) - first:][:15]
    for n in range(0, 15, 3):
        if objects[n]:
            x, y = objects[n + 1] // 8 * 8, objects[n + 2] + 2
            shape = np.array(bits(data('objects/marker')), bool)[::-1]
            old[y:y + 7, x:x + 8] = np.where(shape[..., None], 255, 0)
            new[y:y + 7, x:x + 8] = art.marker[::-1] if art.marker is not None else np.where(shape, 7, CLEAR)
    out = true(new, COMMON)
    first = int(ITEMS['enemies/all']['address'], 16)
    enemies = data('enemies/all')[int(it['enemies'], 16) - first:][:18]
    for e in (enemies[:9], enemies[9:]):
        if e[0] or e[1]:
            put(out, sprite(e[8])[:24], e[0], e[1])
            shape = np.array(frames(e[8])[:24], bool)
            put(old, np.where(shape, 1, CLEAR), e[0], e[1], [(0, 0, 0), tuple(v // 36 for v in ZX[e[4] & 7])] + [(0, 0, 0)] * 254)
    return old[64:], out[64:]


def put(rgb, px, x, y, colours=SPRITE):
    for j in range(px.shape[0]):
        for i in range(px.shape[1]):
            if px[j, i] != CLEAR and y + j < 192 and x + i < 256:
                rgb[y + j, x + i] = [round(v * 255 / 7) for v in colours[px[j, i]]]


def frames(first):
    """Four frames. The original has 8 bits for 3 x frame, so from 86 up a
    frame starts 8 rows before the end of another one."""
    raw = data('sprites/all')
    at = first * 3 % 256 * 16
    return bits(raw[at:at + 192], 2)


def sprite(first):
    if first > 85:
        n, row = divmod(first * 3 % 256 * 8, 24)
        run = np.concatenate([sprite(1 + (n + k - 1) // 4 * 4)[(n + k - 1) % 4 * 24:][:24] for k in range(5)])
        return run[row:row + 96]
    path = os.path.join(ROOT, 'art', 'sprites', 'f%d.png' % first)
    if os.path.exists(path):
        return np.array(Image.open(path))
    return np.where(np.array(frames(first), bool), 7, CLEAR)


def rooms(which, scale=2):
    art = Tiles()
    if which:
        pack([('room %d' % r, big(np.concatenate(room(r, art), 0), 4)) for r in which], 2100, 'rooms-some')
    else:
        pack([('room %d' % r, big(room(r, art)[1], scale)) for r in range(1, 43)], 3 * (256 * scale + 12), 'rooms')


def sprites(which):
    firsts = which or [int(i['id'][9:]) for i in __import__('json').load(open(ROOT + '/gfx/pictures.json'))['pictures']
                       if i['id'].startswith('sprites/')]
    items = []
    for f in firsts:
        px, rows = sprite(f), []
        old = np.repeat(np.where(np.array(frames(f), bool)[..., None], 255, 0), 3, 2).astype(np.uint8)
        new = true(px, SPRITE)
        line = [np.concatenate([a[24 * n:24 * n + 24], np.full((24, 2, 3), 60, np.uint8)], 1) for a in (old, new) for n in range(4)]
        items.append(('f%d' % f, big(np.concatenate(line, 1), 6)))
    pack(items, 1750, 'sprites')


def beside(name, old, colours):
    from files import read
    new = true(read(name), colours)
    return np.concatenate([old, np.full((4, old.shape[1], 3), 90, np.uint8), new], 0)


def attributes(grid, colour):
    old = np.zeros((len(grid), len(grid[0]), 3), np.uint8)
    for y, line in enumerate(grid):
        for x, bit in enumerate(line):
            a = colour[y // 8 * 32 + x // 8]
            old[y, x] = ZX[a & 7 if bit else a >> 3 & 7]
    return old


def menu(rest):
    raw = data('menu/pixels')
    grid = [[raw[((y & 7) << 8 | (y & 56) << 2) + x // 8] >> (7 - x % 8) & 1 for x in range(256)] for y in range(64)]
    from files import read
    logo = np.array(bits(data('tiles/logo'))) * 7
    both = np.concatenate([np.concatenate([a[8 * (3 * r + c):8 * (3 * r + c) + 8] for c in range(3)], 1)
                           for a in (logo, read('tiles/logo')) for r in range(3)], 0)
    a = read('tiles/a')
    arrows = np.concatenate([np.concatenate([a[8 * n:8 * n + 8] for n in line], 1) for line in ((47, 48, 51, 52), (49, 50, 53, 54))], 0)
    pack([('menu', big(beside('menu/title', attributes(grid, data('menu/colours')), COMMON), 6)),
          ('panel', big(beside('packed/panel', attributes(unpack('panel/pixels'), data('panel/colours')), COMMON), 6)),
          ('logo', big(true(both, COMMON), 10)), ('arrows', big(true(arrows, COMMON), 10)),
          ('marker', big(true(read('tiles/marker')[::-1], COMMON), 20))], 1550, 'menu')


def font(rest):
    from files import read
    f = read('tiles/font')
    line = [np.concatenate([f[8 * n:8 * n + 8] for n in range(k, k + 31)], 1) for k in (0, 31, 62)]
    white = true(np.concatenate(line, 0), COMMON)
    text = [white]
    from palette import C
    for name in ('YELLOW', 'RED', 'GREEN', 'CYAN', 'BLUE', 'MAGENTA'):
        g = np.concatenate([line[1], ], 0)
        text.append(true(np.where(g == CLEAR, CLEAR, g - C['WHITE'] + C[name]).astype(np.uint8), COMMON))
    pack([('font', big(np.concatenate(text, 0), 6))], 1500, 'font')


def packed(rest):
    from files import read
    from palette import TITLE
    raw = attributes(unpack('loading/pixels'), data('loading/colours') + b'\0')
    pack([('loading', big(raw, 4)), ('', big(true(read('packed/loading'), TITLE), 6))], 1540, 'loading')


if __name__ == '__main__':
    what, rest = sys.argv[1], sys.argv[2:]
    if what in ('rooms', 'sprites'):
        rest = [int(r) for r in rest]
    globals()[what](rest)
