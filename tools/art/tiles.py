#!/usr/bin/env python3
"""Paints the blocks of the rooms and cuts them into tiles.

It writes art/tiles/*.png, src/game/variants.h and tools/art/variants.json. A
tile that has one picture everywhere is in its set. Where a cell of a block
needs another one, the cell gets a variant, tiles/xNN. variants.json is the
list of variants for tools/map/pictures.py.
"""
import json
import os
from collections import Counter

import numpy as np

import engine
import furniture
from canvas import Canvas
from files import write
from original import COUNTS, ITEMS, ROOT, bits, cells, data, tile
from palette import CLEAR, COMMON, C

BLOCKS = [i[6:] for i in ITEMS if ITEMS[i]['kind'] == 'block']
UNUSED = ('ee29', 'ee33', 'eeea')       # no room draws them


def paint(name):
    """The canvas of a block, and which of its cells it has."""
    list_ = cells(name)
    set_ = ITEMS['block/' + name]['tiles']
    h, w = max(c[0] for c in list_) + 1, max(c[1] for c in list_) + 1
    ground = np.zeros((h * 8, w * 8), dtype=bool)
    for row, x, n, _ in list_:
        ground[row * 8:row * 8 + 8, x * 8:x * 8 + 8] = tile(set_, n)
    p = Canvas(ground, C)
    getattr(engine if name == 'eec9' else furniture, name)(p)
    return p


def arrow(px):
    """The arrows of the panel, 2 x 2 tiles of set a from 47 and from 51."""
    for first in (47, 51):
        c = Canvas([sum(rows, []) for n in (first, first + 2) for rows in zip(tile('a', n), tile('a', n + 1))], C)
        for y in range(16):
            on = np.nonzero(c.bits[y])[0]
            if len(on):
                c.fill((on[0], y, on[-1] + 1, y + 1), 'teal', 4 if y < 8 else 3)
        c.ink(None, 'teal', 6)
        c.ink((0, 8, 16, 16), 'teal', 5)
        c.light(None, 1, -2)
        for k in range(4):
            px[(first + k) * 8:(first + k) * 8 + 8] = c.px[k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8]


def tiles():
    seen = {}                           # (set, tile): pictures, and the cells with each
    for name in BLOCKS:
        if name in UNUSED:
            continue
        p, set_ = paint(name), ITEMS['block/' + name]['tiles']
        for n, (row, x, t, _) in enumerate(cells(name)):
            px = p.px[row * 8:row * 8 + 8, x * 8:x * 8 + 8].tobytes()
            seen.setdefault((set_, t), {}).setdefault(px, []).append((name, n))
    sets = {}
    for name, count in COUNTS.items():
        c = Canvas(sum((tile(name, t) for t in range(count)), []), C)
        c.ink(None, 'steel', 5)         # the tiles that no room shows
        sets[name] = c.px
    arrow(sets['a'])
    variants, entries = [], []
    for (set_, t), pictures in sorted(seen.items()):
        order = sorted(pictures, key=lambda px: -len(pictures[px]))
        sets[set_][t * 8:t * 8 + 8] = np.frombuffer(order[0], np.uint8).reshape(8, 8)
        for px in order[1:]:
            variants.append((set_, t, np.frombuffer(px, np.uint8).reshape(8, 8)))
            entries += [(int(ITEMS['block/' + name]['address'], 16), n, len(variants)) for name, n in pictures[px]]
    return sets, variants, sorted(entries)


def main():
    sets, variants, entries = tiles()
    for name, px in sets.items():
        write('tiles/' + name, px, COMMON)
    for n, (_, _, px) in enumerate(variants, 1):
        write('tiles/x%02d' % n, px, COMMON)
    folder = os.path.join(ROOT, 'art', 'tiles')
    for f in os.listdir(folder):
        if f[0] == 'x' and f[1:-4].isdigit() and int(f[1:-4]) > len(variants):
            os.remove(os.path.join(folder, f))
    with open(os.path.join(ROOT, 'tools', 'art', 'variants.json'), 'w') as f:
        f.write('[\n' + ',\n'.join('["%02d", "%s", %d]' % (n, v[0], v[1]) for n, v in enumerate(variants, 1)) + '\n]\n')
    with open(os.path.join(ROOT, 'src', 'game', 'variants.h'), 'w') as f:
        f.write('''/* Cells of blocks that have another picture than their tile.
 * tools/art/tiles.py writes this file. */
#ifndef VARIANTS_H
#define VARIANTS_H

#include <stdint.h>

#include "../disk/pics.h"

typedef struct {
    uint16_t block;             /* the address of the block's string; 0 ends the table.
                                 * The entries of a block are together, by cell */
    uint8_t cell;               /* the cell of the block, from 0 in the order of the
                                 * string. Each tile of a run is a cell */
    uint8_t pic;                /* PIC_TILES_X.. */
} variant_t;

static const variant_t variants[] = {
''')
        for block, cell, n in entries:
            f.write('    { 0x%04X, %d, PIC_TILES_X%02d },\n' % (block, cell, n))
        f.write('    { 0, 0, 0 }\n};\n\n#endif\n')
    print('%d variants for %d cells' % (len(variants), len(entries)))


if __name__ == '__main__':
    main()
