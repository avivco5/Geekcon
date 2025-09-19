import socket
import json
import numpy as np
from pc_server.utils.logger import log_event

#ROBOT_IP = '192.168.1.150'
ROBOT_IP = '127.0.0.1'
ROBOT_PORT = 6000

def compute_angle_error(robot_pos, robot_yaw_deg, next_path_point):
    dx = next_path_point[0] - robot_pos[0]
    dy = next_path_point[1] - robot_pos[1]
    path_angle_deg = np.degrees(np.arctan2(dy, dx))
    angle_error = path_angle_deg - robot_yaw_deg
    angle_error = (angle_error + 180) % 360 - 180
    return angle_error

def send_robot_command(action, position):
    message = {
        "action": action,
        "target": position
    }
    msg_str = json.dumps(message)
    log_event(f"Sending to robot: {msg_str}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(msg_str.encode('utf-8'), (ROBOT_IP, ROBOT_PORT))
    sock.close()
