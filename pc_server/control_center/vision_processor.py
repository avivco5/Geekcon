import cv2
from pc_server.detection.hand_gesture import detect_hand_gesture
from pc_server.utils.video_source import get_video_frame  # מושך את הפריים מהמצלמה

# שימוש ב-USB במקום UDP
video_gen = get_video_frame(source="usb")

def process_frame(frame):
    if frame is None:
        return [], [], None

    faces = []  # כרגע מבטל זיהוי פנים

    # זיהוי מחוות ידיים בלבד
    gestures = detect_hand_gesture(frame) if frame is not None else []

    # הצגת המחוות על המסך
    for i, gesture in enumerate(gestures):
        cv2.putText(frame, gesture, (10, 30 + i * 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return faces, gestures, frame  # מחזיר גם את הפריים המעובד לצורך תצוגה


def generate_frames():
    while True:
        frame = next(video_gen, None)  # קבלת פריים מהזרם USB
        if frame is None:
            continue

        faces, gestures, processed_frame = process_frame(frame)
        if processed_frame is None:
            continue

        ret, buffer = cv2.imencode('.jpg', processed_frame)
        if not ret:
            continue

        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
