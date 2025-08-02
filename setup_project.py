import os

# מבנה התיקיות החדש
folders = [
    "pc_server/utils",
    "rpi_streamer/utils",
    "robot_unit",
    "configs"
]

# קבצי קוד ריקים עם תוכן בסיסי
files = {
    # PC Server
    "pc_server/vision_processor.py": "# Vision Processing (Face + Gesture Recognition)\n",
    "pc_server/control_center.py": "# Calculates target positions and sends commands to robot\n",
    "pc_server/udp_video_receiver.py": "# Receives UDP video stream from Raspberry Pi\n",
    "pc_server/robot_commander.py": "# Sends navigation commands to the robot\n",
    "pc_server/utils/video_source.py": "# Switch between USB Camera and UDP Stream\n",
    "pc_server/utils/pose_utils.py": "# Functions for position calculation\n",
    "pc_server/utils/logger.py": '''
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, 'logs')
SYSTEM_LOG = os.path.join(LOG_DIR, 'system.log')

os.makedirs(LOG_DIR, exist_ok=True)

def log_event(message):
    timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    with open(SYSTEM_LOG, "a", encoding="utf-8") as log_file:
        log_file.write(f"{timestamp} {message}\\n")
    print(f"{timestamp} {message}")
''',

    # Raspberry Pi Streamer
    "rpi_streamer/multi_cam_streamer.py": "# Streams video from multiple cameras via UDP\n",
    "rpi_streamer/mic_array_locator.py": "# Estimates sound source location using microphone array\n",
    "rpi_streamer/udp_sender.py": "# Sends microphone location data to PC\n",
    "rpi_streamer/utils/camera_splitter.py": "# Utilities for Arducam Multi-Camera setup\n",
    "rpi_streamer/utils/audio_utils.py": "# Basic audio processing functions\n",

    # Robot Unit
    "robot_unit/motor_controller.py": "# Controls motors and distance sensors\n",
    "robot_unit/robot_receiver.py": "# Receives navigation commands from PC\n",
    "robot_unit/obstacle_avoidance.py": "# Handles obstacle avoidance and edge detection\n",

    # Configurations
    "configs/system_config.yaml": "# General system configurations (IPs, Ports, Camera settings)\n",

    # Project Root
    "README.md": "# Interactive Table Robot - Project Overview\n",
    "requirements.txt": "opencv-python\nmediapipe\n",
}

# יצירת תיקיות
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# יצירת קבצים עם תוכן ראשוני
for filepath, content in files.items():
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.strip())

# יצירת תיקיית לוגים וקובץ ריק
os.makedirs("logs", exist_ok=True)
open("logs/system.log", "w", encoding="utf-8").close()

print("📂 Project architecture created successfully!")
