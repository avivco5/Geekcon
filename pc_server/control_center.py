import cv2
import numpy as np
from flask import Flask, render_template, Response, jsonify, request
from pc_server.overhead_camera import generate_overhead_frames, get_robot_position
from pc_server.dynamic_path_planner import plan_dynamic_path
import socket
import json

app = Flask(__name__)

# ---- UDP סימולטור ----
SIM_IP = "172.24.73.3"
SIM_PORT = 6000
sim_udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

current_angle_error = 0
current_target_position = None

@app.route("/")
def index():
    return render_template("indexClear.html")

@app.route("/overhead_feed")
def overhead_feed():
    return Response(generate_overhead_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/raspberry_feed")
def raspberry_feed():
    from pc_server.vision_processor2 import generate_frames
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/live_path_feed")
def live_path_feed():
    from realtime_path_planner import generate_live_path_frames
    return Response(generate_live_path_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/set_target", methods=["POST"])
def set_target():
    data = request.json
    x = data.get("x")
    y = data.get("y")
    from realtime_path_planner import set_target_point
    set_target_point(x, y)
    return jsonify({"status": "ok"})

@app.route("/angle_error")
def get_angle_error():
    from realtime_path_planner import current_angle_error
    return jsonify({"angle_error": current_angle_error})

@app.route("/robot_state")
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
