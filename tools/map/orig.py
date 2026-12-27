#!/usr/bin/env python3
"""Memory as the original game has it after loading, read from original/ISF.TAP.

MEM is 64K. SRC has the file offset of each byte, or -1 for a byte that the
file does not have or that the loader makes. Run as a program, it writes the
blocks and the unpacked loading screen to build/map/.
"""
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'build', 'map')
TAP = open(os.path.join(ROOT, 'original', 'ISF.TAP'), 'rb').read()

# file offset, length, address: the loader, the packed screen, the game
LOADER = (555, 200, 0x5AE5)
SCREEN = (759, 5224, 0xC350)
GAME = (5987, 40535, 0x61A8)
SCREEN_COLOURS = 0xD4B9

MEM = bytearray(65536)
SRC = [-1] * 65536


def load(block):
    offset, length, address = block
    MEM[address:address + length] = TAP[offset:offset + length]
    SRC[address:address + length] = range(offset, offset + length)


def loading_screen():
    """The 6912 bytes of the loading screen, in the order of screen memory."""
    offset, length, address = SCREEN
    data = TAP[offset:offset + length] + b'\0'
    screen, at, cell = bytearray(6912), 0, 0
    while cell < 6144:
        value, run = data[at], 1
        at += 1
        if value in (0, 255):
            run = data[at] or 256
            at += 1
        for _ in range(run):
            # Eight rows of a character cell, then the next cell.
            n, row = cell >> 3, cell & 7
            screen[(n >> 8) << 11 | row << 8 | n & 255] = value
            cell += 1
    colours = SCREEN_COLOURS - address
    screen[6144:] = data[colours:colours + 768]
    return bytes(screen)


def png(path, rows, scale=1):
    """Writes rows of (r, g, b) pixels."""
    raw = b''
    for row in rows:
        raw += (b'\0' + b''.join(bytes(p) * scale for p in row)) * scale

    def chunk(kind, body):
        return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    head = struct.pack('>IIBBBBB', len(rows[0]) * scale, len(rows) * scale, 8, 2, 0, 0, 0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', head) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def colour(attr, ink):
    c = attr & 7 if ink else attr >> 3 & 7
    level = 255 if attr & 64 else 205
    return tuple(level if c & bit else 0 for bit in (2, 4, 1))


def screen_rows(screen):
    return [[colour(screen[6144 + (y >> 3) * 32 + (x >> 3)],
                    screen[(y & 192) << 5 | (y & 7) << 8 | (y & 56) << 2 | x >> 3] >> (7 - (x & 7)) & 1)
             for x in range(256)] for y in range(192)]


load(LOADER)
load(GAME)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, (offset, length, address) in (('loader', LOADER), ('game', GAME)):
        with open(os.path.join(OUT, f'{name}_{address:04x}.bin'), 'wb') as f:
            f.write(TAP[offset:offset + length])
    screen = loading_screen()
    with open(os.path.join(OUT, 'loading.scr'), 'wb') as f:
        f.write(screen)
    png(os.path.join(OUT, 'loading.png'), screen_rows(screen), 2)
    sys.exit(0)
