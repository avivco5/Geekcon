#!/usr/bin/env python3
import cv2
import socket
import struct
import numpy as np

LISTEN_IP = "0.0.0.0"
LISTEN_PORT = 5005
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((LISTEN_IP, LISTEN_PORT))

frames = {}
HEADER_SIZE = 8  # 4 + 2 + 2

print(f"Listening on UDP {LISTEN_PORT}...")

while True:
    packet, _ = sock.recvfrom(65535)
    if len(packet) < HEADER_SIZE:
        continue

    frame_id, total, idx = struct.unpack("!IHH", packet[:HEADER_SIZE])
    payload = packet[HEADER_SIZE:]

    if frame_id not in frames:
        frames[frame_id] = {"total": total, "chunks": {}}
    frames[frame_id]["chunks"][idx] = payload

    f = frames[frame_id]
    if len(f["chunks"]) == f["total"]:
        # Reassemble frame
        data = b"".join(f["chunks"][i] for i in range(f["total"]))
        frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if frame is not None:
            cv2.imshow("UDP Stream", frame)
            if cv2.waitKey(1) == 27:  # ESC
                break
        del frames[frame_id]

cv2.destroyAllWindows()
