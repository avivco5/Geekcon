# Streams video from multiple cameras via UDP
import cv2
import socket
import time
import numpy as np

# הגדרות
DEST_IP = '10.0.0.19'  # כתובת המחשב שלך
DEST_PORT = 5000
FRAME_WIDTH = 320
FRAME_HEIGHT = 240
FPS = 15

def find_cameras(max_tested=5):
    available_cameras = []
    for i in range(max_tested):
        cap = cv2.VideoCapture(i)
        if cap is not None and cap.isOpened():
            print(f"Camera {i} is available.")
            available_cameras.append(i)
            cap.release()
    return available_cameras

def init_cameras(indexes):
    caps = []
    for idx in indexes:
        cap = cv2.VideoCapture(idx)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        cap.set(cv2.CAP_PROP_FPS, FPS)
        if cap.isOpened():
            print(f"Camera {idx} opened.")
            caps.append(cap)
        else:
            print(f"Failed to open camera {idx}")
    return caps

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # מזהה אוטומטית מצלמות מחוברות
    CAMERA_INDEXES = find_cameras()

    caps = init_cameras(CAMERA_INDEXES)

    if not caps:
        print("No cameras available.")
        return

    while True:
        for cam_id, cap in enumerate(caps):
            ret, frame = cap.read()
            if not ret:
                continue

            # דחיסת JPEG
            _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])

            # הוספת Header לזיהוי מצלמה (CAMID|FRAME)
            header = f"CAM{cam_id}|".encode('utf-8')
            packet = header + buffer.tobytes()

            # שליחה ב-UDP (בגלל JPEG קטן - לא אמור לחצות 64KB)
            sock.sendto(packet, (DEST_IP, DEST_PORT))

        time.sleep(1 / FPS)

if __name__ == "__main__":
    main()
