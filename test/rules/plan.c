/* Finds the controls for a whole game, from the menu to the end, with the rules
 * of the game itself, and prints them as a list. The game is the same each
 * time, so the list plays the same on the Next.
 *
 * cc -Isrc -o build/test/plan test/rules/plan.c src/game/state.c
 * build/test/plan original/ISF.TAP > test/next/lists/game.list */
#include <stdio.h>
#include <stdlib.h>

#include "../../src/play/rules.c"
#include "../../src/play/cost.c"

static uint8_t memory[65536];
static uint8_t list[400000];            /* the controls for each tick */
static char extra[400000][24];          /* what a FIRE at this tick chooses */
static uint8_t key, choice;             /* choice: 0 pick up, else drop this object */
static int waited, won;

uint8_t org(uint16_t a) { return memory[a]; }
uint16_t orgw(uint16_t a) { return memory[a] | memory[a + 1] << 8; }
void org_put(uint16_t a, uint8_t v) { memory[a] = v; }
void org_copy(void *to, uint16_t a, uint16_t n) { memcpy(to, memory + a, n); }
void org_move(uint16_t to, uint16_t a, uint16_t n) { memmove(memory + to, memory + a, n); }
void machine_wait(void) { waited = 1; }
uint8_t machine_ticked(void) { uint8_t t = !waited; waited = 0; return t; }
void machine_now(void) { }
uint8_t controls(uint8_t ask) { (void)ask; return key; }
uint8_t key_menu(void) { return 0; }
void sound(uint8_t n) { (void)n; }
void border(uint8_t c) { (void)c; }
void screen_new(uint8_t k) { (void)k; }
void screen_show(void) { }
void draw_block(uint8_t r, uint8_t c, uint16_t b, uint16_t t) { (void)r; (void)c; (void)b; (void)t; }
void draw_hole(uint8_t r, uint8_t c) { (void)r; (void)c; }
void draw_floor(void) { }
void draw_marker(uint8_t x, uint8_t y) { (void)x; (void)y; }
void draw_panel(void) { }
void draw_lives(void) { }
void draw_text(uint8_t r, uint8_t c, uint16_t t, uint8_t n, uint8_t k) { (void)r; (void)c; (void)t; (void)n; (void)k; }
void things_load(void) { }
void things_show(void) { }
void effect_life(void) { }
void menu(void) { }
static jmp_buf over;
void game_over(void) { longjmp(over, 1); }
void game_won(void) { won = 1; longjmp(over, 1); }

/* What the options do, without the windows. */
void options(void)
{
    uint8_t i;
    uint16_t at = places();

    tick();
    running = 0;
    tick();
    if (!choice) {
        uint8_t object = near();
        for (i = 0; pockets[i]; ++i)
            ;
        pockets[i] = object;
        while (org(at) != object)
            at += 3;
        org_put(at, 0);
        org_put(at + 1, 0);
        org_put(at + 2, 0);
    } else {
        while (org(at))
            at += 3;
        org_put(at, choice);
        org_put(at + 1, P->x);
        org_put(at + 2, P->y + 16);
        for (i = 0; pockets[i] != choice; ++i)
            ;
        pockets[i] = 0;
    }
    enter();
}

/* All that changes, apart from the bits of the room. */
typedef struct {
    thing_t things[THINGS];
    uint8_t room, exits[4], pockets[POCKETS], energy, lives, running;
    uint16_t play_ticks, clock;
    enemy_t enemies[THINGS - 1];
    uint8_t enemy_count, moving, ticked, player_frame, ring[2];
    uint8_t places[ORG_PLACES_LEN];
    int waited;
} state_t;

#define ALL(X) X(things) X(exits) X(pockets) X(ring)
#define ONE(X) X(room) X(energy) X(lives) X(running) X(play_ticks) X(clock) X(enemy_count) X(moving) X(ticked) X(player_frame) X(waited)

