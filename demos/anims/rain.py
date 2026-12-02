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
# Each drop: [x, y, speed]
drops = []
for x in range(SCREEN_W):
    # Start drops at different heights off-screen for a natural entrance
    drops.append([x, random.uniform(-30, 0), random.uniform(0.1, 0.25)])

# ── Update loop ───────────────────────────────────────────────────────────────
def update():
    # 1. Clear with a very dark digital green base
    screen.pen = color.rgb(0, 5, 0)
    screen.clear()

    # 2. Draw the Logo (The Ghost)
    # Keeping it at 120 alpha makes it feel part of the digital stream
    if img:
        screen.alpha = 120
        screen.blit(img, vec2(0, 0))
        screen.alpha = 255

    # 3. Draw Rain with Trails
    for i in range(len(drops)):
        d = drops[i]

        # Move the drop slowly
        d[1] += d[2]

        # Reset if it leaves the bottom
        if d[1] > SCREEN_H + 10:
            d[1] = random.uniform(-15, 0)
            d[2] = random.uniform(0.1, 0.25)

        x = int(d[0])
        y = int(d[1])

        # ── Draw the Trail ────────────────────────────────────────────────────
        # We draw 6 pixels behind the head, getting darker as they go
        for t in range(7):
            ty = y - t
            # Only draw if the tail pixel is actually on the screen
            if 0 <= ty < SCREEN_H:
                # Calculate fade: head (0) is bright, tail (6) is dark
                # head: 255, tail: ~40
                brightness = int(255 * (1.0 - (t / 8.0)))

                if t == 0:
                    # The leading "Spark"
                    screen.pen = color.rgb(180, 255, 180)
                else:
                    # The fading green trail
                    screen.pen = color.rgb(0, brightness // 2, 0)

                screen.rectangle(x, ty, 1, 1)

run(update)
