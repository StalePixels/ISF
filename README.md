# The Incredible Shrinking Fireman Enhancer

A mod for the ZX Spectrum Next of the 1986 Spectrum game The Incredible Shrinking Fireman, with 256-colour pictures and hardware sprites. The rooms, the rules, the speed and the sounds are those of the original. Its start-up is that of [SPO/OGE](https://github.com/StalePixels/SPOOGE).

<img src="docs/screenshots/loading.png" width="256" height="192" alt="The loading screen"> <img src="docs/screenshots/engines.png" width="256" height="192" alt="The fire engines"> <img src="docs/screenshots/store.png" width="256" height="192" alt="Boxes and a table in the store">

## Get the game

The game is on SPUN, the Next's package manager: [Shrinking Fireman Enhancer](https://spun.nextbestnetwork.com/catalogue/pqce68). On a Next with SPUN:

```
.spun get pqce68
```

Or download the [zip](https://spun.nextbestnetwork.com/catalogue/pqce68/download) and copy its files to a folder on the SD card. The game's page is [www.stalepixels.com/dev/spooge/shrinking_fireman](https://www.stalepixels.com/dev/spooge/shrinking_fireman/).

## Start it

Open `ISF.nex` in the NextZXOS Browser.

The game needs the original tape file, `ISF.TAP`. The first run downloads it through the Next's WiFi and saves it beside the NEX. Later runs need no network. You can also put the file there yourself. The program checks its size and its CRC32 at each start, and never writes over a file that is on the card.

## Play

You are a fireman who has shrunk. Find the five parts of the rack in the fire station, and take all of them to the stretching plant. You can carry five objects, so there is no room for anything else at the end.

- Yellow sparks on the floor are objects. Press fire near one to pick it up.
- Some exits are locked, and open when you carry the right object.
- You can stand on almost everything, also on the things that fly around. But they take your energy when you are near them.
- Climb a pole by jumping. A gap in the floor leads down.

In the menu, S starts the game, and 1 to 6 choose the controls:

| Key | Controls |
|---|---|
| 1 | define your own keys |
| 2 | keyboard: N left, M right, A jump, Z down, SPACE fire |
| 3 | Kempston joystick |
| 4 | Sinclair II: 6 left, 7 right, 8 down, 9 up, 0 fire |
| 5 | cursor: 5 left, 8 right, 6 down, 7 up, 0 fire |
| 6 | Fuller joystick |

Up and down also move the cursor in the list of options, which fire opens. CAPS SHIFT and SPACE together go back to the menu.

## Build

You need Docker, with the image `z88dk/z88dk:latest`, git and Python 3.9 or later. After a clone, get the framework:

```
git submodule update --init
```

`make` builds `build/debug/ISF.nex` and `make release` builds `build/release/ISF.nex`. `make -j4` is faster. The build does not need the original tape file.

[AGENTS.md](AGENTS.md) says how the program works, [docs/map.md](docs/map.md) how the original works, and [test/README.md](test/README.md) how to test. The tests and the picture tools need the original in `original/`, and the picture tools need Pillow and numpy.

## Licence

The framework in the program, Git Init to Games Hit, is Copyright (c) 2026 Xalior/Stale Pixels, under the [MIT licence](https://github.com/StalePixels/gitinit2gameshit/blob/main/LICENSE). The original game belongs to its owners.
