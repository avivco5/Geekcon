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

robot_pos = [400, 300]
robot_angle = 0  # degrees

# ---------------- קבלת מיקום וזווית מהרובוט (UDP מ־overhead_camera) ----------------
POS_PORT = 7000
pos_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
pos_sock.bind(('0.0.0.0', POS_PORT))
pos_sock.setblocking(False)

# ---------------- פקודות לניווט (לוג בלבד, לא משפיע) ----------------
CMD_PORT = 6000
cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
cmd_sock.bind(('0.0.0.0', CMD_PORT))
cmd_sock.setblocking(False)

last_command_time = 0
pending_command = None

# ---------------- ציור הרובוט ----------------
font = pygame.font.SysFont(None, 24)
path_points = []

def draw_robot():
    path_points.append(tuple(robot_pos))
    for pt in path_points:
        pygame.draw.circle(screen, (0, 100, 255), (int(pt[0]), int(pt[1])), 2)

    robot_surf = pygame.Surface((60, 40), pygame.SRCALPHA)
    robot_surf.fill((0, 255, 0))
    rotated = pygame.transform.rotate(robot_surf, -robot_angle)
    rect = rotated.get_rect(center=robot_pos)
    screen.blit(rotated, rect.topleft)

    # טקסט תצוגה
    txt = f"x={robot_pos[0]:.0f} y={robot_pos[1]:.0f} θ={robot_angle:.1f}"
    if pending_command:
        angle = pending_command.get("target", {}).get("angle_diff", 0)
        txt += f" | angle_diff={angle:.1f}"
    text_surface = font.render(txt, True, (255, 255, 255))
    screen.blit(text_surface, (10, 10))

# ---------------- Main Loop ----------------
running = True
print(f"Simulator listening for positions on UDP 7000 and commands on UDP 6000...")

while running:
    screen.fill((30, 30, 30))
    draw_robot()
    pygame.display.flip()
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # קבלת מיקום מהרובוט (מצלמה מעל)
    try:
        data, _ = pos_sock.recvfrom(1024)
        pos = json.loads(data.decode('utf-8'))
        robot_pos = [pos['x'] * 800, pos['y'] * 600]
        robot_angle = pos['angle']
    except:
        pass

    # קבלת פקודות לוגיות (לא מזיז – רק לצורך הדפסה)
    try:
        data, _ = cmd_sock.recvfrom(1024)
        cmd = json.loads(data.decode('utf-8'))
        pending_command = cmd
        last_command_time = time.time()
        print("📥 Received command:", cmd)
    except:
        pass

pygame.quit()
