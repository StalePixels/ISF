# ISF

A NEX program for the ZX Spectrum Next, written in C for z88dk with zsdcc. It uses
the framework at `lib/gitinit2gameshit` (the `sp_` functions).

## Where to read

- The framework's `README.md`, then `docs/tools.md` and `docs/getting-started.md`.
- One doc per library folder in the framework's `docs/`. Read a folder's doc
  before you call its functions: it gives each function's arguments, the MMU
  slots and registers it changes, the library functions it calls, and where it
  may be linked.

## How this project is built

- `Makefile` is the hand-written build. It includes `banks.mk`.
- `banks.mk` belongs to `sp.py`. Do not edit it; run `sp.py` to change it.
- `src/main.lst` lists the files compiled into main memory. Each bank has
  `src/<bank>/<bank>.lst`. Paths in a `.lst` are relative to the `.lst`.
  A line `@path.lst` takes in another list; `sp.py lib add` writes one for a
  library function with a list of its own (the framework's docs/tools.md).
- `make` builds `build/debug/ISF.nex`. `make release` builds `build/release/ISF.nex`,
  with zsdcc's slower, deeper register allocator search. Each type builds only
  what changed in its own folder: change type without `make clean`.

## Use sp.py, not hand edits

`sp.py` is `lib/gitinit2gameshit/tools/sp.py`. Run it from this directory.

- `sp.py bank add NAME NUMBER` makes a 16K bank and adds it to `banks.mk`.
  `sp.py bank add NAME PAGE --page` makes an 8K page instead.
- `sp.py bank list` shows main memory and the banks, with their files.
- `sp.py lib add FUNCTION BANK` adds a library function, and every library
  function it calls, to a list. `BANK` is a bank name, a bank number, a page
  name, or `main`. Read its warnings: they quote the doc rules about where the
  function may be linked.
- `sp.py core set VERSION` states the core version the project requires, for
  example 3.03.03. A framework folder that needs a newer core stops the build.
- `sp.py check` compiles every framework file.
- `sp.py size` lists the bytes that each bank and page uses and has free, after
  a build. With a bank or page name, or `main`, it lists what is in it.
- `sp.py trk compile SONG.spm --out FILE` compiles a song for the music player,
  the framework's `tracker` folder (`docs/tracker.md`).

Your own `.c` files go in the `.lst` of the bank, or of main memory, where they
belong. Code in a bank runs at 0xC000; call it from main memory with `sp_far16`
or `sp_far16_ptr`. Code in a page runs at 0xC000 too; call it with `sp_far8` or
`sp_far8_ptr` (see the framework's `docs/mem.md`).

## The original game

The program reads its graphics and data from the original files on the SD card.

**Nothing of the original goes into git, the NEX or a release zip**: no code, no
data, no picture made from it. `.gitignore` covers the original files and the
finished PNGs. Masks and palettes are tracked.

- `game.cfg` has the original files, their size and CRC32, the server, the
  start-up screen's text and colours, and the place of the loading screen.
  `tools/config.py` checks it and writes `src/config.h`.
- `src/spooge.h` has the memory plan, the results and the start-up.
- `src/disk/disk.h` is the interface for the game: load a group of pictures and
  its data, load a palette, find a picture, read any bytes of an original file.
- `gfx/pictures.json` has the tables of the pictures and the data.
  `tools/pack.py` writes `src/disk/pics.h` and `src/disk/regions.h` from it.
  `gfx/README.md` describes the tables, the masks and `tools/masks.py`.
- `spooge.mk` has the build rules for all of these. The `Makefile` includes it.

Do not edit `src/config.h`, `src/disk/pics.h` or `src/disk/regions.h`: `make`
writes them. A change to the tables can change the numbers in them.

The pages `boot` (40) and `disk` (41) run at 0xC000. Main memory calls them with
`sp_far8` and `sp_far8_ptr`, and a request or a file name for them is in main
memory. The start-up runs with interrupts off. `src/boot/net.lst` has the
network functions, and `make` leaves it out when no file has an `nbn_path`.

RAM from page 48 up is the game's. `gfx/pictures.json` gives out the pages that
the original's data and pictures use; `src/spooge.h` has the ones below.

## How the game works

`docs/map.md` has the rules of the original, and `test/README.md` the tests that hold the game to them.

| Where | What |
|---|---|
| `src/play/`, bank 16 | what the player does and sees happen: `rules.c` the rooms, the player, the enemies and the objects; `cost.c` the original's clock; `options.c`; `menu.c`; `over.c` the two ends |
| `src/paint/`, page 31 | all drawing: tiles, text, panel, sprites |
| `src/effects/`, page 43 | the start with the loading screen, and the effects at the end of a life and of a game |
| `src/game/` | main memory: `machine.c` time, controls, the original's bytes and the calls to the two pages; `sound.c`; `state.c`. `game.h` has everything that the parts share, `screen.h` what the two pages do, `pages.h` the page plan |

- **`src/play/` knows no hardware.** It calls what `game.h` lists under "The machine". The tests compile it for the computer. Keep it so.
- **Time.** The interrupt counts, and the rules run in the main program: `tick` waits for a fiftieth of a second and does what the original's interrupt did. At 60 Hz, five of six frames are a tick.
- **The original's speed.** The original loses a frame whenever it has the player and both enemies to draw. `cost.c` adds up the T-states that it takes, and the game waits when the original would. A change there changes how fast the game plays.
- **The way out.** A room, a life or a game can end deep in a move. `pass_end` and `to_menu` are jumps to one place in `rules.c`, and nothing returns through the move.
- **The original's data.** Addresses in the source are the original's. `org`, `orgw` and `org_copy` read them from RAM. The rooms are routines there, and `room_draw` reads their calls as a list. Objects move in that RAM, and a new game puts them back.
- **The foot test** reads one bit for each pixel that stands still (`bits` in `rules.c`), with the enemies on top. It never reads the screen.
- **The picture.** Two Layer 2 screens, at pages 18 and 34. `screen_new` starts one that is hidden, and `screen_show` flips at the start of a frame. The player and the enemies are hardware sprites with 8-bit patterns: 16 x 16 pixels over 16 x 8.
- **The colours of the enemies.** The original colours an enemy by the room. When a room loads, `frame_load` changes the main ramp of its picture to the ramp of that ink. `tools/art/palette.py` has both tables and writes them to `src/game/ramps.h`.
- **Two enemies with one picture at one place** are hidden, because the original XORs its pictures. Room 31 has them, and they still hurt.
- **The border** changes with the picture: `border_next` before `screen_new`, and `screen_show` writes it.
- **Palettes.** Layer 2 has `common`, and the program writes 240 to 249 (`screen.h`). The sprites have `sprites`, and in the menu a copy of `common`.
- **The masks of the loading screen and the panel** are in the NEX after the program (`OWN_MASKS` in the `Makefile`), because the original has these two pictures packed.
- **Sounds** stop the game, as in the original. They run at 3.5 MHz, and the number of turns and the waits are the original's.
- A page calls no other page. It changes MMU0, MMU1 and MMU7, and `PAGE_CALL` puts MMU7 back.

## Differences from the original

- A moving thing has its own colours everywhere. In the original it takes the colours of what is behind it, and leaves its own on the floor line and the markers.
- `cost.c` is a model. About 1 tick in 500 lasts a frame more or less than in the original, where the time also depends on the beam.
- In the list of objects to drop, a number past the end of the list does nothing. The original clears bytes after its pockets, then its own code.
- With Kempston chosen and no stick in that mode, nothing is pressed. A Spectrum without the interface reads noise.
- The sign in the menu stands still during a sound.

`make -B` never ends, because the included `build/config.mk` is made again each time. Touch a header to build all of it again.
