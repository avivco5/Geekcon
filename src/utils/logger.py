import os
from datetime import datetime

# קובע את הנתיב לשורש הפרויקט (תיקיה מעל src)
CURRENT_FILE_PATH = os.path.abspath(__file__)
SRC_DIR = os.path.dirname(os.path.dirname(CURRENT_FILE_PATH))
LOG_DIR = os.path.join(SRC_DIR, 'logs')
SYSTEM_LOG = os.path.join(LOG_DIR, 'system.log')

# נוודא שהתיקייה קיימת
os.makedirs(LOG_DIR, exist_ok=True)

def log_event(message):
    timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    with open(SYSTEM_LOG, "a", encoding="utf-8") as log_file:
        log_file.write(f"{timestamp} {message}\n")
    print(f"{timestamp} {message}")
