import time
import math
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
tick  = 0.0
speed = 0.015

# ── Update loop ───────────────────────────────────────────────────────────────
def update():
    global tick

    # 1. Clear to the deep base
    screen.pen = color.rgb(10, 5, 25)
    screen.clear()

    # ── Ambient Lava Logic ──────────────────────────────────────────────────
    # We draw the liquid FIRST at full opacity (alpha 255)
    screen.alpha = 255

    blob_data = []
    for i in range(5):
        offset = i * 1.4
        cx = (SCREEN_W / 2) + math.sin(tick * 0.6 + offset) * 15
        cy = (SCREEN_H / 2) + math.cos(tick * 0.4 + offset) * 10

        r = int((math.sin(tick * 0.8 + offset) + 1) * 90)
        g = int((math.sin(tick * 0.8 + offset + 2.1) + 1) * 90)
        b = int((math.sin(tick * 0.8 + offset + 4.2) + 1) * 90)

        blob_data.append({"x": int(cx), "y": int(cy), "r": r, "g": g, "b": b})

    for r_step in range(20, 0, -2):
        fade = (1.0 - (r_step / 22.0)) ** 2
        for b in blob_data:
            if fade > 0.05:
                screen.pen = color.rgb(
                    int(b["r"] * fade),
                    int(b["g"] * fade),
                    int(b["b"] * fade)
                )
                screen.circle(b["x"], b["y"], r_step)

    # ── Logo Alpha Reveal ─────────────────────────────────────────────────────
    if img:
        # Calculate alpha based on a 10-second cycle
        # We use a sine wave mapped from 0 to 180 (not quite 255 so it stays 'ghostly')
        # cycle_val oscillates between -1.0 and 1.0
        cycle_val = math.sin(time.ticks_ms() / 1590)

        # We want it to stay 'off' for a while, then fade in
        # (cycle_val + 0.2) pushes it into the negatives for half the time
        alpha_fade = max(0, int((cycle_val + 0.2) * 140))

        if alpha_fade > 0:
            screen.alpha = alpha_fade
            # Blit the logo OVER the liquid
            screen.blit(img, vec2(0, 0))

    # Reset alpha to default so it doesn't mess up the next frame's clear
    screen.alpha = 255
    tick += speed

run(update)
