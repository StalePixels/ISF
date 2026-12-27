"""The paint of the fire engine, block eec9."""


def lamp(p, x, y, w, h, glass):
    """A round lamp: a chrome rim, then glass that is lighter at the upper left."""
    cx, cy = x + (w - 1) / 2, y + (h - 1) / 2
    for j in range(y, y + h):
        for i in range(x, x + w):
            dx, dy = (i - cx) / (w / 2), (j - cy) / (h / 2)
            r = dx * dx + dy * dy
            if r > 1.02:
                continue
            if r > 0.55:
                p.px[j, i] = p.c('steel', 7 if dx + dy < -0.5 else 5 if dx + dy < 0.5 else 3)
            else:
                p.px[j, i] = p.c(glass, 7 if dx + dy < -0.2 else 6 if dx + dy < 0.5 else 5)


def eec9(p):
    # blue lights, and the lamps and the horn between them
    for x in (24, 80):
        p.cone((x, 0, x + 8, 7), 'blue', '36765443')
        p.shift((x, 0, x + 8, 1), 1)
        p.fill((x + 2, 2, x + 3, 4), 'blue', 7)
        p.ink((x, 5, x + 8, 6), 'steel', x='46*42')
        p.ink((x, 6, x + 8, 7), 'steel', x='35*31')
    p.ink((40, 0, 72, 7), 'steel', 6)
    p.light((40, 0, 72, 7), 1, -2)
    p.gap((50, 3, 64, 5), 'glow', 6)
    # roof and pillars
    p.ink((16, 8, 96, 12), 'red', 5)
    p.ink((16, 8, 96, 9), 'red', 7)
    p.ink((16, 10, 96, 11), 'red', 4)
    p.ink((16, 11, 96, 12), 'red', 3)
    p.fill((46, 9, 66, 10), 'red', 6)
    p.ink((16, 11, 20, 40), 'red', x='654')
    p.ink((92, 11, 96, 40), 'red', x='543')
    p.dots('red', 6, (17, 10), (16, 11), (17, 11))
    # windscreen: the dark cab, and two bands of light over it
    g = [(x, y) for y in range(11, 40) for x in range(19, 93) if not p.bits[y, x]]
    for x, y in g:
        band = x + y
        s = 1 if y < 14 else 2 if y < 26 else 1
        if 48 <= band < 58 or 61 <= band < 64 or 98 <= band < 105 or 108 <= band < 110:
            s += 2 if y < 26 else 1
        p.px[y, x] = p.c('glass', s)
    p.fill((20, 11, 92, 12), 'glass', 0)
    p.fill((55, 11, 56, 40), 'rubber', 2, where='gap')        # centre pillar
    p.fill((56, 11, 57, 40), 'rubber', 1, where='gap')
    for x, tone in ((28, 0), (70, 0)):                        # seats
        for j, (a, b) in enumerate(((3, 9), (2, 10), (2, 10), (3, 9), (4, 8), (1, 11), (0, 12), (0, 12), (0, 12))):
            for i in range(a, b):
                if not p.bits[21 + j, x + i]:
                    p.px[21 + j, x + i] = p.c('glass', tone)
            p.px[21 + j, x + a] = p.c('glass', 3)
    # steering wheel, dashboard, wipers
    p.ink((23, 33, 47, 40), 'rubber', 6)
    p.ink((23, 33, 47, 35), 'rubber', 7)
    p.gap((25, 37, 44, 40), 'rubber', 1)
    p.gap((26, 38, 43, 40), 'rubber', 2)
    p.ink((47, 37, 62, 40), 'red', 5)
    p.ink((62, 37, 92, 40), 'rubber', 5)
    p.ink((68, 39, 93, 40), 'red', 5)
    p.ink((19, 39, 25, 40), 'red', 5)
    # mirrors
    p.ink((8, 16, 16, 24), 'steel', 5)
    p.ink((96, 16, 105, 24), 'steel', 4)
    p.ink((8, 34, 16, 40), 'steel', 4)
    p.ink((96, 34, 105, 40), 'steel', 4)
    for x, y in ((4, 24), (99, 24)):
        p.ink((x, y, x + 9, y + 11), 'red', 5)
        p.gap((x + 3, y + 2, x + 6, y + 8), 'steel', 6)
        p.light((x, y, x + 9, y + 11), 1, -2)
    p.gap((8, 24, 9, 34), 'steel', 6)
    p.gap((103, 24, 104, 34), 'steel', 6)
    # the front with the maker's name
    p.fill((16, 40, 112 - 16, 48), 'red', y='76544432')
    p.gap((16, 41, 96, 47), 'steel', 7)
    p.gap((16, 45, 96, 47), 'steel', 6)
    p.fill((16, 40, 17, 48), 'red', 6)
    p.fill((95, 40, 96, 48), 'red', 2)
    # indicators at the sides
    for x in (11, 97):
        p.ink((x, 48, x + 4, 56), 'orange', x='7654')
        p.shift((x, 55, x + 4, 56), -2)
        p.shift((x, 51, x + 4, 52), -1)
    # grille
    p.fill((16, 48, 96, 64), 'rubber', 1)
    p.ink((16, 48, 17, 64), 'red', 6)
    p.ink((95, 48, 96, 64), 'red', 3)
    p.ink((17, 48, 18, 49), 'red', 5)
    p.ink((94, 48, 95, 49), 'red', 3)
    p.ink((17, 63, 18, 64), 'red', 4)
    p.ink((94, 63, 95, 64), 'red', 2)
    for y in range(49, 64, 3):
        for a, b, ramp in ((18, 32, 'red'), (33, 79, 'steel'), (80, 94, 'red')):
            p.ink((a, y, b, y + 1), ramp, 6)
            p.ink((a, y + 1, b, y + 2), ramp, 4 if ramp == 'red' else 3)
    # chrome bumper
    p.fill((16, 64, 96, 68), 'steel', y='7643')
    p.fill((16, 64, 17, 68), 'steel', 6)
    p.fill((95, 64, 96, 68), 'steel', 2)
    p.fill((17, 68, 95, 69), 'rubber', 0)
    # lamps and the middle of the front
    p.fill((16, 69, 96, 79), 'red', 4)
    p.fill((16, 69, 96, 70), 'red', 6)
    p.fill((16, 78, 96, 79), 'red', 2)
    p.fill((36, 69, 37, 79), 'rubber', 0)
    p.fill((74, 69, 75, 79), 'rubber', 0)
    p.fill((17, 70, 35, 78), 'rubber', 1)
    p.fill((77, 70, 95, 78), 'rubber', 1)
    for x in (18, 78):
        p.fill((x, 71, x + 16, 77), 'steel', y='654443')
        lamp(p, x + 1, 71, 7, 6, 'glow')
        lamp(p, x + 9, 71, 6, 6, 'orange')
    p.fill((37, 70, 74, 71), 'rubber', 1)
    p.fill((37, 77, 74, 78), 'rubber', 1)
    p.fill((37, 71, 38, 77), 'rubber', 1)
    p.fill((73, 71, 74, 77), 'rubber', 1)
    p.fill((38, 71, 73, 77), 'red', y='654443')
    p.fill((47, 71, 64, 77), 'rubber', 1)
    for y in range(72, 77, 2):
        p.fill((48, y, 63, y + 1), 'steel', x='56*43')
    p.fill((16, 70, 17, 78), 'red', 6)
    p.fill((95, 70, 96, 78), 'red', 2)
    p.fill((16, 79, 96, 80), 'rubber', 0)
    p.clear((16, 79, 17, 80))
    p.clear((95, 79, 96, 80))
    # valance, fog lamps, number plate
    p.fill((17, 80, 96, 87), 'red', y='6554432')
    p.fill((17, 80, 18, 87), 'red', 6)
    p.fill((95, 80, 96, 87), 'red', 2)
    for x in (25, 80):
        lamp(p, x - 1, 80, 7, 7, 'glow')
    p.fill((41, 80, 72, 87), 'rubber', 1)
    p.fill((42, 80, 71, 87), 'cream', 6)
    p.ink((43, 81, 70, 86), 'grey', 0)
    # tyres
    p.fill((18, 87, 31, 89), 'rubber', 0)
    p.fill((82, 87, 95, 89), 'rubber', 0)
    for x in (18, 82):
        p.fill((x, 89, x + 13, 95), 'rubber', x='6564646464542')
        p.fill((x, 91, x + 13, 92), 'rubber', x='4342424242321')
        p.fill((x, 94, x + 13, 95), 'rubber', x='5453535353431')
        p.ink((x, 95, x + 13, 96), 'rubber', 4)
