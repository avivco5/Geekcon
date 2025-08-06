import cv2
import numpy as np
from overhead_camera import get_robot_position
from dynamic_path_planner import plan_dynamic_path
import json
from ultralytics import YOLO
target_point = (800, 300)
# Load YOLOv8 model (אתה יכול להחליף לדגם מותאם אישית אם יש)
yolo_model = YOLO('yolov8n.pt')  # או yolov8s.pt לדגם קטן יותר

def detect_obstacles(frame):
    results = yolo_model(frame)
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

# Load Obstacles
with open('assets/photos/obstacles_yolo.json', 'r') as f:
    obstacles = json.load(f)['obstacles']

# Global variable for target point
target_point = None

# Mouse callback to set target point
def select_target(event, x, y, flags, param):
    global target_point
    if event == cv2.EVENT_LBUTTONDOWN:
        target_point = (x, y)
        target_point = (20, 20)
        print(f"Target set to: {target_point}")

cv2.namedWindow("Live Path Planning")
cv2.setMouseCallback("Live Path Planning", select_target)
def generate_live_path_frames():
    while True:
        # כל מה שאתה עושה בלולאה עכשיו
        yield (b'--frame\\r\\n'
               b'Content-Type: image/jpeg\\r\\n\\r\\n' + frame_bytes + b'\\r\\n')

while True:
    # Get robot position and frame from overhead_camera
    robot_data, frame = get_robot_position()
    if frame is None:
        continue

    if robot_data["x"] is None:
        cv2.imshow("Live Path Planning", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break
        continue

    robot_px = int(robot_data["x"] * frame.shape[1])
    robot_py = int(robot_data["y"] * frame.shape[0])
    robot_pos = (robot_px, robot_py)

    # Draw robot position (already drawn axis in frame)
    cv2.circle(frame, robot_pos, 6, (0, 255, 0), -1)
    cv2.putText(frame, "Robot", (robot_px - 20, robot_py - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    # במקום לקרוא obstacles מ-JSON:
    #obstacles = detect_obstacles(frame)

    # Draw obstacles
    for obs in obstacles:
        x1 = int(obs['x'] * frame.shape[1])
        y1 = int(obs['y'] * frame.shape[0])
        x2 = int((obs['x'] + obs['width']) * frame.shape[1])
        y2 = int((obs['y'] + obs['height']) * frame.shape[0])
        color = (0, 255, 0) if obs.get('source') == 'yolo' else (0, 255, 255)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

    # Draw path if target is set
    if target_point is not None:
        path = plan_dynamic_path(robot_pos, target_point, frame.shape)
        for i in range(1, len(path)):
            cv2.line(frame, path[i-1], path[i], (0, 0, 255), 2)
        cv2.circle(frame, target_point, 6, (255, 0, 0), -1)

    cv2.imshow("Live Path Planning", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cv2.destroyAllWindows()
