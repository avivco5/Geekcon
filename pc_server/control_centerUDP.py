import socket
import cv2
import numpy as np
from flask import Flask, render_template, Response, jsonify, request
from pc_server.vision_processor2 import generate_frames as gesture_frames
from pc_server.overhead_camera_udp import generate_overhead_frames, get_robot_position
from pc_server.utils.logger import log_event
from pc_server.robot_commander import send_robot_command
import json
import os

app = Flask(__name__)

ORDERS_FILE = 'pc_server/logs/orders_queue.json'

# ---- שידור זווית לסימולטור ----
SIM_IP = '172.24.73.3'
SIM_PORT = 6000
sim_udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

current_angle_error = 0
current_target_position = None

# ---------------------- EVENT HANDLING ----------------------
def estimate_target_position():
    return {"x": 0.5, "y": 0.3}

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

@app.route('/')
def index():
    return """
    <h2>Video Feeds</h2>
    <p><a href='/gesture_feed'>Gesture Feed (USB local)</a></p>
    <p><a href='/overhead_feed'>Overhead Feed (UDP + ArUco)</a></p>
    """

@app.route('/gesture_feed')
def gesture_feed():
    return Response(gesture_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/overhead_feed')
def overhead_feed():
    return Response(generate_overhead_frames(),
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

@app.route('/angle_error')
def get_angle_error():
    return jsonify({"angle_error": current_angle_error})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
