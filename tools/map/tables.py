#!/usr/bin/env python3
"""Writes tools/map/map.json: where each thing is in original/ISF.TAP.

It follows the original's tables and room routines, so it needs the original.
check.py reads the result by another path.
"""
import json
import os

from dis import decode, trace
from orig import GAME, LOADER, MEM, SCREEN

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = GAME[0] - GAME[2]
items = []


def word(a):
    return MEM[a] | MEM[a + 1] << 8


def add(id_, kind, address, length, **more):
    items.append(dict({'id': id_, 'kind': kind, 'pieces': [{'file': 1, 'offset': BASE + address, 'length': length}],
                       'address': '0x%04X' % address}, **more))


def raw(id_, kind, offset, length, **more):
    items.append(dict({'id': id_, 'kind': kind, 'pieces': [{'file': 1, 'offset': offset, 'length': length}]}, **more))


ROOMS = range(1, 43)
DRAW, EXITS, LOCKS, ENEMIES, OBJECTS = 0xD143, 0xD199, 0xD25D, 0xD319, 0xD6ED

# The tape
raw('tape/header', 'tape', 0, 21)
raw('tape/basic', 'basic', 21, 531)
raw('tape/loader', 'code', 552, 204, address='0x%04X' % LOADER[2])
raw('tape/screen-head', 'tape', 756, 3)
raw('loading/pixels', 'packed', SCREEN[0], 4456, cells=768)
raw('loading/spare', 'unused', SCREEN[0] + 4456, 1)
raw('loading/colours', 'attributes', SCREEN[0] + 4457, 767, columns=32, note='the last cell is not in the file')
raw('tape/screen-end', 'tape', 5983, 1)
raw('tape/game-head', 'tape', 5984, 3)
raw('tape/game-end', 'tape', GAME[0] + GAME[1], 1)

# Tile sets: the routine that selects one, and its address. They are starting
# points in one run of tiles, and a set can go on into the next one.
SETS = {0xCC4A: ('a', 0x61A8), 0xCC58: ('b', 0x6590), 0xCC5F: ('c', 0x6930), 0xCC66: ('d', 0x6D00),
        0xCC6D: ('e', 0x6F60), 0xCC74: ('f', 0x7220), 0xEF12: ('g', 0x72B8)}
