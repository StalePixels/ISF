#!/usr/bin/env python3
"""Paints every picture, then writes the tables, the palettes and the masks.

usage: make.py [--paint]    --paint stops after the PNGs
"""
import os
import subprocess
import sys

import loading
import screens
import sprites
import tiles
from original import ROOT


def tool(name, *args):
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', *name.split('/')), *args], cwd=ROOT, check=True)


tool('art/palette.py')
tiles.main()
tool('map/pictures.py')
sprites.main()
screens.main()
loading.main()
if '--paint' not in sys.argv:
    for name, png in (('common', 'tiles/a'), ('sprites', 'sprites/f1'), ('title', 'packed/loading')):
        tool('masks.py', 'palette', name, os.path.join(ROOT, 'art', png + '.png'))
    tool('masks.py', 'make')
    tool('packed.py', 'make')
    tool('masks.py', 'check')
    tool('packed.py', 'check')
