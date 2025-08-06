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

robot_pos = [400.0, 300.0]  # התחלה במרכז
robot_angle = 0.0  # מעלות

# ---------------- קבלת פקודות (UDP מ־Flask) ----------------
CMD_PORT = 6000
cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
cmd_sock.bind(('0.0.0.0', CMD_PORT))
cmd_sock.setblocking(False)

last_command_time = 0
pending_command = None

# ---------------- ציור ----------------
font = pygame.font.SysFont(None, 24)
path_points = []

def move_forward(distance=2):
    rad = math.radians(robot_angle)
    robot_pos[0] += distance * math.cos(rad)
    robot_pos[1] += distance * math.sin(rad)

def rotate(deg):
    global robot_angle
    robot_angle = (robot_angle + deg) % 360

def draw_direction_arrow():
    length = 40
    rad = math.radians(robot_angle)
    x1, y1 = robot_pos
    x2 = x1 + length * math.cos(rad)
    y2 = y1 + length * math.sin(rad)
    pygame.draw.line(screen, (255, 255, 0), (x1, y1), (x2, y2), 2)

def draw_robot():
    path_points.append(tuple(robot_pos))
    for pt in path_points:
        pygame.draw.circle(screen, (0, 100, 255), (int(pt[0]), int(pt[1])), 2)

    robot_surf = pygame.Surface((60, 40), pygame.SRCALPHA)
    robot_surf.fill((0, 255, 0))
    rotated = pygame.transform.rotate(robot_surf, -robot_angle)
    rect = rotated.get_rect(center=(robot_pos[0], robot_pos[1]))
    screen.blit(rotated, rect.topleft)

    draw_direction_arrow()

    # טקסט תצוגה
    txt = f"x={robot_pos[0]:.0f} y={robot_pos[1]:.0f} θ={robot_angle:.1f}"
    if pending_command and time.time() - last_command_time < 1.5:
        angle = pending_command.get("target", {}).get("angle_diff", 0)
        txt += f" | angle_diff={angle:.1f}"
    text_surface = font.render(txt, True, (255, 255, 255))
    screen.blit(text_surface, (10, 10))

# ---------------- Main Loop ----------------
running = True
print(f"Simulator running – listening for commands on UDP port 6000...")

while running:
    screen.fill((30, 30, 30))
    draw_robot()
    pygame.display.flip()
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # קבלת פקודות UDP
    try:
        data, _ = cmd_sock.recvfrom(1024)
        cmd = json.loads(data.decode('utf-8'))
        pending_command = cmd
        last_command_time = time.time()
        print("📥 Received command:", cmd)
    except:
        pass

    # שליפה של angle_diff (או 0 אם אין)
    # ברירת מחדל
    angle_diff = 0

    # שליפת angle_diff מהפקודה (אם יש)
    if pending_command and time.time() - last_command_time < 1.5:
        action = pending_command.get("action")
        if action == "navigate":
            angle_diff = pending_command.get("target", {}).get("angle_diff", 0)

    # הדפסה לבדיקה (תוכל להסיר אחר כך)
    print(f"→ angle_diff: {angle_diff:.2f}")
    print("📥 Received command:", cmd)

    # סיבוב ותנועה
    k = 0.1
    max_turn = 5
    turn = max(-max_turn, min(max_turn, angle_diff * k))  # clamp

    rotate(turn)
    move_forward(2)

    # עטיפה למסך – קפיצה מהקצה לצד השני
    robot_pos[0] %= 800
    robot_pos[1] %= 600

pygame.quit()
