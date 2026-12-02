import time
import random
import math
import picovector
from picovector import vec2

# ──────────────────────────────────────────────────────────────────────────────
# CONFIGURATION & CONSTANTS
# ──────────────────────────────────────────────────────────────────────────────

badge.mode(LORES)
SCREEN_W, SCREEN_H = 40, 26

# Animation Phases
PHASE_REVEAL      = 0
PHASE_FLICKER     = 1
PHASE_WHITEOUT    = 2
PHASE_CURVE_IN    = 3
PHASE_EXPLODE     = 4
PHASE_REASSEMBLE  = 5
PHASE_FADE_OUT    = 6

# ──────────────────────────────────────────────────────────────────────────────
# GLOBAL STATE & ASSETS
# ──────────────────────────────────────────────────────────────────────────────

current_phase     = PHASE_REVEAL
phase_start_time  = time.ticks_ms()

# Pixel & Particle State
pixel_map         = []
pixels_cleared    = 0
flicker_list      = []
flicker_timer     = 0
next_event_time   = 0

# Whiteout & Particle Physics
whiteout_map      = []
whiteout_count    = 0
whiteout_dir      = 1
particles         = []
curve_x_pos       = 80.0

# Asset Loading
try:
    img_logo = picovector.image.load("/system/apps/tutorial/logo.png")
except Exception:  # noqa: BLE001
    img_logo = None

# ──────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ──────────────────────────────────────────────────────────────────────────────

def build_pixel_map():
    """Creates a randomized list of all screen coordinates for reveal/fade."""
    global pixel_map, pixels_cleared
    pixel_map = [(x, y) for x in range(SCREEN_W) for y in range(SCREEN_H)]

    # Manual Fisher-Yates shuffle for MicroPython compatibility
    for i in range(len(pixel_map) - 1, 0, -1):
        j = random.randint(0, i)
        pixel_map[i], pixel_map[j] = pixel_map[j], pixel_map[i]

    pixels_cleared = 0

def build_whiteout_map():
    """Initializes coordinates for the whiteout flash transition."""
    global whiteout_map, whiteout_count, whiteout_dir
    whiteout_map = [(x, y) for x in range(SCREEN_W) for y in range(SCREEN_H)]

    # Manual Fisher-Yates shuffle
    for i in range(len(whiteout_map) - 1, 0, -1):
        j = random.randint(0, i)
        whiteout_map[i], whiteout_map[j] = whiteout_map[j], whiteout_map[i]

    whiteout_count = 0
    whiteout_dir = 1

def generate_flicker_points():
    """Generates a small set of random coordinates for the flicker effect."""
    global flicker_list
    count = random.randint(10, 40)
    flicker_list = [
        (random.randint(0, SCREEN_W - 1), random.randint(0, SCREEN_H - 1))
        for _ in range(count)
    ]

def build_particle_system():
    """Converts the image area into individual particles with velocities."""
    global particles
    particles = []
    for x in range(SCREEN_W):
        for y in range(SCREEN_H):
            # Calculate explosion vector from center
            vx = (x - 19) * random.uniform(0.1, 0.5)
            vy = (y - 13) * random.uniform(0.1, 0.5)
            particles.append({
                "x": float(x), "y": float(y),
                "tx": float(x), "ty": float(y),
                "vx": vx, "vy": vy
            })

# ──────────────────────────────────────────────────────────────────────────────
# MAIN UPDATE LOOP
# ──────────────────────────────────────────────────────────────────────────────

