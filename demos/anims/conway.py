import random
import time

badge.mode(LORES)

SCREEN_W, SCREEN_H = 40, 26
CELL_COUNT = SCREEN_W * SCREEN_H

# ── Tuning ────────────────────────────────────────────────────────────────────
STEP_INTERVAL_MS = 120        # ~8 generations per second — readable on a 40x26 grid
SEED_DENSITY = 0.30           # ~30% alive at seed, the sweet spot for varied evolution
DECAY_FRAMES = 3              # ghost trail length for cells that just died
STAGNATION_LIMIT = 40         # reseed if no cell flipped this many gens (still-life)
MAX_GENS = 600                # hard reseed cap so period-2 oscillators don't loop forever

# ── State ─────────────────────────────────────────────────────────────────────
# Flat bytearrays index as y * SCREEN_W + x. 1 = alive, 0 = dead.
cells       = bytearray(CELL_COUNT)
next_cells  = bytearray(CELL_COUNT)
# decay[i]: 0 = alive, 1..DECAY_FRAMES = ghosting (lower = brighter), >DECAY_FRAMES = fully dead.
decay       = bytearray(CELL_COUNT)

gens_since_change = 0
gen_count = 0
next_step_ms = 0


def seed():
    for i in range(CELL_COUNT):
        alive = 1 if random.random() < SEED_DENSITY else 0
        cells[i] = alive
        decay[i] = 0 if alive else DECAY_FRAMES + 1


def step():
    # Toroidal Conway
    for y in range(SCREEN_H):
        ym = (y - 1) % SCREEN_H
        yp = (y + 1) % SCREEN_H
        row   = y  * SCREEN_W
        rowm  = ym * SCREEN_W
        rowp  = yp * SCREEN_W
        for x in range(SCREEN_W):
            xm = (x - 1) % SCREEN_W
            xp = (x + 1) % SCREEN_W
            n = (cells[rowm + xm] + cells[rowm + x] + cells[rowm + xp]
                 + cells[row  + xm]                  + cells[row  + xp]
                 + cells[rowp + xm] + cells[rowp + x] + cells[rowp + xp])
            i = row + x
            if cells[i]:
                next_cells[i] = 1 if (n == 2 or n == 3) else 0
            else:
                next_cells[i] = 1 if n == 3 else 0


def commit():
    changed = False
    for i in range(CELL_COUNT):
        new = next_cells[i]
        if new != cells[i]:
            changed = True
        if new:
            decay[i] = 0
        elif decay[i] <= DECAY_FRAMES:
            decay[i] += 1
        cells[i] = new
    return changed


def render():
    screen.pen = color.black
    screen.clear()
    for y in range(SCREEN_H):
        row = y * SCREEN_W
        for x in range(SCREEN_W):
            i = row + x
            if cells[i]:
                screen.pen = color.white
                screen.rectangle(x, y, 1, 1)
            else:
                d = decay[i]
                if d <= DECAY_FRAMES:
                    level = 180 - d * 50
                    screen.pen = color.rgb(level, level, level)
                    screen.rectangle(x, y, 1, 1)


seed()


def update():
    global gens_since_change, gen_count, next_step_ms
    now = time.ticks_ms()

    if now >= next_step_ms:
        step()
        if commit():
            gens_since_change = 0
        else:
            gens_since_change += 1
        gen_count += 1
        next_step_ms = now + STEP_INTERVAL_MS

        if gens_since_change >= STAGNATION_LIMIT or gen_count >= MAX_GENS:
            seed()
            gens_since_change = 0
            gen_count = 0

    render()


run(update)
