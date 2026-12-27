#!/usr/bin/env python3
"""Decodes every item of map.json from original/ISF.TAP to build/map/.

It stops at the first item that does not decode, and then lists the bytes of
the file that are in no item. It reads the file through the map alone.
"""
import json
import os
import sys

from orig import OUT, TAP, colour, png, screen_rows

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = {i['id']: i for i in json.load(open(os.path.join(HERE, 'map.json')))}
WHITE, BLACK, GAP = (255, 255, 255), (0, 0, 0), (60, 60, 140)


def fail(text):
    sys.exit('check: ' + text)


def data(id_):
    out = b''
    for p in ITEMS[id_]['pieces']:
        if p['offset'] < 0 or p['offset'] + p['length'] > len(TAP):
            fail(id_ + ' is outside the file')
        out += TAP[p['offset']:p['offset'] + p['length']]
    return out


def find(address, kinds):
    for i in ITEMS.values():
        if i['kind'] in kinds and i['pieces']:
            a = int(i.get('address', '0'), 16)
            if a <= address < a + i['pieces'][0]['length']:
                return i, address - a
    fail('0x%04X is in no item of %s' % (address, kinds))


def sheet(name, bitmaps, columns, scale=3):
    w, h = len(bitmaps[0][0]), len(bitmaps[0])
    rows = [[GAP] * (columns * (w + 1)) for _ in range(-(-len(bitmaps) // columns) * (h + 1))]
    for n, bits in enumerate(bitmaps):
        for y, line in enumerate(bits):
            for x, bit in enumerate(line):
                rows[n // columns * (h + 1) + y][n % columns * (w + 1) + x] = WHITE if bit else BLACK
    png(os.path.join(OUT, name + '.png'), rows, scale)


def bits(raw, width):
    return [[raw[y + x // 8] >> (7 - x % 8) & 1 for x in range(width * 8)] for y in range(0, len(raw), width)]


def unpack(id_):
    raw, out, at = data(id_), bytearray(), 0
    while len(out) < ITEMS[id_]['cells'] * 8:
        value = raw[at]
        run = 1
        at += 1
        if value in (0, 255):
            run = raw[at] or 256
            at += 1
        out += bytes([value]) * run
    if at != len(raw) or len(out) != ITEMS[id_]['cells'] * 8:
        fail('%s ends at %d of %d, %d bytes' % (id_, at, len(raw), len(out)))
    return out


def picture(pixels, colours):
    """Rows of colours from cells of 8 bytes, 32 to a line."""
    return [[colour(colours[y // 8 * 32 + x // 8], pixels[(y // 8 * 32 + x // 8) * 8 + y % 8] >> (7 - x % 8) & 1)
             for x in range(256)] for y in range(len(pixels) // 256 * 8)]


# Pictures
png(os.path.join(OUT, 'loading.png'), picture(unpack('loading/pixels'), data('loading/colours') + b'\0'), 2)
png(os.path.join(OUT, 'panel.png'), picture(unpack('panel/pixels'), data('panel/colours')), 3)
menu = data('menu/pixels') + bytes(4096) + data('menu/colours') + bytes(512)
png(os.path.join(OUT, 'menu.png'), screen_rows(menu)[:64], 3)
frames = data('sprites/all')
sheet('sprites', [bits(frames[n:n + 48], 2) for n in range(0, len(frames), 48)], 18)
TILES = {}
for id_, item in ITEMS.items():
    if item['kind'] == 'tiles':
        raw = data(id_)
        if len(raw) != item['count'] * 8:
            fail(id_ + ' has another count')
        TILES[id_[6:]] = raw
        sheet('tiles-' + id_[6:], [bits(raw[n:n + 8], 1) for n in range(0, len(raw), 8)], 32)
sheet('marker', [bits(data('objects/marker'), 1)], 1, 8)

SETS = dict(ITEMS['tiles/rooms']['sets'], pole=0)
used = {name: set() for name in TILES}


class Screen:
    def __init__(self):
        self.pixels = bytearray(6144)
        self.colours = bytearray([7] * 768)

    def block(self, id_, row, column):
        item, raw = ITEMS[id_], data(id_)
        run = 'pole' if item['tiles'] == 'pole' else 'rooms'
        tiles, first, at, ink, x = TILES[run], SETS[item['tiles']], 0, 7, column

        def tile(n):
            nonlocal x
            n += first
            if n * 8 >= len(tiles):
                fail('%s uses tile %d of %s' % (id_, n, item['tiles']))
            used[run].add(n)
            if not (0 <= row < 24 and x < 32):
                fail('%s leaves the screen at %d,%d' % (id_, row, x))
            cell = row * 32 + x
            self.pixels[cell * 8:cell * 8 + 8] = tiles[n * 8:n * 8 + 8]
            self.colours[cell] = ink
            x += 1
        while raw[at] != 0xFE:
            v = raw[at]
            if v == 0xFD:
                for _ in range(raw[at + 1]):
                    tile(raw[at + 2])
                at += 2         # the tile is drawn once more, as the next byte
            elif v == 0xFC:
                ink = raw[at + 1]
                at += 2
            else:
                tile(v & 127)
                if v & 128:
                    row, x = row + 1, column
                at += 1
        if at + 1 != len(raw):
            fail(id_ + ' does not end where its item ends')


frame_ids = set()
sheets = []
for r in range(1, 43):
    room = ITEMS['room/%d' % r]
    s = Screen()
    for x in range(32):
        s.pixels[(23 * 32 + x) * 8 + 1] = 255
    for step in room['draws']:
        if 'hole' in step:
            row, x = step['hole']
            s.pixels[(row * 32 + x) * 8:(row * 32 + x + 3) * 8] = bytes(24)
        else:
            s.block('block/' + step['block'], *step['at'])
    for e in room['exits']:
        if e and 'room/%d' % e not in ITEMS:
            fail('room %d has an exit to %d' % (r, e))
    _, at = find(int(room['objects'], 16) - 0xD74F + 0xD74F, ['records'])
    objects = data('objects/all')[at:at + 15]
    for n in range(0, 15, 3):
        if objects[n]:
            x, y = objects[n + 1] // 8, objects[n + 2] + 8
            for k, v in enumerate(data('objects/marker')):
                line = y - k
                s.pixels[(line // 8 * 32 + x) * 8 + line % 8] = v
    rows = picture(s.pixels, [c | 64 for c in s.colours])
    item, at = find(int(room['enemies'], 16), ['records'])
    enemies = data('enemies/all')[at:at + 18]
    for x0, y0, _, _, attr, _, _, _, frame in (enemies[:9], enemies[9:]):
        if x0 or y0:
            frame_ids.add(frame)
            # the game multiplies by 3 in 8 bits
            first = (frame * 3 & 255) * 16
            if first + 4 * 48 > len(frames):
                fail('room %d has frame %d' % (r, frame))
            for y, line in enumerate(bits(frames[first:first + 48], 2)):
                for x, bit in enumerate(line):
                    if bit and x0 + x < 256 and y0 + y < 192:
                        rows[y0 + y][x0 + x] = colour(attr | 64, 1)
    sheets.append(rows[64:])
png(os.path.join(OUT, 'rooms.png'), [sum((s[y] + [GAP] * 4 for s in sheets[n:n + 6]), []) for n in range(0, 42, 6)
                                     for y in range(128)], 1)
for id_ in [i for i in ITEMS if ITEMS[i]['kind'] == 'block']:
    s = Screen()
    s.block(id_, 0, 0)

# Exits and locks
exits, locks = data('table/exits'), data('table/locks')
objects = {data('objects/all')[15 * r + n] for r in range(42) for n in range(0, 15, 3)}
seen, todo = set(), [1]
while todo:
    r = todo.pop()
    if r not in seen:
        seen.add(r)
        todo += [e for e in exits[4 * r:4 * r + 4] if e]
        for side in (0, 1):
            lock = locks[4 * r + side]
            if exits[4 * r + side] and lock and lock not in objects:
                fail('no object opens the lock %d of room %d' % (lock, r))
print('rooms that no exit leads to:', sorted(set(range(1, 43)) - seen))

# Texts
names = data('table/names')
first = int(ITEMS['text/names']['address'], 16)
with open(os.path.join(OUT, 'texts.txt'), 'w') as f:
    for id_, item in ITEMS.items():
        if item['kind'] == 'text':
            f.write(id_ + '\n' + data(id_).decode('latin-1') + '\n')
    for n in range(1, 32):
        a = names[2 * n] | names[2 * n + 1] << 8
        if a:
            item, at = find(a, ['text'])
            if at and data(item['id'])[at - 1] != 0:
                fail('name %d does not start after an end' % n)
            f.write('name %d %s\n' % (n, data(item['id'])[at:].split(b'\0')[0].decode()))

# Coverage
owner = [None] * len(TAP)
for id_, item in ITEMS.items():
    data(id_)
    for p in item['pieces']:
        for n in range(p['offset'], p['offset'] + p['length']):
            if owner[n]:
                fail('byte %d is in %s and %s' % (n, owner[n], id_))
            owner[n] = id_
free, start = [], None
for n in range(len(TAP) + 1):
    if n < len(TAP) and owner[n] is None:
        start = n if start is None else start
    elif start is not None:
        free.append((start, n - start))
        start = None
for start, n in free:
    print('no item: offset %d, %d bytes, address %04x' % (start, n, start - 5987 + 0x61A8))
for name, tiles in TILES.items():
    if name not in ('font', 'logo'):
        print('tiles/%s: not used by a block:' % name, sorted(set(range(len(tiles) // 8)) - used[name]))
print('enemy pictures:', sorted(frame_ids))
print('check: %d items decode' % len(ITEMS), '' if not free else '- %d ranges in no item' % len(free))
