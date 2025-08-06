from ultralytics import YOLO
import cv2
import numpy as np
import os
import json

# --- CONFIG ---
MODEL_PATH = 'yolov8s.pt'
PHOTO_DIR = os.path.join(os.getcwd(), 'assets', 'photos')
OUTPUT_JSON = os.path.join(PHOTO_DIR, 'obstacles_yolo.json')

# Load model
model = YOLO(MODEL_PATH)

# Load images
photo_files = [f for f in os.listdir(PHOTO_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
if not photo_files:
    print("No images found in photos directory.")
    exit()

# Color Mask Function
def color_mask(frame, lower_hsv, upper_hsv):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, lower_hsv, upper_hsv)
    return mask

# Loop over images
for photo in photo_files:
    image_path = os.path.join(PHOTO_DIR, photo)
    image = cv2.imread(image_path)
    height, width = image.shape[:2]

    # Run YOLO detection
    results = model(image_path)

    obstacles = []

    # Process YOLO results
    for result in results:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            if conf < 0.5:
                continue
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            obstacles.append({
                'class_id': cls_id,
                'class_name': model.names[cls_id],
                'confidence': round(conf, 3),
                'x': round(x1 / width, 4),
                'y': round(y1 / height, 4),
                'width': round((x2 - x1) / width, 4),
                'height': round((y2 - y1) / height, 4),
                'source': 'yolo'
            })
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"{model.names[cls_id]} {conf:.2f}"
            cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Color Detection (Yellow Example)
    lower_yellow = (20, 100, 100)
    upper_yellow = (30, 255, 255)
    yellow_mask = color_mask(image, lower_yellow, upper_yellow)

    # Find contours for yellow areas
    contours, _ = cv2.findContours(yellow_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 1000:  # Filter small areas
            x, y, w, h = cv2.boundingRect(cnt)
            obstacles.append({
                'class_id': -1,
                'class_name': 'yellow_object',
                'confidence': 1.0,
                'x': round(x / width, 4),
                'y': round(y / height, 4),
                'width': round(w / width, 4),
                'height': round(h / height, 4),
                'source': 'color_mask'
            })
            cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 255), 2)
            cv2.putText(image, 'Yellow Object', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

    # Save JSON
    with open(OUTPUT_JSON, 'w') as f:
        json.dump({'obstacles': obstacles}, f, indent=4)

    # Show image with detections
    cv2.imshow(f"YOLO + Color Detection - {photo}", image)
    key = cv2.waitKey(0)
    if key == 27:  # ESC to exit
        break

cv2.destroyAllWindows()
