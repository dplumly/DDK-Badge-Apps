import random
import picovector
from picovector import vec2

badge.mode(LORES)

SCREEN_W, SCREEN_H = 40, 26

# ── Image ─────────────────────────────────────────────────────────────────────
try:
    img = picovector.image.load("/system/apps/tutorial/logo.png")
except Exception:  # noqa: BLE001
    img = None

# ── State ─────────────────────────────────────────────────────────────────────
# Each column tracks its scroll offset and "character" density
columns = []
for _x in range(SCREEN_W):
    # [y_offset, scroll_speed, binary_seed]
    columns.append([random.uniform(0, SCREEN_H), random.uniform(0.1, 0.4), random.getrandbits(32)])

# ── Update loop ───────────────────────────────────────────────────────────────
def update():
    # 1. Terminal Black Background
    screen.pen = color.rgb(0, 5, 0)
    screen.clear()

    # 2. Draw the Logo (The "System ID")
    # We make it look like it's being scanned or decoded
    if img:
        # Subtle "flicker" for that damaged terminal look
        screen.alpha = 140 if random.random() > 0.05 else 255
        screen.blit(img, vec2(0, 0))
        screen.alpha = 255

    # 3. Binary Scroll Overlay
    for x in range(0, SCREEN_W, 2): # Space columns out for legibility
        col = columns[x]

        # Scroll upward (Terminal style)
        col[0] -= col[1]
        if col[0] < 0:
            col[0] = SCREEN_H
            col[2] = random.getrandbits(32) # New 'data'

        # Draw "Bits"
        for y_idx in range(13): # 13 chunks per column
            y_pos = int(col[0] + (y_idx * 2)) % SCREEN_H

            # Use the bits of the seed to decide if we draw a dot or a dash
            is_bit_on = (col[2] >> y_idx) & 1

            if is_bit_on:
                # Digital Green
                screen.pen = color.rgb(0, 180, 0)
                # Randomly draw a dot (bit 0) or a dash (bit 1)
                if (col[2] >> (y_idx + 13)) & 1:
                    screen.rectangle(x, y_pos, 1, 1) # Dot
                else:
                    screen.rectangle(x, y_pos, 1, 2) # Dash

    # 4. "Data Burst" Horizontal Interferences
    if random.random() < 0.03:
        screen.pen = color.rgb(0, 255, 0)
        screen.rectangle(0, random.randint(0, SCREEN_H), SCREEN_W, 1)

run(update)
