import os

# מבנה התיקיות
folders = [
    "src/detection",
    "src/control",
    "src/utils",
    "logs/detections",
    "models/custom",
    "hardware/designs"
]

# קבצי קוד ריקים
files = {
    "src/detection/face_detection.py": "# Face Detection Logic Here\n",
    "src/detection/hand_gesture.py": "# Hand Gesture Detection Logic Here\n",
    "src/detection/dirt_detection.py": "# Dirt Detection Logic Here\n",
    "src/control/servo_controller.py": "# Servo Control Functions Here\n",
    "src/control/task_dispatcher.py": "# Decision Logic (Napkin / Salt)\n",
    "src/utils/logger.py": '''
import os
from datetime import datetime

LOG_DIR = "logs"
SYSTEM_LOG = os.path.join(LOG_DIR, "system.log")

def log_event(message):
    timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    with open(SYSTEM_LOG, "a", encoding="utf-8") as log_file:
        log_file.write(f"{timestamp} {message}\\n")
''',
    "src/utils/camera_utils.py": "# Camera Capture Helpers Here\n",
    "src/config.py": "# System Configuration (GPIO Pins, Thresholds, Paths)\n",
    "src/main.py": '''
from utils.logger import log_event

def main():
    log_event("System started.")

if __name__ == "__main__":
    main()
''',
    "requirements.txt": "opencv-python\nmediapipe\ngpiozero\n",
    "environment.yml": '''
name: geekcon-interactive-table
channels:
  - defaults
dependencies:
  - python=3.9
  - opencv
  - mediapipe
  - gpiozero
''',
    "README.md": "# Interactive Table - Geekcon 2025\n\nThis project automates napkin/salt delivery based on face and gesture detection.",
}

# יצירת תיקיות
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# יצירת קבצים עם תוכן ראשוני
for filepath, content in files.items():
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.strip())

# יצירת קובץ לוג ריק
open("logs/system.log", "w", encoding="utf-8").close()

print("📂 Project structure created successfully!")
