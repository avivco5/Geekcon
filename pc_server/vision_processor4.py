import cv2
from pc_server.detection.hand_gesture import detect_hand_gesture

def usb_video_generator(cam_index=0):
    """Open USB camera and yield frames."""
    cap = cv2.VideoCapture(cam_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 20)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        yield frame

def process_frame(frame):
    """Detect gestures on the frame and draw them."""
    faces = []  # disabled for now
    gestures = detect_hand_gesture(frame) if frame is not None else []

    for i, gesture in enumerate(gestures):
        cv2.putText(frame, gesture, (10, 30 + i * 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return faces, gestures, frame

def generate_frames():
    """Flask MJPEG generator for USB camera video."""
    for frame in usb_video_generator():
        faces, gestures, processed_frame = process_frame(frame)
        ret, buffer = cv2.imencode(".jpg", processed_frame)
        if not ret:
            continue
        frame = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")
