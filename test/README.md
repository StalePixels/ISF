# Tests

The tests need Python 3.9, a C compiler on this computer, the original in `original/`, and Pinesy, the MAME that they run without a window.

| Test | What it compares |
|---|---|
| `rules/rules.py` | the rules and the menus in `src/play/` with the original, tick by tick |
| `next/next.py` | the release on the Next with the same rules, tick by tick, and the time that it takes |
| `next/sounds.py` | each sound with the original's: the changes of the speaker, the length, and the pauses, which are the effects |
| `next/sprites.py` | sprite memory in every room with the finished pictures |
| `next/keys.py` | real keys and the joystick: the menu, defining keys, each control, 50 and 60 Hz |
| `boot/boot.scn` | the start-up alone, a scenario for pinesy-harness |
| `boot/download.scn` | the first start with no original on the card: the download, over the real network |

Each says at the top of its file what it does and what it needs. Each exits with 1 when something is different. `next/` runs `build/release/ISF.nex`, so run `make release` first and let it finish.

After a change of a rule, run `rules.py`, then `next.py`. After a change of the drawing, run `sprites.py`, and look at the screen.

## Where the parts are

| Variable | What it is |
|---|---|
| `PINESY` | the emulator. Without it, `/Applications/Pinesy.app/Contents/MacOS/Pinesy` |
| `SPECTRUM_ROMS` | the folder with MAME's `spectrum.zip` |
| `PINESY_HARNESS` | the folder of pinesy-harness |
| `PINESY_HARNESS_IMAGES` | a folder for the copies of the SD card. A run deletes its own |
| `ISF` | the folder of this project, for the scenarios in `boot/` |

All output is in `build/test/`.

## The lists

`rules/lists/` has the controls for a run: a line for each thing.

| Line | What it does |
|---|---|
| `keys RU 20` | L, R, U, D, F or `-` for nothing, held for so many ticks |
| `window D26 F` | the answers in the list of options, one for each time that it asks |
| `drop 2` | the key in the list of objects. `f` is fire |
| `set room 5 x 40 y 160 ...` | puts the player there. The test then goes through the options once, which draws the room |

The entry of a room takes 5 or 6 ticks in which the keys do nothing, so a list waits after a `set` and after the options.

`next/lists/game.list` is a whole game from the menu to the end, with no `set`. `rules/plan.c` finds it with the rules of the game.

`rules.py --random 8 100` makes 8 lists of random controls, from seed 100. A few of a hundred are different by one tick at a moment when the player stands still: the original's main loop was in the middle of a pass when the interrupt came. The test takes the ticks that come too soon from the original's log, and there it cannot say where in the loop.
