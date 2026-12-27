"""The original's pixels, read from original/ISF.TAP through tools/map."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'map'))
from orig import TAP, loading_screen, screen_rows  # noqa: E402,F401

ITEMS = {i['id']: i for i in json.load(open(os.path.join(ROOT, 'tools', 'map', 'map.json')))}
SETS = dict(ITEMS['tiles/rooms']['sets'], pole=0)
COUNTS = dict(a=125, b=116, c=122, d=77, e=88, f=19, g=40, pole=1)


def data(id_):
    return b''.join(TAP[p['offset']:p['offset'] + p['length']] for p in ITEMS[id_]['pieces'])


def bits(raw, columns=1):
    """Rows of set and clear pixels."""
    return [[raw[y + x // 8] >> (7 - x % 8) & 1 for x in range(columns * 8)] for y in range(0, len(raw), columns)]


def tile(set_, n):
    raw = data('tiles/pole' if set_ == 'pole' else 'tiles/rooms')
    at = 8 * (SETS[set_] + n)
    return bits(raw[at:at + 8])


def cells(name):
    """The cells of a block in the order of its string: row, column, tile, colour."""
    raw, at, out, row, x, ink = data('block/' + name), 0, [], 0, 0, 7
    while raw[at] != 0xFE:
        v = raw[at]
        if v == 0xFD:
            for _ in range(raw[at + 1]):    # the tile itself follows, once more
                out.append((row, x, raw[at + 2] & 127, ink))
                x += 1
            at += 2
        elif v == 0xFC:
            ink = raw[at + 1]
            at += 2
        else:
            out.append((row, x, v & 127, ink))
            x += 1
            if v & 128:
                row, x = row + 1, 0
            at += 1
    return out


def unpack(id_):
    """A packed picture as rows of pixels, 256 wide."""
    raw, out, at = data(id_), bytearray(), 0
    if id_ == 'loading/pixels':
        raw += b'\0'
    size = ITEMS[id_]['cells'] * 8
    while len(out) < size:
        value, run = raw[at], 1
        at += 1
        if value in (0, 255):
            run = raw[at] or 256
            at += 1
        out += bytes([value]) * run
    return [[out[(y // 8 * 32 + x // 8) * 8 + y % 8] >> (7 - x % 8) & 1 for x in range(256)]
            for y in range(size // 32)]
