import pygame, socket, time

ESP32_IP = "10.0.0.50"   # כתובת ה־IP של ה־ESP32
ESP32_PORT = 4210

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def send_command(cmd):
    sock.sendto(cmd.encode(), (ESP32_IP, ESP32_PORT))
    print("➡️ נשלחה פקודה:", cmd)

# ... כאן באותה צורה כמו קודם עם pygame
# במקום ser.write(...) פשוט לקרוא send_command("T1600")
