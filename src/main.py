from detection.face_detection import detect_faces
from detection.hand_gesture import detect_hand_gesture
from control.task_dispatcher import process_events
from utils.logger import log_event
from utils.camera_utils import get_camera_frame

import cv2

def main():
    log_event("System started.")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        log_event("❌ Camera not found!")
        return

    while True:
        frame = get_camera_frame(cap)
        if frame is None:
            continue

        # שלב 1: זיהוי פנים
        faces = detect_faces(frame)

        # שלב 2: זיהוי מחוות ידיים
        hand_gestures = detect_hand_gesture(frame)

        # שלב 3: קבלת החלטה וביצוע פעולה
        process_events(faces, hand_gestures)

        # הצגת הוידאו (לבדיקות)
        cv2.imshow('Interactive Table', frame)

        # יציאה ע"י לחיצה על 'ESC'
        if cv2.waitKey(5) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
