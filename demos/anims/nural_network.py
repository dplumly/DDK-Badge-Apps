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
# Each node: [x, y, vx, vy]
nodes = []
NUM_NODES = 12 # More nodes for a denser network
for _ in range(NUM_NODES):
    nodes.append([
        random.uniform(0, SCREEN_W),
        random.uniform(0, SCREEN_H),
        random.uniform(-0.1, 0.1), # Slower, more "fluid" drift
        random.uniform(-0.1, 0.1)
    ])

# ── Update loop ───────────────────────────────────────────────────────────────
def update():
    # 1. Deep Midnight Base
    screen.pen = color.rgb(2, 2, 8)
    screen.clear()

    # 2. Draw the Logo (The "Subconscious" layer)
    if img:
        screen.alpha = 110 # Keep it dim so the neural web sits "inside" it
        screen.blit(img, vec2(0, 0))
        screen.alpha = 255

    # 3. Update and Connect Nodes
    for i in range(NUM_NODES):
        n1 = nodes[i]

        # Slow drift
        n1[0] += n1[2]
        n1[1] += n1[3]

        # Soft wrap-around instead of bounce (feels more infinite)
        if n1[0] < 0:
            n1[0] = SCREEN_W
        if n1[0] > SCREEN_W:
            n1[0] = 0
        if n1[1] < 0:
            n1[1] = SCREEN_H
        if n1[1] > SCREEN_H:
            n1[1] = 0

        # Neural Connections
        for j in range(i + 1, NUM_NODES):
            n2 = nodes[j]
            dx = n1[0] - n2[0]
            dy = n1[1] - n2[1]
            dist_sq = dx*dx + dy*dy

            # Larger radius (144 = 12 pixel reach) but much fainter
            if dist_sq < 144:
                # Very low brightness (max 100)
                strength = int(100 * (1.0 - (dist_sq / 144)))
                screen.pen = color.rgb(0, strength // 2, strength)

                # Draw "Whisper" lines (only 3 dots per connection)
                for step in range(1, 4):
                    lx = int(n1[0] + (n2[0] - n1[0]) * (step / 4))
                    ly = int(n1[1] + (n2[1] - n1[1]) * (step / 4))
                    screen.rectangle(lx, ly, 1, 1)

    # 4. Draw the Nodes as dim synapses
    for n in nodes:
        screen.pen = color.rgb(40, 60, 120)
        screen.rectangle(int(n[0]), int(n[1]), 1, 1)

run(update)