static void keep(state_t *s)
{
#define K(n) memcpy(s->n, n, sizeof(s->n));
#define K1(n) s->n = n;
    ALL(K) ONE(K1)
    memcpy(s->enemies, enemy_space, sizeof(enemy_space));
    memcpy(s->places, memory + ORG_PLACES, ORG_PLACES_LEN);
}

static void back(const state_t *s)
{
#define B(n) memcpy(n, s->n, sizeof(s->n));
#define B1(n) n = s->n;
    ALL(B) ONE(B1)
    memcpy(enemy_space, s->enemies, sizeof(enemy_space));
    memcpy(memory + ORG_PLACES, s->places, ORG_PLACES_LEN);
}

/* One pass, as game_start runs it. 0 when the game is over. */
static int one(uint8_t k)
{
    volatile int from = play_ticks;

    key = k;
    if (setjmp(over)) {
        memset(list + from, k, play_ticks - from + 1);
        return 0;
    }
    ticked = 0;
    if (!setjmp(pass_out))
        pass();
    if (!ticked)
        clock_start(0);
    if (machine_ticked())
        tick_run();
    memset(list + from, k, play_ticks - from);
    return 1;
}

typedef struct {
    state_t s;
    int parent, cost, next;     /* next: another place with the same cost */
    uint8_t k;
} node_t;
static node_t *nodes;
#define NODES 200000
#define COSTS 40000

/* Goes to room `to`, or near object `object`, on the cheapest way. */
static void go(uint8_t to, uint8_t object)
{
    static const uint8_t moves[] = { LEFT, RIGHT, UP, UP | LEFT, UP | RIGHT, 0 };
    static uint8_t seen[256][256];
    static uint8_t room_bits[BITS];
    static int path[NODES];
    static int queue[COSTS];
    uint8_t here = room, m;
    int n = 1, i, best, length, r, lost, cost = 0;

    memset(seen, 0, sizeof(seen));
    memcpy(room_bits, bit_space, BITS);
    keep(&nodes[0].s);
    nodes[0].parent = -1;
    nodes[0].cost = 0;
    nodes[0].next = -1;
    memset(queue, 0xFF, sizeof(queue));
    queue[0] = 0;
    for (;;) {
        while (cost < COSTS && queue[cost] < 0)
            ++cost;
        if (cost == COSTS) {
            fprintf(stderr, "no way in room %d to %d, object %d\n", here, to, object);
            exit(1);
        }
        best = queue[cost];
        queue[cost] = nodes[best].next;
        back(&nodes[best].s);
        if (seen[P->x][P->y]++)
            continue;
        for (m = 0; m < sizeof(moves); ++m) {
            back(&nodes[best].s);
            memcpy(bit_space, room_bits, BITS);
            lost = energy + 20 * lives;
            for (r = 1, i = moves[m] ? 1 : 5; i && r; --i)
                r = one(moves[m]);
            if (!r && !won)
                continue;
            nodes[n].cost = nodes[best].cost + play_ticks - nodes[best].s.play_ticks + 40 * (lost - energy - 20 * lives);
            nodes[n].parent = best;
            nodes[n].k = moves[m];
            keep(&nodes[n].s);
            if (won || (object ? room == here && near() == object && on_ground() : room == to)) {
                /* again from the start, so that the list has it */
                for (length = 0, i = n; i > 0; i = nodes[i].parent)
                    path[length++] = i;
                back(&nodes[0].s);
                memcpy(bit_space, room_bits, BITS);
                won = 0;
                while (length--)
                    for (i = nodes[path[length]].k ? 1 : 5; i && one(nodes[path[length]].k); --i)
                        ;
                fprintf(stderr, "room %2d x %3d y %3d energy %2d lives %d tick %d\n", room, P->x, P->y, energy, lives, play_ticks);
                return;
            }
            if (room == here && !seen[P->x][P->y] && nodes[n].cost < COSTS) {
                nodes[n].next = queue[nodes[n].cost];
                queue[nodes[n].cost] = n;
                if (++n == NODES) {
                    fprintf(stderr, "too many places\n");
                    exit(1);
                }
            }
        }
    }
}

