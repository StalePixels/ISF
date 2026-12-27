#!/usr/bin/env python3
"""Checks the hardware sprites of the three moving things in every room.

It reads sprite memory: each thing that is there has two sprites at its place,
the player's are the ones on top, and every pixel of their patterns is that of
the finished picture, made here from the original and the mask. An enemy has
its main colour from the room.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import next as on_next  # noqa: E402
import rules  # noqa: E402
sys.path.insert(0, os.path.join(rules.ROOT, 'tools', 'art'))
from palette import INKS, MAINS, S  # noqa: E402

ROOT = rules.ROOT
TAP = open(rules.TAP, 'rb').read()
CLEAR = 227


def original(address, n):
    at = address - 0x61A8 + 5987
    return TAP[at:at + n]


MAIN = {'sprites/f%d' % n: S[ramp] for n, ramp in MAINS}


def ink_of(room, enemy):
    """The ramp of an enemy, 0 or 1, in a room."""
    at = int.from_bytes(original(0xD319 + 2 * room, 2), 'little') + 9 * enemy + 4
    ramp = INKS[original(at, 1)[0] & 7]
    return S[ramp] if ramp else None


def pictures():
    """Rows of 16 pixels of all sprite pictures and their main ramp, by the address of the row."""
    rows = {}
    for p in json.load(open(os.path.join(ROOT, 'gfx', 'pictures.json')))['pictures']:
        if not p['id'].startswith('sprites/'):
            continue
        mask = open(os.path.join(ROOT, 'gfx', 'masks', p['id'] + '.msk'), 'rb').read()
        first = int(p['address'], 16)
        for y in range(len(mask) // 16):
            bits = original(first + 2 * y, 2)
            rows[first + 2 * y] = MAIN[p['id']], bytes(mask[16 * y + x] ^ (255 if bits[x // 8] >> (7 - x % 8) & 1 else 0) for x in range(16))
    return rows


def main():
    os.makedirs(on_next.OUT, exist_ok=True)
    path, log = os.path.join(on_next.OUT, 'sprites.list'), os.path.join(on_next.OUT, 'sprites.log')
    with open(path, 'w') as f:
        for room in range(1, 43):
            f.write(f'set room {room} x 40 y 160 energy 20 pockets 0 0 0 0 0\nkeys - 9\nkeys R 16\nkeys LU 25\n')
        f.write('keys - 9\n')
    if os.path.exists(log):
        os.remove(log)
    on_next.run('sprites', 200, 'next.lua', {'ISF_LOG': os.path.join(on_next.OUT, 'sprites.next'), 'ISF_LIST': path,
                                             'ISF_SPRITES': log})
    rows, bad, shown, rooms, frames = pictures(), [], 0, set(), set()
    lines = [line.split() for line in open(log)]
    for i, (room, n, x, y, frame, attributes, pixels) in enumerate(lines):
        if int(n) in (2, 3, 4, 5):
            # two enemies with one picture at one place: the original's XOR hides both
            other = lines[i + 2 if int(n) < 4 else i - 2]
            if other[0] == room and int(other[1]) == int(n) ^ 6 and other[2:5] == [x, y, frame]:
                frame = '0'
        room, n, x, y, frame = map(int, (room, n, x, y, frame))
        a, pixels = bytes.fromhex(attributes), bytes.fromhex(pixels)
        rooms.add(room)
        if not frame:
            if a[3] & 0x80:
                bad.append(f'room {room}: sprite {n} shows, and its thing is not there')
            continue
        shown += 1
        frames.add(frame)
        place = (a[0] | (a[2] & 1) << 8, a[1])
        if not a[3] & 0x80 or place != (x + 32, (y + 32 + 16 * (n & 1)) & 255):
            bad.append(f'room {room}: sprite {n} is at {place}, visible {a[3] >> 7}, its thing at {x},{y}')
        first = 0x9C40 + 16 * (3 * frame & 255) + 32 * (n & 1)
        ink = None if n < 2 else ink_of(room, n // 2 - 1)
        want = b''
        for r in range(8 if n & 1 else 16):
            main, row = rows[first + 2 * r]
            want += row if ink is None else bytes(v & 7 | ink if v & 0xF8 == main else v for v in row)
        if pixels != want + bytes([CLEAR]) * (256 - len(want)):
            bad.append(f'room {room}: sprite {n} has other pixels than frame {frame}')
    for text in sorted(set(bad))[:20]:
        print(text)
    print(f'{"DIFFERENT" if bad else "equal"}: {shown} sprites in {len(rooms)} rooms, frames {sorted(frames)}')
    sys.exit(1 if bad or not shown else 0)


if __name__ == '__main__':
    main()
