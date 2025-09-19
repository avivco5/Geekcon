import cv2
import socket
import struct
import json
import numpy as np
from pc_server.detection.hand_gesture import detect_hand_gesture

# UDP listen settings (must match pi_sender.py on Raspberry Pi)
LISTEN_IP = "0.0.0.0"
LISTEN_PORT = 5005
HEADER_SIZE = 8  # 4 bytes frame_id, 2 bytes total_chunks, 2 bytes chunk_idx

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((LISTEN_IP, LISTEN_PORT))
sock.setblocking(True)

frames = {}

# UDP socket for sending angle to simulator
SIM_IP = "172.24.73.3"
SIM_PORT = 6000
sim_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


def udp_video_generator():
    """Yield decoded frames from Raspberry Pi UDP stream."""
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
            # Reassemble full JPEG
            data = b"".join(f["chunks"][i] for i in range(f["total"]))
            frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            del frames[frame_id]
            if frame is not None:
                yield frame


def process_frame(frame):
    """Detect gestures and map them to an angle."""
    faces = []
    gestures = detect_hand_gesture(frame) if frame is not None else []

    # Example: map gestures to angle
    angle = 0
    if "request_salt" in gestures:
        angle = 45
    elif "request_pepper" in gestures:
        angle = 90
    elif "request_napkin" in gestures:
        angle = 135

    # Send angle to simulator
    angle_packet = {"angle": angle}
    sim_sock.sendto(json.dumps(angle_packet).encode("utf-8"), (SIM_IP, SIM_PORT))

    # Draw overlay on frame
    cv2.putText(frame, f"Angle: {angle:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    for i, gesture in enumerate(gestures):
        cv2.putText(frame, gesture, (10, 70 + i * 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return faces, gestures, frame


def generate_frames():
    """Flask MJPEG generator for UDP video stream."""
    for frame in udp_video_generator():
        faces, gestures, processed_frame = process_frame(frame)
        ret, buffer = cv2.imencode(".jpg", processed_frame)
        if not ret:
            continue
        frame = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")
