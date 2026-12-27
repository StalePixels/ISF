#!/usr/bin/env python3
"""Makes the masks of the two pictures that are packed in the original.

usage: packed.py png [NAME ...]     original + mask -> art/packed/NAME.png; with
                                    no mask, the original in black and white
       packed.py make [NAME ...]    art/packed/NAME.png -> gfx/packed/NAME.msk
       packed.py check [NAME ...]   checks that each mask is that of its PNG

NAME is loading (256 x 192, palette `title`) or panel (256 x 64, palette
`common`). A mask has one byte for each pixel, rows from the top: the index
XOR the original's pixel, which is 0x00 or 0xFF. png does not write over a PNG
without --force. gfx/README.md describes the PNGs.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'art'))
import masks  # noqa: E402
import pictures  # noqa: E402
from original import unpack  # noqa: E402

SETS = {'loading': 'title', 'panel': 'common'}
CLEAR = pictures.CLEAR


class Shape:
    """What masks.convert needs of a picture."""

    def __init__(self, name, sets):
        self.id, self.sets, self.width, self.height = 'packed/' + name, [sets], 256, 192 if name == 'loading' else 64


def main():
    args = [a for a in sys.argv[1:] if a != '--force']
    if not args or args[0] not in ('png', 'make', 'check') or set(args[1:]) - set(SETS):
        sys.exit(__doc__)
    sets, gfx = pictures.Tables(pictures.TABLES).sets, os.path.join(TOP, 'gfx')
    failed = 0
    for name in args[1:] or SETS:
        p = Shape(name, SETS[name])
        png, mask = os.path.join(TOP, 'art', p.id + '.png'), os.path.join(gfx, p.id + '.msk')
        ground = bytes(255 if bit else 0 for line in unpack(name + '/pixels') for bit in line)
        try:
            if args[0] == 'png':
                if os.path.exists(png) and '--force' not in sys.argv:
                    print(p.id, 'kept')
                    continue
                pixels = masks.xor(masks.read(mask), ground) if os.path.exists(mask) else ground
                colours = [(0, 0, 0)] * 255 + [(255, 255, 255)]
                for i, c in (masks.palette_of(gfx, SETS[name], sets[SETS[name]]) or {}).items():
                    colours[i] = masks.sp_gfx.c333_to_rgb(c)
                colours[CLEAR] = (255, 0, 255)
                masks.write(png, masks.sp_gfx.write_png_indexed(256, p.height, pixels, colours, CLEAR))
                print(p.id, 'written')
                continue
            if not os.path.exists(png):
                raise masks.Bad('no PNG')
            pixels, nxp = masks.convert(p, png)
            masks.check_indexes(p, pixels, nxp, gfx, sets)
            made = masks.xor(pixels, ground)
            if args[0] == 'make':
                masks.write(mask, made)
                print(p.id, 'made')
            elif not os.path.exists(mask) or masks.read(mask) != made:
                raise masks.Bad('the mask is not that of the PNG')
            else:
                print(p.id, 'the same')
        except (masks.Bad, masks.sp_gfx.GfxError) as e:
            print(f'{p.id}: {e}')
            failed += 1
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
