import time, random

badge.mode(LORES)
SCREEN_W, SCREEN_H = 40, 26

# Classic Windows 95 3D Pipe Palettes: (Base, Highlight, Shadow)
PIPE_PALETTES = [
    ((0, 180, 0),    (130, 255, 130), (0, 80, 0)),     # Green
    ((0, 100, 230),  (130, 195, 255), (0, 45, 120)),   # Blue
    ((220, 30, 30),  (255, 150, 150), (110, 10, 10)),  # Red
    ((225, 185, 0),  (255, 245, 140), (120, 95, 0)),   # Yellow
    ((175, 40, 210), (240, 155, 255), (85, 15, 105)),  # Purple
    ((0, 195, 195),  (145, 255, 255), (0, 95, 95)),    # Cyan
    ((185, 185, 185),(250, 250, 250), (90, 90, 90)),   # Silver
]

# 6 Isometric 3D Directions (dx, dy)
ISO_DIRS = [
    (0, -1),  # Up
    (0, 1),   # Down
    (2, -1),  # Up-Right
    (-2, 1),  # Down-Left
    (-2, -1), # Up-Left
    (2, 1),   # Down-Right
]

# History list stores all drawn elements so they persist across frames:
# Each entry: ('joint', x, y, pal) or ('step', x1, y1, x2, y2, dx, pal)
draw_history = []

px, py = 20, 13
pdir = (2, -1)
palette = PIPE_PALETTES[0]
pipe_count = 0
steps_in_pipe = 0

def draw_ball_joint(x, y, pal):
    base, hi, sh = pal
    screen.pen = color.rgb(*sh)
    screen.rectangle(x - 1, y - 1, 3, 3)
    screen.pen = color.rgb(*base)
    screen.rectangle(x - 1, y - 1, 2, 2)
    screen.pen = color.rgb(*hi)
    screen.rectangle(x - 1, y - 1, 1, 1)

def draw_iso_step(x1, y1, x2, y2, dx, pal):
    base, hi, sh = pal
    if dx == 0:
        y_min = min(y1, y2)
        screen.pen = color.rgb(*hi)
        screen.rectangle(x1 - 1, y_min, 1, 2)
        screen.pen = color.rgb(*base)
        screen.rectangle(x1, y_min, 1, 2)
        screen.pen = color.rgb(*sh)
        screen.rectangle(x1 + 1, y_min, 1, 2)
    else:
        mx = (x1 + x2) // 2
        my = (y1 + y2) // 2
        for sx, sy in ((mx, my), (x2, y2)):
            screen.pen = color.rgb(*hi)
            screen.rectangle(sx, sy - 1, 1, 1)
            screen.pen = color.rgb(*base)
            screen.rectangle(sx, sy, 1, 1)
            screen.pen = color.rgb(*sh)
            screen.rectangle(sx, sy + 1, 1, 1)

def spawn_pipe():
    global px, py, pdir, palette, steps_in_pipe
    px = random.randrange(4, SCREEN_W - 4, 2)
    py = random.randint(4, SCREEN_H - 4)
    pdir = random.choice(ISO_DIRS)
    palette = random.choice(PIPE_PALETTES)
    steps_in_pipe = 0
    draw_history.append(('joint', px, py, palette))

spawn_pipe()

def update():
    global px, py, pdir, pipe_count, steps_in_pipe

    # 1. Advance the active pipe by one segment
    valid_dirs = []
    for dx, dy in ISO_DIRS:
        if dx == -pdir[0] and dy == -pdir[1]:
            continue
        nx = px + dx * 2
        ny = py + dy * 2
        if 3 <= nx <= SCREEN_W - 4 and 3 <= ny <= SCREEN_H - 4:
            valid_dirs.append((dx, dy))

    if not valid_dirs or steps_in_pipe >= 12:
        draw_history.append(('joint', px, py, palette))
        pipe_count += 1
        if pipe_count >= 7:
            draw_history.clear()
            pipe_count = 0
        spawn_pipe()
    else:
        if pdir in valid_dirs and random.random() < 0.65:
            next_dir = pdir
        else:
            next_dir = random.choice(valid_dirs)

        if next_dir != pdir:
            draw_history.append(('joint', px, py, palette))

        for _ in range(2):
            nx = px + next_dir[0]
            ny = py + next_dir[1]
            draw_history.append(('step', px, py, nx, ny, next_dir[0], palette))
            px, py = nx, ny

        pdir = next_dir
        steps_in_pipe += 1

    # 2. Clear and render the full accumulated pipe trails every frame
    screen.pen = color.rgb(0, 0, 0)
    screen.clear()

    for item in draw_history:
        if item[0] == 'joint':
            draw_ball_joint(item[1], item[2], item[3])
        else:
            draw_iso_step(item[1], item[2], item[3], item[4], item[5], item[6])

    # Controlled pace so you can watch each pipe grow and turn
    time.sleep_ms(120)

run(update)