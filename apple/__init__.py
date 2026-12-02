import time, random

badge.mode(LORES)
SCREEN_W, SCREEN_H = 40, 26

tick = 0

C64_COLORS = [
    (136, 0, 0),     # Red
    (0, 220, 220),   # Cyan
    (204, 68, 204),  # Violet
    (0, 204, 85),    # Green
    (0, 0, 200),     # Blue
    (238, 238, 50),  # Yellow
    (230, 110, 20),  # Orange
    (120, 255, 80),  # Light Green
    (40, 140, 255),  # Light Blue
]

C64_BG_BLUE = color.rgb(0, 0, 170)
C64_FG_BLUE = color.rgb(80, 160, 255)

def update():
    global tick

    now = time.ticks_ms()
    phase = int(now / 2000) % 3
    
    # 1. Flickering raster loading bars across the whole screen
    y = 0
    while y < SCREEN_H:
        if phase == 0:
            bar_h = random.choice([1, 2])
            c = random.choice(C64_COLORS)
        elif phase == 1:
            bar_h = random.choice([2, 3, 4])
            c = random.choice(C64_COLORS)
        else:
            bar_h = 2
            c = C64_COLORS[(y // 2 + tick) % len(C64_COLORS)]

        screen.pen = color.rgb(c[0], c[1], c[2])
        screen.rectangle(0, y, SCREEN_W, bar_h)
        y += bar_h

    # 2. Measure "C64" first and auto-size the inner box with padding
    screen.font = rom_font.compass
    label = "C64"
    tw, th = screen.measure_text(label)

    box_w = min(SCREEN_W - 6, tw + 6)
    box_h = min(SCREEN_H - 6, th + 4)
    box_x = (SCREEN_W - box_w) // 2
    box_y = (SCREEN_H - box_h) // 2
    
    screen.pen = C64_BG_BLUE
    screen.rectangle(box_x, box_y, box_w, box_h)

    # 3. Draw "C64" centered inside the box
    tx = (SCREEN_W - tw) // 2
    ty = ((SCREEN_H - th) // 2) - 1

    screen.pen = C64_FG_BLUE
    screen.text(label, tx, ty)

    tick += 1
    time.sleep_ms(45)

run(update)