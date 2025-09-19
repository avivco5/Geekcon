import socket
import cv2
import numpy as np
from flask import Flask, render_template, Response, jsonify, request
from pc_server.vision_processor2 import generate_frames as gesture_frames
from pc_server.overhead_camera import generate_overhead_frames, get_robot_position
from pc_server.utils.logger import log_event
from pc_server.robot_commander import send_robot_command
import json
import os

app = Flask(__name__)

ORDERS_FILE = r'C:\Users\Aviv\PycharmProjects\Geekcon\YOLOe\captures\bottle_first_f1_20250919-133438.json'

# ---------------------- TCP Stream from main.py (Processed Frames) ----------------------
#TCP_IP = '127.0.0.1'
TCP_IP = '172.24.73.24'
TCP_PORT = 9000
# ---- שידור זווית לסימולטור ----
SIM_IP = '172.24.73.3'
SIM_PORT = 6000
sim_udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

current_angle_error = 0  # גלובלי
current_target_position = None

def receive_processed_frames():
    placeholder_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    ret, buffer = cv2.imencode('.jpg', placeholder_frame)
    placeholder_bytes = buffer.tobytes()

    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
                server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server_sock.bind((TCP_IP, TCP_PORT))
                server_sock.listen(1)
                print(f"Waiting for main.py connection on TCP {TCP_IP}:{TCP_PORT}...")
                conn, addr = server_sock.accept()
                print(f"Connected by {addr}")
                conn.settimeout(5.0)

                with conn:
                    data_buffer = b''
                    while True:
                        # קריאת 4 Bytes לגודל הפריים
                        while len(data_buffer) < 4:
                            packet = conn.recv(4096)
                            if not packet:
                                raise ConnectionResetError("Disconnected")
                            data_buffer += packet
                        frame_length = int.from_bytes(data_buffer[:4], 'big')
                        data_buffer = data_buffer[4:]

                        # קריאת כל Bytes הפריים עד הסוף
                        while len(data_buffer) < frame_length:
                            packet = conn.recv(4096)
                            if not packet:
                                raise ConnectionResetError("Disconnected")
                            data_buffer += packet

                        frame_data = data_buffer[:frame_length]
                        data_buffer = data_buffer[frame_length:]

                        # עיבוד והצגת הפריים
                        frame = cv2.imdecode(np.frombuffer(frame_data, dtype=np.uint8), cv2.IMREAD_COLOR)
                        if frame is not None:
                            ret, buffer = cv2.imencode('.jpg', frame)
                            if ret:
                                frame_bytes = buffer.tobytes()
                                yield (b'--frame\r\n'
                                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                        else:
                            print("Failed to decode frame.")

        except Exception as e:
            print(f"TCP Stream Error: {e}")
            # שליחת Placeholder כשהחיבור נפל
            for _ in range(30):
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + placeholder_bytes + b'\r\n')

# ---------------------- EVENT HANDLING ----------------------
def estimate_target_position():
    return {"x": 0.5, "y": 0.3}  # הדמיה (בהמשך יגיע ממיקום הרובוט)

def handle_events(faces, gestures, robot_position):
    target_position = estimate_target_position()

    for gesture in gestures:
        if gesture == "request_salt":
            log_event("Detected gesture — sending salt")
            send_robot_command("salt", target_position)
            return
        elif gesture == "request_pepper":
            log_event("Detected gesture — sending pepper")
            send_robot_command("pepper", target_position)
            return
        elif gesture == "request_napkin":
            log_event("Detected gesture — sending napkin")
            send_robot_command("napkin", target_position)
            return

# ---------------------- FLASK ROUTES ----------------------
def load_orders():
    if not os.path.exists(ORDERS_FILE):
        return []
    with open(ORDERS_FILE, 'r') as f:
        return json.load(f)

def save_orders(queue):
    with open(ORDERS_FILE, 'w') as f:
        json.dump(queue, f)

orders_queue = load_orders()

def generate_live_path_frames():
    while True:
        robot_data, frame = get_robot_position()
        if frame is None:
            continue

        # כל הקוד של שרטוט המכשולים והמסלול כמו שיש לך
        # בסוף:
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/gesture_feed')
def gesture_feed():
    return Response(gesture_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/overhead_feed')
def overhead_feed():
    return Response(generate_overhead_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/raspberry_feed')
def raspberry_feed():
    return Response(receive_processed_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/orders', methods=['GET', 'POST', 'DELETE'])
def manage_orders():
    global orders_queue
    if request.method == 'POST':
        order = request.json.get('order')
        orders_queue.append(order)
        save_orders(orders_queue)
    elif request.method == 'DELETE':
        if orders_queue:
            orders_queue.pop(0)
            save_orders(orders_queue)
    return jsonify(orders_queue)

@app.route('/send_to_client', methods=['POST'])
def send_to_client():
    global current_angle_error, current_target_position

    client_x = request.json.get('x')
    client_y = request.json.get('y')

    robot_data, _ = get_robot_position()
    if robot_data["x"] is None or robot_data["y"] is None:
        return jsonify({"status": "error", "message": "Robot position not found"}), 400

    dx = client_x - robot_data["x"]
    dy = client_y - robot_data["y"]
    target_angle = np.degrees(np.arctan2(dy, dx))
    robot_angle = robot_data["angle"]

    angle_diff = (target_angle - robot_angle + 360) % 360
    if angle_diff > 180:
        angle_diff -= 360

    current_angle_error = angle_diff
    current_target_position = {"x": client_x, "y": client_y}

    target_position = {
        "x": client_x,
        "y": client_y,
        "angle_diff": angle_diff
    }

    log_event(f"Sending robot to client at ({client_x:.2f}, {client_y:.2f}) | Angle Diff: {angle_diff:.1f}")
    send_robot_command("navigate", target_position)
    # שליחת זווית ל־UDP סימולטור
    angle_packet = {
        "action": "navigate",
        "target": target_position
    }
    sim_udp_sock.sendto(json.dumps(angle_packet).encode('utf-8'), (SIM_IP, SIM_PORT))

    return jsonify({"status": "success"})

@app.route('/robot_state')
def robot_state():
    robot_data, _ = get_robot_position()
    if robot_data["x"] is None:
        return jsonify({"status": "no robot"})

    return jsonify({
        "x": robot_data["x"],
        "y": robot_data["y"],
        "angle": robot_data["angle"],
        "angle_diff": current_angle_error,
        "target": current_target_position
    })

@app.route('/live_path_feed')
def live_path_feed():
    from realtime_path_planner import generate_live_path_frames
    return Response(generate_live_path_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/set_target', methods=['POST'])
def set_target():
    data = request.json
    x = data.get('x')
    y = data.get('y')
    from realtime_path_planner import set_target_point
    set_target_point(x, y)
    return jsonify({"status": "ok"})

@app.route('/angle_error')
def get_angle_error():
    return jsonify({"angle_error": current_angle_error})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
