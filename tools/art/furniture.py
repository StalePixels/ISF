"""The paint of the furniture. One function for each block, named by the block.

The light comes from the upper left, in front of the room.
"""


def ed7f(p):                    # lamp: a lit fabric shade on a blue pot
    p.cone((0, 0, 24, 22), 'cream', '3456676654432')
    p.glint((0, 0, 9, 21), 'cream', 7)
    p.shift((0, 0, 24, 1), -1)
    p.cone((0, 1, 24, 2), 'gold', '3567654322')
    p.cone((0, 19, 24, 20), 'cream', '2345554321')
    p.cone((0, 20, 24, 22), 'gold', '3567654322')
    p.clear((8, 21, 9, 22), 'gap')
    p.fill((9, 22, 15, 23), 'glow', x='345432')
    p.cone((8, 24, 16, 32), 'blue', '35765432')
    p.cone((8, 24, 16, 25), 'gold', '256432')
    p.shift((8, 30, 16, 32), -1, low=1)


def ed75(p):                    # office chair: red leather, chrome, black feet
    p.cone((0, 0, 24, 24), 'red', '4566555544433')
    p.glint((0, 0, 6, 20), 'red', 7)
    p.ink((0, 5, 1, 20), 'red', 3)
    for y in (8, 16):           # seams of the padding
        p.ink((4, y - 1, 23, y), 'red', 6)
        p.shift((3, y, 23, y + 1), -2)
        p.dots('red', 1, (9, y), (16, y))
        p.dots('red', 6, (9, y + 1), (16, y + 1))
    p.shift((1, 20, 23, 24), -1)
    p.shift((2, 23, 22, 24), -1)
    p.cone((0, 25, 24, 32), 'red', '4566555544433')
    p.shift((1, 25, 23, 26), 1)
    p.glint((0, 26, 4, 30), 'red', 7)
    p.shift((0, 30, 24, 31), -1)
    p.shift((0, 31, 24, 32), -2)
    p.cone((8, 33, 16, 40), 'steel', '35765432')
    p.cone((8, 40, 16, 48), 'steel', '35765432')
    p.shift((8, 33, 16, 34), -2, low=1)
    for x in (0, 17):
        p.cone((x, 40, x + 7, 48), 'steel', '3444332')
        p.glint((x, 41, x + 3, 46), 'steel', 7)
        p.shift((x, 40, x + 7, 41), 2)
        p.shift((x, 46, x + 7, 48), -1)


def ed93(p):                    # folding stool: red cushion, chrome legs
    p.cone((0, 4, 24, 8), 'red', '4566555554443')
    p.shift((1, 4, 23, 5), 1)
    p.glint((0, 5, 4, 7), 'red', 7)
    p.shift((0, 7, 24, 8), -2)
    p.runs((0, 9, 24, 32), 'steel', '57643')
    p.gap((9, 17, 14, 22), 'steel', 1)
    p.clear((9, 17, 11, 18), 'gap')
    p.clear((12, 21, 14, 22), 'gap')
    p.runs((0, 30, 24, 32), 'rubber', '56543')


def ed89(p):
    pass


def knob5(p, x, y):
    p.stamp(x, y, '.245. 27753 47643 55432 .331.', on='gold')


def knob4(p, x, y):
    p.stamp(x, y, '.45. 4763 5642 .32.', on='gold')


def drawers(p, w, rows, side):
    p.fill((0, 0, w, 32), 'mahog', 4)
    p.fill((0, 0, side, 32), 'mahog', x='65*3')
    p.fill((w - side, 0, w, 32), 'mahog', x='4*32')
    for y0, y1 in rows:
        p.shift((0, y0 - 2, w, y0 - 1), -1)
        x0, x1 = side + 1, w - side - 1
        p.fill((x0 - 1, y0 - 1, x1 + 1, y1 + 1), 'mahog', 1)
        p.fill((x0, y0, x1, y1), 'mahog', 4)
        for n, y in enumerate(range(y0 + 1, y1 - 1, 2)):      # grain
            p.shift((x0 + 2 + 5 * n % 7, y, x0 + 10 + 3 * n, y + 1), -1)
            p.shift((x1 - 11 + 2 * n, y + 1, x1 - 3, y + 2), -1)
        p.bevel((x0, y0, x1, y1), 2, -1)
    p.fill((0, 30, w, 32), 'mahog', 2, where='ink')
    p.clear((0, 30, w, 32), 'gap')


def ed9d(p):                    # chest of drawers
    drawers(p, 40, ((4, 12), (17, 25)), 3)
    p.fill((1, 0, 39, 1), 'mahog', y='7')
    p.fill((0, 1, 40, 2), 'mahog', y='6')
    p.fill((0, 2, 40, 3), 'mahog', y='3')
    p.clear((0, 0, 1, 1))
    p.clear((39, 0, 40, 1))
    knob5(p, 17, 5)
    knob5(p, 17, 18)
    p.fill((3, 26, 37, 27), 'mahog', 5)
    p.fill((3, 29, 37, 30), 'mahog', 3)


def ee1f(p):                    # bedside cabinet
    drawers(p, 32, ((5, 11), (17, 23)), 2)
    p.fill((0, 0, 32, 1), 'mahog', 7)
    p.fill((0, 1, 32, 2), 'mahog', 2)
    p.fill((0, 2, 32, 3), 'mahog', 5)
    knob4(p, 14, 6)
    knob4(p, 14, 18)
    p.fill((2, 24, 30, 25), 'mahog', 5)
    p.fill((2, 29, 30, 30), 'mahog', 3)


