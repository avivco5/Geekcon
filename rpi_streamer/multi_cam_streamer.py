import cv2
import socket
import time
import numpy as np

DEST_IP = '10.0.0.19'
DEST_PORT = 5000
CAMERA_INDEX = 0
FRAME_WIDTH = 320
FRAME_HEIGHT = 240
FPS = 15

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, FPS)

    if not cap.isOpened():
        print("❌ Failed to open USB camera.")
        return

    print(f"📡 Streaming USB Camera to {DEST_IP}:{DEST_PORT}...")

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        # דחיסת JPEG
        _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])

        # הוספת Header לזהות מצלמה (CAM0)
        header = f"CAM0|".encode('utf-8')
        packet = header + buffer.tobytes()

        # שליחת החבילה (לא עובר את גודל ה-UDP המותר, כי הרזולוציה נמוכה)
        sock.sendto(packet, (DEST_IP, DEST_PORT))

        time.sleep(1 / FPS)

if __name__ == "__main__":
    main()
