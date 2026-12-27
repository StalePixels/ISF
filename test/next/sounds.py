#!/usr/bin/env python3
"""Compares the sounds of the game on the Next with those of the original.

usage: sounds.py [LIST ...]     names in test/rules/lists/. Without one: those that have every sound.

Both run a list, and the scripts write the time of each change of the speaker.
Changes that follow each other within 4 ms are one run of sounds. For each run
this compares the number of changes and the length. It lists the pauses
between the runs: those are the effects at the end of a life and of a game.
"""
import concurrent.futures
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import next as on_next  # noqa: E402
import rules  # noqa: E402

GAP = 14000
MS = 3500.0


def runs(path):
    out, last = [], None
    with open(path) as f:
        for t in map(int, f):
            if last is None or t - last > GAP:
                out.append([])
            out[-1].append(t)
            last = t
    # one or two changes are a click where a sound begins or ends
    return [r for r in out if len(r) > 2]


def together(a, b):
    """Joins runs where only one side has a pause, so that the lists match."""
    def ends(runs_):
        n, out = 0, []
        for r in runs_:
            n += len(r)
            out.append(n)
        return out
    ea, eb = ends(a), ends(b)

    def join(mine, my_ends, other_ends):
        out, open_ = [], []
        for r, e in zip(mine, my_ends):
            open_ = open_ + r
            # each sound can have a change more or less than the other side's
            if any(abs(e - o) <= 8 + e // 100 for o in other_ends):
                out.append(open_)
                open_ = []
        return out + ([open_] if open_ else [])
    return join(a, ea, eb), join(b, eb, ea)


def compare(name):
    path = os.path.join(rules.ROOT, 'test', 'rules', 'lists', name + '.list')
    os.makedirs(on_next.OUT, exist_ok=True)
    logs = [os.path.join(on_next.OUT, f'{name}.sound-{n}') for n in ('original', 'next')]
    text, good = [name], True
    waste = os.path.join(on_next.OUT, name + '.sound-log')
    env = {'ISF_LIST': path, 'ISF_LOG': waste}
    with SOUND_ENV:
        os.environ['ISF_SOUND'] = logs[0]
        rules.original(path, waste)
    on_next.run('sound-' + name, 400, 'next.lua', dict(env, ISF_SOUND=logs[1]))
    a, b = together(*map(runs, logs))
    if len(a) != len(b):
        good = False
        text.append(f'  DIFFERENT: {len(a)} runs in the original, {len(b)} here')
    seen = set()
    for i, (x, y) in enumerate(zip(a, b)):
        lx, ly = x[-1] - x[0], y[-1] - y[0]
        px = (x[0] - a[i - 1][-1]) / MS if i else 0
        py = (y[0] - b[i - 1][-1]) / MS if i else 0
        far = abs(lx - ly) > max(0.03 * lx, 400) or abs(len(x) - len(y)) > 3 + len(x) // 200
        good &= not far
        key = (len(x), round(lx / MS), len(y), round(ly / MS), round(px, -1), round(py, -1))
        if key in seen and not far:
            continue
        seen.add(key)
        text.append(f'  {len(x):5} changes {lx / MS:8.1f} ms, here {len(y):5} {ly / MS:8.1f} ms'
                    f'   pause before {px:8.1f} ms, here {py:8.1f} ms{"   DIFFERENT" if far else ""}')
    return good, '\n'.join(text)


class _Lock:
    """The original's script takes its file from the environment of this process."""
    def __init__(self):
        import threading
        self.lock = threading.Lock()

    def __enter__(self):
        self.lock.acquire()

    def __exit__(self, *_):
        os.environ.pop('ISF_SOUND', None)
        self.lock.release()


SOUND_ENV = _Lock()


def main():
    rules.build()
    names = sys.argv[1:] or ['lives', 'pockets', 'won']
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        done = list(pool.map(compare, names))
    for _, text in done:
        print(text)
    sys.exit(0 if all(good for good, _ in done) else 1)


if __name__ == '__main__':
    main()
