import cv2
from pc_server.detection.hand_gesture import detect_hand_gesture
from pc_server.utils.video_source import get_video_frame  # מושך את הפריים מה-UDP
video_gen = get_video_frame(source="udp")  # ← הכרחי
def process_frame(frame):
    faces = []  # מבטל את זיהוי הפנים

    # זיהוי מחוות ידיים בלבד
    gestures = detect_hand_gesture(frame)

    # הצגת המחוות על המסך
    for i, gesture in enumerate(gestures):
        cv2.putText(frame, gesture, (10, 30 + i * 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return faces, gestures, frame  # מחזיר גם את הפריים המעובד לצורך תצוגה

def generate_frames():
    while True:
        #frame = next(video_gen)   # קבלת פריים מהזרם UDP
        frame = get_video_frame()
        if frame is None:
            continue

        faces, gestures, processed_frame = process_frame(frame)

        ret, buffer = cv2.imencode('.jpg', processed_frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
