# The original game

The Incredible Shrinking Fireman, a 48K tape. This page says how the original works. `tools/map/map.json` says where each thing is in the file, and `tools/map/check.py` decodes all of it to `build/map/`.

Addresses are those of the running game. A byte of the game at address A is at A - 0x61A8 + 5987 in the file.

## The tape

| Part | Address | What it is |
|---|---|---|
| BASIC | | prints a message, then POKEs the loader's start. Line 30 has 17 more bytes of it in DATA |
| loader | 0x5AE5 | loads the two blocks below, and waits for a key |
| screen | 0xC350 | the loading screen: packed pixels, then 767 colours at 0xD4B9 |
| game | 0x61A8 to 0xFFFE | everything else. It starts at 0xC1C5 |

The loading screen stays until a key is pressed.

**Packed pixels** (loading screen, panel): a byte is itself, but 0 and 255 have a count after them, and a count of 0 is 256. The bytes go down the 8 lines of a character cell, then to the next cell to the right. The last colour of the loading screen is not in the file: it is what the memory had, 0.

## The screen

Rows are character rows, 0 to 23.

- Rows 0 to 7: the panel, packed, with its own colours. The digit of the lives is in the font, at x 152, y 28 to 35. An arrow of 2 x 2 tiles is at row 3, column 4 for an exit to the left, and column 26 for one to the right: tiles 47 to 50 and 51 to 54 of set a. It is cyan when there is an exit and black when not. Its pixels are there in both cases.
- Rows 8 to 23: the room. It is black with white ink. Line 185 is the floor, white over the whole width.
- Everything is bright: the game sets the bright bit of all 768 cells after it has drawn a room.

A room is made of **blocks**, and a block of 8 x 8 tiles. A block is a string that starts at a cell:

| Byte | Meaning |
|---|---|
| 0 to 127 | the tile, then one cell to the right |
| 128 to 251 | the tile less 128, then the first column of the next row |
| 0xFC c | the colour of the tiles that follow, as an attribute |
| 0xFD n | the next tile n times more. The tile itself stays in the string and is then drawn as usual, so `0xFD n t` draws t n + 1 times |
| 0xFE | the end |

The tile sets are starting points in one run of tiles: `tiles/rooms` in the map. The font is another, and its first character is the space. The colour of a tile is written with mask 0, so it replaces the cell's.

Each room has a routine that draws its blocks in order. The map has them as `room/N`, with `at` as row and column. Later blocks replace the cells of earlier ones. A `hole` clears 3 cells at its place, which are on row 23, so it is a gap in the floor. With `with`, the hole is there only when the player has that object.

Room 13 has no blocks. It is the end of the game when the player has objects 20 to 24. Without them it shows `text/plant` at row 10, column 6, in colour 0x46.

An object in a room is a marker of 8 x 7 pixels. Its bottom line is y + 8, its lines go upwards from there, and its x is cut to a multiple of 8. It replaces what is there.

## Sprites

Three things move: the player and two enemies. Each has a picture of 16 x 24 pixels, 48 bytes, left byte first and top row first, at 0x9C40 + 48 x frame. Frame 0 is empty. The game XORs a picture on the screen: the old one off and the new one on in one pass.

Frames: 1 to 4 are the player to the right, 5 to 8 to the left. The enemies have four frames each, from the `frame` of their record.

The place of a picture is 0x9C40 + 16 x (3 x frame), and the game works out 3 x frame in 8 bits. From frame 86 up it wraps: frame 97 is at 0x9E70, 101 at 0x9F30 and 105 at 0x9FF0. So the enemies with these frames, in rooms 2, 3 and 6, have the last 8 rows of one picture over the first 16 rows of the next, from the run of frames 11 to 23. This is a fault that a player sees. The pictures of frames 86 to 107 at their own places are never shown.

Two enemies with the same picture at the same place cancel out, so nobody can see them. They touch the player all the same. Both enemies of room 31 are like this.

A sprite's ink colours a cell only when the cell has colour 7 without bright, that is, when no block is there. Over a block, the pixels take the block's colour. The player is white.

## Time

The interrupt does this:

1. If a move is asked for, moves and draws the player.
2. If the enemies run, counts to 5. On each fifth interrupt it does one enemy step.
3. Looks at CAPS SHIFT and SPACE. Both together go to the menu.
4. In the menu only, scrolls the bottom rows.

The main program asks for a move and waits for the interrupt, so one move is one interrupt. When the player stands still, nothing waits: it reads the keys all the time.

**The game loses frames.** A drawing takes from 18000 to 33000 T-states, by the shift of the old and the new place and the move up or down. With the player and two enemies to draw, the interrupt takes about 66000 to 88000, and a frame has 69888. The next interrupt then comes while interrupts are off, and is lost. So while the player moves, 5 steps take 6 frames as a rule. Nothing counts the lost frame. Two more things can happen:

