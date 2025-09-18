#!/usr/bin/env python3
import socket
import struct
import cv2
import numpy as np

# ====== CONFIG ======
LISTEN_IP = "0.0.0.0"   # מאזין לכל ה־interfaces
LISTEN_PORT = 5005
MTU_SAFE = 1300
# ====================

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((LISTEN_IP, LISTEN_PORT))
print(f"Listening on UDP {LISTEN_IP}:{LISTEN_PORT}")

frames = {}   # frame_id -> list of chunks
expected_chunks = {}  # frame_id -> total_chunks

while True:
    packet, addr = sock.recvfrom(65535)

    header_fmt = "!4sIHH"
    header_size = struct.calcsize(header_fmt)
    MAGIC, frame_id, total_chunks, chunk_idx = struct.unpack(
        header_fmt, packet[:header_size]
    )
    if MAGIC != b"FRAM":
        continue

    payload = packet[header_size:]

    if frame_id not in frames:
        frames[frame_id] = [None] * total_chunks
        expected_chunks[frame_id] = total_chunks

    frames[frame_id][chunk_idx] = payload

    # בדיקה אם כל החלקים הגיעו
    if all(chunk is not None for chunk in frames[frame_id]):
        data = b"".join(frames[frame_id])
        img_array = np.frombuffer(data, dtype=np.uint8)
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if frame is not None:
            cv2.imshow("UDP Video Stream", frame)

        # נקה זיכרון ישן
        del frames[frame_id]
        del expected_chunks[frame_id]

    if cv2.waitKey(1) & 0xFF == 27:  # Esc
        break

sock.close()
cv2.destroyAllWindows()
