/* The rules and the menus of the game on another computer, with the controls of
 * a list. It writes the lines that original.lua writes.
 *
 * usage: host ISF.TAP LIST [LOG-OF-THE-ORIGINAL]
 *
 * Without the log, the game's own clock (cost.c) decides about late ticks. */
#include <stdio.h>
#include <stdlib.h>

#include "../../src/play/rules.c"

static uint8_t memory[65536];
static uint8_t list_keys[200000], list_window[20000];
static int n_keys, n_window, at_window, n_drop, at_drop;
static char list_drop[1000];
static struct { int tick; char line[200]; } sets[1000];
static int n_sets, at_set;
static uint8_t cells[24][32];
static int clock_wrong, clock_right;
static int waited, fresh, back, frames, frame_now, draws, hits, frame_at[70000];
static uint8_t late_ticks[70000];       /* 1: before the controls, 2: after,
                                         * 3: inside another */
static uint8_t late_draws[70000];       /* the moves without a wait before it */
static int frame_original[70000];

uint8_t org(uint16_t a) { return memory[a]; }
uint16_t orgw(uint16_t a) { return memory[a] | memory[a + 1] << 8; }
void org_put(uint16_t a, uint8_t v) { memory[a] = v; }
void org_copy(void *to, uint16_t a, uint16_t n) { memcpy(to, memory + a, n); }
void org_move(uint16_t to, uint16_t a, uint16_t n) { memmove(memory + to, memory + a, n); }

static void finish(const char *why)
{
    int n, ours = 0, original = 0, wrong = 0, all = 0;

    puts(why);
    for (n = 1; n < play_ticks; ++n) {
        int a = frame_at[n + 1] - frame_at[n], b = frame_original[n + 1] - frame_original[n];
        if (a > 0 && a < 4 && b > 0 && b < 4) {
            ++all;
            wrong += a != b;
            ours += a;
            original += b;
        }
    }
    printf("C %d ticks, frames ours %d original %d, ticks that differ %d, late right %d wrong %d\n",
           all, ours, original, wrong, clock_right, clock_wrong);
    exit(0);
}

static void state(void)
{
    uint32_t h = 0;
    int a;

    for (a = 0; a < ORG_PLACES_LEN; ++a)
        h = h * 31 + memory[ORG_PLACES + a];
    printf("T %d %d,%d f%d room %d energy %d lives %d e %d,%d f%d %d,%d f%d pockets %d,%d,%d,%d,%d places %08x\n",
           play_ticks, P->x, P->y, P->frame, room, energy, lives, things[1].x, things[1].y, things[1].frame,
           things[2].x, things[2].y, things[2].frame, pockets[0], pockets[1], pockets[2], pockets[3], pockets[4], h);
}

static int reported;

/* A line for the tick that has just run: it is whole when the next thing happens. */
static void flush_tick(void)
{
    if (running) {
        reported = play_ticks;
        frame_at[reported] = frame_now;
        state();
    }
}

void machine_wait(void) { waited = 1; ++frames; }
uint8_t machine_ticked(void) { uint8_t t = !waited; waited = 0; frames += t; return t; }
void machine_now(void) { }

static void room_sum(void)
{
    uint8_t p[128 * 32 + 1024];
    uint32_t h = 0;
    int n, y, x;

    memcpy(p, bit_space + ROOM_BITS, 128 * 32);
    for (n = 0; n < THINGS; ++n) {
        const uint8_t *f = memory + frame_place(things[n].frame);
        for (y = 0; y < 24; ++y) {
            for (x = 0; x < 16; ++x) {
                int px = things[n].x + x, py = things[n].y + y - TOP_LINE;
                if (f[y * 2 + x / 8] & 0x80 >> (x & 7) && py >= 0 && py < 128 && px < 256)
                    p[py * 32 + px / 8] ^= 0x80 >> (px & 7);
            }
        }
    }
    for (n = 0; n < 128 * 32; ++n)
        h = h * 31 + p[n];
    printf("R %d %08x\n", play_ticks, h);
    if (getenv("ISF_PIXELS")) {
        for (y = 0; y < 128; ++y) {
            printf("P %d ", y + TOP_LINE);
            for (x = 0; x < 32; ++x)
                printf("%02x", p[y * 32 + x]);
            putchar('\n');
        }
    }
}

