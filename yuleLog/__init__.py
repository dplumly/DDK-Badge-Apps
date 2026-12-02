import time, math, random

badge.mode(LORES)
SCREEN_W, SCREEN_H = 40, 26

tick = 0.0
yule_buffer = [0] * (SCREEN_W * (SCREEN_H + 1))
sparks = []

def update_yule_log():
    # 1. Seed heat across the center log area
    for x in range(SCREEN_W):
        if 9 <= x <= 30:
            dist_from_center = abs(x - 19.5)
            if dist_from_center < 6:
                yule_buffer[(SCREEN_H * SCREEN_W) + x] = random.choice([200, 240, 255, 255])
            else:
                yule_buffer[(SCREEN_H * SCREEN_W) + x] = random.choice([0, 140, 210])
        else:
            yule_buffer[(SCREEN_H * SCREEN_W) + x] = 0

    # 2. Propagate heat upward with natural drift and decay
    for y in range(1, SCREEN_H + 1):
        for x in range(SCREEN_W):
            above_idx = ((y - 1) * SCREEN_W) + x
            drift = random.choice([-1, 0, 0, 1])
            source_x = max(0, min(SCREEN_W - 1, x + drift))
            source_idx = (y * SCREEN_W) + source_x
            
            decay = random.randint(14, 28)
            yule_buffer[above_idx] = max(0, yule_buffer[source_idx] - decay)

    # 3. Spawn rising embers/sparks
    if len(sparks) < 14 and random.random() < 0.4:
        sparks.append([
            random.uniform(11, 28),
            SCREEN_H - 5,
            random.uniform(-0.2, 0.2),
            random.uniform(-0.45, -0.15),
            random.randint(15, 35)
        ])

def update():
    global tick

    # Deep warm cabin background
    screen.pen = color.rgb(12, 4, 2)
    screen.clear()

    update_yule_log()

    # 1. Flame Plume
    for y in range(SCREEN_H - 3):
        for x in range(SCREEN_W):
            val = yule_buffer[((y + 3) * SCREEN_W) + x]
            if val > 35:
                if val > 210:
                    screen.pen = color.rgb(255, 240, 140) # White-yellow core
                elif val > 140:
                    screen.pen = color.rgb(255, 130, 10)  # Bright orange
                elif val > 80:
                    screen.pen = color.rgb(210, 50, 0)    # Deep orange-red
                else:
                    screen.pen = color.rgb(110, 15, 0)    # Fading crimson tip
                screen.rectangle(x, y, 1, 1)

    # 2. Floating Sparks
    for s in sparks[:]:
        s[0] += s[2] + math.sin(tick + s[1]) * 0.1
        s[1] += s[3]
        s[4] -= 1
        if s[4] <= 0 or s[1] < 0:
            sparks.remove(s)
        else:
            spark_lum = 255 if (s[4] % 3 != 0) else 140
            screen.pen = color.rgb(spark_lum, int(spark_lum * 0.6), 0)
            screen.rectangle(int(s[0]), int(s[1]), 1, 1)

    # 3. Crossed Yule Logs & Ember Bed
    screen.pen = color.rgb(75, 35, 12)
    screen.rectangle(8, SCREEN_H - 3, 24, 3)
    screen.pen = color.rgb(45, 20, 5)
    screen.rectangle(9, SCREEN_H - 2, 22, 1)
    screen.pen = color.rgb(95, 45, 15)
    screen.rectangle(12, SCREEN_H - 4, 16, 2)
    
    for ex in range(9, 31, 2):
        ember_glow = random.randint(150, 255)
        screen.pen = color.rgb(ember_glow, int(ember_glow * 0.25), 0)
        screen.rectangle(ex, SCREEN_H - 1, 1, 1)

    tick += 0.1
    time.sleep_ms(35)

run(update)