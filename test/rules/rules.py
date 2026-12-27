#!/usr/bin/env python3
"""Compares the rules and the menus in src/play/ with the original.

usage: rules.py [LIST ...]      names in test/rules/lists/, without .list. All with no name.
       rules.py --random N [FIRST]   N lists of random controls, from seed FIRST

The original runs in Pinesy's 48K Spectrum, from the bytes of original/ISF.TAP
(original.lua). The rules run on this computer (host.c). Both take the controls
from the same list and write the same lines:

  T n ...   the state after tick n of a game: player, room, energy, lives,
            enemies, pockets, and a sum of all object places
  R n sum   the first time that the player can move in a room, and a sum of the
            pixels of rows 8 to 23
  L n b d   tick n came before the original was ready to move the player. b is 1
            when it had read the controls since the tick before, 2 when the tick
            came inside another one after the sound of a touch, and d counts its
            moves without a wait, or the touches. The rules take these ticks from the log
  F n f     tick n was in frame f
  C ...     how the game's own clock (cost.c) compares with the L and F lines.
            It is close, and not equal: the original's time depends on the beam
  Sn        a sound
  X row t   the text of the window or of the screen, when a FIRE or DROP or ANY
            line says that the game waits for a key

ISF_PIXELS=1 adds the pixels to an R line: P line, 32 bytes.

Environment: PINESY, the emulator, and SPECTRUM_ROMS, a folder with MAME's
spectrum.zip. Both have the places of this computer as default. The logs of a
list that is not equal stay in build/test/.
"""
import concurrent.futures
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'build', 'test')
TAP = os.path.join(ROOT, 'original', 'ISF.TAP')
PINESY = os.environ.get('PINESY', '/Applications/Pinesy.app/Contents/MacOS/Pinesy')
ROMS = os.environ.get('SPECTRUM_ROMS') or sys.exit('SPECTRUM_ROMS is not set: the folder with spectrum.zip')
HOST = os.path.join(OUT, 'host')


def build():
    os.makedirs(OUT, exist_ok=True)
    src = [os.path.join(ROOT, 'src', n) for n in ('play/options.c', 'play/menu.c', 'play/over.c', 'game/state.c')]
    clock = [os.path.join(OUT, 'cost.o')]
    names = [f'-D{n}=game_{n}' for n in ('clock_start', 'clock_hold', 'clock_spend', 'clock_rest')]
    subprocess.run(['cc', '-O1', '-Wall', '-Wextra', '-I', os.path.join(ROOT, 'src'), '-c', '-o', clock[0],
                    os.path.join(ROOT, 'src', 'play', 'cost.c')] + names, check=True)
    subprocess.run(['cc', '-O1', '-g', '-Wall', '-Wextra', '-fsanitize=address,undefined', '-I', os.path.join(ROOT, 'src'),
                    '-o', HOST, os.path.join(HERE, 'host.c')] + src + clock, check=True)


def original(path, log):
    with tempfile.TemporaryDirectory(dir=OUT) as w:
        env = dict(os.environ, ISF_LIST=path, ISF_LOG=log, ISF_TAP=TAP, SDL_VIDEODRIVER='dummy')
        subprocess.run(['timeout', '-k', '5', '90', PINESY, '--', 'spectrum', '-rompath', ROMS, '-video', 'none', '-sound', 'none',
                        '-nothrottle', '-skip_gameinfo', '-noplugins', '-autoboot_script', os.path.join(HERE, 'original.lua'),
                        '-autoboot_delay', '0', '-cfg_directory', w, '-nvram_directory', w, '-snapshot_directory', w],
                       env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return open(log).read().splitlines() if os.path.exists(log) else []


def compare(path):
    name = os.path.splitext(os.path.basename(path))[0]
    log = os.path.join(OUT, name + '.original')
    a = [x for x in original(path, log) if x[:2] not in ('L ', 'F ')]
    run = subprocess.run([HOST, TAP, path, log], capture_output=True, text=True)
    b = run.stdout.splitlines()
    clock = ''.join(x[1:] for x in b if x.startswith('C '))
    b = [x for x in b if not x.startswith('C ')]
    with open(os.path.join(OUT, name + '.ours'), 'w') as f:
        f.write(run.stdout + run.stderr)
    rooms = {w.split()[5] for w in a if w.startswith('T ')}
    for i in range(max(len(a), len(b))):
        x, y = a[i] if i < len(a) else 'nothing', b[i] if i < len(b) else 'nothing'
        if x != y:
            return False, f'{name}: DIFFERENT at line {i + 1}\n  original {x}\n  ours     {y}'
    events = {k: sum(x.startswith(k) for x in a) for k in ("S", "FIRE", "DROP")}
    if not a or a[-1] not in ('DONE', 'MENU') or run.stderr:
        return False, f'{name}: DIFFERENT END, original {a[-1:]}, ours {b[-1:]}'
    os.remove(log)
    os.remove(log[:-8] + 'ours')
    return True, f'{name}: equal, {len(a)} lines, {len(rooms)} rooms, {events["S"]} sounds, {events["FIRE"]} texts, {events["DROP"]} lists, {a[-1]}. Clock:{clock}'


def random_list(seed):
    """Random controls. Now and then the player is put in another room, and the
    way through the options, which a `set` starts and ends by itself, draws it."""
    r = random.Random(seed)
    lines, n = [], 0
    while n < 6000:
        if r.random() < 0.12:
            pockets = [r.choice((0, 0, 1, 2, 3, 4, 5, 6, 8, r.randint(1, 31))) for _ in range(5)]
            lines += [f'set room {r.randint(1, 41)} x {r.randint(5, 230)} y {r.choice((160, r.randint(70, 160)))} '
                      f'energy {r.choice((20, 20, 3))} pockets ' + ' '.join(map(str, pockets))]
        elif r.random() < 0.15:
            what = r.choice(('F', 'D10 F', 'D26 F', 'D40 F', 'D26 F', 'F'))
            lines += ['keys F 1', 'window ' + what]
            n += 1
        k = r.choice(('R', 'R', 'L', 'L', 'RU', 'LU', 'U', '-', 'LR'))
        t = r.choice((1, 2, 5, 20, 40, 80))
        lines.append(f'keys {k} {t}')
        n += t
    # the lists of a drop: one key for each time that one can open
    lines += ['drop ' + r.choice('1f') for _ in range(400)] + ['window D50 F'] * 60
    path = os.path.join(OUT, f'random-{seed}.list')
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    return path


def main():
    build()
    args = sys.argv[1:]
    if args[:1] == ['--random']:
        first = int(args[2]) if len(args) > 2 else 1
        paths = [random_list(s) for s in range(first, first + int(args[1]))]
    else:
        lists = os.path.join(HERE, 'lists')
        names = args or sorted(n[:-5] for n in os.listdir(lists) if n.endswith('.list'))
        paths = [os.path.join(lists, n + '.list') for n in names]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        done = list(pool.map(compare, paths))
    for _, text in done:
        print(text)
    if args[:1] == ['--random']:
        for path, (good, _) in zip(paths, done):
            if good:
                os.remove(path)
    sys.exit(0 if all(good for good, _ in done) else 1)


if __name__ == '__main__':
    main()