static void text(int row, int last)
{
    int c, n;

    for (; row <= last; ++row) {
        for (n = 32; n && (!cells[row][n - 1] || cells[row][n - 1] == ' '); --n)
            ;
        if (n) {
            printf("X %d ", row);
            for (c = 0; c < n; ++c)
                putchar(cells[row][c] ? cells[row][c] : ' ');
            putchar('\n');
        }
    }
}

static void set(char *line)
{
    char *w = strtok(line, " \n");
    int i, v;

    while ((w = strtok(0, " \n")) != 0) {
        if (!strcmp(w, "pockets")) {
            for (i = 0; i < 5; ++i)
                pockets[i] = atoi(strtok(0, " \n"));
            continue;
        }
        v = atoi(strtok(0, " \n"));
        if (!strcmp(w, "room")) {
            room = v;
            org_copy(exits, ORG_EXITS + 4 * v, 4);
        } else if (!strcmp(w, "x"))
            P->x = v;
        else if (!strcmp(w, "y"))
            P->y = v;
        else if (!strcmp(w, "energy"))
            energy = v;
        else if (!strcmp(w, "lives"))
            lives = v;
    }
}

uint8_t controls(uint8_t ask)
{
    asked = ask;
    switch (ask) {
    case ASK_PASS:
        if (fresh) {
            fresh = 0;
            room_sum();
        }
        if (at_set < n_sets && sets[at_set].tick <= play_ticks) {
            set(sets[at_set++].line);
            back = 51;
            return FIRE;
        }
        if (play_ticks >= n_keys)
            finish("DONE");
        return list_keys[play_ticks];
    case ASK_WINDOW:
        if (back)
            return --back ? DOWN : FIRE;
        if (at_window == n_window)
            finish("NO WINDOW");
        return list_window[at_window++];
    case ASK_DROP:
        return FIRE;
    case ASK_FIRE:
        puts("FIRE");
        text(8, 23);
        return FIRE;
    }
    return 0;
}

/* The clock of the game (cost.c), beside what the original's log says. The log
 * decides, and the clock then goes on from there. */
void game_clock_start(uint16_t cost);
void game_clock_hold(uint16_t cost);
uint8_t game_clock_spend(uint16_t cost, uint8_t place);
uint16_t game_clock_rest(void);
static int late_seen, own_clock;

void clock_start(uint16_t cost) { frame_now = frames; hits = 0; game_clock_start(cost); }
void clock_hold(uint16_t cost) { game_clock_hold(cost); }
uint16_t clock_rest(void) { uint16_t r = game_clock_rest(); return own_clock || r < 5000 ? r : 0; }

uint8_t clock_spend(uint16_t cost, uint8_t place)
{
    uint8_t game = game_clock_spend(cost, place), late = late_ticks[play_ticks + 1];

    if (own_clock)
        return game;
    if (place == SPEND_HIT && late != 3)
        ++hits;
    late = running && (late == 3 || late_seen != play_ticks + 1) && (late == 3 ? place == SPEND_HIT : place != SPEND_HIT && (late == 1 || place != SPEND_PASS)) && late &&
           (late == 3 ? (hits++ + 1) / 2 : draws) >= late_draws[play_ticks + 1];
    if (late)
        late_seen = play_ticks + 1;
    if (running && game != late) {
        ++clock_wrong;
        if (getenv("ISF_CLOCK"))
            fprintf(stderr, "after tick %d: ours %d, original %d\n", play_ticks, game, late);
        if (game)
            game_clock_start(0);
    } else {
        clock_right += late;
    }
    return late;
}

uint8_t key_row(uint8_t row)
{
    if (row == 1) {
        if (reported)
            finish("MENU");
        return 2;               /* S starts a game */
    }
    if (row == 3 && asked == ASK_DROP) {
        if (at_drop == n_drop)
            finish("NO DROP");
        puts("DROP");
        text(8, 23);
        return list_drop[at_drop] == 'f' ? (++at_drop, 0) : 1 << (list_drop[at_drop++] - '1');
    }
    return 0;
}

