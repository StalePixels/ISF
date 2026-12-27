#!/usr/bin/env python3
"""Plays with real keys and the joystick at 50 and 60 Hz: keys.lua says what it checks."""
import concurrent.futures
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import next as on_next  # noqa: E402


def one(hz):
    os.makedirs(on_next.OUT, exist_ok=True)
    log = os.path.join(on_next.OUT, f'keys-{hz}.log')
    if os.path.exists(log):
        os.remove(log)
    on_next.run(f'keys-{hz}', 110, 'keys.lua', {'ISF_LOG': log, 'ISF_HZ': hz})
    return open(log).read() if os.path.exists(log) else 'no log\n'


def main():
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        done = list(pool.map(one, ('50', '60')))
    for hz, text in zip(('50', '60'), done):
        print(f'{hz} Hz\n{text}')
    sys.exit(0 if all('ALL OK' in t for t in done) else 1)


if __name__ == '__main__':
    main()
