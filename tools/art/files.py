"""Writes the finished pictures as 8-bit palette PNGs in art/."""
import os

from PIL import Image

from original import ROOT
from palette import CLEAR, rgb


def write(id_, pixels, colours):
    path = os.path.join(ROOT, 'art', id_ + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = Image.fromarray(pixels.astype('uint8'), 'P')
    im.putpalette(rgb(colours))
    im.save(path, transparency=CLEAR)


def read(id_):
    import numpy as np
    return np.array(Image.open(os.path.join(ROOT, 'art', id_ + '.png')))
