from ultralytics import YOLO
import cv2
import json
import os

# Load YOLOv8 pretrained model
model = YOLO('yolov8n.pt')  # 'n' זה דגם קטן ומהיר, אפשר גם 's'/'m'/'l'

# Paths
photo_dir = os.path.join(os.getcwd(), 'assets', 'photos')
output_json = os.path.join(photo_dir, 'obstacles_yolo.json')

# Load image
photo_files = [f for f in os.listdir(photo_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
if not photo_files:
    print("No images found in photos directory.")
    exit()

image_path = os.path.join(photo_dir, photo_files[0])
results = model(image_path)

# Extract bounding boxes
height, width = cv2.imread(image_path).shape[:2]
obstacles = []
for result in results:
    for box in result.boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        if conf < 0.5:  # Filter weak detections
            continue
        x1, y1, x2, y2 = box.xyxy[0]
        obstacles.append({
            'class_id': cls_id,
            'class_name': model.names[cls_id],
            'confidence': round(conf, 3),
            'x': round(x1.item() / width, 4),
            'y': round(y1.item() / height, 4),
            'width': round((x2.item() - x1.item()) / width, 4),
            'height': round((y2.item() - y1.item()) / height, 4)
        })

# Save to JSON
with open(output_json, 'w') as f:
    json.dump({'obstacles': obstacles}, f, indent=4)

print(f"Detected {len(obstacles)} objects. Results saved to {output_json}")