- The interrupt just fits into the frame. The next one then comes before the main program has asked for its move, and that tick passes without the player. This can also happen in a fall, where the main program draws too.
- The sound of a touch switches the interrupts on inside the interrupt. The next one can then come inside it. After that the player has the picture of the second enemy until his next step.

A sound is a loop in the main program. The player stands still during it, and so do the enemies, because each place that makes one stops them first or stays in a menu.

## The player

x and y are the top left corner. A game starts at x 0x0A, y 0x9F in room 1. y 0xA0 is the floor.

**Foot test.** Take line y + 25 and the two bytes of screen memory at column x / 8 and the next one. If all 16 pixels are off, the player falls. What is on the screen counts: blocks, markers, texts, the floor line, the enemies, and the panel, which a player can reach from high furniture. A line of 192 and more is among the colours, and those are never 0. The player's own picture ends at line y + 23. Nothing else stops the player: walls and furniture do not.

One pass of the main loop:

1. Set dx and dy to 0. Read the controls. Left and right together do nothing.
2. Right: if x is 0xF0 or more, go to the edge. Else dx = 1, and walk.
3. Left: if x is less than 3, go to the edge. Else dx = -1, and walk. dx stays -1 or 1 for the steps below.
4. Up: jump.
5. Fire: the options.
6. First the short fall test, then the fall.

**Walk.** The next frame of that direction, in a ring of 4. Move dx in one frame, do the fall, move dx again in the next frame with dy 0, do the fall. A fall sets dx to 0, so what follows it in the same pass has no movement to the side, a jump too. So walking is 1 pixel in a frame, and the picture changes every second frame.

**Fall.** Repeat: if y is 0xA2 or more, and the room has an exit down, go there. If x is less than 3, or 0xF0 or more, go to the edge. Do the foot test, and stop when there is something. Move 1 down with dx 0, in the next frame. Do the foot test again. Move 1 down at once. So a fall is 2 pixels in a tick, and the player cannot steer.

The short fall test of step 6 is the same without the exit and the edges.

**Jump.** Only when x is 6 to 0xEC. dx becomes 2, -2 or 0. For each of these 21 values of dy, one in a frame: -6 -6 -5 -5 -4 -4 -3 -3 -1 -1 0, then 6 6 5 5 4 4 3 3 1 1. They are read from the file, at 0xC957. In each step:

1. If x is less than 3 or 0xF0 or more, go to the edge.
2. The next frame of the picture, when dx is not 0. Move by dx and dy.
3. If y is less than 0x46: if the room has an exit up, go there. If not, do the foot test, then go on with the second half of the table from its start.
4. From the tenth value on, do the foot test. When there is something under the feet, the jump ends.

After the table, the player drops. This repeats every two ticks, with a foot test before each move and an edge test after it: a tick with no move, because the program sets it and does not ask for it; 1 down with the jump's dx, in a tick; 1 down at once; 1 down at once. The picture does not change.

The foot test looks at one line only, so a fall of more than 1 pixel can pass a thin thing.

## Rooms

A room has four exits: left, right, up, down. 0 is none.

- **Edge:** x less than 3 is left, x of 0xF0 or more is right. With no exit, the pass ends. If the lock of that side is not 0, the player must have that object. The player gets x 0xEF after going left, and 3 after going right.
- **Up:** y becomes 0xA0. **Down:** y becomes 0x43. Neither has a lock.
- Rooms 1 to 42. No exit leads to room 42.
- The lock table has two more numbers for each room, for up and down. No code reads them.

The player has frame 2 after each entry, and stands still. The first tick after an entry moves him by the dx and dy that are left: none after an exit, 1 pixel when he walked as he opened the options, and the last move, twice, when he lost a life.

The enemies move from that tick on. The player can move after 5 ticks, or 6 when the room has an enemy, because the game unpacks the panel meanwhile.

On entry: clear rows 8 to 23, draw the floor line, draw the room, draw the panel, set everything bright, draw the objects, start the enemies, show the lives and the arrows.

## Enemies

A record has 9 bytes for each of the two: x, y, dx, dy, colour, colour mask, tx, ty, frame. With x and y both 0 there is none. Every entry to a room starts them again, and moves each once by dx and dy, with no picture until its first step.

A step, every fifth frame:

1. For each, count tx down. At 0, reverse dx and load tx again. The same for ty and dy. The count is a byte, so a tx of 0 is 256.
2. For the first: next frame in the ring of 4, and move by dx and dy. Then the second.
3. For the first and then the second: it touches the player when the distance in x is 16 or less and that in y is 16 or less. Both distances wrap at 256, so things at the two edges of the screen can touch.
4. For each touch: the hit sound, and the energy goes down by 1.

The energy starts at 20, and is 20 again after each lost life. It does not come back in another way.

**A life is lost** when the energy is 0. There are 4 lives, and the panel shows the number. The game stops the enemies, makes sound S2 and S6, turns the ink of rows 8 to 23 through all colours 16 times, three times over, with noise on the border, makes S2, S5 and S1, and draws the room again with the player at the same place.

