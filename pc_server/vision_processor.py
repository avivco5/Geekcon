from pc_server.detection.face_detection import detect_faces
from pc_server.detection.hand_gesture import detect_hand_gesture

def process_frame(frame):
    faces = detect_faces(frame)
    gestures = detect_hand_gesture(frame)
    return faces, gestures
