import cv2
import numpy as np
from overhead_camera import get_robot_position
from dynamic_path_planner import plan_dynamic_path
import json
from ultralytics import YOLO
from robot_commander import compute_angle_error

# Global variable for target point
target_point = (20, 20)
global current_angle_error



# Load YOLO model (nano/small/custom)
model = YOLO('yolov8n.pt')  # או קובץ מותאם משלך

# Load Obstacles
with open('assets/photos/obstacles_yolo.json', 'r') as f:
    obstacles = json.load(f)['obstacles']

def set_target_point(x, y):
    global target_point
    target_point = (x, y)
    print(f"Target set to: {target_point}")

def detect_obstacles(frame):
    results = model(frame)
    detections = []
    for box in results[0].boxes.xyxy.cpu().numpy():
        x1, y1, x2, y2 = box
        detections.append({
            'x': x1 / frame.shape[1],
            'y': y1 / frame.shape[0],
            'width': (x2 - x1) / frame.shape[1],
            'height': (y2 - y1) / frame.shape[0],
            'class_name': 'obstacle'
        })
    return detections

def generate_live_path_frames():
    while True:
        robot_data, frame = get_robot_position()
        if frame is None:
            continue

        if robot_data["x"] is not None:
            robot_px = int(robot_data["x"] * frame.shape[1])
            robot_py = int(robot_data["y"] * frame.shape[0])
            robot_pos = (robot_px, robot_py)

            cv2.circle(frame, robot_pos, 6, (0, 255, 0), -1)
            cv2.putText(frame, "Robot", (robot_px - 20, robot_py - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        # Draw obstacles
        for obs in obstacles:
            x1 = int(obs['x'] * frame.shape[1])
            y1 = int(obs['y'] * frame.shape[0])
            x2 = int((obs['x'] + obs['width']) * frame.shape[1])
            y2 = int((obs['y'] + obs['height']) * frame.shape[0])
            color = (0, 255, 0) if obs.get('source') == 'yolo' else (0, 255, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        # Draw path if target is set
        path = []
        if target_point is not None and robot_data["x"] is not None:
            path = plan_dynamic_path((robot_px, robot_py), target_point, frame.shape)
            for i in range(1, len(path)):
                cv2.line(frame, path[i-1], path[i], (0, 0, 255), 2)
            cv2.circle(frame, target_point, 6, (255, 0, 0), -1)

        # Calculate and display Angle Error
        if robot_data["x"] is not None and len(path) >= 2:
            next_point = path[1]
            angle_error = compute_angle_error((robot_px, robot_py), robot_data["angle"], next_point)

            # Update the global variable so Flask route can access it
            global current_angle_error
            current_angle_error = angle_error

            cv2.putText(frame, f"Angle Error: {angle_error:.1f} deg", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        # Stream frame AFTER drawing everything
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