add('tiles/rooms', 'tiles', 0x61A8, 0x7630 - 0x61A8, count=(0x7630 - 0x61A8) // 8,
    sets={name: (first - 0x61A8) // 8 for name, first in SETS.values()})
add('tiles/pole', 'tiles', 0xEF19, 8, count=1)
add('tiles/font', 'tiles', 0x7630, 0x7918 - 0x7630, count=93, first=32)
add('tiles/logo', 'tiles', 0xC3EF, 72, count=9, note='3 x 3 cells, at rows 21 to 23 of the menu')
add('sprites/all', 'frames', 0x9C40, 108 * 48, width_bytes=2, height=24, count=108, used_by='sprite, 0xB950')
add('sprites/last', 'unused', 0xB080, 16, note='the first rows of a picture that the game never shows')
add('sprites/names', 'table', 0xBD42, 2, note='the address of frame 0')

# Building blocks, and the rooms made of them
code, _, _ = trace([0xC1C5, 0xC24C, 0xC29C, 0xE8E5, 0xEE29, 0xEE33, 0xEEEA] + [word(DRAW + 2 * r) for r in ROOMS])
blocks = {}
for pc in sorted(code):
    if not 0xED75 <= pc < 0xEF12 or decode(pc)[1][:5] != 'call ':
        continue
    target, at = decode(pc)[2], pc + 3
    if target in SETS and MEM[at] == 0x21:
        blocks[pc] = (SETS[target][0], word(at + 1))
blocks[0xEEDD] = ('pole', word(0xEEE4))
for pc in sorted(blocks):
    tiles, at = blocks[pc]
    end = at
    while MEM[end] != 0xFE:
        end += 3 if MEM[end] == 0xFD else 2 if MEM[end] == 0xFC else 1
    add('block/%04x' % pc, 'block', at, end + 1 - at, tiles=tiles)


def room(r):
    """What the room's routine draws, in order."""
    out, todo = [], [word(DRAW + 2 * r)]
    held = None
    where = None
    while todo:
        pc = todo.pop()
        while True:
            n, text, target, kind, _ = decode(pc)
            if text == 'ret':
                break
            if text.startswith('ld bc,'):
                where = [MEM[pc + 2], MEM[pc + 1]]
            elif text.startswith('ld a,$'):
                held = MEM[pc + 1]
            elif target == 0xC987:
                step = {'hole': where}
                if held:
                    step['with'] = held
                out.append(step)
            elif target in blocks:
                out.append({'block': '%04x' % target, 'at': where})
            elif target == 0xDE71:
                todo.append(pc + n)
                pc, n = target, 0
            pc += n
    return out


for r in ROOMS:
    start = word(DRAW + 2 * r)
    add('room/%d' % r, 'room', start, 1, draws=room(r) if r != 13 else [], exits=list(MEM[EXITS + 4 * r:EXITS + 4 * r + 4]),
        locks=list(MEM[LOCKS + 4 * r:LOCKS + 4 * r + 2]), enemies='0x%04X' % word(ENEMIES + 2 * r),
        objects='0x%04X' % word(OBJECTS + 2 * r))
    items[-1]['pieces'] = []
add('table/rooms', 'table', DRAW, 86, entry=2)
add('table/exits', 'table', EXITS, 196, entry=4, order='left right up down')
add('table/locks', 'table', LOCKS, 188, entry=4, order='left right, then two that no code reads')
add('table/enemies', 'table', ENEMIES, 98, entry=2)
starts = sorted({word(ENEMIES + 2 * r) for r in range(1, 49)})
add('enemies/all', 'records', 0xD37B, 0xD6ED - 0xD37B, entry=18, note='9 bytes for each of two enemies')
add('table/objects', 'table', OBJECTS, 98, entry=2)
add('objects/all', 'records', 0xD74F, 720, entry=15, note='five times: object, x, y')
add('table/names', 'table', 0xE1D9, 64, entry=2)

# Pictures of the panel and the menu
add('panel/pixels', 'packed', 0x8476, 0x89D7 - 0x8476, cells=256)
add('panel/colours', 'attributes', 0x8A15, 256, columns=32)
add('menu/pixels', 'screen', 0x7B70, 2048)
add('menu/colours', 'attributes', 0x8370, 256, columns=32)
add('objects/marker', 'bitmap', 0xED14, 7, width_bytes=1, height=7)

# Texts
for name, at, n in (('pockets', 0xD0EB, 88), ('won', 0xDBE9, 193), ('plant', 0xDCAA, 21), ('keys', 0xDF40, 40),
                    ('game', 0xDF68, 0xE1D9 - 0xDF68), ('names', 0xE219, 0xE40D - 0xE219), ('full', 0xCFBF, 9),
                    ('over', 0xEC0C, 10)):
    add('text/' + name, 'text', at, n)
add('rules/jump', 'table', 0xC957, 21, entry=1, signed=True)

# State that the game changes, and what no code uses
for name, a, b in (('attr-buffer', 0xBD44, 0xC044), ('sprites', 0xBCF6, 0xBD42), ('print', 0xB3CA, 0xB3D0),
                   ('plot', 0xB404, 0xB407), ('line', 0xB44F, 0xB453), ('main', 0xC1C8, 0xC1F3), ('pockets', 0xCC43, 0xCC4A),
                   ('near', 0xECA7, 0xECAC), ('frame', 0xC29B, 0xC29C), ('unpack', 0xC34E, 0xC351), ('border', 0xC666, 0xC667),
                   ('sp', 0xC701, 0xC703), ('jump', 0xC956, 0xC957), ('turn', 0xCAF5, 0xCAF6), ('cursor', 0xCD53, 0xCD54),
                   ('drop', 0xCFCE, 0xCFCF), ('lives', 0xEC27, 0xEC29), ('objects', 0xB090, 0xB360)):
    add('state/' + name, 'state', a, b - a)
add('table/lines', 'table', 0xC044, 384, entry=2, note='screen address of each line')
for name, a, b, note in (
        ('spare', 0x8470, 0x8476, ''), ('panel-spare', 0x89D7, 0x8A15, ''),
        ('other-program', 0x8B15, 0x9C40, 'code and tables of another program, by their look'),
        ('records', 0xB360, 0xB3B0, 'records of 6 bytes, unknown'),
        ('records2', 0xB4D9, 0xB950, 'records and tables, unknown'),
        ('window', 0xC1F3, 0xC234, 'a frame and lines of a window, by their look'),
        ('unpacker', 0xC351, 0xC3EF, 'part of a loader or an unpacker'), ('logo-spare', 0xC437, 0xC439, ''),
        ('menu-spare', 0xE894, 0xE8E5, ''), ('zeros', 0xF3F6, 0xFF05, 'zeros and what the stack had'),
        ('rom-font', 0xFF05, 0xFFFF, 'letters of the ROM font: the capitals as user-defined graphics'),
        ('greeting', 0xECAC, 0xECCF, 'a message to people who read the code'),
        ('scroll-a', 0x798B, 0x79AE, ''), ('scroll-b', 0x7A22, 0x7A44, ''), ('scroll-c', 0x7AB5, 0x7ADA, ''),
        ('scroll-d', 0x7B4D, 0x7B70, ''), ('print', 0xC96C, 0xC987, 'code that prints a text with a sound for each letter'), ('gap-d', 0xC703, 0xC704, ''),
        ('gap-e', 0xDA1F, 0xDA20, ''), ('gap-a', 0xC1C4, 0xC1C5, ''), ('gap-b', 0xCB0F, 0xCB12, ''), ('gap-c', 0xCFC8, 0xCFCE, '')):
    add('unused/' + name, 'unused', a, b - a, note=note)

# Code: each run of it
run = None
for pc in sorted(code) + [0x10000]:
    if run and pc != run[1]:
        add('code/%04x' % run[0], 'code', run[0], run[1] - run[0])
        run = None
    if pc < 0x10000 and pc >= 0x61A8:
        run = [run[0] if run else pc, pc + code[pc][0]]

with open(os.path.join(HERE, 'map.json'), 'w') as f:
    f.write('[\n' + ',\n'.join(' ' + json.dumps(i) for i in sorted(
        items, key=lambda i: (i['pieces'][0]['offset'] if i['pieces'] else 1 << 20))) + '\n]\n')
print(len(items), 'items')
