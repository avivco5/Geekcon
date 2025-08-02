# Sends navigation commands to the robot
import socket
import json
from pc_server.utils.logger import log_event

ROBOT_IP = '192.168.1.150'  # IP של הרובוט
ROBOT_PORT = 6000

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
