#!/usr/bin/env python3
"""Compares the game on the Next with the rules on this computer.

usage: next.py [LIST ...]       names in lists/ here or in test/rules/lists/, without .list. All with no name.

The release build runs in Pinesy, from the SD card, with the controls of the
list on its keyboard ports (next.lua). test/rules/host runs the same rules with
the game's own clock. Both write a line for each tick, and these must be equal.
test/rules/rules.py compares the rules with the original.

The last numbers are the frames from the first to the last tick, here and in
the original: the time that the game takes. A new room and a sound are quicker
or slower by some frames here, and the clock counts only ticks that follow each
other.

Environment: PINESY_HARNESS, the folder of pinesy-harness, and
PINESY_HARNESS_IMAGES, a folder for the copies of the SD card. Both
must be set.
"""
import concurrent.futures
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'test', 'rules'))
import rules  # noqa: E402

HARNESS = os.environ.get('PINESY_HARNESS') or sys.exit('PINESY_HARNESS is not set: the folder of pinesy-harness')
IMAGES = os.environ.get('PINESY_HARNESS_IMAGES') or sys.exit('PINESY_HARNESS_IMAGES is not set: a folder for the SD cards')
BUILD = os.path.join(ROOT, 'build', 'release')
OUT = os.path.join(rules.OUT, 'next')
LISTS = (os.path.join(HERE, 'lists'), os.path.join(ROOT, 'test', 'rules', 'lists'))


def scenario(name, seconds, more=''):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.scn')
    with open(path, 'w') as f:
        f.write(f'''put {BUILD}/ISF.nex /isf/ISF.nex
put {rules.TAP} /isf/ISF.TAP
autostart .cd "/isf"
autostart .nexload ISF.nex
no-network
mame -nothrottle
seconds {seconds}
timeout {max(90, seconds // 2)}
{more}''')
    return path


def run(name, seconds, probe, env, more=''):
    """One run. Returns the folder with what it wrote."""
    e = dict(os.environ, PINESY_HARNESS_PROBE=os.path.join(HERE, probe), PINESY_HARNESS_RUNS=OUT,
             PINESY_HARNESS_IMAGES=IMAGES, ISF_MAP=os.path.join(BUILD, 'tmp', 'ISF.map'), **env)
    subprocess.run([sys.executable, os.path.join(HARNESS, 'run.py'), scenario(name, seconds, more)], env=e,
                   stdout=subprocess.DEVNULL)
    folder = os.path.join(OUT, name, 'latest')
    image = os.path.join(folder, 'sd.img')
    if os.path.islink(image) and os.path.exists(image):
        os.remove(os.path.realpath(image))
    return folder


def frames(lines):
    """Frames between ticks that follow each other, by tick."""
    at = {int(x.split()[1]): int(x.split()[2]) for x in lines if x.startswith('F ')}
    return {n: at[n + 1] - at[n] for n in at if n + 1 in at}


def compare(name):
    path = next(p for p in (os.path.join(d, name + '.list') for d in LISTS) if os.path.exists(p))
    log = os.path.join(OUT, name + '.next')
    os.makedirs(OUT, exist_ok=True)
    run(name, 450, 'next.lua', {'ISF_LOG': log, 'ISF_LIST': path})
    whole = open(log).read().splitlines() if os.path.exists(log) else []
    keep = ('T ', 'FIRE', 'DROP', 'DONE', 'MENU', 'NO')
    a = [x for x in whole if x.startswith(keep)]
    b = subprocess.run([rules.HOST, rules.TAP, path], capture_output=True, text=True).stdout.splitlines()
    b = [x for x in b if x.startswith(keep)]
    for i in range(max(len(a), len(b))):
        x, y = a[i] if i < len(a) else 'nothing', b[i] if i < len(b) else 'nothing'
        if x != y:
            return False, f'{name}: DIFFERENT at line {i + 1}\n  Next  {x}\n  rules {y}'
    if path.startswith(HERE):
        # the original plays this one in another way after a while: one tick is enough
        os.remove(log)
        return bool(a), f'{name}: equal, {len(a)} lines, {a[-1] if a else "nothing"}'
    first = os.path.join(OUT, name + '.original')
    ours, theirs = frames(whole), frames(rules.original(path, first))
    os.remove(first)
    both = [n for n in ours if n in theirs and ours[n] < 4 and theirs[n] < 4]
    os.remove(log)
    return bool(a), (f'{name}: equal, {len(a)} lines, {a[-1] if a else "nothing"}. {len(both)} ticks took '
                     f'{sum(ours[n] for n in both)} frames, the original {sum(theirs[n] for n in both)}')


def main():
    rules.build()
    names = sys.argv[1:] or sorted(n[:-5] for d in LISTS for n in os.listdir(d) if n.endswith('.list'))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        done = list(pool.map(compare, names))
    for _, text in done:
        print(text)
    sys.exit(0 if all(good for good, _ in done) else 1)


if __name__ == '__main__':
    main()
