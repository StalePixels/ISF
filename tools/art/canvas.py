"""A picture to paint: the original's pixels under it, and whole pixels on top.

A box is (x0, y0, x1, y1), with x1 and y1 outside. A colour is a ramp and a
step, '0' (dark) to '7' (light). A row of steps such as '76*43' goes along the
box: the step before the star repeats to fill it.
"""
import numpy as np
from palette import CLEAR


def steps(text, n):
    """n steps from a text such as '76*43'."""
    if '*' in text:
        at = text.index('*')
        text = text[:at - 1] + text[at - 1] * max(0, n - len(text) + 2) + text[at + 1:]
    if len(text) < n:
        text += text[-1] * (n - len(text))
    return [int(c) for c in text[:n]]


def stretch(text, n):
    """n steps, each step of the text over an equal part."""
    return [int(text[min(len(text) - 1, (2 * i + 1) * len(text) // (2 * n))]) for i in range(n)]


class Canvas:
    def __init__(self, bits, ramps):
        self.bits = np.array(bits, dtype=bool)
        self.h, self.w = self.bits.shape
        self.px = np.full((self.h, self.w), CLEAR, dtype=np.uint8)
        self.ramps = ramps

    def c(self, ramp, step):
        return self.ramps[ramp] + int(step)

    def box(self, box):
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        return max(x0, 0), max(y0, 0), min(x1, self.w), min(y1, self.h)

    # Flat colour or bands. where: 'all', 'ink' (set pixels) or 'gap'.
    def fill(self, box, ramp, step=None, x=None, y=None, where='all'):
        bx = box or (0, 0, self.w, self.h)
        x0, y0, x1, y1 = bx
        sx = steps(x, x1 - x0) if x else None
        sy = steps(y, y1 - y0) if y else None
        for j in range(y0, y1):
            for i in range(x0, x1):
                if not (0 <= i < self.w and 0 <= j < self.h):
                    continue
                if where != 'all' and self.bits[j, i] != (where == 'ink'):
                    continue
                s = sx[i - x0] if sx else sy[j - y0] if sy else step
                self.px[j, i] = self.c(ramp, s)

    def ink(self, box, ramp, step=None, **k):
        self.fill(box, ramp, step, where='ink', **k)

    def gap(self, box, ramp, step=None, **k):
        self.fill(box, ramp, step, where='gap', **k)

    def glint(self, box, ramp, step=7):
        """The clear pixels with a set one of the box before them in their line,
        and a set one after them."""
        x0, y0, x1, y1 = self.box(box)
        for j in range(y0, y1):
            for i in range(x0, x1):
                if not self.bits[j, i] and self.bits[j, x0:i].any() and self.bits[j, i:].any():
                    self.px[j, i] = self.c(ramp, step)

    def clear(self, box, where='all'):
        x0, y0, x1, y1 = self.box(box)
        for j in range(y0, y1):
            for i in range(x0, x1):
                if where == 'all' or self.bits[j, i] == (where == 'ink'):
                    self.px[j, i] = CLEAR

    def cone(self, box, ramp, shade):
        """Each line from its first set pixel to its last, with the steps of
        shade spread over it: cylinders, cones, balls."""
        x0, y0, x1, y1 = self.box(box)
        for j in range(y0, y1):
            on = np.nonzero(self.bits[j, x0:x1])[0]
            if len(on):
                a, b = x0 + on[0], x0 + on[-1] + 1
                for i, s in zip(range(a, b), stretch(shade, b - a)):
                    self.px[j, i] = self.c(ramp, s)

    def runs(self, box, ramp, shade):
        """The same for each run of set pixels in a line."""
        x0, y0, x1, y1 = self.box(box)
        for j in range(y0, y1):
            i = x0
            while i < x1:
                if not self.bits[j, i]:
                    i += 1
                    continue
                b = i
                while b < x1 and self.bits[j, b]:
                    b += 1
                for k, s in zip(range(i, b), stretch(shade, b - i)):
                    self.px[j, k] = self.c(ramp, s)
                i = b

    def move(self, i, j, by, low=0):
        v = int(self.px[j, i])
        if v != CLEAR:
            self.px[j, i] = v // 8 * 8 + min(7, max(low, v % 8 + by))

    def shift(self, box, by, where='all', low=0):
        x0, y0, x1, y1 = self.box(box)
        for j in range(y0, y1):
            for i in range(x0, x1):
                if where == 'all' or self.bits[j, i] == (where == 'ink'):
                    self.move(i, j, by, low)

    def bevel(self, box, up=1, down=-1):
        """A raised plate: light at the top and left, dark at the others."""
        x0, y0, x1, y1 = box
        self.shift((x0, y0, x1, y0 + 1), up)
        self.shift((x0, y0 + 1, x0 + 1, y1 - 1), up)
        self.shift((x0, y1 - 1, x1, y1), down)
        self.shift((x1 - 1, y0 + 1, x1, y1 - 1), down)

    def light(self, box, up=1, down=-1, low=1):
        """The edges of a shape against the empty background."""
        x0, y0, x1, y1 = self.box(box)
        full = np.pad(self.px != CLEAR, 1)
        for j in range(y0, y1):
            for i in range(x0, x1):
                if not full[j + 1, i + 1]:
                    continue
                if not full[j, i + 1] or not full[j + 1, i]:
                    self.move(i, j, up)
                elif not full[j + 2, i + 1] or not full[j + 1, i + 2]:
                    self.move(i, j, down, low)

    def dots(self, ramp, step, *points):
        for i, j in points:
            self.px[j, i] = self.c(ramp, step)

    def stamp(self, x, y, rows, **key):
        """Rows of letters. A letter is a colour of key ('red4'), a digit is a
        step of the ramp key['on'], and a point leaves the pixel."""
        for j, row in enumerate(rows.split()):
            for i, ch in enumerate(row):
                if ch == '.':
                    continue
                ramp, step = (key['on'], ch) if ch.isdigit() else (key[ch][:-1], key[ch][-1])
                self.px[y + j, x + i] = self.c(ramp, step)