**Game over** at 0 lives: S1 S2 S4 S5, then all cells of rows 0 to 7 flash in one random colour of 2, 3, 6 and 7 for each pass, 5 times 255 passes, S2 S3, the top 64 lines scroll left, 1 pixel at a time, until they are empty, `text/over` appears letter by letter at row 4, column 11, with S7 for each, and flashes. A key, or the end of the wait, goes to the menu.

## Objects

Each room has 5 places: object, x, y. The player has 5 pockets. A new game puts every object back.

**Near:** the first place with an object where x is from px - 5 to px + 20 and y is from py - 5 to py + 28. At px 3 and 4 the subtraction wraps, and nothing is near.

Objects that do something: 1, 2, 3, 4, 6 and 8 open the locks of exits, 5 makes the hole in room 23, and 20 to 24 are for the end. The lock table also has 10 and 11, on sides with no exit or in a room that nobody can reach.

**Options.** Fire stops the enemies and opens a window over rows 8 to 23, blue with yellow letters, with S3 first. Its title is at row 9, column 8. The four lines are at rows 12, 14, 16 and 18, column 11. The cursor is `>` at column 9. It moves 1 pixel for each pass, 50 in a second, from y 96 to y 146, with up and down. The line is chosen by the cursor's value c, which goes from 0x60 at the top to 0x2E: 0x5E and more, 0x4E to 0x5D, 0x3E to 0x4D, and less. The chosen line is red. The game keeps the number of the red line from one time to the next, and draws all lines yellow at the start: when the first line was the last choice, it is not red until the cursor has left it. This is a fault that a player sees.

| Row | c | What it does |
|---|---|---|
| 12 | 0x5E to 0x60 | pick up |
| 14 | 0x4E to 0x5D | examine |
| 16 | 0x3E to 0x4D | drop |
| 18 | 0x2E to 0x3D | back to the game |

- **Pick up:** nothing in the room, or nothing near: a text, with S2 S6 for the first and S1 for the second. No free pocket: a text. Else the object goes to the first free pocket, S4, and the text names it.
- **Examine:** the same first two cases, with S1 S2 and S6 S1. Else the text names the object near the player, with S1 S5.
- **Drop:** with nothing in the pockets, a text. S4 S6 at the start. With no free place in the room, S2 and `text/full`. Else a list with numbers, and keys 1 to 5 drop one at the player's x and y + 16. Number n is the n-th pocket that is not empty. A number after the last object reads and clears the bytes after the pockets: first a 0x21, which drops an object that does not exist, then the game's own code. S2 after the drop. Fire goes back.

Each text waits for fire. Only a pick up and a drop wait first until nothing is down, so the fire that chooses "examine" can end its text too. After it, S2, and the room is drawn again.

## Controls

A byte with bits for left 0, right 1, up 2, down 3, fire 4.

| Menu | Kind | How it is read |
|---|---|---|
| 1 | define keys | asks for left, right, up, down, fire. A key can have one use only |
| 2 | keyboard | the defined keys. At the start N, M, A, Z and SPACE |
| 3 | Kempston | port 0x1F |
| 4 | Sinclair II | 6 7 8 9 0 |
| 5 | cursor | 5 8 6 7 0 |
| 6 | Fuller | port 0x7F |

A key code is 8 x (4 less the bit) + the half row, as the ROM has it. `text/keys` has the character for each code.

## Sounds

Each turns bit 4 of port 0xFE over and waits. The table gives the wait as counts of `DJNZ`, 13 T-states each, and the turns.

| | Address | Turns | Waits |
|---|---|---|---|
| S1 | 0xC5CD | 256 | 256, then 255 down to 1 |
| S2 | 0xC5DD | 255 | 1 up to 255 |
| S3 | 0xC5ED | 128 | h = (254 x (h + 1) mod 257) - 1, from h = 0. Its wait is a loop of 16 T-states, h times |
| S4 | 0xC618 | 255 | 255 and 127 in turn |
| S5 | 0xC62F | 255 | 255, then 32 more each time, mod 256 |
| S6 | 0xC646 | 256 | 0, then 4 more each time, mod 256 |
| S7 | 0xC6C9 | 200 | 200 down to 1 |
| hit | ROM 0x03B5 | | the ROM's beeper with DE 10 and HL 10 |

There is no tune. The data at 0xB360 and 0xB4D9 is not used by any code.

## The menu

The top third is `menu/pixels`. Under it is a box from (8, 72) to (144, 136) with the texts of `text/game`. The kind of control that is chosen flashes. Rows 21 to 23 have a sign of 3 x 3 tiles that says which key starts. It goes from x -1 to 225 and back, 1 pixel in a frame. The credit at row 18 changes its colour every third frame. S starts the game.

## What is not used

`unused/...` in the map: pieces of another program at 0x8B15, records at 0xB360 and 0xB4D9 with no reader, five block routines at 0xEE29, 0xEE33 and 0xEEEA, and spare bytes.