def edbb(p):                    # cooker: white enamel, black glass door
    p.fill((0, 0, 32, 52), 'enamel', 5)
    p.fill((0, 0, 1, 52), 'enamel', 7)
    p.fill((31, 0, 32, 52), 'enamel', 2)
    p.fill((0, 0, 32, 1), 'enamel', 7)
    p.fill((1, 1, 9, 8), 'rubber', 2)                         # clock
    p.ink((2, 2, 8, 7), 'steel', 6)
    p.gap((3, 3, 7, 6), 'rubber', 1)
    p.ink((4, 4, 6, 5), 'orange', 5)
    p.bevel((1, 1, 9, 8), -1, 2)
    for x in (12, 19, 26):                                    # knobs
        p.stamp(x - 1, 2, '.565. 56432 65742 43221 .211.', on='rubber')
        p.dots('red', 5, (x + 1, 2))
        p.fill((x - 1, 7, x + 4, 8), 'enamel', 4)
    p.fill((0, 8, 32, 9), 'enamel', 3)
    p.fill((1, 9, 31, 10), 'rubber', 1)
    p.fill((1, 10, 31, 11), 'enamel', 7)
    p.fill((1, 11, 31, 12), 'enamel', 5)
    p.fill((1, 12, 31, 13), 'enamel', 3)
    p.fill((1, 13, 31, 23), 'rubber', 1)                      # grill
    for y in range(13, 22, 3):
        p.fill((3, y + 1, 29, y + 2), 'steel', x='456*532')
        p.fill((3, y + 2, 29, y + 3), 'steel', 2)
    p.fill((1, 23, 31, 24), 'steel', x='57*654')              # its handle
    p.fill((1, 24, 31, 25), 'steel', x='34*32')
    p.fill((1, 25, 31, 26), 'rubber', 1)
    p.fill((1, 26, 31, 27), 'enamel', 6)
    p.fill((1, 27, 31, 51), 'glass', 1)                       # door
    p.fill((2, 28, 30, 50), 'glass', 2)
    p.fill((4, 31, 22, 47), 'rubber', 1)
    p.fill((4, 31, 22, 32), 'rubber', 0)
    p.fill((4, 45, 22, 46), 'orange', 1)
    p.fill((5, 46, 21, 47), 'orange', 3)
    p.fill((4, 39, 22, 40), 'steel', 2)                       # shelf
    for x in range(5, 22, 3):
        p.dots('steel', 3, (x, 39))
    p.ink((7, 32, 14, 37), 'glass', 7)
    for x, y in ((8, 31), (9, 37), (8, 38), (7, 39), (12, 37), (11, 38)):
        p.dots('glass', 4, (x, y))
    p.stamp(24, 34, '.665. 65443 64723 54432 .322.', on='steel')
    p.fill((1, 51, 31, 52), 'enamel', 4)
    p.ink((2, 52, 30, 56), 'grey', x='43*21')
    p.shift((2, 52, 30, 53), -1, low=1)


def cup(p, x, y, ramp):
    p.stamp(x, y, '6666. 65445 .544. .33..'.replace('5 .', '5 .'), on=ramp)


def edc5(p):                    # kitchen cupboards with glass doors
    p.fill((0, 0, 64, 24), 'enamel', 5)
    for x in (0, 32):
        p.fill((x, 0, x + 32, 1), 'enamel', 7)
        p.fill((x, 1, x + 1, 24), 'enamel', 6)
        p.fill((x + 31, 1, x + 32, 24), 'enamel', 3)
        p.fill((x, 23, x + 32, 24), 'enamel', 3)
        g = (x + 1, 1, x + 31, 23)
        p.fill(g, 'glass', 2)
        p.fill((x + 1, 1, x + 31, 2), 'glass', 0)
        p.fill((x + 1, 2, x + 2, 23), 'glass', 1)
        p.fill((x + 1, 12, x + 31, 13), 'enamel', 2)          # shelf
        p.fill((x + 1, 13, x + 31, 14), 'glass', 0)
    # plates on edge, a jug, jars, and a stack of bowls
    for i in range(4):
        p.fill((3 + i * 2, 5, 4 + i * 2, 12), 'cream', y='34*3')
        p.fill((4 + i * 2, 5, 5 + i * 2, 12), 'blue', 3)
    p.stamp(18, 6, '.555. 54433 54433 54433 54433 .433.', on='orange')
    p.stamp(24, 5, '.44. 6554 5443 5443 5443 5443 4332', on='green')
    for x, ramp in ((2, 'red'), (8, 'gold')):
        p.fill((x, 16, x + 5, 17), 'steel', x='46*43')
        p.fill((x, 17, x + 5, 23), ramp, x='45*32')
        p.fill((x + 1, 19, x + 4, 21), 'cream', 4)
    for x, ramp in ((35, 'teal'), (42, 'teal'), (49, 'red')):
        cup(p, x, 8, ramp)
    p.stamp(56, 4, '.4443. 455543 .4443. 455543 .4443. 455543 .4443. .3332.', on='cream')
    p.stamp(44, 17, '45555443 .444443. 45555443 .444443. 45555443 .333332.', on='cream')
    p.stamp(55, 15, '.55.. .44.. 5443. 54433 54433 54433 54433 44332', on='leaf')
    p.ink((9, 10, 16, 16), 'glass', 7)
    p.dots('glass', 5, (12, 9), (13, 9), (8, 16), (12, 12), (16, 9))
    for x in (23, 34):                                        # handles
        p.fill((x, 16, x + 7, 20), 'steel', x='76*54')
        p.fill((x + 1, 17, x + 6, 18), 'steel', 2)
        p.fill((x, 19, x + 7, 20), 'steel', 3)


def edcf(p):                    # wooden crate with a label
    p.fill((1, 5, 30, 27), 'wood', 0)
    p.runs((0, 6, 30, 26), 'wood', '5543')
    for x, y, n in ((2, 7, 6), (8, 8, 3), (12, 7, 4), (18, 8, 3), (22, 9, 7), (27, 7, 5),
                    (3, 17, 6), (7, 20, 4), (13, 21, 3), (17, 22, 3), (23, 19, 5), (28, 16, 6)):
        p.shift((x, y, x + 1, y + n), -1)
    p.fill((1, 6, 30, 7), 'wood', 1, where='ink')
    p.dots('wood', 2, (3, 24), (2, 14), (28, 12), (23, 9))
    for y in (1, 27):
        p.fill((0, y, 31, y + 4), 'wood', y='6543')
        p.shift((4, y + 1, 14, y + 2), -1)
        p.shift((17, y + 2, 26, y + 3), -1)
        p.shift((0, y, 1, y + 4), 1)
        p.shift((30, y, 31, y + 4), -1)
        p.gap((0, y, 31, y + 4), 'rubber', 0)
    p.fill((10, 12, 21, 20), 'cream', 5)
    p.fill((10, 12, 21, 13), 'cream', 6)
    p.fill((10, 19, 21, 20), 'cream', 3)
    p.fill((20, 12, 21, 20), 'cream', 4)
    p.ink((11, 13, 20, 19), 'red', 3)


