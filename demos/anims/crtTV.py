import time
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
tick             = 0
scanline_y       = 0
v_scroll         = 0
glitch_type      = 0  # 0: None, 1: Roll, 2: Tear, 3: Ghost
glitch_timer     = 0

# ── Helpers ───────────────────────────────────────────────────────────────────
def draw_snow(density=200, brightness=255):
    """High-speed salt-and-pepper static."""
    for _ in range(density):
        rx = random.randint(0, SCREEN_W - 1)
        ry = random.randint(0, SCREEN_H - 1)
        lum = random.randint(0, brightness)
        screen.pen = color.rgb(lum, lum, lum)
        screen.rectangle(rx, ry, 1, 1)

# ── Update loop ───────────────────────────────────────────────────────────────
def update():
    global tick, scanline_y, v_scroll, glitch_type, glitch_timer

    # 1. Base Phosphor
    screen.pen = color.rgb(10, 10, 15)
    screen.clear()

    # Determine current chaotic state
    # We change the 'glitch profile' every few seconds
    if time.ticks_ms() > glitch_timer:
        glitch_type = random.randint(0, 4) # 0 is 'mostly snow', others are 'zaps'
        glitch_timer = time.ticks_ms() + random.randint(500, 3000)

    # ── Render Logic ──────────────────────────────────────────────────────────

    # ── TYPE 0: HEAVY SNOW (Waiting for signal)
    if glitch_type == 0:
        draw_snow(300, 200)
        if random.random() < 0.1: # Tiny peeks of logo
            if img:
                screen.blit(img, vec2(0, 0))

    # ── TYPE 1: VERTICAL ROLL (Hold Failure)
    elif glitch_type == 1:
        draw_snow(100, 150)
        v_scroll = (v_scroll + 2) % SCREEN_H
        if img:
            screen.blit(img, vec2(0, v_scroll))
            screen.blit(img, vec2(0, v_scroll - SCREEN_H))

    # ── TYPE 2: HORIZONTAL TEAR (Sync Failure)
    elif glitch_type == 2:
        draw_snow(80, 127)
        if img:
            # Draw slices of the logo offset randomly
            for _s in range(0, SCREEN_H, 4):
                offset = random.randint(-4, 4) if random.random() < 0.3 else 0
                # We use a trick: blit the whole image but obscured by snow except this slice
                # (Simulated by drawing the logo then 'shaking' it)
                screen.blit(img, vec2(offset, 0))

    # ── TYPE 3: THE "GHOST" (Signal bleeding through)
    elif glitch_type == 3:
        draw_snow(400, 255) # Max noise
        if img and random.random() < 0.2:
            screen.blit(img, vec2(0, 0)) # Logo only flickers in occasionally

    # ── TYPE 4: THE "ZAP" (High Voltage Interference)
    elif glitch_type == 4:
        if img:
            screen.blit(img, vec2(0, 0))
        draw_snow(50, 100)
        # Random bright white bars
        screen.pen = color.rgb(255, 255, 255)
        for _ in range(3):
            screen.rectangle(0, random.randint(0, SCREEN_H), SCREEN_W, random.randint(1, 3))

    # ── Global CRT Overlays ───────────────────────────────────────────────────

    # Scanline - always present but moves at different speeds
    scan_speed = 3 if glitch_type == 4 else 1
    screen.pen = color.rgb(200, 200, 255)
    screen.rectangle(0, scanline_y, SCREEN_W, 1)
    scanline_y = (scanline_y + scan_speed) % SCREEN_H

    # Occasional "Power Off" scare
    if random.random() < 0.001:
        # Trigger a 1-second white-out instead of full off for variety
        screen.pen = color.rgb(255, 255, 255)
        screen.clear()

    tick += 1

run(update)