static void fire(uint8_t drop)
{
    int from = play_ticks, i, n = 1;

    choice = drop;
    if (drop) {
        for (i = 0; pockets[i] != drop; ++i)
            n += pockets[i] != 0;
        snprintf(extra[from], sizeof(extra[from]), "window D26 F\ndrop %d", n);
    } else {
        strcpy(extra[from], "window F");
    }
    one(FIRE);
    fprintf(stderr, "  %s, pockets %d %d %d %d %d\n", drop ? "drop" : "take", pockets[0], pockets[1], pockets[2], pockets[3], pockets[4]);
}

int main(int argc, char **argv)
{
    /* rooms, -n: take object n, 100 + n: drop it */
    static const int way[] = {
        2, -3, 3, 4, 15, 16, 17, 30, 31, -2, 32, 33, -1, 32, 31, 30, 17,
        /* the keys of room 8 open room 38 */
        16, 15, 4, 5, 6, 7, 8, -8, 7, 6, 5, 4, 15, 16, 17, 102, 101,
        30, 31, 32, 33, 34, 38, -5, 108, 39, -21, 38, 34, 35, 36, 37, -24, 36, 35, 34, 33, 32, 31, 30, 17, 103, -2, -1,
        /* two parts to room 10 */
        16, 15, 4, 5, 6, 7, 8, 9, 10, 121, 124, 9, 8, 7, 6, 5, 14, -6, 5, 4, 3, 2, -4, 3, 4, 5, 6, 7, 8, 9, 10,
        23, 22, 105, 21, 104, 24, -22, 21, 20, 19, 18, 28, 29, -20, 28, 106, 18, 17, 16, 15, 4, 5, 6, 7, 8, 9, 10,
        101, 102, -21, -24, 11, -23, 12, 13, 0
    };
    static uint8_t tap[60000];
    FILE *f = fopen(argv[1], "rb");
    const int *w;
    int i, j;

    if (argc < 2 || !f || !fread(tap, 1, sizeof(tap), f))
        return 1;
    memcpy(memory + ORG_FIRST, tap + 5987, 40535);
    nodes = malloc(NODES * sizeof(node_t));
    org_move(ORG_PLACES_KEPT, ORG_PLACES, ORG_PLACES_LEN);
    org_copy(ring, ORG_RINGS, sizeof(ring));
    bits_panel();
    game_reset();
    room = 1;
    P->x = 0x0A;
    P->y = 0x9F;
    if (!setjmp(pass_out))
        enter();
    if (machine_ticked())
        tick_run();
    for (w = way; *w && !won; ++w) {
        if (*w < 0) {
            go(0, -*w);
            fire(0);
        } else if (*w > 100) {
            while (!on_ground())
                one(0);
            fire(*w - 100);
        } else {
            go(*w, 0);
        }
    }
    printf("# A whole game: test/rules/plan.c found it. It ends in room 13 with the five parts.\n");
    /* and one tick more, in which room 13 ends the game */
    for (i = 0; i <= play_ticks; i = j) {
        for (j = i + 1; j <= play_ticks && list[j] == list[i] && !extra[j][0] && !extra[i][0]; ++j)
            ;
        printf("keys %s%s%s%s%s %d\n", list[i] & LEFT ? "L" : "", list[i] & RIGHT ? "R" : "", list[i] & UP ? "U" : "",
               list[i] & FIRE ? "F" : "", list[i] ? "" : "-", j - i);
        if (extra[i][0])
            puts(extra[i]);
    }
    fprintf(stderr, won ? "won at tick %d\n" : "NOT WON at tick %d\n", play_ticks);
    return !won;
}