def update():
    global current_phase, pixels_cleared, flicker_timer, next_event_time
    global whiteout_count, whiteout_dir, curve_x_pos

    now = time.ticks_ms()

    # Manual override trigger (Button B)
    if badge.pressed(BUTTON_B):
        current_phase = PHASE_CURVE_IN
        curve_x_pos   = 80.0

    screen.pen = color.rgb(0, 0, 0, 255)
    screen.clear()

    # ── PHASE 0: REVEAL (Random Pixel Unmasking) ──────────────────────────────
    if current_phase == PHASE_REVEAL:
        if img_logo:
            screen.blit(img_logo, vec2(0, 0))

        screen.pen = color.rgb(255, 255, 255, 255)
        for i in range(pixels_cleared, len(pixel_map)):
            x, y = pixel_map[i]
            screen.rectangle(x, y, 1, 1)

        pixels_cleared += 15
        if pixels_cleared >= len(pixel_map):
            current_phase = PHASE_FLICKER
            generate_flicker_points()
            flicker_timer   = now
            next_event_time = now + random.randint(8000, 20000)

    # ── PHASE 1: FLICKER (Simulated Signal Noise) ─────────────────────────────
    elif current_phase == PHASE_FLICKER:
        if img_logo:
            screen.blit(img_logo, vec2(0, 0))

        screen.pen = color.rgb(0, 0, 0, 255)
        for px, py in flicker_list:
            screen.rectangle(px, py, 1, 1)

        if now - flicker_timer > random.randint(100, 300):
            generate_flicker_points()
            flicker_timer = now

        if now > next_event_time:
            if random.randint(0, 1) == 0:
                build_pixel_map()
                current_phase = PHASE_REVEAL
            else:
                build_whiteout_map()
                current_phase = PHASE_WHITEOUT

    # ── PHASE 2: WHITEOUT (Full-Screen Flash Transition) ──────────────────────
    elif current_phase == PHASE_WHITEOUT:
        if img_logo:
            screen.blit(img_logo, vec2(0, 0))

        screen.pen = color.rgb(255, 255, 255, 255)
        for i in range(whiteout_count):
            x, y = whiteout_map[i]
            screen.rectangle(x, y, 1, 1)

        whiteout_count += whiteout_dir * 5

        if whiteout_count >= len(whiteout_map):
            whiteout_count, whiteout_dir = len(whiteout_map), -1
        elif whiteout_count <= 0:
            current_phase = PHASE_FLICKER
            generate_flicker_points()
            flicker_timer   = now
            next_event_time = now + random.randint(8000, 20000)

    # ── PHASE 3: CURVE IN (Sinusoidal Entrance) ───────────────────────────────
    elif current_phase == PHASE_CURVE_IN:
        offset_y = math.sin(curve_x_pos * 0.2) * 6
        if img_logo:
            screen.blit(img_logo, vec2(int(curve_x_pos - 40), int(offset_y)))

        curve_x_pos -= 3
        if curve_x_pos <= 40:
            curve_x_pos = 40
            build_particle_system()
            current_phase = PHASE_EXPLODE

    # ── PHASE 4: EXPLODE (Particles Dispersing) ───────────────────────────────
    elif current_phase == PHASE_EXPLODE:
        screen.pen = color.rgb(255, 255, 255, 255)
        all_off_screen = True

        for p in particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            px, py = int(p["x"]), int(p["y"])

            if 0 <= px < SCREEN_W and 0 <= py < SCREEN_H:
                screen.rectangle(px, py, 1, 1)
                all_off_screen = False

        if all_off_screen:
            # Prepare particles for reassembly from random outer positions
            for p in particles:
                p["x"] = float(random.randint(-20, 60))
                p["y"] = float(random.randint(-10, 36))
                p["vx"] = (p["tx"] - p["x"]) * 0.1
                p["vy"] = (p["ty"] - p["y"]) * 0.1
            current_phase = PHASE_REASSEMBLE

    # ── PHASE 5: REASSEMBLE (Gathering at Targets) ────────────────────────────
    elif current_phase == PHASE_REASSEMBLE:
        screen.pen = color.rgb(255, 255, 255, 255)
        is_finished = True

        for p in particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            # Ease the velocity for a smooth landing
            p["vx"], p["vy"] = p["vx"] * 0.85, p["vy"] * 0.85

            px, py = int(p["x"]), int(p["y"])
            if 0 <= px < SCREEN_W and 0 <= py < SCREEN_H:
                screen.rectangle(px, py, 1, 1)

            if abs(p["x"] - p["tx"]) > 0.5 or abs(p["y"] - p["ty"]) > 0.5:
                is_finished = False

        if is_finished:
            build_pixel_map()
            current_phase  = PHASE_FADE_OUT
            pixels_cleared = 0

    # ── PHASE 6: FADE OUT (Random Pixel Masking) ──────────────────────────────
    elif current_phase == PHASE_FADE_OUT:
        if img_logo:
            screen.blit(img_logo, vec2(0, 0))

        screen.pen = color.rgb(0, 0, 0, 255)
        for i in range(pixels_cleared, len(pixel_map)):
            x, y = pixel_map[i]
            screen.rectangle(x, y, 1, 1)

        pixels_cleared += 10
        if pixels_cleared >= len(pixel_map):
            current_phase = PHASE_FLICKER
            generate_flicker_points()
            flicker_timer   = now
            next_event_time = now + random.randint(8000, 20000)

# ──────────────────────────────────────────────────────────────────────────────
# EXECUTION
# ──────────────────────────────────────────────────────────────────────────────

build_pixel_map()
run(update)
