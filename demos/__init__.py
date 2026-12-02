import time
import math
import random
import picovector
from picovector import vec2

badge.mode(LORES)
SCREEN_W, SCREEN_H = 40, 26

# ── Modes ─────────────────────────────────────────────────────────────────────
MODE_PSYCH      = 0
MODE_CRT        = 1
MODE_RAIN       = 2
MODE_MATRIX     = 3
TOTAL_MODES     = 4

# ── Global State ──────────────────────────────────────────────────────────────
current_mode     = MODE_PSYCH
last_button_time = 0
tick             = 0.0

# Image Setup
try:
    img = picovector.image.load("/system/apps/demos/devcon.png")
except Exception:  # noqa: BLE001
    img = None

# CRT State
scanline_y       = 0
v_scroll         = 0
glitch_type      = 0
glitch_timer     = 0

# Shared Column State for Rain & Matrix
# [x, y_pos, speed, seed]
columns = [[x, random.uniform(-20, 0), random.uniform(0.1, 0.3), random.getrandbits(32)] for x in range(SCREEN_W)]

# ── Helpers ───────────────────────────────────────────────────────────────────
def draw_snow(density=200, brightness=255):
    for _ in range(density):
        rx, ry = random.randint(0, 39), random.randint(0, 25)
        lum = random.randint(0, brightness)
        screen.pen = color.rgb(lum, lum, lum)
        screen.rectangle(rx, ry, 1, 1)

# ── Update Loop ───────────────────────────────────────────────────────────────
def update():
    global current_mode, last_button_time, tick, scanline_y, v_scroll, glitch_type, glitch_timer

    now = time.ticks_ms()

    # ── Input Handling ────────────────────────────────────────────────────────
    if now - last_button_time > 300:
        changed = False
        if badge.pressed(BUTTON_C):
            current_mode = (current_mode + 1) % TOTAL_MODES
            changed = True
        elif badge.pressed(BUTTON_A):
            current_mode = (current_mode - 1) % TOTAL_MODES
            changed = True

        if changed:
            last_button_time = now
            screen.clear()
            return

    # ── MODE 0: PSYCHEDELIC (Ghost Alpha Reveal) ──────────────────────────────
    if current_mode == MODE_PSYCH:
        screen.pen = color.rgb(10, 5, 25)
        screen.clear()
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
                    screen.pen = color.rgb(int(b["r"]*fade), int(b["g"]*fade), int(b["b"]*fade))
                    screen.circle(b["x"], b["y"], r_step)
        if img:
            cycle_val = math.sin(now / 1590)
            alpha_fade = max(0, int((cycle_val + 0.2) * 140))
            if alpha_fade > 0:
                screen.alpha = alpha_fade
                screen.blit(img, vec2(0, 0))
        screen.alpha = 255
        tick += 0.015

    # ── MODE 1: CRT (Chaotic Signal) ──────────────────────────────────────────
    elif current_mode == MODE_CRT:
        screen.pen = color.rgb(10, 10, 15)
        screen.clear()
        if now > glitch_timer:
            glitch_type = random.randint(0, 4)
            glitch_timer = now + random.randint(500, 3000)
        if glitch_type == 0:
            draw_snow(300, 200)
            if random.random() < 0.1 and img:
                screen.blit(img, vec2(0, 0))
        elif glitch_type == 1:
            draw_snow(100, 150)
            v_scroll = (v_scroll + 2) % SCREEN_H
            if img:
                screen.blit(img, vec2(0, v_scroll))
                screen.blit(img, vec2(0, v_scroll - SCREEN_H))
        elif glitch_type == 2:
            draw_snow(80, 127)
            if img:
                for _s in range(0, SCREEN_H, 4):
                    offset = random.randint(-4, 4) if random.random() < 0.3 else 0
                    screen.blit(img, vec2(offset, 0))
        elif glitch_type == 3:
            draw_snow(400, 255)
            if img and random.random() < 0.2:
                screen.blit(img, vec2(0, 0))
        elif glitch_type == 4:
            if img:
                screen.blit(img, vec2(0, 0))
            draw_snow(50, 100)
            screen.pen = color.rgb(255, 255, 255)
            for _ in range(3):
                screen.rectangle(0, random.randint(0, 25), SCREEN_W, random.randint(1, 3))
        scan_speed = 3 if glitch_type == 4 else 1
        screen.pen = color.rgb(200, 200, 255)
        screen.rectangle(0, scanline_y, SCREEN_W, 1)
        scanline_y = (scanline_y + scan_speed) % SCREEN_H
        if random.random() < 0.001:
            screen.pen = color.rgb(255, 255, 255)
            screen.clear()

    # ── MODE 2: RAIN (Atmospheric Falling Trails) ────────────────────────────
    elif current_mode == MODE_RAIN:
        screen.pen = color.rgb(0, 5, 0)
        screen.clear()
        if img:
            screen.alpha = 100
            screen.blit(img, vec2(0, 0))
            screen.alpha = 255
        for col in columns:
            col[1] += col[2] # Fall
            if col[1] > SCREEN_H + 5:
                col[1] = random.uniform(-10, 0)
            x, y = int(col[0]), int(col[1])
            for t in range(6): # Long trails
                if 0 <= y - t < SCREEN_H:
                    lum = int(200 * (1.0 - (t / 6.0)))
                    screen.pen = color.rgb(0, lum, 0)
                    screen.rectangle(x, y - t, 1, 1)

    # ── MODE 3: MATRIX (Terminal Upward Hex/Binary) ───────────────────────────
    elif current_mode == MODE_MATRIX:
        screen.pen = color.rgb(0, 5, 0)
        screen.clear()
        if img:
            screen.alpha = 140 if random.random() > 0.05 else 255
            screen.blit(img, vec2(0, 0))
            screen.alpha = 255
        for x in range(0, SCREEN_W, 2):
            col = columns[x]
            col[0] -= col[2] * 1.5 # Scroll Up
            if col[0] < 0:
                col[0] = SCREEN_H
                col[3] = random.getrandbits(32)
            for y_idx in range(13):
                y_pos = int(col[0] + (y_idx * 2)) % SCREEN_H
                is_bit_on = (col[3] >> y_idx) & 1
                if is_bit_on:
                    screen.pen = color.rgb(0, 180, 0)
                    if (col[3] >> (y_idx + 13)) & 1:
                        screen.rectangle(x, y_pos, 1, 1) # Dot
                    else:
                        screen.rectangle(x, y_pos, 1, 2) # Dash
        if random.random() < 0.03:
            screen.pen = color.rgb(0, 255, 0)
            screen.rectangle(0, random.randint(0, SCREEN_H-1), SCREEN_W, 1)

run(update)