uint8_t key_any(void)
{
    puts("ANY");
    text(0, 7);
    return 1;
}

uint8_t key_menu(void) { flush_tick(); draws = 0; return 0; }
uint8_t noise(void) { return 0; }
void sound(uint8_t n) { if (n < S7) printf("S%d\n", n + 1); }
void border(uint8_t colour) { (void)colour; }
void border_next(uint8_t colour) { (void)colour; }
void screen_new(uint8_t kind) { memset(cells[kind == SCREEN_WINDOW ? 8 : 0], 0, kind == SCREEN_WINDOW ? 512 : 768); }
void screen_show(void) { }
void draw_block(uint8_t row, uint8_t column, uint16_t block, uint16_t tiles) { (void)row; (void)column; (void)block; (void)tiles; }
void draw_hole(uint8_t row, uint8_t column) { (void)row; (void)column; }
void draw_floor(void) { }
void draw_marker(uint8_t x, uint8_t y) { (void)x; (void)y; }
void draw_panel(void) { }
void draw_lives(void) { }
void draw_char(uint8_t row, uint8_t column, uint8_t c, uint8_t colour) { (void)colour; cells[row][column] = c; }
void draw_text(uint8_t row, uint8_t column, uint16_t t, uint8_t n, uint8_t colour)
{
    int at = row * 32 + column;
    (void)colour;
    while (n--)
        ((uint8_t *)cells)[at++] = memory[t++];
}
void draw_cursor(uint8_t y) { (void)y; }
void live_colour(uint8_t ink) { (void)ink; }
void draw_menu(void) { }
void draw_logo(uint8_t x) { (void)x; }
void things_load(void) { fresh = 1; }
void things_show(void) { ++draws; }
void effect_life(void) { }
void effect_panel(void) { }
void effect_panel_out(void) { memset(cells, 0, 8 * 32); }

static int bit_of(char c)
{
    const char *all = "LRUDF", *p = strchr(all, c);
    return p ? 1 << (p - all) : 0;
}

int main(int argc, char **argv)
{
    static uint8_t tap[60000];
    char line[1000], *w;
    int a, v, n;
    FILE *f = fopen(argv[1], "rb");

    if (argc < 3 || !f || !fread(tap, 1, sizeof(tap), f))
        return 1;
    fclose(f);
    memcpy(memory + ORG_FIRST, tap + 5987, 40535);
    f = fopen(argv[2], "r");
    if (!f)
        return 1;
    while (fgets(line, sizeof(line), f)) {
        char copy[1000];
        strcpy(copy, line);
        if (!(w = strtok(line, " \n")))
            continue;
        if (!strcmp(w, "keys")) {
            v = 0;
            for (w = strtok(0, " \n"); *w; ++w)
                v |= bit_of(*w);
            w = strtok(0, " \n");
            for (n = w ? atoi(w) : 1; n; --n)
                list_keys[n_keys++] = v;
        } else if (!strcmp(w, "window")) {
            while ((w = strtok(0, " \n")) != 0) {
                int n = w[1] ? atoi(w + 1) : 1;
                while (n--)
                    list_window[n_window++] = bit_of(*w);
            }
        } else if (!strcmp(w, "drop")) {
            list_drop[n_drop++] = *strtok(0, " \n");
        } else if (!strcmp(w, "set")) {
            sets[n_sets].tick = n_keys;
            strcpy(sets[n_sets++].line, copy);
        }
    }
    own_clock = argc < 4;
    f = own_clock ? 0 : fopen(argv[3], "r");
    while (f && fgets(line, sizeof(line), f))
        if (sscanf(line, "L %d %d %d", &a, &v, &n) == 3 && a < (int)sizeof(late_ticks)) {
            late_ticks[a] = 1 + v;
            late_draws[a] = n;
        }
        else if (sscanf(line, "F %d %d", &a, &v) == 2 && a < (int)sizeof(late_ticks))
            frame_original[a] = v;
    play_run();
}
