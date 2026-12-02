import time, os, sys
from picovector import vec2

# ──────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────────────────────
APP_DIR = "/system/apps/explosion"
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

badge.mode(LORES)

# SpriteSheet parameters: (filename, rows, columns)
sprites = SpriteSheet("explosion_grid.png", 3, 3)

# ──────────────────────────────────────────────────────────────────────────────
# MAIN UPDATE LOOP
# ──────────────────────────────────────────────────────────────────────────────

def update():
    screen.pen = color.rgb(0, 0, 0)
    screen.clear()

    if sprites:
        # Pacing: 220ms per frame. 9 total frames (0 to 8)
        idx = (badge.ticks // 220) % 9  
        
        # ALTERNATE SEQUENCE MAPPING:
        # This flips the parsing direction to read horizontally row-by-row
        row = idx % 3
        col = idx // 3  
        
        frame = sprites.sprite(row, col)
        
        # Position anchored at 0, 0
        screen.blit(frame, vec2(0, 0))

run(update)