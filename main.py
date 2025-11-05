import pygame
import math
import random

# Константы
WIDTH, HEIGHT = 800, 800
CENTER = (WIDTH // 2, HEIGHT // 2)
MAX_RANGE_KM = 250
PIXELS_PER_KM = 1.0
RADIUS = int(MAX_RANGE_KM * PIXELS_PER_KM)
MAX_SPEED_KMH = 900
FPS = 60

# Инициализация
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("РЛС с движущимися дугами")
font = pygame.font.SysFont("Arial", 14)
clock = pygame.time.Clock()

# Цвета
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 100, 0)

# Цели
targets = []
for i in range(1, 16):
    r = random.uniform(20, MAX_RANGE_KM)
    az = random.uniform(0, 360)
    speed = random.uniform(100, MAX_SPEED_KMH)
    heading = random.uniform(0, 360)
    targets.append({
        "id": i,
        "r": r,
        "az": az,
        "speed": speed,
        "heading": heading
    })

# Вращение луча
angle = 0
rotation_speed = 0.5

def polar_to_cartesian(r_km, az_deg):
    rad = math.radians(az_deg)
    x = CENTER[0] + r_km * PIXELS_PER_KM * math.sin(rad)
    y = CENTER[1] - r_km * PIXELS_PER_KM * math.cos(rad)
    return x, y

def draw_arc(x, y, radius, az_deg, width=2, color=GREEN):
    rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
    start_angle = math.radians(az_deg - 1.25)
    end_angle = math.radians(az_deg + 1.25)
    pygame.draw.arc(screen, color, rect, start_angle, end_angle, width)

def update_target(t):
    # Перемещение цели по курсу
    dx = t["speed"] / 3600 * math.sin(math.radians(t["heading"]))
    dy = t["speed"] / 3600 * math.cos(math.radians(t["heading"]))
    x, y = polar_to_cartesian(t["r"], t["az"])
    x += dx * PIXELS_PER_KM
    y -= dy * PIXELS_PER_KM
    dx_km = (x - CENTER[0]) / PIXELS_PER_KM
    dy_km = (CENTER[1] - y) / PIXELS_PER_KM
    t["r"] = math.hypot(dx_km, dy_km)
    t["az"] = (math.degrees(math.atan2(dx_km, dy_km))) % 360

running = True
while running:
    dt = clock.tick(FPS) / 1000
    screen.fill(BLACK)

    # Кольца дальности
    for r in range(50, MAX_RANGE_KM + 1, 50):
        pygame.draw.circle(screen, DARK_GREEN, CENTER, int(r * PIXELS_PER_KM), 1)
        label = font.render(f"{r} км", True, DARK_GREEN)
        screen.blit(label, (CENTER[0] + int(r * PIXELS_PER_KM) + 5, CENTER[1]))

    # Азимутальные отметки
    for az in range(0, 360, 30):
        x, y = polar_to_cartesian(RADIUS, az)
        pygame.draw.line(screen, DARK_GREEN, CENTER, (x, y), 1)
        lx, ly = polar_to_cartesian(RADIUS + 25, az)
        label = font.render(f"{az}°", True, DARK_GREEN)
        screen.blit(label, (lx - 10, ly - 10))

    # Отображение целей
    for t in targets:
        if t["r"] <= MAX_RANGE_KM:
            tx, ty = polar_to_cartesian(t["r"], t["az"])
            draw_arc(CENTER[0], CENTER[1], int(t["r"] * PIXELS_PER_KM), t["az"])
            if abs((t["az"] - angle + 360) % 360) < 1:
                update_target(t)
                info = f"Цель {t['id']}: {int(t['speed'])} км/ч, {int(t['az'])}°, {int(t['r'])} км"
                label = font.render(info, True, GREEN)
                screen.blit(label, (int(tx) + 10, int(ty) - 10))

    # Отрисовка луча
    lx, ly = polar_to_cartesian(RADIUS, angle)
    pygame.draw.line(screen, GREEN, CENTER, (lx, ly), 2)
    angle = (angle + rotation_speed) % 360

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()

pygame.quit()
