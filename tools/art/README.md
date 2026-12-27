# The painting programs

They read the original's pixels from `original/` and write the finished pictures to `art/`, where git ignores them. They need Pillow and numpy.

    python3 tools/art/make.py            paint all, then write the tables, the palettes and the masks
    python3 tools/art/make.py --paint    paint all, and write no masks
    python3 tools/art/sheets.py rooms    a sheet to look at, in build/art/

`sheets.py` also takes `blocks`, `sprites`, `menu`, `font` and `packed`. Numbers after `rooms`, or names after `blocks`, choose some of them, with the original beside each.

## Files

- `palette.py`: the ramps. It writes `src/game/ramps.h`.
- `canvas.py`: the tools for painting: bands, cylinders, edges, stamps.
- `original.py`: tiles, blocks and packed pictures of the original.
- `furniture.py`, `engine.py`: the paint of each block of the rooms, one function for a block.
- `tiles.py`: cuts the blocks into tiles. It writes `variants.json` and `src/game/variants.h`.
- `sprites.py`: the fireman and the enemies.
- `screens.py`: the font, the object marker, the menu and the panel.
- `loading.py`: the loading screen.
- `files.py`: writes the PNGs.

## Colours

A ramp has 8 colours of one material, from dark to light, with indexes in a row. All colours are Next colours, 3 bits for each channel.

| Indexes | `common` | `sprites` and `title` |
|---|---|---|
| 0 to 167 | the materials: steel, enamel, red, wood, gold, glass and so on | the same |
| 168 to 223 | the text colours, one for each row of a letter | helmet, tunic, hot, aqua, bone, rust, frost |
| 224 to 239 | free | free |
| 240 to 255 | the set `program` | free |

Index 227 is transparent.

## Light

The light comes from the upper left. An edge at the top or left is lighter, and one at the bottom or right is darker, also in a thing that turns. Where the original has a clear pixel for a shine, the pixel has the lightest step.

## Tiles and variants

A block is painted as a whole, then cut. A tile takes the picture that most of its cells have. A cell that needs another one gets a variant, `tiles/xNN`, so a run of equal tiles can still have shaded ends. The number of all pictures must stay below 256.
