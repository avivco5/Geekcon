import socket
import json
import pygame
import math
import time

# ---------------- Pygame Init ----------------
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Robot Simulator")
clock = pygame.time.Clock()

robot_pos = [400.0, 300.0]
robot_angle = 0.0

# ---------------- UDP ----------------
CMD_PORT = 6000
cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
cmd_sock.bind(('0.0.0.0', CMD_PORT))
cmd_sock.setblocking(False)

last_command_time = 0
pending_command = None
target_point = None

# ---------------- Params ----------------
MOVE_SPEED = 100.0   # pixels/sec
ROT_SPEED = 90.0     # deg/sec
ANGLE_THRESHOLD = 5  # deg

font = pygame.font.SysFont(None, 24)
path_points = []

def move_forward(dt):
    global robot_pos
    rad = math.radians(robot_angle)
    robot_pos[0] += MOVE_SPEED * dt * math.cos(rad)
    robot_pos[1] += MOVE_SPEED * dt * math.sin(rad)

def rotate_towards(target_angle, dt):
    global robot_angle
    # Normalize difference
    diff = (target_angle - robot_angle + 180) % 360 - 180
    if abs(diff) < 1:  # already aligned
        return True
    step = ROT_SPEED * dt
    if diff < 0:
        step *= -1
    # Clamp step
    if abs(step) > abs(diff):
        step = diff
    robot_angle = (robot_angle + step) % 360
    return False

def draw_robot():
    path_points.append(tuple(robot_pos))
    for pt in path_points:
        pygame.draw.circle(screen, (0, 100, 255), (int(pt[0]), int(pt[1])), 2)

    robot_surf = pygame.Surface((60, 40), pygame.SRCALPHA)
    robot_surf.fill((0, 255, 0))
    rotated = pygame.transform.rotate(robot_surf, -robot_angle)
    rect = rotated.get_rect(center=robot_pos)
    screen.blit(rotated, rect.topleft)

    # draw direction arrow
    length = 40
    rad = math.radians(robot_angle)
    x1, y1 = robot_pos
    x2 = x1 + length * math.cos(rad)
    y2 = y1 + length * math.sin(rad)
    pygame.draw.line(screen, (255, 255, 0), (x1, y1), (x2, y2), 2)

    # draw target
    if target_point:
        pygame.draw.circle(screen, (255, 0, 0), (int(target_point[0]), int(target_point[1])), 6)

    txt = f"x={robot_pos[0]:.0f} y={robot_pos[1]:.0f} θ={robot_angle:.1f}"
    screen.blit(font.render(txt, True, (255, 255, 255)), (10, 10))

# ---------------- Main Loop ----------------
running = True
print("Simulator running – listening on UDP 6000...")

while running:
    dt = clock.tick(60) / 1000.0
    screen.fill((30, 30, 30))

    # apply command
    if pending_command:
        tgt = pending_command.get("target", {})
        tx, ty = tgt.get("x"), tgt.get("y")
        if tx is not None and ty is not None:
            target_point = [tx * 800, ty * 600]

        if target_point:
            dx = target_point[0] - robot_pos[0]
            dy = target_point[1] - robot_pos[1]
            desired_angle = math.degrees(math.atan2(dy, dx))
            aligned = rotate_towards(desired_angle, dt)
            if aligned and math.hypot(dx, dy) > 5:
                move_forward(dt)

    draw_robot()
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # קבלת פקודות UDP
    try:
        data, _ = cmd_sock.recvfrom(1024)
        cmd = json.loads(data.decode("utf-8"))
        pending_command = cmd
        last_command_time = time.time()
        print("📥 Received:", cmd)
    except:
        pass

    # wrap-around
    robot_pos[0] %= 800
    robot_pos[1] %= 600

pygame.quit()
