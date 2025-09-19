import cv2
import cv2.aruco as aruco
import numpy as np
import socket
import struct

# UDP settings (must match pi_sender.py)
LISTEN_IP = "0.0.0.0"
LISTEN_PORT = 5055
HEADER_SIZE = 8  # 4 bytes frame_id, 2 bytes total_chunks, 2 bytes chunk_idx

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # מאפשר שימוש חוזר בפורט
sock.bind((LISTEN_IP, LISTEN_PORT))
sock.setblocking(True)

frames = {}

# last known state
last_robot_position = {"x": None, "y": None, "angle": None}
last_frame = None

# ArUco setup
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
try:
    parameters = aruco.DetectorParameters_create()
except AttributeError:
    parameters = aruco.DetectorParameters()

# Dummy calibration – החלף בערכים האמיתיים שלך
camera_matrix = np.array([[800, 0, 320],
                          [0, 800, 240],
                          [0,   0,   1]], dtype=float)
dist_coeffs = np.zeros((5, 1))


def udp_video_generator():
    """Yield decoded frames from Raspberry Pi UDP stream."""
    global last_frame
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
                last_frame = frame.copy()
                yield frame


def detect_robot_aruco_pose(frame):
    """Detect ArUco marker and update robot position."""
    global last_robot_position

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)

    if ids is not None:
        rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(
            corners, 0.05, camera_matrix, dist_coeffs
        )
        for i in range(len(ids)):
            aruco.drawDetectedMarkers(frame, corners)
            cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs, rvecs[i], tvecs[i], 0.03)

            # Center of marker
            c = corners[i][0]
            center = c.mean(axis=0).astype(int)

            # Extract yaw angle
            rot_matrix, _ = cv2.Rodrigues(rvecs[i])
            yaw_rad = np.arctan2(rot_matrix[1, 0], rot_matrix[0, 0])
            yaw_deg = np.degrees(yaw_rad)

            # Update state
            last_robot_position["x"] = center[0] / frame.shape[1]
            last_robot_position["y"] = center[1] / frame.shape[0]
            last_robot_position["angle"] = yaw_deg


def generate_overhead_frames():
    """Flask MJPEG generator with ArUco overlay."""
    for frame in udp_video_generator():
        detect_robot_aruco_pose(frame)
        ret, buffer = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        frame = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")


def get_robot_position():
    """Return last known robot position and last frame."""
    global last_robot_position, last_frame
    return last_robot_position, last_frame