def edd9(p):                    # a shelf of books
    p.fill((9, 0, 15, 16), 'red', x='465432')
    p.fill((9, 2, 15, 3), 'gold', x='465432')
    p.fill((9, 13, 15, 14), 'gold', x='465432')
    p.gap((9, 4, 15, 5), 'gold', 6)
    p.shift((9, 0, 15, 1), 1)
    p.cone((16, 0, 30, 16), 'green', '55544433')
    p.gap((18, 3, 27, 9), 'gold', 6)
    p.light((16, 0, 30, 16), 2, -1)
    p.fill((33, 0, 40, 16), 'blue', x='4654432')
    p.fill((33, 2, 40, 3), 'gold', x='4654432')
    p.fill((33, 13, 40, 14), 'gold', x='4654432')
    p.gap((33, 4, 40, 8), 'cream', 6)
    p.shift((33, 0, 40, 1), 1)
    p.fill((41, 9, 43, 16), 'orange', x='53')
    p.fill((44, 9, 53, 16), 'violet', x='54*32')
    p.gap((45, 10, 52, 15), 'cream', 6)
    p.fill((54, 9, 56, 16), 'teal', x='64')
    p.fill((41, 9, 56, 10), 'cream', 6, where='ink')
    p.dots('gold', 5, (41, 11), (42, 11), (41, 14), (42, 14), (54, 13), (55, 13))
    p.fill((0, 17, 72, 23), 'wood', y='765432')
    for x, n in ((8, 14), (30, 9), (50, 13)):
        p.shift((x, 19, x + n, 20), -1)
        p.shift((x + 5, 20, x + 5 + n // 2, 21), -1)
    for x in (0, 68):
        p.fill((x, 17, x + 4, 23), 'steel', x='6543')
        p.shift((x, 17, x + 4, 18), 1)
        p.shift((x, 22, x + 4, 23), -1)
        p.dots('steel', 1, (x + 1, 19), (x + 2, 21))
    p.fill((4, 18, 5, 23), 'wood', 1)
    p.fill((67, 18, 68, 23), 'wood', 1)


def eded(p):                    # biscuit tin
    p.fill((0, 0, 39, 24), 'red', 4)
    p.fill((2, 0, 37, 1), 'red', 6)
    p.fill((2, 1, 37, 2), 'red', 5)
    p.fill((2, 21, 37, 23), 'red', 3)
    p.fill((0, 0, 1, 24), 'red', 5)
    p.fill((38, 0, 39, 24), 'red', 2)
    p.fill((1, 0, 2, 23), 'gold', 5)
    p.fill((37, 0, 38, 23), 'gold', 3)
    p.fill((2, 8, 37, 9), 'gold', y='5')
    p.fill((2, 21, 37, 22), 'gold', y='4')
    p.fill((0, 23, 39, 24), 'red', 2)
    p.gap((15, 1, 25, 7), 'rubber', 1)
    p.gap((15, 1, 25, 3), 'rubber', 0)
    p.fill((17, 1, 23, 2), 'red', 3)
    p.fill((17, 6, 23, 7), 'red', 7)
    p.gap((3, 9, 36, 20), 'cream', 6)
    p.gap((3, 17, 36, 20), 'cream', 5)


def edf7(p):                    # mirror in a gilt frame
    p.fill(None, 'gold', 4)
    p.fill((0, 0, 32, 1), 'gold', 6)
    p.fill((0, 0, 1, 23), 'gold', 6)
    p.fill((0, 23, 32, 24), 'gold', 2)
    p.fill((31, 1, 32, 24), 'gold', 2)
    p.ink((2, 2, 30, 3), 'gold', 2)
    p.ink((2, 2, 3, 22), 'gold', 2)
    p.ink((2, 21, 30, 22), 'gold', 6)
    p.ink((29, 3, 30, 22), 'gold', 6)
    for y in range(3, 21):
        for x in range(3, 29):
            band = (x + y - 6) % 26
            s = 5 if 3 <= band < 9 or band in (11, 12) else 4 if y < 12 else 3
            p.px[y, x] = p.c('steel', s)
    p.fill((3, 3, 29, 4), 'steel', 2)
    p.fill((3, 4, 4, 21), 'steel', 2)
    p.ink((8, 8, 16, 16), 'steel', 7)


def ee01(p):                    # hanging lamp, green enamel
    p.cone((0, 0, 24, 7), 'green', '3466554432')
    p.glint((5, 0, 8, 4), 'green', 7)
    p.clear((0, 0, 3, 7))
    p.shift((3, 6, 21, 7), -1)
    p.fill((9, 7, 15, 24), 'gold', x='345742')
    p.fill((9, 7, 15, 8), 'gold', 2)
    p.fill((9, 23, 15, 24), 'gold', x='457642')
    p.cone((0, 24, 24, 39), 'green', '34566655444332')
    p.glint((2, 27, 7, 34), 'green', 7)
    p.shift((0, 34, 24, 35), 1)
    p.shift((0, 36, 24, 38), -1)
    p.cone((0, 38, 24, 39), 'glow', '3467766543')


def eda7(p):                    # long table
    p.fill((0, 0, 112, 8), 'teal', y='77654432')
    p.fill((0, 3, 112, 4), 'cream', y='4')
    p.shift((0, 0, 1, 8), 1)
    p.shift((111, 0, 112, 8), -1)
    for x, y in ((0, 0), (111, 0), (0, 7), (111, 7)):
        p.clear((x, y, x + 1, y + 1))
    for x in (8, 96):
        p.fill((x, 8, x + 8, 9), 'teal', 0)
        p.fill((x, 9, x + 8, 31), 'teal', x='47654432')
        p.shift((x, 9, x + 8, 10), -2, low=1)
        p.shift((x, 10, x + 8, 11), 1)
        p.ink((x, 30, x + 8, 32), 'rubber', x='45654332')
        p.fill((x, 30, x + 8, 31), 'rubber', x='45654332')


def eebf(p):                    # table with splayed legs
    p.fill((0, 0, 96, 8), 'teal', y='76144332')
    p.shift((0, 3, 96, 4), 1)
    p.fill((0, 2, 96, 3), 'cream', 3)
    p.shift((0, 0, 1, 8), 1)
    p.shift((95, 0, 96, 8), -1)
    for x, y in ((0, 0), (95, 0), (0, 7), (95, 7)):
        p.clear((x, y, x + 1, y + 1))
    p.fill((14, 8, 25, 9), 'teal', 0)
    p.fill((71, 8, 82, 9), 'teal', 0)
    p.runs((8, 9, 40, 40), 'teal', '65443')
    p.runs((48, 9, 88, 40), 'teal', '65443')
    # the narrow run is the side of the leg, in the shade
    for y in range(9, 40):
        on = [x for x in range(88) if p.bits[y, x]]
        left, right = [x for x in on if x < 44], [x for x in on if x >= 44]
        for run, side in ((left, 1), (right, 0)):
            if not run:
                continue
            for x in range(run[0], run[-1] + 1):
                if not p.bits[y, x]:
                    p.fill((x, y, x + 1, y + 1), 'teal', 0)
                    if side:
                        p.fill((x + 1, y, run[-1] + 1, y + 1), 'teal', 2)
                    else:
                        p.fill((run[0], y, x, y + 1), 'teal', 2)
    p.shift((8, 9, 88, 10), -1, low=1)
    p.ink((8, 37, 88, 40), 'rubber', 4)


def edb1(p):                    # locker
    p.fill(None, 'steel', 4)
    for y0, y1 in ((0, 40), (41, 64)):
        p.fill((0, y0, 1, y1), 'steel', 6)
        p.fill((22, y0, 23, y1), 'steel', 3)
        p.fill((23, y0, 24, y1), 'steel', 1)
        p.fill((0, y0, 23, y0 + 1), 'steel', 7)
        p.fill((0, y1 - 1, 24, y1), 'steel', 2)
        a, b = y0 + 3, y1 - 3                                 # pressed panel
        p.fill((2, a, 21, a + 1), 'steel', 3)
        p.fill((2, a, 3, b), 'steel', 3)
        p.fill((3, b - 1, 21, b), 'steel', 6)
        p.fill((20, a + 1, 21, b), 'steel', 6)
        p.fill((3, a + 1, 20, a + 2), 'steel', 5)
        p.fill((3, a + 1, 4, b - 1), 'steel', 5)
    p.gap((4, 9, 20, 17), 'steel', 0)                         # vents
    for y in (10, 13, 16):
        p.ink((5, y, 19, y + 1), 'steel', 6)
    p.stamp(7, 20, '65555554 53333354 54444454 43333333', on='cream')
    p.fill((16, 19, 23, 26), 'steel', 4)
    p.stamp(17, 20, '.665. 61114 61034 51103 .432.', on='steel')
    p.fill((0, 40, 24, 41), 'steel', 0)
    p.fill((8, 57, 16, 58), 'steel', 3)
    p.fill((9, 47, 15, 48), 'steel', 1)
    p.fill((9, 48, 15, 49), 'steel', 6)


def ede3(p):                    # blue painted table with turned legs
    p.fill((0, 0, 72, 8), 'blue', y='76514332')
    p.shift((0, 0, 1, 8), 1)
    p.shift((71, 0, 72, 8), -1)
    for x, y in ((0, 0), (1, 0), (0, 1), (71, 0), (70, 0), (71, 1)):
        p.clear((x, y, x + 1, y + 1))
    p.fill((0, 4, 72, 5), 'blue', 5)
    for x in (0, 64):
        p.fill((x, 8, x + 8, 9), 'blue', 0)
        p.cone((x, 9, x + 8, 40), 'blue', '46754332')
        p.glint((x + 1, 9, x + 3, 39), 'blue', 7)
        for y in (9, 14, 32):
            p.shift((x, y, x + 8, y + 1), 1)
        for y in (10, 15, 16, 31, 38, 39):
            p.shift((x, y, x + 8, y + 1), -1, low=1)


def ee0b(p):                    # bath with a shower
    p.ink((0, 0, 16, 8), 'steel', 5)
    p.light((0, 0, 16, 8), 2, -2)
    p.runs((8, 0, 15, 3), 'enamel', '66554')
    for y in range(8, 24):                                    # hose
        p.fill((1, y, 3, y + 1), 'steel', x='63' if y % 2 else '26')
    p.cone((0, 24, 4, 39), 'steel', '4753')
    p.shift((0, 24, 4, 25), 1)
    p.shift((0, 38, 4, 39), -2)
    for y, ramp in ((26, 'red'), (32, 'blue')):
        p.fill((4, y + 1, 5, y + 3), 'steel', 2)
        p.ink((5, y, 7, y + 4), ramp, y='6543')
    p.cone((0, 40, 104, 63), 'enamel', '5')
    for y, s in enumerate('77637666555555544443332'[:23]):
        p.fill((1, 40 + y, 103, 41 + y), 'enamel', int(s))
    p.fill((0, 41, 104, 43), 'enamel', y='76')
    p.shift((98, 41, 101, 63), -1)
    p.shift((101, 41, 104, 63), -2)
    p.fill((0, 43, 1, 63), 'enamel', 5)
    p.glint((1, 41, 7, 48), 'enamel', 7)
    p.glint((2, 41, 5, 45), 'enamel', 7)
    p.clear((0, 40, 1, 41))
    p.clear((103, 40, 104, 41))
    p.clear((0, 62, 1, 64))
    p.clear((103, 62, 104, 64))
    p.ink((1, 62, 103, 63), 'enamel', 1)
    p.fill((2, 63, 102, 65), 'enamel', 0)
    p.ink((0, 65, 104, 72), 'enamel', y='5443321')
    p.ink((98, 65, 104, 72), 'enamel', y='4332210')
    p.ink((2, 65, 3, 71), 'enamel', 6)


def ee15(p):                    # wall cupboard, cream paint, brass knobs
    p.fill(None, 'cream', 4)
    p.fill((0, 0, 48, 1), 'cream', 6)
    p.fill((0, 1, 1, 31), 'cream', 6)
    p.fill((0, 31, 48, 32), 'cream', 2)
    p.fill((47, 1, 48, 32), 'cream', 2)
    p.fill((3, 3, 45, 29), 'cream', 2)
    p.dots('cream', 5, (1, 1), (2, 2), (45, 29), (46, 30))
    p.dots('cream', 3, (46, 1), (45, 2), (1, 30), (2, 29))
    for x0, x1 in ((4, 23), (24, 44)):
        p.fill((x0, 4, x1, 28), 'cream', 5)
        p.bevel((x0, 4, x1, 28), 1, -1)
        a, b = x0 + 4, x1 - 4                                 # panel
        p.fill((a, 8, b, 24), 'cream', 4)
        p.fill((a, 8, b, 9), 'cream', 2)
        p.fill((a, 8, a + 1, 24), 'cream', 2)
        p.fill((a + 1, 23, b, 24), 'cream', 6)
        p.fill((b - 1, 9, b, 24), 'cream', 6)
    p.fill((23, 4, 24, 28), 'cream', 0)
    knob5(p, 17, 13)
    knob5(p, 25, 13)


def ee3d(p):                    # strip light
    p.fill((9, 0, 111, 7), 'green', y='7654432')
    p.fill((9, 7, 111, 8), 'glow', 2)
    for x in (4, 112):
        p.ink((x, 0, x + 4, 13), 'green', x='6543')
        p.shift((x, 11, x + 4, 13), -1)
        p.shift((x, 0, x + 4, 1), 1)
    p.fill((8, 0, 9, 7), 'green', 1)
    p.fill((111, 0, 112, 7), 'green', 1)
    p.fill((8, 7, 9, 13), 'rubber', 1)
    p.fill((111, 7, 112, 13), 'rubber', 1)
    p.stamp(12, 1, '.1. 164 153 .4.', on='green')
    p.dots('red', 6, (13, 2))
    p.dots('red', 4, (13, 3))
    p.fill((9, 8, 111, 13), 'glow', y='46764')
    p.fill((9, 8, 12, 13), 'steel', y='45643')
    p.fill((108, 8, 111, 13), 'steel', y='45643')
    p.fill((12, 9, 14, 12), 'glow', 4)
    p.fill((106, 9, 108, 12), 'glow', 4)
    p.clear((8, 12, 10, 13), 'gap')
    p.clear((110, 12, 112, 13), 'gap')


def ee47(p):                    # sash window: the town at night
    p.fill(None, 'enamel', 5)
    p.fill((0, 0, 32, 1), 'enamel', 7)
    p.fill((0, 1, 1, 38), 'enamel', 7)
    p.fill((31, 1, 32, 38), 'enamel', 3)
    p.fill((2, 2, 30, 3), 'enamel', 2)
    p.fill((2, 2, 3, 38), 'enamel', 2)
    p.fill((3, 3, 29, 4), 'enamel', 4)
    p.fill((3, 3, 4, 36), 'enamel', 4)
    p.fill((28, 4, 29, 36), 'enamel', 6)
    p.fill((29, 3, 30, 38), 'enamel', 4)
    for y0, y1, tones in ((4, 16, '011222233334'), (18, 36, '122233334444555666')):
        for y, s in zip(range(y0, y1), tones):
            p.fill((4, y, 28, y + 1), 'glass', int(s))
        p.fill((4, y0, 5, y1), 'glass', 0)
    p.fill((4, 18, 28, 19), 'glass', 0)
    p.dots('glass', 7, (7, 6), (22, 13))
    p.dots('glass', 5, (15, 6), (18, 14), (7, 21), (25, 9))
    p.stamp(21, 5, '.66. 6776 6777 .66.', on='cream')         # moon
    roofs = [31, 31, 30, 30, 31, 31, 32, 32, 29, 29, 32, 31, 30, 29, 30, 31, 32, 32, 30, 30, 30, 31, 31, 32]
    for x, y in enumerate(roofs):
        p.fill((4 + x, y, 5 + x, 36), 'glass', 1)
    p.dots('glow', 4, (6, 33), (7, 33), (17, 33), (23, 33), (24, 33))
    p.dots('glow', 3, (6, 34), (7, 34), (17, 34), (23, 34), (24, 34))
    p.ink((6, 9, 15, 15), 'glass', 7)
    p.ink((14, 25, 22, 31), 'glass', 7)
    p.fill((0, 16, 32, 17), 'enamel', 7)
    p.fill((2, 17, 30, 18), 'enamel', 3)
    p.fill((31, 16, 32, 18), 'enamel', 3)
    p.fill((3, 36, 29, 37), 'enamel', 6)
    p.fill((2, 37, 30, 38), 'enamel', 3)
    p.fill((0, 38, 32, 39), 'enamel', 7)
    p.fill((0, 39, 32, 40), 'enamel', 2)


def ee51(p):                    # telephone
    p.ink((0, 0, 16, 7), 'teal', 6)
    p.cone((0, 3, 16, 4), 'teal', '5677665')
    p.ink((0, 5, 5, 7), 'teal', y='54')
    p.ink((11, 5, 16, 7), 'teal', y='43')
    p.gap((5, 5, 11, 7), 'teal', 1)
    p.clear((6, 5, 10, 6), 'gap')
    p.ink((5, 6, 11, 8), 'teal', y='54')
    p.cone((0, 8, 16, 16), 'teal', '56555443')
    p.shift((0, 8, 16, 9), 1)
    p.stamp(4, 9, '..5665.. .614715. 61677516 .716615. ..5554..', on='cream')
    p.stamp(6, 10, '.0..0. ..33.. .0..0.', on='rubber')
    p.dots('red', 4, (7, 11), (8, 11))
    p.shift((2, 14, 14, 15), -1)
    p.ink((0, 15, 16, 16), 'rubber', 4)


def ee5b(p):                    # toilet, primrose china
    p.cone((0, 0, 24, 16), 'prim', '4566666555443')
    p.shift((3, 0, 21, 1), 1)
    p.shift((1, 3, 23, 4), -2)
    p.ink((2, 4, 22, 5), 'prim', 7)
    p.shift((0, 12, 24, 14), -1)
    p.shift((0, 14, 24, 16), -2)
    p.stamp(15, 4, '.6. 57766543 .32.'.replace('57766543', '577665'), on='steel')
    p.fill((5, 16, 19, 17), 'prim', 0)
    p.cone((0, 17, 24, 19), 'prim', '5677766655443')
    p.shift((0, 18, 24, 19), -2)
    p.fill((1, 19, 23, 20), 'prim', 0)
    p.cone((0, 20, 24, 30), 'prim', '4566666555443')
    p.shift((1, 20, 23, 21), 1)
    p.glint((0, 21, 4, 25), 'prim', 7)
    p.shift((0, 26, 24, 28), -1)
    p.shift((0, 28, 24, 30), -2)
    p.cone((0, 30, 24, 40), 'prim', '34566554433')
    p.fill((9, 30, 17, 31), 'prim', 1)
    p.glint((5, 32, 11, 39), 'prim', 7)
    p.shift((5, 31, 19, 32), -1)
    p.shift((0, 39, 24, 40), -2)


def ee65(p):                    # wash basin on a pedestal
    p.cone((0, 0, 32, 16), 'prim', '4566666665555443')
    p.shift((1, 0, 31, 1), 1)
    p.glint((0, 1, 5, 11), 'prim', 7)
    p.shift((3, 3, 32, 4), -2)
    p.ink((3, 4, 31, 5), 'prim', 7)
    p.shift((0, 11, 32, 13), -1)
    p.shift((0, 13, 32, 15), -2)
    p.shift((0, 15, 32, 16), -3, low=1)
    p.fill((10, 16, 22, 17), 'prim', 0)
    p.cone((8, 17, 24, 40), 'prim', '3566655443')
    p.glint((8, 18, 12, 39), 'prim', 7)
    p.shift((8, 17, 24, 18), -2)
    p.shift((8, 31, 24, 32), -1)
    p.shift((8, 38, 24, 39), -1)
    p.shift((8, 39, 24, 40), -2)


def ee6f(p):                    # weight bench
    p.cone((0, 2, 24, 21), 'steel', '344433322')
    p.glint((3, 3, 20, 20), 'steel', 1)
    p.light((0, 2, 24, 21), 2, -1)
    for y in range(4, 19):      # the lit side of the inner rings
        for x in range(4, 19):
            if p.bits[y, x] and (not p.bits[y, x - 1] or not p.bits[y - 1, x]) and x + y < 22:
                p.move(x, y, 2)
    p.fill((9, 9, 14, 14), 'steel', 5)
    p.stamp(9, 9, '.565. 57764 67654 56543 .443.', on='steel')
    p.fill((8, 22, 16, 48), 'steel', x='65555432')
    p.ink((9, 22, 12, 48), 'grey', 1)
    p.ink((8, 22, 16, 23), 'steel', x='77665543')
    p.fill((8, 47, 16, 48), 'rubber', 3)
    p.ink((0, 26, 8, 32), 'red', y='754432')
    p.fill((16, 26, 17, 32), 'steel', 1)
    p.ink((17, 25, 96, 40), 'red', 4)
    p.fill((16, 24, 96, 26), 'red', 4, where='ink')
    p.ink((17, 26, 82, 27), 'red', 7)
    p.ink((17, 27, 82, 28), 'red', 5)
    p.ink((17, 30, 80, 31), 'red', 3)
    p.ink((17, 31, 80, 32), 'red', 2)
    p.light((78, 26, 96, 40), 2, -2)
    for x in (37, 57):          # seams of the padding
        p.fill((x, 27, x + 1, 31), 'red', 2)
        p.fill((x + 1, 27, x + 2, 31), 'red', 6)
    p.fill((64, 33, 72, 48), 'steel', x='65555432')
    p.ink((65, 33, 68, 48), 'grey', 1)
    p.fill((64, 32, 72, 33), 'steel', 1)
    p.fill((64, 47, 72, 48), 'rubber', 3)
    p.cone((24, 35, 40, 48), 'steel', '345543322')            # weights
    p.glint((24, 37, 30, 47), 'steel', 7)
    p.clear((24, 35, 27, 38), 'gap')
    p.fill((32, 36, 34, 37), 'grey', 0)
    p.fill((26, 40, 38, 41), 'grey', 0)
    p.fill((25, 43, 39, 44), 'grey', 0)
    p.ink((26, 41, 38, 42), 'steel', y='6')
    p.ink((25, 44, 39, 45), 'steel', y='6')
    p.shift((24, 46, 40, 48), -1, low=1)
    p.clear((24, 38, 26, 44), 'gap')


def ee79(p):                    # street map on the wall
    p.fill(None, 'leaf', 5)
    for x0, y0, x1, y1 in ((9, 1, 18, 5), (12, 6, 15, 9), (19, 9, 23, 11), (23, 4, 31, 11), (5, 7, 11, 11),
                           (18, 14, 23, 18), (1, 2, 7, 6)):
        p.gap((x0, y0, x1, y1), 'cream', 5)
    p.gap((24, 12, 31, 19), 'leaf', 4)
    p.gap((1, 1, 5, 3), 'leaf', 4)
    p.gap((25, 2, 29, 4), 'blue', 6)                          # a lake
    p.gap((26, 4, 30, 6), 'blue', 6)
    p.gap((24, 3, 25, 4), 'blue', 6)
    p.gap((25, 4, 26, 5), 'blue', 5)
    p.ink((1, 1, 31, 18), 'red', 4)
    p.ink((1, 11, 26, 14), 'orange', 5)
    p.fill((1, 17, 16, 23), 'cream', 6)
    p.fill((15, 17, 16, 23), 'cream', 3)
    p.fill((1, 17, 16, 18), 'cream', 3)
    p.ink((1, 18, 15, 22), 'blue', 1)
    p.fill((18, 19, 31, 23), 'cream', 6)
    p.fill((18, 19, 31, 20), 'cream', 3)
    p.fill((18, 19, 19, 23), 'cream', 3)
    p.ink((19, 20, 31, 22), 'grey', 1)
    p.fill((0, 0, 32, 1), 'wood', 6)
    p.fill((0, 0, 1, 24), 'wood', 6)
    p.fill((0, 23, 32, 24), 'wood', 3)
    p.fill((31, 1, 32, 24), 'wood', 3)


def ee83(p):                    # scoreboard of the pool table
    p.fill(None, 'teal', 1)
    p.fill((0, 0, 40, 1), 'wood', 7)
    p.fill((0, 0, 1, 16), 'wood', 6)
    p.fill((0, 15, 40, 16), 'wood', 3)
    p.fill((39, 1, 40, 16), 'wood', 3)
    p.fill((1, 1, 39, 2), 'teal', 0)
    p.fill((1, 7, 39, 8), 'wood', 4)
    p.fill((1, 8, 39, 9), 'wood', 2)
    p.fill((30, 1, 31, 7), 'teal', 0)
    p.fill((30, 9, 31, 15), 'teal', 0)
    p.ink((1, 2, 39, 3), 'cream', 6)
    p.ink((1, 13, 39, 14), 'cream', 6)
    p.ink((1, 5, 39, 6), 'gold', 4)
    p.ink((1, 10, 39, 11), 'gold', 4)
    for x, y, ramp in ((6, 5, 'red'), (33, 5, 'red'), (26, 10, 'gold'), (34, 10, 'gold')):
        p.fill((x, y - 1, x + 1, y + 2), ramp, y='765')
        p.fill((x + 1, y - 1, x + 2, y + 2), ramp, y='543')


def ee8d(p):                    # rack of cues
    for x, ramp in ((1, 'mahog'), (6, 'blue'), (9, 'green'), (14, 'red')):
        p.ink((x, 7, x + 1, 8), 'teal', 6)
        p.ink((x, 8, x + 1, 10), 'cream', 7)
        p.ink((x, 10, x + 1, 36), 'cream', 5)
        p.ink((x, 36, x + 1, 56), 'wood', 6)
        a = x - 1 if p.bits[60, x - 1] else x
        p.ink((a, 56, a + 1, 88), ramp, 6)
        p.ink((a + 1, 56, a + 2, 88), ramp, 3)
        for y in (56, 60, 78):
            p.ink((a, y, a + 2, y + 1), 'gold', x='74')
        p.ink((a, 61, a + 2, 64), 'cream', x='64')
        p.ink((a, 85, a + 2, 88), 'rubber', x='53')
    p.ink((0, 88, 16, 96), 'wood', y='7765432')
    p.fill((0, 92, 16, 93), 'wood', 3)
    p.fill((0, 93, 16, 94), 'wood', 5)


def ee97(p):                    # bed
    p.fill((0, 0, 8, 16), 'wood', x='64444315')
    p.fill((0, 0, 6, 1), 'wood', 7)
    p.fill((1, 1, 5, 2), 'wood', 2)
    p.fill((1, 14, 5, 15), 'wood', 6)
    p.fill((0, 15, 6, 16), 'wood', 3)
    p.fill((2, 4, 4, 12), 'wood', 5)
    p.clear((6, 0, 8, 1))
    p.clear((6, 15, 8, 16))
    p.cone((8, 8, 32, 16), 'cream', '5677766655443')          # pillow
    p.shift((8, 8, 32, 9), 1)
    p.shift((8, 13, 32, 14), -1)
    p.shift((8, 14, 32, 16), -2)
    p.dots('cream', 4, (12, 11), (13, 10), (14, 10), (26, 11), (25, 12), (24, 12))
    p.fill((0, 16, 32, 17), 'cream', 0)
    p.fill((0, 17, 31, 24), 'cream', y='7666543')             # ticking
    for x in range(3, 31, 5):
        p.fill((x, 18, x + 1, 23), 'blue', y='55554')
    p.fill((0, 24, 32, 25), 'wood', 0)
    p.fill((0, 25, 31, 32), 'wood', y='7544432')
    p.fill((2, 26, 29, 27), 'wood', 2)
    p.clear((0, 31, 1, 32))
    p.fill((31, 17, 32, 32), 'grey', 0)
    p.cone((32, 8, 40, 32), 'enamel', '46776543')             # turned sheet
    p.light((32, 8, 40, 10), 1, 0)
    for y in (13, 19, 25):
        p.shift((34, y, 38, y + 1), -1)
    p.shift((32, 29, 40, 32), -1)
    p.fill((40, 11, 112, 32), 'red', y='754444*32')           # blanket
    p.clear((111, 11, 112, 12))
    for y, s in ((15, '6'), (16, '5'), (26, '5')):
        p.fill((40, y, 112, y + 1), 'cream', int(s) - 1)
    p.fill((40, 17, 112, 18), 'red', 2)
    for x in range(48, 112, 16):                              # folds
        for y in range(12, 31):
            p.move(x + (y > 20), y, -1)
            p.move(x + 1 + (y > 20), y, 1)
    p.fill((40, 12, 42, 32), 'red', x='12')
    p.shift((110, 12, 112, 32), -1)
    for x in (0, 104):
        p.cone((x, 32, x + 8, 40), 'steel', '36654432')
        p.glint((x + 1, 32, x + 2, 38), 'steel', 7)
        p.shift((x, 32, x + 8, 33), -2, low=1)
        p.ink((x, 37, x + 8, 40), 'rubber', y='543')


def eea1(p):                    # television
    p.fill(None, 'mahog', 5)
    p.fill((0, 0, 32, 1), 'mahog', 7)
    p.fill((0, 1, 1, 23), 'mahog', 6)
    p.fill((0, 23, 32, 24), 'mahog', 2)
    p.fill((31, 1, 32, 24), 'mahog', 3)
    p.fill((4, 1, 18, 2), 'mahog', 4)
    p.fill((9, 21, 21, 22), 'mahog', 4)
    p.fill((3, 2, 22, 3), 'mahog', 3)
    p.fill((2, 3, 3, 20), 'mahog', 3)
    p.fill((22, 3, 23, 21), 'mahog', 6)
    p.fill((3, 21, 22, 22), 'mahog', 6)
    p.gap((3, 3, 23, 21), 'glass', 1)
    p.fill((4, 4, 21, 20), 'glass', 2)
    p.fill((6, 5, 19, 18), 'glass', 3)
    p.fill((4, 4, 5, 5), 'glass', 1)
    p.fill((20, 4, 21, 5), 'glass', 1)
    p.fill((4, 19, 5, 20), 'glass', 1)
    p.fill((20, 19, 21, 20), 'glass', 1)
    p.ink((7, 8, 16, 17), 'glass', 7)
    p.dots('glass', 5, (14, 8), (15, 8), (7, 16), (12, 8))
    p.fill((25, 1, 31, 8), 'rubber', 2)                       # buttons
    p.fill((25, 1, 31, 2), 'rubber', 0)
    p.ink((25, 2, 31, 7), 'gold', 6)
    p.ink((29, 4, 31, 7), 'red', 6)
    p.fill((25, 8, 31, 9), 'mahog', 6)
    p.fill((25, 9, 31, 23), 'wood', 1)
    p.ink((25, 9, 31, 23), 'cream', 3)
    p.ink((25, 9, 31, 10), 'cream', 4)


def chair(p, seat, back):
    for x in (0, 16):
        p.cone((x, 0, x + 8, 48), 'red', '356543')
        for y in range(48):
            if p.bits[y, x + 3] and (y == 0 or not p.bits[y - 1, x + 3]):
                p.shift((x, y, x + 8, y + 1), 1)
        p.shift((x, 46, x + 8, 48), -1)
    x0, x1 = seat
    p.fill((x0, 24, x1, 25), 'red', 0, where='ink')
    p.ink((x0, 25, x1, 32), 'red', y='7654432')
    front = x1 - 1 if back == 0 else x0
    p.ink((front, 26, front + 1, 31), 'red', 6 if back else 2)
    p.ink((8, 37, 16, 40), 'red', y='641')


def eeab(p):                    # chair, back on the left
    chair(p, (8, 24), 0)


def eeb5(p):                    # chair, back on the right
    chair(p, (0, 16), 16)


def eed3(p):                    # pool table
    p.fill((0, 0, 136, 1), 'green', 5)
    p.fill((0, 1, 136, 7), 'mahog', y='765443')
    p.fill((0, 7, 136, 8), 'mahog', 1)
    for x in range(12, 128, 8):                               # sights
        p.dots('cream', 7, (x, 3), (x + 1, 3))
        p.dots('cream', 4, (x, 4), (x + 1, 4))
    for x0, x1 in ((0, 8), (64, 72), (128, 136)):             # brass pockets
        p.fill((x0, 0, x1, 7), 'gold', y='7655432')
        p.fill((x0 + 1, 1, x1 - 1, 5), 'rubber', y='0011')
        p.fill((x0, 0, x0 + 1, 7), 'gold', 6)
        p.fill((x1 - 1, 1, x1, 7), 'gold', 3)
    p.fill((8, 8, 128, 24), 'mahog', y='6555444*3332')
    p.cone((0, 8, 8, 15), 'gold', '5432')
    p.gap((2, 8, 8, 14), 'rubber', 1)
    p.cone((128, 8, 136, 15), 'gold', '65432')
    p.gap((128, 8, 134, 14), 'rubber', 1)
    p.clear((0, 14, 2, 15), 'gap')
    p.clear((134, 14, 136, 15), 'gap')
    p.gap((8, 13, 128, 15), 'mahog', 1)
    p.gap((8, 8, 56, 13), 'mahog', 1)
    p.gap((64, 8, 112, 13), 'mahog', 1)
    p.gap((56, 8, 66, 13), 'mahog', 1)
    p.gap((112, 8, 128, 13), 'mahog', 1)
    for x, ramp in ((48, 'red'), (55, 'gold'), (113, 'cream'), (120, 'red')):   # balls in the trays
        p.fill((x, 9, x + 5, 14), 'rubber', 0)
        p.stamp(x, 9, '.553. 56743 55543 44332 .222.', on=ramp)
    p.fill((8, 18, 128, 19), 'mahog', 6)
    p.fill((8, 19, 128, 20), 'mahog', 3)
    p.fill((8, 23, 128, 24), 'mahog', 1)
    for x in (32, 64, 96):
        p.fill((x, 20, x + 1, 23), 'mahog', 2)
        p.fill((x + 1, 20, x + 2, 23), 'mahog', 5)
    for x in (8, 120):
        for y0 in (24, 32):
            p.cone((x, y0, x + 8, y0 + 8), 'mahog', '35665432')
            p.glint((x, y0, x + 8, y0 + 8), 'mahog', 7)
            p.clear((x, y0, x + 1, y0 + 1))
            p.clear((x + 7, y0, x + 8, y0 + 1))
            p.clear((x, y0 + 7, x + 1, y0 + 8))
            p.clear((x + 7, y0 + 7, x + 8, y0 + 8))
            p.shift((x, y0, x + 8, y0 + 1), -2, low=1)
            p.shift((x, y0 + 7, x + 8, y0 + 8), -2, low=1)
            p.shift((x, y0 + 1, x + 8, y0 + 2), 1)
        p.fill((x + 1, 31, x + 7, 32), 'gold', x='467532')


def eef4(p):                    # fire bucket
    p.runs((0, 0, 24, 9), 'steel', '6')
    p.ink((0, 0, 7, 8), 'steel', 7)
    p.ink((14, 1, 24, 8), 'steel', 4)
    p.ink((9, 2, 14, 4), 'wood', y='64')
    p.cone((0, 9, 24, 24), 'red', '4566555444332')
    p.shift((2, 9, 21, 10), 2)
    p.shift((2, 9, 21, 10), 1)
    p.shift((2, 10, 21, 11), -1)
    p.gap((4, 10, 19, 18), 'cream', 7)
    p.glint((3, 18, 6, 23), 'red', 7)
    p.shift((2, 19, 21, 20), 1)
    p.shift((2, 20, 21, 21), -1)
    p.shift((2, 23, 21, 24), -2)


def eefe(p):                    # fire extinguisher
    p.ink((0, 0, 24, 11), 'steel', 4)
    p.light((0, 0, 24, 11), 2, -2)
    p.cone((0, 5, 9, 11), 'rubber', '56543')                  # hose
    p.ink((6, 3, 22, 4), 'steel', 6)
    p.ink((9, 4, 20, 5), 'steel', 4)
    p.ink((9, 5, 20, 6), 'steel', 5)
    p.ink((9, 6, 20, 7), 'steel', 3)
    p.ink((22, 1, 24, 9), 'rubber', 5)
    p.cone((9, 8, 24, 39), 'red', '3566554443322')
    p.cone((8, 13, 24, 38), 'red', '3566554443322')
    p.cone((9, 38, 24, 39), 'red', '2333332222')
    p.glint((9, 10, 12, 37), 'red', 7)
    p.fill((11, 8, 20, 9), 'gold', 4, where='ink')
    p.fill((13, 16, 21, 25), 'cream', 6)
    p.fill((13, 16, 21, 17), 'cream', 7)
    p.fill((20, 16, 21, 25), 'cream', 4)
    p.fill((13, 24, 21, 25), 'cream', 4)
    p.ink((14, 17, 20, 24), 'red', 3)
    p.fill((9, 28, 23, 29), 'gold', x='357765*432')
    p.shift((8, 36, 24, 38), -1)


def ef08(p):                    # ladder
    for y in (0, 25):
        p.ink((0, y, 120, y + 7), 'teal', y='7665543')
        p.shift((0, y, 2, y + 7), 1)
        p.shift((118, y, 120, y + 7), -2)
        for x in range(8, 120, 16):                           # rivets
            p.dots('steel', 7, (x + 3, y + 2))
            p.dots('teal', 2, (x + 4, y + 3), (x + 3, y + 3))
    for x in range(8, 120, 16):
        p.fill((x + 1, 7, x + 7, 25), 'teal', x='476543')
        p.fill((x + 1, 7, x + 7, 8), 'teal', 1)
        p.fill((x + 1, 8, x + 7, 9), 'teal', x='254321')
        p.fill((x + 1, 24, x + 7, 25), 'teal', x='365432')


def eedd(p):                    # the brass pole
    p.fill(None, 'gold', x='24677532')
