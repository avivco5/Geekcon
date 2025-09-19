import cv2
import socket
import struct
import numpy as np

# UDP settings (from pi_sender.py)
LISTEN_IP = "0.0.0.0"
LISTEN_PORT = 5005
HEADER_SIZE = 8

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((LISTEN_IP, LISTEN_PORT))
sock.setblocking(True)

frames = {}


def udp_video_generator():
    """Yield frames from Raspberry Pi UDP stream."""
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
            data = b"".join(f["chunks"][i] for i in range(f["total"]))
            frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            del frames[frame_id]
            if frame is not None:
                yield frame


def usb_video_generator(cam_index=0):
    """Yield frames from local USB webcam."""
    cap = cv2.VideoCapture(cam_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 20)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        yield frame


def generate_udp_frames():
    """Flask MJPEG generator from UDP (Pi)."""
    for frame in udp_video_generator():
        ret, buffer = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        frame_bytes = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")


def generate_usb_frames():
    """Flask MJPEG generator from USB webcam."""
    for frame in usb_video_generator():
        ret, buffer = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        frame_bytes = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")
